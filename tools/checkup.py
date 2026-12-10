"""A check-up of the central Acts: mechanical tests run on every section of the open-laws corpus.

  dead       cites an Act that has been repealed                         (from tools/central.py)
  missing    cites a section of its own Act that is not there            (candidates here; kept only after a second reading, data/missing_read.json)
  fossil     speaks of something that no longer exists, such as a Part B State or the Crown
  oldname    uses a State's former name
  fines      not an error: every fine in rupees, with the year of the Act that sets it

The corpus is a copy of India Code and stops at 2023. A repealed Act is left out. Writes data/checkup.json.
"""
import gzip, json, re, sys
from collections import Counter, defaultdict
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from central import CACHE, NOT_IN_FORCE, PARTIAL, REPEALED_OUTSIDE, WHOLE, cites, clean, norm

# what is gone, when it went, and what made it go
FOSSIL = {
    "the Crown": (r"\bthe Crown\b", "1950-01-26", "India became a republic"),
    "His or Her Majesty": (r"\b(?:His|Her) (?:Britannic )?Majesty", "1950-01-26", "India became a republic"),
    "the Governor-General": (r"\bGovernor[- ]General\b", "1950-01-26", "India became a republic"),
    "British India": (r"\bBritish India\b", "1947-08-15", "independence"),
    "a Provincial Government": (r"\bProvincial Governments?\b", "1950-01-26", "Provinces became States"),
    "Part A, B or C States": (r"\bPart [ABCD] States?\b", "1956-11-01", "the 7th Amendment"),
    "a Rajpramukh": (r"\bRajpramukhs?\b", "1956-11-01", "the 7th Amendment"),
    "the Federal Court": (r"\bFederal Court\b", "1950-01-26", "the Supreme Court took its place"),
    "annas": (r"\bannas?\b", "1957-04-01", "the rupee went decimal"),
    "the Planning Commission": (r"\bPlanning Commission\b", "2015-01-01", "NITI Aayog took its place"),
}
OLD = {"the State of Orissa": (r"\bState of Orissa\b", "2011-11-01", "Odisha"), "Uttaranchal": (r"\bUttaranchal\b", "2007-01-01", "Uttarakhand"), "the Union territory of Pondicherry": (r"\b[Uu]nion territor(?:y|ies) of (?:[\w, ]+ and )?Pondicherry\b", "2006-10-01", "Puducherry"),
       "the State of Madras": (r"\bState of Madras\b", "1969-01-14", "Tamil Nadu"), "the State of Mysore": (r"\bState of Mysore\b", "1973-11-01", "Karnataka"), "the Laccadive, Minicoy and Amindivi Islands": (r"\bLaccadive, Minicoy and Amindivi Islands\b", "1973-11-01", "Lakshadweep")}
