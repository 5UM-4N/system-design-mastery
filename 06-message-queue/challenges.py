"""Challenges for chapter 06. Run with:  python challenges.py

These tests fail until you build the features they describe. Edit message_queue.py.
Hints are in the README's "Challenges" section.

Challenge 1 - Extend a lease.
    A slow but healthy worker needs more time. Add Queue.extend(receipt, seconds) -> bool:
    if the receipt is the latest one for its message, push its visible_at to now + seconds
    and return True. A stale or unknown receipt returns False and changes nothing.

Challenge 2 - Batch receive.
    Add Queue.receive_batch(max_messages) -> list of up to max_messages messages, oldest
    first, each hidden and receipted exactly as receive() would. max_messages below 1 raises
    ValueError.
"""

from __future__ import annotations

import unittest

import message_queue as mq


class FakeClock:
    def __init__(self) -> None:
        self.now = 0.0

    def __call__(self) -> float:
        return self.now


class Challenge1Extend(unittest.TestCase):
    def setUp(self) -> None:
        self.clock = FakeClock()
        self.queue = mq.Queue("q", visibility_timeout=10, clock=self.clock)
        self.queue.send("job")

    def test_extending_keeps_the_message_hidden_longer(self) -> None:
        message = self.queue.receive()
        self.clock.now = 9
        self.assertTrue(self.queue.extend(message.receipt, 30))
        self.clock.now = 30
        self.assertIsNone(self.queue.receive())
        self.clock.now = 39
        self.assertIsNotNone(self.queue.receive())

    def test_a_stale_receipt_cannot_extend(self) -> None:
        old = self.queue.receive()
        self.clock.now = 11
        self.queue.receive()  # someone else holds it now
        self.assertFalse(self.queue.extend(old.receipt, 100))


class Challenge2Batch(unittest.TestCase):
    def test_returns_up_to_n_oldest_first(self) -> None:
        queue = mq.Queue("q", visibility_timeout=10, clock=FakeClock())
        for body in "abcde":
            queue.send(body)
        batch = queue.receive_batch(3)
        self.assertEqual([m.body for m in batch], ["a", "b", "c"])
        self.assertEqual(len({m.receipt for m in batch}), 3)
        self.assertEqual([m.body for m in queue.receive_batch(10)], ["d", "e"])

    def test_bad_size_raises(self) -> None:
        with self.assertRaises(ValueError):
            mq.Queue("q", 10).receive_batch(0)


if __name__ == "__main__":
    unittest.main()
