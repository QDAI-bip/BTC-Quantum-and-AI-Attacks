"""Research-only, bounded standalone archive-witness profile for synthetic UTXOs."""
from dataclasses import dataclass, replace
from io import BytesIO

from qday_benchmark import MARKER, frontier
from qday_proofs import Anchor, MissingHistory, Opening, Verifier, digest
from qday_wire import Input, Output, Tx, blob, compact, le
from solo_bip340 import verify as verify_bip340

SOLO_ARCHIVE = 0x51
SOLO_COMPACT = 0x52
INDEPENDENT_ARCHIVE = 0x53
INDEPENDENT_COMPACT = 0x54
ROOT_STUB = b"\x6a\x04QDAY"
LOCK_PREFIX = bytes.fromhex("5220")
BACKUP_MAGIC = b"QDS5\x01"
INDEPENDENT_BACKUP_MAGIC = b"QDS5\x02"
MAX_TX = 131_072
MAX_ANCHOR = 60_000
MAX_HIST_COUNT = 131_072
MAX_MONEY = 21_000_000 * 100_000_000


class Reader:
    def __init__(self, data):
        self.stream = BytesIO(data)

    def read(self, size):
        out = self.stream.read(size)
        if len(out) != size:
            raise ValueError("truncated field")
        return out

    def uint(self, size):
        return int.from_bytes(self.read(size), "little")

    def count(self, limit):
        tag = self.uint(1)
        if tag < 253:
            value = tag
        else:
            width = {253: 2, 254: 4, 255: 8}[tag]
            raw = self.read(width)
            value = int.from_bytes(raw, "little")
            if compact(value) != bytes([tag]) + raw:
                raise ValueError("noncanonical length")
        if value > limit:
            raise ValueError("profile limit")
        return value

    def sized(self, limit):
        return self.read(self.count(limit))

    def hashes(self, count):
        return tuple(self.read(32) for _ in range(count))

    def finish(self):
        if self.stream.read(1):
            raise ValueError("trailing data")


@dataclass(frozen=True)
class Profile:
    domain = b'solo-archive-profile-v1'
    archive_mode = SOLO_ARCHIVE
    compact_mode = SOLO_COMPACT
    backup_magic = BACKUP_MAGIC

    chain: bytes
    rho: bytes
    members: int
    windows: int

    def __post_init__(self):
        if (len(self.chain) != 32 or len(self.rho) != 32 or not 1 <= self.members <= 100
                or not 1 <= self.windows <= 1024):
            raise ValueError("unsupported profile")

    def fields(self):
        return self.chain + self.rho + le(self.members) + le(self.windows)

    def context(self):
        # The version fixes schedule, money rules, encoding and all bounds.
        return digest(self.domain, self.fields())


@dataclass(frozen=True)
class IndependentProfile(Profile):
    """A one-member tree usable at any physical output position."""
    domain = b'independent-solo-archive-profile-v1'
    archive_mode = INDEPENDENT_ARCHIVE
    compact_mode = INDEPENDENT_COMPACT
    backup_magic = INDEPENDENT_BACKUP_MAGIC

    def __post_init__(self):
        super().__post_init__()
        if self.members != 1:
            raise ValueError("independent output requires one member")


@dataclass(frozen=True)
class SoloRules:
    """Local network parameters, selected once for this experimental rule version."""
    chain_id: bytes
    windows: int
    activation: int

    def __post_init__(self):
        if (not isinstance(self.chain_id, bytes) or len(self.chain_id) != 32
                or type(self.windows) is not int or not 1 <= self.windows <= 1024
                or type(self.activation) is not int or not 0 <= self.activation <= 0xffffffff):
            raise ValueError("invalid solo network parameters")


@dataclass(frozen=True)
class Coin:
    value: int
    script: bytes
    height: int
    coinbase: bool = False


