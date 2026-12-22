"""K1 v1.2.1 und W1 v1.2 / S. Labor-Wallet für synthetische Regtest-Coins, kein Echtgeld.

Der lokale Node ist die Vertrauensquelle für vollständige aktive Blöcke.
Das externe Schlüsselmaterial bleibt beim Aufrufer. Journal und Quittung
modellieren zwei Speicher, keinen Schutz gegen gemeinsamen Datenverlust.
Nur Unix, ein lokaler Schreiber (flock), kein verteilter Sperrdienst.
"""
import fcntl
import hmac
import importlib.util
import json
import os
import sys
import tempfile
import time
from contextlib import contextmanager
from copy import deepcopy
from decimal import Decimal
from hashlib import sha256
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, os.environ.get("K1_REF_DIR", str(HERE.parents[1] / "k1v12")))
import ref

GENESIS = "0f9188f13cb7b2c71f2a335e3a4fc328bf5beb436012afca590b1a11466e2206"
ANCHOR = bytes.fromhex("51024e73")
TRUE = b"\x51"
SPONSOR = b"\x00\x20" + sha256(TRUE).digest()
PARTS = ((11, 0), (10, 2), (9, 6), (9, 7))


class Blocked(Exception):
    """Erwartete Freigabesperre, ohne vertrauliche Nutzdaten."""


def need(ok, reason="PLAN_UNGUELTIG"):
    if not ok:
        raise Blocked(reason)


