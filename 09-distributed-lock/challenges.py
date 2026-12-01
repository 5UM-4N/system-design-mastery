"""Challenges for chapter 09. Run with:  python challenges.py

These tests fail until you build the features they describe. Edit distributed_lock.py.
Hints are in the README's "Challenges" section.

Challenge 1 - Re-entrant acquire.
    If the same owner calls acquire() while it still holds an unexpired lease, extend that
    lease to now + ttl and return it with the SAME token, instead of refusing. A different
    owner is still refused.

Challenge 2 - List active leases.
    Add LockService.active() -> dict of lock name to owner, for unexpired leases only.
"""

from __future__ import annotations

import unittest

import distributed_lock as dl


class FakeClock:
    def __init__(self) -> None:
        self.now = 0.0

    def __call__(self) -> float:
        return self.now


class Challenge1Reentrant(unittest.TestCase):
    def test_same_owner_extends_with_the_same_token(self) -> None:
        clock = FakeClock()
        locks = dl.LockService(clock)
        first = locks.acquire("job", "A", 10)
        clock.now = 8
        again = locks.acquire("job", "A", 10)
        self.assertEqual((again.token, again.expires_at), (first.token, 18))

    def test_other_owners_are_still_refused(self) -> None:
        locks = dl.LockService(FakeClock())
        locks.acquire("job", "A", 10)
        self.assertIsNone(locks.acquire("job", "B", 10))


class Challenge2Active(unittest.TestCase):
    def test_only_unexpired_leases_are_listed(self) -> None:
        clock = FakeClock()
        locks = dl.LockService(clock)
        locks.acquire("a", "A", 5)
        locks.acquire("b", "B", 50)
        clock.now = 10
        self.assertEqual(locks.active(), {"b": "B"})


if __name__ == "__main__":
    unittest.main()
