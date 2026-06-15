import unittest
from igv_reports.chr_alias import get_chromosome_alias


class ChrAliasTest(unittest.TestCase):

    def test_mt_to_chrm(self):
        self.assertEqual("chrM", get_chromosome_alias("MT"))

    def test_chrm_to_mt(self):
        self.assertEqual("MT", get_chromosome_alias("chrM"))

    def test_strip_chr_prefix(self):
        self.assertEqual("1", get_chromosome_alias("chr1"))
        self.assertEqual("22", get_chromosome_alias("chr22"))
        self.assertEqual("X", get_chromosome_alias("chrX"))

    def test_add_chr_prefix(self):
        self.assertEqual("chr1", get_chromosome_alias("1"))
        self.assertEqual("chr22", get_chromosome_alias("22"))
        self.assertEqual("chrX", get_chromosome_alias("X"))


if __name__ == '__main__':
    unittest.main()
