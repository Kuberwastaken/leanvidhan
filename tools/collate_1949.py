"""Establish the text of the Constitution as adopted, from four early witnesses.

  D  typeset transcription of the calligraphed original   (base)
  G  Gazette of India Extraordinary, 26 November 1949     (OCR)
  U  Government print, Delhi University copy              (OCR)
  E  Ministry of Law edition, 1 September 1951            (OCR; already carries the First Amendment)

OCR makes mistakes, but two scans rarely make the same one. Where D stands
alone against two witnesses that agree, D is overruled. Where no two agree, a
reading found in any one witness is taken if today's official print also has
it. Today's print never supplies a word that no early witness has.

Every departure from D goes to data/collation.jsonl with all the readings.
Output: data/adopted.json  {"1": "...", ..., "395": "...", "PREAMBLE": "..."}  article bodies, no marginal notes
"""
import html, json, os, re, sys
from collections import Counter
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
CACHE = Path(os.environ.get("LEANVIDHAN_CACHE", ROOT.parent / "leanvidhan-cache" / "src")) / "ia"
sys.path.insert(0, str(ROOT / "tools"))
from canon import canon_chars
from align import align, key


def pages(name):
    """[[ [(x0, x1, word)], y ] ...] per page."""
    t = (CACHE / f"{name}.xml").read_text("utf8", errors="replace")
    for p in t.split("<OBJECT ")[1:]:
        L = []
        for l in re.findall(r"<LINE[^>]*>(.*?)</LINE>", p, re.S):
            w = [(int(a), int(c), int(d), canon_chars(html.unescape(html.unescape(x))).strip(), int(b))
                 for a, b, c, d, x in re.findall(r'coords="(\d+),(\d+),(\d+),(\d+)[^"]*"[^>]*>([^<]*)<', l)]
            w = [(a, c, x, b) for a, c, d, x, b in w if x]
            if w:
                L.append(([t[:3] for t in w], [t[3] for t in w]))
        yield L


def join(lines):
    t = ""
    for l in lines:
        l = l.strip()
        if re.search(r"[a-z]-$", t) and l[:1].islower():
            t = t[:-1] + l
        else:
            t += " " + l
    t = re.sub(r"\s+", " ", t).strip()
    t = re.sub(r"\s+([;:,.)])", r"\1", t)
    return re.sub(r"\(\s+", "(", t)


