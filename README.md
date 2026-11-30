![system-design-mastery](assets/banner.svg)

Every core system design concept implemented as a small, working, tested Python module (~150 lines) you can read in 15 minutes and run with one command. No frameworks, no dependencies — just the Python 3.11+ standard library. Built for junior developers learning by doing, mid-level engineers preparing for interviews, and seniors looking for a clean reference.

## How to use this repo

Clone the repository, pick a chapter, and run its demo or test suite directly:

```bash
git clone https://github.com/mannietech15/system-design-mastery.git
cd system-design-mastery/01-rate-limiter
python demo.py
python -m unittest
```

## Chapters

| # | Chapter | Concepts | Status |
|---|---|---|---|
| 01 | Rate Limiter | token bucket, sliding window | 🔜 |
| 02 | LRU Cache | eviction, O(1) design | 🔜 |
| 03 | Consistent Hashing | hash ring, virtual nodes | 🔜 |
| 04 | Load Balancer | round robin, health checks | 🔜 |
| 05 | URL Shortener | base62, caching | 🔜 |
| 06 | Message Queue | pub/sub, delivery guarantees | 🔜 |
| 07 | Circuit Breaker | failure detection, half-open state | 🔜 |
| 08 | Bloom Filter | bit array, false positives | 🔜 |
| 09 | Distributed Lock | leases, fencing tokens | 🔜 |
| 10 | Leader Election | heartbeats, term numbers | 🔜 |
| 11 | Write-Ahead Log | append-only log, crash recovery | 🔜 |
| 12 | Database Sharding | range vs. hash partitioning | 🔜 |
| 13 | Idempotency Keys & Retries | deduplication, exponential backoff | 🔜 |
| 14 | Event Sourcing | event store, state projection | 🔜 |
| 15 | Gossip Protocol | epidemic broadcast, convergence | 🔜 |
| 16 | Geohashing | spatial indexing, proximity search | 🔜 |
| 17 | Merkle Trees | hash trees, anti-entropy sync | 🔜 |
| 18 | Raft Consensus | leader election, log replication | 🔜 |

## Contributing

Want to add a chapter, improve an explanation, or contribute a translation? Read [CONTRIBUTING.md](CONTRIBUTING.md) first.

---

If this helped you, a ⭐ helps others find it.
