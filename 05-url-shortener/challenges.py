"""Challenges for chapter 05. Run with:  python challenges.py

These tests fail until you build the features they describe. Edit url_shortener.py.
Hints are in the README's "Challenges" section.

Challenge 1 - Custom aliases.
    Give URLShortener.shorten an optional `alias` argument. If given, use it as the code.
    Reject aliases that aren't 3 to 30 base62 characters, and aliases already taken, with
    ValueError. Generated codes must never collide with an alias.

Challenge 2 - Scrambled sequential codes.
    Add ScrambledCodes(length): a code strategy that still uses a counter (so it never
    collides) but doesn't LOOK sequential. Map counter n to (n * MULTIPLIER) % 62**length,
    with MULTIPLIER coprime to 62**length, then base62-encode and pad to `length` with "0".
    Add unscramble(code) -> n to reverse it. Neighbouring codes must look unrelated.
    (This hides order from casual guessing; it is not encryption.)
"""

from __future__ import annotations

import unittest

import url_shortener as us


class Challenge1Aliases(unittest.TestCase):
    def setUp(self) -> None:
        self.shortener = us.URLShortener(us.SequentialCodes())

    def test_an_alias_becomes_the_code(self) -> None:
        self.assertEqual(self.shortener.shorten("https://e.com/x", alias="launch"), "launch")
        self.assertEqual(self.shortener.resolve("launch"), "https://e.com/x")

    def test_taken_and_invalid_aliases_raise(self) -> None:
        self.shortener.shorten("https://e.com/x", alias="launch")
        for alias in ("launch", "ab", "has space", "x" * 31, "emoji-no"):
            with self.subTest(alias=alias):
                with self.assertRaises(ValueError):
                    self.shortener.shorten("https://e.com/y", alias=alias)

    def test_generated_codes_skip_taken_aliases(self) -> None:
        self.shortener.shorten("https://e.com/a", alias="abc")
        codes = {self.shortener.shorten(f"https://e.com/{n}") for n in range(100)}
        self.assertNotIn("abc", codes)


class Challenge2Scrambled(unittest.TestCase):
    def setUp(self) -> None:
        self.codes = us.ScrambledCodes(length=7)
        self.made = [self.codes.next_code({}) for _ in range(1000)]

    def test_codes_are_unique_and_fixed_length(self) -> None:
        self.assertEqual(len(set(self.made)), 1000)
        self.assertTrue(all(len(code) == 7 for code in self.made))

    def test_codes_are_reversible(self) -> None:
        self.assertEqual([self.codes.unscramble(c) for c in self.made[:50]], list(range(1, 51)))

    def test_neighbours_do_not_look_sequential(self) -> None:
        shared = sum(a[:4] == b[:4] for a, b in zip(self.made, self.made[1:]))
        self.assertLess(shared, 50)  # sequential codes would share their prefix almost always


if __name__ == "__main__":
    unittest.main()
