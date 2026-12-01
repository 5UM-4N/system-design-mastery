"""Challenges for chapter 13. Run with:  python challenges.py

These tests fail until you build the features they describe. Edit idempotency.py.
Hints are in the README's "Challenges" section.

Challenge 1 - A retry budget.
    Retries multiply load during an outage. Add RetryBudget(ratio): record_request() is called
    for every first attempt, and can_retry() -> bool allows a retry only while
    retries_so_far < ratio * requests_so_far (each allowed retry counts). With ratio=0.1,
    100 requests allow at most 10 retries.

Challenge 2 - Replay failures too.
    Give IdempotencyStore an optional cache_errors argument (default False). When True, an
    operation that raises is stored like a result: a retry with the same key raises the SAME
    exception again instead of re-running the operation (this is how Stripe treats 500s).
"""

from __future__ import annotations

import unittest

import idempotency as ip


class Challenge1RetryBudget(unittest.TestCase):
    def test_retries_are_capped_at_the_ratio(self) -> None:
        budget = ip.RetryBudget(ratio=0.1)
        for _ in range(100):
            budget.record_request()
        allowed = sum(budget.can_retry() for _ in range(50))
        self.assertEqual(allowed, 10)

    def test_more_requests_earn_more_retries(self) -> None:
        budget = ip.RetryBudget(ratio=0.5)
        budget.record_request()
        budget.record_request()
        self.assertEqual([budget.can_retry(), budget.can_retry()], [True, False])
        budget.record_request()
        budget.record_request()
        self.assertTrue(budget.can_retry())


class Challenge2CacheErrors(unittest.TestCase):
    def test_a_stored_failure_is_replayed_without_rerunning(self) -> None:
        store = ip.IdempotencyStore(ttl_seconds=100, cache_errors=True, clock=lambda: 0.0)
        calls = []

        def declined() -> str:
            calls.append(1)
            raise ValueError("card declined")

        for _ in range(3):
            with self.assertRaises(ValueError):
                store.handle("k", {}, declined)
        self.assertEqual(len(calls), 1)

    def test_default_still_retries_failures(self) -> None:
        store = ip.IdempotencyStore(ttl_seconds=100, clock=lambda: 0.0)
        calls = []

        def flaky() -> str:
            calls.append(1)
            if len(calls) == 1:
                raise ConnectionError("blip")
            return "ok"

        with self.assertRaises(ConnectionError):
            store.handle("k", {}, flaky)
        self.assertEqual(store.handle("k", {}, flaky), "ok")


if __name__ == "__main__":
    unittest.main()
