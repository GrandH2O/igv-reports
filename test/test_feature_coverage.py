import unittest
import pathlib
from igv_reports.feature import (
    infer_format, parse, parse_bed, parse_gff, parse_bedpe,
    parse_refgene, parse_bedgraph, Feature, FeatureReader, get_featurereader
)
import io


class InferFormatTest(unittest.TestCase):

    def test_bam(self):
        self.assertEqual("bam", infer_format("reads.bam"))

    def test_cram(self):
        self.assertEqual("cram", infer_format("reads.cram"))

    def test_vcf(self):
        self.assertEqual("vcf", infer_format("variants.vcf"))

    def test_vcf_gz(self):
        self.assertEqual("vcf", infer_format("variants.vcf.gz"))

    def test_bed(self):
        self.assertEqual("bed", infer_format("regions.bed"))

    def test_bedpe(self):
        self.assertEqual("bedpe", infer_format("sv.bedpe"))

    def test_gff(self):
        self.assertEqual("gff", infer_format("genes.gff"))
        self.assertEqual("gff", infer_format("genes.gff3"))

    def test_gtf(self):
        self.assertEqual("gtf", infer_format("genes.gtf"))

    def test_wig(self):
        self.assertEqual("wig", infer_format("signal.wig"))

    def test_bedgraph(self):
        self.assertEqual("bedgraph", infer_format("signal.bedgraph"))

    def test_maf(self):
        self.assertEqual("maf", infer_format("mutations.maf"))

    def test_mut(self):
        self.assertEqual("mut", infer_format("mutations.mut"))

    def test_refgene_by_name(self):
        self.assertEqual("refgene", infer_format("refGene.txt"))

    def test_refseq_by_name(self):
        self.assertEqual("refgene", infer_format("refSeq.txt"))

    def test_unknown_ext(self):
        self.assertEqual("xyz", infer_format("data.xyz"))

    def test_no_extension(self):
        self.assertIsNone(infer_format("datafile"))

    def test_case_insensitive(self):
        self.assertEqual("bam", infer_format("READS.BAM"))
        self.assertEqual("vcf", infer_format("VARIANTS.VCF.GZ"))

    def test_gz_stripping(self):
        self.assertEqual("bed", infer_format("regions.bed.gz"))
        self.assertEqual("gtf", infer_format("genes.gtf.gz"))


class ParseBedTest(unittest.TestCase):

    def test_basic_bed(self):
        data = "chr1\t100\t200\tfeature1\nchr2\t300\t400\tfeature2\n"
        f = io.StringIO(data)
        features = parse_bed(f)
        self.assertEqual(2, len(features))
        self.assertEqual("chr1", features[0].chr)
        self.assertEqual(100, features[0].start)
        self.assertEqual(200, features[0].end)
        self.assertEqual("feature1", features[0].name)

    def test_bed_skip_comments(self):
        data = "#comment\nchr1\t100\t200\tname\n"
        f = io.StringIO(data)
        features = parse_bed(f)
        self.assertEqual(1, len(features))

    def test_bed_skip_track_line(self):
        data = "track name=test\nchr1\t100\t200\n"
        f = io.StringIO(data)
        features = parse_bed(f)
        self.assertEqual(1, len(features))

    def test_bed_skip_browser_line(self):
        data = "browser position chr1:100-200\nchr1\t100\t200\n"
        f = io.StringIO(data)
        features = parse_bed(f)
        self.assertEqual(1, len(features))

    def test_bed_no_name(self):
        data = "chr1\t100\t200\n"
        f = io.StringIO(data)
        features = parse_bed(f)
        self.assertEqual(1, len(features))
        self.assertEqual('', features[0].name)

    def test_bed_skip_negative_start(self):
        data = "chr1\t-1\t200\tname\n"
        f = io.StringIO(data)
        features = parse_bed(f)
        self.assertEqual(0, len(features))

    def test_bed_trackline_stored_in_reader(self):
        class MockReader:
            trackline = None
        reader = MockReader()
        data = "track name=test\nchr1\t100\t200\n"
        f = io.StringIO(data)
        features = parse_bed(f, reader=reader)
        self.assertEqual("track name=test\n", reader.trackline)


