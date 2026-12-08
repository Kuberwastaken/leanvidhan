"""Build the static site into site/dist. No server, no tracking, no outside requests.

  python site/build.py            then: python -m http.server -d site/dist

Every page is real HTML with its content in it. Scripts add the moving parts.
"""

import html, json, os, re, shutil, sys
from collections import Counter, defaultdict
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
SITE, OUT, DATA = ROOT / "site", ROOT / "site" / "dist", ROOT / "data"
sys.path.insert(0, str(ROOT / "tools"))
from fetch import ordinal
from gen_lean import article as lean_article
from rules import find, lines
import library

REPO = "https://github.com/Kuberwastaken/leanvidhan/blob/main/"
PDF = "https://www.legislative.gov.in/static/uploads/2025/07/c9fe9c9b6840524844316f74bb1c556c.pdf"
E = lambda s: html.escape(str(s), quote=True)
J = lambda n: json.load(open(DATA / n, encoding="utf8"))
ERA = lambda s: 6 if not isinstance(s, int) else 1 if s <= 36 else 2 if s <= 42 else 3 if s <= 44 else 4 if s <= 79 else 5
MONTH = "January February March April May June July August September October November December".split()
day = lambda d: f"{int(d[8:10])} {MONTH[int(d[5:7]) - 1]} {d[:4]}"
nth = lambda n: f"{n}{'th' if 10 < n % 100 < 14 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"
def rule_head(r):
    who = r.get("who") if r.get("who") not in (None, "Other", "No one named") else ""
    if r["k"] in KIND:
        return f'<b>{E(who or "Others")}</b> <i class="m m-{r["k"]}">{KIND[r["k"]]}</i>'
    return f'<i class="m m-{r["k"]}">{NAMED[r["k"]]}{"" if who else ":"}</i>' + (f' <b>{E(who)}:</b>' if who else "")


NAV = [("law", "The law"), ("time", "Time"), ("ask", "Ask"), ("write", "Write"), ("bills", "Bills"), ("cases", "Cases"), ("faults", "Faults"), ("proofs", "Proofs")]
RUN = """<h3>Run it yourself</h3><pre class="lean"><code>git clone https://github.com/Kuberwastaken/leanvidhan &amp;&amp; cd leanvidhan
lake build            # everything; core Lean, no Mathlib
bash tools/audit.sh   # no sorry, only the standard axioms</code></pre>"""
BASE = "https://leanvidhan.kuber.studio/"
OPEN = os.environ.get("LEANVIDHAN_OPEN") == "true"  # is the repository public? If not, nothing links to it
KIND = {"duty": "must", "ban": "must not", "power": "may"}  # the rest are named, not conjugated
NAMED = {"right": "Right", "immunity": "Immunity", "definition": "Meaning", "creation": "Creation", "qualification": "Who qualifies", "limit": "Limit", "procedure": "Procedure", "effect": "Effect", "override": "Override", "goal": "Goal", "saving": "Saving"}


