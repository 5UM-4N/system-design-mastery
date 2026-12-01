![system-design-mastery](assets/banner.svg)

System design concepts implemented as small, tested Python modules you can read in one sitting and run with one command. Each chapter is about 150 lines of standard-library Python 3.11+, with nothing to install.

It's written for developers learning system design, preparing for interviews, or wanting a reference implementation to point a colleague at.

## How to use this repo

```bash
git clone https://github.com/mannietech15/system-design-mastery.git
cd system-design-mastery/01-rate-limiter
python demo.py
python -m unittest
```

Each chapter folder has the same four files: `README.md` (the lesson), the implementation, `demo.py`, and the tests.

## Chapters

| # | Chapter | Concepts | Status |
|---|---|---|---|
| 01 | [Rate Limiter](01-rate-limiter/) | token bucket, sliding window | In review |
| 02 | [LRU Cache](02-lru-cache/) | eviction, O(1) design | In review |
| 03 | [Consistent Hashing](03-consistent-hashing/) | hash ring, virtual nodes | In review |
| 04 | [Load Balancer](04-load-balancer/) | round robin, health checks | In review |
| 05 | [URL Shortener](05-url-shortener/) | base62, caching | In review |
| 06 | [Message Queue](06-message-queue/) | pub/sub, delivery guarantees | In review |
| 07 | [Circuit Breaker](07-circuit-breaker/) | failure detection, half-open state | In review |
| 08 | [Bloom Filter](08-bloom-filter/) | bit array, false positives | In review |
| 09 | [Distributed Lock](09-distributed-lock/) | leases, fencing tokens | In review |
| 10 | [Leader Election](10-leader-election/) | heartbeats, term numbers | In review |
| 11 | [Write-Ahead Log](11-write-ahead-log/) | append-only log, crash recovery | In review |
| 12 | [Database Sharding](12-database-sharding/) | range vs. hash partitioning | In review |
| 13 | [Idempotency Keys & Retries](13-idempotency-and-retries/) | deduplication, exponential backoff | In review |
| 14 | [Event Sourcing](14-event-sourcing/) | event store, state projection | In review |
| 15 | [Gossip Protocol](15-gossip-protocol/) | epidemic broadcast, convergence | In review |
| 16 | [Geohashing](16-geohashing/) | spatial indexing, proximity search | In review |
| 17 | [Merkle Trees](17-merkle-trees/) | hash trees, anti-entropy sync | In review |
| 18 | [Raft Consensus](18-raft-consensus/) | leader election, log replication | In review |

## Contributing

Corrections, new chapters and translations are welcome. Read [CONTRIBUTING.md](CONTRIBUTING.md) first.

## Contributors

- [mannietech15](https://github.com/mannietech15): author and maintainer

## License

[MIT](LICENSE)
