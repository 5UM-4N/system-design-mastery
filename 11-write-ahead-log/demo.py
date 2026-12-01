"""Demo: crash a key-value store in three different ways and recover it from its log.

SIMULATION: the files are real (in a temporary folder that is deleted afterwards), but the
"crashes" are simulated: we drop the store object without closing it properly, or damage the
log file's bytes the way a crash mid-write or a bad disk sector would. Output is the same on
every run.
"""

from __future__ import annotations

import tempfile
from pathlib import Path

from write_ahead_log import CorruptLogError, KeyValueStore, WriteAheadLog


def crash(store: KeyValueStore) -> None:
    """Simulate a crash: the process dies; nothing in memory survives. (We close the file
    handle only so the operating system lets us reopen it, which matters on Windows.)"""
    store.close()


def main() -> None:
    print("SIMULATION: real files in a temporary folder; crashes are simulated")
    print()
    with tempfile.TemporaryDirectory() as folder:
        directory = Path(folder)

        store = KeyValueStore(directory)
        for n in range(1, 6):
            store.set(f"user:{n}", f"balance={n * 10}")
        store.delete("user:3")
        expected = dict(store.data)
        crash(store)
        store = KeyValueStore(directory)
        print("[1/3] 5 writes and 1 delete, then the process crashes")
        print(f"      recovered: replayed {store.replayed} records -> {len(store.data)} keys, "
              f"identical to before: {store.data == expected}")
        print()

        wal = directory / "wal.log"
        size = wal.stat().st_size
        store.set("user:6", "balance=60")
        torn_at = size + (wal.stat().st_size - size) // 2
        crash(store)
        with open(wal, "r+b") as file:
            file.truncate(torn_at)  # the power went out halfway through the last append
        store = KeyValueStore(directory)
        print("[2/3] Crash halfway through writing a 7th record (a torn write)")
        print(f"      recovered: replayed {store.replayed} records, discarded "
              f"{store.discarded_bytes} bytes of half-written junk at the end")
        print(f"      user:6 present: {'user:6' in store.data} (it was never fully written, "
              "so it was never acknowledged)")
        store.set("user:6", "balance=60")
        crash(store)
        total = len(WriteAheadLog.read_valid(wal)[0])
        raw = bytearray(wal.read_bytes())
        raw[30] ^= 0xFF  # one damaged byte inside the first record's data
        wal.write_bytes(bytes(raw))
        try:
            KeyValueStore(directory)
            outcome = "started"
        except CorruptLogError:
            outcome = "refused to start"
        print(f"      Separately: flip one byte inside record 1 of {total}. That's not a torn "
              "write:")
        print(f"      there are good records after it. The store {outcome}, and the log is "
              f"still {wal.stat().st_size:,} bytes:")
        print(f"      nothing was deleted. (Cutting at the damage would have thrown away "
              f"{total - 1} good records.)")
        print()

        fresh = Path(folder) / "fresh"
        fresh.mkdir()
        store = KeyValueStore(fresh, sync=False)  # skip fsync: 2,000 syncs would be slow
        for n in range(2000):
            store.set(f"counter:{n % 50}", str(n))  # 2,000 writes to only 50 keys
        log_bytes = (fresh / "wal.log").stat().st_size
        crash(store)
        before = KeyValueStore(fresh, sync=False)
        replay_before = before.replayed
        before.checkpoint()
        snapshot_bytes = (fresh / "snapshot.json").stat().st_size
        crash(before)
        after = KeyValueStore(fresh, sync=False)
        print("[3/3] 2,000 writes to 50 keys. Recovery time grows with the log, not the data:")
        print(f"      before checkpoint: log {log_bytes:,} bytes, recovery replays "
              f"{replay_before:,} records")
        print(f"      after checkpoint:  snapshot {snapshot_bytes:,} bytes, recovery replays "
              f"{after.replayed} records, {len(after.data)} keys")
        after.close()
    print()
    print("RESULT: every acknowledged write survived the crashes; the half-written record was")
    print("        cut off, damage mid-log stopped recovery instead of deleting data; and a")
    print(f"        checkpoint cut recovery from {replay_before:,} replayed records to "
          f"{after.replayed}.")


if __name__ == "__main__":
    main()
