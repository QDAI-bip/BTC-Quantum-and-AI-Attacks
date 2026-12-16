"""Public end-to-end fixtures; executable with the repository's unittest discovery."""
from dataclasses import replace
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "06_Research_Tools"))
from qday_benchmark import coinbase
from qday_proofs import (Anchor, HeaderRef, MissingHistory, Opening, Verifier,
                         bitcoin_tree, digest, levels, proof)
from qday_wire import Input, Output, Tx, decode, le
from solo_bip340 import fixture_key, fixture_sign, verify
from solo_wire5 import (Coin, LOCK_PREFIX, Profile, encode_payment, parse_payment,
                        restore_payment, verify_payment, wallet_backup)

CHAIN = digest(b"public-test-chain")
HEIGHTS = (900_010, 900_011)
ACTIVATION = 899_000


def payment_fixture(n=1, windows=1, *, compact_roots=False, setup_builder=None,
                    anchor_builder=coinbase):
    profile = Profile(CHAIN, digest(b"public-test-group"), n, windows)
    index, window = n - 1, 0
    v = Verifier(n, windows, profile.context(), bytes(32), {}, verify)
    keys = tuple(fixture_key(slot) for slot in range(3))
    roles = (2, 0)

    def secret(i, j, s):
        return digest(b"public-test-secret", le(i), le(j), le(s))

    def leaves(i, j):
        return tuple(v.leaf(i, j, s, keys[s], secret(i, j, s)) for s in range(3))

    policies = [levels(b'policy', [digest(b'member', *leaves(i, j)) for i in range(n)])
                for j in range(windows)]
    schedule = levels(b'window', [p[-1][0] for p in policies])
    outputs = tuple(Output(250_000, LOCK_PREFIX + v.lock(i, schedule[-1][0]))
                    for i in range(n))
    setup = (setup_builder(outputs) if setup_builder is not None
             else Tx((Input(digest(b'public-test-funding'), 0),), outputs))
    is_coinbase = (len(setup.inputs) == 1 and setup.inputs[0].txid == bytes(32)
                   and setup.inputs[0].index == 0xffffffff)
    coins = {(setup.txid(), i): Coin(out.value, out.script, 899_900, coinbase=is_coinbase)
             for i, out in enumerate(outputs)}
    v.setup_id = setup.txid()
    v.utxos = {i: (out.value, out.script[2:]) for i, out in enumerate(outputs)}
    recipients = tuple(Output(100_000, LOCK_PREFIX + digest(b'public-wallet', le(i)))
                       for i in range(2))
    tx = Tx((Input(v.setup_id, index),), recipients)
    unlocked = tuple(secret(index, window, slot) for slot in roles)
    opening = Opening(index, tx, roles, tuple(keys[s] for s in roles),
                      unlocked, (), leaves(index, window)[1])
    msg = v.intent(opening, window, v.utxos[index])
    sigs = tuple(fixture_sign(s, digest(b'authorization', v.context, le(window), le(index),
                                        bytes([role, s]), unlocked[role], msg))
                 for role, s in enumerate(roles))
    opening = replace(opening, signatures=sigs)
    _, ka, kb = v.claims(opening, window)
    proofs = [proof(policies[window], n, [index])]
    anchors, active = [], {}
    for h, tag, record in zip(HEIGHTS, (b'A', b'B'), (ka, kb)):
        batch = [digest(b'opaque-other-record', tag, le(i)) for i in range(n)]
        batch[index] = record
        tree = levels(tag, batch)
        proofs.append(proof(tree, n, [index]))
        cb = anchor_builder(h, tree[-1][0])
        root, branch = bitcoin_tree(cb.txid(), 27)
        active[h] = HeaderRef(digest(b'public-block', le(h), root), root, 27)
        anchors.append(Anchor(cb.wire(False), branch))
    raw = encode_payment(opening, profile, window, HEIGHTS, proofs,
                         proof(schedule, windows, [window]), anchors, compact_roots=compact_roots)
    return raw, profile, coins, active


class SoloWireTests(unittest.TestCase):
    def test_exact_restore_without_opening_or_group(self):
        for n, windows in ((1, 1), (5, 4), (5, 3)):
            with self.subTest(n=n, windows=windows):
                raw, profile, coins, active = payment_fixture(n, windows)
                backup = wallet_backup(profile, raw)
                del profile
                restored = restore_payment(backup, CHAIN, coins, active, 920_000, ACTIVATION, verify)
                self.assertEqual(restored, raw)
                decoded = parse_payment(restored)[0]
                self.assertEqual(decoded.wire(), restored)
                self.assertEqual(decode(restored)[0], len(decoded.wire(False)))

    def test_activation_maturity_and_time(self):
        raw, p, coins, history = payment_fixture()
        def valid(tip, state=coins, activation=ACTIVATION):
            return verify_payment(raw, p, CHAIN, state, history, tip, activation, verify)
        self.assertFalse(valid(900_024))
        self.assertTrue(valid(900_025))
        self.assertFalse(valid(900_025, activation=900_000))
        point, coin = next(iter(coins.items()))
        self.assertFalse(valid(900_025, {point: replace(coin, height=900_000)}))
        cb = {point: replace(coin, height=899_999, coinbase=True)}
        self.assertFalse(valid(900_097, cb))
        self.assertTrue(valid(900_098, cb))

    def test_restore_needs_unspent_and_trusted_history(self):
        raw, p, coins, active = payment_fixture()
        backup = wallet_backup(p, raw)
        with self.assertRaises(ValueError):
            restore_payment(backup, CHAIN, {}, active, 920_000, ACTIVATION, verify)
        with self.assertRaises(ValueError):
            restore_payment(backup, bytes(32), coins, active, 920_000, ACTIVATION, verify)
        missing = dict(active)
        missing[HEIGHTS[0]] = replace(missing[HEIGHTS[0]], count=0)
        with self.assertRaises(MissingHistory):
            restore_payment(backup, CHAIN, coins, missing, 920_000, ACTIVATION, verify)

    def test_canonical_bytes_and_bound_signatures(self):
        raw, p, coins, active = payment_fixture()
        tx, _ = parse_payment(raw)
        funding = tx.inputs[0]
        payload = funding.witness[0]
        def checked(data):
            return verify_payment(data, p, CHAIN, coins, active, 920_000, ACTIVATION, verify)
        self.assertFalse(checked(raw + b"\x00"))
        self.assertFalse(checked(replace(tx, outputs=tx.outputs[::-1]).wire()))
        for offset in (0, 13, 14, 78, 142, 270, 302):
            damaged = bytearray(payload)
            damaged[offset] ^= 1
            changed = replace(funding, witness=(bytes(damaged),))
            self.assertFalse(checked(replace(tx, inputs=(changed,)).wire()))
        with self.assertRaises(ValueError):
            restore_payment(wallet_backup(p, raw)[:-1], CHAIN, coins, active,
                            920_000, ACTIVATION, verify)


if __name__ == "__main__":
    unittest.main()
