"""Isoliertes Endpunktmodell mit öffentlichen Testschlüsseln. Keine Netzwerkschnittstelle."""
from dataclasses import dataclass, replace
from hashlib import sha256
from pathlib import Path
from struct import pack
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "06_Research_Tools"))
from solo_bip340 import fixture_key, fixture_sign, verify

DEPTH, STEP, MARGIN = 2, 10, 6
SEQUENCE = 0xfffffffd
KEY = fixture_key(0)


def digest(data):
    return sha256(data).digest()


def tagged(label, data):
    prefix = digest(label.encode("ascii"))
    return digest(prefix + prefix + data)


def u32(value):
    return pack("<I", value)


def field(data):
    if len(data) >= 253:
        raise ValueError("Modell verwendet nur kurze CompactSize-Felder")
    return bytes([len(data)]) + data


def node(left, right):
    return tagged("test/node", left + right)


NETWORK = digest(b"synthetic-network")
PROFILE = tagged("test/profile", NETWORK + pack("<III", DEPTH, STEP, MARGIN))
SECRETS = [digest(b"public-test-only" + u32(j)) for j in range(1, 5)]


def leaf(index, secret, public_key):
    return tagged("test/leaf", PROFILE + public_key + u32(index) + secret)


def policy():
    levels = [[leaf(j, secret, KEY) for j, secret in enumerate(SECRETS, 1)]]
    for _ in range(DEPTH):
        level = levels[-1]
        levels.append([node(a, b) for a, b in zip(level[::2], level[1::2])])
    root = tagged("test/lock", PROFILE + KEY + levels[-1][0])
    paths = [tuple(levels[r][(i >> r) ^ 1] for r in range(DEPTH))
             for i in range(len(SECRETS))]
    return root, paths


LOCK, PATHS = policy()


@dataclass(frozen=True)
class Coin:
    outpoint: bytes
    height: int
    value: int
    script: bytes


@dataclass(frozen=True)
class Payment:
    locktime: int
    recipient: bytes = digest(b"Bob")
    amount: int = 100_000_000
    change: int = 9_999_000
    sequence: int = SEQUENCE

    def outputs(self):
        # 0x60 steht nur im lokalen Test für eine nicht vergebene Modellrolle.
        return (pack("<Q", self.amount) + field(b"\x60\x20" + self.recipient)
                + pack("<Q", self.change) + field(b"\x60\x20" + digest(b"change")))


MAIN = Coin(digest(b"funding") + u32(0), 99, 110_000_000, b"\x60\x20" + LOCK)


def make_receipt(payment, index, height, secret=None, value=1_000):
    if secret is None:
        secret = SECRETS[index - 1]
    program = commitment(payment, MAIN, value, index, secret)
    script = b"\x60\x21\x01" + program
    # Synthetischer Outpoint, keine behauptete Bestätigung oder echte TXID.
    return Coin(digest(b"V" + script) + u32(0), height, value, script)


def commitment(payment, main, value, index, secret):
    terms = pack("<QQIIII", main.value, value, 2, payment.locktime,
                 payment.sequence, payment.sequence)
    effect = tagged("test/effect", PROFILE + main.outpoint + terms
                    + b"\x02" + payment.outputs())
    return tagged("test/receipt", PROFILE + main.script[2:] + u32(index) + secret + effect)


def signature_message(payment, main, receipt):
    # BIP 341 DEFAULT, ext_flag 0, kein Annex, Input 0, zwei Inputs.
    context = (b"\x00" + u32(2) + u32(payment.locktime)
               + digest(main.outpoint + receipt.outpoint)
               + digest(pack("<QQ", main.value, receipt.value))
               + digest(field(main.script) + field(receipt.script))
               + digest(u32(payment.sequence) * 2)
               + digest(payment.outputs()) + b"\x00" + u32(0))
    return tagged("TapSighash", b"\x00" + context)


def witness(payment, receipt, index=1, main=MAIN):
    signature = fixture_sign(0, signature_message(payment, main, receipt))
    return (KEY, SECRETS[index - 1], *PATHS[index - 1], signature)


