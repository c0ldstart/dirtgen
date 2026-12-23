"""Determinism and reproducibility tests."""

from __future__ import annotations

import unittest

from dirtgen import generate
from dirtgen.io import render_delimited, render_jsonl


class TestDeterminism(unittest.TestCase):
    def test_same_seed_produces_byte_identical_csv(self) -> None:
        a = generate("customers", rows=80, chaos=4, seed=42)
        b = generate("customers", rows=80, chaos=4, seed=42)
        self.assertEqual(render_delimited(a), render_delimited(b))
        self.assertEqual(a.build_manifest(), b.build_manifest())

    def test_same_seed_produces_byte_identical_jsonl(self) -> None:
        a = generate("invoices", rows=60, chaos=5, seed=99)
        b = generate("invoices", rows=60, chaos=5, seed=99)
        self.assertEqual(render_jsonl(a), render_jsonl(b))

    def test_different_seeds_diverge(self) -> None:
        a = generate("ecommerce", rows=50, chaos=3, seed=1)
        b = generate("ecommerce", rows=50, chaos=3, seed=2)
        self.assertNotEqual(render_delimited(a), render_delimited(b))


if __name__ == "__main__":
    unittest.main()
