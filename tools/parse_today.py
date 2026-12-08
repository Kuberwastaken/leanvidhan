"""Read the Legislative Department's edition (1 May 2026) into data/today.jsonl.

The print carries two things at once: the text in force, and an apparatus of
square brackets, superscript numbers and footnotes saying which Act put each
word there. This parser separates them without losing either.

Each record is one article or schedule:
  id      "21A", "S7" (Seventh Schedule), "PREAMBLE"
  words   the text in force, flat, editorial brackets and markers removed
  spans   [marker, start, end, page]  the words of each editorial bracket
  gaps    [marker, at, page]          places where words were omitted (***)
  notes   {"page:marker": footnote text}
  breaks  offsets in `words` where the print starts a new paragraph

No word is supplied or corrected here. Anything odd goes to the log on stderr.
"""
import json, os, re, sys
from pathlib import Path
import fitz

ROOT = Path(__file__).resolve().parent.parent
CACHE = Path(os.environ.get("LEANVIDHAN_CACHE", ROOT.parent / "leanvidhan-cache" / "src"))
sys.path.insert(0, str(ROOT / "tools"))
from canon import canon_chars

ORD = "FIRST SECOND THIRD FOURTH FIFTH SIXTH SEVENTH EIGHTH NINTH TENTH ELEVENTH TWELFTH".split()


def lines_of(page):
    """Visual lines, top to bottom: (y, x0, x1, [(text, size, bold, italic)])."""
    raw = []
    for b in page.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            sp = [(s["text"], s["size"], "Bold" in s["font"], "Italic" in s["font"], s["bbox"]) for s in l["spans"] if s["text"]]
            if "".join(s[0] for s in sp).strip():
                raw.append([max(s[4][3] for s in sp if s[0].strip()), l["bbox"][0], l["bbox"][2], sp])
    raw.sort(key=lambda r: (r[0], r[1]))
    out = []
    for r in raw:                       # join fragments sharing a baseline
        if out and abs(out[-1][0] - r[0]) < 3.2:
            out[-1][3] += [(" ",) + r[3][0][1:]] + r[3]
            out[-1][1] = min(out[-1][1], r[1]); out[-1][2] = max(out[-1][2], r[2])
        else:
            out.append(r)
    for r in out:
        r[3].sort(key=lambda s: s[4][0]) if len(r[3]) > 1 else None
    return out


def rule_y(page):
    ys = [d["rect"].y0 for d in page.get_drawings() if d["rect"].width > 150 and d["rect"].height < 2]
    return ys


def split_page(page, pno, log):
    L = lines_of(page)
    txt = lambda l: "".join(s[0] for s in l[3]).strip()
    # running head and page number
    body = []
    for l in L:
        t = txt(l)
        if l[0] < 70 and (re.fullmatch(r"\d*\s*THE CONSTITUTION OF INDIA\s*\d*", t) or re.match(r"\((Part|.*Schedule|Appendix|Contents)", t) or re.fullmatch(r"\d+", t)):
            continue
        if re.fullmatch(r"\d{1,3}", t) and (l[0] > 455 or l[0] < 70):
            continue
        body.append(l)
    # footnotes: from the first small-type line that opens "1." (or a symbol) to the end
    rules = [d["rect"].y0 for d in page.get_drawings() if d["rect"].width > 150 and d["rect"].height < 2]
    cut = len(body)
    for i, l in enumerate(body):
        size = max((s for s in l[3]), key=lambda s: len(s[0].strip()))[1]
        small = sum(len(s[0]) for m in body[i:] for s in m[3] if s[1] <= 8.6)
        total = sum(len(s[0]) for m in body[i:] for s in m[3])
        ruled = any(-2 < l[0] - y < 16 for y in rules)
        if size <= 8.6 and re.match(r"(\d\.|\d (?=Subs|Ins|Omit)|\*+|+)\s*", txt(l)) and small > (0.7 if ruled else 0.92) * total:
            cut = i
            break
    return body[:cut], body[cut:]


