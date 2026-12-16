import itertools
from dataclasses import replace
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / '06_Research_Tools'))
from qday_backup import encode, restore
from qday_benchmark import atomic, anchor_pair, coinbase, extrema, frontier, setup, spend
from qday_proofs import (
    Anchor, HeaderRef, MissingHistory, Opening, Verifier, anchored_root,
    bitcoin_tree, combine, digest, levels, merge_singleton_paths, pad, proof, recover,
)
from qday_wire import Input, Output, Tx, decode, le, measures

TAGS = (b'policy', b'A', b'B')
HEIGHTS = (900010, 900011)


def signature(key, message):
    # Deterministic fixture oracle for the authentication interface, not a signature scheme.
    return digest(b'fixture-1', key, message) + digest(b'fixture-2', key, message)


class Fixture:
    def __init__(self, n):
        self.openings, self.utxos = [], {}
        context, setup_id = digest(b'context', le(n)), digest(b'setup', le(n))
        self.v = Verifier(n, 4, context, setup_id, self.utxos,
                          lambda k, m, sig: signature(k, m) == sig)
        members = []
        for i in range(n):
            keys = tuple(digest(b'key', le(i), le(slot)) for slot in range(3))
            secrets = tuple(digest(b'secret', le(i), le(slot)) for slot in range(3))
            leaves = tuple(self.v.leaf(i, 0, s, keys[s], secrets[s]) for s in range(3))
            members.append(digest(b'member', *leaves))
            tx = Tx((Input(setup_id, i),), spend(i, b'').outputs)
            op = Opening(i, tx, (0, 2), (keys[0], keys[2]), (secrets[0], secrets[2]), (), leaves[1])
            self.openings.append(op)
        window_root = levels(b'policy', members)[-1][0]
        self.window_tree = levels(b'window', [window_root] + [digest(b'future', le(j)) for j in (1, 2, 3)])
        for i, op in enumerate(self.openings):
            self.utxos[i] = 250000, self.v.lock(i, self.window_tree[-1][0])
            m = self.v.intent(op, 0, self.utxos[i])
            sigs = tuple(signature(k, digest(b'authorization', context, le(0), le(i),
                                             bytes([r, slot]), s, m))
                         for r, (slot, k, s) in enumerate(zip(op.slots, op.keys, op.secrets)))
            self.openings[i] = replace(op, signatures=sigs)
        self.trees = [levels(tag, values) for tag, values in
                      zip(TAGS, zip(*(self.v.claims(op, 0) for op in self.openings)))]
        self.archive, self.active, self.recent = [], {}, {}
        for role, h in enumerate(HEIGHTS):
            root = self.trees[role+1][-1][0]
            carrier = coinbase(h, root)
            merkle, siblings = bitcoin_tree(carrier.txid(), 27+role)
            block = digest(b'block', merkle, le(h))
            self.archive.append(Anchor(carrier.wire(False), siblings))
            self.active[h] = HeaderRef(block, merkle, 27+role)
            self.recent[h, block] = root
        self.outside = proof(self.window_tree, 4, [0])

    def bundle(self, indices):
        return tuple(proof(tree, self.v.n, indices) for tree in self.trees)

    def verify(self, indices, **overrides):
        params = dict(openings=[self.openings[i] for i in indices], j=0, heights=HEIGHTS,
                      tip=900025, active=self.active, proofs=self.bundle(indices),
                      outside=self.outside, archive=self.archive)
        params.update(overrides)
        return self.v.verify(**params)

    def solo(self, index):
        """Independent bottom-up path traversal without the group reducer."""
        def path(tag, count, position, leaf, proof_items):
            supplied = iter(proof_items)
            for level in range((count-1).bit_length()):
                sibling = position ^ 1
                value = next(supplied) if sibling << level < count else pad(tag, level, sibling)
                leaf = combine(tag, value, leaf) if position % 2 else combine(tag, leaf, value)
                position //= 2
            self.assert_exhausted(supplied)
            return leaf

        result = [path(tag, self.v.n, index, claim, siblings)
                  for tag, claim, siblings in zip(TAGS, self.v.claims(self.openings[index], 0),
                                                   self.bundle([index]))]
        roots = [anchored_root(self.active[h], a) for h, a in zip(HEIGHTS, self.archive)]
        policy = path(b'window', 4, 0, result[0], self.outside)
        return result[1:] == roots and self.v.lock(index, policy) == self.utxos[index][1]

    @staticmethod
    def assert_exhausted(items):
        if next(items, None) is not None:
            raise ValueError('extra proof items')


