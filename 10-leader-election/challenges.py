"""Challenges for chapter 10. Run with:  python challenges.py

These tests fail until you build the features they describe. Edit leader_election.py.
Hints are in the README's "Challenges" section.

Challenge 1 - Check quorum.
    A leader cut off from the majority keeps believing it leads (see the demo). Give Cluster
    an optional check_quorum argument (default False). When True, a leader that hasn't been
    able to reach a majority (itself included) for longer than the maximum election timeout
    steps down to follower.

Challenge 2 - Count elections.
    Add Cluster.elections: how many times any node has become a candidate. Useful for
    spotting a cluster that keeps re-electing (a sign timeouts are too short).
"""

from __future__ import annotations

import random
import unittest

import leader_election as le


def cluster(**kwargs: bool) -> le.Cluster:
    nodes = le.Cluster(5, random.Random(1), **kwargs)
    nodes.run_until_leader(2000)
    return nodes


class Challenge1CheckQuorum(unittest.TestCase):
    def test_a_cut_off_leader_steps_down(self) -> None:
        nodes = cluster(check_quorum=True)
        (old, _), = nodes.leaders()
        others = [n.id for n in nodes.nodes if n.id != old]
        nodes.partition({old, others[0]}, set(others[1:]))
        for _ in range(60):  # 600 ms, double the longest election timeout
            nodes.tick()
        self.assertIsNot(nodes.nodes[old].role, le.Role.LEADER)

    def test_a_healthy_leader_stays(self) -> None:
        nodes = cluster(check_quorum=True)
        (old, _), = nodes.leaders()
        for _ in range(100):
            nodes.tick()
        self.assertEqual(nodes.leaders()[0][0], old)

    def test_off_by_default(self) -> None:
        nodes = cluster()
        (old, _), = nodes.leaders()
        others = [n.id for n in nodes.nodes if n.id != old]
        nodes.partition({old, others[0]}, set(others[1:]))
        for _ in range(60):
            nodes.tick()
        self.assertIs(nodes.nodes[old].role, le.Role.LEADER)


class Challenge2Elections(unittest.TestCase):
    def test_counts_candidacies(self) -> None:
        nodes = cluster()
        first = nodes.elections
        self.assertGreaterEqual(first, 1)
        (leader, _), = nodes.leaders()
        nodes.nodes[leader].alive = False
        nodes.run_until_leader(2000)
        self.assertGreater(nodes.elections, first)


if __name__ == "__main__":
    unittest.main()
