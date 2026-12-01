"""Challenges for chapter 18. Run with:  python challenges.py

These tests fail until you build the features they describe. Edit raft.py.
Hints are in the README's "Challenges" section.

Challenge 1 - Wait for a commit.
    Clients must only be told "done" after commit. Add RaftCluster.wait_for_commit(leader_id,
    index, max_ticks) -> bool: tick until that leader's commit_index reaches index (True), or
    give up after max_ticks (False).

Challenge 2 - Safe reads.
    A cut-off old leader can serve stale data. Add RaftCluster.read(node_id) -> list of
    applied commands, but only if node_id is a leader that can currently reach a majority
    (itself included). Otherwise return None.
"""

from __future__ import annotations

import random
import unittest

import raft


def elected(seed: int = 1) -> tuple[raft.RaftCluster, int]:
    cluster = raft.RaftCluster(5, random.Random(seed))
    cluster.run_until_leader(2000)
    return cluster, cluster.leaders()[0][0]


class Challenge1WaitForCommit(unittest.TestCase):
    def test_returns_true_once_committed(self) -> None:
        cluster, leader = elected()
        index = cluster.propose(leader, "set x=1")
        self.assertTrue(cluster.wait_for_commit(leader, index, max_ticks=20))
        self.assertGreaterEqual(cluster.commit_index[leader], index)

    def test_returns_false_without_a_majority(self) -> None:
        cluster, leader = elected()
        others = [n.id for n in cluster.nodes if n.id != leader]
        cluster.partition({leader, others[0]}, set(others[1:]))
        index = cluster.propose(leader, "set x=1")
        self.assertFalse(cluster.wait_for_commit(leader, index, max_ticks=20))


class Challenge2SafeReads(unittest.TestCase):
    def test_a_leader_with_a_majority_can_read(self) -> None:
        cluster, leader = elected()
        cluster.wait_for_commit(leader, cluster.propose(leader, "set x=1"), 20)
        self.assertEqual(cluster.read(leader), ["set x=1"])

    def test_a_cut_off_leader_refuses(self) -> None:
        cluster, leader = elected()
        others = [n.id for n in cluster.nodes if n.id != leader]
        cluster.partition({leader, others[0]}, set(others[1:]))
        self.assertIsNone(cluster.read(leader))

    def test_followers_refuse(self) -> None:
        cluster, leader = elected()
        follower = (leader + 1) % 5
        self.assertIsNone(cluster.read(follower))


if __name__ == "__main__":
    unittest.main()