def footnotes(ls):
    notes, cur, top = {}, None, None
    for l in ls:
        t = "".join(s[0] for s in l[3]).strip().replace("", "*")
        m = re.match(r"(\d{1,2}(?=\s?\.|\s+(?:Subs|Ins|Omit|The |Added|Art|Cl))|\*+)\s?\.?\s*(.*)", t)
        want = {1, 2, 3} if top is None else {top + 1, top + 2} | ({top} if cur is not None else set())
        if m and (not m[1].isdigit() or int(m[1]) in want and not (int(m[1]) == top and not m[2][:1].isupper())):
            top = int(m[1]) if m[1].isdigit() else top
            cur = m[1]
            notes[cur] = (notes[cur] + " // " if cur in notes else "") + m[2]
        elif cur is not None:
            notes[cur] += " " + t
    return {k: re.sub(r"\s+", " ", v).strip() for k, v in notes.items()}


def main():
    doc = fitz.open(CACHE / "coi2026.pdf")
    first = next(i for i in range(len(doc)) if re.search(r"WE, THE PEOPLE OF INDIA", doc[i].get_text()))
    log = []
    stream = []          # (char, page, kind)  kind: t text, m marker digit
    notes = {}
    prev, was_heading = None, False
    for p in range(first, len(doc)):
        body, foot = split_page(doc[p], p, log)
        for k, v in footnotes(foot).items():
            notes[f"{p}:{k}"] = v
        for i, l in enumerate(body):
            spans = l[3]
            gap = (l[0] - prev[0]) if prev and prev[2] == p else None
            para = True if gap is None else (gap > 12.6 or l[1] > prev[1] + 8)
            t = "".join(s[0] for s in spans).strip()
            vis = [s for s in spans if s[0].strip() and s[1] >= 6.9]
            heading = len(t) < 80 and l[1] > 60 and l[2] < 300 and bool(vis) and t[-1] not in ";:," and not re.match(r"\(|\d*\[?\(", t) and (
                t.isupper() or all(s[3] for s in vis))
            if heading != was_heading or heading and t.startswith(("PART", "CHAPTER")):
                para = True
            elif heading:
                para = t.replace(" ", "") == "PREAMBLE"
            if re.match(r"\W{0,3}\d{0,2}\s*\[?\s*\d{1,3}\s?-?[A-Z]{0,2}\s?\.\s*\S", t) and any(s[2] for s in vis):
                para = True
            if re.match(r"\d{0,2}\s*\[?\s*(\((\d+[A-Z]*|[a-z]{1,2}|[ivx]+)\)\s|Provided |Explanation)", t) and l[1] > 45:
                para = True
            was_heading = heading
            stream.append(("\n" if para else "\r", p, "b"))
            prev = (l[0], l[1], p)
            bold = sum(len(s[0].strip()) for s in spans if s[2])
            for s in spans:
                if s[1] < 6.9 and not re.search(r"[\d*]", s[0]):
                    continue            # stray glyphs of the marker font
                small = s[1] < 6.9 and re.fullmatch(r"\s*[\d*,]+\s*", s[0])
                for ch in s[0]:
                    stream.append((ch, p, "m" if small and ch.isdigit() else ("B" if s[2] else "I" if s[3] else "t")))
    records(stream, notes, doc)


# ---------------------------------------------------------------- articles

M = 0xE000                                   # marker digit d travels as chr(M+d)
HEAD = re.compile(r"\[?(PART [IVX]+[AB]?|CHAPTER [IVX]+|THE (%s) SCHEDULE|\[?(%s) SCHEDULE|APPENDIX I+)" % ("|".join(ORD), "|".join(ORD)))


def paragraphs(stream):
    paras, cur = [], None
    for ch, pg, k in stream:
        if k == "b":
            if ch == "\n" or cur is None:
                cur = {"page": pg, "t": [], "bold": 0, "ital": 0, "n": 0}
                paras.append(cur)
            else:
                cur["t"].append((" ", pg))
            continue
        ch = "*" if ch == "\uf02a" else ch
        ch = chr(M + int(ch)) if k == "m" else canon_chars(ch)
        for c in ch:
            cur["t"].append((c, pg))
        if ch.strip() and k != "m":
            cur["n"] += 1; cur["bold"] += k == "B"; cur["ital"] += k == "I"
    for p in paras:
        # collapse runs of spaces, keeping page per character
        out = []
        for c, pg in p["t"]:
            if c.isspace():
                c = " "
                if not out or out[-1][0] == " ":
                    continue
            out.append((c, pg))
        while out and out[-1][0] == " ":
            out.pop()
        p["t"] = out
        p["s"] = "".join(c for c, _ in out)
    return [p for p in paras if p["s"]]


