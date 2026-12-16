"""Public research fixtures and BIP340 verification of 32-byte Q-Day digests."""
from hashlib import sha256

FIELD = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEFFFFFC2F
ORDER = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141
GENERATOR = (
    0x79BE667EF9DCBBAC55A06295CE870B07029BFCDB2DCE28D959F2815B16F81798,
    0x483ADA7726A3C4655DA4FBFC0E1108A8FD17B448A68554199C47D08FFB10D4B8,
)
FIXTURE_SCALARS = (3, 5, 7)


def word(x):
    return x.to_bytes(32, 'big')


def tagged(tag, data):
    prefix = sha256(b'BIP0340/' + tag).digest()
    return sha256(prefix + prefix + data).digest()


def add(a, b):
    if a is None:
        return b
    if b is None:
        return a
    x, y = a
    u, v = b
    if x == u:
        if (y + v) % FIELD == 0:
            return None
        slope = (3*x*x) * pow(2*y, -1, FIELD)
    else:
        slope = (v-y) * pow(u-x, -1, FIELD)
    slope %= FIELD
    rx = (slope*slope - x - u) % FIELD
    return rx, (slope*(x-rx) - y) % FIELD


def mul(scalar, point):
    result = None
    while scalar:
        if scalar & 1:
            result = add(result, point)
        point = add(point, point)
        scalar >>= 1
    return result


def challenge(rx, key, message):
    return int.from_bytes(tagged(b'challenge', rx + key + message), 'big') % ORDER


def verify(key, message, signature):
    if (len(key), len(message), len(signature)) != (32, 32, 64):
        return False
    x = int.from_bytes(key, 'big')
    r = int.from_bytes(signature[:32], 'big')
    s = int.from_bytes(signature[32:], 'big')
    if x >= FIELD or r >= FIELD or s >= ORDER:
        return False
    rhs = (x**3 + 7) % FIELD
    y = pow(rhs, (FIELD + 1)//4, FIELD)
    if y*y % FIELD != rhs:
        return False
    pub = (x, FIELD-y if y % 2 else y)
    e = challenge(signature[:32], key, message)
    check = add(mul(s, GENERATOR), mul((-e) % ORDER, pub))
    return check is not None and check[0] == r and check[1] % 2 == 0


def _fixture(slot):
    if slot not in range(len(FIXTURE_SCALARS)):
        raise ValueError('unknown public test slot')
    scalar = FIXTURE_SCALARS[slot]
    x, y = mul(scalar, GENERATOR)
    return (ORDER-scalar if y % 2 else scalar), word(x)


def fixture_key(slot):
    return _fixture(slot)[1]


def fixture_sign(slot, message):
    """Fixed public test keys only. No secret-key input or wallet interface."""
    if len(message) != 32:
        raise ValueError('Q-Day expects a 32-byte digest')
    scalar, key = _fixture(slot)
    t = bytes(a ^ b for a, b in zip(word(scalar), tagged(b'aux', bytes(32))))
    k = int.from_bytes(tagged(b'nonce', t + key + message), 'big') % ORDER
    if k == 0:
        raise ValueError('invalid fixture nonce')
    rx, ry = mul(k, GENERATOR)
    k = ORDER-k if ry % 2 else k
    sig = word(rx) + word((k + challenge(word(rx), key, message)*scalar) % ORDER)
    return sig
