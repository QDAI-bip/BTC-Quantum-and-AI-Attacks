#!/usr/bin/env python3
"""Konformitaetslauf K1 v1.2: prueft eine Implementierung gegen testvektoren.json.

Aufruf:
  python3 -I konformitaet.py                       Referenz (ref.py) gegen die Vektoren
  python3 -I konformitaet.py PFAD/zu/modul.py      fremde Implementierung

Schnittstelle der fremden Implementierung (Spezifikation v1.2 Abschnitt 9):
  def pruefe_vektor(vektor: dict) -> dict
    typ "tx":    {"codes": [Code oder None je Input], "urteil": "VALID"|"INVALID"|"HISTORY_UNAVAILABLE"}
    typ "block": {"urteil": ..., "codes": [[...] je Tx], "blockcode": None oder "ERR_BLOCK_BUDGET"}
Die Funktion erhaelt das Vektor-Objekt ohne das Feld "erwartet" und ohne "zwischenwerte".
Isoliert: keine Netzwerkzugriffe, keine echten Guthaben, nur synthetische Daten.
"""
import importlib.util, json, os, sys, time
HIER = os.path.dirname(os.path.abspath(__file__))


def ref_adapter():
    sys.path.insert(0, HIER)
    import ref
    def tx_aus(j):
        return ref.Tx([(bytes.fromhex(i["txid"]), i["vout"], i["sequence"]) for i in j["ins"]],
                      [(o["value"], bytes.fromhex(o["spk"])) for o in j["outs"]],
                      j["version"], j["locktime"], [[bytes.fromhex(w) for w in st] for st in j["witness"]])
    def prof(p):
        return ref.Profil(p["auth"], p["klasse_f"], p["keypath_off"], p["aktivierung"], p["budget_tx"], p["budget_block"],
                          p.get("klasse_v", False))
    def spent_aus(l): return [(s["value"], bytes.fromhex(s["spk"])) for s in l]
    def pruefe_vektor(v):
        bl = {}
        for h, txs in v["bloecke"].items():
            bl[int(h)] = [ref.Tx([(b"\x00" * 32, 0xFFFFFFFF, 0xFFFFFFFF)] if t["coinbase"] else [(b"\x01" * 32, 0, 0)],
                                 [(o["value"], bytes.fromhex(o["spk"])) for o in t["outs"]]) for t in txs]
        if v["typ"] == "block":
            u, codes, _, bc = ref.pruefe_block([(tx_aus(t["tx"]), spent_aus(t["spent"]), t["coin_hoehen"]) for t in v["txs"]],
                                               v["hoehe"], bl, prof(v["profil"]))
            return {"urteil": u, "codes": codes, "blockcode": bc}
        codes, _ = ref.pruefe_tx(tx_aus(v["tx"]), spent_aus(v["spent"]), v["coin_hoehen"], v["hoehe"], bl, prof(v["profil"]))
        return {"codes": codes, "urteil": ref.urteil(codes)}
    return pruefe_vektor


def main():
    if len(sys.argv) > 1:
        spec = importlib.util.spec_from_file_location("impl", os.path.abspath(sys.argv[1]))
        mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
        f, name = mod.pruefe_vektor, sys.argv[1]
    else:
        f, name = ref_adapter(), "ref.py"
    datei = os.environ.get("K1_VEKTOREN", "testvektoren.json")   # z. B. K1_VEKTOREN=testvektoren_v.json
    daten = json.load(open(os.path.join(HIER, datei)))
    t0, ok, fehl = time.time(), 0, []
    for v in daten["vektoren"]:
        eingabe = {k: w for k, w in v.items() if k not in ("erwartet", "erwartet_urteil", "zwischenwerte")}
        soll = v["erwartet"] if v["typ"] == "block" else {"codes": v["erwartet"], "urteil": v["erwartet_urteil"]}
        try:
            ist = f(eingabe)
        except Exception as ex:
            ist = f"AUSNAHME {type(ex).__name__}: {ex}"
        if ist == soll: ok += 1
        else: fehl.append((v["id"], soll, ist))
    print(f"Implementierung {name}: {ok}/{len(daten['vektoren'])} Vektoren konform, {time.time() - t0:.1f} s")
    for i, s, a in fehl: print(f"  ABWEICHUNG {i}: erwartet {s}, erhalten {a}")
    sys.exit(0 if not fehl else 1)


if __name__ == "__main__":
    main()
