"""Resolve the edition's footnotes: which instrument, which section, what it did, from when.

Writes data/notes.jsonl, one event per footnote clause:
  {"art", "note", "kind": ins|subs|omit|renum|struck|other, "act": 42 | "AO" | "<other instrument>",
   "sec": "18", "date": "1977-01-03", "old": "words replaced", "text": the footnote}
"""
import json, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from fetch import ordinal

ACT = re.compile(r"the\s+Constitution\s+\(\s*([A-Za-z -]+?)\s+Amendment\s*\)\s*Act,?\s*(\d{4})", re.I)
OTHER = re.compile(r"(?:by|vide)\s+(?:the\s+)?([A-Z][A-Za-z ,'()&-]+?(?:Act|Order)(?:\s*No\.? ?[IVX\d]+)?,?\s*(?:\d{4})?(?:\s*\(\d+ of \d{4}\))?(?:\s*\(C\. ?O\. ?\d+\))?)")
DATE = re.compile(r"w\.\s?r?\.?\s?e\.\s?f\.?\s*(\d{1,2})-(\d{1,2})-(\d{4})")


def classify(t):
    l = t.lower()
    if "struck down" in l or "unconstitutional" in l or "declared" in l and "void" in l:
        return "struck"
    if re.search(r"re-?numbered|re-?lettered", l):
        return "renum"
    if re.search(r"\bomitted\b|\brep(ealed)?\b\.? by", l) and not l.startswith(("ins", "subs")):
        return "omit"
    if re.match(r"subs", l) or " subs. by" in l:
        return "subs"
    if re.match(r"ins|added", l) or re.search(r"\bins\. by|\badded by", l):
        return "ins"
    return "other"


def main():
    recs = [json.loads(l) for l in open(ROOT / "data" / "today.jsonl", encoding="utf8")]
    allnotes = {}
    for r in recs:
        for k, v in r.get("notes", {}).items():
            allnotes.setdefault(k, (v, []))[1].append(r["id"])
    out, last, page = [], None, None
    unresolved = []
    for k in sorted(allnotes, key=lambda s: (int(s.split(":")[0]), s.split(":")[1].zfill(3))):
        t, arts = allnotes[k]
        pg = int(k.split(":")[0])
        if pg != page:
            page = pg
        hits = [(m.start(), ordinal(m[1]), "A") for m in ACT.finditer(t)]
        if not hits:
            m = OTHER.search(t)
            if m:
                hits = [(m.start(), m[1].strip(), "O")]
            elif re.search(r"ibid|by s\.", t) and last:
                hits = [(0, last, "I")]
        if not hits:
            hits = [(0, None, "?")]; unresolved.append((k, t[:120]))
        pieces = [t] if len(hits) == 1 else [t[(0 if i == 0 else hits[i][0] - 30):(hits[i + 1][0] - 30 if i + 1 < len(hits) else None)] for i in range(len(hits))]
        for (pos, act, how), piece in zip(hits, pieces):
            sec = re.search(r"\bss?\.\s*(\d+[A-Z]?(?:\s?\([\w]+\))*(?:\s*(?:and|&)\s*(?:Sch|\d+)\.?)?)", piece)
            d = DATE.search(piece) or DATE.search(t)
            old = re.search(r"for\s+(?:the (?:words|figures|word)[a-z ,]*)?\"(.+?)\"\s*\(?w?", piece) or re.search(r"words?(?: and [a-z]+)*\s+\"(.+?)\"\s+(?:shall be )?omitted", piece)
            for a in arts:
                out.append({"art": a, "note": k, "kind": classify(piece), "act": act, "sec": re.sub(r"\s", "", sec[1]) if sec else "",
                            "date": f"{d[3]}-{int(d[2]):02d}-{int(d[1]):02d}" if d else None, "old": old[1].strip() if old else None, "text": t})
        last = hits[-1][1]
    with open(ROOT / "data" / "notes.jsonl", "w", encoding="utf8", newline="\n") as f:
        for r in out:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    from collections import Counter
    print(len(allnotes), "notes", len(out), "events", Counter(r["kind"] for r in out))
    c = Counter(r["act"] for r in out if isinstance(r["act"], int))
    print("Amendment Acts seen:", len(c), "; not seen:", [n for n in range(1, 107) if n not in c])
    print("top:", c.most_common(8))
    print("no date:", sum(r["date"] is None for r in out))
    for u in unresolved:
        print("  ?", u[0], u[1].encode("ascii", "replace").decode())


if __name__ == "__main__":
    main()
