"""Who has gained and lost power under the Constitution since 1950, counted from the text of every version.

  python tools/powers.py passages     removed passages -> CACHE/passages.json (step 1)
  python tools/powers.py prompts      batches of passages -> CACHE/batches/bNNN.txt (reading prompts for Terra)
  python tools/powers.py check        check the readings in CACHE/out/ against their passages
  python tools/powers.py              rebuild data/powers.json from data/powers-readings.json (no network)

CACHE is ../leanvidhan-cache/powers beside this repository, or $POWERS_CACHE. The readings live there; this script never calls a model.

Rules for today's text are data/rules/<art>.json. Rules for text that is no longer in the Constitution were read
from "removed passages": clauses of the 1949 text or of any later version whose words are not in today's article.
A rule stands in its article on every day its quotation does, letters and digits compared (tools/replay.core).
"""
import json, os, re, sys, datetime as dt
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from replay import core
from rules import KINDS, ACTORS

CACHE = Path(os.environ.get("POWERS_CACHE", ROOT.parent / "leanvidhan-cache" / "powers"))
READ = ROOT / "data" / "powers-readings.json"   # passages, accepted readings and dropped ones, written by `check`
START, END = "1950-01-26", "2026-05-01"
# Offices that existed only in earlier texts. Allowed in historical readings only.
OLD_ACTORS = ["Rajpramukh", "Rulers of Indian States"]
GROUPS = {
    "President": ["President"],
    "Union Government": ["Prime Minister", "Union Ministers", "Union Government"],
    "Parliament": ["Parliament", "Members of Parliament"],
    "Lok Sabha": ["Lok Sabha", "Speaker"],
    "Rajya Sabha": ["Rajya Sabha", "Chairman"],
    "Supreme Court": ["Supreme Court", "Chief Justice of India"],
    "High Courts": ["High Court"],
    "State Governments": ["Governor", "Chief Minister", "State Ministers", "State Government"],
    "Rajpramukh": ["Rajpramukh"],   # head of a Part B State, 1950-1956; kept apart so "Governor or Rajpramukh" is not counted twice
    "State Legislatures": ["State Legislature", "Legislative Assembly", "Legislative Council", "Members of State Legislatures"],
    "Election Commission": ["Election Commission"],
    "Panchayats and Municipalities": ["Panchayat", "Municipality"],
    "Citizens and everyone": ["Everyone", "Citizens", "Minorities", "Scheduled Castes and Tribes", "Backward classes", "Women and children", "Workers"],
    "The State": ["The State"],
}
GROUP_OF = {a: g for g, xs in GROUPS.items() for a in xs}
COUNTED = ["power", "duty", "ban", "limit", "right", "immunity"]


def group(actor):
    return GROUP_OF.get(actor, "Others")


def load_versions():
    return json.load(open(ROOT / "build" / "versions.json", encoding="utf8"))


def day(s):
    return dt.date.fromisoformat(s)


def versions(a):
    """[(from_date, text, acts)] for the article: the text at the end of each day on which it changed. '' = not in force."""
    out = [(START, a["adopted"] or "", [])]
    for o, s in zip(a["ops"], a["snaps"]):
        d, act = o["e"]["date"], o["e"]["act"]
        if out[-1][0] == d:
            out[-1] = (d, s or "", out[-1][2] + ([act] if act not in out[-1][2] else []))
        else:
            out.append((d, s or "", [act]))
    return out


def spans(vs):
    """[(from, to_inclusive or None)] for consecutive versions."""
    return [(d, (str(day(vs[i + 1][0]) - dt.timedelta(days=1)) if i + 1 < len(vs) else None)) for i, (d, *_rest) in enumerate(vs)]


def merge(iv):
    """Merge [from, to] intervals that touch."""
    out = []
    for f, t in sorted(iv):
        if out and (out[-1][1] is None or day(out[-1][1]) + dt.timedelta(days=1) >= day(f)):
            if out[-1][1] is not None and (t is None or t > out[-1][1]):
                out[-1][1] = t
        else:
            out.append([f, t])
    return out


