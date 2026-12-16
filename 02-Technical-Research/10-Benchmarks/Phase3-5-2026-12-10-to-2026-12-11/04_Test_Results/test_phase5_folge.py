"""Public three-wallet single-output spend and backup experiment, no Core chain."""
from dataclasses import dataclass, replace
import sys
import unittest
from unittest.mock import patch

from phase5_solo_messung import (ACTIVATION, ANCHOR_TX_COUNT, CHAIN,
                                 SETUP_HEIGHT, WITNESS_RESERVED, witness_commitment)
import solo_bip340
from qday_benchmark import coinbase
from qday_proofs import Anchor, HeaderRef, Opening, Verifier, bitcoin_tree, digest, levels, proof
from qday_wire import Input, Output, Tx, le, measures
from solo_wire5 import (Coin, IndependentProfile, LOCK_PREFIX, Profile, encode_payment,
                        parse_payment, restore_payment, verify_payment, wallet_backup)

WINDOWS = 4
ROLES = (2, 0)
PUBLIC_TEST_SCALARS = ((11, 13, 17), (19, 23, 29), (31, 37, 41))
# These public test data are independent of the ECC fixture scalars.
PUBLIC_SEEDS = ((b'alpha', b'beta', b'gamma'), (b'delta', b'epsilon', b'zeta'),
                (b'eta', b'theta', b'iota'))


class Wallet:
    def __init__(self, owner, address):
        self.owner = owner
        self.profile = IndependentProfile(CHAIN, digest(b'followup/address', address), 1, WINDOWS)
        with patch.object(solo_bip340, 'FIXTURE_SCALARS', PUBLIC_TEST_SCALARS[owner]):
            self.keys = tuple(solo_bip340.fixture_key(i) for i in range(3))
        v = Verifier(1, WINDOWS, self.profile.context(), bytes(32), {}, solo_bip340.verify)
        self.leaves = [tuple(v.leaf(0, j, s, self.keys[s], self.secret(j, s))
                             for s in range(3)) for j in range(WINDOWS)]
        self.schedule = levels(b'window', [digest(b'member', *leaves) for leaves in self.leaves])
        self.script = LOCK_PREFIX + v.lock(0, self.schedule[-1][0])

    def secret(self, j, s):
        return digest(b'followup/window', PUBLIC_SEEDS[self.owner][s],
                      self.profile.rho, le(j), le(s))


@dataclass
class Payment:
    raw: bytes
    wallet: Wallet
    coins: dict
    history: dict
    tip: int
    anchors: tuple

    def valid(self, raw=None, coins=None, profile=None):
        return verify_payment(self.raw if raw is None else raw, profile or self.wallet.profile,
                              CHAIN, self.coins if coins is None else coins, self.history,
                              self.tip, ACTIVATION, solo_bip340.verify)


def authorize(wallet, parent, vout, coins, outputs, j, heights, tip):
    coin = coins[parent.txid(), vout]
    if coin.script != wallet.script or parent.outputs[vout] != Output(coin.value, coin.script):
        raise ValueError('owner cannot authenticate the previous output')
    verifier = Verifier(1, WINDOWS, wallet.profile.context(), parent.txid(),
                        {0: (coin.value, coin.script[2:])}, solo_bip340.verify,
                        singleton_vout=vout)
    tx = Tx((Input(parent.txid(), vout),), outputs)
    opening = Opening(0, tx, ROLES, tuple(wallet.keys[s] for s in ROLES),
                      tuple(wallet.secret(j, s) for s in ROLES), (),
                      wallet.leaves[j][1])
    message = verifier.intent(opening, j, verifier.utxos[0])
    signatures = []
    with patch.object(solo_bip340, 'FIXTURE_SCALARS', PUBLIC_TEST_SCALARS[wallet.owner]):
        for role, slot in enumerate(ROLES):
            envelope = digest(b'authorization', verifier.context, le(j), le(0),
                              bytes((role, slot)), opening.secrets[role], message)
            signatures.append(solo_bip340.fixture_sign(slot, envelope))
    opening = replace(opening, signatures=tuple(signatures))
    _, a, b = verifier.claims(opening, j)
    history, evidence, carriers = {}, [], []
    for height, record in zip(heights, (a, b)):
        cb = coinbase(height, record)
        payout, _, data = cb.outputs
        cb = replace(cb, outputs=(payout, witness_commitment(ANCHOR_TX_COUNT), data))
        root, branch = bitcoin_tree(cb.txid(), ANCHOR_TX_COUNT)
        history[height] = HeaderRef(digest(b'followup/block', le(height), root), root, ANCHOR_TX_COUNT)
        evidence.append(Anchor(cb.wire(False), branch))
        carriers.append(cb)
    raw = encode_payment(opening, wallet.profile, j, heights, ((), (), ()),
                         proof(wallet.schedule, WINDOWS, (j,)), evidence, compact_roots=True)
    return Payment(raw, wallet, coins.copy(), history, tip, tuple(carriers))


def apply_confirmed(payment, height):
    if height != payment.tip + 1 or not payment.valid():
        raise ValueError('invalid spend in synthetic parent view')
    result = payment.coins.copy()
    tx = parse_payment(payment.raw)[0]
    prev = tx.inputs[0]
    del result[prev.txid, prev.index]
    for i, out in enumerate(tx.outputs):
        result[tx.txid(), i] = Coin(out.value, out.script, height)
    return tx, result


