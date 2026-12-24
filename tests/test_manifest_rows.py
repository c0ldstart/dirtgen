import unittest

from dirtgen import corrupt_rows


class TestManifestRows(unittest.TestCase):
    def test_cell_records_point_to_output_rows_after_insertions(self):
        headers = ["name"]
        rows = [[f"person-{i}"] for i in range(100)]
        result = corrupt_rows(headers, rows, chaos=3, seed=42,
                              only=["whitespace", "structural"], rate=1.0)
        self.assertGreater(len(result.rows), len(rows))
        records = [m for m in result.mutations if m.corruptor == "whitespace"]
        self.assertTrue(records)
        for mutation in records:
            self.assertEqual(result.rows[mutation.row_index][0], mutation.mutated)

    def test_empty_rows_can_be_structurally_processed(self):
        result = corrupt_rows(["name"], [[] for _ in range(100)],
                              chaos=3, seed=42, only=["structural"])
        self.assertGreaterEqual(len(result.rows), 100)
