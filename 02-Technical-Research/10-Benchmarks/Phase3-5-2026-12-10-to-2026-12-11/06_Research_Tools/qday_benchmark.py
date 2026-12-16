"""Reproduce Phase 2 fixture sizes and exact best/worst participant occupancy."""
import csv
import sys
from dataclasses import replace
from fractions import Fraction

from qday_wire import Input, Output, Tx, hash256, le, measures

PROGRAM = b'\x52\x20' + bytes(32)
PAY = Output(100_000, PROGRAM)
PQ = (bytes(1312), bytes(2420))
SCHNORR = (bytes(64),)
MARKER = b'\x6a\x24QDAY'


def funding(index, witness):
    return Input(hash256(le(index)), 0, witness=witness)


def setup(n, auth=PQ, inputs=1):
    if not inputs:
        return Tx((Input(bytes(32), 0xffffffff, b'\x03' + le(900000)[:3],
                         witness=(bytes(32),)),),
                  (PAY,) * n + (Output(0, b'\x6a\x24\xaa\x21\xa9\xed' + bytes(32)),))
    return Tx(tuple(funding(i, auth) for i in range(inputs)), (PAY,) * (n + 1))


def coinbase(height, root, extra_script=b'', extra_outputs=()):
    script = b'\x03' + le(height)[:3] + extra_script
    inp = Input(bytes(32), 0xffffffff, script, 0xffffffff, (bytes(32),))
    commitment = Output(0, b'\x6a\x24\xaa\x21\xa9\xed' + bytes(32))
    return Tx((inp,), (PAY, commitment, Output(0, MARKER + root)) + extra_outputs)


