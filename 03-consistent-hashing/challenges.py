"""Challenges for chapter 03. Run with:  python challenges.py

These tests fail until you build the features they describe. Add the functions to
consistent_hashing.py. Hints are in the README's "Challenges" section.

Challenge 1 - Rendezvous hashing.
    Add rendezvous_node(key, nodes) -> str. Score every node with stable_hash(f"{node}:{key}")
    and return the node with the highest score. It needs no ring and no virtual nodes, yet
    adding a node only moves keys TO that node.

Challenge 2 - Jump consistent hash.
    Add jump_hash(key: int, buckets: int) -> int, the algorithm from Lamping and Veach (2014).
    It returns a bucket in range(buckets), uses no memory, and when buckets grows by one, only
    about 1/buckets of keys move, all of them to the new bucket. Keys are 64-bit integers.
"""

from __future__ import annotations

import unittest
from collections import Counter

import consistent_hashing as ch

KEYS = [f"key-{n}" for n in range(4000)]


class Challenge1Rendezvous(unittest.TestCase):
    def test_same_key_same_node(self) -> None:
        nodes = ["a", "b", "c"]
        self.assertEqual(ch.rendezvous_node("k", nodes), ch.rendezvous_node("k", list(nodes)))

    def test_adding_a_node_moves_keys_only_to_it(self) -> None:
        before = {k: ch.rendezvous_node(k, ["a", "b", "c", "d"]) for k in KEYS}
        after = {k: ch.rendezvous_node(k, ["a", "b", "c", "d", "e"]) for k in KEYS}
        moved = [k for k in KEYS if before[k] != after[k]]
        self.assertTrue(all(after[k] == "e" for k in moved))
        self.assertAlmostEqual(len(moved) / len(KEYS), 1 / 5, delta=0.05)

    def test_keys_spread_evenly(self) -> None:
        counts = Counter(ch.rendezvous_node(k, ["a", "b", "c", "d"]) for k in KEYS)
        self.assertTrue(all(800 < c < 1200 for c in counts.values()), counts)


class Challenge2JumpHash(unittest.TestCase):
    def keys(self) -> list[int]:
        return [ch.stable_hash(k) & (2**64 - 1) for k in KEYS]

    def test_bucket_is_in_range_and_deterministic(self) -> None:
        for key in self.keys()[:200]:
            bucket = ch.jump_hash(key, 7)
            self.assertTrue(0 <= bucket < 7)
            self.assertEqual(bucket, ch.jump_hash(key, 7))

    def test_growing_by_one_moves_about_one_nth_only_to_the_new_bucket(self) -> None:
        keys = self.keys()
        moved = [k for k in keys if ch.jump_hash(k, 9) != ch.jump_hash(k, 10)]
        self.assertTrue(all(ch.jump_hash(k, 10) == 9 for k in moved))
        self.assertAlmostEqual(len(moved) / len(keys), 1 / 10, delta=0.03)

    def test_one_bucket_takes_everything(self) -> None:
        self.assertEqual({ch.jump_hash(k, 1) for k in self.keys()[:100]}, {0})


if __name__ == "__main__":
    unittest.main()