def page(path, title, body, desc="", script="", cls="", here=None):
    depth = len(path.split("/")) if path else 0
    up = "../" * depth or "./"
    here = here or path.split("/")[0]
    nav = "".join(f'<a href="{up}{k}/"{" aria-current=page" if k == here else ""}>{v}</a>' for k, v in NAV)
    body = re.sub(re.escape(REPO) + r"Leanvidhan/([\w/]+)\.lean(#L\d+)?", lambda m: f"{up}lean/{m[1]}/{m[2] or ''}", body)
    body = re.sub(re.escape(REPO) + r"docs/([\w-]+)\.md", rf"{up}docs/\1/", body)
    body = re.sub(re.escape(REPO) + r"(data/(?:history|rules)/)", rf"{up}\1", body)
    assert OPEN or REPO not in body, path
    t = f"{title} · Leanvidhan" if title != "Leanvidhan" else title
    out = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(t)}</title>
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="{BASE}{path + "/" if path else ""}">
<meta property="og:type" content="website"><meta property="og:url" content="{BASE}{path + "/" if path else ""}"><meta name="twitter:card" content="summary_large_image">
<meta property="og:title" content="{E(t)}"><meta property="og:description" content="{E(desc)}"><meta property="og:image" content="{BASE}card.png">
<link rel="icon" href="{up}icon.svg">
<link rel="stylesheet" href="{up}fonts.css">
<link rel="stylesheet" href="{up}style.css">
</head>
<body class="{cls}" data-up="{up}">
<a class="skip" href="#main">Skip to the page</a>
<div class="top w"><a class="brand" href="{up}">Leanvidhan</a><button id="sb" class="sb" aria-label="Search">Search</button><nav aria-label="Sections">{nav}</nav></div>
<main id="main">
{body}
</main>
<footer><div class="w foot"><p>Not an official text and not legal advice. The official text is at <a href="https://www.legislative.gov.in">legislative.gov.in</a>. A proof here is about words: it does not say what a court would hold.</p>
<p><a href="{up}learn/">Learn</a> <a href="{up}sources/">Sources</a> <a href="{up}lean/">The Lean</a>{' <a href="https://github.com/Kuberwastaken/leanvidhan">GitHub</a>' if OPEN else ''}</p></div></footer>
{''.join(f'<script type="module" src="{up}{x}"></script>' for x in script.split() + ["search.js"])}
</body>
</html>
"""
    f = OUT / path / "index.html" if path else OUT / "index.html"
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(out, "utf8", newline="\n")


def badge(g):
    return f'<span class="g g-{g}">{ {"proved": "Proved in Lean", "mechanical": "Found by script", "official": "The edition says so", "read": "Found by reading"}[g] }</span>'


class Site:
    def __init__(s):
        s.V = json.load(open(ROOT / "build" / "versions.json", encoding="utf8"))
        s.T = {r["id"]: r for r in map(json.loads, open(DATA / "today.jsonl", encoding="utf8")) if "words" in r}
        s.heads = [json.loads(l) for l in open(DATA / "today.jsonl", encoding="utf8")]
        s.faults, s.refs, s.sum = J("faults.json"), J("references.json"), J("summary.json")
        s.thm, s.charter, s.agree, s.runs = J("theorems.json"), J("charter.json"), J("agree.json"), J("lean_runs.json")
        s.central, s.attempts, s.man = J("central.json"), J("attempts.json"), J("MANIFEST.json")
        s.rules = {f.stem: json.load(open(f, encoding="utf8"))["rules"] for f in (DATA / "rules").glob("*.json")}
        s.acts = {}
        for a in map(json.loads, open(DATA / "acts.jsonl", encoding="utf8")):
            m = re.search(r"Amendment\s*\)\s*Act,? ?((?:19|20)\d\d)", a["words"], re.I)
            s.acts[a["n"]] = {"y": int(m[1]) if m else None, "file": a["file"], "grade": a["grade"]}
        for n in map(json.loads, open(DATA / "notes.jsonl", encoding="utf8")):
            for m in re.finditer(r"Constitution \(([\w -]+) Amendment\)\s*Act,? ?(\d{4})", n["text"]):
                s.acts[ordinal(m[1])]["y"] = int(m[2])
        s.url = {m["file"]: m for m in s.man}
        s.in_refs, s.out_refs = defaultdict(list), defaultdict(list)
        for r in s.refs["resolved_today"]:
            s.out_refs[r["from"]].append(r)
            s.in_refs[r["to"]].append(r)
        s.part = {}
        for h in s.heads:
            if h["id"].startswith("#PART"):
                t = re.sub(r"[\[\]]|\*+", "", h["head"]).strip()
                m = re.match(r"PART ([IVX]+[AB]?)\s*(.*)", t)
                s.part[m[1]] = m[2].title().replace(" Of ", " of ").replace(" The ", " the ").replace(" And ", " and ").replace(" In ", " in ").replace(" To ", " to ") if m[2] else ""
        s.part.update({"I": "The Union and Its Territory", "III": "Fundamental Rights", "VI": "The States", "VII": "The States in Part B of the First Schedule (omitted)", "VIII": "The Union Territories", "XIV": "Services under the Union and the States",
                       "XXI": "Temporary, Transitional and Special Provisions", "XXII": "Short Title, Commencement, Authoritative Text in Hindi and Repeals", "XIII": "Trade, Commerce and Intercourse within the Territory of India"})

    who = lambda s, a: (f'{nth(a)} Amendment{", " + str(s.acts[a]["y"]) if s.acts[a]["y"] else ""}' if isinstance(a, int) else "the 2026 print" if a == "PRINT" else str(a))
    title = lambda s, a: "Preamble" if a == "PREAMBLE" else f"Article {a}"

    # ------------------------------------------------------------ data for the scripts
    def data(s):
        arts = [{"id": a, "t": v["title"], "p": v["part"], "a": v["adopted"], "n": v["notes"],
                 "o": [[o["e"]["act"], str(o["e"].get("sec") or ""), o["e"]["date"], o["op"], o.get("pos", 0), len(o.get("old") or ""), o.get("new") or "", o["e"].get("retro") or ""] for o in v["ops"]]} for a, v in s.V.items()]
        w = lambda n, x: (OUT / n).write_text(json.dumps(x, ensure_ascii=False, separators=(",", ":")), "utf8", newline="\n")
        w("data.json", {"acts": {n: a["y"] for n, a in s.acts.items()}, "arts": arts, "refs": {"good": len(s.refs["resolved_today"]), "broken": s.refs["broken"]}})
        w("law.json", {"law": {a: v["today"] for a, v in s.V.items()}, "titles": {a: v["title"] for a, v in s.V.items()}, "tests": s.charter})
        w("faults.json", s.faults)
        ids = [a for a in s.V if a != "PREAMBLE"]
        parts = []
        for i, a in enumerate(ids):
            if not parts or parts[-1][0] != s.V[a]["part"]:
                parts.append([s.V[a]["part"], i])
        w("refs.json", {"ids": ids, "titles": [s.V[a]["title"] for a in ids], "parts": parts, "good": [[r["from"], r["to"]] for r in s.refs["resolved_today"]], "bad": [r["from"] for r in s.refs["broken"] if not r["until"]]})
        w("bills.json", {k: {x: v[x] for x in ("title", "steps", "findings", "fell", "tests")} for k, v in s.agree["bills"].items()})
        w("attempts.json", s.attempts)
        c = s.central
        w("central.json", {"acts": {k: [v["t"], v["y"], v["in"]] for k, v in c["acts"].items()}, "edges": c["edges"], "stale": [{x: r[x] for x in ("act", "year", "by", "by_year", "by_sec", "sections", "acts", "enacted_after")} for r in c["stale"]]})
        k = "\n".join((ROOT / "Leanvidhan" / "Kernel" / f"{n}.lean").read_text("utf8") for n in ("Text", "Syntax", "History", "Cite", "Search"))
        k = re.sub(r"^import .*\n", "", k, flags=re.M)
        k = re.sub(r"/-!.*?-/\n?", "", k, flags=re.S)
        (OUT / "kernel.lean").write_text("import Lean\n" + re.sub(r"\n{3,}", "\n\n", k), "utf8", newline="\n")

    # ------------------------------------------------------------ the law
    def law(s):
        groups = defaultdict(list)
        for a in s.V:
            if a != "PREAMBLE":
                groups[s.V[a]["part"]].append(a)
        nf = Counter(f["art"] for f in s.faults["faults"] if f["art"])
        out = []
        for p, ids in groups.items():
            live = [a for a in ids if s.V[a]["today"]]
            cells = "".join(f'<a href="{a}/" class="{"off" if not s.V[a]["today"] else ""}{" ft" if nf[a] else ""}" title="{E(s.V[a]["title"])}">{a}</a>' for a in ids)
            out.append(f'<section class="part" id="part-{p}"><div><h2>Part {p}</h2><p>{E(s.part.get(p, ""))}</p><p class="k">{len(live)} in force, {sum(len(s.rules.get(a, [])) for a in ids)} rules</p></div><div class="cells">{cells}</div></section>')
        body = f"""<div class="w head"><h1>The whole law, in order</h1><p class="lede">Every provision of the Constitution has its own page: the words today and on any day since 1950, the rules read from them, the Lean that checks them, what refers to what, and the official page each came from.</p>
