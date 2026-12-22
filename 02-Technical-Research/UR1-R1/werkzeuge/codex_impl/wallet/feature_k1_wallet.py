#!/usr/bin/env python3
"""Klasse S, AUTH-D/M. Nur synthetischer Regtest mit dem K1-Patch.

Aus bitcoin/build oder build/test/functional:
python3 -B /.../wallet/feature_k1_wallet.py --configfile=/.../build/test/config.ini
--offline führt ausdrücklich nur die lokale Gegenprobe mit einem RPC-Modell aus.
"""
import os
import sys
import tempfile
import time
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(os.environ.get("K1_WALLET_DIR", Path(__file__).resolve().parent)).resolve()
BUILD = HERE.parents[2]/"core_prototyp"/"bitcoin"/"build"
CONFIG = BUILD/"test"/"config.ini"
for i, arg in enumerate(sys.argv):
    if arg.startswith("--configfile="):
        CONFIG = Path(arg.split("=", 1)[1]).resolve()
    elif arg == "--configfile":
        CONFIG = Path(sys.argv[i+1]).resolve()
sys.path[:0] = [str(HERE), str(CONFIG.parent/"functional"), str(Path.cwd())]
from k1wallet import Wallet, Journal, Keys, Blocked, ref, SPONSOR, TRUE, point, atomic
from test_framework.blocktools import create_block, create_coinbase, add_witness_commitment
from test_framework.messages import CTransaction, COutPoint, CTxIn, CTxOut, CTxInWitness, from_hex
from test_framework.script import CScript
from test_framework.test_framework import BitcoinTestFramework
from test_framework.util import assert_equal

FEE = 20000
VALUE = 500000000
BOB = bytes.fromhex("0014"+"b0"*20)
NAMES = ("main", "dup", "clash", "lost", "cheap", "one", "two", "package")


def check_blocked(reason, call):
    try:
        call()
    except Blocked as exc:
        assert_equal(str(exc), reason)
        return
    raise AssertionError(f"Sperre {reason} fehlt")


def funding(cb, outs):
    t = CTransaction()
    t.vin = [CTxIn(COutPoint(cb.txid_int, 0), b"", 0xfffffffd)]
    t.vout = [CTxOut(v, CScript(spk)) for v, spk in outs]
    t.wit.vtxinwit = [CTxInWitness()]
    t.wit.vtxinwit[0].scriptWitness.stack = [TRUE]
    return t


def test_keys(traeger="K1"):
    names = NAMES+("change",)
    return Keys({n: 30001+i for i, n in enumerate(names)},
                {n: ref.sha(("hot/"+n).encode()) for n in names},
                {n: ref.sha(("cold/"+n).encode()) for n in names}, traeger)


class Observed:
    """Prüft am Aufruf selbst die zugehörige dauerhafte Offenlegungsquittung."""
    def __init__(self, node, journal):
        self.node = node
        self.journal = journal
        self.calls = []

    def __getattr__(self, name):
        return getattr(self.node, name)

    def verify(self, name, payload):
        saved = self.journal.read()
        last = saved["log"][-1]
        assert_equal(last["event"], "OFFENGELEGT")
        assert_equal(last["method"], name)
        assert_equal(last["tip"], self.node.getbestblockhash())
        assert_equal(saved["orders"][last["oid"]]["disclosed"], True)
        assert_equal(last["wtxids"], [from_hex(CTransaction(), t).wtxid_hex for t in payload])
        assert saved["revision"] not in self.calls
        self.calls.append(saved["revision"])

    def testmempoolaccept(self, raw):
        self.verify("testmempoolaccept", raw)
        return self.node.testmempoolaccept(raw)

    def sendrawtransaction(self, raw):
        self.verify("sendrawtransaction", [raw])
        return self.node.sendrawtransaction(raw)

    def submitpackage(self, raw):
        self.verify("submitpackage", raw)
        parent, child = [from_hex(CTransaction(), t) for t in raw]
        assert_equal((parent.version, child.version), (3, 3))
        assert parent.get_vsize() <= 10000 and child.get_vsize() <= 1000
        assert_equal(sum(o.nValue for o in parent.vout), VALUE)
        anchor = parent.vout[-1]
        assert_equal((anchor.nValue, anchor.scriptPubKey.hex()), (0, "51024e73"))
        spend = child.vin[0].prevout
        assert_equal((spend.hash, spend.n), (parent.txid_int, len(parent.vout)-1))
        assert_equal(len(child.vin), 2)
        assert_equal(child.wit.vtxinwit[0].scriptWitness.stack, [])
        return self.node.submitpackage(raw)


