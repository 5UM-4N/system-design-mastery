"""Challenges for chapter 12. Run with:  python challenges.py

These tests fail until you build the features they describe. Edit sharding.py.
Hints are in the README's "Challenges" section.

Challenge 1 - Split a hot range.
    Add RangePartitioner.split(at_key): insert a new boundary, so the range containing at_key
    becomes two shards. Then add ShardedTable.split(at_key) that splits the partitioner AND
    moves the rows that now belong to the new shard. Every row must stay findable.

Challenge 2 - A global secondary index.
    Add ShardedTable.add_index(column), maintained by insert(), and
    find_by_index(column, value) -> (rows, shards_asked) that asks only the shards that
    actually hold matching rows, instead of all of them.
"""

from __future__ import annotations

import unittest

import sharding as sh


def table() -> sh.ShardedTable:
    rows = sh.ShardedTable(sh.RangePartitioner(["k00100"]), "id")
    for n in range(200):
        rows.insert(f"k{n:05d}", {"id": f"k{n:05d}", "customer": f"c{n % 50}"})
    return rows


class Challenge1Split(unittest.TestCase):
    def test_split_adds_a_shard_and_keeps_every_row_findable(self) -> None:
        rows = table()
        rows.split("k00150")
        self.assertEqual(rows.partitioner.shard_count, 3)
        self.assertEqual(len(rows.shards), 3)
        for n in (0, 99, 100, 149, 150, 199):
            found, asked = rows.find_by_shard_key(f"k{n:05d}")
            self.assertEqual((len(found), asked), (1, 1))

    def test_rows_moved_to_the_new_shard(self) -> None:
        rows = table()
        rows.split("k00150")
        self.assertEqual([len(s) for s in rows.shards], [100, 50, 50])


class Challenge2GlobalIndex(unittest.TestCase):
    def test_index_lookup_asks_only_shards_with_matches(self) -> None:
        rows = sh.ShardedTable(sh.HashPartitioner(8), "id")
        rows.add_index("customer")
        for n in range(400):
            rows.insert(f"o{n}", {"id": f"o{n}", "customer": "big" if n < 3 else f"c{n}"})
        found, asked = rows.find_by_index("customer", "big")
        self.assertEqual(len(found), 3)
        self.assertLessEqual(asked, 3)  # a scatter-gather would ask all 8


if __name__ == "__main__":
    unittest.main()