<div class="row"><a class="btn" href="PREAMBLE/">Read the Preamble</a><label class="find">Find an article <input id="q" type="search" placeholder="21, or speech, or Governor" autocomplete="off"></label></div><div id="hits" class="hits"></div></div>
<div class="w"><div id="map" class="fig"></div><p id="mapsay" class="mapsay" aria-live="polite"></p><p class="k">Every article in order, left to right, with the Parts below. Grey numbers in the list are no longer in force. A red mark means a fault is recorded there.</p></div>
<div class="w">{''.join(out)}</div>"""
        page("law", "The law", body, "Every article of the Constitution of India, with its history, its rules, its proofs and its sources.", "find.js map.js")
        ids = list(s.V)
        mods = {}
        for f in (ROOT / "Leanvidhan" / "Const").glob("*.lean"):
            for i, l in enumerate(f.read_text("utf8").split("\n"), 1):
                m = re.match(r"def (\w+) : Article", l)
                if m:
                    mods[m[1]] = (f"Leanvidhan/Const/{f.name}", i, f.stem)
        for i, a in enumerate(ids):
            s.one(a, ids[i - 1] if i else None, ids[i + 1] if i + 1 < len(ids) else None, mods)

    def one(s, a, prev, nxt, mods):
        v, t = s.V[a], s.V[a]["today"]
        pid = a.lower() if a == "PREAMBLE" else "a" + a
        rs = []
        for r in s.rules.get(a, []):
            p = find(t, r["q"])
            rs.append((p[0], p[1], r))
        rs.sort(key=lambda x: x[0])
        rows = []
        if t:
            for x, y in lines(t):
                mine = [(i, r) for i, (p, q, r) in enumerate(rs) if x <= p < y]
                txt, cur, marks = "", x, sorted({(rs[i][0], min(rs[i][1], y), i) for i, _ in mine})
                for p, q, i in marks:
                    if p < cur:
                        continue
                    txt += E(t[cur:p]) + f'<mark data-r="{i}">{E(t[p:q])}</mark>'
                    cur = q
                txt += E(t[cur:y])
                li = ""
                for i, r in mine:
                    extra = "".join(f'<span class="c">{w} {E("; ".join(r[k]) if isinstance(r[k], list) else r[k])}</span>' for k, w in (("if", "if"), ("unless", "unless"), ("when", "when")) if r.get(k))
                    num = f'<span class="c">{r["num"][0]:g} {E(r["num"][1])}</span>' if r.get("num") else ""
                    li += f'<li data-r="{i}">{rule_head(r)} {E(r["what"])}{" <span class=c>to " + E(r["to"]) + "</span>" if r.get("to") else ""}{extra}{num}</li>'
                rows.append(f'<div class="ln"><p class="law">{txt}</p><ul class="rl">{li}</ul></div>')
        hist, seen = "", set()
        if v["adopted"]:
            hist += f'<li><a href="../../time/#{a}@1950-01-26">26 January 1950</a><span><i class="e0"></i>As adopted</span></li>'
        for o in v["ops"]:
            e = o["e"]
            k = (str(e["act"]), e["date"])
            if k in seen:
                continue
            seen.add(k)
            src = ""
            if isinstance(e["act"], int) and s.acts[e["act"]]["file"] in {f.split("/")[-1] for f in s.url}:
                m = s.url["acts/" + s.acts[e["act"]]["file"]]
                src = f' <a class="k" href="{E(m["url"])}">the Act</a>'
            hist += f'<li><a href="../../time/#{a}@{e["date"]}">{day(e["date"])}</a><span><i class="e{ERA(e["act"])}"></i>{E(s.who(e["act"]))}{", s. " + E(e["sec"]) if e.get("sec") and e["act"] != "COURT" else ""}{src}</span></li>'
        hist = hist or "<li><span></span><span>Enacted, but never brought into force</span></li>"
        fl = "".join(f'<li><a href="../../faults/#f{f["id"]}">{E(f["head"])}</a> {badge(f["grade"])}</li>' for f in s.faults["faults"] if f["art"] == a or f.get("other") == a)
        ln = lambda r, k: f'<a href="../{r[k]}/" title="{E(s.V[r[k]]["title"])}">{r[k]}</a>'
        outs = ", ".join(dict.fromkeys(ln(r, "to") for r in s.out_refs[a]))
        ins = ", ".join(dict.fromkeys(ln(r, "from") for r in s.in_refs[a]))
        th = [x for x in s.thm if a in x["a"] and x["g"] not in ("Findings", "Refs")]
        thl = "".join(f'<li><a href="{REPO}{x["f"]}#L{x["l"]}"><code>{E(x["n"])}</code></a> {E(x["d"])}</li>' for x in th[:14])
        f, l, mod = mods[pid]
        src = lean_article(v)
        short = re.sub(r'law!"((?:[^"\\]|\\.){90})(?:[^"\\]|\\.)+"', r'law!"\1…"', src)
        pg = s.T[a]["pages"]
        body = f"""<div class="w head art"><p class="crumb"><a href="../">The law</a> / <a href="../#part-{v['part']}">Part {v['part']}, {E(s.part.get(v['part'], ''))}</a></p>
