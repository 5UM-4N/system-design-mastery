"""Challenges for chapter 21. Run with:  python challenges.py

These tests fail until you build the features they describe. Edit cdn.py.
Hints are in the README's "Challenges" section.

Challenge 1 - Purge.
    You shipped a typo to a product page and the CDN will keep serving it for 60 s. Add
    Edge.purge(url) (remove that page's entry) and Edge.purge_prefix(path_prefix) (remove
    every entry whose path starts with it). The next request must go to the origin.

Challenge 2 - s-maxage.
    RFC 9111: s-maxage applies only to shared caches (like a CDN edge) and overrides max-age
    for them. Give Origin an optional s_maxage argument (default None). When set, edges use
    it instead of max_age to decide freshness, so the edge can cache for 5 minutes while
    browsers cache for 10 seconds.
"""

from __future__ import annotations

import unittest

from cdn import Edge, Origin

BASE = "https://shop.example"


class Challenge1Purge(unittest.TestCase):
    def setUp(self) -> None:
        self.edge = Edge(Origin(lambda path, now: 1, 1000, max_age=60))
        for path in ("/product/1", "/product/2", "/blog/1"):
            self.edge.get(f"{BASE}{path}?a=1", 0)

    def test_purged_page_is_fetched_again(self) -> None:
        self.edge.purge(f"{BASE}/product/1?a=1")
        self.assertEqual(self.edge.get(f"{BASE}/product/1?a=1", 1), "MISS")
        self.assertEqual(self.edge.get(f"{BASE}/product/2?a=1", 1), "HIT")

    def test_prefix_purge_clears_a_whole_section(self) -> None:
        self.edge.purge_prefix("/product/")
        self.assertEqual(self.edge.get(f"{BASE}/product/2?a=1", 1), "MISS")
        self.assertEqual(self.edge.get(f"{BASE}/blog/1?a=1", 1), "HIT")


class Challenge2SharedMaxAge(unittest.TestCase):
    def test_edges_use_s_maxage(self) -> None:
        edge = Edge(Origin(lambda path, now: 1, 1000, max_age=10, s_maxage=300))
        edge.get(f"{BASE}/p?a=1", 0)
        self.assertEqual(edge.get(f"{BASE}/p?a=1", 200), "HIT")

    def test_without_it_max_age_still_rules(self) -> None:
        edge = Edge(Origin(lambda path, now: 1, 1000, max_age=10))
        edge.get(f"{BASE}/p?a=1", 0)
        self.assertNotEqual(edge.get(f"{BASE}/p?a=1", 200), "HIT")


if __name__ == "__main__":
    unittest.main()
