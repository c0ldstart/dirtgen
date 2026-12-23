"""End-to-end CLI tests."""

from __future__ import annotations

import json
import tempfile
import unittest
from io import StringIO
from pathlib import Path
from unittest.mock import patch

from dirtgen.cli import main


class TestCLI(unittest.TestCase):
    def test_list_command(self) -> None:
        buf = StringIO()
        with patch("sys.stdout", buf):
            code = main(["--list"])
        self.assertEqual(code, 0)
        out = buf.getvalue()
        self.assertIn("customers", out)
        self.assertIn("invoices", out)
        self.assertIn("unicode", out)

    def test_generate_csv_and_manifest(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out_csv = Path(tmp) / "dirty.csv"
            manifest = Path(tmp) / "manifest.json"
            buf = StringIO()
            with patch("sys.stdout", buf):
                code = main([
                    "--preset", "customers",
                    "--rows", "40",
                    "--chaos", "4",
                    "--seed", "42",
                    "-o", str(out_csv),
                    "--manifest", str(manifest),
                ])
            self.assertEqual(code, 0)
            self.assertTrue(out_csv.exists())
            self.assertTrue(manifest.exists())

            data = json.loads(manifest.read_text(encoding="utf-8"))
            self.assertEqual(data["seed"], 42)
            self.assertEqual(data["chaos_level"], 4)
            self.assertGreater(data["total_mutations"], 0)

    def test_corrupt_existing_input_file(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            clean = Path(tmp) / "clean.csv"
            cursed = Path(tmp) / "cursed.jsonl"
            clean.write_text("id,name,joined\n001,Priya Nair,2026-04-09\n002,Rohan Iyer,2026-05-01\n", encoding="utf-8")

            buf = StringIO()
            with patch("sys.stdout", buf):
                code = main([
                    "--in", str(clean),
                    "--chaos", "3",
                    "--seed", "7",
                    "--rate", "1.0",
                    "-o", str(cursed),
                ])
            self.assertEqual(code, 0)
            lines = cursed.read_text(encoding="utf-8").strip().splitlines()
            self.assertGreaterEqual(len(lines), 2)
            first_obj = json.loads(lines[0])
            self.assertIn("id", first_obj)

    def test_preview_mode(self) -> None:
        buf = StringIO()
        with patch("sys.stdout", buf):
            code = main(["--preset", "ecommerce", "--rows", "10", "--chaos", "5", "--seed", "1", "--preview"])
        self.assertEqual(code, 0)
        self.assertIn("dirtgen preview", buf.getvalue())


if __name__ == "__main__":
    unittest.main()