<h1>{E(s.title(a))}</h1><p class="lede">{E(v['title'] if a != 'PREAMBLE' else 'What the Constitution is for')}</p>
<div class="row">{f'<a class="btn" href="../{prev}/">{E(s.title(prev))}</a>' if prev else ''}{f'<a class="btn" href="../{nxt}/">{E(s.title(nxt))}</a>' if nxt else ''}<a class="btn" href="../../time/#{a}">See it change</a>{f'<a class="btn" href="../../write/#amend-{a}">Amend it</a>' if t else ''}</div></div>
<div class="w cols"><div>
{'<div class="two-h"><h2>The words</h2><h2>The rules in them</h2></div>' + ''.join(rows) if rows else '<h2>The words</h2><p class="gone">Not in force today. ' + ('Its last words: </p><p class="law">' + E(next((x for x in reversed([v['adopted']] + v['snaps']) if x), '')) + '</p>' if (v['adopted'] or v['ops']) else 'It was enacted but never brought into force.</p>')}
<h2>The Lean</h2><p>The kernel runs the edits from the 1949 text and checks that they end at today's. <a href="{REPO}{f}#L{l}">Whole file</a>.</p><pre class="lean"><code>{E(short)}

theorem {mod[0].lower() + mod[1:]}_ok : {mod[0].lower() + mod[1:]}.all Article.ok = true := by decide +kernel</code></pre>
</div><aside><h3>History</h3><ul class="hist">{hist}</ul>
{f'<h3>Faults</h3><ul class="plain">{fl}</ul>' if fl else ''}
{f'<h3>Refers to</h3><p>{outs}</p>' if outs else ''}{f'<h3>Referred to by</h3><p>{ins}</p>' if ins else ''}
{f'<h3>Theorems about it</h3><ul class="plain">{thl}</ul>' if thl else ''}
{'<h3>Notes</h3>' + ''.join(f'<p class="k">{E(n)}</p>' for n in v['notes']) if v['notes'] else ''}
<h3>Source</h3><p class="k"><a href="{PDF}#page={pg[0]}">Constitution of India, 1 May 2026, PDF page{'s' if pg[0] != pg[1] else ''} {pg[0]}{'–' + str(pg[1]) if pg[0] != pg[1] else ''}</a>. {'The 1949 text is collated from four early witnesses.' if v['adopted'] else ''} <a href="{REPO}data/history/{a}.json">History file</a>{f', <a href="{REPO}data/rules/{a}.json">rules file</a>' if t else ''}.</p></aside></div>"""
        page(f"law/{a}", f"{s.title(a)}{': ' + v['title'] if a != 'PREAMBLE' else ''}", body, f"{s.title(a)} of the Constitution of India, {v['title']}: its words, rules, history since 1950, proofs and sources.", "article.js", here="law")

    # ------------------------------------------------------------ bills
    STATUS = {
        "B132": ("Before the States", "Passed by the Lok Sabha on 1 December 2026, 363 to 166, and by the Rajya Sabha on 3 December, 177 to 65. It needs 14 of the 28 State legislatures; six were reported to have ratified by 8 December.",
                 [("Bill as passed by the Lok Sabha", "https://sansad.in/getFile/BillsTexts/LSBillTexts/PassedLoksabha/1581222026100519AM.pdf?source=legislation"), ("Ratification tracker", "https://delimitation.in/bills/132nd-amendment/")], "More seats, shared as they are now, and one-third of them for women", ["half-a-seat"]),
        "B131": ("Defeated", "Negatived in the Lok Sabha on 17 April 2026, 298 to 230. Two-thirds of those voting would have been 352.", [("Bill as introduced", "https://sansad.in/getFile/BillsTexts/LSBillTexts/Asintroduced/AS%20INTRO416202612944PM.pdf?source=legislation")], "The April attempt at more seats and women's reservation", ["half-a-seat"]),
        "B130": ("Before a Joint Committee", "Introduced in the Lok Sabha on 20 August 2025.", [("Bill as introduced", "https://prsindia.org/files/bills_acts/bills_parliament/2025/Constitution_(130th_Amendment)_Bill,2025.pdf")], "Ministers held in custody for thirty days lose office", ["thirty-days"]),
        "B129": ("Before a Joint Committee", "Introduced in the Lok Sabha on 17 December 2024.", [("Bill as introduced", "https://prsindia.org/files/bills_acts/bills_parliament/2024/Constitution_(One_Hundred_and_Twenty-Ninth_Amendment)_Bill,_2024.pdf")], "Simultaneous elections", ["five-years"]),
    }

    def alink(s, a):
        return f'<a href="../../law/{a}/">{E(a)}</a>' if a in s.V else f'{E(a)}, new'

    def bills(s):
        cards = ""
        for b in sorted(s.agree["bills"], reverse=True):
            r, (st, long, links, what, cases) = s.agree["bills"][b], s.STATUS[b]
            fell = set(r["fell"])
            dots = "".join(f'<i class="{"x" if t["n"] in fell else ""}" title="{E(t["d"])}"></i>' for t in s.charter)
            cards += f'<a class="bill" href="{b[1:]}/"><h2>{b[1:]}{nth(int(b[1:]))[-2:]}</h2><p class="lede">{E(what)}</p><p class="st">{E(st)}</p><div class="dots">{dots}</div><p class="k">{len(r["steps"])} clauses fit. {r["tests"] - len(fell)} of {r["tests"]} tests still hold.</p></a>'
            s.bill(b, r, st, long, links, what, cases)
        body = f"""<div class="w head"><h1>Bills, run like code</h1><p class="lede">Each clause is applied to the official text. If its words are not there, the bill does not compile. Then every test in the charter is asked of the Constitution the bill would leave behind.</p>
