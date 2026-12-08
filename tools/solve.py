"""Derive an article's history from the edition's own footnotes, working backwards.

Every bracket in the print says which Act put its words there, and often what
they replaced. Undoing the brackets from the newest to the oldest should give
back the 1949 text. A history is kept only if tools/replay.py then turns 1949
into today exactly. What cannot be derived is listed in data/worklist.json for
a reader, with every Act whose operative words name the article.
"""
import json, re, sys
from difflib import SequenceMatcher
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from fetch import ordinal
from notes import DATE
from replay import BODY, Bad, Book, core, differences, H

# a bracket opened in one article and closed in a later one covers those between
BLOCKS = [("124A", "124C", 99, "3", "2015-04-13"), ("239AA", "239AB", 69, "2", "1992-02-01"), ("243A", "243O", 73, "2", "1993-04-24"),
          ("243P", "243ZG", 74, "2", "1993-06-01"), ("243ZH", "243ZT", 97, "4", "2012-02-15"), ("300A", "300A", 44, "34", "1979-06-20"),
          ("323A", "323B", 42, "46", "1977-01-03"), ("350A", "350B", 7, "21", "1956-11-01"), ("371D", "371E", 32, "3", "1974-07-01")]
GONE = re.compile(r"(?:Omitted|Rep\.|Repealed) by (?:the Constitution \((.+?) Amendment\)\s?Act,? ?(\d{4})|s\. \d+, ibid)", re.I)


def mentions(acts):
    m = {}
    num = r"(\d{1,3}(?:[- ]?[A-Z]{1,2}(?![a-z]))?)"
    for a in acts:
        w = a["words"]
        k = w.find("enacted by Parliament")
        w = w[k:] if k > 0 else w
        # quoted matter is what the Act inserts, not what it amends
        w = re.sub(r'"\(?\d*[A-Za-z]*[).].{0,6000}?"\s?[.;,]', " ", w)
        for pat in (r"[Ii]n article " + num + r" of the Constitution", r"[Aa]fter article " + num + r" of the Constitution", r"[Ff]or article " + num + r" of the Constitution",
                    r"[Tt]o article " + num + r" of the Constitution", r"Article " + num + r" of the Constitution", r"(?:Amendment|Substitution|Insertion|Omission)\s+of (?:new )?articles? " + num):
            for x in re.finditer(pat, w):
                m.setdefault(re.sub(r"[- ]", "", x[1]), set()).add(a["n"])
    return m


class Unknown(Exception):
    pass


def solve(B, a, events):
    r = B.today[a]
    words = r["words"]
    tgt = B.target(a)
    m = BODY.match(words)
    if tgt is None:
        g = GONE.search(words)
        d = DATE.search(words)
        if a == "238":
            g, d = True, ("", "1", "11", "1956")
        if not g or not d or B.adopted.get(a) is None:
            raise Unknown("inserted and later omitted: its words are only in the Acts")
        act = 7 if g is True else ordinal(g[1])
        sec = re.search(r"ss?\.\s*(\d+(?: and Sch)?)", words)
        return [{"act": act, "sec": sec[1] if sec else "29 and Sch", "date": f"{d[3]}-{int(d[2]):02d}-{int(d[1]):02d}", "new": None}]
    if a == "PREAMBLE":
        off = 0
    elif not m:
        raise Unknown("no heading")
    else:
        off = m.end()
    base = B.adopted.get(a)
    nodes = []
    for d, i, j, pg in r["spans"]:
        e = [x for x in events if x["note"] == f"{pg}:{d}" and x["kind"] in ("ins", "subs", "omit", "renum")]
        if not d:
            continue
        if len(e) != 1:
            raise Unknown(f"note {pg}:{d} gives {len(e)} events")
        nodes.append((max(i, off), max(j, off), e[0], i < off))
    for d, i, pg in r["gaps"]:
        e = [x for x in events if x["note"] == f"{pg}:{d}" and x["kind"] in ("ins", "subs", "omit", "renum")]
        if not e and any(x["note"] == f"{pg}:{d}" for x in events):
            continue                       # a "See ..." note, not an amendment
        if len(e) != 1 or e[0]["kind"] != "omit":
            raise Unknown(f"gap {pg}:{d}")
        nodes.append((max(i, off), max(i, off), e[0], False))
    block = next((b for b in BLOCKS if a in between(B, b)), None)
    if base is None and block and not any(n[3] and n[2]["kind"] in ("ins", "subs") for n in nodes):
        act, sec = block[2], block[3]
        date = block[4]
        nodes.append((off, len(words), {"kind": "ins", "act": act, "sec": sec, "date": date, "old": None}, True))
    for n in nodes:
        if not n[2]["date"] or n[2]["act"] is None:
            raise Unknown("undated event")
    nodes.sort(key=lambda n: (n[0], -n[1]))
    whole = [n for n in nodes if n[3] and n[1] - n[0] > 0.9 * (len(words) - off) and n[2]["kind"] in ("ins", "subs")]

    def text(i, j, t, skip=None):
        """words[i:j] as they stood at the end of day t (t exclusive of `skip`)."""
        out, p = "", i
        for n in nodes:
            x, y, e, _ = n
            if x < p or y > j or (x, y) == (i, j) and n is skip or n is skip and x >= i:
                continue
            if (e["date"], order(e)) > t:
                if e["kind"] == "ins":
                    rep = ""
                elif e["old"] is not None and not re.search(r"^(cl|sub-cl|art|certain|the proviso)", e["old"]):
                    rep = e["old"]
                else:
                    raise Unknown(f"old words not given: {e['text'][:80]}")
                out += words[p:x] + " " + rep + " "
                p = y
        return out + words[p:j]

    edits = []
    for n in nodes:
        x, y, e, head = n
        t = (e["date"], order(e))
        ed = {"act": e["act"], "sec": e["sec"], "date": e["date"]}
        if n in whole:
            ed["new"] = squeeze(text(off, len(words), t, n))
            if base is None:
                ed["old"] = None
            else:
                ed["old"] = ""; ed["whole"] = True
            edits.append(ed); continue
        new = squeeze(text(x, y, t, n)) if y > x else ""
        before = squeeze(text(off, x, t, n)) if x > off else ""
        inner = [p for p in nodes if p is not n and p[0] <= x and p[1] >= y and (p[2]["date"], order(p[2])) < t]
        if e["kind"] == "ins":
            old = ""
        elif e["old"] is not None and not re.search(r"^(cl|sub-cl|art|certain|the proviso)", e["old"]):
            old = e["old"]
        elif base is not None and not inner and not whole:
            old = region(base, words, off, nodes, x, y)
        else:
            raise Unknown("old words not given")
        ed.update(old=old, new=new, after=tail(before) if before else "^")
        edits.append(ed)
    return edits


