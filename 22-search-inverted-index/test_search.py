"""Tests for search.py."""

from __future__ import annotations

import random
import unittest

from search import InvertedIndex, tokenize


def index_of(*texts: str) -> InvertedIndex:
    index = InvertedIndex()
    for doc_id, text in enumerate(texts):
        index.add(doc_id, text)
    return index


class TokenizeTest(unittest.TestCase):
    def test_lowercases_splits_and_drops_stop_words(self) -> None:
        self.assertEqual(tokenize("The Red-Shoes, for RUNNING!"), ["red", "shoes", "running"])


class IndexTest(unittest.TestCase):
    def test_postings_are_sorted_document_ids(self) -> None:
        index = index_of("red shoes", "blue shoes", "red hat")
        self.assertEqual(index.postings["shoes"], [0, 1])
        self.assertEqual(index.postings["red"], [0, 2])

    def test_documents_must_arrive_in_order_and_once(self) -> None:
        index = index_of("a b", "c d")
        with self.assertRaises(ValueError):
            index.add(0, "again")
        with self.assertRaises(ValueError):
            index.add(1, "duplicate")


class SearchAllTest(unittest.TestCase):
    def test_returns_documents_with_every_word(self) -> None:
        index = index_of("red running shoes", "red hat", "blue running shoes", "red shoes")
        self.assertEqual(index.search_all("red shoes"), [0, 3])
        self.assertEqual(index.search_all("purple"), [])
        self.assertEqual(index.search_all("the and"), [])

    def test_matches_a_full_scan_on_random_text(self) -> None:
        rng = random.Random(4)
        vocabulary = [f"w{n}" for n in range(60)]
        texts = [" ".join(rng.choices(vocabulary, k=6)) for _ in range(2000)]
        index = index_of(*texts)
        for _ in range(50):
            query = " ".join(rng.sample(vocabulary, rng.randint(1, 3)))
            words = set(tokenize(query))
            expected = [d for d, t in enumerate(texts) if words <= set(tokenize(t))]
            self.assertEqual(index.search_all(query), expected, query)

    def test_a_rare_word_keeps_the_search_cheap(self) -> None:
        texts = ["common word"] * 5000 + ["common rare"]
        index = index_of(*texts)
        self.assertEqual(index.search_all("rare common"), [5000])
        self.assertLess(index.examined, 50)


class Bm25Test(unittest.TestCase):
    def test_rare_words_count_more_than_common_ones(self) -> None:
        index = index_of(*(["shoes"] * 50), "trail")
        ranked = [doc for doc, _ in index.bm25("trail shoes", top=51)]
        self.assertEqual(ranked[0], 50)  # the one "trail" doc beats all 50 "shoes" docs

    def test_repeating_a_word_has_diminishing_returns(self) -> None:
        index = index_of("shoes " * 30, "shoes waterproof trail", *(["hat"] * 20))
        ranked = [doc for doc, _ in index.bm25("waterproof trail shoes")]
        self.assertEqual(ranked[0], 1)

    def test_no_match_gives_no_results(self) -> None:
        self.assertEqual(index_of("red hat").bm25("shoes"), [])


class CompleteTest(unittest.TestCase):
    def test_prefix_suggestions_most_common_first(self) -> None:
        index = index_of("water bottle", "waterproof jacket", "waterproof boots", "wallet")
        self.assertEqual(index.complete("wat"), [("waterproof", 2), ("water", 1)])
        self.assertEqual(index.complete("zzz"), [])
        # Regression test: the prefix wasn't lowercased like the indexed words, so "Wat" found
        # nothing.
        self.assertEqual(index.complete("Wat"), index.complete("wat"))

    def test_new_documents_update_suggestions(self) -> None:
        index = index_of("water")
        index.complete("wa")
        index.add(1, "wallet")
        self.assertIn(("wallet", 1), index.complete("wa"))


if __name__ == "__main__":
    unittest.main()