<div class="row"><a class="btn solid" href="../write/">Write your own</a></div></div><div class="w bills">{cards}</div>
<div class="band"><div class="w two"><div><h2>What a test is</h2><p>One line of Lean: a property the Constitution has today, asked of its words, answered by the kernel. There are {len(s.charter)} so far. A bill that makes one fall is not wrong. Changing a number of seats is the point of a bill about seats. What matters is the test nobody expected to fall.</p></div>
<div><pre class="lean"><code>/-- Articles 20 and 21 cannot be suspended even in an Emergency. -/
test life_survives_emergency :
  a359.speaks now law!"(except articles 20 and 21)"</code></pre><p><a href="{REPO}Leanvidhan/Charter.lean">All {len(s.charter)} tests</a></p></div></div></div>"""
        page("bills", "Bills", body, "Four live constitutional amendment bills applied to the official text, linted and tested.")

    def bill(s, b, r, st, long, links, what, cases):
        fell = set(r["fell"])
        rows = "".join(f'<tr><td class="nw">{E(x["sec"])}</td><td class="nw">{s.alink(x["id"])}</td><td>{E(" ".join(x["old"].split())[:260]) or "<i>nothing</i>"}</td><td>{E(" ".join(x["new"].split())[:420])}{"…" if len(x["new"]) > 420 else ""}</td></tr>' for x in r["steps"])
        sec, tests = None, ""
        for t in s.charter:
            if t["s"] != sec:
                tests += f"<h3>{E(t['s'])}</h3>"; sec = t["s"]
            tests += f'<p class="t {"x" if t["n"] in fell else "ok"}">{E(t["d"])}<code>{t["n"]}</code></p>'
        lint = "".join(f'<li><b>{E(f["kind"])}</b> {E(f["text"])}</li>' for f in r["findings"]) or "<li>Nothing: no reference left dangling, no phrase left behind, and none of these articles is on the proviso to article 368(2).</li>"
        cs = "".join(f'<a class="btn solid" href="../../cases/{c}/">{s.CASES[c][0]}</a>' for c in cases)
        body = f"""<div class="w head"><p class="crumb"><a href="../">Bills</a></p><h1>The {nth(int(b[1:]))} Amendment Bill</h1><p class="lede">{E(what)}</p><p><b>{E(st)}.</b> {E(long)} {' '.join(f'<a href="{E(u)}">{E(t)}</a>.' for t, u in links)}</p><div class="row">{cs}<a class="btn" href="../../write/#{b}">Open it in the workbench</a></div></div>
<div class="w stats"><div><b>{len(r['steps'])}</b>clauses, all of which fit the official text</div><div><b>{len(r['findings'])}</b>finding{'s' if len(r['findings']) != 1 else ''} from the linter</div><div><b>{len(fell)}</b>of {r['tests']} tests would no longer hold</div></div>
<div class="w"><h2>What it changes that has a test</h2><div class="tests">{tests}</div><h2>What the linter says</h2><ul class="plain">{lint}</ul>
<h2>Clause by clause</h2><div class="scroll"><table><thead><tr><th>Clause</th><th>Article</th><th>Takes out</th><th>Puts in</th></tr></thead><tbody>{rows}</tbody></table></div>
<h2>The articles as they would read</h2><div id="after" data-bill="{b}"></div>
<p><a href="{REPO}Leanvidhan/Bills/{b}.lean">The bill in Lean</a></p></div>"""
        page(f"bills/{b[1:]}", f"{nth(int(b[1:]))} Amendment Bill", body, f"{what}. {long}", "bill.js", here="bills")

    # ------------------------------------------------------------ faults
    def fault_page(s):
        F = s.faults["faults"]
        def item(f):
            q = ""
            if f.get("law") and f.get("print"):
                q = f'<div class="lp"><div><span class="k">The law</span><q class="l" data-d="{E(f["print"])}">{E(f["law"])}</q></div><div><span class="k">The 2026 edition</span><q data-d="{E(f["law"])}">{E(f["print"])}</q></div></div>'
            elif f.get("q"):
                q = f'<div class="lp"><div><q>{E(f["q"])}</q></div>' + (f'<div><span class="k">Article {f["other"]}</span><q>{E(f["other_q"])}</q></div>' if f.get("other") and f["other"] != f["art"] else "") + "</div>"
            meta = []
            if f.get("art"):
                meta.append(f'<a href="../law/{f["art"]}/">Article {f["art"]}</a>' if f["art"] in s.V else f'{E(f["art"].replace("S", "Schedule "))}')
            if f.get("bill"):
                meta.append(f'<a href="../bills/{f["bill"]}/">{nth(int(f["bill"]))} Amendment Bill</a>')
            elif f.get("page"):
                meta.append(f'<a href="{PDF}#page={f["page"]}">official PDF, page {f["page"]}</a>')
            if f.get("since") and f["kind"] != "repealed law cited":
                by = f.get("by")
                by = s.who(int(by)) if str(by).isdigit() else by
                meta.append(f'since {day(f["since"])}{", " + E(by) if by and by != "None" and by != "PRINT" else ""}' + (f', until {day(f["until"])}' if f.get("until") else ""))
            if f.get("thm"):
                x = next((x for x in s.thm if x["n"] == f["thm"]), None)
                meta.append(f'<a href="{REPO}{x["f"]}#L{x["l"]}"><code>{E(f["thm"])}</code></a>' if x else f'<code>{E(f["thm"])}</code>')
            return f'<article class="ft" id="f{f["id"]}" data-k="{E(f["kind"])}" data-fam="{f["family"]}" data-g="{f["grade"]}"><h3>{E(f["head"])}</h3><p class="mt"><span class="kd">{E(f["kind"])}</span>{badge(f["grade"])}{" ".join(f"<span>{m}</span>" for m in meta)}</p>{q}<p>{E(f["why"])}</p></article>'
        order = {"Logic": 0, "Print": 1, "Reference": 2, "Alignment": 3, "Grammar": 4, "Status": 5, "Apparatus": 6}
        G = {"proved": 0, "official": 1, "read": 2, "mechanical": 3}
        items = "".join(item(f) for f in sorted(F, key=lambda f: (order[f["family"]], -f.get("w", 0), G[f["grade"]], f["id"])))
        n = Counter(f["family"] for f in F)
        what = {"Logic": "the words ask for something that cannot be done, or undo themselves", "Print": "the official edition does not say what the Acts say", "Reference": "points at something that is not there",
                "Alignment": "two provisions meant as mirrors differ", "Grammar": "the sentence does not parse", "Status": "void, spent or never in force, and still printed", "Apparatus": "the footnotes are wrong or missing"}
        rej = "".join(f"<li>Article {r['art']}, {E(r['kind'])}: {E(r['why'])}</li>" for r in s.faults["rejected"])
        stale = sum(f.get("count", 0) for f in F)
        body = f"""<div class="w head"><h1>Everything found wrong</h1><p class="lede">{len(F)} faults in the Constitution, in bills to amend it, and in the Acts around it. Each says how it is known, when it began, and where to see it.</p></div>