# A unit is a numbered clause, a proviso, an Explanation, or a sentence. Lettered items stay in their clause
# unless the clause is very long.
CUT = re.compile(r"\n|(?<=[.:;\-]) (?=Provided\b|Explanation\b)|(?<=\S) (?=\(\d+[A-Z]*\) [A-Z\"'])|(?<=[a-z0-9)][.;:]) (?=[A-Z][a-z]+ )")
ITEM = re.compile(r"(?<=[;:,\-]) (?=\([a-z]{1,4}\) )")
NUM = re.compile(r"^\s*\(\d+[A-Z]*\)\s*")


def units(text):
    out, p = [], 0
    for m in list(CUT.finditer(text)) + [None]:
        e = m.start() if m else len(text)
        seg = text[p:e]
        if len(seg.split()) > 400:
            q = p
            for m2 in list(ITEM.finditer(seg)) + [None]:
                e2 = p + (m2.start() if m2 else len(seg))
                out.append((q, e2))
                q = e2 + (len(m2.group()) if m2 else 0)
        else:
            out.append((p, e))
        p = e + (len(m.group()) if m else 0)
    return [(s, e) for s, e in out if re.search(r"[a-z]{3}", text[s:e])]


def passages():
    """Step 1. Every unit of an earlier version whose words (clause number aside) are not in today's article, read once."""
    V = load_versions()
    P = {}
    for art, a in V.items():
        today = core(a["today"] or "")
        vs = versions(a)
        for (d, text, acts), (f, t) in zip(vs, spans(vs)):
            if t is not None and t < f:
                continue
            us = units(text)
            for j, (s, e) in enumerate(us):
                u = text[s:e].strip()
                key = core(NUM.sub("", u))
                if len(key) < 12 or key in today:
                    continue
                k = (art, key)
                if k not in P:
                    before = text[us[j - 1][0]:us[j - 1][1]].strip() if j else ""
                    P[k] = {"art": art, "title": a["title"], "text": u, "when": [],
                            "before": " ".join(before.split()[-60:])}
                P[k]["when"].append([f, t])
    out = []
    for i, p in enumerate(sorted(P.values(), key=lambda p: (p["when"][0][0], p["art"]))):
        p["when"] = merge(p["when"])
        p["id"] = f"p{i:04d}"
        p["words"] = len(p["text"].split())
        out.append(p)
    # drop passages wholly contained in a longer passage of the same article that stood on the same days
    by_art = defaultdict(list)
    for p in out:
        by_art[p["art"]].append(p)
    keep = []
    for p in out:
        c = core(p["text"])
        if any(o is not p and len(o["text"]) > len(p["text"]) and c in core(o["text"]) and o["when"] == p["when"] for o in by_art[p["art"]]):
            continue
        keep.append(p)
    CACHE.mkdir(parents=True, exist_ok=True)
    json.dump(keep, open(CACHE / "passages.json", "w", encoding="utf8"), ensure_ascii=False, indent=0)
    print(f"{len(keep)} passages, {sum(p['words'] for p in keep)} words, {len(set(p['art'] for p in keep))} articles")


PROMPT = """You are reading rules out of provisions of the Constitution of India that were in force at some time since 1950
but are no longer in its text. Each passage below is one clause, proviso, Explanation or sentence of an earlier version of
an article, with the dates it stood. "Context" is the words just before it, for understanding only: never quote from it.

Read every rule in each passage, the way the reading instructions below say. Output ONLY one JSON object, nothing else:
{"p0001": [rule, ...], "p0002": [...], ...}  with a key for every passage id given (an empty list only if the passage
holds no rule at all, e.g. a bare heading or a fragment of a list with nothing to read).

Each rule: {"k": kind, "who": actor, "to": actor (optional), "what": "...", "if": [...], "unless": [...], "when": "...",
"num": [number, "unit"], "q": "..."}  (if/unless/when/num/to only where they apply).

`q` MUST be copied character for character from that passage's own text (not from Context, not from memory of today's
Constitution): one unbroken stretch, usually 6 to 40 words. Do not fix spelling, punctuation or spacing, do not drop or add
words, no ellipses. Where a passage differs from today's Constitution by a few words, make sure the quotation of the rule
that rests on them includes those words.

Actors: use exactly one of the names in the list below. Two offices that no longer exist may also be used:
"Rajpramukh" (head of a Part B State) and "Rulers of Indian States" (Rulers of former Indian States: privy purses, rights,
privileges). "House of the People" is "Lok Sabha"; "Council of States" is "Rajya Sabha"; a Chief Commissioner or
Lieutenant-Governor of a Part C State is "Union territory administrator"; the Government of India is "Union Government";
a Part B State's government is "State Government".

READING INSTRUCTIONS
"""