def frontier(n, positions):
    """Levels are counted from the leaves. Entire padding subtrees are implicit."""
    current = set(positions)
    if not current or min(current) < 0 or max(current) >= n:
        raise ValueError('participant positions')
    result = []
    for level in range((n - 1).bit_length()):
        for index in sorted(current):
            sibling = index ^ 1
            if sibling not in current and sibling << level < n:
                result.append((level, sibling))
        current = {index // 2 for index in current}
    return tuple(result)


def extrema(n):
    """Exact min/max frontier by selected count, via disjoint-subtree DP."""
    def solve(start, width):
        if start >= n:
            return [(0, 0)]
        if width == 1:
            return [(0, 0), (0, 0)]
        half = width // 2
        left = solve(start, half)
        right = solve(start + half, half)
        result = [None] * (len(left) + len(right) - 1)
        for i, (low_l, high_l) in enumerate(left):
            for j, (low_r, high_r) in enumerate(right):
                add = int(i > 0 and j == 0 and len(right) > 1)
                add += int(j > 0 and i == 0 and len(left) > 1)
                lo, hi = low_l + low_r + add, high_l + high_r + add
                if result[i + j]:
                    old_lo, old_hi = result[i + j]
                    lo, hi = min(lo, old_lo), max(hi, old_hi)
                result[i + j] = lo, hi
        return result

    return solve(0, 1 << (n - 1).bit_length())


def spend(index, payload):
    return Tx((funding(index, (payload,)),), (PAY, PAY))


def add(items):
    return tuple(map(sum, zip(*items)))


def anchor_pair(extra_script=b''):
    return tuple(coinbase(h, hash256(le(h)), extra_script) for h in (900010, 900011))


def history_bytes(anchors, count):
    # For sizing, each branch item is represented by 32 deterministic bytes.
    return b''.join(tx.wire(False) + bytes(32 * (count - 1).bit_length()) for tx in anchors)


def atomic(n, historical=True):
    carrier = Tx((funding(0, PQ),), (PAY, Output(0, MARKER + bytes(32))))
    bases = [funding(i, (bytes(289),)) for i in range(n)]
    common = bytes(381) + (history_bytes((carrier, carrier), 4096) if historical else b'')
    bases[0] = replace(bases[0], witness=(bytes(289), common))
    return add(map(measures, (setup(n), carrier, carrier, Tx(tuple(bases), (PAY,) * (2*n)))))


def run():
    writer = csv.writer(sys.stdout, delimiter='\t', lineterminator='\n')
    writer.writerow(['scenario', 'stripped_B', 'raw_B', 'WU', 'vB', 'per_user_vB'])
    anchors = anchor_pair()
    a_cost = add(map(measures, anchors))
    fixed_setup = measures(setup(100))
    historical = history_bytes(anchors, 4096)
    for label, amount, n in [('setup_ml_dsa', fixed_setup, 100), ('A+B', a_cost, 100)]:
        writer.writerow([label, *amount, f'{amount[-1]/n:.2f}'])

    def row(label, positions, *, auth=PQ, inputs=1, archive=True, pair=anchors, count=4096,
            group_size=100, setup_overhead=None, anchor_attempts=1):
        positions = tuple(positions)
        extra = bytes(32 + 320 + 96 * len(frontier(group_size, positions)))
        if archive:
            extra += history_bytes(pair, count)
        payments = add(measures(spend(i, bytes(302) + (extra if i == positions[0] else b'')))
                       for i in positions)
        setup_size = measures(setup(group_size, auth, inputs))
        if setup_overhead:
            setup_size = add((setup_size, setup_overhead))
        anchor_size = add(map(measures, pair))
        base_cost = add((setup_size, tuple(x * anchor_attempts for x in anchor_size)))
        n = len(positions)
        prorated = tuple(Fraction(v, group_size) + Fraction(p, n)
                         for v, p in zip(base_cost, payments))
        writer.writerow([label + '_C_total', *payments, f'{payments[-1]/n:.2f}'])
        writer.writerow([label + '_lifecycle_per_user',
                         *(f'{float(v):.2f}' for v in prorated), ''])

    for label, slots in [('archive_100', range(100)), ('archive_50_adjacent', range(50)),
                         ('archive_50_alternate', range(0, 100, 2)), ('archive_single', (0,))]:
        row(label, slots)
    row('direct_100', range(100), archive=False)
    row('archive_new_single', (0,), group_size=1)
    row('archive_100_funding_100', range(100), inputs=100)
    row('archive_prebreak_schnorr', range(100), auth=SCHNORR)
    row('archive_coinbase_setup', range(100), inputs=0)
    row('archive_prior_qday_funding', range(100), auth=(bytes(2478),), setup_overhead=a_cost)
    row('archive_larger_coinbase', range(100), pair=anchor_pair(bytes(50)), count=8192)
    row('archive_retried_anchor_pair', range(100), anchor_attempts=2)
    for historical in (True, False):
        amount = atomic(100, historical)
        writer.writerow(['atomic_archive' if historical else 'atomic_direct', *amount,
                         f'{amount[-1]/100:.2f}'])



def occupancy():
    print('scenario\tselected\tfrontier_hashes_per_tree\tlifecycle_vB_per_user')
    for selected, (low, high) in enumerate(extrema(100)[1:], 1):
        for label, f in [('min', low), ('max', high)]:
            extra = 1504 + 96*f
            leader = measures(spend(0, bytes(302 + extra)))[-1]
            weighted = 57.32 + ((selected - 1)*214 + leader)/selected
            print(f'occupancy_{label}\t{selected}\t{f}\t{weighted:.6f}')


def wire_examples():
    anchors = anchor_pair()
    leader_payload = bytes(302 + 352) + history_bytes(anchors, 4096)
    fixtures = [('setup', setup(100)), ('A', anchors[0]), ('B', anchors[1]),
                ('C_leader', spend(0, leader_payload)), ('C_member', spend(1, bytes(302)))]
    for name, tx in fixtures:
        print(name, tx.wire().hex(), sep='\t')


if __name__ == '__main__':
    commands = {(): run, ('--occupancy',): occupancy, ('--hex',): wire_examples}
    command = commands.get(tuple(sys.argv[1:]))
    if command is None:
        sys.exit('Usage: qday_benchmark.py [--occupancy | --hex]')
    command()
