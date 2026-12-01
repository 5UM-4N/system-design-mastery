"""Challenges for chapter 19. Run with:  python challenges.py

These tests fail until you build the features they describe. Edit replication.py.
Hints are in the README's "Challenges" section.

Challenge 1 - Wait instead of redirecting.
    Sending every slightly-stale read to the primary can overload it. Add
    ReplicatedDatabase.read_wait(key, replica, now_ms, min_lsn, max_wait_ms) ->
    (value, source, waited_ms). If the replica reaches min_lsn within max_wait_ms, wait for it
    and answer from the replica (waited_ms = how long you waited). Otherwise give up and read
    from the primary after waiting max_wait_ms.

Challenge 2 - Semi-sync that gives up.
    MySQL's semi-sync falls back to async if no replica acknowledges in time. Give
    ReplicatedDatabase an optional semi_sync_timeout_ms argument. In semi-sync mode, if the
    first acknowledgement would arrive later than now + timeout, acknowledge at now + timeout
    anyway and add 1 to a `fallbacks` counter. Watch what that does to failover.
"""

from __future__ import annotations

import random
import unittest

from replication import ReplicatedDatabase, Replica


class Challenge1ReadWait(unittest.TestCase):
    def setUp(self) -> None:
        self.db = ReplicatedDatabase([Replica("slow", (100, 100))], "async", random.Random(1))
        self.lsn, _ = self.db.write("k", "mine", 0)

    def test_waits_for_a_replica_that_will_catch_up_in_time(self) -> None:
        value, source, waited = self.db.read_wait("k", self.db.replicas[0], 40, self.lsn, 100)
        self.assertEqual((value, source, waited), ("mine", "slow", 60))

    def test_gives_up_and_asks_the_primary(self) -> None:
        value, source, waited = self.db.read_wait("k", self.db.replicas[0], 40, self.lsn, 20)
        self.assertEqual((value, source, waited), ("mine", "primary", 20))

    def test_no_wait_when_already_fresh(self) -> None:
        self.assertEqual(self.db.read_wait("k", self.db.replicas[0], 150, self.lsn, 50)[2], 0)


class Challenge2SemiSyncTimeout(unittest.TestCase):
    def test_slow_replicas_trigger_fallback(self) -> None:
        db = ReplicatedDatabase([Replica("far", (300, 300))], "semi-sync", random.Random(1),
                                semi_sync_timeout_ms=50)
        _, acked = db.write("k", "v", 0)
        self.assertEqual((acked, db.fallbacks), (50, 1))

    def test_fast_replicas_do_not(self) -> None:
        db = ReplicatedDatabase([Replica("near", (10, 10))], "semi-sync", random.Random(1),
                                semi_sync_timeout_ms=50)
        _, acked = db.write("k", "v", 0)
        self.assertEqual((acked, db.fallbacks), (10, 0))

    def test_fallback_reopens_the_door_to_lost_writes(self) -> None:
        db = ReplicatedDatabase([Replica("far", (300, 300))], "semi-sync", random.Random(1),
                                semi_sync_timeout_ms=50)
        for n in range(10):
            db.write("k", str(n), n * 10)
        self.assertGreater(len(db.fail_over(200)[1]), 0)


if __name__ == "__main__":
    unittest.main()
