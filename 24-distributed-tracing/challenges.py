"""Challenges for chapter 24. Run with:  python challenges.py

These tests fail until you build the features they describe. Edit tracing.py.
Hints are in the README's "Challenges" section.

Challenge 1 - Self time.
    A span's duration includes time spent waiting on its children. Add
    self_time(trace) -> {span_id: milliseconds the span spent NOT waiting on any child}.
    Children can run in parallel and overlap: overlapping time counts once.

Challenge 2 - Sampling from the trace ID.
    Add should_sample(trace_id, rate) -> bool, decided only from the trace ID, so any service
    that sees the same trace ID makes the same decision with no coordination. Over many random
    trace IDs it should keep about `rate` of them. rate 0 keeps none, rate 1 keeps all.
"""

from __future__ import annotations

import random
import unittest

from tracing import Span

TRACE = "4bf92f3577b34da6a3ce929d0e0e4736"


def span(name: str, parent: str | None, start: float, end: float) -> Span:
    return Span(name, TRACE, name, parent, True, start, end)


class Challenge1SelfTime(unittest.TestCase):
    def test_parallel_children_overlap_once(self) -> None:
        from tracing import self_time  # type: ignore[attr-defined]
        trace = [span("root", None, 0, 100), span("a", "root", 10, 50),
                 span("b", "root", 30, 70), span("c", "root", 80, 90)]
        times = self_time(trace)
        self.assertEqual(times["root"], 100 - 60 - 10)  # children cover 10-70 and 80-90
        self.assertEqual(times["a"], 40)

    def test_leaf_and_nested(self) -> None:
        from tracing import self_time  # type: ignore[attr-defined]
        trace = [span("root", None, 0, 50), span("svc", "root", 0, 45),
                 span("db", "svc", 5, 40)]
        self.assertEqual(self_time(trace), {"root": 5, "svc": 10, "db": 35})


class Challenge2TraceIdSampling(unittest.TestCase):
    def test_same_trace_same_decision(self) -> None:
        from tracing import should_sample  # type: ignore[attr-defined]
        rng = random.Random(1)
        for _ in range(100):
            trace_id = f"{rng.getrandbits(128):032x}"
            self.assertEqual(should_sample(trace_id, 0.3), should_sample(trace_id, 0.3))

    def test_keeps_about_the_rate(self) -> None:
        from tracing import should_sample  # type: ignore[attr-defined]
        rng = random.Random(2)
        ids = [f"{rng.getrandbits(128):032x}" for _ in range(5000)]
        kept = sum(should_sample(trace_id, 0.1) for trace_id in ids)
        self.assertTrue(400 <= kept <= 600, kept)
        self.assertFalse(any(should_sample(trace_id, 0.0) for trace_id in ids))
        self.assertTrue(all(should_sample(trace_id, 1.0) for trace_id in ids))


if __name__ == "__main__":
    unittest.main()