def check(payment, coins, tip, stack, extra_stack=()):
    # Die Testeingabe ist die geordnete Liste der aufgelösten Coins.
    # Übrige Block- und Transaktionsregeln sind außerhalb des Modells.
    if len(coins) != 2 or extra_stack or len(stack) != DEPTH + 3:
        return "shape"
    main, receipt = coins
    if (len(main.script) != 34 or main.script[:2] != b"\x60\x20"
            or len(receipt.script) != 35 or receipt.script[:3] != b"\x60\x21\x01"
            or main.outpoint == receipt.outpoint):
        return "roles"
    if (payment.sequence != SEQUENCE or not MARGIN < payment.locktime < 500_000_000
            or tip < payment.locktime):
        return "finality"
    deadline = payment.locktime - MARGIN
    index, rest = divmod(deadline - main.height, STEP)
    if rest or not 1 <= index <= 2 ** DEPTH:
        return "deadline"
    if not main.height < receipt.height <= deadline:
        return "height"
    if any(len(item) != 32 for item in stack[:-1]) or len(stack[-1]) != 64:
        return "length"
    key, secret, *siblings, signature = stack
    current = leaf(index, secret, key)
    for level, sibling in enumerate(siblings):
        if ((index - 1) >> level) & 1:
            current = node(sibling, current)
        else:
            current = node(current, sibling)
    if tagged("test/lock", PROFILE + key + current) != main.script[2:]:
        return "root"
    if commitment(payment, main, receipt.value, index, secret) != receipt.script[3:]:
        return "effect"
    if not verify(key, signature_message(payment, main, receipt), signature):
        return "signature"
    return "accept"


def run():
    results = []

    def expect(name, expected, actual):
        if expected != actual:
            raise ValueError((name, expected, actual))
        results.append((name, actual))

    bob = Payment(115)
    first = make_receipt(bob, 1, 105)
    original = witness(bob, first)
    for height, result in [(99, "height"), (100, "accept"), (105, "accept"),
                           (109, "accept"), (110, "height")]:
        expect(f"identische Bytes, Beleg in {height}", result,
               check(bob, [MAIN, replace(first, height=height)], 115, original))
    expect("Elternhöhe 114", "finality", check(bob, [MAIN, first], 114, original))
    expect("späte Wiederholung", "accept", check(bob, [MAIN, first], 12345, original))
    expect("V allein", "shape", check(bob, [first], 115, original))
    expect("Rollen vertauscht", "roles", check(bob, [first, MAIN], 115, original))
    expect("extra Witness", "shape", check(bob, [MAIN, first], 115, original, (b"x",)))
    expect("Signatur fehlt", "shape", check(bob, [MAIN, first], 115, original[:-1]))
    expect("falsche Signatur", "signature",
           check(bob, [MAIN, first], 115, original[:-1] + (bytes(64),)))
    expect("gemischter Pfad", "root",
           check(bob, [MAIN, first], 115, original[:2] + PATHS[2] + original[-1:]))
    for name, change, reason in [
        ("Empfänger", {"recipient": digest(b"Carol")}, "effect"),
        ("Betrag", {"amount": 99_999_999}, "effect"),
        ("Rückgeld", {"change": 9_998_999}, "effect"),
        ("anderes Blatt", {"locktime": 125}, "root"),
        ("Zwischenhöhe", {"locktime": 116}, "deadline"),
        ("letzte Frist überschritten", {"locktime": 155}, "deadline"),
        ("finale Sequenz", {"sequence": 0xffffffff}, "finality"),
    ]:
        other = replace(bob, **change)
        expect(name, reason, check(other, [MAIN, first], 160, witness(other, first)))
    twin = replace(MAIN, outpoint=digest(b"other") + u32(1))
    expect("anderer Outpoint", "effect",
           check(bob, [twin, first], 115, witness(bob, first, main=twin)))
    for index in (2, 3, 4):
        later = Payment(105 + STEP * index)
        early = make_receipt(later, index, 108)
        expect(f"vorzeitige Eintragung für Blatt {index}", "accept",
               check(later, [MAIN, early], later.locktime, witness(later, early, index)))
    foreign = make_receipt(bob, 1, 103, secret=digest(b"foreign"))
    expect("eigene fremde Berechtigung", "effect",
           check(bob, [MAIN, foreign], 115, witness(bob, foreign)))
    alternate = replace(bob, recipient=digest(b"alternative"))
    second = make_receipt(alternate, 1, 109)
    alternate_witness = witness(alternate, second)
    expect("zweite echte Wahl oder ersetzter Block 109", "accept",
           check(alternate, [MAIN, second], 115, alternate_witness))
    expect("gleiche Alternative erst nach Schließung", "height",
           check(alternate, [MAIN, replace(second, height=116)], 130, alternate_witness))
    for name, result in results:
        print(f"{name} -> {result}")
    print(f"{len(results)} Erwartungen erfüllt")


def sizes(depth):
    # 1 Input mit 64-Byte-Signatur in A. V hat 35 Scriptbytes.
    a_weight = 4 * (10 + 41 + 44) + 2 + 1 + 65
    c_extra = 2 + 1 + 33 * (2 + depth) + 65 + 1
    c_weights = [4 * (10 + 82 + 43 * count) + c_extra for count in (1, 2)]
    totals = [(a_weight + 3) // 4 + (weight + 3) // 4 for weight in c_weights]
    print(f"m={depth}, WU(A,C1,C2)={a_weight},{c_weights[0]},{c_weights[1]}, "
          f"vB(A+C1,A+C2)={totals}")


if __name__ == "__main__":
    run()
    for depth in (0, 2, 10, 16):
        sizes(depth)
