"""White-box diagnostics for the supported physical output positions and windows."""
from dataclasses import replace
from unittest.mock import patch
import unittest

from test_solo_wire5 import ACTIVATION, CHAIN, payment_fixture
from qday_proofs import digest
from qday_wire import Input, Tx, le
from solo_bip340 import verify
import solo_wire5


def checked(raw, profile, coins, active):
    """Observe consumed witness bytes without changing parsing or validation."""
    readers = []
    parser = solo_wire5.parse_payment

    def observe(data):
        tx, witness_reader = parser(data)
        readers.append(witness_reader)
        return tx, witness_reader

    with patch.object(solo_wire5, "parse_payment", observe):
        accepted = solo_wire5.verify_payment(raw, profile, CHAIN, coins, active,
                                             900_100, ACTIVATION, verify)
    return accepted, readers[0].stream.tell()


class ChangePositionTests(unittest.TestCase):
    def test_solo_index_guard_precedes_proof(self):
        # Matching scripts at both positions isolate the positional predicate.
        # This duplicate exists only in this test, not as a wallet policy.
        def setup(outputs):
            return Tx((Input(digest(b"positional-test-funding"), 0),), outputs * 2)

        raw, profile, coins, active = payment_fixture(setup_builder=setup)
        tx, _ = solo_wire5.parse_payment(raw)
        funding = tx.inputs[0]
        self.assertEqual((profile.members, funding.index), (1, 0))
        coin = coins[(funding.txid, 0)]
        coins[(funding.txid, 1)] = coin
        accepted, length = checked(raw, profile, coins, active)
        self.assertTrue(accepted)
        self.assertEqual(length, len(funding.witness[0]))

        second = replace(tx, inputs=(replace(funding, index=1),))
        self.assertEqual(checked(second.wire(), profile, coins, active), (False, 1))
        # Same valid position with a damaged archive path reads beyond mode.
        payload = funding.witness[0]
        damaged = replace(funding, witness=(payload[:-1] + bytes([payload[-1] ^ 1]),))
        accepted, length = checked(replace(tx, inputs=(damaged,)).wire(), profile, coins, active)
        self.assertFalse(accepted)
        self.assertGreater(length, 1)

    def test_position_one_supported_by_two_member_setup(self):
        raw, profile, coins, active = payment_fixture(n=2)
        tx, _ = solo_wire5.parse_payment(raw)
        self.assertEqual((profile.members, tx.inputs[0].index), (2, 1))
        self.assertTrue(checked(raw, profile, coins, active)[0])

    def test_recipients_are_sizing_fixtures_and_single_window_is_exhausted(self):
        raw, profile, coins, active = payment_fixture()
        tx, _ = solo_wire5.parse_payment(raw)
        self.assertEqual([out.script for out in tx.outputs],
                         [solo_wire5.LOCK_PREFIX + digest(b"public-wallet", le(i))
                          for i in range(2)])
        self.assertEqual(profile.windows, 1)
        # Simulate the birth height of the child after the earliest valid C.
        # Retain known-good authentication data to isolate the time predicate.
        point, coin = next(iter(coins.items()))
        accepted, consumed = checked(raw, profile, {point: replace(coin, height=900_026)}, active)
        self.assertFalse(accepted)
        self.assertEqual(consumed, 13)  # mode, window and two anchor heights


if __name__ == "__main__":
    unittest.main()
