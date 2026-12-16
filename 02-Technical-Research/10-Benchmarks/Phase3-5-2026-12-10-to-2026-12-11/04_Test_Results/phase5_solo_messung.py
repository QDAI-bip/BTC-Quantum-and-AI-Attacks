"""Reproduce the full solo lifecycle from public fixtures. Run from any directory."""
import argparse
from dataclasses import replace

from test_solo_wire5 import ACTIVATION, CHAIN, HEIGHTS, payment_fixture
from qday_benchmark import coinbase
from qday_proofs import bitcoin_tree
from qday_wire import Input, Output, Tx, hash256, le, measures
from solo_bip340 import verify
from solo_wire5 import parse_payment, verify_payment

SETUP_HEIGHT = 899_900
ANCHOR_TX_COUNT = 27
WITNESS_RESERVED = bytes(32)
WITNESS_PREFIX = bytes.fromhex("6a24aa21a9ed")


def witness_commitment(count):
    # The model's other entries are synthetic transaction IDs. Giving them
    # empty witnesses makes their modeled wtxids equal their txids.
    witness_root, _ = bitcoin_tree(bytes(32), count)
    return Output(0, WITNESS_PREFIX + hash256(witness_root + WITNESS_RESERVED))


def measured_payment(windows, compact_roots):
    chain_txs = {}

    def block_reward_setup(outputs):
        txin = Input(bytes(32), 0xffffffff, b'\x03' + le(SETUP_HEIGHT)[:3],
                     sequence=0xffffffff, witness=(WITNESS_RESERVED,))
        tx = Tx((txin,), tuple(outputs) + (witness_commitment(1),))
        chain_txs["Setup"] = tx
        return tx

    def anchor_block(height, root):
        template = coinbase(height, root)
        payout, _, record = template.outputs
        tx = replace(template, outputs=(payout, witness_commitment(ANCHOR_TX_COUNT), record))
        chain_txs["A" if height == HEIGHTS[0] else "B"] = tx
        return tx

    raw, profile, coins, active = payment_fixture(
        n=1, windows=windows, compact_roots=compact_roots,
        setup_builder=block_reward_setup, anchor_builder=anchor_block)
    payment, payload = parse_payment(raw)
    if payload.uint(1) != (0x52 if compact_roots else 0x51):
        raise ValueError("fixture produced an unexpected witness mode")
    prev = payment.inputs[0]
    setup = chain_txs["Setup"]
    coin = coins[prev.txid, prev.index]
    if (prev.txid != setup.txid() or prev.index != 0 or not coin.coinbase
            or coin.height != SETUP_HEIGHT or
            (coin.value, coin.script) != (setup.outputs[0].value, setup.outputs[0].script)):
        raise ValueError("payment is not bound to the measured coinbase setup")
    for label, h in zip(("A", "B"), HEIGHTS):
        anchor = chain_txs[label]
        root, _ = bitcoin_tree(anchor.txid(), ANCHOR_TX_COUNT)
        if (active[h].merkle, active[h].count) != (root, ANCHOR_TX_COUNT):
            raise ValueError("historical root does not match the measured coinbase")
    if payment.wire() != raw or not verify_payment(
            raw, profile, CHAIN, coins, active, 900_025, ACTIVATION, verify):
        raise ValueError("solo payment did not satisfy the research verifier")
    chain_txs["C"] = payment
    return chain_txs


def report(show_hex=False):
    print("BIP Q-Day · Solo-Bruttomessung · direkt aus Coinbase finanzierter Output")
    print("Separate Messfixture: echtes Setup-Outpoint und BIP-340-Referenzsignaturen, N=1.")
    print("Setup-Coinbase bei Höhe 899900, synthetischer Block mit 1 Eintrag.")
    print("A/B bei 900010/900011, je 27 Modell-Einträge mit fünf txid-Geschwistern.")
    print("Die drei Coinbases enthalten ihren Witness mit 32-B-Reserved-Value sowie")
    print("den aus dem jeweiligen synthetischen wtxid-Baum berechneten BIP-141-Ausgang.")
    print("C wird gegen die mitgelieferte UTXO-/Headersicht am Eltern-Tip 900025 geprüft.")
    print("Zielskripte von C sind Größenfixtures, ihre spätere Ausgebbarkeit bleibt offen.")
    print("Kein Core-/PoW-Blocktest. Öffentliche Testschlüssel, keine produktiven Mittel.")
    print("Die normale payment_fixture hat eine unsigned Setup-Eingabe. Diese Messung")
    print("verwendet ein eigenes, neu gebundenes Coinbase-Setup ohne Funding-Signatur.")
    print("Volle Bytekosten jeder Setup-/Anker-Coinbase, keine Batchumlage.")
    print("W\tModus\tPosition\tBasis-B\tRoh-B\tWU\tvB")
    for windows in (1, 1024):
        previous = {}
        for mode, packed in (("0x51", False), ("0x52", True)):
            transactions = measured_payment(windows, packed)
            if previous:
                if any(previous[name].wire() != transactions[name].wire()
                       for name in ("Setup", "A", "B")):
                    raise ValueError("mode comparison changed the anchor or setup")
                if previous["C"].wire(False) != transactions["C"].wire(False):
                    raise ValueError("mode comparison changed the payment")
            previous = transactions
            stats = {name: measures(tx) for name, tx in transactions.items()}
            stats["A+B+C"] = tuple(sum(row) for row in zip(*(stats[k] for k in ("A", "B", "C"))))
            stats["Setup+A+B+C"] = tuple(a + b for a, b in zip(stats["Setup"], stats["A+B+C"]))
            for name, counts in stats.items():
                print(windows, mode, name, *counts, sep="\t")
            if show_hex:
                for name, tx in transactions.items():
                    print(windows, mode, name, tx.txid()[::-1].hex(), tx.wire().hex(), sep="\t")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--hex", action="store_true", help="include txids and full transaction bytes")
    report(cli.parse_args().hex)
