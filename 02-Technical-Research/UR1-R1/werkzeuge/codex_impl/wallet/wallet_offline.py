"""Nur für --offline. Lokaler Blockbaum für die Regtest-Szenarien, kein Core.
K1 nutzt die R12-Implementierung, W1 das separate R18-Prüfmodell. Nur modellierte
Mindestgebühr, keine allgemeine Bitcoin-Policy, Skript- oder Paketprüfung.
"""
import importlib.util
from decimal import Decimal
from pathlib import Path

from test_framework.blocktools import create_block, create_coinbase, add_witness_commitment
from test_framework.messages import CBlock, CTransaction, from_hex
from k1wallet import GENESIS, SPONSOR, w1, _w1_delivery


def prev(i):
    return f"{i.prevout.hash:064x}", i.prevout.n


def output(o):
    return {"value": o.nValue, "spk": o.scriptPubKey.hex()}


def decoded(t):
    vin = [{"txid": prev(i)[0], "vout": prev(i)[1], "sequence": i.nSequence} for i in t.vin]
    if t.vin[0].prevout.hash == 0:
        vin = [{"coinbase": t.vin[0].scriptSig.hex()}]
    for i, item in enumerate(vin):
        item["sequence"] = t.vin[i].nSequence
        if "coinbase" not in item:
            item["scriptSig"] = dict(hex=t.vin[i].scriptSig.hex())
        if t.wit.vtxinwit:
            item["txinwitness"] = [v.hex() for v in t.wit.vtxinwit[i].scriptWitness.stack]
    return dict(txid=t.txid_hex, hash=t.wtxid_hex, version=t.version, locktime=t.nLockTime, vin=vin,
                vout=[dict(n=n, value=Decimal(o.nValue)/100000000,
                           scriptPubKey={"hex": o.scriptPubKey.hex()}) for n, o in enumerate(t.vout)])


