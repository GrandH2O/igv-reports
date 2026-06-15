"""Shared table and VCF info-field utilities.

Separated from utils.py to avoid circular imports (utils imports vcf/feature
which may need these helpers).
"""

ANN_EXPANDED_HEADERS = ['GENE', 'EFFECTS', 'IMPACT', 'TRANSCRIPT', 'GENE_ID', 'PROTEIN ALTERATION', 'DNA ALTERATION']


def expand_info_headers(info_fields, headers):
    """Expand info field names into headers, replacing 'ANN' with its sub-fields."""
    if info_fields is not None:
        for h in info_fields:
            if h == 'ANN':
                headers.extend(ANN_EXPANDED_HEADERS)
            else:
                headers.append(h)


def build_table_rows(headers, json_array):
    """Build row arrays from a list of dicts, using headers as keys."""
    rows = []
    for obj in json_array:
        r = []
        for h in headers:
            if h in obj:
                r.append(obj[h])
            else:
                r.append("")
        rows.append(r)
    return rows


def normalize_json(headers, json_array):
    """Convert a list of dicts into {headers, rows} table format."""
    return {
        "headers": headers,
        "rows": build_table_rows(headers, json_array)
    }


def parse_info_string(info_str):
    """Parse a VCF INFO field string into a dict of key=value pairs."""
    fields = info_str.split(';')
    info_dict = {}
    for f in fields:
        kv = f.split('=')
        if len(kv) == 2:
            info_dict[kv[0]] = kv[1]
    return info_dict
