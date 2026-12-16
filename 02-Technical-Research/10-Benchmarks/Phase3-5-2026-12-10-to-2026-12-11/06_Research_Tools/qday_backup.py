"""Portable public proof backup for the synthetic singleton verifier."""
from qday_proofs import Anchor
from qday_wire import blob, le


def encode(index, window, heights, proof_parts, outside, anchors):
    out = b'QD3\x01' + le(index) + le(window) + b''.join(map(le, heights))
    for part in (*proof_parts, outside):
        out += blob(b''.join(part))
    for anchor in anchors:
        out += blob(anchor.raw) + blob(b''.join(anchor.siblings))
    return out


def restore(data):
    cursor = 0

    def read(n):
        nonlocal cursor
        field = data[cursor:cursor+n]
        if len(field) != n:
            raise ValueError('incomplete backup')
        cursor += n
        return field

    def width(size):
        return int.from_bytes(read(size), 'little')

    def sized():
        tag = width(1)
        if tag < 253:
            return read(tag)
        size = width({253: 2, 254: 4, 255: 8}[tag])
        if size < {253: 253, 254: 65536, 255: 2**32}[tag]:
            raise ValueError('noncanonical backup length')
        return read(size)

    def hashes():
        raw = sized()
        if len(raw) % 32:
            raise ValueError('misaligned hashes')
        return tuple(raw[i:i+32] for i in range(0, len(raw), 32))

    if read(4) != b'QD3\x01':
        raise ValueError('backup format')
    index, window, a, b = (width(4) for _ in range(4))
    proofs = tuple(hashes() for _ in range(3))
    outside = hashes()
    anchors = tuple(Anchor(sized(), hashes()) for _ in range(2))
    if cursor != len(data):
        raise ValueError('trailing backup bytes')
    return index, window, (a, b), proofs, outside, anchors
