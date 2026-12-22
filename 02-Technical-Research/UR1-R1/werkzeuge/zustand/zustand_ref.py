#!/usr/bin/env python3
"""Zustandsreferenz K1v1.2-zustand-1 (Runde 21, Claude).

Spielt die Ereignisfolge eines Vektors ab und vergleicht nach jedem Ereignis mit den Sollwerten.
Eigener Parser fuer Transaktionen und Bloecke (unabhaengig vom Core-Testframework), eigener
Blockbaum mit UTXO-Zustand je Block, Datenverfuegbarkeit je Sicht (NODE/WALLET), WP9-Pruefung
und dauerhaftes Offenlegungsprotokoll. Die K1-Regeln selbst kommen aus werkzeuge/k1v12/ref.py.

Aufruf: python3 -B zustand_ref.py [zustand_vektoren.json]
"""
import hashlib
import json
import os
import struct
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HIER, "..", "k1v12"))
import ref  # noqa: E402

MAX_HIST = 288


def HH(b): return hashlib.sha256(hashlib.sha256(b).digest()).digest()
def anz(b): return b[::-1].hex()          # interne Bytes -> RPC-Anzeige


# ------------------------------------------------------------------ Parser
class Leser:
    def __init__(self, b): self.b, self.p = b, 0

    def n(self, k):
        r = self.b[self.p:self.p + k]
        if len(r) != k: raise ValueError("Ende der Daten")
        self.p += k
        return r

    def u(self, fmt): return struct.unpack("<" + fmt, self.n(struct.calcsize(fmt)))[0]

    def cs(self):
        x = self.n(1)[0]
        return x if x < 253 else self.u({253: "H", 254: "I", 255: "Q"}[x])

    def var(self): return self.n(self.cs())


def lies_tx(r):
    start = r.p
    version = r.u("i")
    seg = r.b[r.p] == 0
    if seg:
        if r.n(2) != b"\x00\x01": raise ValueError("Witness-Flag")
    ins = [(r.n(32), r.u("I"), r.var(), r.u("I")) for _ in range(r.cs())]
    outs = [(r.u("q"), r.var()) for _ in range(r.cs())]
    wit = [[r.var() for _ in range(r.cs())] for _ in ins] if seg else [[] for _ in ins]
    lt = r.u("I")
    voll = r.b[start:r.p]
    basis = struct.pack("<i", version) + ref.cs(len(ins)) + b"".join(t + struct.pack("<I", v) + ref.cs(len(s)) + s + struct.pack("<I", q) for t, v, s, q in ins) \
        + ref.cs(len(outs)) + b"".join(struct.pack("<q", v) + ref.cs(len(s)) + s for v, s in outs) + struct.pack("<I", lt)
    return {"version": version, "ins": ins, "outs": outs, "wit": wit, "locktime": lt,
            "txid": HH(basis), "wtxid": HH(voll), "coinbase": len(ins) == 1 and ins[0][0] == b"\x00" * 32 and ins[0][1] == 0xFFFFFFFF}


def merkle(bl):
    while len(bl) > 1:
        if len(bl) % 2: bl = bl + [bl[-1]]
        bl = [HH(bl[i] + bl[i + 1]) for i in range(0, len(bl), 2)]
    return bl[0]


def als_ref(t):
    return ref.Tx([(a, v, q) for a, v, _, q in t["ins"]], t["outs"], t["version"], t["locktime"], [list(w) for w in t["wit"]])