class ParseGffTest(unittest.TestCase):

    def test_basic_gff(self):
        data = "chr1\t.\tgene\t100\t200\t.\t+\t.\tID=gene1\n"
        f = io.StringIO(data)
        features = parse_gff(f)
        self.assertEqual(1, len(features))
        self.assertEqual("chr1", features[0].chr)
        self.assertEqual(99, features[0].start)  # GFF is 1-based, converted to 0-based
        self.assertEqual(200, features[0].end)

    def test_gff_skip_header(self):
        data = "##gff-version 3\nchr1\t.\tgene\t100\t200\t.\t+\t.\tID=gene1\n"
        f = io.StringIO(data)
        features = parse_gff(f)
        self.assertEqual(1, len(features))

    def test_gff_header_stored_in_reader(self):
        class MockReader:
            headerLines = []
        reader = MockReader()
        data = "##gff-version 3\nchr1\t.\tgene\t100\t200\t.\t+\t.\tID=gene1\n"
        f = io.StringIO(data)
        features = parse_gff(f, reader=reader)
        self.assertEqual(1, len(reader.headerLines))

    def test_gff_skip_short_lines(self):
        data = "chr1\tgene\n"
        f = io.StringIO(data)
        features = parse_gff(f)
        self.assertEqual(0, len(features))


class ParseBedpeTest(unittest.TestCase):

    def test_basic_bedpe(self):
        data = "chr1\t100\t200\tchr2\t300\t400\tSV1\n"
        f = io.StringIO(data)
        features = parse_bedpe(f)
        self.assertEqual(1, len(features))
        self.assertEqual("chr1", features[0].chr)
        self.assertEqual("chr2", features[0].chr2)
        self.assertEqual("SV1", features[0].name)

    def test_bedpe_no_name(self):
        data = "chr1\t100\t200\tchr2\t300\t400\n"
        f = io.StringIO(data)
        features = parse_bedpe(f)
        self.assertEqual(1, len(features))
        self.assertEqual('', features[0].name)


class ParseBedgraphTest(unittest.TestCase):

    def test_basic_bedgraph(self):
        data = "chr1\t100\t200\t1.5\n"
        f = io.StringIO(data)
        features = parse_bedgraph(f)
        self.assertEqual(1, len(features))
        self.assertEqual("chr1", features[0].chr)
        self.assertEqual(100, features[0].start)
        self.assertEqual(200, features[0].end)


class ParseRefgeneTest(unittest.TestCase):

    def test_parse_refgene_file(self):
        path = str((pathlib.Path(__file__).parent / "data/hg38/refGene.txt").resolve())
        features = parse(path, format='refgene')
        self.assertTrue(len(features) > 0)
        for f in features:
            self.assertIsNotNone(f.chr)
            self.assertIsNotNone(f.start)
            self.assertIsNotNone(f.end)


class FeatureReaderTest(unittest.TestCase):

    def test_feature_reader_no_region(self):
        path = str((pathlib.Path(__file__).parent / "data/minigenome/variants.bed").resolve())
        reader = FeatureReader(path)
        data = reader.slice()
        self.assertIsNotNone(data)
        self.assertTrue(len(data) > 0)

    def test_feature_reader_with_region(self):
        path = str((pathlib.Path(__file__).parent / "data/minigenome/variants.bed").resolve())
        reader = FeatureReader(path)
        region = {"chr": "minigenome", "start": 5000, "end": 6000}
        data = reader.slice(region)
        self.assertIsNotNone(data)


class GetFeatureReaderTest(unittest.TestCase):

    def test_tabix_indexed_file(self):
        path = str((pathlib.Path(__file__).parent / "data/minigenome/annotations.gtf.gz").resolve())
        config = {"url": path}
        reader = get_featurereader(config)
        self.assertIsNotNone(reader)

    def test_non_indexed_file(self):
        path = str((pathlib.Path(__file__).parent / "data/minigenome/variants.bed").resolve())
        config = {"url": path}
        reader = get_featurereader(config)
        self.assertIsInstance(reader, FeatureReader)

    def test_indexed_false(self):
        path = str((pathlib.Path(__file__).parent / "data/minigenome/annotations.gtf.gz").resolve())
        config = {"url": path, "indexed": False}
        reader = get_featurereader(config)
        self.assertIsInstance(reader, FeatureReader)


class FeatureClassTest(unittest.TestCase):

    def test_basic_feature(self):
        f = Feature("chr1", 100, 200, "chr1\t100\t200\n", name="gene1")
        self.assertEqual("chr1", f.chr)
        self.assertEqual(100, f.start)
        self.assertEqual(200, f.end)
        self.assertEqual("gene1", f.name)

    def test_bedpe_feature(self):
        f = Feature("chr1", 100, 200, "text", name="sv", chr2="chr2", start2=300, end2=400)
        self.assertEqual("chr2", f.chr2)
        self.assertEqual(300, f.start2)
        self.assertEqual(400, f.end2)


if __name__ == '__main__':
    unittest.main()