UNIT = {w: i for i, w in enumerate("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split())}
UNIT |= {w: 10 * i for i, w in enumerate("x x twenty thirty forty fifty sixty seventy eighty ninety".split()) if w != "x"}
BIG = {"hundred": 100, "thousand": 1000, "lakh": 10 ** 5, "lakhs": 10 ** 5, "lac": 10 ** 5, "crore": 10 ** 7, "crores": 10 ** 7}


def words(s):
    """'one lakh twenty-five thousand' -> 125000; '5,000' -> 5000; None if it is not a number."""
    s = s.lower().replace(",", "").strip()
    if re.fullmatch(r"\d+", s):
        return int(s)
    tot = cur = 0
    for w in re.split(r"[\s-]+", s):
        if w in ("and", "a"):
            continue
        if w in UNIT:
            cur += UNIT[w]
        elif re.fullmatch(r"\d+", w):
            cur += int(w)
        elif w == "hundred":
            cur = max(1, cur) * 100
        elif w in BIG:
            tot += max(1, cur) * BIG[w]; cur = 0
        else:
            return None
    return tot + cur or None


NW = {*UNIT, *BIG, "and", "a"}


def fines_in(t):
    """Amounts in 'fine which may extend to five thousand rupees' and its variants."""
    for m in re.finditer(r"\bfine\b", t):
        w = t[m.end():m.end() + 170]
        if re.search(r"(?:further|additional|daily|such) $|out of the $", t[max(0, m.start() - 12):m.start()]):
            continue
        day = re.search(r"\bfor (?:each|every|the first|any) (?:day|such|subsequent|additional)|\bper day\b|\ba day\b", re.split(r"[.;]", w)[0])
        w = re.split(r"[.;:]|\bimprisonment\b|\bfine\b|\bpenalty\b", w)[0]
        if day or re.search(r"\b(?:payment|rate|recovered|costs?|compensation|realised|credited|day)\b", w):
            continue
        r = re.search(r"\bRs\.? ?(\d[\d,]*)", w) or re.search(r"\b(\d[\d,]*) rupees", w)
        if r:
            yield words(r[1]), m.start(); continue
        r = re.search(r"\brupees\b", w)
        if not r:
            continue
        for part, back in ((w[:r.start()], True), (w[r.end():], False)):
            tok, out = part.replace(",", " ").split(), []
            for x in reversed(tok) if back else tok:
                if x.lower() in NW or all(y in NW for y in x.lower().split("-")):
                    out.append(x)
                else:
                    break
            v = words(" ".join(reversed(out) if back else out)) if out else None
            if v:
                yield v, m.start(); break


def own_cites(t):
    """Section numbers of the same Act: 'section 12', when no other law is named near it."""
    for m in re.finditer(r"\b[Ss]ections? (\d+[A-Z]{0,3})\b", t):
        after, before = t[m.end():m.end() + 110], t[max(0, m.start() - 80):m.start()]
        a = re.split(r"[;:]|\. ", after)[0]
        if re.search(r"\b(?:of|in|under) (?:the|that|any|an|such) (?!principal)|Act|Code|Sanhita|Adhiniyam|Ordinance|Regulation|Constitution", a) or re.search(r"Act|Code|Ordinance|Regulation|thereof|the said", before):
            continue
        yield m[1].upper(), m


VOICE = {"shall": r"\bshall\b", "may": r"\bmay\b", "prescribed": r"\b(?:may be|as|be|is|are|so|been) prescribed\b|\bprescribed (?:by|manner|form|fee|authority|period|under)\b|\bby rules\b", "he": r"\b(?:he|him|his)\b", "she": r"\b(?:she|her|hers)\b", "prison": r"\bimprisonment\b", "fine": r"\bfine\b", "notwith": r"\b[Nn]otwithstanding\b", "proviso": r"\bProvided\b"}


def main():
    A = [json.loads(l) for l in gzip.open(CACHE / "acts_central" / "complete_main.gz", "rt", encoding="utf8")]
    C = json.load(open(ROOT / "data" / "central.json", encoding="utf8"))
    dead = {(a, s): [] for r in C["stale"] for a, s in r["where"]}
    for r in C["stale"]:
        for a, s in r["where"]:
            dead[(a, s)].append(r)
    gone = {a["act_id"] for a in A for r in C["stale"] if norm(re.sub(r",?\s*\d{4}.*$", "", a["title"])) == r["act"] and int(a["act_id"][1:5]) in (r["year"], r["year"] + 1)} | set(REPEALED_OUTSIDE)
    name = {(norm(re.sub(r",?\s*\d{4}.*$", "", a["title"])), int(a["act_id"][1:5])): a["act_id"] for a in A}
    for a in A:                                                            # repealed whole by a later Act in the corpus, cited or not
        for s in a["sections"]:
            t = clean(s)
            for m in WHOLE.finditer(t) if "repealed" in t else ():
                if not PARTIAL.search(m[0]) and "mendment" not in m[0]:
                    gone |= {name[k] for k in cites(m[0]) if k in name and k not in NOT_IN_FORCE and k[1] < int(a["act_id"][1:5])}
    acts, fossils, old, fines, cand = {}, defaultdict(list), defaultdict(list), [], []
    for a in A:
        i, y = a["act_id"], int(a["act_id"][1:5])
        if i in gone:
            continue
        if re.search(r"mendment|Repealing|Adaptation|Validation", a["title"], re.I) or a["title"].upper().startswith("THE REPEAL"):
            continue                                                       # it speaks about another Act's sections
        S = {s["slug"]: re.split(r"STATE AMENDMENTS?|State Amendments?|\[Vide |Vide [A-Z]", clean(s))[0] for s in a["sections"]}
        heads = {s["slug"]: s.get("heading") or "" for s in a["sections"]}
        n = Counter()
        nums = [int(re.match(r"\d+", k)[0]) for k in S if re.match(r"\d+", k)]
        whole = nums and len(set(nums)) >= .97 * max(nums)               # every number up to the last is there, so a gap means something
        have = {k.upper() for k in S}
        for k, t in S.items():
            if (i, k) in dead:
                n["dead"] += 1
            f = {w for w, (p, d, _) in FOSSIL.items() if re.search(p, t)}
            for w in f:
                fossils[w].append([i, k])
            n["fossil"] += bool(f)
            o = {w for w, (p, d, _) in OLD.items() if re.search(p, t) and "Alteration of Name" not in a["title"].title()}
            for w in o:
                old[w].append([i, k])
            n["oldname"] += bool(o)
            for v, x in fines_in(t):
                if v and 1 <= v <= 10 ** 10:
                    fines.append([i, k, v, t[max(0, x - 210):x + 130]])
            if whole:
                for c, m in own_cites(t):
                    if c not in have:
                        cand.append({"act": i, "title": C["acts"][i]["t"], "sec": k, "cites": c, "heading": heads[k], "ctx": t[max(0, m.start() - 320):m.end() + 260], "last": max(nums)})
        allt = " ".join(S.values())
        voice = {q: len(re.findall(p, allt)) for q, p in VOICE.items()}
        acts[i] = {"t": C["acts"][i]["t"], "y": y, "s": len(S), "w": sum(len(t.split()) for t in S.values()), "v": list(voice.values()), **{q: n[q] for q in ("dead", "fossil", "oldname") if n[q]}}
    read = {}
    f = ROOT / "data" / "missing_read.json"
    if f.exists():
        read = json.load(open(f, encoding="utf8"))
    miss = []
    for c in cand:
        r = read.get(f"{c['act']}:{c['sec']}:{c['cites']}")
        if r and r["verdict"] == "broken":
            miss.append([c["act"], c["sec"], c["cites"], r["why"], r["quote"]])
            acts[c["act"]]["missing"] = acts[c["act"]].get("missing", 0) + 1
    uniq = list({(i, k, v): [i, k, v] + ([q] if v <= 50 or v >= 5 * 10 ** 8 else []) for i, k, v, q in fines}.values())
    out = {"voice": list(VOICE), "acts": acts, "missing": miss, "fossil": [[w, FOSSIL[w][1], FOSSIL[w][2], v] for w, v in sorted(fossils.items(), key=lambda t: -len(t[1]))],
           "oldname": [[w, OLD[w][1], OLD[w][2], v] for w, v in sorted(old.items(), key=lambda t: -len(t[1]))], "fines": sorted(uniq, key=lambda t: t[2]), "sections": sum(a["s"] for a in acts.values())}
    json.dump(out, open(ROOT / "data" / "checkup.json", "w", encoding="utf8", newline="\n"), ensure_ascii=False, separators=(",", ":"))
    if "--candidates" in sys.argv:
        json.dump(cand, open(ROOT / "build" / "missing_candidates.json", "w", encoding="utf8"), ensure_ascii=False, indent=1)
    print(len(acts), "principal Acts not repealed,", out["sections"], "sections;", len(cand), "candidates for a missing section;", len(miss), "kept;", len(uniq), "fines")
    for w, d, why, v in out["fossil"] + out["oldname"]:
        print(f"  {len(v):>4} sections, {len({x for x, _ in v}):>3} Acts: {w}")


if __name__ == "__main__":
    main()
