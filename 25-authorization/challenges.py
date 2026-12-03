"""Challenges for chapter 25. Run with:  python challenges.py

These tests fail until you build the features they describe. Edit authorization.py.
Hints are in the README's "Challenges" section.

Challenge 1 - Spot the scan.
    An IDOR attack looks like one user collecting many refusals. Give DocumentAPI a `denied`
    list: every request that _load refuses (a missing ID or one the user may not touch)
    appends (user.id, action, doc_id). Successful requests append nothing. Then add
    suspicious_users(threshold) -> list[str]: the sorted IDs of users with at least
    `threshold` refusals.

Challenge 2 - Shares that expire.
    Give DocumentAPI an optional `clock` (default time.monotonic) and give share() an optional
    expires_at (a clock reading; None means "never"). From expires_at on, the reader loses
    access everywhere: read() refuses them AND list_readable() leaves the document out.
    Keep the rule in one place, so the two can't disagree.
"""

from __future__ import annotations

import unittest

import authorization as az
from url_shortener import SequentialCodes

ALICE = az.User("alice", "acme")
BOB = az.User("bob", "acme")
EVE = az.User("eve", "globex")


class FakeClock:
    def __init__(self) -> None:
        self.now = 0.0

    def __call__(self) -> float:
        return self.now


class Challenge1SpotTheScan(unittest.TestCase):
    def test_every_refusal_is_recorded_and_successes_are_not(self) -> None:
        api = az.DocumentAPI(SequentialCodes())
        doc_id = api.create(ALICE, "plan")
        api.read(ALICE, doc_id)
        for attempt in (doc_id, "nothere"):
            with self.assertRaises(az.NotFound):
                api.read(EVE, attempt)
        self.assertEqual(api.denied, [("eve", "read", doc_id), ("eve", "read", "nothere")])

    def test_suspicious_users_are_those_with_many_refusals(self) -> None:
        api = az.DocumentAPI(SequentialCodes())
        ids = [api.create(ALICE, f"doc {n}") for n in range(5)]
        for doc_id in ids:
            with self.assertRaises(az.NotFound):
                api.read(EVE, doc_id)
        with self.assertRaises(az.NotFound):
            api.edit(BOB, ids[0], "typo")  # one honest mistake
        self.assertEqual(api.suspicious_users(threshold=3), ["eve"])
        self.assertEqual(api.suspicious_users(threshold=1), ["bob", "eve"])


class Challenge2ExpiringShares(unittest.TestCase):
    def test_access_ends_at_the_expiry_time_everywhere(self) -> None:
        clock = FakeClock()
        api = az.DocumentAPI(SequentialCodes(), clock=clock)
        doc_id = api.create(ALICE, "plan")
        api.share(ALICE, doc_id, BOB, expires_at=10.0)
        clock.now = 9.9
        self.assertEqual(api.read(BOB, doc_id), "plan")
        self.assertEqual(api.list_readable(BOB), [doc_id])
        clock.now = 10.0
        with self.assertRaises(az.NotFound):
            api.read(BOB, doc_id)
        self.assertEqual(api.list_readable(BOB), [])
        self.assertEqual(api.read(ALICE, doc_id), "plan")  # the owner is unaffected

    def test_a_share_without_expiry_lasts(self) -> None:
        clock = FakeClock()
        api = az.DocumentAPI(SequentialCodes(), clock=clock)
        doc_id = api.create(ALICE, "plan")
        api.share(ALICE, doc_id, BOB)
        clock.now = 1e9
        self.assertEqual(api.read(BOB, doc_id), "plan")


if __name__ == "__main__":
    unittest.main()
