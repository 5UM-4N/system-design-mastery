"""Challenges for chapter 11. Run with:  python challenges.py

These tests fail until you build the features they describe. Edit write_ahead_log.py.
Hints are in the README's "Challenges" section.

Challenge 1 - A safe increment.
    Add KeyValueStore.increment(key, by) -> int (missing keys start at 0, values are stored as
    strings). Careful: the checkpoint is only crash-safe because replaying a record twice is
    harmless. "add 5" replayed twice adds 10. Log something that's safe to replay.

Challenge 2 - Group commit.
    fsync is slow. Add a KeyValueStore.batch() context manager: writes inside it are appended
    as usual but fsynced ONCE, when the block ends. Outside a batch, behaviour is unchanged.
"""

from __future__ import annotations

import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import write_ahead_log as wal


class Base(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()


class Challenge1Increment(Base):
    def test_increment_survives_a_restart(self) -> None:
        store = wal.KeyValueStore(self.dir, sync=False)
        self.assertEqual(store.increment("visits", 5), 5)
        self.assertEqual(store.increment("visits", 2), 7)
        store.close()
        store = wal.KeyValueStore(self.dir, sync=False)
        self.assertEqual(store.data["visits"], "7")
        store.close()

    def test_replaying_the_log_over_a_snapshot_does_not_double_count(self) -> None:
        store = wal.KeyValueStore(self.dir, sync=False)
        store.increment("visits", 5)
        store.close()
        # The checkpoint crash window: snapshot written, old log not yet emptied.
        (self.dir / "snapshot.json").write_text(json.dumps({"visits": "5"}), encoding="utf-8")
        store = wal.KeyValueStore(self.dir, sync=False)
        self.assertEqual(store.data["visits"], "5")
        store.close()


class Challenge2GroupCommit(Base):
    def test_a_batch_fsyncs_once(self) -> None:
        store = wal.KeyValueStore(self.dir, sync=True)
        with mock.patch.object(wal.os, "fsync", wraps=os.fsync) as fsync:
            with store.batch():
                for n in range(10):
                    store.set(f"k{n}", "v")
        self.assertEqual(fsync.call_count, 1)
        store.close()
        self.assertEqual(len(wal.KeyValueStore(self.dir, sync=False).data), 10)

    def test_outside_a_batch_every_write_fsyncs(self) -> None:
        store = wal.KeyValueStore(self.dir, sync=True)
        with mock.patch.object(wal.os, "fsync", wraps=os.fsync) as fsync:
            store.set("a", "1")
            store.set("b", "2")
        self.assertEqual(fsync.call_count, 2)
        store.close()


if __name__ == "__main__":
    unittest.main()
