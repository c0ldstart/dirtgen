import csv
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from dirtgen import CorruptionResult
from dirtgen.cli import main
from dirtgen.io import render_delimited, render_jsonl, write_manifest


class TestManifestFormats(unittest.TestCase):
    def test_cli_manifest_matches_exported_format(self):
        with tempfile.TemporaryDirectory() as tmp:
            clean = Path(tmp) / "clean.csv"
            clean.write_text("name\nAlice\n", encoding="utf-8")
            for suffix, fmt, expected in [
                ("csv", "auto", "csv"),
                ("tsv", "auto", "tsv"),
                ("ndjson", "auto", "jsonl"),
                ("csv", "jsonl", "jsonl"),
            ]:
                with self.subTest(suffix=suffix, fmt=fmt):
                    output = Path(tmp) / f"dirty.{suffix}"
                    manifest = Path(tmp) / "manifest.json"
                    with patch("sys.stdout", io.StringIO()):
                        code = main(["--in", str(clean), "--chaos", "4",
                                     "--only", "encoding", "--rate", "0",
                                     "--seed", "42", "--format", fmt,
                                     "-o", str(output), "--manifest", str(manifest)])
                    self.assertEqual(code, 0)
                    data = json.loads(manifest.read_text(encoding="utf-8"))
                    payload = output.read_bytes()
                    self.assertEqual(data["output_format"], expected)
                    self.assertEqual(data["file_flags"]["utf8_bom"], payload.startswith(b"\xef\xbb\xbf"))
                    self.assertEqual(data["file_flags"]["mixed_line_endings"], b"\r\n" in payload and b"\n" in payload.replace(b"\r\n", b""))

    def test_header_only_export_has_no_mixed_line_endings(self):
        result = CorruptionResult(["name"], [], [], mixed_line_endings=True)
        with tempfile.TemporaryDirectory() as tmp:
            manifest = Path(tmp) / "manifest.json"
            write_manifest(result, manifest, fmt="csv")
            flags = json.loads(manifest.read_text(encoding="utf-8"))["file_flags"]
            self.assertFalse(flags["mixed_line_endings"])

    def test_mixed_record_endings_do_not_change_cell_content(self):
        rows = [["one\ntwo\nthree"], ["a\rb"], ["last"]]
        result = CorruptionResult(["name"], rows, rows, mixed_line_endings=True)
        for delimiter in (",", "\t"):
            with self.subTest(delimiter=delimiter):
                payload = render_delimited(result, delimiter)
                parsed = list(csv.reader(io.StringIO(payload, newline=""), delimiter=delimiter))
                self.assertEqual(parsed, [["name"], *rows])

    def test_jsonl_distinguishes_missing_cells_from_empty_values(self):
        rows = [["1"], ["2", ""], ["3", "Alice", "extra"]]
        result = CorruptionResult(["id", "name"], rows, rows)
        records = [json.loads(line) for line in render_jsonl(result).splitlines()]
        self.assertNotIn("name", records[0])
        self.assertEqual(records[1]["name"], "")
        self.assertEqual(records[2]["_extra_1"], "extra")

    def test_jsonl_extra_cells_do_not_overwrite_named_columns(self):
        rows = [["real", "extra"]]
        result = CorruptionResult(["_extra_1"], rows, rows)
        self.assertEqual(json.loads(render_jsonl(result)), {"_extra_1": "real", "_extra_2": "extra"})
