"""Bitcoin wire serialization and independent size decoding for synthetic fixtures."""
from dataclasses import dataclass
from hashlib import sha256
from io import BytesIO


def le(value, width=4):
    return value.to_bytes(width, 'little')


def compact(value):
    if 0 <= value < 253:
        return bytes([value])
    for limit, tag, width in ((2**16, 253, 2), (2**32, 254, 4), (2**64, 255, 8)):
        if 253 <= value < limit:
            return bytes([tag]) + le(value, width)
    raise ValueError('CompactSize range')


def blob(data):
    return compact(len(data)) + data


def hash256(data):
    return sha256(sha256(data).digest()).digest()


@dataclass(frozen=True)
class Input:
    txid: bytes
    index: int
    script: bytes = b''
    sequence: int = 0xfffffffe
    witness: tuple = ()

    def base(self):
        if len(self.txid) != 32:
            raise ValueError('outpoint width')
        return self.txid + le(self.index) + blob(self.script) + le(self.sequence)


@dataclass(frozen=True)
class Output:
    value: int
    script: bytes

    def wire(self):
        return le(self.value, 8) + blob(self.script)


@dataclass(frozen=True)
class Tx:
    inputs: tuple
    outputs: tuple
    version: int = 2
    locktime: int = 0

    def wire(self, include_witness=True):
        segregated = include_witness and any(item.witness for item in self.inputs)
        body = compact(len(self.inputs)) + b''.join(item.base() for item in self.inputs)
        body += compact(len(self.outputs)) + b''.join(item.wire() for item in self.outputs)
        if segregated:
            body = b'\x00\x01' + body + b''.join(
                compact(len(item.witness)) + b''.join(map(blob, item.witness))
                for item in self.inputs)
        return le(self.version) + body + le(self.locktime)

    def txid(self):
        return hash256(self.wire(False))


def decode(data):
    """Separate cursor traversal, including canonical CompactSize and Witness checks."""
    stream = BytesIO(data)

    def take(size):
        field = stream.read(size)
        if len(field) != size:
            raise ValueError('truncated transaction')
        return field

    def count():
        tag = take(1)[0]
        if tag < 253:
            return tag
        value = int.from_bytes(take({253: 2, 254: 4, 255: 8}[tag]), 'little')
        if value < {253: 253, 254: 65536, 255: 2**32}[tag]:
            raise ValueError('noncanonical CompactSize')
        return value

    def sized():
        return take(count())

    take(4)
    start = stream.tell()
    inputs = count()
    has_witness = inputs == 0
    if has_witness:
        if take(1) != b'\x01':
            raise ValueError('unknown witness flag')
        start = stream.tell()
        inputs = count()
    if not inputs:
        raise ValueError('missing inputs')
    first_outpoint = None
    for _ in range(inputs):
        outpoint = take(36)
        if first_outpoint is None:
            first_outpoint = outpoint
        sized()
        take(4)
    outputs = []
    for _ in range(count()):
        take(8)
        outputs.append(sized())
    base = stream.tell() - start + 8
    if has_witness:
        items = 0
        for _ in range(inputs):
            stack_count = count()
            items += stack_count
            for _ in range(stack_count):
                sized()
        if not items:
            raise ValueError('superfluous witness marker')
    take(4)
    if stream.read(1):
        raise ValueError('trailing bytes')
    return base, first_outpoint, inputs, tuple(outputs)


def measures(tx):
    data = tx.wire()
    base = decode(data)[0]
    if base != len(tx.wire(False)):
        raise ValueError('serializer and independent decoder disagree')
    weight = 3 * base + len(data)
    return base, len(data), weight, (weight + 3) // 4
