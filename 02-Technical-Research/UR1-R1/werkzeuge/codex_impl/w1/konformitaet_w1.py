"""Vergleich der Sollwerte. Optional zusätzliche lokale Modellkontrollen."""
import argparse
import importlib.util
import json
import sys
from collections import Counter
from copy import deepcopy
from hashlib import sha256
from pathlib import Path
from struct import pack

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    impl = importlib.util.module_from_spec(spec)
    sys.modules[name] = impl
    spec.loader.exec_module(impl)
    return impl


def measure(w, t):
    base = len(w.wire(t, False))
    total = len(w.wire(t))
    weight = 3*base+total
    return base, total, weight, (weight+3)//4


def require(cond, label):
    if not cond:
        raise AssertionError(label)


def sizes(w, bundle, cases):
    for auth, comp in bundle["vergleich"].items():
        v = cases[comp["w1_id"]]
        t = v["tx"]
        a = v["bloecke"]["768"]["txs"][1]
        k = comp["k1"]["tx"]
        require(t["ins"] == k["ins"] and t["outs"] == k["outs"], "Vergleichsfelder")
        print(f"AUTH-{auth}   Basis-B  Gesamt-B  WU   vB")
        measurements = {}
        for name, tx in (("C W1", t), ("C K1", k), ("A ohne", comp["a_basis"]),
                         ("A W1", a), ("A K1", comp["a_k1"])):
            m = measurements[name] = measure(w, tx)
            print(f"{name:10s} {m[0]:5d} {m[1]:8d} {m[2]:5d} {m[3]:4d}")
        for kind in ("W1", "K1"):
            c = measurements["C "+kind][3]
            full = measurements["A "+kind]
            plain = measurements["A ohne"]
            print(f"{kind} C={c} vB | mitgetragen {c+(full[2]-plain[2])/4:g} vB marginal,"
                  f" {c+full[3]-plain[3]} vB gerundet | eigene A {c+full[3]} vB")
    a = cases["W01"]["tx"]
    alt = cases["W02"]["tx"]
    require(w.wire(a, False) == w.wire(alt, False) and w.wire(a) != w.wire(alt), "TXID/WTXID")
    print("W01 TXID intern ", w.hash256(w.wire(a, False)).hex())
    for name in ("W01", "W02"):
        print(name, "WTXID intern", w.hash256(w.wire(cases[name]["tx"])).hex())