def parse_payment(raw):
    if len(raw) > MAX_TX:
        raise ValueError("payment size")
    r = Reader(raw)
    version = r.uint(4)
    if r.read(3) != b"\x00\x01\x01":
        raise ValueError("expected native witness single input")
    txid, index = r.read(32), r.uint(4)
    if r.count(0) != 0:
        raise ValueError("scriptSig")
    sequence = r.uint(4)
    if r.count(2) != 2:
        raise ValueError("output count")
    outputs = []
    for _ in range(2):
        value, script = r.uint(8), r.sized(34)
        if value > MAX_MONEY or len(script) != 34 or not script.startswith(LOCK_PREFIX):
            raise ValueError("output outside profile")
        outputs.append(Output(value, script))
    if r.count(1) != 1:
        raise ValueError("witness count")
    payload = r.sized(MAX_TX)
    tx = Tx((Input(txid, index, sequence=sequence, witness=(payload,)),),
            tuple(outputs), version, r.uint(4))
    r.finish()
    return tx, Reader(payload)


def read_coinbase(r, *, omit_root=False, restore_root=None):
    """Transform only the length-prefixed script of one unambiguous output."""
    rewriting = omit_root or restore_root is not None
    if restore_root is not None and (len(restore_root) != 32 or omit_root):
        raise ValueError("root codec direction/width")
    start = r.stream.tell()
    r.read(4)
    if r.count(1) != 1 or r.read(36) != bytes(32) + le(0xffffffff):
        raise ValueError("stripped coinbase input")
    r.sized(100)
    r.read(4)
    span = None
    for _ in range(r.count(4096)):
        r.read(8)
        position = r.stream.tell()
        script = r.sized(10_000)
        if rewriting and (script.startswith(MARKER) or script == ROOT_STUB):
            eligible = (script.startswith(MARKER) and len(script) == len(MARKER) + 32
                        if omit_root else script == ROOT_STUB)
            if span is not None or not eligible:
                raise ValueError("ambiguous or incompatible root field")
            span = (position - start, r.stream.tell() - start)
        if r.stream.tell() - start > MAX_ANCHOR:
            raise ValueError("coinbase size")
    r.read(4)
    end = r.stream.tell()
    expanded_size = end - start + (32 if restore_root is not None else 0)
    if expanded_size > MAX_ANCHOR:
        raise ValueError("coinbase size")
    r.stream.seek(start)
    raw = r.read(end - start)
    if not rewriting:
        return raw
    if span is None:
        raise ValueError("missing root field")
    replacement = ROOT_STUB if omit_root else MARKER + restore_root
    return raw[:span[0]] + blob(replacement) + raw[span[1]:]


def compact_coinbase(raw):
    r = Reader(raw)
    template = read_coinbase(r, omit_root=True)
    r.finish()
    return template


def read_anchor(r, count, restore_root=None):
    if not 1 <= count <= MAX_HIST_COUNT:
        raise ValueError("historical count outside profile")
    raw = read_coinbase(r, restore_root=restore_root)
    return Anchor(raw, r.hashes((count - 1).bit_length()))


def encode_payment(op, profile, j, heights, proofs, outside, anchors, *, compact_roots=False):
    """Serialize a single post-reveal Opening, preserving the original signatures."""
    role_code = 3 * op.slots[0] + op.slots[1]
    if compact_roots and profile.members != 1:
        raise ValueError("root elision requires a singleton setup")
    if isinstance(profile, IndependentProfile) and op.index != 0:
        raise ValueError("independent output has tree position zero")
    mode = profile.compact_mode if compact_roots else profile.archive_mode
    head = (bytes([mode]) + le(j) + b"".join(le(h) for h in heights)
            + bytes([role_code]) + b"".join((*op.secrets, *op.keys, *op.signatures))
            + op.spare + profile.rho)
    paths = b"".join(b"".join(path) for path in (*proofs, outside))
    history = b"".join((compact_coinbase(a.raw) if compact_roots else a.raw)
                       + b"".join(a.siblings) for a in anchors)
    txin = replace(op.tx.inputs[0], witness=(head + paths + history,))
    return replace(op.tx, inputs=(txin,)).wire()


