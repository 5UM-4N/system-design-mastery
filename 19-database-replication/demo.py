"""Demo: stale replica reads, write latency per mode, and writes lost when the primary dies.

SIMULATION: one primary and two replicas in memory. Network delays are drawn from a seeded
generator (replica-1 is close and fast, replica-2 is far and sometimes slow), and time is a
number of milliseconds we compute, not wait for. Output is the same on every run.
"""

from __future__ import annotations

import random

from replication import ReplicatedDatabase, Replica

WRITES = 200
EVERY_MS = 10
READ_AFTER_MS = 50
CRASH_MS = 1000


def cluster(mode: str, seed: int = 7) -> ReplicatedDatabase:
    replicas = [Replica("replica-1", (2, 25)), Replica("replica-2", (20, 300))]
    return ReplicatedDatabase(replicas, mode, random.Random(seed))


def percentile(values: list[float], p: float) -> float:
    ordered = sorted(values)
    return ordered[min(len(ordered) - 1, int(p * len(ordered)))]


def main() -> None:
    print(f"SIMULATION: 1 primary + 2 replicas; a write every {EVERY_MS} ms; "
          "network delays are seeded")
    print("            replica-1: 2-25 ms away    replica-2: 20-300 ms away")
    print()

    db = cluster("async")
    rng = random.Random(1)
    stale = stale_with_token = to_primary = 0
    for n in range(WRITES):
        now = n * EVERY_MS
        lsn, _ = db.write(f"profile:{n % 20}", f"v{n}", now)
        replica = rng.choice(db.replicas)  # the load balancer picks a replica for the read
        value, _ = db.read(f"profile:{n % 20}", replica, now + READ_AFTER_MS)
        stale += value != f"v{n}"
        value, source = db.read(f"profile:{n % 20}", replica, now + READ_AFTER_MS, min_lsn=lsn)
        stale_with_token += value != f"v{n}"
        to_primary += source == "primary"
    print(f"[1/3] Each user updates their profile, then reloads it {READ_AFTER_MS} ms later "
          "from a replica")
    print(f"      plain replica reads:        {stale}/{WRITES} saw their OLD profile")
    print(f"      with read-your-writes token: {stale_with_token}/{WRITES} stale "
          f"({to_primary} reads sent to the primary instead)")
    print()

    print("[2/3] How long until the client hears \"saved\"?")
    print(f"      {'mode':<11}{'average':>10}{'p99':>10}")
    for mode in ("async", "semi-sync", "sync"):
        db = cluster(mode)
        waits = [db.write("k", str(n), n * EVERY_MS)[1] - n * EVERY_MS for n in range(WRITES)]
        average, p99 = sum(waits) / len(waits), percentile(waits, 0.99)
        print(f"      {mode:<11}{average:>8.1f} ms{p99:>7.1f} ms")
    print()

    print(f"[3/3] The primary crashes at t={CRASH_MS} ms and the most up-to-date replica "
          "is promoted")
    print("      acknowledged writes lost:")
    print(f"      {'mode':<11}{'replicas all fine':>19}{'replica-1 lost too':>20}")
    lost_by_mode, lost_both = {}, {}
    for mode in ("async", "semi-sync", "sync"):
        db = cluster(mode)
        for n in range(WRITES):
            db.write("k", str(n), n * EVERY_MS)
        _, lost = db.fail_over(CRASH_MS)
        _, lost_far = db.fail_over(CRASH_MS, survivors=[db.replicas[1]])
        lost_by_mode[mode], lost_both[mode] = len(lost), len(lost_far)
        print(f"      {mode:<11}{len(lost):>19}{len(lost_far):>20}")
    print()
    print(f"RESULT: {stale} of {WRITES} users saw stale data on a replica; a freshness token "
          "fixed all of them.")
    print(f"        Async was fastest but lost {lost_by_mode['async']} confirmed writes; "
          f"semi-sync lost {lost_by_mode['semi-sync']}, until the one")
    print(f"        replica that acknowledged them died too: then it lost "
          f"{lost_both['semi-sync']}. Sync lost {lost_both['sync']}.")


if __name__ == "__main__":
    main()
