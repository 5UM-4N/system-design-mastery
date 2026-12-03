# Runnable designs

The chapters each teach one building block. A design wires several of them together into one service and runs it under traffic, so you can watch a whole interview answer work, not just its parts.

Every design imports its chapters unchanged: nothing is copied or re-implemented. Like the chapters, each one has a demo whose real output is in its README, and tests.

| # | Design | Built from | What the demo shows |
|---|---|---|---|
| 01 | [URL shortener](01-url-shortener/) | 01, 02, 03, 05 | 85% of 100,000 redirects never reach the database; a new cache server raises database reads 51% with a hash ring and 179% with `hash % N`; a scraper's 10,000 guesses find 0 links |

Each design pairs with a [mock interview](../interviews/): the interview gives the full 45-minute answer, and the design runs its core.
