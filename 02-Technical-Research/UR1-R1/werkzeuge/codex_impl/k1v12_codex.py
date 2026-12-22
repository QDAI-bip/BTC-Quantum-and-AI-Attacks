"""K1 v1.2, unabhängige Prüfung synthetischer Transaktions- und Blockvektoren.

§6 liefert alle Prevouts und die Historie genau eines Zweigs. Die Auswahl
und Authentisierung des Zweigs sowie die Bitcoin-Basisregeln liegen außerhalb
der Schnittstelle. Unveränderte Primitiven aus der eigenen Fassung v1.1.
"""
from functools import cached_property
from typing import NamedTuple
from hashlib import sha256
from struct import pack, unpack_from


GEN = bytes.fromhex("6fe28c0ab6f1b372c1a6a246ae63f74f931e8365e15a089c68d6190000000000")
W, S = 3, 144
K_MIN, K_MAX = 24, 142
BUDGET_TX, BUDGET_BLOCK = 131072, 524288
K1_PREFIX = b"\x60\x20"
ENTRY_PREFIX = b"\x6a\x2cQDK1"


def _hash(data):
    return sha256(data).digest()


def _tagged(tag, data):
    prefix = _hash(tag)
    return _hash(prefix + prefix + data)


def _k1(name, data):
    return _tagged(b"QDK1/" + name, data)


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


# §§3.2–3.3. Für die Verifikation genügt der Pfad ab dem offengelegten x.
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
        x = _k1(b"step", chain + pack("<H", step) + x)
    node = _k1(b"leaf", chain + x)
    for level in range(12):
        sibling = siblings[32 * level:32 * (level + 1)]
        j, side = divmod(j, 2)
        pair = sibling + node if side else node + sibling
        node = _k1(b"node", context + pack("<BH", level, j) + pair)
    return node


# §§4, 6.2. Die txid-Hexbytes stehen bereits in interner Reihenfolge.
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
        # §2.3. 32 + 4 + 32 Bytes vor vl. Tagpräfix und SHA-Padding
        # sind in der Kompressionszahl enthalten, aber nicht in L.
        length = 68 + len(self.raw)
        return len(triples) * ((64 + length + 9 + 63) // 64)

    @cached_property
    def summary(self):
        return self.vl + b"".join(map(_hash, self.parts))

    @cached_property
    def digest_m(self):
        return _k1(b"txdig", self.summary)

    def sig_prefix(self, idx):
        # Epoche 0, SigMsg mit hash_type 0 und spend_type 4.
        return b"\x00\x00" + self.summary + pack("<BI", 4, idx)

    def authorize(self, triple):
        if self.raw is None:
            return _k1(b"authM", triple + self.digest_m)
        if triple not in self.direct:
            self.direct[triple] = _k1(b"auth", triple + self.raw)
        return self.direct[triple]


def _entries(block):
    for tx in block:
        if tx["coinbase"]:
            continue
        for out in tx["outs"]:
            if out["value"] == 0:
                script = bytes.fromhex(out["spk"])
                if len(script) == 46 and script.startswith(ENTRY_PREFIX):
                    yield script[len(ENTRY_PREFIX):]


class _Branch:
    """Nur für einen Aufruf gültig, auch bei erneutem Aufruf auf gleicher Höhe."""

    def __init__(self, vector):
        self.height = vector["hoehe"]
        self.profile = vector["profil"]
        # §3.2: Eine nicht gesetzte Höhe bedeutet Aktivierung ab 0.
        # §6 lässt die JSON-Darstellung offen. Auch null steht für fehlend.
        activation = self.profile.get("aktivierung")
        self.activation = 0 if activation is None else activation
        self.blocks = {int(h): block for h, block in vector["bloecke"].items()}
        self.lists = {}

    def entries(self, height):
        if height not in self.blocks:
            return None
        if height not in self.lists:
            self.lists[height] = list(_entries(self.blocks[height]))
        return self.lists[height]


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
        if len(script) != 34 or not script.startswith(K1_PREFIX):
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
        context = _k1(b"ctx", GEN + w[:37])
        prog = script[2:]

        # §4. Die verbleibende Signaturprüfung benötigt keine Historie.
        if len(w) == 133:
            off = profile["keypath_off"]
            if off is not None and h >= off:
                return "ERR_KEYPATH_DISABLED"
            if prog != _k1(b"rootF", context + w[37:69]):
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
        t8 = _k1(b"scan", triple + a)[:8]
        if entry != a + t8:
            return "ERR_ENTRY_MISMATCH"
        root = _calendar_root(context, position, triple[36:], w[72:-64])
        prog = triple[:32]
        if prog != _k1(b"root", context + root):
            if not self.branch.profile["klasse_f"] or prog != _k1(b"rootF", context + root):
                return "ERR_CALENDAR"
        msg = _k1(b"sig", self.payments.sig_prefix(idx) + triple[32:36] + a)
        return "OK" if _verify(w[:32], msg, w[-64:]) else "ERR_SIGNATURE"

    def finish(self):
        profile = self.branch.profile
        if profile["auth"] == "D" and self.cost > profile.get("budget_tx", BUDGET_TX):
            # Alle ab Schritt 0 erkannten Inputs, inklusive Schlüsselweg.
            return ["ERR_AUTH_BUDGET" if len(s) == 34 and s.startswith(K1_PREFIX)
                    else None for s in self.scripts]
        for idx, w in self.keys.items():
            msg = _k1(b"sigF", self.payments.sig_prefix(idx))
            valid = _verify(w[:32], msg, w[-64:])
            self.codes[idx] = "OK_KEYPATH" if valid else "ERR_SIGNATURE"
        for idx, op in self.openings.items():
            self.codes[idx] = self._finish_ac(idx, op)
        return self.codes


def _verdict(rows):
    # §3.3. Die Priorität INVALID > ausstehend > VALID gilt auf beiden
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
    """§6. Liefert nur das K1-Urteil für den vorgegebenen Zweig."""
    branch = _Branch(vektor)
    if vektor["typ"] == "tx":
        codes = _TxCheck(vektor, branch).finish()
        return {"codes": codes, "urteil": _verdict([codes])}
    if vektor["typ"] != "block":
        raise ValueError("Unbekannter Vektortyp")

    checks = [_TxCheck(record, branch) for record in vektor["txs"]]
    profile = branch.profile
    total = sum(check.cost for check in checks)
    exceeded = profile["auth"] == "D" and total > profile.get("budget_block", BUDGET_BLOCK)
    # §6 fordert auch bei überschrittenem Blockbudget alle Input-Codes.
    rows = [check.finish() for check in checks]
    return {"codes": rows, "urteil": "INVALID" if exceeded else _verdict(rows),
            "blockcode": "ERR_BLOCK_BUDGET" if exceeded else None}