<div class="w"><div id="stack" class="stack" aria-hidden="true"></div>
<div class="filters" id="filters"></div><p class="k" id="count" aria-live="polite"></p><div id="when-chart" class="fig short"></div></div>
<div class="w flist" id="flist">{items}</div>
<div class="band"><div class="w two"><div><h2>Seven families</h2><dl class="fam">{''.join(f'<dt>{k}, {n[k]}</dt><dd>{v}</dd>' for k, v in what.items())}</dl><p class="k">One entry can stand for many places. The {sum(f['kind'] == 'repealed law cited' for f in F)} repealed laws still cited are cited in {stale:,} sections.</p></div>
<div><h2>Four ways of knowing</h2><dl class="fam"><dt>{badge('proved')}</dt><dd>A theorem says it, and the kernel has checked the theorem.</dd><dt>{badge('mechanical')}</dt><dd>A script found it in the published text, and it is there to see.</dd><dt>{badge('official')}</dt><dd>The official edition says so in a footnote.</dd><dt>{badge('read')}</dt><dd>Found by reading the page against the Act or against the rest of the Constitution. Doubts raised while reading the rules are here only if a second reading agreed. A reading can be wrong.</dd></dl><h3>Looked at and turned down</h3><ul class="plain k">{rej}</ul></div></div></div>"""
        page("faults", "Faults", body, f"{len(F)} faults in the Constitution of India and around it, typed, dated and graded by how each is known.", "faults.js")

    # ------------------------------------------------------------ cases
    CASES = {
        "half-a-seat": ("Half of one seat", "The 132nd Amendment Bill gives every State and Union territory fifty per cent more seats. In 19 of the 36 that is not a whole number."),
        "the-raise": ("The raise that costs you money", "Earn ₹100 more than ₹12 lakh and pay ₹104 more tax. Proved for every income, along with the 13,21,528 at which it happens."),
        "five-years": ("The House that never gets five years again", "One early dissolution, and on the literal words of the simultaneous elections bill every later House is cut short too."),
        "thirty-days": ("Twenty-nine days in", "A Minister can spend 29 days of every 30 in custody, for ever, and never lose office under the 130th Amendment Bill."),
        "the-two-step": ("The two-step", "Gödel's way to undo a constitution was tried twice in India. A theorem says why the second answer had to be what it was."),
        "what-the-days-allowed": ("What the days allowed", "Claims about every day since 1950: when the right to life could be suspended, and when the Lok Sabha had six years."),
        "who-holds-what": ("Who holds what", "2,623 rules, sorted by who they bind and who they empower, and by which Parliament wrote them."),
        "1129-tries": ("1,129 tries", "Private members have brought 1,129 bills to amend the Constitution. None became law."),
        "the-old-codes": ("Laws that cite the dead", "1,668 sections of central Acts still point at laws that have been repealed."),
    }

    def cases(s):
        cards = "".join(f'<a class="case" href="{k}/"><div class="mini" data-mini="{k}"></div><h2>{E(t)}</h2><p>{E(d)}</p></a>' for k, (t, d) in s.CASES.items())
        page("cases", "Cases", f'<div class="w head"><h1>Cases</h1><p class="lede">Questions that can be settled, settled. Each starts from quoted law, says what it assumes, and ends in theorems you can check.</p></div><div class="w cases">{cards}</div>',
             "Case studies in formal law: tax, elections, custody, amendment and more.", "mini.js")
        frag = SITE / "cases"
        pts = {}
        for a, v in s.V.items():
            if a not in s.rules or not v["today"]:
                continue
            own, pos = [], 0
            runs = [[0, v["adopted"]]] if v["adopted"] else []
            for k, o in enumerate(v["ops"]):
                if o["op"] == "create":
                    runs = [[k + 1, o["new"]]]
                elif o["op"] == "omit":
                    runs = []
                else:
                    out, p, put = [], 0, False
                    for src, w in runs:
                        b = p + len(w)
                        if b <= o["pos"]:
                            out.append([src, w]); p = b; continue
                        if p < o["pos"]:
                            out.append([src, w[:o["pos"] - p]])
                        if not put:
                            out.append([k + 1, o["new"]]); put = True
                        if b > o["pos"] + len(o["old"]):
                            out.append([src, w[max(0, o["pos"] + len(o["old"]) - p):]])
                        p = b
                    if not put:
                        out.append([k + 1, o["new"]])
                    runs = [r for r in out if r[1]]
            for src, w in runs:
                own.append((pos, pos + len(w), 0 if src == 0 else ERA(v["ops"][src - 1]["e"]["act"])))
                pos += len(w)
            for r in s.rules[a]:
                i, _ = find(v["today"], r["q"])
                era = next(e for x, y, e in own if x <= i < y)
                pts.setdefault(r.get("who") or "No one named", []).append([r["k"], era, a, r["what"]])
        (OUT / "power.json").write_text(json.dumps(pts, ensure_ascii=False, separators=(",", ":")), "utf8", newline="\n")
        for k, (t, d) in s.CASES.items():
            f = frag / f"{k}.html"
            b = f.read_text("utf8") if f.exists() else ""
            body = f'<div class="w head"><p class="crumb"><a href="../">Cases</a></p><h1>{E(t)}</h1><p class="lede">{E(d)}</p></div>' + b.replace("{REPO}", REPO).replace("{PDF}", PDF)
            page(f"cases/{k}", t, body, d, "cases.js", cls="case-page", here="cases")

    # ------------------------------------------------------------ proofs and sources
    def proofs(s):
        groups = [("Kernel", "The foundation: what editing a text means"), ("Cases", "Cases"), ("Model", "The Constitution at work"), ("Tests", "Tests of the checker"), ("Charter", "The charter: tests asked of every bill"), ("Findings", "Where the print departs from the law"), ("Central", "Central Acts"), ("Refs", "References"), ("Const", "The history, Part by Part")]
        out = ""
        for g, t in groups:
            xs = [x for x in s.thm if x["g"] == g]
            if not xs:
                continue
            li = "".join(f'<li><a href="{REPO}{x["f"]}#L{x["l"]}"><code>{E(x["n"])}</code></a><span>{E(x["d"]) or "<code class=st>" + E(x["st"][:150]) + "</code>"}</span></li>' for x in xs)
            out += f'<details{" open" if g in ("Cases", "Tests") else ""}><summary><h3>{t}</h3><span class="k">{len(xs)}</span></summary><ul class="thms">{li}</ul></details>'
        S = s.sum
        body = f"""<div class="w head"><h1>How it is checked</h1><p class="lede">A proof assistant is a program that accepts only valid arguments. Here it is asked about law. This page says what was asked, how the checker itself was tested, and what is left to trust.</p></div>