def batches(limit=3000):
    P = json.load(open(CACHE / "passages.json", encoding="utf8"))
    rr = (ROOT / "docs" / "reading-rules.md").read_text("utf8")
    rr = rr[rr.index("## Fields"):rr.index("## Coverage")]
    rr = rr.replace("| `q` | the exact words the rule rests on, copied from the article:", "| `q` | the exact words the rule rests on, copied from the passage:")
    out, cur, n = [], [], 0
    for p in sorted(P, key=lambda p: (p["art"].zfill(6), p["when"][0][0])):
        if cur and n + p["words"] > limit:
            out.append(cur); cur, n = [], 0
        cur.append(p); n += p["words"]
    out.append(cur)
    d = CACHE / "batches"
    d.mkdir(exist_ok=True)
    for i, b in enumerate(out):
        body = []
        for p in b:
            when = "; ".join(f"{f} to {t or 'today'}" for f, t in p["when"])
            body.append(f"=== {p['id']}  article {p['art']} ({p['title']}), in force {when}\n"
                        + (f"Context: ...{p['before']}\n" if p["before"] else "") + f"Passage: {p['text']}\n")
        (d / f"b{i:03d}.txt").write_text(PROMPT + rr + "\nPASSAGES\n\n" + "\n".join(body), encoding="utf8")
        (d / f"b{i:03d}.ids").write_text(" ".join(p["id"] for p in b), encoding="utf8")
    print(f"{len(out)} batches")


# ---------------------------------------------------------------- checking the readings

def ws(s):
    return " ".join(s.split())


def parse(path):
    """The JSON object in a relay output file, or None."""
    t = path.read_text("utf8", errors="replace")
    a, b = t.find("{"), t.rfind("}")
    if a < 0 or b < a:
        return None
    try:
        return json.loads(t[a:b + 1])
    except ValueError:
        return None


def problems(r, p):
    bad = []
    if not isinstance(r, dict):
        return ["not an object"]
    if r.get("k") not in KINDS:
        bad.append(f"kind {r.get('k')!r} is not one of the kinds")
    for key in ("who", "to"):
        if key in r and r[key] not in ACTORS + OLD_ACTORS:
            bad.append(f"{key} {r[key]!r} is not an actor on the list")
    if "who" not in r and r.get("k") not in ("definition", "effect", "creation", "override", "saving", "limit", "procedure", "goal"):
        bad.append("needs `who`")
    if not r.get("what") or len(str(r["what"]).split()) > 22:
        bad.append("`what` missing or too long")
    if "num" in r and not (isinstance(r["num"], list) and len(r["num"]) == 2 and isinstance(r["num"][0], (int, float))):
        bad.append("num must be [number, unit]")
    q = r.get("q")
    if not isinstance(q, str) or len(q.split()) < 2:
        bad.append("`q` missing or too short")
    elif ws(q) not in ws(p["text"]):
        bad.append("`q` is not copied exactly from the passage text")
    return bad