def extra(w, cases, bundle):
    # Reine Python-Quervergleiche. Kein Start von Nodes oder Funktionstests.
    k = load(HERE.parent/"k1v12_codex.py", "k1_vergleich")
    sys.path.insert(0, str(HERE.parents[2]/"core_prototyp/bitcoin/test/functional"))
    from test_framework.messages import CBlock, CTransaction, CTxOut, from_hex
    from test_framework.script import TaprootSignatureHash
    from test_framework.key import verify_schnorr

    def parse(tx):
        obj = from_hex(CTransaction(), w.wire(tx).hex())
        require(obj.serialize() == w.wire(tx) and obj.serialize_without_witness() == w.wire(tx, False)
                and obj.get_weight() == measure(w, tx)[2], "Serialisierung/Gewicht")
        return obj

    def check_sig(a, spent, i, valid):
        prev = [CTxOut(o["value"], bytes.fromhex(o["spk"])) for o in spent]
        stack = list(map(bytes.fromhex, a["witness"][i]))
        annex = stack[1] if len(stack) == 2 else None
        msg = TaprootSignatureHash(parse(a), prev, 0, i, annex=annex)
        require(msg == w.tap_msg(a, spent, i, annex), "BIP 341")
        require(verify_schnorr(prev[i].scriptPubKey[2:], stack[0], msg) == valid, "BIP 340 A")

    for name in ("W01", "W01b", "W02", "W02b"):
        v = cases[name]
        check_sig(v["tx"], v["spent"], v["idx"], name.startswith("W01"))
    for auth, comp in bundle["vergleich"].items():
        c = cases[comp["w1_id"]]
        v = comp["k1"]
        parse(c["tx"])
        parse(v["tx"])
        require(k.pruefe_vektor(v) == {"codes": ["OK"], "urteil": "VALID"}, "K1")
        require(k.pruefe_vektor(dict(v, tx=c["tx"], spent=c["spent"]))["codes"] == [None], "OP15")
        mixed = deepcopy(v)
        a = c["bloecke"]["768"]["txs"][1]
        pair = a["witness"][0][1][10:]
        mixed["bloecke"]["768"][0]["outs"][-1]["spk"] = "6a2c51444b31"+pair
        require(k.pruefe_vektor(mixed)["codes"] == ["ERR_ENTRY_MISMATCH"], "W1 in K1")
        mixed["bloecke"]["768"][0]["outs"] = a["outs"]
        require(k.pruefe_vektor(mixed)["codes"] == ["ERR_ORDINAL"], "kein OP_RETURN")
        for t in (comp["a_basis"], comp["a_k1"], a):
            check_sig(t, comp["spent_a"], 0, True)
        stack = bytes.fromhex(c["tx"]["witness"][0][0])
        msg = bytes.fromhex(c["zwischenwerte"]["msg"])
        require(verify_schnorr(stack[:32], stack[-64:], msg), "BIP 340 C")
    print("K1-Zweitimplementierung D/M, Trägerwechsel und Domänentrennung bestanden.")
    n = 0
    for v in cases.values():
        blocks = ([v["block"]] if v["typ"] == "historie" else v.get("bloecke", {}).values())
        for bl in blocks:
            if w.history(bl)[0] != "OK":
                continue
            b = CBlock()
            b.vtx = [parse(t) for t in bl["txs"]]
            require(b.calc_merkle_root().to_bytes(32, "little").hex() == bl["tx_root"], "TXID")
            require(b.calc_witness_merkle_root().to_bytes(32, "little") ==
                    w.witness_root(bl["txs"]), "WTXID")
            n += 1
    print("Lokales Core-Python-Testframework, BIP 340/341, Wire, Gewichte,"
          f" beide Merkle-Wurzeln bei {n} Blockvorkommen bestanden.")

    # Große synthetische Liste nur im Speicher, keine Bitcoin-Basisprüfung.
    large = deepcopy(cases["D-W15.2"])
    h = str(3*256+2)
    bl = large["bloecke"][h]
    cb, a = bl["txs"]
    count = 14489
    a["ins"] = [dict(a["ins"][0], vout=i) for i in range(count)]
    a["witness"] = [["00"*64, "5051445731"+"00"*40]]*(count-1)+a["witness"]
    reserved = bytes.fromhex(cb["witness"][0][0])
    cb["outs"][-1]["spk"] = (w.COMMIT+w.hash256(w.witness_root([cb, a])+reserved)).hex()
    bl["tx_root"] = w.tx_root([cb, a]).hex()
    b = CBlock()
    b.vtx = [parse(cb), parse(a)]
    weight = b.get_weight()
    require(weight <= 4000000 < weight+276, "Modellblockgewicht")
    o = 3*(count-1)+2
    stack = large["tx"]["witness"][0]
    stack[0] = stack[0][:76]+pack("<H", o).hex()+stack[0][80:]
    require(w.pruefe_vektor(large)["codes"] == ["OK"], "großer Ordinal")
    require(divmod(43475, 3) == (14491, 2), "rechnerische Obergrenze")
    print(f"Ordinalmodell {count} Einträge, {weight} WU, letzter o={o} OK."
          " Nur Extraktion und Bindung, synthetische Prevouts und Stacks.")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("implementierung", type=Path, nargs="?", default=HERE/"w1_ref.py")
    parser.add_argument("--lokal", action="store_true", help="Zusätzliche lokale Referenzkontrollen")
    args = parser.parse_args()
    raw = (HERE/"testvektoren_w1.json").read_bytes()
    bundle = json.loads(raw)
    require(bundle["format"] == "W1v1.2-testvektoren-1", "Format")
    cases = {v["id"]: v for v in bundle["vektoren"]}
    require(len(cases) == len(bundle["vektoren"]) == bundle["anzahl"], "IDs oder Anzahl")
    print(bundle["format"], args.implementierung.name, "Python", sys.version.split()[0])
    print("SHA256 JSON", sha256(raw).hexdigest())
    impl = load(args.implementierung.resolve(), "w1_kandidat")
    failed = inputs = 0
    groups = Counter()
    types = Counter()
    for name, v in cases.items():
        typ = v["typ"]
        expected = v["erwartet"]
        if typ == "tx":
            inputs += len(expected)
            expected = dict(codes=expected, urteil=v["erwartet_urteil"])
        elif typ == "block":
            inputs += sum(map(len, expected["codes"]))
        try:
            got = impl.pruefe_vektor(deepcopy(v))
        except Exception as exc:
            got = repr(exc)
        if expected != got:
            print(name, "SOLL", expected, "IST", got)
            failed += 1
        else:
            groups[v["gruppe"]] += 1
            types[typ] += 1
    print("Bestanden nach Gruppe", dict(groups))
    print("Bestanden nach Typ", dict(types))
    print(f"{len(cases)-failed}/{len(cases)} bestanden, {inputs} Input-Sollcodes (tx/block).")
    if failed:
        return 1
    if args.implementierung.resolve() == HERE/"w1_ref.py":
        sizes(impl, bundle, cases)
        if args.lokal:
            extra(impl, cases, bundle)
    return 0


if __name__ == "__main__":
    sys.exit(main())
