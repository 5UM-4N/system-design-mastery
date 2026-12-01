"""Challenges for chapter 16. Run with:  python challenges.py

These tests fail until you build the features they describe. Edit geohash.py.
Hints are in the README's "Challenges" section.

Challenge 1 - Decode to a point.
    Add decode(geohash) -> (lat, lon, lat_error, lon_error): the centre of the cell, plus half
    its height and width (how far the real point could be from the centre).

Challenge 2 - The k nearest.
    Add GeoIndex.k_nearest(lat, lon, k) -> list of (name, distance_km), nearest first. Start
    with the cell and its neighbours, and keep widening the ring of cells until you are SURE
    nothing outside could be closer than your k-th result. Must match brute force exactly.
"""

from __future__ import annotations

import random
import unittest

import geohash as gh


class Challenge1Decode(unittest.TestCase):
    def test_round_trip_lands_within_the_error(self) -> None:
        rng = random.Random(1)
        for _ in range(200):
            lat, lon = rng.uniform(-80, 80), rng.uniform(-170, 170)
            c_lat, c_lon, e_lat, e_lon = gh.decode(gh.encode(lat, lon, 8))
            self.assertLessEqual(abs(c_lat - lat), e_lat)
            self.assertLessEqual(abs(c_lon - lon), e_lon)

    def test_longer_hashes_are_more_precise(self) -> None:
        self.assertLess(gh.decode("u4pruydqqvj")[2], gh.decode("u4pru")[2])


class Challenge2KNearest(unittest.TestCase):
    def test_matches_brute_force(self) -> None:
        rng = random.Random(2)
        index, points = gh.GeoIndex(6), []
        for n in range(2000):
            lat, lon = 40.7 + rng.uniform(-0.05, 0.05), -74.0 + rng.uniform(-0.07, 0.07)
            points.append((f"p{n}", lat, lon))
            index.add(f"p{n}", lat, lon)
        for _ in range(10):
            lat, lon = 40.7 + rng.uniform(-0.04, 0.04), -74.0 + rng.uniform(-0.06, 0.06)
            exact = sorted((gh.haversine_km(lat, lon, p_lat, p_lon), name)
                           for name, p_lat, p_lon in points)[:5]
            got = index.k_nearest(lat, lon, 5)
            self.assertEqual([name for name, _ in got], [name for _, name in exact])

    def test_sparse_data_widens_the_search(self) -> None:
        index = gh.GeoIndex(7)
        index.add("far", 40.75, -74.0)  # several cells away from the query
        self.assertEqual([n for n, _ in index.k_nearest(40.70, -74.0, 1)], ["far"])


if __name__ == "__main__":
    unittest.main()
