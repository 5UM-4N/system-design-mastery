# Design 01 · URL Shortener

"Design TinyURL" is one of the most common system design interview questions. The chapters each taught you one part of the answer. This design wires four of them together into one running service, so you can watch the whole thing handle traffic: real redirects, a cache server joining mid-traffic, and a scraper guessing codes.

It's the runnable companion to the [TinyURL mock interview](../../interviews/02-url-shortener.md). Read that for the full 45-minute answer (requirements, estimates, API); run this to see the core of it work.

## The design

![The request path: clients, a rate limiter, an app server, a code generator and a database for shortening, and a hash ring router over four LRU cache servers for redirects](../../assets/designs/01-url-shortener.svg)

Two kinds of request follow two paths:

- **Shorten** (rare): make a random code, save it in the database.
- **Redirect** (most of the traffic): find the code's cache server, and only on a **cache miss** (the code isn't in that server's cache) read the database.

Every request passes the rate limiter first.

## Built from four chapters

Nothing here is re-implemented. Each part is imported, unchanged, from the chapter that teaches it:

| Part | Chapter | Its job in this design |
|---|---|---|
| Rate limiter | [01](../../01-rate-limiter/) | One token bucket per client: a burst of 20 requests, then 5 a second. Over that, the answer is a 429 |
| Cache servers | [02](../../02-lru-cache/) | Each cache server is one LRU cache of 1,000 links, so the most clicked links stay in memory |
| Router | [03](../../03-consistent-hashing/) | A hash ring picks the one cache server for each code, so adding a server moves few codes |
| Codes | [05](../../05-url-shortener/) | Random 7-character base62 codes, so nobody can find links by counting |

## The code

All in [url_service.py](url_service.py), 137 lines:

- [Lines 28 to 34](url_service.py#L28-L34) put the four chapter folders on the import path and import them. If one chapter fixes a bug, this design gets the fix too.
- [`CacheCluster`](url_service.py#L45-L82): one LRU cache per server, and a `routing` setting (`"ring"` or `"modulo"`) so the demo can compare the two routers on identical traffic.
- [`_admit`](url_service.py#L102-L110): the rate limit check, which runs before any other work, so a refused request costs a dictionary lookup and never a database read.
- [`redirect`](url_service.py#L121-L134): rate limit, then the code's cache server, then the database only on a miss. An unknown code is never cached, so every guess at one costs a database read. That's the reason the rate limiter matters.

## Run it

```bash
python demo.py
python -m unittest
```

The demo is a simulation: the servers are objects, the database is a dict, time is a simulated clock, and the clicks are generated with a fixed seed. Real output:

![Animated recording of python demo.py](../../assets/demos/designs/01-url-shortener.svg)

The same output as text:

<!-- demo-output:start -->
```text
SIMULATION: an in-memory URL shortener built from chapters 01, 02, 03 and 05

[1/4] 1,000 users shortened 10,000 links (random 7-character codes)
      first codes: E71Lhfe 8L6HLVy 5Br215d ewC1zcJ; collisions retried: 0

[2/4] 100,000 redirects from 5,000 visitors; 4 cache servers x 1,000 links
      reached the database: 15,001 (15.0%); rate limited: 0
      lookups per cache server: 24,785, 25,806, 28,298, 21,111

[3/4] A 5th cache server joins. Database reads in the 2,000 redirects
      just before it and just after it:
      router       codes that moved    before    after
      hash ring                 21%        277       419
      hash % N                  80%        276       771

[4/4] A scraper guesses 10,000 codes in 10 seconds
      allowed: 69; refused with 429: 9,931; links found: 0; database reads caused: 69

RESULT: the cache cluster kept 85% of redirects away from the database.
        A new cache server raised database reads by 51% with a hash ring, 179% with hash % N.
        The scraper's 10,000 guesses found 0 links; the rate limiter let only 69 reach the database.
```
<!-- demo-output:end -->

What to notice:

- **Part 2: the cache does most of the work.** 85% of 100,000 redirects never reached the database, with only 4,000 of the 10,000 links cached. Popular links are clicked far more often than the rest, and the LRU caches keep exactly those. No client was rate limited: normal users stay well under 20 requests at once.
- **The servers aren't equally busy.** The quietest cache server got 21,111 lookups and the busiest 28,298. The ring splits *links* evenly, not *clicks*. In this run cache-2 holds the most links, yet cache-3 is the busiest, because it holds the second and fourth most clicked links. That's chapter 03's warning about hot keys, happening inside a real design.
- **Part 3 is why the router matters.** Both clusters gained the same extra cache server. With the hash ring, 21% of codes moved (all of them to the new server), and database reads rose 51% while it filled. With `hash % N`, 80% of codes moved, so most of the cache was suddenly in the wrong place, and database reads rose 179%. On a real system, that spike lands on the database exactly when you were adding capacity.
- **Part 4: the limiter protects the database from guessing.** Random 7-character codes meant 10,000 guesses found 0 links. But each wrong guess is a cache miss, and a database read. The rate limiter let through 69: the burst of 20, then 5 a second for the rest of the 10 seconds. Without it, all 10,000 would have reached the database.

## Try it yourself

Change one constant at the top of [demo.py](demo.py), predict the new output, then run it:

- `CAPACITY_EACH = 250`: how much of the 85% survives a cache a quarter of the size?
- `SERVERS = 2`: a third server now joins in part 3. What share of codes should the hash ring move, and does `hash % N` still move more?
- `BURST, RATE = 100, 50.0`: how many database reads does the scraper cause now?

## What this design leaves out

Each of these is a good interview follow-up, and most have a chapter:

- **A database bigger than one machine.** Split the codes across shards with [chapter 12](../../12-database-sharding/). Codes are random, so hash sharding spreads writes evenly.
- **A rate limiter shared by many app servers.** Here each client's bucket lives in one process. With many app servers, the buckets must live in a shared store, or each server allows the full limit. Chapter 01's interview questions cover this.
- **Caching unknown codes.** Storing "not found" for a short time (**negative caching**) would stop repeated guesses at the same code from reaching the database. It doesn't help against random guesses, which are almost never repeated, so the rate limiter is still needed.
- **A viral link.** One very hot link can overload its single cache server. See [chapter 20](../../20-caching-strategies/) for stampedes and [chapter 21](../../21-cdn-edge-caching/) for serving popular responses from caches close to users.
- **301 or 302 redirects, analytics, custom aliases and expiry.** These are product decisions, covered in the [mock interview](../../interviews/02-url-shortener.md).
