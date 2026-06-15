import unittest
import pathlib
from igv_reports.twobit import TwoBitReader


class TwoBitCoverageTest(unittest.TestCase):

    def _twobit_path(self):
        return str((pathlib.Path(__file__).parent / "data/twobit/foo.2bit").resolve())

    def test_slice_with_dict_region(self):
        reader = TwoBitReader(self._twobit_path())
        data = reader.slice({
            "chr": "chr1",
            "start": 6,
            "end": 100
        })
        self.assertIsNotNone(data)
        self.assertTrue(len(data) > 0)

    def test_slice_with_string_region(self):
        reader = TwoBitReader(self._twobit_path())
        data = reader.slice("chr1:43-100")
        self.assertIsNotNone(data)

    def test_slice_with_none_start(self):
        reader = TwoBitReader(self._twobit_path())
        data = reader.slice({
            "chr": "chr1",
            "start": None,
            "end": 50
        })
        self.assertIsNotNone(data)

    def test_get_reference_length(self):
        reader = TwoBitReader(self._twobit_path())
        length = reader.get_reference_length("chr1")
        self.assertIsNotNone(length)
        self.assertGreater(length, 0)

    def test_slice_alias_fallback(self):
        """Test that chr alias is tried when initial chr name fails."""
        reader = TwoBitReader(self._twobit_path())
        # The file uses "chr1", querying without prefix should trigger alias fallback
        data = reader.slice({
            "chr": "1",
            "start": 6,
            "end": 100
        })
        self.assertIsNotNone(data)

    def test_get_reference_length_alias_fallback(self):
        """Test that chr alias is tried for reference length."""
        reader = TwoBitReader(self._twobit_path())
        length = reader.get_reference_length("1")
        self.assertIsNotNone(length)
        self.assertGreater(length, 0)


if __name__ == '__main__':
    unittest.main()
