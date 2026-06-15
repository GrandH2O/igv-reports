

class ChrAliasMixin:
    """Mixin providing chromosome alias lookup via self.aliastable."""

    def get_chrname(self, c):
        if c in self.aliastable:
            return self.aliastable[c]
        else:
            return c


def build_aliastable(chrs):

    chralias = {}

    for c in chrs:

        if c.startswith("chr"):
            if c == 'chrM':
                chralias['MT'] = 'chrM'
            else :
                alias = c[3:]
                chralias[alias] = c
        else:
            if c == 'MT':
                chralias['chrM'] = 'MT'
            else:
                alias = f'chr{c}'
                chralias[alias] = c

    return chralias


def get_alias(c):
    if c.startswith("chr"):
        if c == 'chrM':
            return 'chrM'
        else :
            return c[3:]
    else:
        if c == 'MT':
            return 'MT'
        else:
            return f'chr{c}'


def fetch_with_alias_fallback(fetch_fn, chr, start, end, aliastable, filename=None):
    """Try fetch_fn(chr, start, end); on ValueError retry with chr alias.

    Updates aliastable on success/failure. Returns result or [].
    """
    if chr is None:
        return []

    try:
        return fetch_fn(chr, start, end)
    except ValueError:
        try:
            alias = get_alias(chr)
            value = fetch_fn(alias, start, end)
            aliastable[chr] = alias
            return value
        except ValueError:
            aliastable[chr] = None
            fname = filename or 'unknown'
            print(f'WARNING: No data with sequence name {chr} found in file {fname}')
            return []