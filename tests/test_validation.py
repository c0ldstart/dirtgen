import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path
from dirtgen import corrupt_rows, generate
from dirtgen.cli import main
from dirtgen.io import read_table, render_jsonl
from dirtgen.models import CorruptionResult


class TestValidation(unittest.TestCase):
    def test_cli_reports_invalid_arguments(self):
        for args in (['--rate', 'nan'], ['--rate', '2'], ['--only', ''], ['--rows', '-1']):
            errors = StringIO()
            with self.subTest(args=args), redirect_stderr(errors), redirect_stdout(StringIO()):
                self.assertEqual(main(args), 2)
                self.assertIn('dirtgen: error:', errors.getvalue())

    def test_invalid_rates_raise_for_both_apis(self):
        for rate in (-0.1, 1.1, float('nan'), float('inf')):
            for run in (lambda: corrupt_rows(['a'], [['x']], rate=rate),
                        lambda: generate(rows=1, rate=rate)):
                with self.subTest(rate=rate), self.assertRaisesRegex(ValueError, 'rate'):
                    run()

    def test_negative_rows_rejected(self):
        with self.assertRaisesRegex(ValueError, 'rows'):
            generate(rows=-1)

    def test_explicit_empty_corruptors_rejected(self):
        for only in ([], [' ', '']):
            with self.subTest(only=only), self.assertRaisesRegex(ValueError, 'corruptor'):
                corrupt_rows(['a'], [['x']], only=only)

    def test_jsonl_errors_include_line_number(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'in.jsonl'
            for bad in ('{bad}', '[1,2]'):
                path.write_text('{"id": 1}\n' + bad + '\n', encoding='utf-8')
                with self.subTest(bad=bad), self.assertRaisesRegex(ValueError, 'line 2'):
                    read_table(path)

    def test_duplicate_headers_rejected_before_jsonl_loss(self):
        result = CorruptionResult(['id', 'id'], [['a', 'b']], [['a', 'b']])
        with self.assertRaisesRegex(ValueError, 'duplicate'):
            render_jsonl(result)

    def test_unsupported_and_empty_input(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'in.xlsx'
            path.write_text('x', encoding='utf-8')
            with self.assertRaisesRegex(ValueError, 'format'):
                read_table(path)
            path = Path(tmp) / 'empty.csv'
            path.write_text('', encoding='utf-8')
            with self.assertRaisesRegex(ValueError, 'empty'):
                read_table(path)
