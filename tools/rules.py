"""Check the rules read from each article (docs/reading-rules.md).

  python tools/rules.py --text 85      the article as numbered lines
  python tools/rules.py 85 86          check these
  python tools/rules.py                check everything, print totals
"""
import json, re, sys
from collections import Counter
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from replay import CORE, core

KINDS = "duty ban power right immunity definition creation qualification limit procedure effect override goal saving".split()
DOUBTS = "contradiction overlap circular impossible gap double-definition undefined-term stale misaligned grammar wrong-word".split()
ACTORS = [a.strip() for a in re.search(r"## Actors\n\n(.*?)\n\n", (ROOT / "docs" / "reading-rules.md").read_text("utf8"), re.S)[1].replace("\n", " ")
          .replace("(SC, ST, OBC, language)", "").replace("  ", " ").split(",")]
ACTORS = [re.sub(r"\s+", " ", a).strip() for a in ACTORS if a.strip()]
DIR = ROOT / "data" / "rules"


def today():
    return {a: v["today"] for a, v in json.load(open(ROOT / "build" / "versions.json", encoding="utf8")).items() if v["today"]}


def find(text, q):
    """Where the quotation starts and ends in the article, by letters and digits."""
    pos = [i for i, c in enumerate(text) if c.isascii() and CORE.match(c.lower())]
    k = core(text).find(core(q))
    return None if k < 0 or not core(q) else (pos[k], pos[k + len(core(q)) - 1] + 1)


def lines(t):
    """(start, end) of each line with words in it. A bare number or letter left by an omitted clause does not count."""
    out, p = [], 0
    for l in t.split("\n"):
        if re.search(r"[a-z]{3}", re.sub(r"\([0-9a-zA-Z]+\)", "", l)):
            out.append((p, p + len(l)))
        p += len(l) + 1
    return out


def check(a, T):
    f = DIR / f"{a}.json"
    if not f.exists():
        return ["no file"], None
    bad = []
    try:
        d = json.load(open(f, encoding="utf8"))
    except ValueError as e:
        return [f"not JSON: {e}"], None
    t, starts = T[a], []
    for i, r in enumerate(d["rules"]):
        w = f"rule {i}"
        if r.get("k") not in KINDS:
            bad.append(f"{w}: kind {r.get('k')!r}")
        for key in ("who", "to"):
            if key in r and r[key] not in ACTORS:
                bad.append(f"{w}: {key} {r[key]!r} is not an actor on the list")
        if "who" not in r and r.get("k") not in ("definition", "effect", "creation", "override", "saving", "limit", "procedure", "goal"):
            bad.append(f"{w}: needs `who`")
        if not r.get("what") or len(r["what"].split()) > 22:
            bad.append(f"{w}: `what` missing or too long")
        if "num" in r and not (isinstance(r["num"], list) and len(r["num"]) == 2 and isinstance(r["num"][0], (int, float))):
            bad.append(f"{w}: num must be [number, unit]")
        p = find(t, r.get("q", ""))
        if not p:
            bad.append(f"{w}: quotation not in the article: {r.get('q', '')[:70]!r}")
        else:
            starts.append(p[0])
    for x, y in lines(t):
        if not any(x <= s < y for s in starts):
            bad.append(f"no rule starts in the line {t[x:y][:80]!r}")
    for i, u in enumerate(d.get("doubts", [])):
        if u.get("kind") not in DOUBTS:
            bad.append(f"doubt {i}: kind {u.get('kind')!r}")
        if not find(t, u.get("q", "")):
            bad.append(f"doubt {i}: quotation not in the article")
        o = u.get("other")
        if o and (o.get("art") not in T or not find(T[o["art"]], o.get("q", ""))):
            bad.append(f"doubt {i}: the other quotation is not in article {o.get('art')}")
    return bad, d


def main(argv):
    T = today()
    P = lambda s: print(s.encode("ascii", "replace").decode())
    if argv[:1] == ["--text"]:
        for a in argv[1:]:
            P(f"=== {a}")
            for i, l in enumerate(T[a].split("\n")):
                if l.strip():
                    P(f"{i:>3} {l}")
        return 0
    todo = argv or list(T)
    n, fails, kinds, who, doubts = 0, 0, Counter(), Counter(), Counter()
    for a in todo:
        bad, d = check(a, T)
        if bad:
            fails += 1
            if argv:
                P(f"{a}: " + "\n     ".join(bad[:12]))
            continue
        if argv:
            P(f"{a}: ok, {len(d['rules'])} rules, {len(d.get('doubts', []))} doubts")
        n += len(d["rules"])
        kinds.update(r["k"] for r in d["rules"])
        who.update(r.get("who", "-") for r in d["rules"])
        doubts.update(u["kind"] for u in d.get("doubts", []))
    P(f"{len(todo) - fails} of {len(todo)} articles ok; {n} rules")
    if not argv:
        P(f"{dict(kinds.most_common())}\n{dict(who.most_common(12))}\ndoubts {dict(doubts)}")
    return fails > 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
