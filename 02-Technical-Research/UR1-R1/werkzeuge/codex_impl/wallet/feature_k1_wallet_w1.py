#!/usr/bin/env python3
"""W1 v1.2 / Klasse S. Nur synthetischer Regtest, beide AUTH-Profile.

Aus bitcoin/build mit absolutem Skriptpfad und --configfile=test/config.ini.
R29 nutzt für A und C den Mempool des W1-Regtest-Knotens einschließlich
des gemeinsamen S22-Pakettests. --offline prüft nur das lokale Modell.
"""
import os
import sys
import tempfile
from copy import deepcopy
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, os.environ.get("K1_WALLET_DIR", str(Path(__file__).resolve().parent)))
from feature_k1_wallet import (CONFIG, HERE, FEE, SPONSOR, Scenario, BitcoinTestFramework,
                               assert_equal, check_blocked, test_keys)
from k1wallet import Wallet, point, w1_registration, ref, wref
from test_framework.key import verify_schnorr
from test_framework.script import TaprootSignatureHash
from test_framework.messages import CTransaction, from_hex

# Eigene P2TR-Coinbases, jeweils ein bereits reifer Output pro Anmeldung.
# Coinbase 1 finanziert U, 5 bleibt für den späteren Pakettest frei.
GROUPS = {2: (2, 6, 7, 8, 9), 3: (3, 10, 11, 12), 4: (4,)}
Q = 7
P2TR = bytes.fromhex("5120") + ref.pubkey(Q)


class AnnexScenario(Scenario):
    direct = False  # Gemeinsame S15–S17 und S22 über die Mempool-RPCs.

    def coinbase_script(self, h):
        return P2TR if any(h in group for group in GROUPS.values()) else SPONSOR

    def register(self, n, pairs):
        assert_equal(len(pairs), len(GROUPS[n]))
        inputs, spent = [], []
        for h, annex in zip(GROUPS[n], pairs):
            cb = self.cb[h]
            assert_equal(bytes(cb.vout[0].scriptPubKey), P2TR)
            assert self.node.getblockcount()+1-h >= 100
            inputs.append((point(cb.txid_hex, 0), cb.vout[0].nValue, Q, annex))
            spent.append(cb.vout[0])
        signed = w1_registration(inputs, [(sum(o.nValue for o in spent)-FEE, SPONSOR)])
        a = from_hex(CTransaction(), signed.full().hex())
        for i, annex in enumerate(pairs):
            sig, got = a.wit.vtxinwit[i].scriptWitness.stack
            assert_equal((len(sig), len(got), got[:5], got), (64, 45, b"\x50QDW1", annex))
            msg = TaprootSignatureHash(a, spent, 0, i, annex=annex)
            assert verify_schnorr(P2TR[2:], sig, msg)
            changed = annex[:-1]+bytes([annex[-1]^1])
            assert not verify_schnorr(P2TR[2:], sig, TaprootSignatureHash(a, spent, 0, i, annex=changed))
        raw = a.serialize().hex()
        assert_equal(self.node.sendrawtransaction(raw), a.txid_hex)
        assert a.txid_hex in self.node.getrawmempool()
        # S03: Die TXID erfasst den Annex nicht. Zusätzlich den tatsächlich
        # aufgenommenen Witness und die Reihenfolge aller Einträge prüfen.
        pending = self.node.getrawtransaction(a.txid_hex, True)
        assert_equal(pending["hash"], a.wtxid_hex)
        assert_equal([i["txinwitness"][1] for i in pending["vin"]], [p.hex() for p in pairs])
        if n == 3:
            assert_equal(self.j.read()["orders"]["dup"]["state"], "ANMELDUNG_GESENDET")
        bh = self.mine([a.txid_hex])
        assert_equal(self.node.getbestblockhash(), bh)
        mined = self.node.getblock(bh, 2)["tx"]
        assert_equal([t["hash"] for t in mined if t["txid"] == a.txid_hex], [a.wtxid_hex])
        if n == 3:
            status = self.wallet().check("dup")
            assert_equal(status["state"], "ANMELDUNG_BESTAETIGT")
            assert_equal(status["ordinals"], [7])
        return a

    def budget_control(self, w):
        super().budget_control(w)
        check_blocked("PROFIL", lambda: Wallet(self.rpc, self.j, test_keys(), "A", self.profile, 109))
        assert_equal((ref.DOMAIN, wref.DOMAIN), ("QDK1", "QDW1"))
        # Nur die lokale Sicht verändern. Der TXID bleibt trotz verändertem
        # Witness gleich. Die Coinbase-Bindung muss beide Lieferungen sperren.
        bh = self.node.getblockhash(121)
        for omit in (True, False):
            copy = deepcopy(self.node.getblock(bh, 2))
            vin = copy["tx"][1]["vin"][0]
            if omit:
                del vin["txinwitness"]
            else:
                item = bytes.fromhex(vin["txinwitness"][1])
                vin["txinwitness"][1] = (item[:-1]+bytes([item[-1]^1])).hex()
            w.cache[bh] = copy
            check_blocked("HISTORIE_FEHLT", lambda: w.send("main"))
            assert_equal(self.rpc.calls, [])
            assert_equal(w.check("main")["reason"], "BEREIT")
        self.log("W1 Profiltrennung, Annex-Signaturen und unvollständige/veränderte Lieferung geprüft")


class W1WalletTest(BitcoinTestFramework):
    def set_test_params(self):
        self.num_nodes = 2
        self.setup_clean_chain = True
        self.extra_args = [["-k1=1", "-k1traeger=W1", "-k1auth="+auth, "-k1act=109",
                            "-minrelaytxfee=0.00001000"] for auth in ("D", "M")]

    def setup_network(self):
        self.setup_nodes()

    def run_test(self):
        keys = test_keys("W1")
        for auth, node in zip(("D", "M"), self.nodes):
            def mine(items):
                return self.generateblock(node, "raw("+SPONSOR.hex()+")", items,
                                          sync_fun=lambda: None)["hash"]
            AnnexScenario(node, mine, Path(self.options.tmpdir), auth, keys, self.log.info).run()


if __name__ == "__main__":
    if "--offline" in sys.argv:
        from wallet_offline import LocalModel
        with tempfile.TemporaryDirectory(dir=HERE) as tmp:
            keys = test_keys("W1")
            for auth in ("D", "M"):
                node = LocalModel(auth, "W1")
                AnnexScenario(node, node.mine, Path(tmp), auth, keys, print).run()
        print("W1 Offline-Modell erfolgreich. Kein Core-Lauf.")
    else:
        W1WalletTest(str(CONFIG.parent/"functional"/"feature_k1_wallet_w1.py")).main()