def check():
    """Collect the readings: first answers from out/bNNN.out, corrections from out/rNNN.out. Write readings.json,
    dropped.json, and retry prompts for whatever still fails and has not yet been re-asked."""
    P = {p["id"]: p for p in json.load(open(CACHE / "passages.json", encoding="utf8"))}
    good, fails, missing, unparsed = defaultdict(list), [], [], []
    for f in sorted((CACHE / "batches").glob("b*.ids")):
        ids = f.read_text().split()
        out = CACHE / "out" / (f.stem + ".out")
        d = parse(out) if out.exists() else None
        if d is None:
            unparsed.append(f.stem)
            continue
        for pid in ids:
            if pid not in d:
                missing.append(pid)
                continue
            for r in d[pid] or []:
                bad = problems(r, P[pid])
                (fails.append({"pid": pid, "rule": r, "errors": bad}) if bad else good[pid].append(r))
    retried = {}  # pid -> corrected rules
    for f in sorted((CACHE / "out").glob("r*.out")):
        d = parse(f) or {}
        for pid, rs in d.items():
            retried.setdefault(pid, []).extend(rs or [])
    asked = set()
    for f in sorted((CACHE / "batches").glob("r*.ids")):
        asked |= set(f.read_text().split())
    dropped, again, fixed = [], [], Counter()
    for pid, rs in retried.items():
        for r in rs:
            bad = problems(r, P[pid]) if pid in P else ["unknown passage"]
            if bad:
                dropped.append({"pid": pid, "rule": r, "errors": bad, "after": "retry"})
            else:
                good[pid].append(r); fixed[pid] += 1
    for x in fails:
        if x["pid"] not in asked:
            again.append(x)
        elif fixed[x["pid"]] > 0:
            fixed[x["pid"]] -= 1          # a valid correction came back for this passage
        else:
            dropped.append({**x, "after": "first answer, no valid correction"})
    for pid in missing:
        if pid in asked:
            continue
        again.append({"pid": pid, "rule": None, "errors": ["no answer for this passage"]})
    # dedupe identical rules within a passage
    readings = {}
    for pid, rs in good.items():
        seen, keep = set(), []
        for r in rs:
            key = (r["k"], r.get("who"), core(r["q"]))
            if key not in seen:
                seen.add(key); keep.append(r)
        readings[pid] = keep
    json.dump(readings, open(CACHE / "readings.json", "w", encoding="utf8"), ensure_ascii=False, indent=0)
    json.dump(dropped, open(CACHE / "dropped.json", "w", encoding="utf8"), ensure_ascii=False, indent=1)
    json.dump({"passages": list(P.values()), "readings": readings, "dropped": dropped}, open(READ, "w", encoding="utf8"),
              ensure_ascii=False, separators=(",", ":"))
    if again:
        n = len(list((CACHE / "batches").glob("r*.ids")))
        by = defaultdict(list)
        for x in again:
            by[x["pid"]].append(x)
        body = []
        for pid, xs in by.items():
            p = P[pid]
            body.append(f"=== {pid}  article {p['art']} ({p['title']})\n" + (f"Context: ...{p['before']}\n" if p["before"] else "")
                        + f"Passage: {p['text']}\n" + "".join(
                            f"Rejected: {json.dumps(x['rule'], ensure_ascii=False)}\nError: {'; '.join(x['errors'])}\n" if x["rule"] else
                            "Error: no rules were given for this passage; read it.\n" for x in xs))
        rr = (ROOT / "docs" / "reading-rules.md").read_text("utf8")
        rr = rr[rr.index("## Fields"):rr.index("## Coverage")]
        head = PROMPT.replace('Output ONLY one JSON object', 'Some readings below were rejected by a script, with the error. Give corrected rules '
                              'for each rejected one (the same rule, fixed), or read the passage if none was given. Output ONLY one JSON object')
        (CACHE / "batches" / f"r{n:03d}.txt").write_text(head + rr + "\nPASSAGES\n\n" + "\n".join(body), encoding="utf8")
        (CACHE / "batches" / f"r{n:03d}.ids").write_text(" ".join(by), encoding="utf8")
        print(f"retry prompt r{n:03d}: {len(by)} passages, {len(again)} items")
    nr = sum(len(v) for v in readings.values())
    print(f"{nr} rules accepted from {len(readings)} passages; {len(fails)} failed first time, {len(dropped)} dropped; "
          f"unparsed {unparsed}; missing {len(missing)}")


# ---------------------------------------------------------------- building data/powers.json

