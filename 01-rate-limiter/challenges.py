"""Challenges for chapter 01. Run with:  python challenges.py

These tests fail until you build the features they describe. Make them pass by editing
rate_limiter.py. Hints are in the README's "Challenges" section.

Challenge 1 - Weighted requests.
    Some requests cost more than others (a search costs 5, a status check costs 1).
    Give TokenBucket.allow an optional `cost` argument (default 1). Allow the request only if
    at least `cost` tokens are available, and then spend all of them. A cost above the bucket's
    capacity can never succeed: raise ValueError.

Challenge 2 - The fixed window, and its flaw.
    Add a FixedWindowCounter(limit, window_seconds, clock) class with an allow() method that
    resets its count at every window boundary. Then see the flaw the chapter describes: it
    lets 2x the limit through around a boundary.
"""

from __future__ import annotations

import unittest

import rate_limiter


class FakeClock:
    def __init__(self, now: float = 0.0) -> None:
        self.now = now

    def __call__(self) -> float:
        return self.now


class Challenge1WeightedRequests(unittest.TestCase):
    def test_a_costly_request_spends_several_tokens(self) -> None:
        bucket = rate_limiter.TokenBucket(capacity=10, refill_rate=1, clock=FakeClock())
        self.assertTrue(bucket.allow(cost=5))
        self.assertTrue(bucket.allow(cost=5))
        self.assertFalse(bucket.allow(cost=1))

    def test_not_enough_tokens_spends_nothing(self) -> None:
        bucket = rate_limiter.TokenBucket(capacity=10, refill_rate=1, clock=FakeClock())
        bucket.allow(cost=8)
        self.assertFalse(bucket.allow(cost=5))  # only 2 left
        self.assertTrue(bucket.allow(cost=2))  # those 2 were not spent by the refusal

    def test_default_cost_is_one(self) -> None:
        bucket = rate_limiter.TokenBucket(capacity=2, refill_rate=1, clock=FakeClock())
        self.assertEqual([bucket.allow(), bucket.allow(), bucket.allow()], [True, True, False])

    def test_a_cost_above_capacity_raises(self) -> None:
        bucket = rate_limiter.TokenBucket(capacity=10, refill_rate=1, clock=FakeClock())
        with self.assertRaises(ValueError):
            bucket.allow(cost=11)


class Challenge2FixedWindow(unittest.TestCase):
    def test_allows_up_to_the_limit_per_window(self) -> None:
        clock = FakeClock()
        window = rate_limiter.FixedWindowCounter(limit=5, window_seconds=1, clock=clock)
        self.assertEqual(sum(window.allow() for _ in range(8)), 5)
        clock.now = 1.0
        self.assertEqual(sum(window.allow() for _ in range(8)), 5)

    def test_the_boundary_flaw_lets_twice_the_limit_through(self) -> None:
        clock = FakeClock(0.99)
        window = rate_limiter.FixedWindowCounter(limit=10, window_seconds=1, clock=clock)
        first = sum(window.allow() for _ in range(10))
        clock.now = 1.01  # 0.02 s later, but a new window
        second = sum(window.allow() for _ in range(10))
        self.assertEqual(first + second, 20)  # the sliding window counter allows only 10


if __name__ == "__main__":
    unittest.main()