<div class="w stats four"><div><b>{S['edits']}</b>edits replayed, from the 1949 text to the edition of 2026, in {S['provisions']} provisions</div><div><b>2,623</b>rules, each quoting its article, with no line skipped</div><div><b>{S['passages_proved_verbatim']}</b>inserted passages proved to be the words of the Act credited with them</div><div><b>{S['references_land']}</b>references proved to land</div></div>
<div class="band"><div class="w"><h2>Does the checker notice?</h2><p class="lede">A checker that accepts everything also accepts the truth. So each of the 710 edits was spoiled in up to five ways, and the kernel was asked about the result.</p><div id="mut" class="mut"></div>
<div class="two"><div><h3>2,955 of 2,974 rejected</h3><p>For every article in force, the kernel rejects every mutant. That is a theorem, <code>none_survive_in_force</code>.</p></div><div><h3>19 survived, and why</h3><p>All are in articles that have been omitted. There is no text of today to compare the end with, so a slip after the last cut goes unseen by the replay. Words an Act inserted are checked a second way, against the Act.</p></div></div></div></div>
<div class="w pad two"><div><h2>Two programs, one answer</h2><p>The bill language was written twice: in Lean, and in JavaScript for the <a href="../write/">workbench</a>. On all four bills here they accept the same clauses, report the same findings and fail the same tests. The JavaScript replay of all {s.agree['replayed']} edits ends at the same texts.</p><p>Then each clause was misquoted by one letter, {s.agree['spoiled']} ways in all. Every one was refused.</p></div>
<div><h2>What is proved, and what is not</h2><p>Proved: that the edits fit and lead where they should, that quotations are exact, that the stated consequences follow.</p><p>Not proved: that a date in the middle is right (it is as good as the footnote or Act it came from), or that a rule is a fair reading of its words.</p><p>The proofs use Lean's three standard axioms at most, and many use none. There is no <code>sorry</code> and no <code>native_decide</code>.</p></div></div>
<div class="band"><div class="w"><h2>Why it is fast</h2><div class="two"><div><p>A provision is stored as one natural number: its bytes, read in base 256. Lean's kernel does arithmetic on numbers of any size natively, so cutting a clause out of an article, or checking a quotation, is a division and a comparison.</p><p>One theorem, proved once, says that this arithmetic is text editing.</p></div><pre class="lean"><code>theorem splice_bytes (h : i + n ≤ t.len) (hn : new.Wf) :
    (t.splice i n new).bytes
      = t.bytes.take i ++ new.bytes ++ t.bytes.drop (i + n)</code></pre></div>
{RUN if OPEN else ''}</div></div>
<div class="w pad"><h2>Every theorem</h2><p>{len(s.thm)} theorems, citations and tests, besides those generated for each Act and each article's rules.</p>{out}</div>"""
        page("proofs", "Proofs", body, "How the Constitution was checked in Lean, how the checker was tested, and every theorem.", "proofs.js")

    def sources(s):
        grp = defaultdict(list)
        for m in s.man:
            g = "The Constitution" if m["file"].startswith("coi") else "Early texts" if m["file"].startswith("ia/") else "Amendment Acts" if m["file"].startswith("acts/") else "Bills" if m["file"].startswith("bills/") else "Tax" if m["file"].startswith("tax/") else "Central Acts" if m["file"].startswith("acts_central/") else "Other"
            grp[g].append(m)
        used = {a["file"] for a in s.acts.values()}
        out = ""
        for g in ("The Constitution", "Early texts", "Bills", "Tax", "Central Acts", "Other", "Amendment Acts"):
            if not grp[g]:
                continue
            rows = "".join(f'<tr><td><a href="{E(m["url"])}">{E(m["what"])}</a>{" <b class=k>read</b>" if m["file"].split("/")[-1] in used else ""}</td><td class="nw">{m["bytes"] // 1024:,} KB</td><td><code title="{m["sha256"]}">{m["sha256"][:16]}</code></td></tr>' for m in grp[g])
            t = f'<div class="scroll"><table><thead><tr><th>Document</th><th>Size</th><th>sha256</th></tr></thead><tbody>{rows}</tbody></table></div>'
            out += f'<h2 class="gap">{g}</h2>' + (f"<details><summary>{len(grp[g])} files. The Department holds several copies of some Acts, in different languages; <b>read</b> marks the one used.</summary>{t}</details>" if g == "Amendment Acts" else t)
        body = f"""<div class="w head"><h1>Where every word came from</h1><p class="lede">Each file was fetched from the address linked here and fingerprinted. If one is changed, the fingerprint will say so.</p></div><div class="w pad">{out}
<h2>What was not available</h2><p>The 37th Amendment is not in the Department's catalogue and was read from a mirror. The 103rd is there only in Malayalam, so its words come from today's print. The central Acts come from an open corpus built from India Code, which is a copy and stops at 2023.</p></div>"""
        page("sources", "Sources", body, "Every source document, with its publisher's address and fingerprint.")

    # ------------------------------------------------------------ fixed pages
    def fixed(s):
        sub = {"{FAULTS}": str(len(s.faults["faults"])), "{EDITS}": str(s.sum["edits"]), "{TESTS}": str(len(s.charter)), "{REPO}": REPO, "{THMS}": str(sum(x["k"] == "theorem" for x in s.thm)),
               "{BILLS}": "".join(f'<option value="{b}">{b[1:]}th Amendment Bill</option>'.replace("132th", "132nd").replace("131th", "131st") for b in sorted(s.agree["bills"], reverse=True))}
        for path, f, t, d, js, cls in (("", "home", "Leanvidhan", "The Constitution of India as checked code, and a language for writing law and testing what it changes.", "home.js", "home"),
                                  ("time", "time", "Time", "The whole Constitution on any day since 1950, coloured by who wrote the words.", "app.js", "time"),
                                  ("ask", "ask", "Ask the Constitution", "Type any words and see every day since 1950 on which the Constitution of India said them.", "ask.js", "askp"),
                                  ("learn", "learn", "Learn", "Write law in six small steps, checked as you type.", "learn.js", "write"),
                                  ("write", "write", "Write", "Write an amendment to the Constitution of India and see whether it fits, what it breaks and who must ratify it.", "write.js", "write")):
            b = (SITE / f"{f}.html").read_text("utf8")
            for k, v in sub.items():
                b = b.replace(k, v)
            page(path, t, b, d, js, cls)