def label(acts):
    acts = sorted(set(acts), key=lambda x: (isinstance(x, str), str(x).zfill(4)))
    if any(isinstance(a, int) for a in acts):   # "Constitutiton (Seventh Amendment) Act, 1956" beside 7
        acts = [a for a in acts if not (isinstance(a, str) and "Amendment) Act" in a)]
    acts = ["Differences of the official print from the Acts as enacted (not an amendment)" if a == "PRINT" else a for a in acts]
    return ", ".join(f"{a}{'st' if a % 10 == 1 and a % 100 != 11 else 'nd' if a % 10 == 2 and a % 100 != 12 else 'rd' if a % 10 == 3 and a % 100 != 13 else 'th'} Amendment"
                     if isinstance(a, int) else str(a) for a in acts)


def coremap(text):
    """core(text), and for each unit of the text the (start, end) of its letters in core(text)."""
    pre, n = [], 0
    for c in text:
        pre.append(n)
        if c.isascii() and re.match(r"[a-z0-9()]", c.lower()):
            n += 1
    pre.append(n)
    return core(text), [(pre[s], pre[e]) for s, e in units(text)]


def build():
    V = load_versions()
    saved = json.load(open(READ, encoding="utf8"))
    P, readings = {p["id"]: p for p in saved["passages"]}, saved["readings"]
    rules = []
    for f in sorted((ROOT / "data" / "rules").glob("*.json")):
        d = json.load(open(f, encoding="utf8"))
        for i, r in enumerate(d["rules"]):
            rules.append({**r, "art": d["art"], "src": "today", "id": f"{d['art']}#{i}"})
    stats = Counter()
    for pid in sorted(readings):
        art = P[pid]["art"]
        for i, r in enumerate(readings[pid]):
            # a past rule stands only while its passage stands; rules quoting words that survive today are then
            # shadowed by today's reading of the same words (below)
            rules.append({**r, "art": art, "src": "past", "id": f"{pid}#{i}", "passage": pid,
                          "pcore": core(NUM.sub("", P[pid]["text"]))})
    by_art = defaultdict(list)
    for r in rules:
        by_art[r["art"]].append(r)

    # per article, per version: which rules stand, which are counted
    change_dates, acts_on = set(), defaultdict(set)
    counted_at = {}   # art -> [(from, set of counted rule ids)]
    shadowed = Counter()
    R = {r["id"]: r for r in rules}
    for art, a in V.items():
        vs = versions(a)
        sp = spans(vs)
        rs = by_art.get(art, [])
        for r in rs:
            r["iv"] = []
        seq = []
        for (d, text, acts), (f, t) in zip(vs, sp):
            if t is not None and t < f:
                continue
            if d != START:
                change_dates.add(d)
                acts_on[d].update(acts)
            C, U = coremap(text)
            loc = {}
            for r in rs:
                if r["src"] == "past":
                    kp = C.find(r["pcore"])
                    k = C.find(core(r["q"]), kp) if kp >= 0 else -1
                    if k > kp + len(r["pcore"]):
                        k = -1
                else:
                    k = C.find(core(r["q"]))
                if k >= 0 and core(r["q"]):
                    e = k + len(core(r["q"]))
                    u = next((j for j, (x, y) in enumerate(U) if x <= k < y), -1)
                    loc[r["id"]] = (k, e, u)
                    r["iv"].append([f, t])
            ids = set()
            T = [r for r in rs if r["src"] == "today" and r["id"] in loc]
            H = [r for r in rs if r["src"] == "past" and r["id"] in loc]
            for r in T:
                ids.add(r["id"])
            reps = []
            for h in H:
                k, e, u = loc[h["id"]]
                same = lambda o, unit: o["k"] == h["k"] and o.get("who") == h.get("who") and (
                    loc[o["id"]][0] < e and k < loc[o["id"]][1] or (unit and loc[o["id"]][2] == u))
                if any(same(o, True) for o in T):
                    shadowed["a past rule standing beside today's rule for the same clause, kind and holder"] += 1
                    continue
                if any(same(o, False) for o in reps):
                    shadowed["two past readings of overlapping words"] += 1
                    continue
                reps.append(h)
                ids.add(h["id"])
            seq.append((f, ids))
            for r in rs:
                if r["id"] in ids:
                    r.setdefault("civ", []).append([f, t])
        counted_at[art] = seq
        for r in rs:
            r["iv"] = merge(r["iv"])
    dates = [START] + sorted(d for d in change_dates if START < d <= END)

    def ids_on(art, d):
        cur = set()
        for f, ids in counted_at[art]:
            if f <= d:
                cur = ids
        return cur

    def tally(idset):
        g, a = defaultdict(Counter), defaultdict(Counter)
        for i in idset:
            r = R[i]
            if r["k"] in COUNTED and r.get("who"):
                g[group(r["who"])][r["k"]] += 1
                a[r["who"]][r["k"]] += 1
        return g, a

    current = {art: ids_on(art, START) for art in V}
    series, changes = [], []
    prev_g = None
    for d in dates:
        before = dict(current)
        for art in V:
            current[art] = ids_on(art, d)
        allids = set().union(*current.values())
        g, a = tally(allids)
        series.append({"date": d, "acts": label(acts_on[d]) if d != START else "adopted",
                       "groups": {G: {k: g[G][k] for k in COUNTED} for G in list(GROUPS) + ["Others"]},
                       "actors": {x: dict(a[x]) for x in sorted(a)}})
        if prev_g is not None:
            added = set().union(*(current[x] - before[x] for x in V))
            gone = set().union(*(before[x] - current[x] for x in V))
            for G in list(GROUPS) + ["Others"]:
                for k in COUNTED:
                    delta = g[G][k] - prev_g[G][k]
                    if not delta:
                        continue
                    pool = [R[i] for i in (added if delta > 0 else gone) if R[i]["k"] == k and group(R[i].get("who", "")) == G and R[i].get("who")]
                    pool.sort(key=lambda r: (r["src"] != "past", -len(r["q"])))
                    ex = pool[0] if pool else None
                    changes.append({"date": d, "amendment": series[-1]["acts"], "actor": G, "kind": k, "change": delta,
                                    "added": sum(1 for i in added if R[i]["k"] == k and R[i].get("who") and group(R[i]["who"]) == G),
                                    "removed": sum(1 for i in gone if R[i]["k"] == k and R[i].get("who") and group(R[i]["who"]) == G),
                                    "example": ex and {"art": ex["art"], "who": ex["who"], "what": ex["what"], "q": ex["q"]}})
        prev_g = g
    changes = [c for c in changes if "PRINT" not in acts_on[c["date"]] and c["actor"] != "Others"]
    changes.sort(key=lambda c: (-abs(c["change"]), c["date"]))
    first, last = series[0]["groups"], series[-1]["groups"]
    out = {
        "about": "Rules on each main actor in the text of the Constitution of India, on every date its text changed, 1950-01-26 to "
                 f"{END}. Counts of clauses read as rules (tools/powers.py), not a measure of real-world power. Rules for today's "
                 "text are data/rules; rules for text since removed were read from the removed passages and checked to quote them exactly.",
        "kinds": COUNTED,
        "groups": {G: xs for G, xs in GROUPS.items()} | {"Others": "every other actor"},
        "series": series,
        "net": {G: {k: last[G][k] - first[G][k] for k in COUNTED} for G in first},
        "biggest": changes[:25],
        "rules": [{"id": r["id"], "art": r["art"], "src": r["src"], "k": r["k"], "who": r.get("who"), "what": r["what"], "q": r["q"],
                   "iv": r["iv"], **({"passage": r["passage"], "counted": merge(r.get("civ", []))} if r["src"] == "past" else {})}
                  for r in rules],
        "stats": {"today rules": sum(r["src"] == "today" for r in rules), "past rules": sum(r["src"] == "past" for r in rules),
                  "today rules never found in their article": sum(1 for r in rules if r["src"] == "today" and not r["iv"]),
                  **stats, **shadowed},
    }
    json.dump(out, open(ROOT / "data" / "powers.json", "w", encoding="utf8"), ensure_ascii=False, separators=(",", ":"))
    print(json.dumps(out["stats"], indent=1))
    print(f"{len(series)} dates; data/powers.json written")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "build"
    {"passages": passages, "prompts": batches, "check": check, "build": build}[cmd]()
