"""Challenges for chapter 15. Run with:  python challenges.py

These tests fail until you build the features they describe. Edit gossip.py.
Hints are in the README's "Challenges" section.

Challenge 1 - Push-only gossip.
    Give Cluster an optional mode argument: "push-pull" (default, today's behaviour) or
    "push" (only the sender's view travels, one message per exchange). Then measure it: push
    alone should need more rounds to reach everyone, because the last few nodes are only
    found when someone happens to push to them.

Challenge 2 - Declare the dead.
    A suspected node might just be slow. Add Cluster.dead(observer) -> set of peers suspected
    for MORE than `confirm` extra rounds (a new optional Cluster argument, default 3). A peer
    whose heartbeat rises again stops being suspected and is never declared dead.
"""

from __future__ import annotations

import random
import unittest

import gossip


def rounds(mode: str, seed: int) -> int:
    cluster = gossip.Cluster(300, random.Random(seed), heartbeats=False, mode=mode)
    cluster.set(0, "k", "v")
    return cluster.rounds_until_all_know("k", "v")


class Challenge1PushOnly(unittest.TestCase):
    def test_push_only_sends_one_message_per_exchange(self) -> None:
        cluster = gossip.Cluster(100, random.Random(1), heartbeats=False, mode="push")
        cluster.tick()
        self.assertEqual(cluster.messages, 100)

    def test_push_only_is_slower_to_reach_everyone(self) -> None:
        push = sum(rounds("push", seed) for seed in range(10))
        push_pull = sum(rounds("push-pull", seed) for seed in range(10))
        self.assertGreater(push, push_pull)


class Challenge2Dead(unittest.TestCase):
    def test_a_crashed_node_is_declared_dead_after_confirmation(self) -> None:
        cluster = gossip.Cluster(10, random.Random(2), timeout=3, confirm=3)
        for _ in range(10):
            cluster.tick()
        cluster.nodes[4].alive = False
        for _ in range(5):
            cluster.tick()
        self.assertNotIn(4, cluster.dead(0))  # suspected, not yet confirmed
        for _ in range(10):
            cluster.tick()
        self.assertIn(4, cluster.dead(0))

    def test_healthy_nodes_are_never_declared_dead_without_loss(self) -> None:
        cluster = gossip.Cluster(10, random.Random(3), timeout=3, confirm=3)
        for _ in range(40):
            cluster.tick()
        self.assertEqual(cluster.dead(0), set())


if __name__ == "__main__":
    unittest.main()
