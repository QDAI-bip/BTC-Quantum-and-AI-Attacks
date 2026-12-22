#!/usr/bin/env python3
"""Generator der Zustandsvektoren K1v1.2-zustand-1 (Runde 21, Claude), Format nach Codex R16 Teil A.

Erzeugt vollstaendig serialisierte Regtest-Bloecke (Core-Testframework offline, ohne Knoten)
und eine Ereignisfolge mit EXPLIZIT festgelegten Sollwerten je Ereignis. Die Sollwerte
stammen aus der Szenarioabsicht, nicht aus einem Validator. Geprueft werden sie von
zustand_ref.py (Python) und core_prototyp/feature_k1_zustand.py (Bitcoin Core).

Szenarien (R16 A.7): S1, S2, S3a, S5, S5b, S7, Z01, Z03, Z04 je unter AUTH-D und AUTH-M; Z02 unter AUTH-D.
Runde 23: S7 neu (derselbe U auf zwei Zweigen, Codex R22 Befunde 1-3), Z02 und Z04 (Codex R22b Befunde 1-2).
Nur synthetische Daten. Feste Zeiten und fester aux-Wert: die Ausgabe ist reproduzierbar.
"""
import json
import os
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HIER, "..", "k1v12"))
sys.path.insert(0, os.path.join(HIER, "..", "..", "core_prototyp", "bitcoin", "test", "functional"))
import ref  # noqa: E402
from test_framework.blocktools import add_witness_commitment, create_block, create_coinbase  # noqa: E402
from test_framework.messages import COutPoint, CTransaction, CTxIn, CTxInWitness, CTxOut  # noqa: E402
from test_framework.script import CScript, OP_TRUE  # noqa: E402

GENESIS = "0f9188f13cb7b2c71f2a335e3a4fc328bf5beb436012afca590b1a11466e2206"   # Regtest
ref.GEN = bytes.fromhex(GENESIS)[::-1]                                        # netzabhaengige GEN (G32)
T0 = 1_700_000_000
AUX = b"\x00" * 32
BOB = bytes.fromhex("0014") + b"\xb0" * 20
EVE = bytes.fromhex("0014") + b"\xee" * 20
E0, K, E = 39, 24, 40
B = 3 * E
WERT = 50 * 10**8 - 10_000
from feature_w1 import P2TR, traeger

W1 = os.environ.get("K1_TRAEGER") == "W1"
ref.DOMAIN = "QDW1" if W1 else "QDK1"
CAL = None


def ref_tx(tx):
    return ref.Tx([(i.prevout.hash.to_bytes(32, "little"), i.prevout.n, i.nSequence) for i in tx.vin],
                  [(o.nValue, bytes(o.scriptPubKey)) for o in tx.vout], tx.version, tx.nLockTime)


