"""Endliches Modell für Untersuchung 11. Keine Bitcoin-Validierungssoftware."""
from hashlib import sha256
from itertools import product
from struct import pack
import hmac

BASIS = 2048
LIMITS = (2047, 2047, 511)
GENESIS = sha256(b"Beispielnetz").digest()
PUBKEY = sha256(b"symbolischer Public Key").digest()
OUTPOINT = sha256(b"Beispiel-Funding").digest() + pack("<I", 1)
SEED = sha256(b"oeffentliches Testmaterial").digest()


def tagged(label, data):
    tag = sha256(b"Modell/" + label).digest()
    return sha256(tag + tag + data).digest()


def mac(key, data):
    return hmac.digest(key, data, "sha256")


def digits(height, base=BASIS, count=3):
    if not 0 <= height < base ** count:
        raise ValueError("Höhe außerhalb der Darstellung")
    return tuple(height // base ** j % base for j in range(count))


def expand(indexes, base):
    return sum(value * base ** j for j, value in enumerate(indexes))


def step(chain, index, value):
    return tagged(b"step", GENESIS + pack("<BH", chain, index) + value)


def prepare(chain, limit):
    values = [None] * (limit + 1)
    values[limit] = mac(SEED, b"end" + GENESIS + bytes([chain]))
    for index in range(limit, 0, -1):
        values[index - 1] = step(chain, index, values[index])
    return values


def opening(chains, height):
    return tuple(values[index] for values, index in zip(chains, digits(height)))


def recover_starts(height, disclosed):
    if not 0 <= height < 2 ** 31 or len(disclosed) != len(LIMITS):
        raise ValueError("Ungültige Höhe oder Anzahl der Öffnungen")
    roots = []
    for chain, (index, value) in enumerate(zip(digits(height), disclosed)):
        if len(value) != 32:
            raise ValueError("Ungültige Länge")
        for position in range(index, 0, -1):
            value = step(chain, position, value)
        roots.append(value)
    return b"".join(roots)


def lock(starts):
    return tagged(b"lock", GENESIS + PUBKEY + starts)


def receipt(starts, recipient, amount=60_000_000, outpoint=OUTPOINT):
    # Symbolische Scripts mit je 34 Bytes. Der Empfängername ersetzt das Programm.
    def output(label, value):
        script = b"\x51\x20" + sha256(label).digest()
        return pack("<QB", value, len(script)) + script

    outputs = b"\x02" + output(recipient, amount) + output(b"Wechsel", 39_999_000)
    context = pack("<QQiIII", 100_000_000, 1_000, 2, 0, 0xfffffffd, 0xfffffffd)
    effect = tagged(b"effect", GENESIS + outpoint + context + outputs)
    key = tagged(b"key", GENESIS + PUBKEY + outpoint + starts)
    return mac(key, b"receipt" + effect)


def check(condition, message):
    if not condition:
        raise ValueError(message)


def test_order():
    # Alle durch Rückwärts-Hashen erreichbaren Höhenpaare im kleinen Raum.
    count = 0
    for start in range(8 ** 3):
        places = digits(start, 8)
        for choice in product(*(range(value + 1) for value in places)):
            check(expand(choice, 8) <= start, "Spätere Höhe ableitbar")
            count += 1
    print(f"Basis 8, drei Stellen: {count} ableitbare Paare, kein Anstieg.")


def test_receipts():
    chains = [prepare(j, limit) for j, limit in enumerate(LIMITS)]
    starts = b"".join(chain[0] for chain in chains)
    expected_lock = lock(starts)
    original = receipt(starts, b"Bob")
    first = 950_123
    last = 950_272
    for height in (1, 2047, 2048, first, last, 2 ** 22 - 1, 2 ** 22, 2 ** 31 - 1):
        check(recover_starts(height, opening(chains, height)) == starts, "Öffnung")
    disclosed = opening(chains, first)
    reconstructed = recover_starts(first, disclosed)
    check(lock(reconstructed) == expected_lock, "Lock")
    check(receipt(reconstructed, b"Bob") == original, "Korrekte Zahlung")
    check(receipt(reconstructed, b"Eve") != original, "Ziel geändert")
    check(receipt(reconstructed, b"Bob", 59_999_999) != original, "Betrag geändert")
    other = bytes(36)
    check(receipt(reconstructed, b"Bob", outpoint=other) != original, "Replay")
    check(lock(recover_starts(last, disclosed)) != expected_lock, "Höhenwechsel")
    print(f"Rundlauf und Bindung geprüft. Übertrag {digits(first)} -> {digits(last)}.")

    # Bei ersetztem Präfix kann Eve ein neues Q für dieselbe Höhe vorbereiten.
    replacement = receipt(reconstructed, b"Eve")
    check(receipt(recover_starts(first, disclosed), b"Eve") == replacement, "Reorg")
    print("Neuer Beleg im Ersatzblock derselben Höhe öffnet für Eve.")

    # An einer echten Basis-2048-Grenze zwei Öffnungen zusammenfügen.
    before = opening(chains, last - 1)
    after = opening(chains, last)
    combined = (before[0], after[1], after[2])
    reachable = last + BASIS - 1
    check(recover_starts(reachable, combined) == starts, "Mischfall")
    print(f"Zwei Öffnungen für {last - 1} und {last} ergeben eine für {reachable}.")


def transaction_size(output_count, witnesses):
    # Native Inputs, 34-Byte-Scripts, alle Zähler und Itemlängen unter 253.
    base = 10 + 41 * len(witnesses) + 43 * output_count
    extra = 2 + sum(1 + sum(1 + size for size in stack) for stack in witnesses)
    weight = 4 * base + extra
    return weight, (weight + 3) // 4


def show_sizes():
    for name, a_inputs, c_inputs in [
        ("Übergang", [[32, 32, 32, 64]], [[32, 32, 64]]),
        ("Übergang mit Zusatzdaten im Coin", [[32, 32, 64]], [[32, 32, 64]]),
        ("Höhenbeleg, drei Ketten", [[64]], [[32, 32, 32, 32, 64], []]),
        ("Höhenbeleg, eine Kette", [[64]], [[32, 32, 64], []]),
    ]:
        a = transaction_size(1, a_inputs)
        c1 = transaction_size(1, c_inputs)
        c2 = transaction_size(2, c_inputs)
        print(f"{name}: (WU, vB) A={a}, C1={c1}, C2={c2}, "
              f"gesamt {a[1] + c1[1]} bzw. {a[1] + c2[1]} vB")


if __name__ == "__main__":
    test_order()
    test_receipts()
    show_sizes()