# ------------------------------------------------------------------ Zustand
class Zustand:
    def __init__(self, vek):
        self.v = vek
        p = vek["profil"]
        ref.DOMAIN = "QDW1" if p.get("traeger") == "W1" else "QDK1"
        ref.GEN = bytes.fromhex(p["gen_k1"])
        assert ref.GEN == bytes.fromhex(vek["genesis"])[::-1], "gen_k1 passt nicht zum Genesis"
        self.prof = ref.Profil(auth=p["auth"], klasse_f=p["klasse_f"], keypath_off=p["keypath_off"],
                               aktivierung=p["aktivierung"] or None, budget_tx=p["budget_tx"],
                               budget_block=p["budget_block"], klasse_v=p["klasse_v"])
        self.tx = {}
        for t in vek["txs"]:
            r = Leser(bytes.fromhex(t["raw"])); d = lies_tx(r)
            assert r.p == len(r.b), t["id"]
            assert anz(d["txid"]) == t["txid"] and anz(d["wtxid"]) == t["wtxid"], "TXID/WTXID " + t["id"]
            self.tx[t["id"]] = d
        self.txid_zu = {d["txid"]: n for n, d in self.tx.items()}
        self.def_bl = {b["id"]: b for b in vek["bloecke"]}
        # persistenter Zustand
        self.bl = {}              # id -> {parent, h, status, admin_invalid, seq}
        self.hash_zu = {bytes.fromhex(vek["genesis"])[::-1]: "GENESIS"}
        self.versteckt = {"NODE": set(), "WALLET": set()}
        self.offengelegt = set()
        self.seq = 0
        self.tip = "GENESIS"
        self.letztes = {}         # Diagnose des letzten APPEND
        self.utxo_cache = {"GENESIS": {}}

    # ------------------------------------------------ Baum
    def kette(self, bid):
        r = []
        while bid != "GENESIS":
            r.append(bid); bid = self.bl[bid]["parent"]
        return r[::-1]

    def h(self, bid): return 0 if bid == "GENESIS" else self.bl[bid]["h"]

    def utxo(self, bid):
        if bid not in self.utxo_cache:
            u = dict(self.utxo(self.bl[bid]["parent"]))
            for tn in self.def_bl[bid]["txs"]:
                t = self.tx[tn]
                if not t["coinbase"]:
                    for a, v, _, _ in t["ins"]: del u[(a, v)]
                for n, (val, spk) in enumerate(t["outs"]):
                    u[(t["txid"], n)] = (val, spk, self.bl[bid]["h"], t["coinbase"])
            self.utxo_cache[bid] = u
        return self.utxo_cache[bid]

    def historie(self, parent, h, sicht):
        """Hoehe -> Liste ref.Tx fuer den Zweig von parent (Kandidat auf Hoehe h), ohne ausgeblendete Bloecke."""
        res, bid = {}, parent
        while bid != "GENESIS" and self.h(bid) >= h - MAX_HIST:
            if bid not in self.versteckt[sicht]:
                res[self.h(bid)] = [als_ref(self.tx[tn]) for tn in self.def_bl[bid]["txs"]]
            bid = self.bl[bid]["parent"]
        return res

    def strukturpruefung(self, d):
        hdr = bytes.fromhex(d["header"])
        assert len(hdr) == 80 and anz(HH(hdr)) == d["blockhash"], "Blockhash " + d["id"]
        assert self.hash_zu[hdr[4:36]] == d["parent"], "Elternhash " + d["id"]
        bits = struct.unpack("<I", hdr[72:76])[0]
        ziel = (bits & 0xFFFFFF) << (8 * ((bits >> 24) - 3))
        assert int.from_bytes(HH(hdr), "little") <= ziel, "PoW " + d["id"]
        txs = [self.tx[n] for n in d["txs"]]
        assert txs[0]["coinbase"] and not any(t["coinbase"] for t in txs[1:])
        assert merkle([t["txid"] for t in txs]) == hdr[36:68], "Merkle " + d["id"]
        cb = txs[0]
        com = [s for _, s in cb["outs"] if len(s) >= 38 and s[:6] == bytes.fromhex("6a24aa21a9ed")]
        if com:
            wr = merkle([b"\x00" * 32] + [t["wtxid"] for t in txs[1:]])
            assert com[-1][6:38] == HH(wr + cb["wit"][0][0]), "Witness-Commitment " + d["id"]

    def pruefe(self, bid):
        """Volle Pruefung eines Blocks, dessen Elternblock gueltig ist. Setzt status VALID/INVALID/PENDING."""
        d, b = self.def_bl[bid], self.bl[bid]
        h = b["h"]
        u = dict(self.utxo(b["parent"]))
        bloecke = self.historie(b["parent"], h, "NODE")
        records, grund = [], None
        for tn in d["txs"][1:]:
            t = self.tx[tn]
            spent, chs = [], []
            for a, v, _, _ in t["ins"]:
                c = u.get((a, v))
                if c is None: grund = "bad-txns-inputs-missingorspent"; break
                if c[3] and h - c[2] < 100: grund = "bad-txns-premature-spend-of-coinbase"; break
                spent.append((c[0], c[1])); chs.append(c[2])
            if grund: break
            for a, v, _, _ in t["ins"]: del u[(a, v)]
            for n, (val, spk) in enumerate(t["outs"]): u[(t["txid"], n)] = (val, spk, h, False)
            records.append((als_ref(t), spent, chs))
        if grund:
            b["status"], b["grund"], b["k1"] = "INVALID", grund, None
            return
        urteil, codes, _, bc = ref.pruefe_block(records, h, bloecke, self.prof)
        b["k1"] = {"urteil": urteil, "codes": codes, "blockcode": bc}
        if urteil == "INVALID":
            erst = bc or next(c for cs in codes for c in cs if c and c.startswith("ERR_"))
            b["status"], b["grund"] = "INVALID", "k1-" + erst.lower().replace("_", "-")
        elif urteil == "HISTORY_UNAVAILABLE":
            b["status"], b["grund"] = "PENDING", "k1-history-unavailable"
        else:
            b["status"], b["grund"] = "VALID", None

    def gesperrt(self, bid):
        return any(self.bl[x]["admin"] for x in self.kette(bid))

    def waehle_tip(self):
        kand = []
        for bid, b in self.bl.items():
            if b["status"] != "VALID" or self.gesperrt(bid): continue
            if all(self.bl[x]["status"] == "VALID" for x in self.kette(bid)): kand.append(bid)
        if not kand: self.tip = "GENESIS"; return
        hmax = max(self.h(x) for x in kand)
        beste = [x for x in kand if self.h(x) == hmax]
        # Gleichstand: der bisherige Tip bzw. der zuerst vollstaendig gepruefte Block bleibt
        if self.tip in beste: return
        self.tip = min(beste, key=lambda x: self.bl[x]["seq_ok"])

    def nachpruefen(self):
        """Ausstehende Bloecke (und deren Nachfahren) nach Nachlieferung erneut pruefen."""
        for bid in sorted(self.bl, key=lambda x: self.bl[x]["h"]):
            b = self.bl[bid]
            if b["status"] in ("PENDING", "WARTEND"):
                par = b["parent"]
                if par == "GENESIS" or self.bl[par]["status"] == "VALID":
                    self.pruefe(bid)
                    if b["status"] == "VALID": self.seq += 1; b["seq_ok"] = self.seq

    # ------------------------------------------------ Wallet (WP9)
    def wp9(self, wid, aid):
        w = next(x for x in self.v["wallets"] if x["id"] == wid)
        auf = next(x for x in w["auftraege"] if x["id"] == aid)
        C = self.tx[auf["tx"]]
        idx = auf["input"]
        wit = C["wit"][idx][0]
        K, l, x = wit[36], wit[37], wit[40:72]
        a_out, v_out = C["ins"][idx][0], C["ins"][idx][1]
        U = self.tx[self.txid_zu[a_out]]
        spent = [None] * len(C["ins"])
        for i, (a, v, _, _) in enumerate(C["ins"]):
            spent[i] = self.tx[self.txid_zu[a]]["outs"][v]
        prog = U["outs"][v_out][1][2:34]
        assert U["outs"][v_out][1].hex() in w["programme"]
        p = self.h(self.tip)
        # e aus l und dem Fenster: e ist die Periode mit e mod 256 = l, deren Freigabefenster p enthaelt
        u = (p + 1 - K - 3) // 3
        e = u - ((u - l) % 256)
        b = 3 * e
        akt = self.prof.aktivierung or 0
        if b < akt or not (b + 2 + K <= p <= b + 1 + K + ref.S): return "OUTSIDE_WINDOW"
        hist = self.historie(self.tip, p + 1, "WALLET")
        if any(hh not in hist for hh in (b, b + 1, b + 2)): return "HISTORY_UNAVAILABLE"
        a, _, _ = ref.auth(self.prof.auth, prog, e, x, als_ref(C), spent)
        eigen = False
        for hh in (b, b + 1, b + 2):
            for a2, t2 in ref.eintraege(hist[hh]):
                if t2 != ref.H("scan", prog, ref.u32(e), x, a2)[:8]: continue
                if a2 != a: return "CONFLICT"
                eigen = True
        return "READY" if eigen else "NO_ENTRY"

    # ------------------------------------------------ Ereignisse
    def ereignis(self, ev):
        op, a = ev["op"], ev["args"]
        beob = {}
        if op == "APPEND":
            d = self.def_bl[a["block"]]
            self.strukturpruefung(d)
            bid = d["id"]
            self.bl[bid] = {"parent": d["parent"], "h": d["hoehe"], "status": "WARTEND", "admin": False,
                            "grund": None, "k1": None, "seq_ok": None}
            self.hash_zu[bytes.fromhex(d["blockhash"])[::-1]] = bid
            assert d["hoehe"] == self.h(d["parent"]) + 1
            par = d["parent"]
            if par == "GENESIS" or self.bl[par]["status"] == "VALID":
                self.pruefe(bid)
                if self.bl[bid]["status"] == "VALID": self.seq += 1; self.bl[bid]["seq_ok"] = self.seq
            elif self.bl[par]["status"] == "INVALID":
                self.bl[bid]["status"] = "INVALID"; self.bl[bid]["grund"] = "bad-prevblk"
            self.waehle_tip()
            b = self.bl[bid]
            st = {"VALID": "ACTIVE" if bid in self.kette(self.tip) else "SIDE", "INVALID": "REJECTED",
                  "PENDING": "PENDING", "WARTEND": "PENDING"}[b["status"]]
            beob["core"] = {"status": st} | ({"reject_reason": b["grund"]} if st == "REJECTED" else {})
            if b["k1"] is not None: beob["k1"] = b["k1"]
        elif op == "INVALIDATE":
            self.bl[a["block"]]["admin"] = True; self.waehle_tip()
        elif op == "RECONSIDER":
            for bid in self.bl:
                if a["block"] in self.kette(bid) or bid in self.kette(a["block"]): self.bl[bid]["admin"] = False
            self.waehle_tip()
        elif op == "HIDE_HISTORY":
            self.versteckt[a["sicht"]].add(a["block"])
        elif op == "RESTORE_HISTORY":
            self.versteckt[a["sicht"]].discard(a["block"])
            if a["sicht"] == "NODE": self.nachpruefen(); self.waehle_tip()
        elif op == "RETRY":
            self.nachpruefen(); self.waehle_tip()
        elif op == "RESTART":
            self.utxo_cache = {"GENESIS": {}}       # fluechtig; Baum, Urteile, Offenlegung sind persistent
            self.nachpruefen(); self.waehle_tip()
        elif op in ("WALLET_CHECK", "DISCLOSE"):
            if op == "DISCLOSE": self.offengelegt.add((a["wallet"], a["auftrag"]))
            g = self.wp9(a["wallet"], a["auftrag"])
            beob["wallet"] = {"freigabe": g == "READY", "grund": g, "offengelegt": (a["wallet"], a["auftrag"]) in self.offengelegt}
        else:
            raise ValueError("unbekannte Operation " + op)
        beob["tip"], beob["hoehe"] = self.tip, self.h(self.tip)
        coins = []
        for c in ev["erwartet"].get("coins", []):
            e = self.utxo(self.tip).get((bytes.fromhex(c["txid"])[::-1], c["vout"]))
            x = {"txid": c["txid"], "vout": c["vout"], "vorhanden": e is not None}
            if e: x.update(value=e[0], spk=e[1].hex(), coin_h=e[2])
            coins.append(x)
        if coins: beob["coins"] = coins
        return beob


