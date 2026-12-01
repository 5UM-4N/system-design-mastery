"""Challenges for chapter 17. Run with:  python challenges.py

These tests fail until you build the features they describe. Edit merkle_tree.py.
Hints are in the README's "Challenges" section.

Challenge 1 - Cheap updates.
    Add MerkleTree.update(index, data): replace one leaf and recompute only what changed.
    Only the cached range hashes that CONTAIN that leaf are stale; drop just those, keep the
    rest. The new root must equal a freshly built tree's root.

Challenge 2 - Build from a dictionary.
    Add MerkleTree.from_dict(data, buckets) -> MerkleTree: put each key in bucket
    sha256(key) % buckets (first 4 bytes, big-endian), and make each leaf the bucket's sorted
    "key=value" lines. Two replicas built this way can be diffed bucket by bucket.
"""

from __future__ import annotations

import unittest

import merkle_tree as mt


class Challenge1Update(unittest.TestCase):
    def test_update_matches_a_fresh_tree(self) -> None:
        leaves = [f"leaf-{n}".encode() for n in range(100)]
        tree = mt.MerkleTree(list(leaves))
        tree.root  # fill the cache
        tree.update(42, b"changed")
        leaves[42] = b"changed"
        self.assertEqual(tree.root, mt.MerkleTree(leaves).root)

    def test_update_keeps_unrelated_cached_hashes(self) -> None:
        tree = mt.MerkleTree([f"leaf-{n}".encode() for n in range(1024)])
        tree.root
        cached = len(tree._cache)
        tree.update(0, b"changed")
        self.assertGreaterEqual(len(tree._cache), cached - 11)  # only the path is dropped


class Challenge2FromDict(unittest.TestCase):
    def test_diff_finds_the_bucket_of_a_changed_key(self) -> None:
        data = {f"user:{n}": f"v{n}" for n in range(1000)}
        other = dict(data, **{"user:7": "stale"})
        left = mt.MerkleTree.from_dict(data, 64)
        right = mt.MerkleTree.from_dict(other, 64)
        changed = left.diff(right)
        self.assertEqual(len(changed), 1)
        self.assertNotEqual(left.leaves[changed[0]], right.leaves[changed[0]])
        self.assertIn(b"user:7=", left.leaves[changed[0]])

    def test_equal_data_gives_equal_roots(self) -> None:
        data = {f"k{n}": "v" for n in range(100)}
        self.assertEqual(mt.MerkleTree.from_dict(data, 16).root,
                         mt.MerkleTree.from_dict(dict(reversed(list(data.items()))), 16).root)


if __name__ == "__main__":
    unittest.main()
