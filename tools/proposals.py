"""What private members' bills actually propose, for the articles they name most often.

A bill's title says only "insertion of new article 21B"; the bill itself says what 21B would be. For the 14 articles that
private members' bills name most often, each bill's introduced text (sansad.in) was read and summarised in one line,
from its Statement of Objects and Reasons where there is one. The summaries were written once and saved; this script only
puts them together, so it runs without the network.

Cache layout (LEANVIDHAN_CACHE/../pmb):
  pdf/<year>_<billNumber>.pdf   the bill as introduced
  txt/<year>_<billNumber>.txt   its text (PyMuPDF); empty when the PDF is a scan
  summaries.json                {"bills": {"<year>/<no>": {"what", "q", "ideas": {article: idea}}}, "targets": {article: summary}}
  targets.json                  written by `list`: the bills to fetch

  python tools/proposals.py list      # which bills name the targets (writes pmb/targets.json)
  python tools/proposals.py extract   # PDF -> text (needs PyMuPDF)
  python tools/proposals.py           # writes data/proposals.json

Writes data/proposals.json
"""
import json, os, re, sys
from collections import Counter, defaultdict
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
CACHE = Path(os.environ.get("LEANVIDHAN_CACHE", ROOT.parent / "leanvidhan-cache" / "src"))
PMB = CACHE.parent / "pmb"
NUM = r"\d{1,3}\s?-?[A-Z]{0,2}(?![a-z0-9])"          # as in attempts.py
TOP = 14
MADE = "2026-12-09"
SOURCE = ("Bills as introduced, sansad.in (Lok Sabha and Rajya Sabha bill texts); one-line summaries written from each "
          "bill's text, mostly its Statement of Objects and Reasons")


def records():
    """Private members' bills to amend the Constitution, parsed as attempts.py parses them."""
    V = json.load(open(ROOT / "build" / "versions.json", encoding="utf8"))
    R = json.load(open(CACHE / "bills" / "constitution_bills.json", encoding="utf8"))
    out, seen = [], set()
    for r in R:
        t = re.sub(r"\s+", " ", r["billName"]).strip()
        if re.search(r"Scheduled (Castes|Tribes)\)|Application to|Removal of Diff", t) or not re.search(r"amendment|\bamdt", t, re.I):
            continue
        if (r["billNumber"], r["billYear"], t) in seen or r["billType"] == "Government":
            continue
        seen.add((r["billNumber"], r["billYear"], t))
        arts = set()
        for m in re.finditer(rf"articles?\s+((?:{NUM})(?:(?:, ?| and |, etc| to |and){NUM})*)", t, re.I):
            arts |= {re.sub(r"[\s-]", "", x) for x in re.findall(NUM, m[1])}
        s = r.get("status") or ""
        fate = "law" if s == "Assented" else "passed" if s == "Passed" else "negatived" if s == "Negatived" else "withdrawn" if s in ("Withdrawn", "Removed") else "pending" if s == "Pending" else "lapsed" if s == "Lapsed" else "unknown"
        no = r["billNumber"].strip()                  # Rajya Sabha numbers come padded with spaces
        out.append({"key": f"{r['billYear']}/{no}", "y": r["billYear"], "no": no, "house": r["billIntroducedInHouse"],
                    "url": r["billIntroducedFile"], "f": fate, "arts": sorted(arts, key=lambda a: (int(re.match(r"\d+", a)[0]), a)), "t": t})
    return out


def targets():
    """The most-named articles in private members' bills, counted from data/attempts.json as the site counts them."""
    B = json.load(open(ROOT / "data" / "attempts.json", encoding="utf8"))["bills"]
    c = Counter(x for b in B if not b["g"] for x in set(b["a"] + b["n"]))
    return [a for a, _ in c.most_common(TOP)], c


def stem(key):
    return key.replace("/", "_")


def text(key):
    p = PMB / "txt" / (stem(key) + ".txt")
    return p.read_text(encoding="utf8") if p.exists() else None


def readable(t):
    return t is not None and len(re.sub(r"\s", "", t)) > 200


def cmd_list():
    T, c = targets()
    rows = [dict(r, targets=[a for a in r["arts"] if a in T]) for r in records()]
    rows = [r for r in rows if r["targets"]]
    keys = Counter(r["key"] for r in rows)
    clash = [k for k in keys if keys[k] > 1]
    if clash:
        print("same year/number for different bills:", clash)
    json.dump(rows, open(PMB / "targets.json", "w", encoding="utf8"), ensure_ascii=False, indent=1)
    print(len(rows), "bills;", sum(bool(r["url"]) for r in rows), "with a file;", {a: c[a] for a in T})
    print("next after the cut:", c.most_common(TOP + 4)[TOP:])


def cmd_extract():
    import pymupdf as fitz
    (PMB / "txt").mkdir(exist_ok=True)
    for p in sorted((PMB / "pdf").glob("*.pdf")):
        with fitz.open(p) as d:
            t = "\n".join(page.get_text() for page in d)
        (PMB / "txt" / (p.stem + ".txt")).write_text(t, encoding="utf8")


def build():
    T, _ = targets()
    S = json.load(open(PMB / "summaries.json", encoding="utf8"))
    rows = [r for r in records() if any(a in T for a in r["arts"])]
    by = defaultdict(list)
    for r in rows:
        for a in r["arts"]:
            if a in T:
                by[a].append(r)
    out = {"source": SOURCE, "made": MADE, "targets": {}, "bills": {}}
    def ok(r):                                       # readable, and the file is this bill
        s = S["bills"].get(r["key"], {})
        return readable(text(r["key"])) and "wrong" not in s

    for a in T:
        rs = by[a]
        read = [r for r in rs if ok(r)]
        ideas = Counter(S["bills"][r["key"]]["ideas"][a] for r in read if a in S["bills"].get(r["key"], {}).get("ideas", {}))
        eg = []
        for i, _ in ideas.most_common(3):            # for each of the commonest ideas, the newest bill with a quotation, preferring bills about this article alone
            r = max((r for r in read if S["bills"][r["key"]]["ideas"].get(a) == i and S["bills"][r["key"]].get("q")),
                    key=lambda r: (sum(x in T for x in r["arts"]) == 1, len(S["bills"][r["key"]]["q"].split()) > 5, r["y"]), default=None)
            if r:
                s = S["bills"][r["key"]]
                eg.append({"y": r["y"], "what": s["what"], "q": s["q"], "f": r["f"]})
        out["targets"][a] = {"n": len(rs), "read": len(read), "sum": S["targets"].get(a, ""),
                             "ideas": [[i, k] for i, k in ideas.most_common()], "eg": eg}
    for r in rows:
        s = S["bills"].get(r["key"], {})
        if "wrong" in s:
            out["bills"][r["key"]] = "the file on sansad.in is a different bill"
        elif r["url"] and not readable(text(r["key"])):
            out["bills"][r["key"]] = "text not readable"
        elif "what" in s:
            out["bills"][r["key"]] = s["what"]
    json.dump(out, open(ROOT / "data" / "proposals.json", "w", encoding="utf8", newline="\n"), ensure_ascii=False, separators=(",", ":"))
    print({a: (out["targets"][a]["n"], out["targets"][a]["read"]) for a in T}, len(out["bills"]), "bill lines")


if __name__ == "__main__":
    {"list": cmd_list, "extract": cmd_extract}.get(sys.argv[1] if len(sys.argv) > 1 else "", build)()