class ProofTests(unittest.TestCase):
    def test_all_subsets_and_individual_paths(self):
        for n in (1, 5, 8):
            f = Fixture(n)
            for size in range(1, n+1):
                for indices in itertools.combinations(range(n), size):
                    self.assertTrue(all(f.solo(i) for i in indices))
                    self.assertTrue(f.verify(indices))
                    self.assertTrue(f.verify(indices, archive=None, recent=f.recent))
                    for k, expected in enumerate(f.bundle(indices)):
                        available = {i: f.bundle([i])[k] for i in indices}
                        self.assertEqual(expected, merge_singleton_paths(n, available))
                    # The verified group reconstructs each present member's single path.
                    for tag, sibs, values in zip(TAGS, f.bundle(indices),
                                                 zip(*(f.v.claims(f.openings[i], 0) for i in indices))):
                        _, nodes = recover(tag, n, dict(zip(indices, values)), sibs)
                        for i in indices:
                            ref = f.bundle([i])[TAGS.index(tag)]
                            self.assertEqual(ref, tuple(nodes[k] for k in frontier(n, [i])))

    def test_full_size_and_sparse_profiles(self):
        f = Fixture(100)
        for indices in (tuple(range(100)), tuple(range(50)), tuple(range(0, 100, 2)), (0,)):
            self.assertTrue(f.verify(indices))
            self.assertTrue(f.verify(indices[::-1]))
            self.assertEqual(f.bundle(indices)[0], merge_singleton_paths(
                100, {i: f.bundle([i])[0] for i in indices}))

    def test_independence_and_height_boundaries(self):
        f = Fixture(5)
        self.assertFalse(f.verify([0], tip=900024))
        self.assertFalse(f.verify([0], heights=(900010, 900010)))
        del f.utxos[2]
        self.assertFalse(f.verify([0, 2]))
        self.assertTrue(f.verify([0]))
        self.assertTrue(f.verify([0], tip=900297, archive=None, recent=f.recent))
        self.assertFalse(f.verify([0], tip=900298, archive=None, recent=f.recent))
        self.assertTrue(f.verify([0], tip=910000))
        with self.assertRaises(MissingHistory):
            f.verify([0], archive=None, recent={})

    def test_public_backup_round_trip_after_discarding_group_data(self):
        f = Fixture(5)
        backup = encode(0, 0, HEIGHTS, f.bundle([0]), f.outside, f.archive)
        index, window, heights, proofs, outside, archive = restore(backup)
        verifier, own, chain = f.v, f.openings[index], f.active
        del f
        self.assertTrue(verifier.verify([own], window, heights, 910000, chain,
                                        proofs, outside, archive=archive))
        for cut in (1, 21, len(backup)-1):
            with self.assertRaises(ValueError):
                restore(backup[:cut])
        self.assertEqual(len(encode(0, 0, HEIGHTS, [(bytes(32),)*7]*3,
                                    (bytes(32),)*10,
                                    [Anchor(tx.wire(False), (bytes(32),)*12)
                                     for tx in anchor_pair()])), 2178)

    def test_negative_invariants(self):
        f = Fixture(5)
        op = f.openings[0]
        changed = replace(op.tx, outputs=(Output(1, op.tx.outputs[0].script),) + op.tx.outputs[1:])
        for altered in (replace(op, tx=changed), replace(op, slots=(0, 0)),
                        replace(op, index=1), replace(op, keys=(op.keys[0],)*2)):
            self.assertFalse(f.verify([0], openings=[altered]))
        self.assertFalse(f.verify([0], openings=[op, op]))
        self.assertFalse(f.verify([0], outside=(bytes(32),)*2))
        bad = ((bytes(32),) + f.bundle([0])[0][1:], *f.bundle([0])[1:])
        self.assertFalse(f.verify([0], proofs=bad))
        modified = dict(f.active)
        modified[HEIGHTS[0]] = replace(modified[HEIGHTS[0]], merkle=bytes(32))
        self.assertFalse(f.verify([0], active=modified))
        # Restore the original chain metadata after the simulated disconnect.
        self.assertTrue(f.verify([0, 3]))
        for anchor in (replace(f.archive[0], siblings=f.archive[0].siblings[:-1]),
                       replace(f.archive[0], raw=f.archive[0].raw + b'\x00')):
            self.assertFalse(f.verify([0], archive=[anchor, f.archive[1]]))


class WireTests(unittest.TestCase):
    def test_independent_decoder_and_boundaries(self):
        for count in (1, 252, 253):
            for length in (0, 252, 253, 65535, 65536):
                tx = spend(0, bytes(length))
                tx = replace(tx, outputs=tx.outputs[:1]*count)
                offset, _, _, scripts = decode(tx.wire())
                self.assertEqual(offset, len(tx.wire(False)))
                self.assertEqual(len(scripts), count)
        with self.assertRaises(ValueError):
            decode(spend(0, b'fixture').wire()[:-1])
        with self.assertRaises(ValueError):
            wire = spend(0, b'fixture').wire(False)
            decode(wire[:4] + b'\xfd\x01\x00' + wire[5:])

    def test_known_sizes_and_stable_txid(self):
        self.assertEqual(measures(setup(100)), (4394, 8135, 21317, 5330))
        self.assertEqual(measures(anchor_pair()[0]), (192, 228, 804, 201))
        self.assertEqual(atomic(100), (17386, 59345, 111503, 27878))
        base = spend(0, bytes(302))
        fuller = spend(0, bytes(2478))
        self.assertEqual(base.txid(), fuller.txid())
        self.assertNotEqual(base.wire(), fuller.wire())
        self.assertEqual(measures(fuller)[-1], 758)

    def test_extrema_against_exhaustive_enumeration(self):
        for n in range(1, 10):
            dp = extrema(n)
            for m in range(1, n+1):
                values = [len(frontier(n, s)) for s in itertools.combinations(range(n), m)]
                self.assertEqual(dp[m], (min(values), max(values)))


if __name__ == '__main__':
    unittest.main()
