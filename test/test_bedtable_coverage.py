import unittest
import json
import pathlib
from igv_reports.bedtable import BedTable, BedpeTable, JunctionBedTable, normalize_json


class BedTableTest(unittest.TestCase):

    def _bed_path(self):
        return str((pathlib.Path(__file__).parent / "data/minigenome/variants.bed").resolve())

    def test_constructor(self):
        table = BedTable(self._bed_path())
        self.assertIsNotNone(table.features)
        self.assertTrue(len(table.features) > 0)

    def test_to_json(self):
        table = BedTable(self._bed_path())
        result = table.to_JSON()
        parsed = json.loads(result)
        self.assertIn("headers", parsed)
        self.assertIn("rows", parsed)
        self.assertIn("unique_id", parsed["headers"])
        self.assertIn("Chrom", parsed["headers"])
        self.assertIn("Start", parsed["headers"])
        self.assertIn("End", parsed["headers"])

    def test_rows_have_correct_columns(self):
        table = BedTable(self._bed_path())
        result = json.loads(table.to_JSON())
        for row in result["rows"]:
            # unique_id, Chrom, Start, End, (possibly Name)
            self.assertTrue(len(row) >= 4)

    def test_unique_ids_sequential(self):
        table = BedTable(self._bed_path())
        result = json.loads(table.to_JSON())
        ids = [row[0] for row in result["rows"]]
        self.assertEqual(ids, list(range(len(ids))))

    def test_start_is_one_based(self):
        table = BedTable(self._bed_path())
        result = json.loads(table.to_JSON())
        for row in result["rows"]:
            # Start (index 2) should be >= 1 (1-based)
            self.assertGreaterEqual(row[2], 1)


class BedpeTableTest(unittest.TestCase):

    def _bedpe_path(self):
        return str((pathlib.Path(__file__).parent / "data/variants.bedpe").resolve())

    def test_constructor(self):
        table = BedpeTable(self._bedpe_path())
        self.assertIsNotNone(table.features)
        self.assertTrue(len(table.features) > 0)

    def test_to_json(self):
        table = BedpeTable(self._bedpe_path())
        result = table.to_JSON()
        parsed = json.loads(result)
        self.assertIn("headers", parsed)
        self.assertIn("rows", parsed)
        self.assertIn("Chrom_A", parsed["headers"])
        self.assertIn("Start_A", parsed["headers"])
        self.assertIn("End_A", parsed["headers"])
        self.assertIn("Chrom_B", parsed["headers"])
        self.assertIn("Start_B", parsed["headers"])
        self.assertIn("End_B", parsed["headers"])

    def test_rows_have_correct_columns(self):
        table = BedpeTable(self._bedpe_path())
        result = json.loads(table.to_JSON())
        for row in result["rows"]:
            # unique_id, Chrom_A, Start_A, End_A, Chrom_B, Start_B, End_B, Name
            self.assertTrue(len(row) >= 7)


class JunctionBedTableTest(unittest.TestCase):

    def _junction_bed_path(self):
        return str((pathlib.Path(__file__).parent / "data/junctions/Introns.38.bed").resolve())

    def test_constructor(self):
        table = JunctionBedTable(self._junction_bed_path())
        self.assertIsNotNone(table.features)

    def test_to_json(self):
        table = JunctionBedTable(self._junction_bed_path())
        result = table.to_JSON()
        parsed = json.loads(result)
        self.assertIn("headers", parsed)
        self.assertIn("rows", parsed)
        self.assertIn("id_to_session", parsed)

    def test_with_info_columns(self):
        table = JunctionBedTable(self._junction_bed_path(), info_columns=["gene", "strand"])
        result = table.to_JSON()
        parsed = json.loads(result)
        self.assertIn("headers", parsed)
        self.assertIn("rows", parsed)


class NormalizeJsonTest(unittest.TestCase):

    def test_basic_normalization(self):
        json_array = [
            {"unique_id": 1, "CHROM": "chr1", "POSITION": 100, "REF": "A", "ALT": "T", "ID": "rs1"},
            {"unique_id": 2, "CHROM": "chr2", "POSITION": 200, "REF": "G", "ALT": "C", "ID": "rs2"},
        ]
        result = normalize_json(None, json_array)
        self.assertIn("headers", result)
        self.assertIn("rows", result)
        self.assertEqual(len(result["rows"]), 2)

    def test_with_info_fields(self):
        json_array = [
            {"unique_id": 1, "CHROM": "chr1", "POSITION": 100, "REF": "A", "ALT": "T", "ID": "rs1", "DP": "30"},
        ]
        result = normalize_json(["DP"], json_array)
        self.assertIn("DP", result["headers"])

    def test_ann_field_expansion(self):
        json_array = [
            {"unique_id": 1, "CHROM": "chr1", "POSITION": 100, "REF": "A", "ALT": "T", "ID": "rs1"},
        ]
        result = normalize_json(["ANN"], json_array)
        self.assertIn("GENE", result["headers"])
        self.assertIn("EFFECTS", result["headers"])
        self.assertIn("IMPACT", result["headers"])
        self.assertIn("TRANSCRIPT", result["headers"])

    def test_missing_field_returns_empty_string(self):
        json_array = [
            {"unique_id": 1, "CHROM": "chr1"},
        ]
        result = normalize_json(None, json_array)
        # Missing fields should be empty string
        row = result["rows"][0]
        self.assertIn("", row)


if __name__ == '__main__':
    unittest.main()