def plain(s):
    return re.sub("[\ue000-\ue009]", "", s)


def num_key(a):
    m = re.match(r"(\d+)-?([A-Z]*)$", a)
    return (int(m[1]), m[2])


def apparatus(chars, rid, log):
    """Strip editorial brackets, markers and asterisks; return words plus their record."""
    words, spans, gaps, stack = [], [], [], []
    i, n = 0, len(chars)
    page_at = []
    def push(c, pg):
        if c == " " and (not words or words[-1] in " \n"):
            return
        words.append(c); page_at.append(pg)
    while i < n:
        c, pg = chars[i]
        if 0xE000 <= ord(c) <= 0xE009:
            d = ""
            while i < n and 0xE000 <= ord(chars[i][0]) <= 0xE009:
                d += str(ord(chars[i][0]) - M); i += 1
            j = i
            while j < n and chars[j][0] == " ":
                j += 1
            if j < n and chars[j][0] == "[":
                stack.append((d, len(words), pg)); i = j + 1
            elif j < n and chars[j][0] == "*":
                while j < n and chars[j][0] in "* ":
                    j += 1
                gaps.append([d, len(words), pg]); i = j
                if words and words[-1] != " ":
                    push(" ", pg)
            else:
                gaps.append([d, len(words), pg])
            continue
        if c == "[":
            stack.append(("", len(words), pg)); i += 1; continue
        if c == "]":
            if stack:
                d, a, p0 = stack.pop(); spans.append([d, a, len(words), p0])
            else:
                log.append(f"{rid}: unmatched ] near {''.join(words)[-40:]!r}")
            i += 1; continue
        if c == "*":
            i += 1
            continue
        push(c, pg); i += 1
    for d, a, p0 in stack:
        log.append(f"{rid}: bracket {d}[ never closed near {''.join(words)[a:a+40]!r}")
        spans.append([d, a, len(words), p0])
    return "".join(words).rstrip(), spans, gaps