def verify_payment(raw, profile, chain_id, coins, active, tip, activation, auth):
    """Verify detached HRK authorization in an externally validated parent view.

    Invalid data returns False. Missing archival metadata postpones verification.
    'coins' maps (txid, output index) to unspent Coin. Bitcoin base consensus and
    transaction finality are the responsibilities of the caller.
    """
    if profile.chain != chain_id:
        return False
    return _verify_wire(raw, chain_id, profile.windows, coins, active, tip, activation, auth, profile)


def verify_node_payment(raw, rules, coins, active, tip):
    """Check an IndependentProfile payment using network rules instead of wallet data."""
    return _verify_wire(raw, rules.chain_id, rules.windows, coins, active, tip,
                        rules.activation, verify_bip340)


def _verify_wire(raw, chain_id, windows, coins, active, tip, activation, auth, profile=None):
    try:
        tx, r = parse_payment(raw)
        funding = tx.inputs[0]
        coin = coins.get((funding.txid, funding.index))
        independent = profile is None or isinstance(profile, IndependentProfile)
        encoding = IndependentProfile if profile is None else type(profile)
        members = 1 if independent else profile.members
        index = 0 if independent else funding.index
        mode = r.uint(1)
        if (coin is None or index >= members or mode not in (encoding.archive_mode, encoding.compact_mode)
                or (mode == encoding.compact_mode and members != 1)):
            return False
        j = r.uint(4)
        a, b = r.uint(4), r.uint(4)
        first = 900_000 + j * 20
        if (j >= windows or not activation <= coin.height < first
                or not first <= a < b <= first + 19 or tip < first + 19 + 6
                or (coin.coinbase and tip + 1 - coin.height < 100)
                or len(coin.script) != 34 or not coin.script.startswith(LOCK_PREFIX)
                or not sum(out.value for out in tx.outputs) <= coin.value <= MAX_MONEY):
            return False
        roles = divmod(r.uint(1), 3)
        secrets, keys = r.hashes(2), r.hashes(2)
        signatures = (r.read(64), r.read(64))
        op = Opening(index, tx, roles, keys, secrets, signatures, r.read(32))
        rho = r.read(32)
        if profile is None:
            profile = IndependentProfile(chain_id, rho, 1, windows)
        elif rho != profile.rho:
            return False
        length = len(frontier(profile.members, (index,)))
        proofs = tuple(r.hashes(length) for _ in range(3))
        outside = r.hashes(len(frontier(profile.windows, (j,))))
        prevout = (coin.value, coin.script[2:])
        verifier = Verifier(profile.members, profile.windows, profile.context(), funding.txid,
                            {index: prevout}, auth, singleton_vout=funding.index if independent else None)
        roots = (None, None)
        if mode == profile.compact_mode:
            message = verifier.intent(op, j, prevout)
            roots = tuple(verifier.reference(op, j, role, message)[1] for role in range(2))
        anchors = []
        for h, root in zip((a, b), roots):
            meta = active.get(h)
            if meta is None or not meta.count:
                raise MissingHistory(h)
            anchors.append(read_anchor(r, meta.count, root))
        r.finish()
        return verifier.verify([op], j, (a, b), tip, active, proofs, outside, archive=anchors)
    except (ValueError, OverflowError):
        return False


def wallet_backup(profile, raw):
    if len(raw) > MAX_TX:
        raise ValueError("oversized payment")
    return profile.backup_magic + profile.fields() + blob(raw)


def restore_payment(backup, chain_id, coins, active, tip, activation, auth):
    """Restore and validate the approved payment, without any previously live Opening."""
    if len(backup) > MAX_TX + 86:
        raise ValueError("oversized backup")
    r = Reader(backup)
    magic = r.read(len(BACKUP_MAGIC))
    profile_type = {BACKUP_MAGIC: Profile, INDEPENDENT_BACKUP_MAGIC: IndependentProfile}.get(magic)
    if profile_type is None:
        raise ValueError("backup version")
    profile = profile_type(r.read(32), r.read(32), r.uint(4), r.uint(4))
    raw = r.sized(MAX_TX)
    r.finish()
    if not verify_payment(raw, profile, chain_id, coins, active, tip, activation, auth):
        raise ValueError("backup does not authorize payment in this chain view")
    return raw
