# system-design-mastery — Project Plan

> **Learn system design by running it.**
> Every core system design concept as a small, working, tested implementation you can read in 15 minutes and run with one command.

---

## 1. Why this project

System design is one of the most-starred topics on GitHub, but the big repos only *explain* it:

| Repo | Stars | Format |
|---|---|---|
| donnemartin/system-design-primer | ~380k | Text |
| ByteByteGoHq/system-design-101 | ~91k | Diagrams |

**The gap:** almost nothing lets you *run* each concept and watch it work. That is what this repo does.

**Who it's for**

- **Juniors** — learn system design by running code, not memorising diagrams.
- **Mid-level devs** — interview preparation with real implementations.
- **Seniors** — a clean reference to share with their team.

---

## 2. Core decisions

| Decision | Choice | Reason |
|---|---|---|
| Language | **Python 3.11+** | Every developer can read it, whatever their main language. |
| Dependencies | **None** (standard library only) | `python demo.py` works instantly. No install step to lose people. |
| Tests | `unittest` (standard library) | Same reason — zero setup. |
| Chapter size | ~150 lines of implementation | Readable in one sitting. |
| Other languages | Community contributions later (TypeScript, Go, Rust) | Translations bring contributors and stars. |
| License | MIT | People only use and share licensed code. |

---

## 3. Repository structure

```
system-design-mastery/
├── README.md                  # landing page (see section 6)
├── CONTRIBUTING.md            # how to add a chapter or a translation
├── LICENSE                    # MIT
├── assets/                    # banner + diagrams (SVG)
├── 01-rate-limiter/
├── 02-lru-cache/
├── 03-consistent-hashing/
├── 04-load-balancer/
└── 05-url-shortener/
```

---

## 4. Chapter template

Every chapter has **exactly** this shape, so readers always know where to look.

```
NN-chapter-name/
├── README.md          # the lesson
├── <name>.py          # the implementation (~150 lines, heavily commented)
├── demo.py            # run it and watch it work in the terminal
└── test_<name>.py     # unittest tests
```

### Chapter README outline (copy for each chapter)

```markdown
# NN · Chapter Name

> One-sentence summary of what this solves.

## The problem
A real-world scenario in 3–4 sentences. Why does this exist?

## How it works
Diagram (SVG in /assets) + plain-English explanation. No jargon without a definition.

## The code
Walk through the key parts of <name>.py — link to line numbers.

## Run it
    python demo.py
Show the expected terminal output.

## Trade-offs
What this approach is good at, what it's bad at, and the alternatives.

## How it's done in production
How real systems do this (e.g. Redis, Nginx, Stripe, Cloudflare, DynamoDB) and what they add on top.

## Interview angle
3–5 questions this topic comes up in, with short answer hints.

## Go further
Links to papers, talks and docs.
```

### Quality bar for every chapter

- [ ] `python demo.py` runs with zero setup and the output *shows* the concept working.
- [ ] `python -m unittest` passes.
- [ ] Implementation ≤ ~150 lines, with a comment explaining every non-obvious line.
- [ ] One diagram.
- [ ] Every term is defined the first time it's used.
- [ ] A junior can follow it; a senior learns something from "production" + "trade-offs".

---

## 5. The first 5 chapters (launch set)

### 01 · Rate Limiter
- **Implements:** Token Bucket and Sliding Window Counter.
- **Demo:** fire 100 requests at a limit of 10/sec; print allowed vs. blocked live, side by side for both algorithms.
- **Production:** Redis + Lua for atomicity across servers, Stripe's and Cloudflare's approaches, `429` + `Retry-After` headers.
- **Interview:** "Design a rate limiter for an API", "How do you rate-limit across 50 servers?"
- **Note:** you built Throt — reuse that knowledge, link to it in "Go further".

### 02 · LRU Cache
- **Implements:** O(1) LRU cache with a hash map + doubly linked list (written by hand, not `OrderedDict`, so the idea is visible).
- **Demo:** fill a cache of size 5, access keys, print every eviction and the hit/miss ratio.
- **Production:** Redis eviction policies, CDN caching, cache invalidation and TTLs.
- **Interview:** "Implement an LRU cache", "Cache-aside vs. write-through?"

