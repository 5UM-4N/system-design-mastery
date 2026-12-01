"""Challenges for chapter 20. Run with:  python challenges.py

These tests fail until you build the features they describe. Edit caching.py.
Hints are in the README's "Challenges" section.

Challenge 1 - Negative caching.
    Requests for keys that don't exist go to the database every time, which attackers can use
    to bypass your cache entirely. Give CacheAside an optional cache_misses argument (default
    False). When True, remember that a key is missing, so repeat lookups don't touch the
    database. A later set() for that key must still work.

Challenge 2 - Stale-while-revalidate.
    Add a fourth simulate_hot_key mode, "stale-while-revalidate": after expiry, keep serving
    the old value (nobody waits) while exactly ONE request triggers a background recompute.
"""

from __future__ import annotations

import random
import unittest

from caching import CacheAside, Database, simulate_hot_key


class Challenge1NegativeCaching(unittest.TestCase):
    def test_repeated_misses_hit_the_database_once(self) -> None:
        cache = CacheAside(Database(), cache_misses=True)
        for _ in range(100):
            self.assertIsNone(cache.get("does-not-exist"))
        self.assertEqual(cache.db.reads, 1)

    def test_a_write_replaces_the_remembered_miss(self) -> None:
        cache = CacheAside(Database(), cache_misses=True)
        cache.get("k")
        cache.set("k", "now it exists")
        self.assertEqual(cache.get("k"), "now it exists")

    def test_off_by_default(self) -> None:
        cache = CacheAside(Database())
        for _ in range(3):
            cache.get("missing")
        self.assertEqual(cache.db.reads, 3)


class Challenge2StaleWhileRevalidate(unittest.TestCase):
    def test_one_load_and_nobody_waits(self) -> None:
        rng, now, arrivals = random.Random(1), 0.0, []
        while now < 20:
            now += rng.expovariate(200)
            arrivals.append(now)
        result = simulate_hot_key(arrivals, 10.0, 0.2, "stale-while-revalidate",
                                  random.Random(1))
        self.assertEqual((result.db_loads, result.waited), (1, 0))


if __name__ == "__main__":
    unittest.main()