def region(base, words, off, nodes, x, y):
    """The 1949 words standing where today's words[x:y] stand, read off the unchanged text around them."""
    b, left, right = core(base), core(words[off:x]), core(words[y:])
    L, R = left[-24:], right[:24]
    i = b.find(L) if L else 0
    if L and (i < 0 or b.count(L) != 1):
        raise Unknown("cannot place left edge")
    i = i + len(L) if L else 0
    j = b.find(R, i) if R else len(b)
    if j < 0:
        raise Unknown("cannot place right edge")
    # back to spaced text
    pos, k, out = 0, 0, ""
    for ch in base:
        if core(ch):
            k += 1
            if i < k <= j:
                out += ch
        elif i < k < j or (k == i and out):
            out += ch
    return out.strip()


def between(B, b):
    ids = [k for k in B.today if k[0] not in "SA"]
    return ids[ids.index(b[0]):ids.index(b[1]) + 1]


order = lambda e: e["act"] if isinstance(e["act"], int) else 500
squeeze = lambda s: re.sub(r"\s+([;:,.)])", r"\1", re.sub(r"\s+", " ", s)).strip()


def tail(s, n=60):
    w = s.split()
    out = []
    while w and len(" ".join(out)) < n:
        out.insert(0, w.pop())
    return " ".join(out)


def main():
    B = Book()
    B.allnotes = [json.loads(l) for l in open(ROOT / "data" / "notes.jsonl", encoding="utf8")]
    ment = mentions(B.acts.values())
    H.mkdir(exist_ok=True)
    done, todo, why = 0, [], {}
    for a in B.today:
        if a[0] in "SA":
            continue
        ev = [e for e in B.allnotes if e["art"] == a]
        named = {e["act"] for e in ev if isinstance(e["act"], int) and e["kind"] in ("ins", "subs", "omit", "renum")}
        block = next((b for b in BLOCKS if a in between(B, b)), None) if a != "PREAMBLE" else None
        hidden = ment.get(a, set()) - named - ({block[2]} if block else set())
        f = H / f"{a}.json"
        if f.exists() and json.load(open(f, encoding="utf8")).get("by") != "footnotes":
            done += 1; continue
        f.unlink(missing_ok=True)
        base_same = not differences(B.run(a)[1][-1][1], B.target(a), 1)
        if base_same and not hidden:
            done += 1; continue
        reason = ""
        try:
            if base_same:
                raise Unknown("text is as adopted, but an Act names it")
            ed = solve(B, a, ev)
            json.dump({"art": a, "by": "footnotes", "edits": ed}, open(f, "w", encoding="utf8", newline="\n"), ensure_ascii=False, indent=1)
            _, steps = B.run(a)
            d = differences(steps[-1][1], B.target(a), 2)
            if d:
                raise Unknown(f"replay differs: {d[0]}")
            if hidden:
                raise Unknown("footnotes reproduce the text, but another Act names it")
            done += 1
            continue
        except (Unknown, Bad, StopIteration) as x:
            reason = str(x)
            if f.exists() and not reason.startswith("footnotes reproduce"):
                f.unlink()
        todo.append({"art": a, "named": sorted(named), "hidden": sorted(hidden), "why": reason})
    json.dump(todo, open(ROOT / "data" / "worklist.json", "w", encoding="utf8", newline="\n"), indent=0)
    print("settled", done, "; for a reader", len(todo))
    for t in todo:
        print(f"  {t['art']:6} named {t['named']} hidden {t['hidden']}  {t['why'][:130]}".encode("ascii", "replace").decode())


if __name__ == "__main__":
    main()