def vergleiche(soll, ist):
    fehler = []
    for k, v in soll.items():
        if k == "core" and "reject_reason" not in v:
            if ist.get(k, {}).get("status") != v["status"]: fehler.append((k, v, ist.get(k)))
        elif ist.get(k) != v:
            fehler.append((k, v, ist.get(k)))
    return fehler


def lauf(vek):
    z = Zustand(vek)
    ok, fehl = 0, []
    for ev in vek["ereignisse"]:
        ist = z.ereignis(ev)
        f = vergleiche(ev["erwartet"], ist)
        if f: fehl.append((ev["nr"], ev["op"], ev["args"], f))
        else: ok += 1
    return ok, fehl


def main():
    pfad = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HIER, "zustand_vektoren.json")
    with open(pfad) as f: satz = json.load(f)
    print("Python", sys.version.split()[0], "|", os.path.basename(pfad), "SHA256",
          hashlib.sha256(open(pfad, "rb").read()).hexdigest())
    gesamt = True
    for vek in satz["vektoren"]:
        ok, fehl = lauf(vek)
        n = len(vek["ereignisse"])
        print(f"{vek['id']}: {ok}/{n} Ereignisse wie erwartet")
        for f in fehl[:10]: print("  ABWEICHUNG", f)
        gesamt &= not fehl
    print("ERGEBNIS:", "bestanden" if gesamt else "NICHT bestanden")
    sys.exit(0 if gesamt else 1)


if __name__ == "__main__":
    main()