class LocalModel:
    def __init__(self, auth, traeger="K1"):
        assert traeger in ("K1", "W1")
        self.traeger = traeger
        spec = importlib.util.spec_from_file_location("offline_k1", Path(__file__).resolve().parents[1]/"k1v12_codex.py")
        self.k1 = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.k1)
        self.k1.GEN = bytes.fromhex(GENESIS)[::-1]
        self.profile = dict(auth=auth, aktivierung=109, klasse_f=False, keypath_off=None)
        self.paths = {GENESIS: [GENESIS]}
        self.utxo = {GENESIS: {}}
        self.blocks = {}
        self.history = {}
        self.banned = set()
        self.pool = {}
        self.hidden = -1
        self.tip = GENESIS

    def getblockchaininfo(self):
        return dict(chain="regtest", blocks=self.getblockcount(), bestblockhash=self.tip)

    def getblockcount(self):
        return len(self.paths[self.tip])-1

    def getbestblockhash(self):
        return self.tip

    def getblockhash(self, height):
        return self.paths[self.tip][height]

    def getblock(self, bh, verbosity):
        assert verbosity == 2
        return self.blocks[bh]

    def getrawmempool(self):
        return list(self.pool)

    def getrawtransaction(self, tid, verbose):
        assert verbose
        return decoded(self.pool[tid])

    def k1sethidehistory(self, height):
        self.hidden = height

    def gettxout(self, txid, n, include_mempool):
        if include_mempool and any(prev(i) == (txid, n) for t in self.pool.values() for i in t.vin):
            return None
        entry = self.utxo[self.tip].get((txid, n))
        if entry:
            o, h, cb = entry
            return dict(value=Decimal(o.nValue)/100000000, bestblock=self.tip,
                        confirmations=self.getblockcount()-h+1, coinbase=cb,
                        scriptPubKey={"hex": o.scriptPubKey.hex()})
        return None

    def evaluate(self, t, parent, coins, relay=False):
        if not all(prev(i) in coins for i in t.vin):
            return "missing-inputs"
        spent = [coins[prev(i)] for i in t.vin]
        tx = dict(version=t.version, locktime=t.nLockTime,
                  ins=[dict(txid=i.prevout.hash.to_bytes(32, "little").hex(), vout=i.prevout.n,
                            sequence=i.nSequence) for i in t.vin],
                  outs=list(map(output, t.vout)),
                  witness=[[x.hex() for x in w.scriptWitness.stack] for w in t.wit.vtxinwit]
                          or [[] for _ in t.vin])
        blocks = {h: self.history[bh] for h, bh in enumerate(self.paths[parent])
                  if h and h != self.hidden}
        v = dict(typ="tx", tx=tx, hoehe=len(self.paths[parent]), profil=self.profile,
                 spent=[output(s[0]) for s in spent], coin_hoehen=[s[1] for s in spent],
                 bloecke=blocks)
        if self.traeger == "W1":
            v["bloecke"] = {str(h): data for h, data in blocks.items()}
            for i, coin in enumerate(spent):
                if coin[0].scriptPubKey[:2] == b"\x51\x20":
                    # Im Test nur P2TR-Key-Path mit W1-Annex.
                    code = w1.pruefe_vektor(dict(v, typ="traeger", idx=i))["code"]
                    if code != "OK":
                        return code
            result = w1.pruefe_vektor(v)
        else:
            result = self.k1.pruefe_vektor(v)
        if result["urteil"] != "VALID":
            code = next(x for x in result["codes"] if x not in (None, "OK"))
            return "k1-"+code.lower().replace("_", "-")
        fee = sum(s[0].nValue for s in spent)-sum(o.nValue for o in t.vout)
        if relay and fee < t.get_vsize():
            return "min relay fee not met"
        if fee < 0:
            return "negative-fee"
        return None

    @staticmethod
    def apply(t, coins, h, cb=False):
        if not cb:
            for i in t.vin:
                del coins[prev(i)]
        for n, out in enumerate(t.vout):
            coins[t.txid_hex, n] = out, h, cb

    def testmempoolaccept(self, raw):
        view = self.utxo[self.tip].copy()
        answers = []
        for item in raw:
            t = from_hex(CTransaction(), item)
            reason = self.evaluate(t, self.tip, view, relay=True)
            if reason:
                answers.append({"allowed": False, "reject-reason": reason})
                break
            self.apply(t, view, self.getblockcount()+1)
            answers.append(dict(allowed=True))
        return answers

    def sendrawtransaction(self, raw):
        assert self.testmempoolaccept([raw])[0]["allowed"]
        t = from_hex(CTransaction(), raw)
        self.pool[t.txid_hex] = t
        return t.txid_hex

    def submitpackage(self, raw):
        view = self.utxo[self.tip].copy()
        txs = [from_hex(CTransaction(), item) for item in raw]
        fee = 0
        for t in txs:
            reason = self.evaluate(t, self.tip, view)
            if reason:
                return dict(package_msg=reason)
            fee += sum(view[prev(i)][0].nValue for i in t.vin) - sum(o.nValue for o in t.vout)
            self.apply(t, view, self.getblockcount()+1)
        if fee < sum(t.get_vsize() for t in txs):
            return dict(package_msg="min relay fee not met")
        for t in txs:
            self.pool[t.txid_hex] = t
        return dict(package_msg="success")

    def choose(self):
        candidate = max((x for x in self.paths if self.banned.isdisjoint(self.paths[x])),
                        key=lambda x: (len(self.paths[x]), x == self.tip))
        if candidate != self.tip:
            self.tip = candidate
            self.pool = {tid: t for tid, t in self.pool.items()
                         if not self.evaluate(t, self.tip, self.utxo[self.tip])}

    def invalidateblock(self, block):
        self.banned.add(block)
        self.choose()

    def reconsiderblock(self, block):
        self.banned.discard(block)
        self.choose()

    def submitblock(self, raw):
        b = from_hex(CBlock(), raw)
        parent, bh = f"{b.hashPrevBlock:064x}", b.hash_hex
        path = self.paths[parent]
        h = len(path)
        view = self.utxo[parent].copy()
        for i, t in enumerate(b.vtx):
            if i:
                reason = self.evaluate(t, parent, view)
                if reason:
                    return reason
            self.apply(t, view, h, not i)
        self.paths[bh] = path+[bh]
        self.utxo[bh] = view
        self.blocks[bh] = dict(height=h, hash=bh, previousblockhash=parent, nTx=len(b.vtx),
                               merkleroot=f"{b.hashMerkleRoot:064x}",
                               tx=list(map(decoded, b.vtx)))
        self.history[bh] = [dict(coinbase=not i, outs=list(map(output, t.vout)))
                            for i, t in enumerate(b.vtx)]
        if self.traeger == "W1":
            delivery = _w1_delivery(self.blocks[bh])
            assert w1.history(delivery)[0] == "OK"
            self.history[bh] = delivery
        self.choose()

    def mine(self, ids):
        return self._mine([self.pool[i] for i in ids])

    def mine_raw(self, raw):
        return self._mine([from_hex(CTransaction(), item) for item in raw])

    def _mine(self, txs):
        h = self.getblockcount()+1
        b = create_block(int(self.tip, 16), create_coinbase(h, script_pubkey=SPONSOR),
                         ntime=1800000000+len(self.blocks), txlist=txs)
        add_witness_commitment(b)
        b.solve()
        reason = self.submitblock(b.serialize().hex())
        assert reason is None, reason
        return b.hash_hex
