"""Word alignment for long texts: unique n-grams as anchors, difflib in the gaps."""
import re
from bisect import bisect_left
from difflib import SequenceMatcher


def key(t):
    """What two witnesses must share to count as the same word."""
    return re.sub(r"[^a-z0-9()]", "", t.lower())


def anchors(a, b, n):
    def uniq(x):
        seen = {}
        for i in range(len(x) - n + 1):
            g = tuple(x[i:i + n])
            seen[g] = -1 if g in seen else i
        return seen
    ua, ub = uniq(a), uniq(b)
    pairs = sorted((i, ub[g]) for g, i in ua.items() if i >= 0 and ub.get(g, -1) >= 0)
    tails, back, idx = [], [None] * len(pairs), []
    for k, (_, j) in enumerate(pairs):              # longest increasing run
        p = bisect_left(tails, j)
        if p == len(tails):
            tails.append(j); idx.append(k)
        else:
            tails[p] = j; idx[p] = k
        back[k] = idx[p - 1] if p else None
    out, k = [], idx[-1] if idx else None
    while k is not None:
        out.append(pairs[k]); k = back[k]
    return out[::-1]


def align(a, b, n=4):
    """Return m with m[i] = j when word i of a matches word j of b, else None."""
    ka, kb = [key(x) for x in a], [key(x) for x in b]
    m = [None] * len(a)
    prev = (0, 0)
    anc = anchors(ka, kb, n) + [(len(a), len(b))]
    for i, j in anc:
        if i < prev[0] or j < prev[1]:
            continue
        x, y = ka[prev[0]:i], kb[prev[1]:j]
        if x and y and len(x) * len(y) < 4_000_000:
            for bl in SequenceMatcher(None, x, y, autojunk=False).get_matching_blocks():
                for d in range(bl.size):
                    m[prev[0] + bl.a + d] = prev[1] + bl.b + d
        if i < len(a):
            for d in range(n):
                if ka[i + d] == kb[j + d]:
                    m[i + d] = j + d
            prev = (i + n, j + n)
    # drop any crossing introduced by overlapping anchors
    hi = -1
    for i, j in enumerate(m):
        if j is not None:
            if j <= hi:
                m[i] = None
            else:
                hi = j
    return m
