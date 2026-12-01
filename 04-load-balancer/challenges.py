"""Challenges for chapter 04. Run with:  python challenges.py

These tests fail until you build the features they describe. Edit load_balancer.py.
Hints are in the README's "Challenges" section.

Challenge 1 - Power of two random choices.
    Add a PowerOfTwoChoices(rng) strategy: pick two different backends at random and return
    the one with fewer active connections (relative to weight). With a single backend, return
    it. It should balance almost as well as least connections without scanning everyone.

Challenge 2 - Passive health checks.
    Add LoadBalancer.report_request(backend, ok) for REAL requests (not probes). After
    `unhealthy_after` failed requests in a row, mark the backend unhealthy. A success resets
    the streak. It does not mark a backend healthy again: that's still the probes' job.
"""

from __future__ import annotations

import random
import unittest
from collections import Counter

import load_balancer as lb


def backends(count: int) -> list[lb.Backend]:
    return [lb.Backend(f"b{i}") for i in range(count)]


class Challenge1PowerOfTwo(unittest.TestCase):
    def test_never_picks_the_busier_of_two_candidates(self) -> None:
        pool = backends(2)
        pool[0].active = 9
        strategy = lb.PowerOfTwoChoices(random.Random(1))
        self.assertTrue(all(strategy.choose(pool) is pool[1] for _ in range(50)))

    def test_single_backend_is_returned(self) -> None:
        pool = backends(1)
        self.assertIs(lb.PowerOfTwoChoices(random.Random(1)).choose(pool), pool[0])

    def test_keeps_load_even_when_requests_stay_open(self) -> None:
        balancer = lb.LoadBalancer(backends(5), lb.PowerOfTwoChoices(random.Random(2)))
        for _ in range(500):
            balancer.acquire()  # never released: connections pile up
        actives = [b.active for b in balancer.backends]
        self.assertLessEqual(max(actives) - min(actives), 3, actives)

    def test_spreads_picks_across_all_backends(self) -> None:
        strategy = lb.PowerOfTwoChoices(random.Random(3))
        pool = backends(4)
        picks = Counter(strategy.choose(pool).name for _ in range(400))
        self.assertEqual(len(picks), 4)


class Challenge2PassiveHealth(unittest.TestCase):
    def setUp(self) -> None:
        self.balancer = lb.LoadBalancer(backends(3), lb.RoundRobin(), unhealthy_after=3)
        self.target = self.balancer.backends[1]

    def test_consecutive_real_failures_mark_a_backend_down(self) -> None:
        for _ in range(3):
            self.balancer.report_request(self.target, ok=False)
        self.assertFalse(self.target.healthy)

    def test_a_success_resets_the_streak(self) -> None:
        for ok in (False, False, True, False, False):
            self.balancer.report_request(self.target, ok=ok)
        self.assertTrue(self.target.healthy)

    def test_successes_alone_do_not_revive_a_down_backend(self) -> None:
        for _ in range(3):
            self.balancer.report_request(self.target, ok=False)
        for _ in range(10):
            self.balancer.report_request(self.target, ok=True)
        self.assertFalse(self.target.healthy)


if __name__ == "__main__":
    unittest.main()
