"""Challenges for chapter 07. Run with:  python challenges.py

These tests fail until you build the features they describe. Edit circuit_breaker.py.
Hints are in the README's "Challenges" section.

Challenge 1 - Slow calls count as failures.
    A dependency that answers in 9 seconds is as bad as one that's down. Give CircuitBreaker
    an optional slow_call_seconds argument (default None = off) and give release() an optional
    `duration` argument. A call slower than slow_call_seconds counts as a failure even if it
    succeeded.

Challenge 2 - Jittered open duration.
    100 instances that trip together half-open together and stampede the dependency. Give
    CircuitBreaker an optional `rng` argument (a random.Random). When given, each trip stays
    open for a random time between open_seconds and 1.5 * open_seconds.
"""

from __future__ import annotations

import random
import unittest

import circuit_breaker as cb


class FakeClock:
    def __init__(self) -> None:
        self.now = 0.0

    def __call__(self) -> float:
        return self.now


class Challenge1SlowCalls(unittest.TestCase):
    def test_slow_successes_trip_the_breaker(self) -> None:
        breaker = cb.CircuitBreaker(window_size=4, minimum_calls=4, failure_rate_threshold=0.5,
                                    slow_call_seconds=2.0, clock=FakeClock())
        for _ in range(4):
            breaker.release(breaker.acquire(), failed=False, duration=5.0)
        self.assertIs(breaker.state, cb.State.OPEN)

    def test_fast_successes_do_not(self) -> None:
        breaker = cb.CircuitBreaker(window_size=4, minimum_calls=4, slow_call_seconds=2.0,
                                    clock=FakeClock())
        for _ in range(4):
            breaker.release(breaker.acquire(), failed=False, duration=0.1)
        self.assertIs(breaker.state, cb.State.CLOSED)

    def test_off_by_default(self) -> None:
        breaker = cb.CircuitBreaker(window_size=4, minimum_calls=4, clock=FakeClock())
        for _ in range(4):
            breaker.release(breaker.acquire(), failed=False, duration=99.0)
        self.assertIs(breaker.state, cb.State.CLOSED)


class Challenge2Jitter(unittest.TestCase):
    def open_duration(self, seed: int) -> float:
        clock = FakeClock()
        breaker = cb.CircuitBreaker(window_size=2, minimum_calls=2, open_seconds=10,
                                    rng=random.Random(seed), clock=clock)
        for _ in range(2):
            breaker.release(breaker.acquire(), failed=True)
        while breaker.state is cb.State.OPEN:
            clock.now += 0.1
        return round(clock.now, 1)

    def test_open_time_varies_between_instances(self) -> None:
        durations = {self.open_duration(seed) for seed in range(20)}
        self.assertGreater(len(durations), 5)
        self.assertTrue(all(10 <= d <= 15.1 for d in durations), durations)


if __name__ == "__main__":
    unittest.main()
