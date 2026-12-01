"""Challenges for chapter 22. Run with:  python challenges.py

These tests fail until you build the features they describe. Edit search.py.
Hints are in the README's "Challenges" section.

Challenge 1 - Phrase search.
    "running shoes" in quotes means those words next to each other, in that order. Make the
    index also remember each word's positions in each document, and add
    InvertedIndex.search_phrase(phrase) -> sorted document IDs containing the exact phrase
    (after tokenizing, so stop words are ignored).

Challenge 2 - OR queries.
    Add InvertedIndex.search_any(query) -> sorted document IDs containing AT LEAST ONE query
    word, with no duplicates. Merge the sorted postings lists rather than sorting everything
    again.
"""

from __future__ import annotations

import unittest

from search import InvertedIndex


def index_of(*texts: str) -> InvertedIndex:
    index = InvertedIndex()
    for doc_id, text in enumerate(texts):
        index.add(doc_id, text)
    return index


class Challenge1Phrases(unittest.TestCase):
    def test_words_must_be_adjacent_and_in_order(self) -> None:
        index = index_of("trail running shoes", "running trail shoes", "shoes for running",
                         "running shoes")
        self.assertEqual(index.search_phrase("running shoes"), [0, 3])

    def test_stop_words_are_ignored_like_everywhere_else(self) -> None:
        index = index_of("shoes for running", "running shoes")
        self.assertEqual(index.search_phrase("shoes for running"), [0])

    def test_unknown_words_find_nothing(self) -> None:
        self.assertEqual(index_of("red hat").search_phrase("blue hat"), [])


class Challenge2Or(unittest.TestCase):
    def test_union_without_duplicates(self) -> None:
        index = index_of("red hat", "blue hat", "red shoes", "green scarf")
        self.assertEqual(index.search_any("red blue"), [0, 1, 2])
        self.assertEqual(index.search_any("hat shoes"), [0, 1, 2])

    def test_nothing_matches(self) -> None:
        self.assertEqual(index_of("red hat").search_any("purple"), [])


if __name__ == "__main__":
    unittest.main()