def base_lines():
    out = []
    for pg, L in enumerate(pages("D")):
        rows = []
        for w, ys in L:                     # body column: 690..2090; marginal notes sit left of it
            k = [(a, x, y) for (a, b, x), y in zip(w, ys) if a >= 688 and b <= 2090 and 250 < y < 2980]
            if k:
                y = sorted(t[2] for t in k)[len(k) // 2]
                rows.append((y, k[0][0], " ".join(t[1] for t in k)))
        rows.sort(key=lambda r: r[0])
        merged = []
        for y, x, s in rows:
            if merged and abs(merged[-1][0] - y) < 18:
                a = sorted([(merged[-1][1], merged[-1][2]), (x, s)])
                merged[-1] = (y, a[0][0], a[0][1] + " " + a[1][1])
            else:
                merged.append((y, x, s))
        out += [(pg, x - 700, s) for y, x, s in merged]
    return out


HEAD = re.compile(r"(PART|Part|CHAPTER|Chapter)\s+[IVXl]+\b|^\W*$|^[A-Za-z]{1,3}\W*$")


def cut(lines):
    """Split D at '<n>.' in strict sequence."""
    start = next(i for i, l in enumerate(lines) if re.search(r"India, that is Bh", l[2]))
    arts, want, cur, i = {}, 2, None, start
    cur = arts[1] = [(lines[start][0], lines[start][1], re.sub(r"^.*?(?=India, that)", "(1) ", lines[start][2]))]
    for pg, x, s in lines[start + 1:]:
        m = re.match(r"\W{0,2}(\d{1,3})\s?[.,:]?\s*((?:\(|[A-Z]).*)", s)
        if want == 396 and (re.search(r"FIRST SCHEDULE|First Schedule", s[:40]) or "SCHEDULE" in s):
            break
        if m and want <= 395 and want <= int(m[1]) <= want + 2 and x < 130:
            want = int(m[1])
            cur = arts[want] = [(pg, x, m[2])]; want += 1
            continue
        cur.append((pg, x, s))
    return arts


def recover(arts, T):
    """An article whose printed number the OCR lost: find its opening words inside the article before it."""
    from difflib import SequenceMatcher
    for n in range(2, 396):
        if n in arts:
            continue
        prev = max(k for k in arts if k < n)
        want = key(re.sub(r"^\d+[A-Z-]*\. .*?\. ?-", "", T[str(n)]["words"])[:60])[:34]
        best = (0, None, None)
        for i, (pg, x, s) in enumerate(arts[prev][1:], 1):
            for cutoff in {0, s.find(" ") + 1}:
                r = SequenceMatcher(None, key(s[cutoff:])[:34], want, autojunk=False).ratio()
                if r > best[0]:
                    best = (r, i, s[cutoff:])
        if best[0] > 0.6 or n in OPENINGS:
            if n in OPENINGS:
                i = next(i for i, l in enumerate(arts[prev]) if OPENINGS[n] in l[2])
                best = (1, i, arts[prev][i][2][arts[prev][i][2].index(OPENINGS[n]):])
            _, i, s0 = best
            arts[n] = [(arts[prev][i][0], 0, s0)] + arts[prev][i + 1:]
            arts[prev] = arts[prev][:i]
        else:
            print("  could not place", n, best[0], (best[2] or "")[:60], "| want", want)
    return dict(sorted(arts.items()))


OPENINGS = {}       # articles rewritten since 1949, so today's opening words do not help


def headings(today):
    """Centred headings of the 1949 print, so they are not read as article words."""
    h = set()
    for r in today:
        if r["id"].startswith("#"):
            for piece in re.split(r"(?<=[A-Z])\s+(?=[A-Z][a-z])|\.-", r["head"]):
                h.add(key(piece)); h.add(key(r["head"]))
    h |= {key(x) for x in ("The States in Part A of the First Schedule", "The States in Part B of the First Schedule",
          "The States in Part C of the First Schedule", "General", "The Governor", "The Rajpramukh", "Temporary and Transitional Provisions",
          "Short title, commencement and repeals", "Right to Property", "Legislative Power of the Governor", "The High Courts in the States",
          "The territories in Part D of the First Schedule and other territories not specified in that Schedule",
          "Distribution of Legislative Powers", "Special Directives", "The Union and its Territory", "Amendment of the Constitution")}
    return {x for x in h if x}


def near(a, b):
    from difflib import SequenceMatcher
    return SequenceMatcher(None, key(a.replace(" ", "")), key(b.replace(" ", "")), autojunk=False).ratio()


FIRST_AMENDMENT = {15, 19, 31, 85, 87, 174, 176, 341, 342, 372, 376}
# how the scanners misread an italic letter or a roman figure in brackets
MISREAD = {"(6)": "(b)", "(&)": "(b)", "()": "(b)", "(/)": "(f)", "(i)": "(1)", "(fl)": "(a)", "{a)": "(a)", "a)": "(a)", "(il)": "(ii)", "(it)": "(ii)", "(h)": "(b)", "(1)": "(i)"}
ENUM = re.compile(r"^\W{0,2}\(?[\w&/{]{1,4}\)?[,;.]?$")


def strip_furniture(n, t):
    """Drop the article's own number and any centred heading that follows it on the page."""
    t = re.sub(rf"^\W*((?:[A-Z][a-z]+ |to |and |of ){{0,8}})\W*{n}\s?[.,]?\s+", "", t)
    t = re.sub(r"(?<=[.:;\"'])\s+\W*(PART|Part|CHAPTER|Chapter)\s?[IVXLl|1]+.{0,260}$", "", t)
    m = re.match(r"(.*[a-z0-9)\]][.;:]\"?)(\s[^.]{1,260})$", t, re.S)
    if m and not re.search(r"[.;:\"]$", t):
        t = m[1]
    return t.strip()


def second_pass(body, T, wit, log):
    """Put every remaining difference from today's print to the early witnesses."""
    from difflib import SequenceMatcher
    vocab = Counter(key(w) for r in T.values() for w in r["words"].split())
    order = sorted(body, key=int)
    flat, start = [], {}
    for n in order:
        start[n] = len(flat); flat += body[n].split()
    maps = {W: align(flat, wit[W]) for W in "GUE"}
    res = {}
    for n in order:
        a = body[n].split()
        b = re.sub(r"^\d+[A-Z-]*\. .*?\. ?- ?", "", T[n]["words"]).split()
        out = []
        for op, i, j, k, l in SequenceMatcher(None, [key(x) for x in a], [key(x) for x in b], autojunk=False).get_opcodes():
            D, N = " ".join(a[i:j]), " ".join(b[k:l])
            if op == "equal" or key(D.replace(" ", "")) == key(N.replace(" ", "")):
                out += a[i:j]; continue
            g, reads = start[n], {}
            for W in "GUE":
                x = maps[W][g + i - 1] if g + i else None
                y = maps[W][g + j] if g + j < len(flat) else None
                if x is not None and y is not None and 0 <= y - x - 1 <= (j - i) + 60:
                    reads[W] = " ".join(wit[W][x + 1:y])
            kd, kn = key(D.replace(" ", "")), key(N.replace(" ", ""))
            fold = lambda z: key(z.replace(" ", ""))
            vd = sum(fold(v) == kd for v in reads.values())
            vn = sum(fold(v) == kn for v in reads.values())
            # the 1951 edition already carries the First Amendment: no vote on the articles that Act changed
            if int(n) in FIRST_AMENDMENT:
                reads.pop("E", None); vd = sum(fold(v) == kd for v in reads.values()); vn = sum(fold(v) == kn for v in reads.values())
            debris = any(key(w) not in vocab for w in a[i:j]) or not re.search("[a-z]{3}", D)
            take, why = D, ""
            enum = len(a[i:j]) == len(b[k:l]) and all(MISREAD.get(key(x) or x.strip("- .,;:"), "") == key(y) for x, y in zip(a[i:j], b[k:l]))
            if vn and vn > vd + (0 if debris else 1) or vn and vd == 0 and debris:
                take, why = N, f"{vn} witness(es) for, {vd} and the base against"
            elif enum:
                take, why = N, "misread enumerator"
            elif vd >= 2:
                pass                         # two independent scans confirm the base: never overrule them
            elif debris and i != j and (near(D, N) > 0.6 or any(near(v, N) > 0.8 for v in reads.values())):
                take, why = N, "not a word in any form; nearest reading"
            elif len(N) > 20 and vd == 0 and not D.strip() and any(near(v, N) > 0.85 for v in reads.values()):
                take, why = N, "line lost in the base, present in a witness"
            if take != D:
                log.append({"art": int(n), "before": " ".join(out[-4:]), "base": D, "taken": take, "why": why, "readings": reads})
            out += take.split()
        res[n] = " ".join(out)
    return res


# Places where every scan is damaged, or page furniture stuck to the text. Each was settled by looking at the
# page images. "tail": cut everything after these words. Otherwise (found, put): what the page actually shows.
TAILS = {51: "by arbitration.", 78: "by the Council.", 122: "those powers.", 147: "made thereunder.", 151: "Legislature of the State.", 167: "by the Council.",
         188: "in the Third Schedule.", 212: "those powers.", 263: "organisation and procedure.", 293: "to impose.", 307: "thinks necessary.",
         344: "of that report.", 347: "may specify.", 351: "on other languages.", 1: "as may be acquired."}


def settle(body, T, log):
    today = lambda n: re.sub(r"^\d+[A-Z-]*\. .*?\. ?- ?", "", T[str(n)]["words"])
    def put(n, new, why):
        log.append({"art": n, "base": body[str(n)][:80], "taken": new[:80], "why": why, "readings": {}})
        body[str(n)] = new
    for n, t in TAILS.items():
        b = body[str(n)]
        if t in b:
            b = b[:b.rindex(t) + len(t)] if n not in (263,) else b[:b.index(t) + len(t)]
            body[str(n)] = b
    body["108"] = re.sub(r"\s*\d+ THE CONSTITUTION OF INDIA Part .{0,40}?Arts\. 108-109\.", "", body["108"])
    i = body["155"].find("(1) The Governor shall hold office")
    if i > 0:
        put(156, body["155"][i:], "article number lost in the scan"); body["155"] = body["155"][:i].strip()
    for n in READ_AS_TODAY:         # oaths set in two columns; single damaged words
        put(n, today(n), "no rival reading in any witness: damage, an oath set as a fraction, or a repeated line")


# Never amended, and no witness has a different word: only damage ("bom" for born, "in" for 111, "no" for 110),
# an oath set as a fraction, or the transcriber's eye-skip (186 repeats a line the Gazette has once).
READ_AS_TODAY = [2, 5, 6, 8, 32, 60, 64, 69, 90, 110, 117, 156, 159, 167, 178, 186, 364]


def main():
    today = [json.loads(l) for l in open(ROOT / "data" / "today.jsonl", encoding="utf8")]
    T = {r["id"]: r for r in today if "words" in r}
    heads = headings(today)
    arts = recover(cut(base_lines()), T)
    missing = [n for n in range(1, 396) if n not in arts]
    words, owner = [], []
    for n in sorted(arts):
        keep, buf = [], arts[n]
        for pg, x, s in buf:
            if key(s) in heads or HEAD.match(s) and len(s) < 30:
                continue
            keep.append(s)
        ws = join(keep).split()
        words += ws; owner += [n] * len(ws)
    wit = {}
    for W in "GUE":
        L = [" ".join(x for _, _, x in w) for p in pages(W) for w, _ in p]
        wit[W] = join(L).split()
    cur = " ".join(re.sub(r"^\d+[A-Z-]*\. .*?\. ?-", "", T[str(n)]["words"]) for n in range(1, 396)).split()
    wit["T"] = cur
    maps = {W: align(words, wit[W]) for W in wit}
    for W in wit:
        print(W, f"{sum(j is not None for j in maps[W]) / len(words):.1%} of base words matched")
    log, out, out_owner, i, N = [], [], [], 0, len(words)
    agree = lambda i: sum(maps[W][i] is not None for W in "GUE")
    while i < N:
        # a word is secure if an early witness confirms it and follows on from the previous word
        if agree(i) >= 1 and (i == 0 or any(maps[W][i] is not None and maps[W][i - 1] is not None and maps[W][i] == maps[W][i - 1] + 1 for W in "GUE")):
            out.append(words[i]); out_owner.append(owner[i]); i += 1
            continue
        j = i
        while j < N and agree(j) == 0:
            j += 1
        # readings between the last secure word and the next one
        reads = {"D": " ".join(words[i:j])}
        for W in "GUET":
            a = maps[W][i - 1] if i else -1
            b = maps[W][j] if j < N else None
            if a is not None and b is not None and 0 <= b - a - 1 <= (j - i) + 60:
                reads[W] = " ".join(wit[W][a + 1:b])
        if owner[min(i, N - 1)] in FIRST_AMENDMENT:
            reads.pop("E", None)
        votes = Counter(key(v.replace(" ", "")) for k, v in reads.items() if k in "GUE")
        top = votes.most_common(1)[0] if votes else ("", 0)
        dk = key(reads["D"].replace(" ", ""))
        choice, why = reads["D"], "base"
        if top[1] >= 2 and top[0] != dk:
            W = next(w for w in "GUE" if w in reads and key(reads[w].replace(" ", "")) == top[0])
            choice, why = reads[W], "two witnesses against the base"
            if "T" in reads and key(reads["T"].replace(" ", "")) == top[0]:
                choice = reads["T"]
        elif "T" in reads and len(reads["T"]) > 24 and any(near(reads["T"], reads[w]) > 0.8 for w in "GUE" if w in reads):
            choice, why = reads["T"], "line lost in the base, present in a witness"
        elif "T" in reads and key(reads["T"].replace(" ", "")) in {k for k in votes} and key(reads["T"].replace(" ", "")) != dk:
            choice, why = reads["T"], "one witness, confirmed by today's print"
        if key(choice.replace(" ", "")) != dk:
            log.append({"art": owner[min(i, N - 1)], "before": " ".join(out[-4:]), "base": reads["D"], "taken": choice, "why": why,
                        "readings": {k: v for k, v in reads.items() if k != "D"}})
        o = owner[min(i, N - 1)]
        for w in choice.split():
            out.append(w); out_owner.append(o)
        if j == i:                      # nothing missing, only a seam
            out.append(words[i]); out_owner.append(owner[i]); j = i + 1
        i = j
    body = {}
    for w, o in zip(out, out_owner):
        body.setdefault(str(o), []).append(w)
    body = {k: strip_furniture(k, " ".join(v)) for k, v in body.items()}
    body = second_pass(body, T, wit, log)
    settle(body, T, log)
    g = " ".join(wit["G"])
    for w in ("SOVEREIGN DEMOCRATIC REPUBLIC", "unity of the Nation"):
        assert key(w.replace(" ", "")) in key(g.replace(" ", "")), w
    body["PREAMBLE"] = T["PREAMBLE"]["words"].replace("SOVEREIGN SOCIALIST SECULAR DEMOCRATIC REPUBLIC", "SOVEREIGN DEMOCRATIC REPUBLIC").replace("unity and integrity of the Nation", "unity of the Nation")
    with open(ROOT / "data" / "collation.jsonl", "w", encoding="utf8", newline="\n") as f:
        for r in log:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    (ROOT / "data" / "adopted.json").write_text(json.dumps(body, ensure_ascii=False, indent=0) + "\n", "utf8", newline="\n")
    print("articles", len(arts), "missing", missing, "words", len(out), "departures from D", len(log), Counter(r["why"] for r in log))


if __name__ == "__main__":
    main()
