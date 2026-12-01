"""Challenges for chapter 08. Run with:  python challenges.py

These tests fail until you build the features they describe. Edit bloom_filter.py.
Hints are in the README's "Challenges" section.

Challenge 1 - Union.
    Add BloomFilter.union(other) -> a NEW filter containing everything either filter
    contains. It's a bitwise OR of the two bit arrays. Filters with a different number of
    bits or hashes can't be combined: raise ValueError.

Challenge 2 - Estimate how many items were added.
    Add BloomFilter.estimated_count() -> float, using only the bits: with X bits set,
    n = -(m / k) * ln(1 - X / m). It should land close to the true count.
"""

from __future__ import annotations

import unittest

import bloom_filter as bf


class Challenge1Union(unittest.TestCase):
    def test_union_contains_both_sets(self) -> None:
        left, right = bf.BloomFilter(2048, 4), bf.BloomFilter(2048, 4)
        for n in range(50):
            left.add(f"l{n}")
            right.add(f"r{n}")
        both = left.union(right)
        self.assertTrue(all(f"l{n}" in both and f"r{n}" in both for n in range(50)))
        self.assertNotIn("r0", left)  # the originals are unchanged

    def test_mismatched_filters_raise(self) -> None:
        with self.assertRaises(ValueError):
            bf.BloomFilter(1024, 3).union(bf.BloomFilter(2048, 3))
        with self.assertRaises(ValueError):
            bf.BloomFilter(1024, 3).union(bf.BloomFilter(1024, 4))


class Challenge2EstimatedCount(unittest.TestCase):
    def test_estimate_is_close_to_the_truth(self) -> None:
        bloom = bf.BloomFilter.for_capacity(5000, 0.01)
        for n in range(3000):
            bloom.add(f"k{n}")
        self.assertAlmostEqual(bloom.estimated_count(), 3000, delta=150)

    def test_empty_filter_estimates_zero(self) -> None:
        self.assertEqual(bf.BloomFilter(1024, 3).estimated_count(), 0)


if __name__ == "__main__":
    unittest.main()