def make_graph():
    source, receiver, change = [Wallet(i, name) for i, name in enumerate(
        (b'source/first', b'receiver/first', b'change/first'))]
    cb_input = Input(bytes(32), 0xffffffff, b'\x03' + le(SETUP_HEIGHT)[:3],
                     sequence=0xffffffff, witness=(WITNESS_RESERVED,))
    setup = Tx((cb_input,), (Output(250_000, source.script), witness_commitment(1)))
    coins = {(setup.txid(), 0): Coin(250_000, source.script, SETUP_HEIGHT, coinbase=True)}
    source_c = authorize(source, setup, 0, coins, (Output(140_000, receiver.script),
                         Output(100_000, change.script)), 0, (900_010, 900_011), 900_025)
    parent, coins = apply_confirmed(source_c, 900_026)
    receive_c = authorize(receiver, parent, 0, coins,
                          (Output(80_000, Wallet(0, b'source/repaid').script),
                           Output(55_000, Wallet(1, b'receiver/next').script)),
                          2, (900_042, 900_044), 900_065)
    # Both authorizations use the same parent UTXO view; their inputs are disjoint.
    change_c = authorize(change, parent, 1, coins,
                         (Output(60_000, Wallet(1, b'receiver/another').script),
                          Output(36_000, Wallet(2, b'change/next').script)),
                         2, (900_046, 900_048), 900_065)
    # The four distinct anchors for the followups coexist on one synthetic active branch.
    history = {**source_c.history, **receive_c.history, **change_c.history}
    receive_c.history = change_c.history = history
    return setup, source_c, receive_c, change_c


class FollowupTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.setup, cls.source, cls.receiver, cls.change = make_graph()

    def test_receive_and_spend_both_outpoints(self):
        for payment in (self.source, self.receiver, self.change):
            self.assertTrue(payment.valid())
        parent, coins = apply_confirmed(self.source, 900_026)
        self.assertEqual(len(coins), 2)
        self.assertEqual(len({s for p in (self.source, self.receiver, self.change)
                              for s in p.wallet.keys}), 9)
        for i, payment in enumerate((self.receiver, self.change)):
            txin = parse_payment(payment.raw)[0].inputs[0]
            self.assertEqual((txin.txid, txin.index), (parent.txid(), i))
            self.assertEqual(coins[parent.txid(), i].script, payment.wallet.script)
        _, after_first = apply_confirmed(self.receiver, 900_066)
        change = replace(self.change, coins=after_first)
        _, final = apply_confirmed(change, 900_066)
        self.assertEqual(len(final), 4)
        self.assertFalse(self.receiver.valid(coins=final))
        self.assertFalse(self.change.valid(coins=final))

    def test_restore_authorized_change_without_wallet_object(self):
        item = self.change
        backup = wallet_backup(item.wallet.profile, item.raw)
        restored = restore_payment(backup, CHAIN, item.coins, item.history,
                                   item.tip, ACTIVATION, solo_bip340.verify)
        self.assertEqual(restored, item.raw)
        self.assertEqual(parse_payment(restored)[0].inputs[0].index, 1)

    def test_wrong_outpoint_even_with_identical_prevout_properties(self):
        item = self.change
        tx = parse_payment(item.raw)[0]
        inp = tx.inputs[0]
        changed = replace(tx, inputs=(replace(inp, index=0),)).wire()
        shadow_view = {(inp.txid, 0): item.coins[inp.txid, 1]}
        self.assertFalse(item.valid(changed, shadow_view))

    def test_other_policy_window_and_value(self):
        item = self.receiver
        tx = parse_payment(item.raw)[0]
        inp = tx.inputs[0]
        witness = inp.witness[0]
        legacy = Profile(CHAIN, item.wallet.profile.rho, 1, WINDOWS)
        self.assertFalse(item.valid(profile=legacy))
        for payload in (b'\x52' + witness[1:], witness[:1] + le(1) + witness[5:]):
            self.assertFalse(item.valid(replace(tx, inputs=(replace(inp, witness=(payload,)),)).wire()))
        coin = item.coins[inp.txid, inp.index]
        self.assertFalse(item.valid(coins={(inp.txid, inp.index): replace(coin, value=coin.value + 1)}))


def results():
    setup, source, receiver, change = make_graph()
    print("Synthetische Folgezahlung · N=1, W=4, je Ankerblock 27 Einträge")
    print("Position\tBasis-B\tRoh-B\tWU\tvB")
    setup_size = measures(setup)
    print("Setup-Coinbase", *setup_size, sep="\t")
    totals = [setup_size]
    for name, item in (("Quelle", source), ("Empfänger", receiver), ("Rückgeld", change)):
        if not item.valid():
            raise ValueError(name)
        tx = parse_payment(item.raw)[0]
        spend_size = measures(tx)
        print(f"{name} C", *spend_size, sep="\t")
        anchors = [measures(carrier) for carrier in item.anchors]
        print(f"{name} A+B", *(sum(values) for values in zip(*anchors)), sep="\t")
        totals.extend([*anchors, spend_size])
    print("Zusammen · eine Einrichtung, sechs Anker, drei Zahlungen",
          *(sum(values) for values in zip(*totals)), sep="\t")
    print("Echte BIP-340-Prüfungen mit öffentlichen Testschlüsseln. Die Eltern-UTXOs und")
    print("aktive Header/nTx sind synthetisch. Geprüft ist der Restore einer bereits")
    print("autorisierten Zahlung. Seed-Restore und eine weitere Ausgabe der vier End-UTXOs sind offen.")


if __name__ == '__main__':
    outcome = unittest.main(exit=False, verbosity=2, testRunner=unittest.TextTestRunner(
        stream=sys.stdout, verbosity=2)).result
    if not outcome.wasSuccessful():
        sys.exit(1)
    results()
