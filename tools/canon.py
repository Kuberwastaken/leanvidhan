"""One spelling for characters that differ only typographically between sources."""
TABLE = {"\u2018": "'", "\u2019": "'", "\u201c": '"', "\u201d": '"', "\u2013": "-", "\u2014": "-", "\u2212": "-", "\u2015": "-",
         "\u00a0": " ", "\u2009": " ", "\ufb01": "fi", "\ufb02": "fl", "\u00ad": "", "\u2026": "..."}


def canon_chars(s):
    return "".join(TABLE.get(c, c) for c in s)
