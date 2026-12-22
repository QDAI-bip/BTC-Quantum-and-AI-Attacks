"""W1 v1.2. Eigenständiges Prüfmodell für synthetische Daten.
Die Kalender-, BIP-340- und Budgetlogik stammt aus der eigenen K1-Fassung.
Keine Bitcoin-Basisvalidierung, keine produktive Schlüsselverwaltung.
"""
from functools import cached_property
from typing import NamedTuple
from hashlib import sha256
from struct import pack, unpack_from


GEN = bytes.fromhex("6fe28c0ab6f1b372c1a6a246ae63f74f931e8365e15a089c68d6190000000000")
W, S = 3, 144
K_MIN, K_MAX = 24, 142
BUDGET_TX, BUDGET_BLOCK = 131072, 524288
W1_PREFIX = b"\x5f\x20"
ANNEX = b"\x50QDW1"
COMMIT = bytes.fromhex("6a24aa21a9ed")
ZERO = bytes(32)


def _hash(data):
    return sha256(data).digest()


def _tagged(tag, data):
    prefix = _hash(tag)
    return _hash(prefix + prefix + data)


def _w1(name, data):
    return _tagged(b"QDW1/" + name, data)


# BIP 340. Affine secp256k1-Punkte, None ist das neutrale Element.
_FIELD = 2**256 - 2**32 - 977
_ORDER = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141
_G = (
    0x79BE667EF9DCBBAC55A06295CE870B07029BFCDB2DCE28D959F2815B16F81798,
    0x483ADA7726A3C4655DA4FBFC0E1108A8FD17B448A68554199C47D08FFB10D4B8,
)