class Welt:
    def __init__(self, auth, name="Z-HAUPT", budget_tx=131072):
        self.auth, self.name, self.budget_tx = auth, name, budget_tx
        self.titel = "S1, S2, S3a, S5, S5b, S7, Z01, Z03, Z04"
        self.txs, self.bloecke, self.reihe, self.ev = {}, {}, [], []

    # ------------------------------------------------------------ Bausteine
    def tx(self, name, t):
        self.txs[name] = t
        return t

    def block(self, name, parent, h, txnamen=(), dt=0):
        ph = int(GENESIS, 16) if parent == "GENESIS" else self.bloecke[parent]["obj"].hash_int
        cb = create_coinbase(h, script_pubkey=P2TR) if W1 and h in (2, 4) else create_coinbase(h)
        blk = create_block(ph, cb, ntime=T0 + h + dt, txlist=[self.txs[n] for n in txnamen])
        add_witness_commitment(blk)
        blk.solve()
        self.tx("cb_" + name, blk.vtx[0])
        self.bloecke[name] = {"obj": blk, "parent": parent, "hoehe": h, "txs": ["cb_" + name] + list(txnamen)}
        self.reihe.append(name)
        return blk

    def h(self, name): return 0 if name == "GENESIS" else self.bloecke[name]["hoehe"]

    def ereignis(self, op, args, tip, **erw):
        e = {"tip": tip, "hoehe": self.h(tip)}
        e.update(erw)
        self.ev.append({"nr": len(self.ev), "op": op, "args": args, "erwartet": e})

    def anhaengen(self, name, tip=None, **erw):
        self.ereignis("APPEND", {"block": name}, tip or name, **erw)

    def coin(self, txname, vout, vorhanden, coin_h=None):
        t = self.txs[txname]
        c = {"txid": t.txid_hex, "vout": vout, "vorhanden": vorhanden}
        if vorhanden:
            o = t.vout[vout]
            c.update(value=o.nValue, spk=bytes(o.scriptPubKey).hex(), coin_h=coin_h)
        return c

    def ausgabe_optrue(self, name, cbname, outs):
        if W1 and name in ("A", "Aa"):
            fund = self.txs[cbname]
            return self.tx(name, traeger([(fund.txid_int, 0, fund.vout[0].nValue)], [outs[1]], [outs[0][1][6:]]))
        t = CTransaction()
        t.vin = [CTxIn(COutPoint(self.txs[cbname].txid_int, 0), b"", 0xFFFFFFFD)]
        t.vout = [CTxOut(v, CScript(s)) for v, s in outs]
        return self.tx(name, t)

    def zahlung(self, name, U, outs, o, x=None):
        C = CTransaction()
        C.vin = [CTxIn(COutPoint(self.txs[U].txid_int, 0), b"", 0xFFFFFFFD)]
        C.vout = [CTxOut(v, CScript(s)) for v, s in outs]
        spent = [(WERT, CAL.spk())]
        rt = ref_tx(C)
        j, r = CAL.pos(E)
        x = x or CAL.x(j, r)
        a, t8, _ = ref.auth(self.auth, CAL.prog, E, x, rt, spent)
        sig = ref.schnorr_sign(ref.sig_msg_ac(rt, 0, spent, E, a), CAL.sk, AUX)
        C.wit.vtxinwit = [CTxInWitness()]
        C.wit.vtxinwit[0].scriptWitness.stack = [ref.witness_ac(CAL.P, CAL.e0, CAL.K, E, o, x, CAL.path(j), sig)]
        self.tx(name, C)
        return ref.entry_spk(a, t8)

    def wallet(self, ok, grund, offen):
        return {"freigabe": ok, "grund": grund, "offengelegt": offen}

    # ------------------------------------------------------------ Szenarien
    def bauen(self):
        k1 = lambda u, codes, bc=None: {"urteil": u, "codes": codes, "blockcode": bc}  # noqa: E731
        aktiv = {"status": "ACTIVE"}
        # Vorbereitung: Bloecke 1..109, Coinbases mit OP_TRUE
        p = "GENESIS"
        for h in range(1, 110):
            self.block(f"B{h}", p, h); p = f"B{h}"
        self.ausgabe_optrue("U", "cb_B1", [(WERT, CAL.spk())])                      # geschuetzter Output
        ausg = [(600_000_000, BOB), (WERT - 600_000_000 - 20_000, b"\x60\x20" + ref.sha(b"frisch"))]
        eintrag = self.zahlung("C", "U", ausg, 0)
        self.ausgabe_optrue("A", "cb_B2", [(0, eintrag), (WERT, bytes([OP_TRUE]))])
        for h in range(110, 146):
            self.block(f"B{h}", p, h, {110: ["U"], 120: ["A"]}.get(h, ())); p = f"B{h}"
        for h in range(1, 146):
            self.anhaengen(f"B{h}", core=aktiv)
        self.ereignis("WALLET_CHECK", {"wallet": "w1", "auftrag": "c1"}, "B145",
                      wallet=self.wallet(False, "OUTSIDE_WINDOW", False))                       # S5b
        self.block("B146", "B145", 146)
        self.anhaengen("B146", core=aktiv)
        self.ereignis("WALLET_CHECK", {"wallet": "w1", "auftrag": "c1"}, "B146",
                      wallet=self.wallet(True, "READY", False))                                 # S1 Wallet
        self.ereignis("HIDE_HISTORY", {"block": "B121", "sicht": "WALLET"}, "B146")
        self.ereignis("WALLET_CHECK", {"wallet": "w1", "auftrag": "c1"}, "B146",
                      wallet=self.wallet(False, "HISTORY_UNAVAILABLE", False))                  # S5
        self.ereignis("RESTORE_HISTORY", {"block": "B121", "sicht": "WALLET"}, "B146")
        # Z01: Historie von b fehlt im Knoten -> ausstehend, nach Nachlieferung gueltig
        self.ereignis("HIDE_HISTORY", {"block": "B120", "sicht": "NODE"}, "B146")
        self.ereignis("DISCLOSE", {"wallet": "w1", "auftrag": "c1"}, "B146",
                      wallet=self.wallet(True, "READY", True))
        self.block("B147", "B146", 147, ["C"])
        self.anhaengen("B147", tip="B146", core={"status": "PENDING"},
                       k1=k1("HISTORY_UNAVAILABLE", [["HISTORY_UNAVAILABLE"]]))
        self.ereignis("RESTORE_HISTORY", {"block": "B120", "sicht": "NODE"}, "B147",
                      coins=[self.coin("U", 0, False), self.coin("C", 0, True, 147), self.coin("C", 1, True, 147)])   # S1
        # S2: Reorg entfernt b
        self.ereignis("INVALIDATE", {"block": "B120"}, "B119",
                      coins=[self.coin("U", 0, True, 110), self.coin("C", 0, False), self.coin("A", 0 if W1 else 1, False)])
        p = "B119"
        for h in range(120, 147):
            self.block(f"R2_{h}", p, h, dt=3); p = f"R2_{h}"
            self.anhaengen(f"R2_{h}", core=aktiv)
        self.block("R2_147", "R2_146", 147, ["C"], dt=3)
        self.anhaengen("R2_147", tip="R2_146", core={"status": "REJECTED", "reject_reason": "k1-err-ordinal"},
                       k1=k1("INVALID", [["ERR_ORDINAL"]]))
        self.ereignis("WALLET_CHECK", {"wallet": "w1", "auftrag": "c1"}, "R2_146",
                      wallet=self.wallet(False, "NO_ENTRY", True))
        self.ereignis("RECONSIDER", {"block": "B120"}, "B147", coins=[self.coin("C", 0, True, 147)])
        # Z03: Offenlegung ueberdauert Reorg und Neustart
        self.ereignis("RESTART", {}, "B147")
        self.ereignis("WALLET_CHECK", {"wallet": "w1", "auftrag": "c1"}, "B147",
                      wallet=self.wallet(True, "READY", True))
        # S7 (R22 Befunde 1-3): dieselbe U-Transaktion auf einem Zweig ab B109 erst in Block b bestaetigt, A gueltig.
        p = "B109"
        for h in range(110, 149):
            self.block(f"S7_{h}", p, h, {120: ["U", "A"], 148: ["C"]}.get(h, ()), dt=7); p = f"S7_{h}"
        for h in range(110, 148):
            self.anhaengen(f"S7_{h}", tip="B147", core={"status": "SIDE"})
        self.anhaengen("S7_148", tip="B147", core={"status": "REJECTED", "reject_reason": "k1-err-coin-height"},
                       k1=k1("INVALID", [["ERR_COIN_HEIGHT"]]))
        # Z04 (R22b Befund 1): Reorg braucht Historie des neuen Zweigs; sie fehlt zunaechst, dann Nachlieferung.
        # S3a: laengerer Zweig ab b+1 mit konkurrierender Anmeldung in b+2 (bekannter sk, offenbartes x)
        x_offen = self.txs["C"].wit.vtxinwit[0].scriptWitness.stack[0][40:72]
        eintrag_a = self.zahlung("Ca", "U", [(WERT - 20_000, EVE)], 2, x=x_offen)
        self.ausgabe_optrue("Aa", "cb_B4", [(0, eintrag_a), (WERT, bytes([OP_TRUE]))])
        p = "B121"
        for h in range(122, 149):
            self.block(f"R3_{h}", p, h, {122: ["Aa"], 147: ["Ca"]}.get(h, ()), dt=5); p = f"R3_{h}"
        for h in range(122, 148):
            erw = {"core": {"status": "SIDE"}} if h < 147 else {}
            self.anhaengen(f"R3_{h}", tip="B147", **erw)
            if h == 122:     # nur bekannte Bloecke ausblenden (Formatregel nach Codex' Laeufer)
                self.ereignis("HIDE_HISTORY", {"block": "R3_122", "sicht": "NODE"}, "B147")
        self.anhaengen("R3_148", tip="B147", core={"status": "PENDING"})
        self.ereignis("RESTORE_HISTORY", {"block": "R3_122", "sicht": "NODE"}, "R3_148",
                      coins=[self.coin("U", 0, False), self.coin("C", 0, False), self.coin("Ca", 0, True, 147)])
        self.ereignis("WALLET_CHECK", {"wallet": "w1", "auftrag": "c1"}, "R3_148",
                      wallet=self.wallet(False, "CONFLICT", True))

    def bauen_z02(self):
        """Z02: Historie von b fehlt, Block mit C ausstehend; nach Nachlieferung Budgetfehler (budget_tx = Kosten - 1)."""
        self.titel = "Z02 (ausstehend -> Budgetfehler)"
        aktiv = {"status": "ACTIVE"}
        p = "GENESIS"
        for h in range(1, 110):
            self.block(f"B{h}", p, h); p = f"B{h}"
        self.ausgabe_optrue("U", "cb_B1", [(WERT, CAL.spk())])
        ausg = [(600_000_000, BOB), (WERT - 600_000_000 - 20_000, b"\x60\x20" + ref.sha(b"frisch"))]
        eintrag = self.zahlung("C", "U", ausg, 0)
        self.ausgabe_optrue("A", "cb_B2", [(0, eintrag), (WERT, bytes([OP_TRUE]))])
        for h in range(110, 147):
            self.block(f"B{h}", p, h, {110: ["U"], 120: ["A"]}.get(h, ())); p = f"B{h}"
        for h in range(1, 147):
            self.anhaengen(f"B{h}", core=aktiv)
        self.ereignis("HIDE_HISTORY", {"block": "B120", "sicht": "NODE"}, "B146")
        self.block("B147", "B146", 147, ["C"])
        self.anhaengen("B147", tip="B146", core={"status": "PENDING"},
                       k1={"urteil": "HISTORY_UNAVAILABLE", "codes": [["HISTORY_UNAVAILABLE"]], "blockcode": None})
        self.ereignis("RESTORE_HISTORY", {"block": "B120", "sicht": "NODE"}, "B146",
                      coins=[self.coin("U", 0, True, 110), self.coin("C", 0, False)])

    # ------------------------------------------------------------ Ausgabe
    def json(self):
        txs = []
        for n, t in self.txs.items():
            txs.append({"id": n, "raw": t.serialize_with_witness().hex(), "txid": t.txid_hex, "wtxid": t.wtxid_hex})
        bl = []
        for n in self.reihe:
            d = self.bloecke[n]; o = d["obj"]
            bl.append({"id": n, "parent": d["parent"], "hoehe": d["hoehe"],
                       "header": o.serialize()[:80].hex(), "blockhash": o.hash_hex, "txs": d["txs"]})
        return {
            "format": "K1v1.2-zustand-1",
            "id": f"{self.name}-{self.auth}",
            "beschreibung": f"{self.titel} unter AUTH-{self.auth}; Kalender K={K}, e0={E0}, e={E}, b={B}",
            "netz": "regtest", "genesis": GENESIS,
            "profil": {**({"traeger": "W1"} if W1 else {}), "auth": self.auth, "klasse_f": False, "klasse_v": False, "aktivierung": 0,
                       "aktivierung_v": None, "keypath_off": None, "budget_tx": self.budget_tx,
                       "budget_block": 524288, "gen_k1": ref.GEN.hex()},
            "txs": txs, "bloecke": bl,
            "wallets": [{"id": "w1", "programme": [CAL.spk().hex()],
                         "auftraege": [{"id": "c1", "tx": "C", "input": 0, "eintrag_tx": "A", ("eintrag_vin" if W1 else "eintrag_vout"): 0}]}],
            "ereignisse": self.ev,
        }


