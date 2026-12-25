import os
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path

from dirtgen.cli import main


class TestFileSafety(unittest.TestCase):
    def run_cli(self, args):
        errors = StringIO()
        with redirect_stderr(errors), redirect_stdout(StringIO()):
            code = main(args)
        return code, errors.getvalue()

    def test_rejects_input_as_output_or_manifest(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "clean.csv"
            original = b"id,name\n1,Alice\n"
            source.write_bytes(original)
            for option in ("-o", "--manifest"):
                with self.subTest(option=option):
                    code, errors = self.run_cli(["--in", str(source), option, str(source)])
                    self.assertEqual(code, 2)
                    self.assertIn("same file", errors)
                    self.assertEqual(source.read_bytes(), original)

    def test_rejects_output_and_manifest_at_equivalent_paths(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "dirty.csv"
            sub = Path(tmp) / "sub"
            sub.mkdir()
            alias = sub / ".." / "dirty.csv"
            for preview in ([], ["--preview"]):
                with self.subTest(preview=preview):
                    code, errors = self.run_cli(["--rows", "2", "-o", str(output),
                                                 "--manifest", str(alias), *preview])
                    self.assertEqual(code, 2)
                    self.assertIn("same file", errors)
                    self.assertFalse(output.exists())

    def test_rejects_hard_link_to_input(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "clean.csv"
            destination = Path(tmp) / "alias.csv"
            original = b"id,name\n1,Alice\n"
            source.write_bytes(original)
            try:
                os.link(source, destination)
            except PermissionError:
                self.skipTest("Hard links are not permitted in this environment")
            code, errors = self.run_cli(["--in", str(source), "-o", str(destination)])
            self.assertEqual(code, 2)
            self.assertIn("same file", errors)
            self.assertEqual(source.read_bytes(), original)

    def test_output_write_error_returns_clean_error_without_manifest(self):
        with tempfile.TemporaryDirectory() as tmp:
            manifest = Path(tmp) / "manifest.json"
            code, errors = self.run_cli(["--rows", "2", "-o", tmp,
                                         "--manifest", str(manifest)])
            self.assertEqual(code, 2)
            self.assertIn("dirtgen: error:", errors)
            self.assertFalse(manifest.exists())

    def test_manifest_write_error_returns_clean_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            for preview in ([], ["--preview"]):
                with self.subTest(preview=preview):
                    code, errors = self.run_cli(["--rows", "2", "--manifest", tmp, *preview])
                    self.assertEqual(code, 2)
                    self.assertIn("dirtgen: error:", errors)
