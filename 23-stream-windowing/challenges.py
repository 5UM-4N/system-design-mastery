"""Challenges for chapter 23. Run with:  python challenges.py

These tests fail until you build the features they describe. Edit stream.py.
Hints are in the README's "Challenges" section.

Challenge 1 - Sliding windows.
    "Taps in the last 60 seconds, updated every 30" needs windows that overlap. Add a `slide`
    argument to WindowedCount (default: equal to size, which is the tumbling behaviour you
    have now). Windows start at every multiple of `slide` and are `size` long, so one event
    can belong to several windows. Reject slide <= 0 or slide > size with ValueError.

Challenge 2 - Session windows.
    A "session" is a burst of activity separated from the next by a quiet gap. Add a
    function sessions(times, gap) -> list of (first_time, last_time, count), sorted by
    first_time. Two consecutive events (in time order) belong to the same session when they
    are at most `gap` apart. The input may be out of order.
"""

from __future__ import annotations

import unittest

from stream import Event, WindowedCount


def at(event_time: float) -> Event:
    return Event(event_time, event_time)


class Challenge1Sliding(unittest.TestCase):
    def test_one_event_counts_in_every_window_covering_it(self) -> None:
        counter = WindowedCount(60, slide=30)  # type: ignore[call-arg]
        counter.process(at(45))
        results = counter.flush(now=100)
        self.assertEqual([(r.window_start, r.total) for r in results], [(0, 1), (30, 1)])

    def test_overlapping_windows_fire_in_order(self) -> None:
        counter = WindowedCount(60, slide=30)  # type: ignore[call-arg]
        results = []
        for time in (10, 40, 70, 95):
            results += counter.process(at(time))
        self.assertEqual([(r.window_start, r.total) for r in results],
                         [(-30, 1), (0, 2), (30, 2)])

    def test_rejects_bad_slides(self) -> None:
        for slide in (0, -5, 90):
            with self.assertRaises(ValueError):
                WindowedCount(60, slide=slide)  # type: ignore[call-arg]


class Challenge2Sessions(unittest.TestCase):
    def test_gaps_split_sessions(self) -> None:
        from stream import sessions  # type: ignore[attr-defined]
        self.assertEqual(sessions([1, 2, 3, 40, 41, 100], gap=30),
                         [(1, 3, 3), (40, 41, 2), (100, 100, 1)])

    def test_a_late_event_can_merge_two_sessions(self) -> None:
        from stream import sessions  # type: ignore[attr-defined]
        self.assertEqual(sessions([0, 50], gap=30), [(0, 0, 1), (50, 50, 1)])
        self.assertEqual(sessions([0, 50, 25], gap=30), [(0, 50, 3)])

    def test_empty(self) -> None:
        from stream import sessions  # type: ignore[attr-defined]
        self.assertEqual(sessions([], gap=30), [])


if __name__ == "__main__":
    unittest.main()
