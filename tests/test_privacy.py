import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path

from dirtgen.cli import main


class TestPrivacy(unittest.TestCase):
    def test_imported_data_redacts_report_and_preview_by_default(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / 'input.csv'
            manifest = Path(tmp) / 'manifest.json'
            value = 'PRIVATE-CUSTOMER-12345'
            source.write_text(f'note\n{value}\n', encoding='utf-8')
            for extra, redacted in (([], True), (['--include-values'], False)):
                with self.subTest(redacted=redacted):
                    stdout = StringIO()
                    with redirect_stdout(stdout), redirect_stderr(StringIO()):
                        code = main(['--in', str(source), '--only', 'whitespace', '--rate', '1',
                                     '--seed', '42', '--manifest', str(manifest), '--preview', *extra])
                    self.assertEqual(code, 0)
                    report = manifest.read_text(encoding='utf-8')
                    data = json.loads(report)
                    self.assertTrue(data['mutations'])
                    self.assertEqual(data['values_redacted'], redacted)
                    self.assertEqual(value in report, not redacted)
                    self.assertEqual(value in stdout.getvalue(), not redacted)

    def test_redaction_does_not_change_dataset(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / 'input.csv'
            source.write_text('note\nPRIVATE-CUSTOMER-12345\n', encoding='utf-8')
            outputs = []
            for flag in ('--redact-values', '--include-values'):
                out = Path(tmp) / (flag + '.csv')
                with redirect_stdout(StringIO()), redirect_stderr(StringIO()):
                    self.assertEqual(main(['--in', str(source), '--only', 'whitespace', '--rate', '1',
                                           '--seed', '42', '-o', str(out), flag]), 0)
                outputs.append(out.read_bytes())
            self.assertEqual(outputs[0], outputs[1])

    def test_preset_report_can_be_explicitly_redacted(self):
        with tempfile.TemporaryDirectory() as tmp:
            manifest = Path(tmp) / 'report.json'
            with redirect_stdout(StringIO()), redirect_stderr(StringIO()):
                code = main(['--rows', '10', '--seed', '42', '--redact-values', '--preview',
                             '--manifest', str(manifest)])
            self.assertEqual(code, 0)
            data = json.loads(manifest.read_text(encoding='utf-8'))
            self.assertTrue(data['values_redacted'])
            self.assertTrue(data['mutations'])
            self.assertTrue(all(m['original'] == m['mutated'] == '[REDACTED]' for m in data['mutations']))
