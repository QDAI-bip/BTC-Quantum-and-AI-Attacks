"""Defensive SHA-256 reference predicates on a synthetic chain and UTXO view."""
from dataclasses import dataclass
from hashlib import sha256

from qday_benchmark import MARKER, coinbase, frontier
from qday_wire import blob, decode, hash256, le


def digest(tag, *fields):
    domain = sha256(b'QDay/Phase3/' + tag).digest()
    return sha256(domain * 2 + b''.join(map(blob, fields))).digest()


def combine(tag, left, right):
    return digest(tag + b'/node', left, right)


def pad(tag, level, index):
    if not level:
        return digest(tag + b'/pad', le(index))
    return combine(tag, pad(tag, level-1, index*2), pad(tag, level-1, index*2+1))


def levels(tag, leaves):
    width = 1 << (len(leaves)-1).bit_length()
    row = list(leaves) + [pad(tag, 0, i) for i in range(len(leaves), width)]
    result = [row]
    while len(row) > 1:
        row = [combine(tag, row[i], row[i+1]) for i in range(0, len(row), 2)]
        result.append(row)
    return result


def proof(tree, n, positions):
    return tuple(tree[level][index] for level, index in frontier(n, positions))


def recover(tag, n, leaves, siblings):
    keys = frontier(n, leaves)
    if len(keys) != len(siblings) or any(len(x) != 32 for x in siblings):
        raise ValueError('invalid proof length')
    nodes = dict(zip(keys, siblings))
    nodes.update(((0, i), val) for i, val in leaves.items())
    current = set(leaves)
    for level in range((n-1).bit_length()):
        parents = {i//2 for i in current}
        for parent in parents:
            children = []
            for index in (2*parent, 2*parent+1):
                key = (level, index)
                if key not in nodes:
                    if index << level < n:
                        raise ValueError('missing child')
                    nodes[key] = pad(tag, level, index)
                children.append(nodes[key])
            nodes[level+1, parent] = combine(tag, *children)
        current = parents
    return nodes[(n-1).bit_length(), 0], nodes


def bitcoin_branch(txid, count, siblings):
    """Coinbase-only inclusion against a validated, exact transaction count."""
    if count < 1 or len(siblings) != (count-1).bit_length():
        raise ValueError('invalid historical shape')
    for sibling in siblings:
        if len(sibling) != 32:
            raise ValueError('invalid historical hash')
        txid = hash256(txid + sibling)
    return txid


def bitcoin_tree(first, count):
    row = [first] + [digest(b'historical-fixture', le(i)) for i in range(1, count)]
    siblings = []
    while len(row) > 1:
        siblings.append(row[1])
        if len(row) % 2:
            row.append(row[-1])
        row = [hash256(row[i] + row[i+1]) for i in range(0, len(row), 2)]
    return row[0], tuple(siblings)


@dataclass(frozen=True)
class Anchor:
    raw: bytes
    siblings: tuple


@dataclass(frozen=True)
class HeaderRef:
    block_id: bytes
    merkle: bytes
    count: int


@dataclass(frozen=True)
class Opening:
    index: int
    tx: object
    slots: tuple
    keys: tuple
    secrets: tuple
    signatures: tuple
    spare: bytes


class MissingHistory(Exception):
    pass


def anchored_root(meta, anchor):
    base, first, inputs, scripts = decode(anchor.raw)
    roots = tuple(script[len(MARKER):] for script in scripts if script.startswith(MARKER))
    if (base != len(anchor.raw) or inputs != 1 or first != bytes(32) + le(0xffffffff)
            or len(roots) != 1 or len(roots[0]) != 32
            or bitcoin_branch(hash256(anchor.raw), meta.count, anchor.siblings) != meta.merkle):
        raise ValueError('invalid historical anchor')
    return roots[0]


class Verifier:
    def __init__(self, n, windows, context, setup_id, utxos, auth, *, singleton_vout=None):
        if singleton_vout is not None and (n != 1 or not 0 <= singleton_vout <= 0xffffffff):
            raise ValueError('invalid independent singleton position')
        self.n, self.windows = n, windows
        self.context, self.setup_id = context, setup_id
        self.utxos, self.auth = utxos, auth
        self.singleton_vout = singleton_vout

    def intent(self, op, j, prevout):
        value, lock = prevout
        return digest(b'intent', self.context, le(j), le(op.index), le(value, 8), lock,
                      op.tx.wire(False))

    def leaf(self, index, window, slot, key, secret):
        return digest(b'factor', self.context, le(window), le(index), bytes([slot]), key, secret)

    def lock(self, index, root):
        return digest(b'output', self.context, le(index), root)

    def reference(self, op, j, role, message):
        slot = op.slots[role]
        envelope = digest(b'authorization', self.context, le(j), le(op.index),
                          bytes([role, slot]), op.secrets[role], message)
        return envelope, digest(b'record', envelope, op.keys[role], op.signatures[role])

    def claims(self, op, j):
        # utxos is indexed by tree position. The caller sourced each value
        # from the real (txid, vout); intent commits to those wire bytes.
        expected_vout = op.index if self.singleton_vout is None else self.singleton_vout
        if (len(op.tx.inputs) != 1 or op.tx.inputs[0].txid != self.setup_id
                or op.tx.inputs[0].index != expected_vout or op.index not in self.utxos
                or (self.singleton_vout is not None and op.index != 0)
                or any(len(fields) != 2 for fields in (op.slots, op.keys, op.secrets, op.signatures))
                or len(op.spare) != 32 or len(set(op.slots)) != 2 or len(set(op.keys)) != 2
                or any(s not in range(3) for s in op.slots)):
            raise ValueError('invalid position or roles')
        prev = self.utxos[op.index]
        message = self.intent(op, j, prev)
        slots = [op.spare]*3
        records = []
        for role, (slot, key, secret, signature) in enumerate(
                zip(op.slots, op.keys, op.secrets, op.signatures)):
            if len(key) != 32 or len(secret) != 32 or len(signature) != 64:
                raise ValueError('invalid field width')
            envelope, record = self.reference(op, j, role, message)
            if not self.auth(key, envelope, signature):
                raise ValueError('reference authentication')
            slots[slot] = self.leaf(op.index, j, slot, key, secret)
            records.append(record)
        return digest(b'member', *slots), *records

    def verify(self, openings, j, heights, tip, active, proofs, outside,
               archive=None, recent=None, retention=288):
        indices = tuple(op.index for op in openings)
        if not indices or len(set(indices)) != len(indices) or len(proofs) != 3:
            return False
        if not 0 <= j < self.windows:
            return False
        lower = 900000 + j*20
        upper = lower + 19
        a, b = heights
        if not lower <= a < b <= upper or tip < upper + 6:
            return False
        try:
            if archive is not None and len(archive) != 2:
                return False
            if archive is None and (tip-a >= retention or tip-b >= retention):
                return False
            for height in heights:
                if height not in active:
                    raise MissingHistory(height)
            if archive is not None:
                roots = [anchored_root(active[h], evidence) for h, evidence in zip(heights, archive)]
            else:
                roots = []
                for h in heights:
                    key = (h, active[h].block_id)
                    if recent is None or key not in recent:
                        raise MissingHistory(h)
                    roots.append(recent[key])
            claims = [self.claims(op, j) for op in openings]
            computed = []
            for tag, values, siblings in zip((b'policy', b'A', b'B'), zip(*claims), proofs):
                root, _ = recover(tag, self.n, dict(zip(indices, values)), siblings)
                computed.append(root)
            if computed[1:] != roots:
                return False
            policy, _ = recover(b'window', self.windows, {j: computed[0]}, outside)
            return all(self.lock(i, policy) == self.utxos[i][1] for i in indices)
        except (ValueError, KeyError, OverflowError):
            return False


def merge_singleton_paths(n, paths):
    """Build the group frontier from individually held paths, without a tree store."""
    available = {}
    for index, siblings in paths.items():
        keys = frontier(n, (index,))
        if len(keys) != len(siblings):
            raise ValueError('incomplete singleton path')
        for key, value in zip(keys, siblings):
            if key in available and available[key] != value:
                raise ValueError('conflicting singleton paths')
            available[key] = value
    return tuple(available[key] for key in frontier(n, paths))