class Crash(Exception):
    pass


class Scenario:
    direct = False
    extended_core_test = False

    def coinbase_script(self, h):
        return SPONSOR

    def __init__(self, node, mine, root, profile, keys, log):
        self.node, self.mine, self.keys, self.log = node, mine, keys, log
        self.profile = profile
        self.traeger = keys.traeger
        prefix = "wallet" if self.traeger == "K1" else "wallet-W1"
        self.j = Journal(root/f"{prefix}-{profile}.json", ref.sha(b"synthetic journal"+profile.encode()))
        self.rpc = Observed(node, self.j)
        self.t0 = int(time.time())-20000
        self.cb = {}

    def wallet(self, device="A", create=False):
        return Wallet(self.rpc, self.j, self.keys, device, self.profile, 109, create,
                      traeger=self.traeger, block_submit=self.submit_c if self.direct else None)

    def build(self, parent, h, txs=(), delta=0, *, side_branch=False):
        b = create_block(parent, create_coinbase(h, script_pubkey=self.coinbase_script(h)),
                         ntime=self.t0+h+delta, txlist=list(txs))
        add_witness_commitment(b)
        b.solve()
        r = self.node.submitblock(b.serialize().hex())
        # Core kann die vollständige Prüfung bis zur Kettenwahl aufschieben.
        if side_branch:
            assert r in (None, "inconclusive"), (h, b.hash_hex, r)
        else:
            assert_equal(r, None)
        return b

    def advance(self, h):
        while self.node.getblockcount() < h:
            self.mine([])
        assert_equal(self.node.getblockcount(), h)

    def fork(self, first, delta, at):
        parent = int(self.node.getblockhash(first-1), 16)
        branch = {}
        for h in range(first, 148):
            b = self.build(parent, h, at.get(h, ()), delta, side_branch=True)
            branch[h] = b.hash_hex
            parent = b.hash_int
        assert_equal(self.node.getbestblockhash(), branch[147])
        return branch[first]

    def register(self, n, pairs):
        outs = [(0, pair) for pair in pairs]+[(50*10**8-FEE, SPONSOR)]
        a = funding(self.cb[n], outs)
        assert_equal(self.node.sendrawtransaction(a.serialize().hex()), a.txid_hex)
        assert a.txid_hex in self.node.getrawmempool()
        self.mine([a.txid_hex])
        return a

    def budget_control(self, w):
        """S24 als isolierte lokale Prüffiktion ohne RPC oder Export.

        Für den zweiten Input wird nur hier eine zusätzliche Anmeldung in
        b+1 eingesetzt. Ein engeres Tx-Budget simuliert genau ein Tupel.
        Die echte Kette des S20-Falls bleibt unverändert.
        """
        ref = self.keys.ref
        state = self.j.read()
        order = state["orders"]["multi"]
        tx, spent, desc, rows, pairs = w._authorizations(state, order)
        costs = []
        for i, (d, (x, path, prog, a, _)) in enumerate(zip(desc, rows)):
            sig = ref.schnorr_sign(ref.sig_msg_ac(tx, i, spent, 40, a),
                                   self.keys.signing[d["name"]], bytes(32))
            tx.wit[i] = ref.witness_stack_ac(bytes.fromhex(d["P"]), 39, 24, 40, i, x, path, sig,
                                            extended=w.prof.extended)
            costs.append(ref.auth("D", prog, 40, x, tx, spent)[2])
        assert_equal(costs[0], costs[1])
        narrow = ref.Profil(auth=self.profile, budget_tx=costs[0], aktivierung=109)
        history = {}
        for i in range(2):
            history[120+i] = [ref.Tx([(bytes([i+1])*32, 0, 0xfffffffd)],
                                     [(0, bytes.fromhex(pairs[i]))])]
            if self.traeger == "W1":
                history[120+i][0].outs = [(0, SPONSOR)]
                history[120+i][0].wit = [[bytes(64), bytes.fromhex(pairs[i])]]
            codes, cost = ref.pruefe_tx(tx, spent, [110, 110], 147, history, narrow)
            if i == 0:
                assert_equal(codes, ["OK", "HISTORY_UNAVAILABLE"])
            else:
                assert_equal(codes, ["ERR_AUTH_BUDGET"]*2 if self.profile == "D" else ["OK"]*2)
            assert_equal(cost, sum(costs[:i+1]) if self.profile == "D" else 0)

    def run(self):
        node, keys = self.node, self.keys
        ref = keys.ref
        log = lambda msg: self.log(f"AUTH-{self.profile} {msg}")
        w = self.wallet(create=True)
        parent = int(node.getblockhash(0), 16)
        for h in range(1, 110):
            block = self.build(parent, h)
            self.cb[h] = block.vtx[0]
            parent = block.hash_int

        # WP2/3: Keine Erstausgabe bei fehlendem kalten Material.
        cold = keys.reserve.pop("main")
        check_blocked("VERLUST", lambda: w.receive("main", 39, 24))
        keys.reserve["main"] = cold
        programs = [w.receive(name, 39, 24) for name in NAMES]
        check_blocked("WIEDERVERWENDUNG", lambda: w.receive("main", 39, 24))
        desc = self.j.read()["addresses"]["main"]
        # Gegenprobe gegen den vollständigen Baum, auch abseits von j=1.
        if self.profile == "D":
            complete = ref.Kalender(keys.signing["main"], keys.regular["main"],
                                    keys.reserve["main"], 39, 24)
            assert_equal(bytes.fromhex(keys.prefix)+complete.prog, programs[0])
            for epoch in (39, 40, 97, 102, 2411, 3555, 3679, 39+1864134, 39+2**21+4095):
                j, step = complete.pos(epoch)
                x, path = keys.opening(desc, epoch)
                assert_equal(path, complete.path(j))
                assert_equal(x, complete.x(j, step))
            log("Kalender und neun Öffnungen stimmen mit ref.Kalender überein")
        hot = keys.regular.pop("main")
        assert_equal(ref.position_k1(63), (3584, 1))
        keys.opening(desc, 102)
        keys.regular["main"] = hot
        cold = keys.reserve.pop("main")
        keys.opening(desc, 40)
        desc["parts"][3] = None
        check_blocked("VERLUST", lambda: keys.opening(desc, 40))
        keys.reserve["main"] = cold
        log("S01/S25/S26 getrennte Proben und Pfadverlust geprüft")

        # S und F sehen auf dem Draht gleich aus. Nur als S geprüfte eigene
        # Deskriptoren sind auswählbar, auch wenn weitere Outputs existieren.
        f_spk = bytes.fromhex(keys.prefix)+ref.H("rootF", bytes.fromhex(desc["D"]), bytes.fromhex(desc["N"]))
        u = funding(self.cb[1], [(VALUE, s) for s in programs]+[
            (50*10**8-len(programs)*VALUE-FEE-100000, SPONSOR), (100000, f_spk)])
        coins = {name: point(u.txid_hex, n) for n, name in enumerate(NAMES)}
        assert_equal(node.sendrawtransaction(u.serialize().hex()), u.txid_hex)
        assert_equal(w.sync()[coins["main"]]["state"], "UNBESTAETIGT")
        self.mine([u.txid_hex])
        assert_equal(w.sync()[coins["main"]]["coin_h"], 110)
        self.advance(119)
        def plan(oid, names, fee=FEE, change=None, **kw):
            return w.reserve(oid, [coins[n] for n in names], 40, BOB,
                             100000000 if change else len(names)*VALUE-fee, fee,
                             approve=True, change=change, **kw)

        check_blocked("PLAN_UNGUELTIG", lambda: w.reserve(
            "unapproved", [coins["main"]], 40, BOB, VALUE-FEE, FEE))
        check_blocked("WECHSELGELD", lambda: plan("bad", ["main"], change=BOB))
        check_blocked("COIN_FEHLT", lambda: w.reserve(
            "mixed", [coins["main"], point(u.txid_hex, len(programs))],
            40, BOB, VALUE-FEE, FEE, approve=True))
        check_blocked("COIN_FEHLT", lambda: w.reserve(
            "mixF", [coins["main"], point(u.txid_hex, len(programs)+1)],
            40, BOB, VALUE-FEE, FEE, approve=True))
        other = self.wallet()
        main_id = plan("main", ["main"], change="change")
        check_blocked("KONFLIKT", lambda: other.reserve(
            "concurrent", [coins["main"]], 40, BOB, VALUE-FEE, FEE, approve=True))
        for name in ("dup", "clash", "lost", "cheap"):
            plan(name, [name], 1 if name == "cheap" else FEE)
        plan("multi", ["one", "two"])
        check_blocked("MITTEL_FEHLEN", lambda: plan("p0", ["package"], 0, anchor=True))
        plan("package", ["package"], 0, anchor=True, sponsor=point(self.cb[5].txid_hex, 0))
        pairs = {oid: w.carrier(oid) for oid in self.j.read()["orders"]}
        assert_equal(self.j.read()["orders"]["dup"]["state"], "ANMELDUNG_GESENDET")
        # Lediglich der erste der beiden Multi-Inputs wird angemeldet.
        a120 = self.register(2, [pairs[n][0] for n in ("main", "clash", "cheap", "multi", "package")])
        assert_equal(w.check("main")["state"], "ANMELDUNG_BESTAETIGT")
        dup = pairs["dup"][0]
        bad = dup[:-1]+bytes([dup[-1]^1])
        a121 = self.register(3, [bad, bad, dup, dup])
        # Separater synthetischer Konflikt im letzten Fensterblock.
        clash = self.j.read()["addresses"]["clash"]
        x, _ = keys.opening(clash, 40)
        rival = ref.sha(b"synthetic second commitment")
        tag = ref.H("scan", bytes.fromhex(clash["spk"])[2:], ref.u32(40), x, rival)[:8]
        a122 = self.register(4, [w.entry(rival, tag)])
        assert_equal(w.check("lost")["state"], "ABGELAUFEN")
        log("S02/S09/S23/S30 Reservierung, Träger und Sperren geprüft")
        log("S03 Blockteil geprüft, Mempool R28 ausstehend" if self.direct else "S03 Mempool und Block")
        self.advance(145)
        check_blocked("FENSTER", lambda: w.send("main"))
        assert_equal(self.rpc.calls, [])
        self.mine([])
        tip146 = node.getbestblockhash()
        w = self.wallet()
        assert_equal(w.check("main")["reason"], "BEREIT")
        assert_equal(w.check("dup")["ordinals"], [7])
        assert_equal(w.check("dup")["reason"], "BEREIT")
        check_blocked("BINDUNG_KONFLIKT", lambda: w.send("clash"))
        check_blocked("ANMELDUNG_FEHLT", lambda: w.send("multi"))
        check_blocked("ANMELDUNG_FEHLT", lambda: w.send("lost"))
        w.hidden.add(node.getblockhash(121))
        check_blocked("HISTORIE_FEHLT", lambda: w.send("main"))
        w.hidden.clear()
        assert_equal(w.check("main")["reason"], "BEREIT")
        stale = self.j.path.read_bytes()
        # Eine geänderte Gebühr hinter der ursprünglichen Bindung darf
        # schon an der lokalen Planprüfung scheitern.
        edited = self.j.read()
        edited["orders"]["main"]["plan"]["outs"][1][0] -= 1
        check_blocked("PLAN_UNGUELTIG", lambda: w._payment(edited, edited["orders"]["main"]))
        assert_equal(self.rpc.calls, [])
        log("S04/S06/S07/S08/S20/S21 WP9, Neustart und Planbindung geprüft")
        self.budget_control(w)
        assert_equal(self.rpc.calls, [])
        log("S24 nur lokales Referenzmodell: Nachlieferung und Budget geprüft")

        # Derselbe Outpoint auf dem zweiten Zweig jetzt erst bei b bestätigt.
        late = self.fork(110, 20400, {120: [u, a120], 121: [a121], 122: [a122]})
        check_blocked("COIN_HOEHE", lambda: w.send("main"))
        assert_equal(self.j.read()["coins"][coins["main"]]["coin_h"], 120)
        node.invalidateblock(late)
        assert_equal(node.getbestblockhash(), tip146)
        assert_equal(w.check("main")["reason"], "BEREIT")
        empty = self.fork(120, 20900, {})
        empty_tip = node.getbestblockhash()
        check_blocked("ANMELDUNG_FEHLT", lambda: w.send("main"))
        assert_equal(self.rpc.calls, [])
        node.invalidateblock(empty)
        assert_equal(node.getbestblockhash(), tip146)
        assert_equal(w.check("main")["reason"], "BEREIT")
        log("S10/S11 neuer Zweig ohne A bzw. mit coin_h=b gesperrt")

        def crash(stage):
            def stop(at):
                if stage == at:
                    raise Crash()
            w.hook = stop
            try:
                w.send("main")
            except Crash:
                return
            raise AssertionError("Fehlergrenze nicht erreicht")

        crash("before_commit")
        assert not self.j.read()["orders"]["main"]["disclosed"]
        crash("after_commit")
        assert self.j.read()["orders"]["main"]["disclosed"]
        assert_equal(self.rpc.calls, [])
        w.handover("B")
        check_blocked("SYNC_FEHLT", lambda: other.send("main"))
        w = self.wallet("B")
        assert w.check("main")["disclosed"]
        check_blocked("PFAD_OFFEN", lambda: w.reserve(
            "reuse", [coins["main"]], 50, BOB, VALUE-FEE, FEE, approve=True))
        log("S13/S14/S28 Absturz vor und nach Commit, Gerätewechsel geprüft")

        # Tip-Wechsel direkt vor dem dauerhaften Vermerk.
        def advance(stage):
            if stage == "before_commit":
                self.mine([])
        w.hook = advance
        check_blocked("TIP_GEWECHSELT", lambda: w.send("main"))
        assert_equal(self.rpc.calls, [])
        node.invalidateblock(node.getbestblockhash())
        assert_equal(node.getbestblockhash(), tip146)
        w.hook = lambda stage: None

        log("S29 Tip-Wechsel vor Übergabe geprüft")
        if not self.direct:
            node.k1sethidehistory(120)
            try:
                duplicate = w.send("dup")
                # dup referenziert b+1. Ausblenden von b alleine darf es nicht treffen.
                assert_equal(duplicate["transport"], "IM_MEMPOOL")
                if not self.direct and self.extended_core_test:
                    low_fee = w.send("cheap")
                    assert "fee" in low_fee["policy"][0], low_fee["policy"]
                    log("F4: Einzelgebuehr vor dem Zugriff auf die ausgeblendete Historie")
                hist = w.send("main")
                assert_equal(hist["policy"], ["k1-history-unavailable"])
                assert hist["disclosed"]
            finally:
                node.k1sethidehistory(-1)
            cheap = w.send("cheap")
            assert_equal(cheap["transport"], "ABGELEHNT")
            assert cheap["disclosed"]
            assert cheap["txid"] not in node.getrawmempool()
            assert self.wallet("B").check("cheap")["disclosed"]
            assert "fee" in cheap["policy"][0]
            log(f"S15/S29 Übergabegrenze, Ablehnungsgrund {cheap['policy']}")

            first = w.send("main")
            assert_equal(first["admitted"], [True])
            assert node.gettxout(u.txid_hex, 0, False) is not None
            assert node.gettxout(u.txid_hex, 0, True) is None
        # Bei direktem Transport ist x nach dem simulierten Abbruch bereits
        # vermerkt. Erst nach Rückkehr auf den Originalzweig an Core übergeben.
        node.reconsiderblock(empty)
        assert_equal(node.getbestblockhash(), empty_tip)
        assert_equal(node.getblockhash(120), empty)
        assert main_id not in node.getrawmempool()
        status = w.check("main")
        assert_equal(status["reason"], "ANMELDUNG_FEHLT")
        assert status["disclosed"]
        current = self.j.path.read_bytes()
        try:
            atomic(self.j.path, stale)
            check_blocked("SYNC_FEHLT", lambda: self.wallet("B"))
        finally:
            atomic(self.j.path, current)
        node.invalidateblock(empty)
        assert_equal(node.getbestblockhash(), tip146)
        w = self.wallet("B")
        assert w.check("main")["disclosed"]
        sent = w.send("main")
        if self.direct:
            assert_equal(sent["transport"], "BESTAETIGT")
            confirmed = sent["block"]
        else:
            assert_equal(sent["transport"], "IM_MEMPOOL")
            assert_equal(sent["wtxids"], first["wtxids"])
            log("Wallet: vor Ablauf entfernt und dieselbe C mit gleicher wtxid erneut verbreitet")
            if self.extended_core_test:
                package = w.send("package")
                assert_equal(package["admitted"], [True, True])
                expected = {main_id, package["txid"], package["child"]}
                sponsor = "raw(" + SPONSOR.hex() + ")"
                template = node.getblocktemplate({"rules": ["segwit"]})
                assert expected <= {tx["txid"] for tx in template["transactions"]}
                confirmed = node.generatetodescriptor(1, sponsor, called_by_framework=True)[0]
                assert expected <= set(node.getblock(confirmed)["tx"])
                log("B1: automatische Vorlage und Block enthalten zwei geschuetzte Zahlungen und das Gebuehrenkind")
            else:
                confirmed = self.mine([main_id])
        assert_equal(node.getblockcount(), 147)
        after = w.check("main")
        assert_equal((after["state"], after["scan"], after["reason"]),
                     ("ABGESCHLOSSEN", "READY", "COIN_FEHLT"))
        assert node.gettxout(u.txid_hex, 0, False) is None
        assert_equal(node.gettxout(main_id, 1, False)["scriptPubKey"]["hex"],
                     self.j.read()["addresses"]["change"]["spk"])
        assert_equal(w.sync()[point(main_id, 1)]["state"], "BESTAETIGT")
        before = len(self.rpc.calls)
        check_blocked("COIN_FEHLT", lambda: self.wallet("B").send("main"))
        assert_equal(len(self.rpc.calls), before)
        log("S19/S31 Reorg, erneute Freigabe und Bestätigung geprüft")
        if not self.direct:
            log("S16/S17 Mempool geprüft")

        node.invalidateblock(confirmed)
        assert_equal(node.getbestblockhash(), tip146)
        assert_equal(w.sync()[coins["main"]]["state"], "BESTAETIGT")
        change_state = w.sync()[point(main_id, 1)]["state"]
        assert_equal(change_state, "UNBESTAETIGT" if main_id in node.getrawmempool() else "ZWEIGFREMD")
        assert w.check("main")["disclosed"]
        node.reconsiderblock(confirmed)
        assert_equal(node.getbestblockhash(), confirmed)
        if self.direct:
            log("S18 Rücknahme von C geprüft. S15/S16 (Mempool), S17, S22 R28 ausstehend")
        elif self.extended_core_test:
            assert_equal(w.check("package")["state"], "ABGESCHLOSSEN")
        else:
            before = len(self.rpc.calls)
            package = w.send("package")
            assert_equal(len(self.rpc.calls), before+1)
            assert_equal(package["package"], "success")
            assert_equal(package["admitted"], [True, True])
            self.mine([package["txid"], package["child"]])
            assert_equal(w.check("package")["state"], "ABGESCHLOSSEN")
            assert node.gettxout(package["txid"], 1, False) is None
            assert node.gettxout(package["child"], 0, False) is not None
            log("S18/S22 Rücknahme von C und v3-P2A-Paket mit separatem Gebühreninput geprüft")

        if not self.direct and self.extended_core_test:
            duplicate_again = w.send("dup")
            assert_equal(duplicate_again["transport"], "IM_MEMPOOL")
            assert_equal(duplicate_again["wtxids"], duplicate["wtxids"])
            dup_raw = node.getrawtransaction(duplicate_again["txid"])
            self.advance(146 + w.prof.local_window)
            local_status = w.check("dup")
            assert_equal((local_status["beyond_local"], local_status["reason"]), (True, "IM_MEMPOOL"))
        self.advance(145 + w.prof.spend_window)
        if not self.direct and self.extended_core_test:
            assert duplicate_again["txid"] in node.getrawmempool()
            assert_equal(w.check("dup")["last_valid_height"], node.getblockcount() + 1)
        assert_equal(w.check("cheap")["reason"], "BEREIT")
        self.mine([])
        expired = w.check("cheap")
        assert_equal((expired["reason"], expired["state"], expired["disclosed"]),
                     ("FENSTER", "ABGELAUFEN", not self.direct))
        assert_equal(w.check("lost")["state"], "ABGELAUFEN")
        w.reserve("lost-next", [coins["lost"]], (node.getblockcount() + 2) // 3, BOB, VALUE-FEE, FEE, approve=True)
        assert_equal(self.j.read()["orders"]["lost-next"]["state"], "RESERVIERT")
        if not self.direct and self.extended_core_test:
            # "dup" was registered at height 121 but shares the same period and deadline.
            assert duplicate_again["txid"] not in node.getrawmempool()
            check_blocked("FENSTER", lambda: w.send("dup"))
            late = node.testmempoolaccept([dup_raw])[0]
            assert_equal((late["allowed"], late["reject-reason"]), (False, "k1-err-height-window"))
            new_fee = 2 * FEE
            new_epoch = (node.getblockcount() + 2) // 3
            new_txid = w.reserve("dup-next", [coins["dup"]], new_epoch, BOB,
                                 VALUE - new_fee, new_fee, approve=True)
            assert new_txid != duplicate_again["txid"]
            self.advance(3 * new_epoch - 1)
            self.register(6, w.carrier("dup-next"))
            self.advance(3 * new_epoch + 2 + 24)
            replacement = w.send("dup-next")
            assert_equal(replacement["admitted"], [True])
            assert_equal(node.getmempoolentry(new_txid)["fees"]["base"] * 10**8, new_fee)
            self.mine([new_txid])
            assert_equal(w.check("dup-next")["state"], "ABGESCHLOSSEN")
            log("Wallet: ausstehende C abgelaufen; neue Anmeldung mit hoeherer Gebuehr bestaetigt")
        activation = node.getblockhash(109)
        tip290 = node.getbestblockhash()
        node.invalidateblock(activation)
        assert_equal(node.getblockcount(), 108)
        assert_equal(w.check("main")["reason"], "INAKTIV")
        assert not self.j.read()["active"]
        node.reconsiderblock(activation)
        assert_equal(node.getbestblockhash(), tip290)
        assert_equal(w.sync()[coins["main"]]["state"], "AUSGEGEBEN")
        assert self.j.read()["active"]
        log(f"S05/S12 Grenzen und Aktivierung, {len(self.rpc.calls)} quittierte RPC-Übergaben")

        # Wiederaufbau aus einem gesicherten Stand und getrennten Testquellen.
        # Die Quittung überlebt den Verlust der Wallet-Datei.
        backup = self.j.path.read_bytes()
        restored = Keys(dict(keys.signing), dict(keys.regular), dict(keys.reserve), self.traeger)
        self.j.path.unlink()
        check_blocked("SYNC_FEHLT", lambda: self.wallet("B"))
        atomic(self.j.path, backup)
        recovered = Wallet(self.rpc, self.j, restored, "B", self.profile, 109, traeger=self.traeger)
        desc = self.j.read()["addresses"]["main"]
        restored.probe(desc, False)
        restored.probe(desc, True)
        recovered.handover("C")
        restart = Wallet(self.rpc, self.j, restored, "C", self.profile, 109, traeger=self.traeger)
        assert_equal(restart.sync()[point(main_id, 1)]["state"], "BESTAETIGT")
        assert restart.check("main")["disclosed"]
        log("S27 authentifizierte Wiederherstellung und kompletter Abgleich geprüft")


class K1WalletTest(BitcoinTestFramework):
    def set_test_params(self):
        self.num_nodes = 1
        self.setup_clean_chain = True
        self.extra_args = [["-k1=1", "-k1traeger=K1", "-k1auth="+auth, "-k1act=109",
                            "-minrelaytxfee=0.00001000"] for auth in ("M",)]

    def setup_network(self):
        self.setup_nodes()

    def run_test(self):
        keys = test_keys()
        for auth, node in zip(("M",), self.nodes):
            def mine(ids):
                return self.generateblock(node, "raw("+SPONSOR.hex()+")", ids,
                                          sync_fun=lambda: None)["hash"]
            scenario = Scenario(node, mine, Path(self.options.tmpdir), auth, keys, self.log.info)
            scenario.extended_core_test = auth == "M"
            scenario.run()


if __name__ == "__main__":
    if "--offline" in sys.argv:
        from wallet_offline import LocalModel
        with tempfile.TemporaryDirectory(dir=HERE) as tmp:
            keys = test_keys()
            for auth in ("D", "M"):
                node = LocalModel(auth)
                Scenario(node, node.mine, Path(tmp), auth, keys, print).run()
        print("Offline-Modell erfolgreich. Kein Core-Lauf.")
    else:
        K1WalletTest(str(CONFIG.parent/"functional"/"feature_k1_wallet.py")).main()
