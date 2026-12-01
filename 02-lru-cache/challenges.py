"""Challenges for chapter 02. Run with:  python challenges.py

These tests fail until you build the features they describe. Make them pass by editing
lru_cache.py. Hints are in the README's "Challenges" section.

Challenge 1 - Time to live (TTL).
    Give LRUCache two optional arguments: ttl (seconds, default None = never expire) and clock
    (a function returning the time, default time.monotonic). An entry older than ttl must
    behave as missing: get() returns the default and counts a miss, `in` returns False.
    Updating a key with put() restarts its clock.

Challenge 2 - Resize.
    Add resize(new_capacity) -> list of evicted (key, value) pairs. Shrinking evicts the least
    recently used entries, oldest first. Growing evicts nothing. Capacity below 1 raises
    ValueError.
"""

from __future__ import annotations

import unittest

import lru_cache


class FakeClock:
    def __init__(self) -> None:
        self.now = 0.0

    def __call__(self) -> float:
        return self.now


class Challenge1TTL(unittest.TestCase):
    def setUp(self) -> None:
        self.clock = FakeClock()
        self.cache = lru_cache.LRUCache(capacity=3, ttl=10, clock=self.clock)

    def test_fresh_entries_are_returned(self) -> None:
        self.cache.put("a", 1)
        self.clock.now = 9.9
        self.assertEqual(self.cache.get("a"), 1)

    def test_expired_entries_behave_as_missing(self) -> None:
        self.cache.put("a", 1)
        self.clock.now = 10.0
        self.assertIsNone(self.cache.get("a"))
        self.assertNotIn("a", self.cache)
        self.assertEqual(self.cache.misses, 1)

    def test_put_restarts_the_clock(self) -> None:
        self.cache.put("a", 1)
        self.clock.now = 8
        self.cache.put("a", 2)
        self.clock.now = 15
        self.assertEqual(self.cache.get("a"), 2)

    def test_no_ttl_means_never_expire(self) -> None:
        cache = lru_cache.LRUCache(capacity=2, clock=self.clock)
        cache.put("a", 1)
        self.clock.now = 10**9
        self.assertEqual(cache.get("a"), 1)


class Challenge2Resize(unittest.TestCase):
    def test_shrinking_evicts_least_recently_used_first(self) -> None:
        cache = lru_cache.LRUCache(capacity=4)
        for key in "abcd":
            cache.put(key, key.upper())
        cache.get("a")  # a is now most recent; b is the oldest
        self.assertEqual(cache.resize(2), [("b", "B"), ("c", "C")])
        self.assertEqual(list(cache.keys()), ["a", "d"])

    def test_growing_evicts_nothing_and_raises_capacity(self) -> None:
        cache = lru_cache.LRUCache(capacity=1)
        cache.put("a", 1)
        self.assertEqual(cache.resize(3), [])
        cache.put("b", 2)
        cache.put("c", 3)
        self.assertEqual(len(cache), 3)

    def test_capacity_below_one_raises(self) -> None:
        with self.assertRaises(ValueError):
            lru_cache.LRUCache(capacity=2).resize(0)


if __name__ == "__main__":
    unittest.main()
