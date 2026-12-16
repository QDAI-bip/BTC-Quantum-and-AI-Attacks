"""Reversibility and scope of the detached single-member archive encoding."""
from dataclasses import replace
import unittest

from test_solo_wire5 import ACTIVATION, CHAIN, HEIGHTS, payment_fixture
from qday_benchmark import MARKER, coinbase
from qday_proofs import MissingHistory
from qday_wire import Output, hash256, measures
from solo_bip340 import verify
from solo_wire5 import (MAX_ANCHOR, ROOT_STUB, Reader, compact_coinbase, parse_payment,
                        read_coinbase, restore_payment, verify_payment, wallet_backup)


class CompactArchiveTests(unittest.TestCase):
    def test_roundtrip_rewrites_only_one_output_script(self):
        root = bytes(range(32))
        tx = coinbase(HEIGHTS[0], root, extra_script=ROOT_STUB)
        lookalike = Output(1234, b'\x00' + MARKER + root)
        marker = tx.outputs[-1]
        for pos in range(4):
            outputs = [*tx.outputs[:-1], lookalike]
            outputs.insert(pos, marker)
            original = replace(tx, outputs=tuple(outputs)).wire(False)
            outputs[pos] = replace(marker, script=ROOT_STUB)
            expected = replace(tx, outputs=tuple(outputs)).wire(False)
            self.assertEqual(compact_coinbase(original), expected)
            reader = Reader(expected + b'next field')
            self.assertEqual(read_coinbase(reader, restore_root=root), original)
            self.assertEqual(reader.read(10), b'next field')
            reader.finish()

    def test_ambiguity_and_ineligible_anchors(self):
        root = bytes(32)
        tx = coinbase(HEIGHTS[0], root)
        for extra in (ROOT_STUB, MARKER + root, MARKER + b'x'):
            extra_tx = replace(tx, outputs=(*tx.outputs, Output(0, extra)))
            with self.assertRaises(ValueError):
                compact_coinbase(extra_tx.wire(False))
        for scripts in ((ROOT_STUB, ROOT_STUB), (MARKER + root, ROOT_STUB), (b'\x51',)):
            data = replace(tx, outputs=tuple(Output(0, s) for s in scripts)).wire(False)
            with self.assertRaises(ValueError):
                read_coinbase(Reader(data), restore_root=root)
        with self.assertRaises(ValueError):
            compact_coinbase(tx.wire(False) + b'x')
        with self.assertRaises(ValueError):
            compact_coinbase(tx.wire())

    def test_bound_applies_to_reconstructed_original(self):
        tx = coinbase(HEIGHTS[0], bytes(32))
        filler = tuple(Output(0, bytes(9900)) for _ in range(6))
        enlarged = replace(tx, outputs=(*tx.outputs, *filler, Output(0, bytes(300))))
        # A 253+ byte script keeps its 3-byte CompactSize when extended.
        n = 300 + MAX_ANCHOR - len(enlarged.wire(False))
        self.assertGreaterEqual(n, 253)
        def filled(size, stub):
            outputs = list(enlarged.outputs)
            if stub:
                outputs[2] = Output(0, ROOT_STUB)
            outputs[-1] = Output(0, bytes(size))
            return replace(tx, outputs=tuple(outputs)).wire(False)
        raw = filled(n, False)
        self.assertEqual(len(raw), MAX_ANCHOR)
        packed = compact_coinbase(raw)
        self.assertEqual(read_coinbase(Reader(packed), restore_root=bytes(32)), raw)
        with self.assertRaises(ValueError):
            read_coinbase(Reader(filled(n + 1, True)), restore_root=bytes(32))

    def test_same_payment_both_modes_and_independent_restore(self):
        full, _, _, _ = payment_fixture()
        packed, profile, coins, active = payment_fixture(compact_roots=True)
        tx, _ = parse_payment(packed)
        reference, _ = parse_payment(full)
        self.assertEqual(tx.txid(), reference.txid())
        self.assertNotEqual(hash256(packed), hash256(full))
        self.assertEqual(tuple(a - b for a, b in zip(measures(reference), measures(tx))),
                         (0, 64, 64, 16))
        checks = []
        def auth(key, msg, sig):
            checks.append((key, msg, sig))
            return verify(key, msg, sig)
        self.assertTrue(verify_payment(full, profile, CHAIN, coins, active, 900_025, ACTIVATION, auth))
        previous, checks = checks, []
        backup = wallet_backup(profile, packed)
        del profile
        self.assertEqual(restore_payment(backup, CHAIN, coins, active, 900_025, ACTIVATION, auth), packed)
        self.assertEqual(len(checks), 2)
        self.assertEqual(checks, previous)
        other = dict(active)
        other[HEIGHTS[0]] = active[HEIGHTS[1]]
        with self.assertRaises(ValueError):
            restore_payment(backup, CHAIN, coins, other, 900_025, ACTIVATION, verify)
        with self.assertRaises(MissingHistory):
            restore_payment(backup, CHAIN, coins, {}, 900_025, ACTIVATION, verify)

    def test_scope_and_full_fallback(self):
        with self.assertRaises(ValueError):
            payment_fixture(n=2, compact_roots=True)
        def ambiguous(height, root):
            return coinbase(height, root, extra_outputs=(Output(0, ROOT_STUB),))
        full, p, coins, active = payment_fixture(anchor_builder=ambiguous)
        self.assertTrue(verify_payment(full, p, CHAIN, coins, active, 900_025, ACTIVATION, verify))
        with self.assertRaises(ValueError):
            payment_fixture(compact_roots=True, anchor_builder=ambiguous)


if __name__ == '__main__':
    unittest.main()