def _lift_x(x):
    if x >= _FIELD:
        return None
    square = (x**3 + 7) % _FIELD
    y = pow(square, (_FIELD + 1) // 4, _FIELD)
    if y * y % _FIELD != square:
        return None
    return (x, y if y % 2 == 0 else _FIELD - y)


def _add(left, right):
    if left is None:
        return right
    if right is None:
        return left
    x, y = left
    u, v = right
    if x == u:
        if (y + v) % _FIELD == 0:
            return None
        numerator, denominator = 3 * x * x, 2 * y
    else:
        numerator, denominator = v - y, u - x
    slope = numerator * pow(denominator, -1, _FIELD) % _FIELD
    rx = (slope * slope - x - u) % _FIELD
    return rx, (slope * (x - rx) - y) % _FIELD


def _verify(pub, msg, sig):
    if len(pub) != 32 or len(sig) != 64:
        return False
    point = _lift_x(int.from_bytes(pub, "big"))
    r = int.from_bytes(sig[:32], "big")
    s = int.from_bytes(sig[32:], "big")
    if point is None or r >= _FIELD or s >= _ORDER:
        return False
    digest = _tagged(b"BIP0340/challenge", sig[:32] + pub + msg)
    challenge = int.from_bytes(digest, "big") % _ORDER
    # R = sG - challenge*P, beide Skalare bitweise von links nach rechts.
    negative = (point[0], -point[1] % _FIELD)
    steps = (None, _G, negative, _add(_G, negative))
    result = None
    for bit in reversed(range(256)):
        index = ((s >> bit) & 1) + 2 * ((challenge >> bit) & 1)
        result = _add(_add(result, result), steps[index])
    return result is not None and result[1] % 2 == 0 and result[0] == r


# §2. Für die Verifikation genügt der Pfad ab dem offengelegten x.
def _position(n):
    if n < 0:
        return None
    if n < 2**21:
        q, offset = divmod(n, 64)
        if offset != 63:
            row, j = divmod(n - q, 3584)
            return (j, row + 1) if row < 512 else None
    else:
        group, offset = divmod(n - 2**21, 4096)
        if offset != 4095:
            return None
        q = 32768 + group
    row, col = divmod(q, 512)
    return (3584 + col, row + 1) if row < 512 else None


def _calendar_root(context, position, x, siblings):
    j, r = position
    chain = context + pack("<H", j)
    for step in range(r, 0, -1):
        x = _w1(b"step", chain + pack("<H", step) + x)
    node = _w1(b"leaf", chain + x)
    for level in range(12):
        sibling = siblings[32 * level:32 * (level + 1)]
        j, side = divmod(j, 2)
        pair = sibling + node if side else node + sibling
        node = _w1(b"node", context + pack("<BH", level, j) + pair)
    return node


# §§1, 3. Die txid-Hexbytes stehen bereits in interner Reihenfolge.
def _compact_size(n):
    if n < 253:
        return pack("<B", n)
    if n <= 0xffff:
        return b"\xfd" + pack("<H", n)
    if n <= 0xffffffff:
        return b"\xfe" + pack("<I", n)
    return b"\xff" + pack("<Q", n)


def _script(script):
    return _compact_size(len(script)) + script


def _fields(tx, spent, scripts):
    inputs = tx["ins"]
    vl = pack("<iI", tx["version"], tx["locktime"])
    prevouts = b"".join(bytes.fromhex(i["txid"]) + pack("<I", i["vout"])
                        for i in inputs)
    amounts = b"".join(pack("<q", out["value"]) for out in spent)
    spks = b"".join(map(_script, scripts))
    sequences = b"".join(pack("<I", i["sequence"]) for i in inputs)
    outputs = b"".join(pack("<q", out["value"]) + _script(bytes.fromhex(out["spk"]))
                       for out in tx["outs"])
    return vl, (prevouts, amounts, spks, sequences, outputs)


class _Payments:
    """Ein Feldsatz pro Transaktion. Nur AUTH-D erhält die beiden Zähler."""

    def __init__(self, tx, spent, scripts, auth):
        self.vl, self.parts = _fields(tx, spent, scripts)
        self.direct = {}
        if auth == "D":
            self.raw = b"".join((self.vl, _compact_size(len(tx["ins"])),
                                 *self.parts[:4], _compact_size(len(tx["outs"])),
                                 self.parts[4]))
        elif auth == "M":
            self.raw = None
        else:
            raise ValueError("Unbekanntes AUTH-Profil")

    def cost(self, triples):
        if self.raw is None:
            return 0
        # §7. 32 + 4 + 32 Bytes vor vl. Tagpräfix und SHA-Padding
        # sind in der Kompressionszahl enthalten, aber nicht in L.
        length = 68 + len(self.raw)
        return len(triples) * ((64 + length + 9 + 63) // 64)

    @cached_property
    def summary(self):
        return self.vl + b"".join(map(_hash, self.parts))

    @cached_property
    def digest_m(self):
        return _w1(b"txdig", self.summary)

    def sig_prefix(self, idx):
        # Epoche 0, SigMsg mit hash_type 0 und spend_type 4.
        return b"\x00\x00" + self.summary + pack("<BI", 4, idx)

    def authorize(self, triple):
        if self.raw is None:
            return _w1(b"authM", triple + self.digest_m)
        if triple not in self.direct:
            self.direct[triple] = _w1(b"auth", triple + self.raw)
        return self.direct[triple]


def wire(tx, witness=True):
    """Bitcoin-Serialisierung. None kennzeichnet nicht gelieferte Witnesses."""
    stacks = tx["witness"]
    if witness and stacks is None:
        raise ValueError("Witness nicht geliefert")
    include = witness and any(stacks)
    data = bytearray(pack("<i", tx["version"]))
    if include:
        data.extend(b"\x00\x01")
    data.extend(_compact_size(len(tx["ins"])))
    for inp in tx["ins"]:
        data.extend(bytes.fromhex(inp["txid"]))
        data.extend(pack("<I", inp["vout"]))
        data.extend(_script(bytes.fromhex(inp.get("scriptSig", ""))))
        data.extend(pack("<I", inp["sequence"]))
    data.extend(_compact_size(len(tx["outs"])))
    for out in tx["outs"]:
        data.extend(pack("<q", out["value"]))
        data.extend(_script(bytes.fromhex(out["spk"])))
    if include:
        for stack in stacks:
            data.extend(_compact_size(len(stack)))
            for item in stack:
                data.extend(_script(bytes.fromhex(item)))
    data.extend(pack("<I", tx["locktime"]))
    return bytes(data)


def hash256(data):
    return _hash(_hash(data))


def merkle(leaves, check_mutation=False):
    while len(leaves) > 1:
        if check_mutation and any(leaves[i] == leaves[i+1]
                                  for i in range(0, len(leaves)-1, 2)):
            return None
        leaves = leaves + leaves[-1:] if len(leaves) % 2 else leaves
        leaves = [hash256(a + b) for a, b in zip(leaves[::2], leaves[1::2])]
    return leaves[0]


def tx_root(txs):
    return merkle([hash256(wire(tx, False)) for tx in txs], True)


def witness_root(txs):
    return merkle([ZERO] + [hash256(wire(tx)) for tx in txs[1:]])


def _coinbase(tx):
    return (len(tx["ins"]) == 1 and bytes.fromhex(tx["ins"][0]["txid"]) == ZERO
            and tx["ins"][0]["vout"] == 0xffffffff)


def _entry(stack):
    if len(stack) == 2 and len(bytes.fromhex(stack[0])) == 64:
        annex = bytes.fromhex(stack[1])
        if len(annex) == 45 and annex.startswith(ANNEX):
            return annex[5:]
    return None


def history(block):
    """Lokaler Lieferbefund. Nur OK erlaubt die Verwendung des Arrays."""
    if block is None:
        return "HISTORY_UNAVAILABLE", None
    txs = block["txs"]
    if not txs or not _coinbase(txs[0]) or any(map(_coinbase, txs[1:])):
        return "ERR_COINBASE", None
    if tx_root(txs) != bytes.fromhex(block["tx_root"]):
        return "ERR_TX_ROOT", None
    if any(tx["witness"] is None for tx in txs):
        return "HISTORY_UNAVAILABLE", None
    cb = txs[0]
    commitment = None
    for out in cb["outs"]:
        script = bytes.fromhex(out["spk"])
        if len(script) >= 38 and script.startswith(COMMIT):
            commitment = script[6:38]
    if commitment is None:
        if any(any(tx["witness"]) for tx in txs):
            return "ERR_COMMITMENT", None
    else:
        reserved = cb["witness"][0]
        if len(reserved) != 1 or len(bytes.fromhex(reserved[0])) != 32:
            return "ERR_RESERVED", None
        if hash256(witness_root(txs) + bytes.fromhex(reserved[0])) != commitment:
            return "ERR_COMMITMENT", None
    entries = []
    for tx in txs[1:]:
        for stack in tx["witness"]:
            pair = _entry(stack)
            if pair is not None:
                entries.append(pair)
    return "OK", entries


def tap_msg(tx, spent, idx, annex=None):
    """BIP 341 Key Path, Default. Bei A bindet die Signatur den Annex."""
    vl, parts = _fields(tx, spent, [bytes.fromhex(s["spk"]) for s in spent])
    data = b"\x00\x00" + vl + b"".join(map(_hash, parts))
    data += pack("<BI", int(annex is not None), idx)
    if annex is not None:
        data += _hash(_script(annex))
    return _tagged(b"TapSighash", data)


def _carrier(v):
    tx, idx = v["tx"], v["idx"]
    script = bytes.fromhex(v["spent"][idx]["spk"])
    stack = tx["witness"][idx]
    if (len(script) != 34 or not script.startswith(b"\x51\x20")
            or tx["ins"][idx].get("scriptSig", "") or _entry(stack) is None):
        return "ERR_CARRIER_FORMAT"
    msg = tap_msg(tx, v["spent"], idx, bytes.fromhex(stack[1]))
    return "OK" if _verify(script[2:], msg, bytes.fromhex(stack[0])) else "ERR_SIGNATURE"


class _Branch:
    """Eine Aufrufinstanz pro Kandidat. Keine Übernahme zwischen Zweigen."""

    def __init__(self, vector):
        self.height = vector["hoehe"]
        self.profile = vector["profil"]
        self.activation = self.profile.get("aktivierung") or 0
        self.blocks = vector["bloecke"]
        self.lists = {}

    def entries(self, height):
        if height not in self.lists:
            self.lists[height] = history(self.blocks.get(str(height)))[1]
        return self.lists[height]


def _scan(v, branch):
    """Nur die separate WP9-Sperre für eine vorbereitete Anmeldung."""
    e, k = v["e"], v["k"]
    b = 3 * e
    if b < branch.activation or not b+2+k <= branch.height <= b+1+k+S:
        return "OUTSIDE_WINDOW"
    lists = [branch.entries(b+d) for d in range(3)]
    if any(items is None for items in lists):
        return "HISTORY_UNAVAILABLE"
    scripts = [bytes.fromhex(s["spk"]) for s in v["spent"]]
    triple = scripts[v["idx"]][2:] + pack("<I", e) + bytes.fromhex(v["x"])
    own = _Payments(v["tx"], v["spent"], scripts, branch.profile["auth"]).authorize(triple)
    found = False
    for entries in lists:
        for pair in entries:
            if _w1(b"scan", triple + pair[:32])[:8] == pair[32:]:
                if pair[:32] != own:
                    return "CONFLICT"
                found = True
    return "READY" if found else "NO_ENTRY"


class _Opening(NamedTuple):
    witness: bytes
    context: bytes
    position: tuple
    triple: bytes
    entry: bytes


class _TxCheck:
    def __init__(self, record, branch):
        self.branch = branch
        self.tx = record["tx"]
        self.coin_heights = record["coin_hoehen"]
        self.scripts = [bytes.fromhex(out["spk"]) for out in record["spent"]]
        self.openings = {}
        self.keys = {}
        # Schritte 0–8. Offene Aufgaben werden getrennt von fertigen Codes
        # vermerkt. Kein Input darf wegen eines anderen vorzeitig entfallen.
        self.codes = [self._prepare(i) for i in range(len(self.tx["ins"]))]
        self.cost = 0
        if self.openings or self.keys:
            self.payments = _Payments(self.tx, record["spent"], self.scripts,
                                      branch.profile["auth"])
            self.cost = self.payments.cost({op.triple for op in self.openings.values()})

    def _prepare(self, idx):
        script = self.scripts[idx]
        if len(script) != 34 or not script.startswith(W1_PREFIX):
            return None
        h = self.branch.height
        if h < self.branch.activation:
            return "PRE_ACTIVATION"
        stack = self.tx["witness"][idx]
        if len(stack) != 1:
            return "ERR_WITNESS_FORMAT"
        w = bytes.fromhex(stack[0])
        profile = self.branch.profile
        if len(w) != 520 and not (profile["klasse_f"] and len(w) == 133):
            return "ERR_WITNESS_FORMAT"
        e0, k = unpack_from("<IB", w, 32)
        if not K_MIN <= k <= K_MAX:
            return "ERR_K_RANGE"
        context = _w1(b"ctx", GEN + w[:37])
        prog = script[2:]

        # §6. Die verbleibende Signaturprüfung benötigt keine Historie.
        if len(w) == 133:
            off = profile["keypath_off"]
            if off is not None and h >= off:
                return "ERR_KEYPATH_DISABLED"
            if prog != _w1(b"rootF", context + w[37:69]):
                return "ERR_KEYPATH_CLASS"
            self.keys[idx] = w
            return None

        low, ordinal = unpack_from("<BH", w, 37)
        u = (h - k - W) // W
        if u < 0:
            return "ERR_HEIGHT_WINDOW"
        e = u - (u - low) % 256
        b = W * e
        if not 0 <= e < 2**32 or not b + W + k <= h <= b + W - 1 + k + S:
            return "ERR_HEIGHT_WINDOW"
        if b < self.branch.activation:
            return "ERR_ACTIVATION"
        if self.coin_heights[idx] >= b:
            return "ERR_COIN_HEIGHT"
        position = _position(e - e0)
        if position is None:
            return "ERR_POSITION"
        i, d = divmod(ordinal, W)
        entries = self.branch.entries(b + d)
        if entries is None:
            return "HISTORY_UNAVAILABLE"
        if i >= len(entries):
            return "ERR_ORDINAL"

        # Jetzt ist Schritt 9 erreicht. Auch spätere Fehler kosten Budget.
        triple = prog + pack("<I", e) + w[40:72]
        self.openings[idx] = _Opening(w, context, position, triple, entries[i])
        return None

    def _finish_ac(self, idx, op):
        w, context, position, triple, entry = op
        a = self.payments.authorize(triple)
        t8 = _w1(b"scan", triple + a)[:8]
        if entry != a + t8:
            return "ERR_ENTRY_MISMATCH"
        root = _calendar_root(context, position, triple[36:], w[72:-64])
        prog = triple[:32]
        if prog != _w1(b"root", context + root):
            if not self.branch.profile["klasse_f"] or prog != _w1(b"rootF", context + root):
                return "ERR_CALENDAR"
        msg = _w1(b"sig", self.payments.sig_prefix(idx) + triple[32:36] + a)
        return "OK" if _verify(w[:32], msg, w[-64:]) else "ERR_SIGNATURE"

    def finish(self):
        profile = self.branch.profile
        if profile["auth"] == "D" and self.cost > profile.get("budget_tx", BUDGET_TX):
            # Alle ab Schritt 0 erkannten Inputs, inklusive Schlüsselweg.
            return ["ERR_AUTH_BUDGET" if len(s) == 34 and s.startswith(W1_PREFIX)
                    else None for s in self.scripts]
        for idx, w in self.keys.items():
            msg = _w1(b"sigF", self.payments.sig_prefix(idx))
            valid = _verify(w[:32], msg, w[-64:])
            self.codes[idx] = "OK_KEYPATH" if valid else "ERR_SIGNATURE"
        for idx, op in self.openings.items():
            self.codes[idx] = self._finish_ac(idx, op)
        return self.codes


def _verdict(rows):
    # §7. Die Priorität INVALID > ausstehend > VALID gilt auf beiden
    # Ebenen. Ein früher unbekannter Befund darf keinen Fehler verdecken.
    result = "VALID"
    for row in rows:
        for code in row:
            if code is not None and code.startswith("ERR_"):
                return "INVALID"
            if code == "HISTORY_UNAVAILABLE":
                result = code
    return result


def pruefe_vektor(vektor) -> dict:
    """§9. W1-Ergebnis für genau einen synthetischen Testfall."""
    if vektor["typ"] == "traeger":
        return {"code": _carrier(vektor)}
    if vektor["typ"] == "historie":
        code, pairs = history(vektor.get("block"))
        return {"code": code, "eintraege": None if pairs is None else [p.hex() for p in pairs]}
    branch = _Branch(vektor)
    if vektor["typ"] == "scan":
        return {"code": _scan(vektor, branch)}
    if vektor["typ"] == "tx":
        codes = _TxCheck(vektor, branch).finish()
        return {"codes": codes, "urteil": _verdict([codes])}
    if vektor["typ"] != "block":
        raise ValueError("Unbekannter Vektortyp")

    checks = [_TxCheck(record, branch) for record in vektor["txs"]]
    profile = branch.profile
    total = sum(check.cost for check in checks)
    exceeded = profile["auth"] == "D" and total > profile.get("budget_block", BUDGET_BLOCK)
    # §7 fordert auch bei überschrittenem Blockbudget alle Input-Codes.
    rows = [check.finish() for check in checks]
    return {"codes": rows, "urteil": "INVALID" if exceeded else _verdict(rows),
            "blockcode": "ERR_BLOCK_BUDGET" if exceeded else None}
