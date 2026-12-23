"""Unit tests for individual corruptors and engine validation."""

from __future__ import annotations

import unittest

from dirtgen import corrupt_rows
from dirtgen.corruptors import dates, encoding, numbers, unicode, whitespace
from dirtgen.rng import DeterministicRNG


class TestCorruptors(unittest.TestCase):
    def test_whitespace_mutates_and_reports_rule(self) -> None:
        rng = DeterministicRNG(7)
        mutated, rule = whitespace.mutate("Priya Nair", "name", 3, rng)
        self.assertIsNotNone(rule)
        self.assertNotEqual(mutated, "Priya Nair")

    def test_dates_only_touches_iso_dates(self) -> None:
        rng = DeterministicRNG(12)
        unchanged, rule = dates.mutate("not-a-date", "notes", 5, rng)
        self.assertIsNone(rule)
        self.assertEqual(unchanged, "not-a-date")

        mutated, rule = dates.mutate("2026-04-09", "joined", 4, rng)
        self.assertIsNotNone(rule)
        self.assertNotEqual(mutated, "2026-04-09")

    def test_numbers_strips_leading_zeros(self) -> None:
        rng = DeterministicRNG(3)
        mutated, rule = numbers.mutate("00412", "id", 2, rng)
        self.assertEqual(rule, "strip_leading_zeros")
        self.assertEqual(mutated, "412")

    def test_unicode_requires_level_2(self) -> None:
        rng = DeterministicRNG(5)
        unchanged, rule = unicode.mutate("hello", "name", 1, rng)
        self.assertIsNone(rule)
        self.assertEqual(unchanged, "hello")

    def test_encoding_requires_level_3(self) -> None:
        rng = DeterministicRNG(5)
        unchanged, rule = encoding.mutate("Café", "name", 2, rng)
        self.assertIsNone(rule)
        self.assertEqual(unchanged, "Café")

    def test_only_filter_restricts_corruptors(self) -> None:
        headers = ["id", "name", "joined"]
        rows = [["00001", "Aarav Rao", "2026-01-15"]] * 30
        res = corrupt_rows(headers, rows, chaos=4, seed=10, only=["dates"], rate=1.0)
        self.assertTrue(res.mutations)
        self.assertTrue(all(m.corruptor == "dates" for m in res.mutations))

    def test_invalid_chaos_and_corruptor_raise(self) -> None:
        with self.assertRaises(ValueError):
            corrupt_rows(["a"], [["1"]], chaos=9)
        with self.assertRaises(ValueError):
            corrupt_rows(["a"], [["1"]], only=["nonexistent"])


if __name__ == "__main__":
    unittest.main()