### 03 · Consistent Hashing
- **Implements:** a hash ring with virtual nodes.
- **Demo:** place 10,000 keys on 4 servers, add a 5th — print how many keys moved (~20%) vs. naive `hash % N` (~80%).
- **Production:** DynamoDB, Cassandra, Discord, load balancers.
- **Interview:** "How do you shard a cache?", "What happens when a server dies?"

### 04 · Load Balancer
- **Implements:** Round Robin, Least Connections, Weighted Round Robin, plus health checks.
- **Demo:** route requests to 3 simulated servers, kill one mid-run, show traffic routing around it.
- **Production:** Nginx, HAProxy, AWS ALB, L4 vs. L7 balancing.
- **Interview:** "How does a load balancer detect a dead server?", "Sticky sessions — when and why?"

### 05 · URL Shortener
- **Implements:** base62 ID generation, an in-memory store, and an LRU cache in front of it (reuses chapter 02).
- **Demo:** shorten 1,000 URLs, resolve them with a skewed access pattern, print cache hit rate.
- **Production:** ID generation at scale (Snowflake IDs), read-heavy caching, analytics.
- **Interview:** "Design TinyURL" — the classic.

---

## 6. Main README outline

1. **Banner** — repo name + tagline (SVG in `assets/`).
2. **One paragraph:** what this is and who it's for.
3. **How to use this repo:** `git clone` → `cd 01-rate-limiter` → `python demo.py`.
4. **Chapter table:**

   | # | Chapter | Concepts | Status |
   |---|---|---|---|
   | 01 | Rate Limiter | token bucket, sliding window | ✅ |
   | 02 | LRU Cache | eviction, O(1) design | ✅ |
   | 03 | Consistent Hashing | hash ring, virtual nodes | ✅ |
   | 04 | Load Balancer | round robin, health checks | ✅ |
   | 05 | URL Shortener | base62, caching | ✅ |
   | 06 | Message Queue | pub/sub, at-least-once | 🔜 |
   | … | … | … | 🔜 |

5. **Contributing** — add a chapter or a translation (link to `CONTRIBUTING.md`).
6. **Star prompt** — one line: "If this helped you, a ⭐ helps others find it."

---

## 7. Roadmap (one chapter per week after launch)

| # | Chapter |
|---|---|
| 06 | Message Queue (pub/sub, delivery guarantees) |
| 07 | Circuit Breaker |
| 08 | Bloom Filter |
| 09 | Distributed Lock |
| 10 | Leader Election |
| 11 | Write-Ahead Log |
| 12 | Database Sharding |
| 13 | Idempotency Keys & Retries |
| 14 | Event Sourcing |
| 15 | Gossip Protocol |
| 16 | Geohashing (proximity search) |
| 17 | Merkle Trees |
| 18 | Raft Consensus (simplified) |

---

## 8. Launch plan

1. **Don't launch early.** Go public only when chapters 01–05 meet the quality bar.
2. **Repo setup:** description, topics (`system-design`, `distributed-systems`, `interview-preparation`, `python`, `backend`, `learning`), MIT license, social preview image.
3. **Launch posts (same week):**
   - Hacker News — "Show HN: Learn system design by running it"
   - Reddit — r/programming, r/learnprogramming, r/cscareerquestions, r/Python
   - X + LinkedIn — a short GIF of the consistent-hashing demo
   - dev.to / Hashnode — "I implemented 5 system design concepts in ~150 lines each"
4. **After launch:** one new chapter per week, each with its own post. Reply to every issue and PR fast.

---

## 9. Build order (first 3 weeks)

| Week | Work |
|---|---|
| 1 | Repo skeleton, LICENSE, CONTRIBUTING, main README, chapter template. Chapter 01 complete. |
| 2 | Chapters 02 and 03 complete. |
| 3 | Chapters 04 and 05 complete. Banner + diagrams. Final polish → launch. |

---

## 10. Success milestones

- **100 stars** — people want it.
- **1,000 stars** — you've found your audience.
- **10,000+** — takes consistency, time, and some luck. Keep shipping chapters.