def main():
    global CAL
    CAL = ref.Kalender(0xC0FFEE, b"\x01" * 32, b"\x02" * 32, E0, K)
    out = {"format": "K1v1.2-zustand-1-satz", "vektoren": []}
    for auth in ("D", "M"):
        w = Welt(auth); w.bauen()
        out["vektoren"].append(w.json())
        print(f"AUTH-{auth}: {len(w.txs)} Tx, {len(w.bloecke)} Bloecke, {len(w.ev)} Ereignisse")
    # Z02: Kosten von C bestimmen, Budget eine Kompression darunter
    probe = Welt("D", "Z02"); probe.bauen_z02()
    C, U = probe.txs["C"], probe.txs["U"]
    _, _, kosten = ref.auth("D", CAL.prog, E, CAL.x(*CAL.pos(E)), ref_tx(C), [(WERT, CAL.spk())])
    w = Welt("D", "Z02", budget_tx=kosten - 1); w.bauen_z02()
    out["vektoren"].append(w.json())
    print(f"Z02: Kosten C = {kosten}, budget_tx = {kosten - 1}, {len(w.bloecke)} Bloecke, {len(w.ev)} Ereignisse")
    pfad = os.path.join(HIER, "zustand_w1.json" if W1 else "zustand_vektoren.json")
    with open(pfad, "w") as f:
        json.dump(out, f, indent=1)
    print("geschrieben:", pfad)


if __name__ == "__main__":
    main()
