"""Public-input verification of independent solo payments; synthetic chain views."""
from dataclasses import dataclass, replace
import unittest

from test_phase5_folge import make_graph
from test_solo_wire5 import ACTIVATION, CHAIN as LEGACY_CHAIN, payment_fixture
from phase5_solo_messung import CHAIN
from qday_proofs import MissingHistory
from qday_benchmark import frontier
from solo_bip340 import verify
from solo_wire5 import SoloRules, parse_payment, verify_node_payment, verify_payment


@dataclass(frozen=True)
class PublicView:
    raw: bytes
    coins: dict
    history: dict
    tip: int

    def check(self, rules):
        return verify_node_payment(self.raw, rules, self.coins, self.history, self.tip)


class PublicNodeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        _, source, receiver, change = make_graph()
        cls.source, cls.receiver, cls.change = [
            PublicView(p.raw, p.coins.copy(), p.history.copy(), p.tip)
            for p in (source, receiver, change)
        ]
        cls.rules = SoloRules(CHAIN, 4, ACTIVATION)

    def test_followups_from_public_utxos_including_output_one(self):
        for view, expected_vout in ((self.source, 0), (self.receiver, 0), (self.change, 1)):
            with self.subTest(vout=expected_vout, tip=view.tip):
                inp = parse_payment(view.raw)[0].inputs[0]
                self.assertEqual(inp.index, expected_vout)
                self.assertTrue(view.check(self.rules))
                coins = view.coins.copy()
                del coins[inp.txid, inp.index]
                self.assertFalse(replace(view, coins=coins).check(self.rules))

    def test_wrong_rule_window_count_even_at_same_proof_depth(self):
        self.assertEqual(frontier(3, (0,)), frontier(4, (0,)))
        raw_tx, payload = parse_payment(self.source.raw)
        payload.uint(1)
        self.assertEqual(payload.uint(4), 0)
        self.assertEqual(raw_tx.inputs[0].index, 0)
        self.assertFalse(self.source.check(SoloRules(CHAIN, 3, ACTIVATION)))

    def test_wrong_chain_id(self):
        other = bytes([CHAIN[0] ^ 1]) + CHAIN[1:]
        self.assertFalse(self.change.check(SoloRules(other, 4, ACTIVATION)))

    def test_modified_public_rho_under_correct_rules(self):
        tx, _ = parse_payment(self.change.raw)
        inp = tx.inputs[0]
        payload = bytearray(inp.witness[0])
        # Mode, window, two heights, slots, secrets, keys, signatures, spare.
        rho_offset = 1 + 4 + 8 + 1 + 64 + 64 + 128 + 32
        payload[rho_offset] ^= 1
        changed = replace(tx, inputs=(replace(inp, witness=(bytes(payload),)),))
        self.assertEqual(changed.txid(), tx.txid())
        self.assertFalse(replace(self.change, raw=changed.wire()).check(self.rules))

    def test_valid_legacy_witness_and_unknown_mode_rejected(self):
        for compact in (False, True):
            with self.subTest(legacy_compact=compact):
                raw, policy, coins, active = payment_fixture(windows=4, compact_roots=compact)
                self.assertTrue(verify_payment(raw, policy, LEGACY_CHAIN, coins, active,
                                               900_025, ACTIVATION, verify))
                self.assertFalse(verify_node_payment(raw, SoloRules(LEGACY_CHAIN, 4, ACTIVATION),
                                                     coins, active, 900_025))
        tx, _ = parse_payment(self.change.raw)
        inp = tx.inputs[0]
        unknown = bytes([0xff]) + inp.witness[0][1:]
        other = replace(tx, inputs=(replace(inp, witness=(unknown,)),)).wire()
        self.assertFalse(replace(self.change, raw=other).check(self.rules))

    def test_missing_and_contradictory_history(self):
        _, fields = parse_payment(self.change.raw)
        fields.uint(1)
        fields.uint(4)
        a = fields.uint(4)
        missing = self.change.history.copy()
        del missing[a]
        with self.assertRaises(MissingHistory):
            replace(self.change, history=missing).check(self.rules)
        missing[a] = replace(self.change.history[a], count=0)
        with self.assertRaises(MissingHistory):
            replace(self.change, history=missing).check(self.rules)
        missing[a] = replace(self.change.history[a], merkle=bytes(32))
        self.assertFalse(replace(self.change, history=missing).check(self.rules))

    def test_rule_window_bounds(self):
        for windows in (-1, 0, 1025):
            with self.subTest(windows=windows), self.assertRaises(ValueError):
                SoloRules(CHAIN, windows, ACTIVATION)


if __name__ == "__main__":
    unittest.main()
