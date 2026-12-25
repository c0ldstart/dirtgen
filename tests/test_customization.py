import json
import tempfile
import unittest
from contextlib import redirect_stdout, redirect_stderr
from io import StringIO
from pathlib import Path
from dirtgen.cli import main
from dirtgen.engine import corrupt_rows
from dirtgen.custom import generate_schema


class TestCustomization(unittest.TestCase):
    def test_automatic_types_are_seeded_and_keep_sample_lists(self):
        from datetime import date
        schema = {'id': {'type': 'id'}, 'name': {'type': 'name'},
                  'email': {'type': 'email'}, 'date': {'type': 'date'},
                  'number': {'type': 'integer', 'min': 5, 'max': 9},
                  'price': {'type': 'decimal'}, 'active': {'type': 'boolean'},
                  'category': ['A', 'B']}
        headers, rows = generate_schema(schema, 25, 42)
        self.assertEqual((headers, rows), generate_schema(schema, 25, 42))
        self.assertNotEqual(rows, generate_schema(schema, 25, 43)[1])
        self.assertEqual(len({r[0] for r in rows}), 25)
        for row in rows:
            self.assertTrue(row[1])
            self.assertTrue(row[2].endswith('@example.com'))
            date.fromisoformat(row[3])
            self.assertTrue(5 <= int(row[4]) <= 9)
            self.assertRegex(row[5], r'^\d+\.\d{2}$')
            self.assertIn(row[6], ['true', 'false'])
            self.assertIn(row[7], ['A', 'B'])

    def test_invalid_type_and_options_raise(self):
        for spec in ({'type': 'unknown'}, {'type': 'integer', 'min': 9, 'max': 2},
                     {'type': 'date', 'max': 5}, {'type': 'integer', 'min': True},
                     {'type': 'name', 'typo': 1}, {'type': []}):
            with self.subTest(spec=spec), self.assertRaises(ValueError):
                generate_schema({'field': spec}, 0, 42)

    def test_profile_selects_columns_and_is_reproducible(self):
        rows = [['001', 'Alice']] * 30
        profile = {'name': {'rate': 1.0, 'only': ['whitespace']}}
        a = corrupt_rows(['id', 'name'], rows, seed=42, columns=profile)
        b = corrupt_rows(['id', 'name'], rows, seed=42, columns=profile)
        self.assertEqual(a.rows, b.rows)
        self.assertTrue(a.mutations)
        self.assertTrue(all(row[0] == '001' for row in a.rows))
        self.assertTrue(all(m.column == 'name' for m in a.mutations))
        self.assertEqual(a.build_manifest()['column_rules'], profile)

    def test_invalid_profile_fails(self):
        for columns in ({'missing': {'rate': 1}}, {'id': {'rate': 2}},
                        {'id': {'only': ['structural']}}, {'id': {'wrong': 1}}):
            with self.subTest(columns=columns), self.assertRaises(ValueError):
                corrupt_rows(['id'], [['1']], columns=columns)

    def test_profile_overrides_global_rules_and_blocks_structural_changes(self):
        rows = [['001', 'Alice']] * 50
        profile = {'name': {'rate': 1, 'only': ['whitespace']}}
        result = corrupt_rows(['id', 'name'], rows, chaos=5, seed=1,
                              only=['numbers', 'structural'], rate=0, columns=profile)
        self.assertEqual(len(result.rows), 50)
        self.assertTrue(result.mutations)
        self.assertEqual(result.enabled_corruptors, ['whitespace'])
        self.assertFalse(result.add_bom)
        self.assertFalse(result.mixed_line_endings)
        self.assertTrue(all(m.column == 'name' and m.corruptor == 'whitespace' for m in result.mutations))

    def test_custom_schema_and_profile_cli(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            schema = root / 'schema.json'
            profile = root / 'profile.json'
            output = root / 'out.jsonl'
            manifest = root / 'manifest.json'
            schema.write_text(json.dumps({'columns': {'id': ['001'], 'name': ['Alice']}}), encoding='utf-8')
            profile.write_text(json.dumps({'columns': {'name': {'rate': 1, 'only': ['whitespace']}}}), encoding='utf-8')
            with redirect_stdout(StringIO()), redirect_stderr(StringIO()):
                code = main(['--schema', str(schema), '--profile', str(profile), '--rows', '10', '--seed', '42', '-o', str(output), '--manifest', str(manifest)])
            self.assertEqual(code, 0)
            records = [json.loads(line) for line in output.read_text(encoding='utf-8').splitlines()]
            self.assertEqual(len(records), 10)
            self.assertTrue(all(r['id'] == '001' for r in records))
            self.assertIn('name', json.loads(manifest.read_text(encoding='utf-8'))['column_rules'])

    def test_automatic_schema_from_cli(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            schema = root / 'schema.json'
            output = root / 'output.jsonl'
            schema.write_text(json.dumps({'columns': {'id': {'type': 'id'}, 'name': {'type': 'name'}}}), encoding='utf-8')
            with redirect_stdout(StringIO()), redirect_stderr(StringIO()):
                code = main(['--schema', str(schema), '--rows', '3', '--seed', '5', '--only', 'whitespace', '--rate', '0', '-o', str(output)])
            self.assertEqual(code, 0)
            records = [json.loads(line) for line in output.read_text(encoding='utf-8').splitlines()]
            self.assertEqual([r['id'] for r in records], ['1', '2', '3'])
            self.assertTrue(all(r['name'] for r in records))

    def test_schema_cannot_be_overwritten(self):
        with tempfile.TemporaryDirectory() as tmp:
            schema = Path(tmp) / 'schema.json'
            original = '{"columns": {"id": ["1"]}}'
            schema.write_text(original, encoding='utf-8')
            with redirect_stdout(StringIO()), redirect_stderr(StringIO()):
                code = main(['--schema', str(schema), '-o', str(schema)])
            self.assertEqual(code, 2)
            self.assertEqual(schema.read_text(encoding='utf-8'), original)