def encode(x):
    return json.dumps(x, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def sats(v):
    n = Decimal(str(v))*100000000
    need(n == int(n))
    return int(n)


def point(txid, vout):
    return f"{txid}:{vout}"


def split(key):
    txid, index = key.split(":")
    return txid, int(index)


def inp(key):
    txid, index = split(key)
    return bytes.fromhex(txid)[::-1], index, 0xfffffffd


def txid(tx):
    return ref.sha(ref.sha(tx.base()))[::-1].hex()


def atomic(path, content):
    fd, name = tempfile.mkstemp(dir=path.parent, prefix=".k1-")
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(content)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(name, path)
        directory = os.open(path.parent, os.O_RDONLY)
        try:
            os.fsync(directory)
        finally:
            os.close(directory)
    finally:
        if os.path.exists(name):
            os.unlink(name)


class Journal:
    """Jede Revision wird separat quittiert. Bei Teil-Commit gesperrt bleiben."""
    def __init__(self, path, key):
        self.path = Path(path)
        self.head = self.path.with_suffix(".head")
        self.lock = self.path.with_suffix(".lock")
        need(len(key) == 32 and self.path.suffix == ".json", "SYNC_FEHLT")
        self.key = key

    @contextmanager
    def exclusive(self):
        with self.lock.open("a+b") as f:
            fcntl.flock(f, fcntl.LOCK_EX)
            yield

    def read(self):
        try:
            raw = self.path.read_bytes()
            mac = hmac.digest(self.key, raw, "sha256")
            need(hmac.compare_digest(self.head.read_bytes(), mac), "SYNC_FEHLT")
            return json.loads(raw)
        except (OSError, ValueError) as err:
            raise Blocked("SYNC_FEHLT") from err

    def save(self, s, event, **info):
        s["revision"] += 1
        item = dict(n=s["revision"], event=event, prev=s["last"], **info)
        s["log"].append(item)
        s["last"] = sha256(encode(item)).hexdigest()
        raw = encode(s)
        atomic(self.path, raw)
        atomic(self.head, hmac.digest(self.key, raw, "sha256"))


def _isolated(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.GEN = bytes.fromhex(GENESIS)[::-1]
    return module


def _annex_entries(block):
    # W1 §4. Historische Erkennung nur nach Form, keine erneute
    # Signaturprüfung und keine Zuordnung über die Träger-TXID.
    return [(st[1][5:37], st[1][37:]) for tx in block if not tx.is_coinbase()
            for st in tx.wit if len(st) == 2 and len(st[0]) == 64
            and len(st[1]) == 45 and st[1].startswith(b"\x50QDW1")]


# Eigener Namensraum für den gemeinsamen Prüfcode. Die K1-Domäne bleibt
# auch bei gleichzeitig geöffneten K1- und W1-Journalen unverändert.
ref.GEN = bytes.fromhex(GENESIS)[::-1]
wref = _isolated("wallet_w1", ref.__file__)
wref.DOMAIN = "QDW1"
wref.ist_k1 = lambda spk, prof: len(spk) == 34 and spk[:2] == b"\x5f\x20"
wref.eintraege = _annex_entries
w1 = _isolated("history_w1", HERE.parent / "w1" / "w1_ref.py")


def w1_registration(inputs, outs):
    """Synthetische P2TR-Träger. Je Input (Outpoint, sat, Output-Skalar, Annex)."""
    need(inputs and len({i[0] for i in inputs}) == len(inputs))
    tx = wref.Tx([inp(key) for key, *_ in inputs], outs)
    spent = [(amount, b"\x51\x20"+ref.pubkey(sk)) for _, amount, sk, _ in inputs]
    need(0 <= sum(v for v, _ in outs) <= sum(v for v, _ in spent))
    vl, *parts = ref.felder_roh(tx, spent)
    base = b"\x00\x00"+vl+b"".join(map(ref.sha, parts))+b"\x01"
    for idx, (_, _, sk, annex) in enumerate(inputs):
        need(len(annex) == 45 and annex.startswith(b"\x50QDW1"), "TRAEGER")
        msg = ref.tagged("TapSighash", base+ref.u32(idx)+ref.sha(b"\x2d"+annex))
        sig = ref.schnorr_sign(msg, sk, bytes(32))
        need(ref.schnorr_verify(msg, spent[idx][1][2:], sig), "SIGNATUR")
        tx.wit[idx] = [sig, annex]
    return tx


def _w1_delivery(block):
    """Vollständiges getblock(…,2) des lokalen Regtest-Nodes, W1 §5."""
    txs = []
    for t in block["tx"]:
        ins, witness = [], []
        for i in t["vin"]:
            if "coinbase" in i:
                tid, n, script = "00"*32, 0xffffffff, i["coinbase"]
            else:
                tid, n = bytes.fromhex(i["txid"])[::-1].hex(), i["vout"]
                script = i["scriptSig"]["hex"]
            ins.append(dict(txid=tid, vout=n, sequence=i["sequence"], scriptSig=script))
            witness.append(i.get("txinwitness", []))
        outs = [dict(value=sats(o["value"]), spk=o["scriptPubKey"]["hex"]) for o in t["vout"]]
        txs.append(dict(version=t["version"], locktime=t["locktime"], ins=ins,
                        outs=outs, witness=witness))
    return dict(tx_root=bytes.fromhex(block["merkleroot"])[::-1].hex(), txs=txs)


def subtree(D, seed, depth, index, ref):
    """Ein Teilbaum nur aus dem zugehörigen Samen. Speicher enthält keine x."""
    left = index << depth
    tag = sha256((ref.DOMAIN+"/step").encode()).digest()*2
    steps = [ref.u16(i) for i in range(512, 0, -1)]
    leaves = []
    for j in range(left, left+(1 << depth)):
        context = D+ref.u16(j)
        x = hmac.digest(seed, (ref.DOMAIN+"/tail").encode()+context, "sha256")
        state = sha256(tag+context)
        for step in steps:
            h = state.copy()
            h.update(step+x)
            x = h.digest()
        leaves.append(ref.H("leaf", context, x))
    tree = [leaves]
    for k in range(depth):
        row = tree[-1]
        # left zählt Blätter, i zählt Knoten auf der aktuellen Ebene.
        base = left >> (k+1)
        tree.append([ref.H("node", D, ref.u8(k), ref.u16(base+i//2), row[i], row[i+1])
                     for i in range(0, len(row), 2)])
    return tree


class Keys:
    """Getrennte Testquellen. Die kalte Quelle ist nur zur Probe/Reserve nötig."""
    def __init__(self, signing, regular, reserve, traeger="K1"):
        need(traeger in ("K1", "W1"), "PROFIL")
        self.traeger = traeger
        self.ref = wref if traeger == "W1" else ref
        self.prefix = "5f20" if traeger == "W1" else "6020"
        self.signing, self.regular, self.reserve = signing, regular, reserve
        self.cache = {}
        self.history_request = None

    def _tree(self, name, D, idx):
        seed = (self.reserve if idx == 3 else self.regular).get(name)
        need(seed is not None and len(seed) == 32, "VERLUST")
        key = (D, idx, ref.sha(seed))
        if key not in self.cache:
            self.cache[key] = subtree(D, seed, *PARTS[idx], self.ref)
        return self.cache[key]

    def provision(self, name, e0, k):
        ref = self.ref
        need(name in self.signing and 24 <= k <= 142 and 0 <= e0 < 2**32)
        need(self.regular is not self.reserve and self.regular.get(name) != self.reserve.get(name),
             "TRENNUNG_FEHLT")
        P = ref.pubkey(self.signing[name])
        D = ref.ctx(P, e0, k)
        roots = [self._tree(name, D, i)[-1][0] for i in range(4)]
        _, _, N = self.combine(D, roots)
        desc = dict(name=name, e0=e0, k=k, P=P.hex(), D=D.hex(),
                    parts=[v.hex() for v in roots], N=N.hex(),
                    spk=self.prefix+ref.H("root", D, N).hex(), role="S")
        self.probe(desc, False)
        self.probe(desc, True)
        msg = ref.H("probe", D, N)
        sig = ref.schnorr_sign(msg, self.signing[name], bytes(32))
        need(ref.schnorr_verify(msg, P, sig), "VERLUST")
        return desc

    def combine(self, D, roots):
        ref = self.ref
        a, b, c, d = roots
        cd = ref.H("node", D, ref.u8(9), ref.u16(3), c, d)
        bcd = ref.H("node", D, ref.u8(10), ref.u16(1), b, cd)
        return cd, bcd, ref.H("node", D, ref.u8(11), ref.u16(0), a, bcd)

    def probe(self, desc, cold):
        """Rekonstruiert den eigenen Bereich, vom anderen nur Sicherungswurzeln."""
        ref = self.ref
        name = desc["name"]
        need(name in self.signing, "VERLUST")
        P = ref.pubkey(self.signing[name])
        D = ref.ctx(P, desc["e0"], desc["k"])
        need(desc["role"] == "S" and P.hex() == desc["P"] and D.hex() == desc["D"], "VERLUST")
        roots = []
        for i in range(4):
            if (i == 3) == cold:
                roots.append(self._tree(name, D, i)[-1][0])
            else:
                need(desc["parts"][i] is not None, "VERLUST")
                roots.append(bytes.fromhex(desc["parts"][i]))
        cd, bcd, N = self.combine(D, roots)
        need(N.hex() == desc["N"] and self.prefix+ref.H("root", D, N).hex() == desc["spk"], "VERLUST")
        return roots, cd, bcd

    def opening(self, desc, e):
        ref = self.ref
        pos = ref.position_k1(e-desc["e0"])
        need(pos is not None, "POSITION")
        j, r = pos
        name, D = desc["name"], bytes.fromhex(desc["D"])
        idx = next(i for i, (depth, n) in enumerate(PARTS) if j >> depth == n)
        roots, cd, bcd = self.probe(desc, idx == 3)
        tree = self._tree(name, D, idx)
        local = j - (PARTS[idx][1] << PARTS[idx][0])
        path = [level[(local >> k) ^ 1] for k, level in enumerate(tree[:-1])]
        a, b, c, d = roots
        path.extend(([bcd], [cd, a], [d, b, a], [c, b, a])[idx])
        seed = (self.reserve if idx == 3 else self.regular)[name]
        x = hmac.digest(seed, (ref.DOMAIN+"/tail").encode()+D+ref.u16(j), "sha256")
        for t in range(512, r, -1):
            x = ref.H("step", D, ref.u16(j), ref.u16(t), x)
        need(ref.wurzel(D, j, ref.chain_down(D, j, r, x), path).hex() == desc["N"], "VERLUST")
        return x, path


def as_ref(tx):
    ins = [(bytes(32), 0xffffffff, 0)] if "coinbase" in tx["vin"][0] else [
        (bytes.fromhex(i["txid"])[::-1], i["vout"], i["sequence"]) for i in tx["vin"]]
    return ref.Tx(ins, [(sats(o["value"]), bytes.fromhex(o["scriptPubKey"]["hex"]))
                        for o in tx["vout"]], tx["version"], tx["locktime"],
                  wit=[[bytes.fromhex(x) for x in i.get("txinwitness", [])] for i in tx["vin"]])


class Wallet:
    """Nur A-C aus eigenen S-Coins. Keine allgemeine Exportfunktion für C."""
    def __init__(self, node, journal, keys, device, auth="D", activation=0, create=False,
                 budget_tx=131072, budget_block=524288, *, traeger="K1", block_submit=None):
        need(traeger == keys.traeger and traeger in ("K1", "W1"), "PROFIL")
        self.ref, self.traeger = keys.ref, traeger
        self.block_submit = block_submit
        self.node, self.store, self.keys, self.device = node, journal, keys, device
        need(node.getblockhash(0) == GENESIS and node.getblockchaininfo()["chain"] == "regtest",
             "NETZ")
        need(auth in ("D", "M") and activation >= 0)
        self.profile = dict(auth=auth, aktivierung=activation, budget_tx=budget_tx,
                            budget_block=budget_block)
        self.prof = self.ref.Profil(**self.profile)
        self.profile["traeger"] = traeger
        if self.prof.extended:
            self.profile.update(spend_window=self.prof.spend_window, period_modulus=self.ref.PERIOD_MODULUS_K1_M,
                                witness_format="457+64")
        self.hidden = set()  # Wallet-Testansicht, unabhängig von k1sethidehistory
        self.hook = lambda stage: None  # Testgrenzen, keinerlei Witness-Daten
        self.cache = {}
        self.history_request = None
        self.history_status = None
        self._retry_after = {}
        with journal.exclusive():
            if create:
                need(not journal.path.exists() and not journal.head.exists(), "SYNC_FEHLT")
                s = dict(version=1, genesis=GENESIS, profile=self.profile, device=device,
                         generation=1, revision=0, last="0"*64, log=[], tip=None,
                         height=-1, branch={}, addresses={}, coins={}, orders={}, locks={})
                journal.save(s, "NEU")
            s = journal.read()
            self.generation = s["generation"]
            self._verify(s)

    def _verify(self, s):
        need(s["genesis"] == GENESIS and s["version"] == 1 and dict({"traeger": "K1"}, **s["profile"]) == self.profile
             and self.ref.GEN == bytes.fromhex(GENESIS)[::-1] and self.ref.DOMAIN == "QD"+self.traeger, "PROFIL")
        need(s["device"] == self.device and s["generation"] == self.generation, "SYNC_FEHLT")

    @contextmanager
    def session(self):
        with self.store.exclusive():
            s = self.store.read()
            self._verify(s)
            yield s

    def handover(self, new_device):
        with self.session() as s:
            need(new_device and self.device != new_device)
            s["generation"] += 1
            s["device"] = new_device
            self.store.save(s, "GERAETEWECHSEL")

    def _stable(self, s):
        need(self.node.getbestblockhash() == s["tip"], "TIP_GEWECHSELT")

    def _block(self, blockhash):
        if blockhash not in self.cache:
            try:
                block = self.node.getblock(blockhash, 2)
            except Exception as exc:
                if not self.prof.extended or getattr(exc, "error", {}).get("code") != -1:
                    raise
                if not exc.error.get("message", "").startswith("Block not available"):
                    self.history_status = "LOKALER_LESEFEHLER"
                    raise Blocked("LOKALER_LESEFEHLER") from exc
                self._request_history(blockhash)
                raise Blocked("HISTORIE_FEHLT") from exc
            need(block["hash"] == blockhash and block["nTx"] == len(block["tx"]), "HISTORIE_FEHLT")
            if self.history_request and self.history_request[0] == blockhash:
                self.history_request = None
                self.history_status = "GELIEFERT"
            self.cache[blockhash] = block
        return self.cache[blockhash]

    def _request_history(self, blockhash):
        """Use the local Core node to retrieve and verify the block. Retry on a later check."""
        now = time.monotonic()
        last_hash, retry_at, last_peer = self.history_request or (None, 0, None)
        if now < retry_at:
            return
        peers = sorted(p["id"] for p in self.node.getpeerinfo() if int(p["services"], 16) & 9 == 9)
        if not peers:
            self.history_status = "KEIN_ARCHIVPEER"
            return
        peer = next((p for p in peers if last_hash != blockhash or last_peer is None or p > last_peer), peers[0])
        self.history_request = (blockhash, now + 30, peer)
        try:
            self.node.getblockfrompeer(blockhash, peer)
            self.history_status = "LIEFERUNG_AUSSTEHEND"
        except Exception as exc:
            if type(exc).__name__ != "JSONRPCException":
                raise
            self.history_status = "ABRUF_FEHLER"

    def _sync(self, s):
        """Aktiven Zweig ab Wallet-Geburt verfolgen, auch nach Rücknahme von C."""
        info = self.node.getblockchaininfo()
        p, tip = info["blocks"], info["bestblockhash"]
        branch = s["branch"]
        start = min((d["birth"] for d in s["addresses"].values()), default=p+1)
        fork = min(p, s["height"])
        while fork >= start and branch.get(str(fork)) != self.node.getblockhash(fork):
            fork -= 1
        if s["tip"] and fork < s["height"] and s["addresses"]:
            s["reorg"] = dict(old=s["tip"], new=tip, common=fork)
        for h in list(branch):
            if int(h) > fork:
                del branch[h]
        for h in range(max(start, fork+1), p+1):
            branch[str(h)] = self.node.getblockhash(h)
        if s["tip"] != tip:
            for order in s["orders"].values():
                # Auch für gerade nicht ausgewählte Aufträge nie eine alte
                # Freigabe am neuen Tip anzeigen. Versand prüft immer neu.
                if order.get("checked_tip") != tip:
                    order.update(scan="UNCHECKED", reason="NEUPRUEFUNG", window={}, ordinals=[])
                    if order["state"] == "FREIGABEBEREIT":
                        order["state"] = "ANMELDUNG_GESENDET"
        s.update(height=p, tip=tip, active=p >= self.prof.aktivierung)
        owned = {d["spk"]: name for name, d in s["addresses"].items()}
        coins = s["coins"]
        for c in coins.values():
            c.update(state="ZWEIGFREMD", coin_h=None, block=None, spent=None)
        for h in range(start, p+1):
            bh = branch[str(h)]
            for tx in self._block(bh)["tx"]:
                for i in tx["vin"]:
                    if "txid" in i:
                        c = coins.get(point(i["txid"], i["vout"]))
                        if c and c["coin_h"] is not None:
                            c.update(state="AUSGEGEBEN", spent=tx["txid"])
                for out in tx["vout"]:
                    name = owned.get(out["scriptPubKey"]["hex"])
                    if name is None:
                        continue
                    key = point(tx["txid"], out["n"])
                    desc = s["addresses"][name]
                    desc.setdefault("first", key)
                    coins[key] = dict(name=name, value=sats(out["value"]), state="BESTAETIGT",
                                      coin_h=h, block=bh, spent=None, reused=desc["first"] != key)
        # Sicht auf unbestätigte Zahlungen separat halten. Ein Mempool-
        # Spend löscht den bestätigten Coin nicht. RPC-Fehler sperren
        # den Übergang, etwa bei einer Änderung während der Abfrage.
        for tid in self.node.getrawmempool():
            pending = self.node.getrawtransaction(tid, True)
            for out in pending["vout"]:
                name = owned.get(out["scriptPubKey"]["hex"])
                if name is None:
                    continue
                key = point(tid, out["n"])
                if key in coins and coins[key]["coin_h"] is not None:
                    continue
                desc = s["addresses"][name]
                desc.setdefault("first", key)
                coins[key] = dict(name=name, value=sats(out["value"]), state="UNBESTAETIGT",
                                  coin_h=None, block=None, spent=None, reused=desc["first"] != key)
        for order in s["orders"].values():
            if order["state"] == "ABGESCHLOSSEN" and not all(
                    coins[key]["spent"] == order["txid"] for key in order["plan"]["inputs"]):
                order.update(state="OFFENGELEGT" if order["disclosed"] else "RESERVIERT",
                             transport="UNBEKANNT")
        self._stable(s)

    def sync(self):
        with self.session() as s:
            self._sync(s)
            self.store.save(s, "ABGLEICH")
            return deepcopy(s["coins"])

    def _issue(self, s, name, e0, k, role):
        need(s["active"], "INAKTIV")
        need(name not in s["addresses"], "WIEDERVERWENDUNG")
        desc = self.keys.provision(name, e0, k)
        need(all(d["P"] != desc["P"] for d in s["addresses"].values()), "WIEDERVERWENDUNG")
        desc.update(birth=s["height"]+1, usage=role)
        s["addresses"][name] = desc
        return bytes.fromhex(desc["spk"])

    def receive(self, name, e0, k):
        with self.session() as s:
            self._sync(s)
            spk = self._issue(s, name, e0, k, "EMPFANG")
            self._stable(s)
            self.store.save(s, "ERSTELLT", name=name)
            return spk

    @staticmethod
    def _payment(s, order):
        plan = order["plan"]
        need(sha256(encode(plan)).hexdigest() == order["binding"])
        desc = [s["addresses"][s["coins"][key]["name"]] for key in plan["inputs"]]
        need(all(d["role"] == "S" for d in desc), "KLASSE")
        spent = [(s["coins"][key]["value"], bytes.fromhex(d["spk"]))
                 for key, d in zip(plan["inputs"], desc)]
        tx = ref.Tx([inp(k) for k in plan["inputs"]],
                    [(v, bytes.fromhex(script)) for v, script in plan["outs"]], plan["version"])
        need(txid(tx) == order["txid"])
        return tx, spent, desc

    def entry(self, a, marker):
        if self.traeger == "W1":
            return b"\x50QDW1"+a+marker
        return ref.entry_spk(a, marker)

    def _authorizations(self, s, order):
        ref = self.ref
        tx, spent, desc = self._payment(s, order)
        e = order["plan"]["e"]
        rows = []
        costs = {}
        for d in desc:
            x, path = self.keys.opening(d, e)
            prog = bytes.fromhex(d["spk"])[2:]
            a, marker, cost = ref.auth(self.prof.auth, prog, e, x, tx, spent)
            costs[prog, e, x] = cost
            rows.append((x, path, prog, a, marker))
        need(sum(costs.values()) <= min(self.prof.budget_tx, self.prof.budget_block), "BUDGET")
        pairs = [self.entry(a, marker).hex() for _, _, _, a, marker in rows]
        need(order.get("pairs", pairs) == pairs)
        return tx, spent, desc, rows, pairs

    def _sponsor(self, key):
        out = self.node.gettxout(*split(key), True)
        need(out and out["confirmations"] >= (100 if out["coinbase"] else 1)
             and out["scriptPubKey"]["hex"] == SPONSOR.hex()
             and sats(out["value"]) > 30000, "MITTEL_FEHLEN")
        return sats(out["value"])

    def reserve(self, oid, inputs, e, dest, amount, fee, *, approve=False,
                change=None, anchor=False, sponsor=None):
        """Ziel und sat ausdrücklich bestätigen. Change ist ein neuer Schlüsselname."""
        with self.session() as s:
            self._sync(s)
            need(s["active"], "INAKTIV")
            need(approve is True and type(amount) is int and amount > 0 and type(fee) is int
                 and type(e) is int and 0 <= e < 2**32 and inputs and len(set(inputs)) == len(inputs))
            need(isinstance(oid, str) and oid and oid not in s["orders"], "KONFLIKT")
            need(isinstance(dest, bytes) and dest and not dest.startswith(b"\x6a"))
            need(dest.hex() not in {d["spk"] for d in s["addresses"].values()}, "WIEDERVERWENDUNG")
            need(3*e >= self.prof.aktivierung and s["height"] < 3*e+2, "FENSTER")
            if anchor:
                need(sponsor and fee == 0, "MITTEL_FEHLEN")
                self._sponsor(sponsor)
            else:
                need(fee > 0 and sponsor is None, "MITTEL_FEHLEN")
            total = 0
            for key in inputs:
                coin = s["coins"].get(key)
                need(coin and coin["state"] == "BESTAETIGT", "COIN_FEHLT")
                need(not coin["reused"], "WIEDERVERWENDUNG")
                need(coin["coin_h"] < 3*e, "COIN_HOEHE")
                need(self.node.gettxout(*split(key), True) is not None, "KONFLIKT")
                d = s["addresses"][coin["name"]]
                need(d["role"] == "S", "KLASSE")
                lock = d["D"]+":"+str(e)
                need(lock not in s["locks"], "KONFLIKT")
                for old in s["orders"].values():
                    if key in old["plan"]["inputs"]:
                        # Konservativ bis zum Ende des alten Fensters warten.
                        old_e = old["plan"]["e"]
                        need(e > old_e and s["height"] >= 3*old_e+2+d["k"]+self.prof.spend_window, "PFAD_OFFEN")
                s["locks"][lock] = oid
                total += coin["value"]
            rest = total-amount-fee
            need(rest >= 0 and (rest == 0) == (change is None))
            outs = [(amount, dest)]
            if rest:
                need(isinstance(change, str) and change, "WECHSELGELD")
                outs.append((rest, self._issue(s, change, e, d["k"], "WECHSELGELD")))
                need(outs[-1][1] != dest)
            if anchor:
                outs.append((0, ANCHOR))
            version = 3 if anchor else 2
            plan = dict(inputs=list(inputs), e=e, outs=[[v, o.hex()] for v, o in outs],
                        version=version, sponsor=sponsor, fee=fee, approved=True)
            order = dict(plan=plan, binding=sha256(encode(plan)).hexdigest(),
                         txid=txid(ref.Tx([inp(i) for i in inputs], outs, version)),
                         state="RESERVIERT", disclosed=False, transport="LOKAL")
            order["pairs"] = self._authorizations(s, order)[-1]
            s["orders"][oid] = order
            self._stable(s)
            self.store.save(s, "RESERVIERT", oid=oid)
            return order["txid"]

    def carrier(self, oid):
        """Nur die öffentlichen Paare einem eigenen oder fremden Träger überlassen."""
        with self.session() as s:
            self._sync(s)
            o = s["orders"][oid]
            b = 3*o["plan"]["e"]
            need(s["active"] and b <= s["height"]+1 <= b+2, "FENSTER")
            for key in o["plan"]["inputs"]:
                c = s["coins"][key]
                need(c["state"] == "BESTAETIGT" and c["coin_h"] < b, "COIN_FEHLT")
                need(self.node.gettxout(*split(key), True) is not None, "KONFLIKT")
            self._stable(s)
            o.update(state="ANMELDUNG_GESENDET", announced=True)
            self.store.save(s, o["state"], oid=oid)
            return [bytes.fromhex(x) for x in o["pairs"]]

    def _inspect(self, s, oid):
        """WP9 und Versandtor getrennt. Rückgabe intern, noch keine Offenlegung."""
        self._sync(s)
        o = s["orders"][oid]
        plan, p = o["plan"], s["height"]
        e = plan["e"]
        b = 3*e
        tx, spent, desc, rows, _ = self._authorizations(s, o)
        ref = self.ref
        history, hashes, ordinals = {}, {}, []
        if not s["active"] or b < self.prof.aktivierung:
            return "INAKTIV", None
        low = max(b+2+d["k"] for d in desc)
        high = min(b+1+d["k"]+self.prof.spend_window for d in desc)
        # Vor Ablauf der drei Blöcke darf eine Fundstelle bereits angezeigt
        # werden. Eine positive Freigabe erfordert immer das gesamte Fenster.
        o.update(scan="OUTSIDE_WINDOW", window={}, ordinals=[])
        if self.prof.extended:
            local_end = min(b + 2 + d["k"] + self.prof.local_window for d in desc)
            o.update(local_end=local_end, last_valid_height=high+1, beyond_local=p+1 > local_end)
        if p > high:
            o["state"] = "ABGELAUFEN"
            return "FENSTER", None
        for h in range(b, min(p, b+2)+1):
            bh = self.node.getblockhash(h)
            if bh in self.hidden:
                o["scan"] = "HISTORY_UNAVAILABLE"
                return "HISTORIE_FEHLT", None
            try:
                block = self._block(bh)
                history[h] = [as_ref(t) for t in block["tx"]]
                if self.traeger == "W1":
                    code, pairs = w1.history(_w1_delivery(block))
                    need(code == "OK" and pairs == [a+t for a, t in ref.eintraege(history[h])],
                         "HISTORIE_FEHLT")
            except Blocked:
                self.cache.pop(bh, None)
                o["scan"] = "HISTORY_UNAVAILABLE"
                raise
            except Exception:
                self.cache.pop(bh, None)
                o["scan"] = "HISTORY_UNAVAILABLE"
                return "HISTORIE_FEHLT", None
            need(block["height"] == h and bh == s["branch"][str(h)], "TIP_GEWECHSELT")
            if h > b:
                need(block["previousblockhash"] == hashes[h-1], "TIP_GEWECHSELT")
            hashes[h] = bh
        self._stable(s)
        o["window"] = {str(h): bh for h, bh in hashes.items()}
        entries = [(3*i+h-b, a, t) for h, block in history.items()
                   for i, (a, t) in enumerate(ref.eintraege(block))]
        for x, _, prog, own, _ in rows:
            matches = []
            for ordinal, a, t in entries:
                if ref.H("scan", prog, ref.u32(e), x, a)[:8] == t:
                    if a != own:
                        o["scan"] = "CONFLICT"
                        return "BINDUNG_KONFLIKT", None
                    matches.append(ordinal)
            ordinals.append(matches[0] if matches else None)
        o["ordinals"] = ordinals
        if None in ordinals:
            if p >= b+2:
                o.update(scan="NO_ENTRY", state="ABGELAUFEN")
                return "ANMELDUNG_FEHLT", None
            return "FENSTER", None
        o["state"] = "ANMELDUNG_BESTAETIGT"
        if p < low:
            return "FENSTER", None
        o["scan"] = "READY"
        heights = []
        for key, d, (amount, spk) in zip(plan["inputs"], desc, spent):
            c = s["coins"][key]
            need(s["locks"][d["D"]+":"+str(e)] == oid, "KONFLIKT")
            need(c["state"] == "BESTAETIGT", "COIN_FEHLT")
            need(not c["reused"], "WIEDERVERWENDUNG")
            need(c["coin_h"] < b, "COIN_HOEHE")
            out = self.node.gettxout(*split(key), False)
            need(out and out["bestblock"] == s["tip"] and sats(out["value"]) == amount
                 and out["scriptPubKey"]["hex"] == spk.hex()
                 and p+1-out["confirmations"] == c["coin_h"], "COIN_FEHLT")
            if not self.node.gettxout(*split(key), True):
                need(o["txid"] in self.node.getrawmempool(), "KONFLIKT")
                return "IM_MEMPOOL", None
            heights.append(c["coin_h"])
        child = None
        if plan["sponsor"]:
            funding = self._sponsor(plan["sponsor"])
            child = ref.Tx([inp(point(o["txid"], len(tx.outs)-1)), inp(plan["sponsor"])],
                           [(funding-20000, SPONSOR)], 3, wit=[[], [TRUE]])
            o["child"] = txid(child)
        for i, (d, (x, path, _, a, _)) in enumerate(zip(desc, rows)):
            sig = ref.schnorr_sign(ref.sig_msg_ac(tx, i, spent, e, a),
                                   self.keys.signing[d["name"]], bytes(32))
            tx.wit[i] = ref.witness_stack_ac(bytes.fromhex(d["P"]), d["e0"], d["k"],
                                            e, ordinals[i], x, path, sig, extended=self.prof.extended)
        codes, cost = ref.pruefe_tx(tx, spent, heights, p+1, history, self.prof)
        need(codes == [ref.OK]*len(rows) and cost <= self.prof.budget_block)
        self._stable(s)
        return "BEREIT", [tx, child] if child else [tx]

    def _gate(self, s, oid):
        o = s["orders"][oid]
        o.update(scan="UNCHECKED", window={}, ordinals=[],
                 state="ANMELDUNG_GESENDET" if o.get("announced") else "RESERVIERT")
        try:
            reason, bundle = self._inspect(s, oid)
        except Blocked as exc:
            reason, bundle = str(exc), None
        except Exception as exc:
            # RPC-Ausfälle nie als Freigabe interpretieren, keine RPC-Daten loggen.
            if not isinstance(exc, OSError) and type(exc).__name__ != "JSONRPCException":
                raise
            reason, bundle = "HISTORIE_FEHLT", None
        o.update(reason=reason, checked_tip=s["tip"])
        if reason == "BEREIT":
            o["state"] = "FREIGABEBEREIT"
        if o["disclosed"] and o["state"] != "ABGELAUFEN":
            o["state"] = "OFFENGELEGT"
        if reason == "IM_MEMPOOL":
            o["transport"] = reason
        elif o["transport"] in ("IM_MEMPOOL", "BESTAETIGT"):
            o["transport"] = "ENTFERNT"
        if all(s["coins"][key]["spent"] == o["txid"] for key in o["plan"]["inputs"]):
            o.update(state="ABGESCHLOSSEN", transport="BESTAETIGT")
        o["conflict"] = reason in ("BINDUNG_KONFLIKT", "KONFLIKT")
        if any(s["coins"][key]["spent"] not in (None, o["txid"]) for key in o["plan"]["inputs"]):
            o.update(conflict=True, reason="KONFLIKT")
            bundle = None
        return bundle

    def check(self, oid):
        with self.session() as s:
            self._gate(s, oid)
            self.store.save(s, "PRUEFUNG", oid=oid, reason=s["orders"][oid]["reason"])
            return deepcopy(s["orders"][oid])

    def _deliver(self, oid, method, expected=None):
        with self.session() as s:
            bundle = self._gate(s, oid)
            o = s["orders"][oid]
            if not bundle:
                self.store.save(s, "GESPERRT", oid=oid, reason=o["reason"])
                raise Blocked(o["reason"])
            if method == "auto" and self.block_submit is not None:
                need(len(bundle) == 1, "PAKET_AUSSTEHEND")
                method = "generateblock"
            if method == "auto":
                # Core 32 prüft bei testmempoolaccept die Mindestgebühr einzeln.
                # Nur submitpackage bewertet die Gebühr von Elternteil und Kind zusammen.
                method = "submitpackage" if o["plan"]["sponsor"] else "testmempoolaccept"
            raw = [t.full().hex() for t in bundle]
            ids = [txid(t) for t in bundle]
            wids = [ref.sha(ref.sha(t.full()))[::-1].hex() for t in bundle]
            need(expected is None or expected == wids, "NEUE_PRUEFUNG")
            self.hook("before_commit")
            self._stable(s)
            o.update(disclosed=True, state="OFFENGELEGT", transport="UNBEKANNT", wtxids=wids)
            self.store.save(s, "OFFENGELEGT", oid=oid, method=method, tip=s["tip"], wtxids=wids)
            self.hook("after_commit")
            need(self.store.read()["revision"] == s["revision"], "SYNC_FEHLT")
            self._stable(s)
            # Der Schreiber bleibt bis zum RPC-Ergebnis exklusiv. Ein Abbruch
            # nach dem Commit lässt den monotonen Offenlegungsfakt intakt.
            if method == "generateblock":
                blockhash = self.block_submit(raw)
                need(self.node.getbestblockhash() == blockhash, "TIP_GEWECHSELT")
                block = self._block(blockhash)
                need(any(t["txid"] == ids[0] and t["hash"] == wids[0] for t in block["tx"]),
                     "RPC_ANTWORT")
                o.update(block=blockhash, transport="BESTAETIGT")
            elif method == "testmempoolaccept":
                result = self.node.testmempoolaccept(raw)
                ok = len(result) == len(raw) and all(t.get("allowed") for t in result)
                o["policy"] = [t.get("reject-reason", t.get("package-error", "OK" if
                                t.get("allowed") else "UNGEPRUEFT")) for t in result]
                o["transport"] = "LOKAL" if ok else "ABGELEHNT"
            else:
                if method == "sendrawtransaction":
                    need(len(raw) == 1)
                    need(self.node.sendrawtransaction(raw[0]) == ids[0], "RPC_ANTWORT")
                else:
                    need(method == "submitpackage" and len(raw) == 2)
                    result = self.node.submitpackage(raw)
                    o["package"] = result["package_msg"]
                pool = set(self.node.getrawmempool())
                o["admitted"] = [tid in pool for tid in ids]
                o["transport"] = "IM_MEMPOOL" if o["admitted"][0] else "UNBEKANNT"
            # A local dry run or a partial package is never a retry mandate.
            if (self.prof.extended and method in ("sendrawtransaction", "submitpackage")
                    and all(o["admitted"]) and all(
                        self.node.getrawtransaction(tid, True)["hash"] == wid for tid, wid in zip(ids, wids))):
                o["retry_receipt"] = dict(binding=o["binding"], wtxids=list(wids))
            self.store.save(s, "RPC_ERGEBNIS", oid=oid, method=method, transport=o["transport"])
            return deepcopy(o)

    def send(self, oid, *, test_only=False):
        first = self._deliver(oid, "testmempoolaccept" if test_only else "auto")
        if test_only or first["plan"]["sponsor"] or first["transport"] != "LOKAL":
            return first
        return self._deliver(oid, "sendrawtransaction", first["wtxids"])

    def rebroadcast_pending(self):
        """One wallet maintenance pass. Never initiates a first disclosure."""
        need(self.prof.extended and self.block_submit is None, "PROFIL")
        with self.session() as s:
            orders = [(oid, o["retry_receipt"]) for oid, o in s["orders"].items()
                      if o.get("retry_receipt") and o["disclosed"] and o["plan"]["approved"]]
        results = {}
        for oid, receipt in orders:
            if time.monotonic() < self._retry_after.get(oid, 0):
                continue
            with self.session() as s:
                o = s["orders"][oid]
                if (o.get("retry_receipt") != receipt or o["binding"] != receipt["binding"]
                        or o.get("wtxids") != receipt["wtxids"]):
                    results[oid] = "NEUE_PRUEFUNG"
                    continue
                if o["txid"] in self.node.getrawmempool():
                    results[oid] = "IM_MEMPOOL"
                    continue
                if o["transport"] == "BESTAETIGT" and s["tip"] == self.node.getbestblockhash():
                    results[oid] = "BESTAETIGT"
                    continue
                before = deepcopy(o)
                bundle = self._gate(s, oid)
                if not bundle:
                    results[oid] = o["reason"]
                    if o != before:
                        self.store.save(s, "WIEDERVORLAGE", oid=oid, reason=o["reason"])
                    continue
                # A warm wallet cache does not imply the local validator still has A.
                for ordinal in o["ordinals"]:
                    bh = o["window"][str(3*o["plan"]["e"] + ordinal%3)]
                    self.cache.pop(bh, None)
                    try:
                        self._block(bh)
                    except Blocked as exc:
                        results[oid] = str(exc)
                        break
                if oid in results:
                    continue
            try:
                # The existing delivery path rechecks the branch and exact witness IDs
                # under the journal lock at each hand-off.
                self._retry_after[oid] = time.monotonic() + 30
                sent = self._deliver(oid, "auto", receipt["wtxids"])
                if sent["transport"] == "LOKAL":
                    sent = self._deliver(oid, "sendrawtransaction", receipt["wtxids"])
                results[oid] = sent["transport"]
                if sent["transport"] == "IM_MEMPOOL":
                    self._retry_after.pop(oid, None)
            except Blocked as exc:
                results[oid] = str(exc)
        return results

    def run_rebroadcast(self, stop, interval=30):
        """Run in the wallet owner loop until a threading.Event-compatible stop signal."""
        need(interval > 0)
        while not stop.is_set():
            try:
                self.rebroadcast_pending()
            except Exception as exc:
                if type(exc).__name__ != "JSONRPCException" and not isinstance(exc, ConnectionError):
                    raise
                self.history_status = "RPC_FEHLER"
            if stop.wait(interval):
                break
