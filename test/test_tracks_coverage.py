import unittest
from igv_reports.tracks import get_track_json_dict, get_name, get_track_type, is_format_supported


class GetNameTest(unittest.TestCase):

    def test_filename_with_path_and_ext(self):
        self.assertEqual("file", get_name("/path/to/file.bam"))

    def test_filename_no_path_with_ext(self):
        self.assertEqual("file", get_name("file.bam"))

    def test_filename_with_backslash_path(self):
        self.assertEqual("file", get_name("C:\\path\\to\\file.bam"))

    def test_filename_no_path_no_ext(self):
        self.assertEqual("file", get_name("file"))

    def test_filename_with_path_no_ext(self):
        # When path has "/" but no ".", returns single character after last /
        result = get_name("/path/to/file")
        self.assertEqual("f", result)

    def test_url_with_ext(self):
        self.assertEqual("reads", get_name("https://example.com/data/reads.bam"))


class GetTrackTypeTest(unittest.TestCase):

    def test_alignment_formats(self):
        self.assertEqual("alignment", get_track_type("bam"))
        self.assertEqual("alignment", get_track_type("cram"))

    def test_annotation_formats(self):
        self.assertEqual("annotation", get_track_type("bed"))
        self.assertEqual("annotation", get_track_type("gff3"))
        self.assertEqual("annotation", get_track_type("gff"))
        self.assertEqual("annotation", get_track_type("gtf"))
        self.assertEqual("annotation", get_track_type("refgene"))

    def test_variant_formats(self):
        self.assertEqual("variant", get_track_type("vcf"))
        self.assertEqual("variant", get_track_type("bcf"))

    def test_wig_formats(self):
        self.assertEqual("wig", get_track_type("wig"))
        self.assertEqual("wig", get_track_type("bedgraph"))

    def test_mut_format(self):
        self.assertEqual("mut", get_track_type("maf"))

    def test_unknown_format(self):
        self.assertIsNone(get_track_type("xyz"))


class IsFormatSupportedTest(unittest.TestCase):

    def test_supported(self):
        self.assertTrue(is_format_supported("bam"))
        self.assertTrue(is_format_supported("vcf"))
        self.assertTrue(is_format_supported("bed"))

    def test_unsupported(self):
        self.assertFalse(is_format_supported("xyz"))
        self.assertFalse(is_format_supported("fasta"))


class GetTrackJsonDictTest(unittest.TestCase):

    def test_bam_track(self):
        result = get_track_json_dict("/path/to/reads.bam")
        self.assertEqual(result["type"], "alignment")
        self.assertEqual(result["format"], "bam")
        self.assertEqual(result["height"], 500)
        self.assertEqual(result["name"], "reads")
        self.assertEqual(result["url"], "/path/to/reads.bam")
        self.assertIn("filter", result)
        self.assertFalse(result["filter"]["duplicate"])
        self.assertFalse(result["filter"]["vendorFailed"])

    def test_cram_track(self):
        result = get_track_json_dict("/path/to/reads.cram")
        self.assertEqual(result["type"], "alignment")
        self.assertEqual(result["format"], "cram")
        self.assertIn("filter", result)

    def test_vcf_track(self):
        result = get_track_json_dict("/path/to/variants.vcf")
        self.assertEqual(result["type"], "variant")
        self.assertEqual(result["format"], "vcf")
        self.assertNotIn("height", result)
        self.assertNotIn("filter", result)

    def test_bed_track(self):
        result = get_track_json_dict("/path/to/regions.bed")
        self.assertEqual(result["type"], "annotation")
        self.assertEqual(result["format"], "bed")

    def test_maf_track(self):
        result = get_track_json_dict("/path/to/mutations.maf")
        self.assertEqual(result["type"], "mut")
        self.assertEqual(result["height"], 50)
        self.assertEqual(result["color"], "rgb(0,0,150)")


if __name__ == '__main__':
    unittest.main()
