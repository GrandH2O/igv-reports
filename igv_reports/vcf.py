import pysam
from igv_reports.featureTree import FeatureTree
from igv_reports.chralias import build_aliastable, get_alias, ChrAliasMixin, fetch_with_alias_fallback
from igv_reports.table_utils import parse_info_string


class VcfReader(ChrAliasMixin):

    def __init__(self, path):

        self.file = pysam.VariantFile(path)
        self.feature_tree = None

        if self.file.index is None:
            records = self.file.fetch()
            nodes = list(map(lambda rec: TreeNode(rec.contig, rec.pos - 1, rec.stop, rec), records))
            self.feature_tree = FeatureTree(nodes)
            chrs = self.feature_tree.getchrs()
            self.aliastable = build_aliastable(chrs)

        else:
            # Build chr alias table from Contig lines in file header.  These are optional, but are usually there
            chrs = get_contigs(str(self.file.header))
            self.aliastable = build_aliastable(chrs)

    def slice(self, region=None, region2=None):

        vcf = self.file

        header = vcf.header
        fileString = str(header)

        # Remove lines starting with '##Contig' or '##Alt'.  igv.js does not use these.
        fileString = '\n'.join(
            line for line in fileString.splitlines()
            if not line.startswith(('##Contig', '##Alt'))
        )

        if region == None:
            records = vcf.fetch()
        else:
            records = self.fetch(self.get_chrname(region['chr']), region['start'], region['end'])

            # Check for optional second region
            if region2 is not None:
                records2 = self.fetch(self.get_chrname(region2['chr']), region2['start'], region2['end'])
                for rec in records2:
                    records.append(rec)

        for rec in records:
            fileString += (str(rec))

        return fileString

    def fetch(self, chr, start, end):

        if chr is None:
            return []

        vcf = self.file
        if vcf.index is not None:
            def _fetch(c, s, e):
                return list(vcf.fetch(c, s, e))
            return fetch_with_alias_fallback(_fetch, chr, start, end, self.aliastable, vcf.filename)

        else:
            nodes = self.feature_tree.query(chr, start, end)
            return list(filter(lambda rec: rec.stop >= start and rec.start <= end, map(lambda node: node.data.record, nodes)))

class TreeNode:

    def __init__(self, chr, start, end, record):
        self.chr = chr
        self.start = start
        self.end = end
        self.record = record


def parse_info(record):
    info_str = str(record).split('\t')[7]
    return parse_info_string(info_str)


def get_contigs(data):
    contigs = []
    lines = data.split('\n')
    for line in lines:
        if line.startswith('##contig'):
            idx1 = line.find("ID=")
            if idx1 > 0:
                idx2 = line.find(",")
                contigs.append(line[idx1 + 3:idx2])

    return contigs