def records(stream, notes, doc):
    log, recs, part, chap, head, cur = [], [], "", "", "", None
    paras = paragraphs(stream)
    last = (0, "")
    sched = False
    for k, p in enumerate(paras):
        s = plain(p["s"])
        m = HEAD.match(s)
        if any("APPENDIX" in r.get("title0", "") for r in recs[-1:]):
            recs[-1]["paras"].append(p); continue
        if m and len(s) < 120 and "Schedule" not in s:
            h = m[0].lstrip("[")
            if "SCHEDULE" in h or "APPENDIX" in h:
                sched = True
                if "APPENDIX" in h:
                    rid = "A" + str(h.split()[-1].count("I"))
                else:
                    rid = "S" + str(ORD.index(h.replace("THE ", "").split()[0]) + 1)
                cur = {"id": rid, "part": "", "chapter": "", "group": "", "paras": [p], "title0": h if h == "APPENDIX I" else ""}
                recs.append(cur)
                continue
            if not sched:
                if h.startswith("PART"):
                    part, chap, head = h[5:], "", ""
                else:
                    chap, head = h[8:], ""
                recs.append({"id": "#" + h, "head": s, "page": p["page"]})
                cur = None
                continue
        if sched and s.startswith("[Articles 59(3)"):      # its heading sits in the running head
            cur = {"id": "S2", "part": "", "chapter": "", "group": "", "paras": []}
            recs.append(cur)
        if sched:
            cur["paras"].append(p); continue
        a = re.match(r"\**\s*\[?\s*(\d{1,3})\s?-?([A-Z]{0,2})\s?\.\s", s)
        if a and (p["bold"] > 3 or "mitted" in s[:400] or "epealed" in s[:400] or s.startswith("[")):
            rid = a[1] + a[2]
            key = num_key(rid)
            if key > last and key[0] <= last[0] + 14:
                if key[0] > last[0] + 1:
                    log.append(f"jump {last[0]} -> {key[0]}")
                last = key
                cur = {"id": rid, "part": part, "chapter": chap, "group": head, "paras": [p]}
                recs.append(cur)
                continue
            log.append(f"not taken as an article start after {last}: {s[:70]!r}")
        if "The States in Part B of the First Schedule" in s and last[0] == 237:
            last = (238, "")
            cur = {"id": "238", "part": part, "chapter": chap, "group": "", "paras": [p]}
            recs.append(cur)
            continue
        if s.replace(" ", "") == "PREAMBLE":
            cur = {"id": "PREAMBLE", "part": "", "chapter": "", "group": "", "paras": []}
            recs.append(cur); continue
        if s.startswith("THE CONSTITUTION OF INDIA") and not recs:
            continue
        centred = (p["ital"] > 0.8 * p["n"] or s.isupper() or (p["bold"] == p["n"])) and len(s) < 160 and not re.match(r"\(", s)
        if cur is None or (cur["id"] != "PREAMBLE" and centred and not re.match(r"(Provided|Explanation)", s) and s != "139A];]" and "(4A)" not in s and s[-1] not in ";:,"):
            head = re.sub(r"[\[\]]", "", s)
            recs.append({"id": "#", "head": s, "page": p["page"]})
            continue
        cur["paras"].append(p)
    out = []
    for r in recs:
        if "head" in r:
            out.append({"id": r["id"], "head": r["head"], "page": r["page"]}); continue
        chars = []
        for q in r["paras"]:
            if chars:
                chars.append(("\n", q["page"]))
            chars += q["t"]
        # paragraph breaks survive as \n through the apparatus pass, then become offsets
        words, spans, gaps = apparatus(chars, r["id"], log)
        flat, breaks, remap = [], [], []
        for c in words:
            remap.append(len(flat))
            if c == "\n":
                if flat and flat[-1] != " ":
                    flat.append(" ")
                breaks.append(len(flat)); continue
            if c == " " and flat and flat[-1] == " ":
                continue
            flat.append(c)
        remap.append(len(flat))
        at = lambda i: remap[min(i, len(remap) - 1)]
        w = "".join(flat).strip()
        pages = sorted({pg for _, pg in chars})
        used = {f"{pg}:{d}" for d, _, _, pg in spans if d} | {f"{pg}:{d}" for d, _, pg in gaps if d}
        for u in used:
            if u not in notes:
                log.append(f"{r['id']}: no footnote {u}")
        out.append({"id": r["id"], "part": r["part"], "chapter": r["chapter"], "group": r["group"],
                    "pages": [pages[0] + 1, pages[-1] + 1], "words": w, "breaks": breaks,
                    "spans": [[d, at(a), at(b), pg] for d, a, b, pg in spans],
                    "gaps": [[d, at(a), pg] for d, a, pg in gaps],
                    "notes": {u: notes[u] for u in sorted(used) if u in notes}})
    (ROOT / "data").mkdir(exist_ok=True)
    for r in out:                       # the headings of these two Parts are broken up by footnote marks
        if r["id"] in ("238", "239", "239A", "239AA", "239AB", "239B", "240", "241", "242"):
            r["part"], r["chapter"], r["group"] = ("VII" if r["id"] == "238" else "VIII"), "", ""
    with open(ROOT / "data" / "today.jsonl", "w", encoding="utf8", newline="\n") as f:
        for r in out:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    arts = [r for r in out if not r["id"].startswith(("#", "S", "A", "P"))]
    print(len(arts), "articles,", len([r for r in out if r["id"][0] == "S"]), "schedules,", len(log), "log lines", file=sys.stderr)
    base = {num_key(r["id"])[0] for r in arts}
    print("missing numbers:", [n for n in range(1, 396) if n not in base], file=sys.stderr)
    for l in log:
        print("  ", l.encode("ascii", "replace").decode(), file=sys.stderr)


if __name__ == "__main__":
    main()