def main():
    OUT.mkdir(exist_ok=True)
    for f in OUT.iterdir():
        shutil.rmtree(f) if f.is_dir() else f.unlink()
    s = Site()
    s.data()
    for f in list(SITE.glob("*.js")) + [SITE / "style.css", SITE / "fonts.css", SITE / "icon.svg"]:
        shutil.copy(f, OUT / f.name)
    shutil.copytree(SITE / "fonts", OUT / "fonts")
    shutil.copy(SITE / "card.png", OUT / "card.png")
    (OUT / "src").mkdir()
    for b in s.agree["bills"]:
        shutil.copy(ROOT / "Leanvidhan" / "Bills" / f"{b}.lean", OUT / "src" / f"{b}.lean")
    s.law(); s.bills(); s.fault_page(); s.cases(); s.proofs(); s.sources(); s.fixed()
    library.lean(page); library.guides(page)
    library.index(s, [(k, v[0], v[1]) for k, v in s.CASES.items()], OUT)
    for d in ("history", "rules"):
        shutil.copytree(DATA / d, OUT / "data" / d)
    page("404", "Not found", '<div class="w head pad"><h1>There is no such page</h1><p class="lede">The official edition has nine references like that.</p><div class="row"><a class="btn solid" href="/">Start again</a><a class="btn" href="/law/">Find an article</a></div></div>', "", here="none")
    (OUT / "404.html").write_text((OUT / "404" / "index.html").read_text("utf8").replace('"../', '"/').replace("data-up=\"/\"", 'data-up="/"'), "utf8")
    shutil.rmtree(OUT / "404")
    library.sitemap(OUT, BASE)
    n = len(list(OUT.rglob("index.html")))
    print(f"site/dist: {n} pages, {sum(f.stat().st_size for f in OUT.rglob('*') if f.is_file()) // 1024} KB")


if __name__ == "__main__":
    main()
