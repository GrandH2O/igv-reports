import unittest
import pathlib
import tempfile
import gzip
from igv_reports.stream import getstream


class GetStreamTest(unittest.TestCase):

    def test_local_plain_file(self):
        path = str((pathlib.Path(__file__).parent / "data/minigenome/variants.bed").resolve())
        f = getstream(path)
        content = f.read()
        f.close()
        self.assertIsNotNone(content)
        self.assertTrue(len(content) > 0)

    def test_local_gz_file(self):
        path = str((pathlib.Path(__file__).parent / "data/minigenome/variants.vcf.gz").resolve())
        f = getstream(path)
        content = f.read()
        f.close()
        self.assertIsNotNone(content)
        self.assertTrue(len(content) > 0)

    def test_local_file_returns_readable_stream(self):
        path = str((pathlib.Path(__file__).parent / "data/minigenome/variants.bed").resolve())
        f = getstream(path)
        lines = f.readlines()
        f.close()
        self.assertTrue(len(lines) > 0)


if __name__ == '__main__':
    unittest.main()
