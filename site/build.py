"""Build the static site into site/dist. No server. The only outside requests are Google Tag Manager, for visit counts, and GitHub's star count, at most once an hour.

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
import explore, library, places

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


NAV = [("write", "Write a law"), ("explore", "Explore"), ("library", "Library"), ("docs", "Docs")]
RUN = """<h3>Run it yourself</h3><pre class="lean"><code>git clone https://github.com/Kuberwastaken/leanvidhan &amp;&amp; cd leanvidhan
lake build            # everything; core Lean, no Mathlib
bash tools/audit.sh   # no sorry, only the standard axioms</code></pre>"""
WIDE = {"write", "docs/learn", "docs/ask", "docs/faults"}
BASE = "https://leanvidhan.kuber.studio/"
OPEN = os.environ.get("LEANVIDHAN_OPEN") == "true"  # is the repository public? If not, nothing links to it


def stars():
    """The repository's star count when the site is built; search.js brings it up to date in the browser."""
    if not OPEN:
        return ""
    try:
        import urllib.request
        q = urllib.request.Request("https://api.github.com/repos/Kuberwastaken/leanvidhan", headers={"User-Agent": "leanvidhan-site", "Accept": "application/vnd.github+json"})
        n = json.load(urllib.request.urlopen(q, timeout=10))["stargazers_count"]
        return "" if not n else f"{n / 1000:.1f}k".replace(".0k", "k") if n >= 1000 else str(n)
    except Exception:
        return ""


STARS = stars()
GH = ('<a class="gh" href="https://github.com/Kuberwastaken/leanvidhan" aria-label="Leanvidhan on GitHub: star it" title="Star it on GitHub">'
      '<svg class="ghm" viewBox="0 0 16 16" aria-hidden="true"><path d="M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64-.18 1.32-.27 2-.27.68 0 1.36.09 2 .27 1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.013 8.013 0 0 0 16 8c0-4.42-3.58-8-8-8z"/></svg>'
      '<svg class="ghs" viewBox="0 0 16 16" aria-hidden="true"><path d="M8 .9l2.2 4.6 5 .7-3.6 3.5.9 5L8 12.3l-4.5 2.4.9-5L.8 6.2l5-.7z"/></svg>'
      '<span>Star</span>' + (f'<b>{STARS}</b>' if STARS else '') + '</a>') if OPEN else ""
KIND = {"duty": "must", "ban": "must not", "power": "may"}  # the rest are named, not conjugated
NAMED = {"right": "Right", "immunity": "Immunity", "definition": "Meaning", "creation": "Creation", "qualification": "Who qualifies", "limit": "Limit", "procedure": "Procedure", "effect": "Effect", "override": "Override", "goal": "Goal", "saving": "Saving"}


# what a page needs at once, so the browser fetches it with the page instead of after its scripts
PRE = {"home.js": '<link rel="preload" href="@hero.webp" as="image">' + "".join(f'\n<link rel="preload" href="@{f}" as="fetch" crossorigin>' for f in ("data.json", "spans.json", "intro.json"))
       + "".join(f'\n<link rel="modulepreload" href="@{f}">' for f in ("home.js", "viz.js", "weave.js", "strip.js", "graphs.js", "figures.js", "ideas.js", "float.js", "engine.js", "editor.js", "play.js", "leanfile.js"))}


def page(path, title, body, desc="", script="", cls="", here=None):
    """A page. `path` and the links in `body` may use the short names of places.py."""
    new = places.move(path)
    up = "../" * len([x for x in new.split("/") if x]) or "./"
    body = re.sub(re.escape(REPO) + r"Leanvidhan/([\w/]+)\.lean(#L\d+)?", lambda m: "@@/lean/" + m[1] + "/" + (m[2] or ""), body)
    body = re.sub(re.escape(REPO) + r"docs/([\w-]+)\.md", r"@@/docs/\1/", body)
    body = re.sub(re.escape(REPO) + r"(data/(?:history|rules)/)", r"@@/\1", body)
    assert OPEN or REPO not in body, path
    old = "../" * len([x for x in path.split("/") if x]) or "./"
    body = places.relink(body.replace("@@/", old), path, new)
    top = new.split("/")[0]
    here = "explore" if top in ("explore", "law") else top
    nav = "".join(f'<a href="{up}{k}/"{" aria-current=true" if k == here else ""}>{v}</a>' for k, v in NAV)
    if top == "docs":
        side = "".join(f'<h2>{g}</h2>' + "".join(f'<a href="{up}{p}/"{" aria-current=page" if new == p or (p != "docs" and new.startswith(p + "/")) else ""}>{t}</a>' for p, t in L) for g, L in places.DOCS)
        body = f'<div class="docs w{" wide" if new in WIDE or new.startswith("docs/lean/") else ""}"><details class="dn" open><summary>Docs</summary><nav aria-label="Docs">{side}</nav></details><div class="dc">{body}</div></div>'
    t = f"{title} · Leanvidhan" if title != "Leanvidhan" else "Leanvidhan: the Constitution of India in Lean"
    url = BASE + (new + "/" if new else "")
    out = f"""<!doctype html>
<html lang="en" data-theme="dark">
<head>
<meta charset="utf-8">
<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag('js',new Date());dataLayer.push({{'gtm.start':new Date().getTime(),event:'gtm.js'}});
addEventListener('load',()=>setTimeout(()=>{{const g=document.createElement('script');g.async=true;g.src='https://www.googletagmanager.com/gtm.js?id=GTM-52WGVN3X';document.head.append(g)}},1500));</script>
<script>try{{if(localStorage.look==="light")delete document.documentElement.dataset.theme}}catch{{}}</script>
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(t)}</title>
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website"><meta property="og:url" content="{url}"><meta name="twitter:card" content="summary_large_image">
<meta property="og:title" content="{E(t)}"><meta property="og:description" content="{E(desc)}"><meta property="og:image" content="{BASE}card.png?v=3"><meta property="og:image:width" content="1600"><meta property="og:image:height" content="900"><meta property="og:image:alt" content="The Indian Constitution Lean Formalisation Project: every word of the Constitution as coloured threads, by who wrote it"><meta name="twitter:image" content="{BASE}card.png?v=3">
<link rel="icon" href="{up}favicon.ico?v=3" sizes="48x48">
<link rel="icon" href="{up}icon.svg?v=3" type="image/svg+xml">
<link rel="apple-touch-icon" href="{up}icon.png?v=3">
<link rel="manifest" href="{up}site.webmanifest">
<meta name="theme-color" content="#0f1013">
<link rel="preload" href="{up}fonts/tiro-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{up}fonts/anek-latin.woff2" as="font" type="font/woff2" crossorigin>{PRE.get(script, "").replace("@", up)}
<link rel="stylesheet" href="{up}fonts.css">
<link rel="stylesheet" href="{up}style.css">
</head>
<body class="{cls} p-{top or 'home'}" data-up="{up}">
<a class="skip" href="#main">Skip to the page</a>
<div class="top"><a class="brand" href="{up}">Leanvidhan <span lang="hi">(लीनविधान)</span></a><nav id="nav8" aria-label="Sections">{nav}</nav><button id="sb" class="ic" aria-label="Search" title="Search"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="10.500" cy="10.500" r="6.500"/><path d="M15.500 15.500 21 21"/></svg></button><button id="mb" class="ic mb" aria-label="Menu" aria-expanded="false" aria-controls="nav8"><svg viewBox="0 0 24 24" aria-hidden="true"><path class="m1" d="M4 7h16"/><path class="m2" d="M4 12h16"/><path class="m3" d="M4 17h16"/></svg></button><button id="th" class="ic" aria-label="Switch between light and dark" title="Light or dark"><svg viewBox="0 0 24 24" aria-hidden="true"><g class="sun"><circle cx="12" cy="12" r="4.200"/><path d="M12 2.500v2.600M12 18.900v2.600M2.500 12h2.600M18.900 12h2.600M5.300 5.300l1.800 1.800M16.900 16.900l1.800 1.800M18.700 5.300l-1.800 1.800M7.100 16.900l-1.800 1.800"/></g><path class="moon" d="M20 14.200A8.300 8.300 0 0 1 9.800 4a8.300 8.300 0 1 0 10.200 10.200z"/></svg></button>{GH}</div>
<main id="main">
{body}
</main>
<footer class="foot"><p class="made">Made with &lt;3, coffee and AI by <a href="https://x.com/kuberwastaken">Kuber Mehta</a></p><p><a href="{up}explore/">Explore</a><a href="{up}library/">Library</a><a href="{up}docs/">Docs</a><a href="{up}docs/sources/">Sources</a>{'<a href="https://github.com/Kuberwastaken/leanvidhan">GitHub</a>' if OPEN else ''}</p>
<p class="legal">An independent project, built largely by AI models under one person's direction. It has not been reviewed by lawyers or by peers. The findings report what the text says and what the checks show, not the author's views on any law, party or policy, and some may be wrong. {'If something here is wrong, inaccurate or harmful, please <a href="https://github.com/Kuberwastaken/leanvidhan/issues/new">open an issue on GitHub</a>.' if OPEN else ''}</p>
<p class="legal">This is not the official text of the Constitution, and it is not legal advice. For the official text, see <a href="https://www.legislative.gov.in">legislative.gov.in</a>. Code under the Apache 2.0 licence.</p></footer>
{''.join(f'<script type="module" src="{up}{x}"></script>' for x in script.split() + ["search.js"])}
</body>
</html>
"""
    d = OUT / new
    d.mkdir(parents=True, exist_ok=True)
    (d / "index.html").write_text(out, "utf8", newline="\n")


def badge(g):
    return f'<span class="g g-{g}">{ {"proved": "Proved in Lean", "model": "Proved of a model", "mechanical": "Found by script", "official": "The edition says so", "read": "Found by reading"}[g] }</span>'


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

    def statutes(s, w):
        """The check-up of the central Acts, for the figures; and every error as a line from the day it began."""
        C = J("checkup.json")
        ok = {(f["act"], f["sec"], f["rupees"]): f for f in J("fines_read.json")}
        ids = list(C["acts"])
        tot = lambda a: sum(a.get(k, 0) for k in ("dead", "fossil", "oldname", "missing"))
        fin = []
        for f in C["fines"]:
            r = ok.get(tuple(f[:3]))
            if r and not r["ok"]:
                continue
            fin.append([ids.index(f[0]), f[1], f[2]] + ([r["for"]] if r and r.get("for") else []))
        fin += [[ids.index(f["act"]), f["sec"], f["rupees"], f["for"]] for f in J("fines_read.json") if f.get("add")]
        s.ck = C
        s.fin = fin
        acts = [{"t": C["acts"][i]["t"], "y": C["acts"][i]["y"], "s": C["acts"][i]["s"], "w": C["acts"][i]["w"], "v": C["acts"][i]["v"], "e": tot(C["acts"][i])} for i in ids]
        w("statutes.json", {"voice": C["voice"], "acts": acts, "fines": fin})
        rep = {i: [] for i in ids}
        st0 = lambda v: " ".join(x.capitalize() if x not in ("of", "and", "to", "in", "the", "for") else x for x in v.split())
        for r in s.central["stale"]:
            for a, k in r["where"]:
                if a in rep:
                    rep[a].append(["dead", k, f"{st0(r['act'])}, {r['year']}"])
        for kind in ("fossil", "oldname"):
            for n, d, why, v in C[kind]:
                for a, k in v:
                    rep[a].append([kind, k, n[0].upper() + n[1:]])
        for a, k, c, why, q in C["missing"]:
            rep[a].append(["missing", k, f"Section {c}"])
        w("report.json", {str(j): rep[i] for j, i in enumerate(ids) if rep[i]})
        S = sorted((a for a in acts if a["w"] > 60), key=lambda a: a["w"])
        q = [S[i * len(S) // 5:(i + 1) * len(S) // 5] for i in range(5)]
        s.any = [f"{round(100 * sum(a['e'] > 0 for a in g) / len(g))}%" for g in q]
        s.per = [f"{1000 * sum(a['e'] for a in g) / sum(a['w'] for a in g):.2f}" for g in q]
        T = lambda i: C["acts"][i]["t"] if i in C["acts"] else s.central["acts"][i]["t"]
        st = lambda v: " ".join(x.capitalize() if x not in ("of", "and", "to", "in", "the", "for") else x for x in v.split())
        F = s.faults["faults"]
        row = lambda f: {"s": f.get("since") if f.get("since") and not f.get("until") else None, "n": 1, "t": f["head"], "w": f["why"], "u": f"docs/faults/#f{f['id']}"}
        dead = [{"s": r["by_date"], "n": r["sections"], "t": f"{st(r['act'])}, {r['year']}", "w": f"Repealed in {r['by_date'][:4]}, and still mentioned in {r['sections']} section{'s' if r['sections'] > 1 else ''} of {r['acts']} Act{'s' if r['acts'] > 1 else ''}", "u": "docs/cases/the-old-codes/"} for r in s.central["stale"]]
        fos = [{"s": d, "n": len(v), "t": n[0].upper() + n[1:], "w": f"Gone since {d[:4]} ({why}), but {len(v)} sections of {len({a for a, _ in v})} Acts still speak of it, such as section {v[0][1].upper()} of {T(v[0][0]).replace('The ', 'the ', 1)}", "u": "docs/checkup/"} for n, d, why, v in C["fossil"] if len(v) > 1]
        old = [{"s": d, "n": len(v), "t": n[0].upper() + n[1:], "w": f"Called {new} since {d[:4]}. {len(v)} sections of {len({a for a, _ in v})} Acts still use the old name", "u": "docs/checkup/"} for n, d, new, v in C["oldname"]]
        mis = [{"s": None, "n": 1, "t": f"{T(a)}, section {sec.upper()}", "w": why, "u": "docs/checkup/"} for a, sec, c, why, quote in C["missing"]]
        fam = lambda *k: [row(f) for f in F if f["family"] in k and f["kind"] != "repealed law cited"]
        G = [("Mentions a repealed law", "the law it refers to is no longer in force", "e2", dead), ("Mentions something missing", "a section or article that does not exist", "e2", [r for r in fam("Reference")] + mis), ("Out of date", "mentions offices, coins or kinds of State that no longer exist", "e4", fos), ("Old names", "the State has been renamed since", "e4", old),
             ("No longer valid", "struck down, expired or never in force, but still printed", "e6", fam("Status")), ("Impossible or contradictory", "cannot be followed as written", "e5", fam("Logic", "Alignment", "Grammar")), ("Printing mistakes", "in the 2026 edition of the Constitution", "e1", fam("Print", "Apparatus"))]
        s.broken = sum(r["n"] for *_, R in G for r in R)
        s.G = G
        w("broken.json", [{"k": k, "d": d, "c": c, "n": sum(r["n"] for r in R), "r": sorted(R, key=lambda r: (r["s"] or "9", -r["n"]))} for k, d, c, R in G])

    # ------------------------------------------------------------ data for the scripts
    def data(s):
        arts = [{"id": a, "t": v["title"], "p": v["part"], "a": v["adopted"], "n": v["notes"],
                 "o": [[o["e"]["act"], str(o["e"].get("sec") or ""), o["e"]["date"], o["op"], o.get("pos", 0), len(o.get("old") or ""), o.get("new") or "", o["e"].get("retro") or ""] for o in v["ops"]]} for a, v in s.V.items()]
        w = lambda n, x: (OUT / n).write_text(json.dumps(x, ensure_ascii=False, separators=(",", ":")), "utf8", newline="\n")
        w("data.json", {"acts": {n: a["y"] for n, a in s.acts.items()}, "arts": arts, "refs": {"good": len(s.refs["resolved_today"]), "broken": s.refs["broken"]}})
        w("law.json", {"law": {a: v["today"] for a, v in s.V.items()}, "titles": {a: v["title"] for a, v in s.V.items()}, "tests": s.charter,
                       "since": {a: int(max([o["e"]["date"] for o in v["ops"]] + ["1950-01-26"]).replace("-", "")) for a, v in s.V.items()}})   # the day each article's words began
        w("intro.json", {"law": {"21": s.V["21"]["today"]}, "bytes": sum(len((v["today"] or "").encode()) for v in s.V.values())})   # all the explainers at the top need
        w("faults.json", s.faults)
        mach, spans = [], {}
        for a, rs in s.rules.items():
            t = s.V[a]["today"]
            spans[a] = {"k": sorted([*find(t, r["q"]), r["k"]] for r in rs), "f": []}
            mach += [[r["who"], r["to"], r["k"], a, r["what"]] for r in rs if r.get("who") and r.get("to") and "Other" not in (r["who"], r["to"])]
        for f in s.faults["faults"]:
            if f.get("law") and f.get("print") and f["art"] in spans:
                t, q = s.V[f["art"]]["today"], f["print"].strip("… ")
                p = t.find(q)
                p = p if p >= 0 else t.find(q[:40])
                if p < 0:                                                 # a footnote's words, not the article's
                    continue
                spans[f["art"]]["f"].append([p, p + min(len(q), 400), f["id"]])
        w("spans.json", spans)
        w("machine.json", mach)
        s.statutes(w)
        hs = J("hindsight.json")
        for t in hs["tests"]:                                             # the dates must be those of the text
            if not t["q"] or t["k"] in ("un", "am"):
                continue
            v, on, win = s.V[t["a"]], False, []
            days = {}
            for o, x in zip(v["ops"], v["snaps"]):
                days[o["e"]["date"]] = (x, o["e"]["act"])
            for d, (x, act) in days.items():
                n = bool(x) and t["q"] in x
                if n != on:
                    win += [d, act]; on = n
            o = t["off"][0]
            assert win == [o[0], o[2], o[1], o[3]], (t["k"], win, o)
        w("hindsight.json", hs)
        sn = J("sunsets.json")
        for r in sn["rows"]:                                              # every limit is quoted from the text of 1949, and "still printed" is true
            assert r["q"] in s.V[r["a"]]["adopted"].replace("\n", " "), r["k"]
            assert bool(s.V[r["a"]].get("today")) or not r["p"], r["k"]
        ext = [[o["e"]["date"], o["e"]["act"]] for o in s.V["334"]["ops"]]
        assert ext == [x[:2] for x in sn["seats"]] and [x[1] for x in sn["rows"][0]["x"]] == [x[1] for x in ext], ext
        w("sunsets.json", sn)
        pw = J("powers.json")                                             # who holds which kind of rule, on each date the text changed
        s.pow_now = pw["series"][-1]["groups"]                            # and in the text as it stands
        K3 = [["power"], ["duty"], ["right", "immunity"]]
        G3 = [g for g in pw["groups"] if g not in ("Others", "Citizens and everyone")]
        assert pw["stats"]["today rules never found in their article"] == 0
        w("powers.json", {"dates": [x["date"] for x in pw["series"]], "acts": [x["acts"] for x in pw["series"]], "groups": G3,
                          "n": {g: [[sum(x["groups"].get(g, {}).get(k, 0) for k in ks) for x in pw["series"]] for ks in K3] for g in G3},
                          "big": [{k: b[k] for k in ("date", "amendment", "actor", "kind", "change")} | {"q": b["example"]["q"][:160], "art": b["example"]["art"]} for b in pw["biggest"] if b["actor"] in G3]})
        ids = [a for a in s.V if a != "PREAMBLE"]
        parts = []
        for i, a in enumerate(ids):
            if not parts or parts[-1][0] != s.V[a]["part"]:
                parts.append([s.V[a]["part"], i])
        w("refs.json", {"ids": ids, "titles": [s.V[a]["title"] for a in ids], "parts": parts, "good": [[r["from"], r["to"]] for r in s.refs["resolved_today"]], "bad": [r["from"] for r in s.refs["broken"] if not r["until"]]})
        w("bills.json", {k: {x: v[x] for x in ("title", "steps", "findings", "fell", "tests")} for k, v in s.agree["bills"].items()})
        w("attempts.json", s.attempts)
        pr = J("proposals.json")                                          # what the most-proposed amendments by MPs actually ask for
        assert {b["k"] for b in s.attempts["bills"]} >= set(pr["bills"])
        w("proposals.json", pr)
        c = s.central
        w("central.json", {"acts": {k: [v["t"], v["y"], v["in"]] for k, v in c["acts"].items()}, "edges": c["edges"], "stale": [{x: r[x] for x in ("act", "year", "by", "by_year", "by_date", "by_sec", "sections", "acts", "enacted_after")} for r in c["stale"]]})
        k = "\n".join((ROOT / "Leanvidhan" / "Kernel" / f"{n}.lean").read_text("utf8") for n in ("Text", "Syntax", "History", "Cite", "Search"))
        k = re.sub(r"^import .*\n", "", k, flags=re.M)
        k = re.sub(r"/-!.*?-/\n?", "", k, flags=re.S)
        (OUT / "kernel.lean").write_text("import Lean\n" + re.sub(r"\n{3,}", "\n\n", k), "utf8", newline="\n")

    # ------------------------------------------------------------ the law
    REPO = REPO
    rule_head = staticmethod(rule_head)

    # ------------------------------------------------------------ bills
    STATUS = {
        "B132": ("Waiting for the States", "Passed by the Lok Sabha on 1 December 2026, 363 to 166, and by the Rajya Sabha on 3 December, 177 to 65. It needs 14 of the 28 State legislatures; six were reported to have ratified by 8 December.",
                 [("Bill as passed by the Lok Sabha", "https://sansad.in/getFile/BillsTexts/LSBillTexts/PassedLoksabha/1581222026100519AM.pdf?source=legislation"), ("Ratification tracker", "https://delimitation.in/bills/132nd-amendment/")], "More seats, shared as they are now, and one-third of them for women", ["half-a-seat"]),
        "B131": ("Defeated", "Negatived in the Lok Sabha on 17 April 2026, 298 to 230. Two-thirds of those voting would have been 352.", [("Bill as introduced", "https://sansad.in/getFile/BillsTexts/LSBillTexts/Asintroduced/AS%20INTRO416202612944PM.pdf?source=legislation")], "The April attempt at more seats and women's reservation", ["half-a-seat"]),
        "B130": ("Before a Joint Committee", "Introduced in the Lok Sabha on 20 August 2025.", [("Bill as introduced", "https://prsindia.org/files/bills_acts/bills_parliament/2025/Constitution_(130th_Amendment)_Bill,2025.pdf")], "Ministers held in custody for thirty days lose office", ["thirty-days"]),
        "B129": ("Before a Joint Committee", "Introduced in the Lok Sabha on 17 December 2024.", [("Bill as introduced", "https://prsindia.org/files/bills_acts/bills_parliament/2024/Constitution_(One_Hundred_and_Twenty-Ninth_Amendment)_Bill,_2024.pdf")], "Simultaneous elections", ["five-years"]),
    }

    def alink(s, a):
        return f'<a href="../../law/{a}/">{E(a)}</a>' if a in s.V else f'{E(a)}, new'

    def bills(s):
        for b in sorted(s.agree["bills"], reverse=True):
            s.bill(b, s.agree["bills"][b], *s.STATUS[b])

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
        body = f"""<div class="w head ah"><p class="crumb"><a href="../">Explore</a> A bill, not yet law</p><h1>The {nth(int(b[1:]))} Amendment Bill</h1><p class="lede">{E(what)}</p><p><b>{E(st)}.</b> {E(long)} {' '.join(f'<a href="{E(u)}">{E(t)}</a>.' for t, u in links)}</p><div class="row">{cs}<a class="btn" href="../../write/#{b}">Open it in the workbench</a></div></div>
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
                c = f'<a href="{REPO}{x["f"]}#L{x["l"]}"><code>{E(f["thm"])}</code></a>' if x else f'<code>{E(f["thm"])}</code>'
                meta.append(("the words checked in " if f["grade"] == "read" else "") + c)
            return f'<article class="ft" id="f{f["id"]}" data-k="{E(f["kind"])}" data-fam="{f["family"]}" data-g="{f["grade"]}"><h3>{E(f["head"])}</h3><p class="mt"><span class="kd">{E(f["kind"])}</span>{badge(f["grade"])}{" ".join(f"<span>{m}</span>" for m in meta)}</p>{q}<p>{E(f["why"])}</p></article>'
        order = {"Logic": 0, "Print": 1, "Reference": 2, "Alignment": 3, "Grammar": 4, "Status": 5, "Apparatus": 6}
        G = {"proved": 0, "model": 1, "official": 2, "read": 3, "mechanical": 4}
        items = "".join(item(f) for f in sorted(F, key=lambda f: (order[f["family"]], -f.get("w", 0), G[f["grade"]], f["id"])))
        n = Counter(f["family"] for f in F)
        what = {"Logic": "the words ask for something that cannot be done, or undo themselves", "Print": "the official edition does not say what the Acts say", "Reference": "points at something that is not there",
                "Alignment": "two provisions meant as mirrors differ", "Grammar": "the sentence does not parse", "Status": "void, spent or never in force, and still printed", "Apparatus": "the footnotes are wrong or missing"}
        rej = "".join(f"<li>Article {r['art']}, {E(r['kind'])}: {E(r['why'])}</li>" for r in s.faults["rejected"])
        stale = sum(f.get("count", 0) for f in F)
        body = f"""<div class="w head"><h1>All the mistakes we found</h1><p class="lede">{len(F)} faults in the Constitution, in bills to amend it, and in the Acts around it. Each says how it is known, when it began, and where to see it.</p></div>
<div class="w"><div id="stack" class="stack" aria-hidden="true"></div>
<div class="filters" id="filters"></div><p class="k" id="count" aria-live="polite"></p><div id="when-chart" class="fig short"></div></div>
<div class="w flist" id="flist">{items}</div>
<div class="band"><div class="w two"><div><h2>Seven families</h2><dl class="fam">{''.join(f'<dt>{k}, {n[k]}</dt><dd>{v}</dd>' for k, v in what.items())}</dl><p class="k">One entry can stand for many places. The {sum(f['kind'] == 'repealed law cited' for f in F)} repealed laws still cited are cited in {stale:,} sections.</p></div>
<div><h2>Five ways of knowing</h2><dl class="fam"><dt>{badge('proved')}</dt><dd>A theorem states the fault itself, from the words of the text, and the kernel has checked it.</dd><dt>{badge('model')}</dt><dd>The rule is written as a small program about seats, days or rupees, and a theorem proves the fault for every case. The proof is checked. That the program is a fair reading of the law is ours to argue, and each case page sets it beside the words.</dd><dt>{badge('mechanical')}</dt><dd>A script found it in the published text, and it is there to see.</dd><dt>{badge('official')}</dt><dd>The official edition says so in a footnote.</dd><dt>{badge('read')}</dt><dd>Found by reading the page against the Act or against the rest of the Constitution. Doubts raised while reading the rules are here only if a second reading agreed. A reading can be wrong. Where Lean checks the quoted words, the theorem is linked, but it checks the words, not the reading.</dd></dl><h3>Looked at and turned down</h3><ul class="plain k">{rej}</ul></div></div></div>"""
        page("faults", "Faults", body, f"{len(F)} faults in the Constitution of India and around it, typed, dated and graded by how each is known.", "faults.js")

    # ------------------------------------------------------------ cases
    CASES = {
        "half-a-seat": ("Half a seat in Parliament", "The 132nd Amendment Bill gives every State and Union territory fifty per cent more seats. In 19 of the 36 that is not a whole number."),
        "the-raise": ("A pay rise that leaves you poorer", "Earn ₹1,000 more than ₹12 lakh and pay ₹1,040 more tax. Proved for every income, before and after the Act's rounding to ten rupees."),
        "five-years": ("A Parliament that never gets its five years", "One early dissolution, and on the literal words of the simultaneous elections bill every later House is cut short too."),
        "thirty-days": ("29 days in custody, still a Minister", "A Minister can spend 29 days of every 30 in custody, for ever, and never lose office under the 130th Amendment Bill."),
        "the-two-step": ("How to undo a constitution in two steps", "Gödel's way to undo a constitution was tried twice in India. A theorem says why the second answer had to be what it was."),
        "what-the-days-allowed": ("When rights could be suspended", "Claims about every day since 1950: when the right to life could be suspended, and when the Lok Sabha had six years."),
        "who-holds-what": ("Who holds which powers", "2,623 rules, sorted by who they bind and who they empower, and by which Parliament wrote them."),
        "1129-tries": ("1,129 failed amendments", "Private members have brought 1,129 bills to amend the Constitution. None became law."),
        "the-old-codes": ("Laws that mention repealed laws", "1,668 sections of central Acts still point at laws that have been repealed."),
    }

    def cases(s):
        cards = "".join(f'<a class="case" href="{k}/"><div class="mini" data-mini="{k}"></div><div><h2>{E(t)}</h2><p>{E(d)}</p></div></a>' for k, (t, d) in s.CASES.items())
        page("cases", "Cases", f'<div class="w head"><h1>Case studies</h1><p class="lede">Nine laws or bills, followed to the letter to see what happens. Each page shows the wording, what we assumed, and the proof.</p></div><div class="w cases">{cards}</div>',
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
        body = f"""<div class="w head"><h1>How it is checked</h1><p class="lede">We use Lean, a program that checks every step of an argument and rejects it if one step is wrong. This page says what we checked, how we tested the checker, and what you still have to trust us on.</p></div>
<div class="w stats four"><div><b>{S['edits']}</b>edits replayed, from the 1949 text to the edition of 2026, in {S['provisions']} provisions</div><div><b>2,623</b>rules, each quoting its article, with no line skipped</div><div><b>{S['passages_proved_verbatim']}</b>inserted passages proved to be the words of the Act credited with them</div><div><b>{S['references_land']}</b>references proved to land</div></div>
<div class="band"><div class="w"><h2>Would it notice a mistake?</h2><p class="lede">We tested it by adding mistakes on purpose. We spoiled each of the 711 changes in up to five ways and asked Lean to check the result.</p><div id="mut" class="mut"></div>
<div class="two"><div><h3>2,959 of 2,978 rejected</h3><p>For every article in force, the kernel rejects every mutant. That is a theorem, <code>none_survive_in_force</code>.</p></div><div><h3>19 survived, and why</h3><p>All are in articles that have been omitted. There is no text of today to compare the end with, so a slip after the last cut goes unseen by the replay. Words an Act inserted are checked a second way, against the Act.</p></div></div></div></div>
<div class="w pad two"><div><h2>We wrote it twice to be sure</h2><p>The bill language was written twice: in Lean, and in JavaScript for the <a href="../write/">workbench</a>. On all four bills here they accept the same clauses, report the same findings and fail the same tests. The JavaScript replay of all {s.agree['replayed']} edits ends at the same texts.</p><p>Then each clause was misquoted by one letter, {s.agree['spoiled']} ways in all. Every one was refused.</p></div>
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
        body = f"""<div class="w head"><h1>Our sources</h1><p class="lede">Each file was fetched from the address linked here and fingerprinted. If one is changed, the fingerprint will say so.</p></div><div class="w pad">{out}
<h2>What was not available</h2><p>The 37th Amendment is not in the Department's catalogue and was read from a mirror. The 103rd is there only in Malayalam, so its words come from today's print. The central Acts come from an open corpus built from India Code, which is a copy and stops at 2023.</p></div>"""
        page("sources", "Sources", body, "Every source document, with its publisher's address and fingerprint.")

    # ------------------------------------------------------------ fixed pages
    def docs(s):
        rows = [("See what we found, in five parts", "the home page", ""), ("Change a law and see what it breaks", "Write a law", "write/"), ("Learn to write one", "six steps", "learn/"), ("Find an amendment, by year", "Explore, by year", "explore/"), ("Read an article as it stood on any day", "Explore, by article", "law/"), ("Find when some words came or went", "Ask", "ask/"), ("Read every proof and every line of Lean", "the Library", "library/"), ("See the charts that aren't on the home page", "More charts", "explore/charts/"), ("Write a bill, a test or a statute in Lean", "the language", "docs/writing-bills/"), ("See what follows from a law", "case studies", "cases/"), ("Find a mistake in the law", "every mistake", "faults/"), ("Decide whether to believe any of this", "how it is checked", "proofs/"), ("Check where every file came from", "sources", "sources/")]
        words = [("Formalise", "To write something so exactly that a machine can check it."), ("Lean", "A programming language whose compiler checks proofs. If a proof has a gap, the file does not compile."), ("Kernel", "The small part of Lean that has the last word. Everything else could be wrong and it would still catch a bad proof."), ("Theorem", "A statement with a proof the kernel has accepted. Here it is usually about words: what an article said on a day, or what follows from a clause."), ("Replay", "Start from the text of 1949, make every edit in order, and compare the end with the official text of today."), ("Rule", "One line of law read as who must, may or must not do what. A rule is a reading. Only its quotation is checked."), ("Test", "A fact about the Constitution today that a bill might undo. A bill that makes one fall is not wrong, but you would want to know."), ("Fault", "A place where the law, or its official print, does not work as written. Each says how it is known.")]
        page("docs", "Docs", f"""<div class="head"><h1>How to use this site</h1><p class="lede">This site has the whole Constitution of India as code: the 1949 text, all 106 amendments and 2,623 of its rules, in 16,000 lines of Lean that a computer checks. You can read it, search it, or change something and see what it breaks.</p></div>
<table class="way"><thead><tr><th>If you want to</th><th>Go to</th></tr></thead><tbody>{''.join(f'<tr><td>{a}</td><td><a href="{("../" + u) if not u.startswith("docs/") else u[5:]}">{b}</a></td></tr>' for a, b, u in rows)}</tbody></table>
<h2>Reading an article's page</h2><p>The bar under the title runs from 1950 to 2026. Each colour is a version. Press one to read it, and then choose how: <b>its rules</b>, <b>who wrote it</b>, <b>what changed</b>, or <b>Lean</b>. The arrow keys step through the versions. <a href="../law/19/">Try article 19</a>.</p>
<h2>The colours</h2><p class="keys">{''.join(f'<span><i class="e{i}"></i>{t}</span>' for i, t in enumerate(("1949, as adopted", "1951 to 1974", "1975 to 1977, the Emergency", "1977 to 1979, the repair", "1980 to 1999", "2000 to 2023", "orders, ordinary Acts, and slips of the print")))}</p>
<h2>Words used here</h2><dl class="gl">{''.join(f'<dt>{a}</dt><dd>{b}</dd>' for a, b in words)}</dl>
<h2>What this is not</h2><p>It is not the official text, and it is not legal advice. The twelve Schedules are not replayed. A court may read a clause differently from its plain words, and often should.</p>""", "How to find your way around the Constitution of India in Lean, and what the words used here mean.")

    def checkup(s):
        C = s.ck
        T = lambda i: C["acts"][i]["t"]
        sec = lambda v: "; ".join(f"{T(a).replace('The ', '', 1)}, s. {k.upper()}" for a, k in v[:60]) + (f"; and {len(v) - 60} more" if len(v) > 60 else "")
        tab = lambda L, h: f'<div class="scroll"><table><thead><tr><th>{h}</th><th>Gone or changed</th><th>Sections</th></tr></thead><tbody>' + "".join(f'<tr><td>{E(n[0].upper() + n[1:])}</td><td>{day(d)}: {E(w)}</td><td><details><summary>{len(v)}</summary><p class="k">{E(sec(v))}</p></details></td></tr>' for n, d, w, v in L) + "</tbody></table></div>"
        tidy = lambda q: re.sub(r"\s+", " ", re.sub(r"\d+\[|[\[\]]|\d*\*{3}", "", q)).strip()
        mis = "".join(f'<tr><td>{E(T(a))}, s. {E(k.upper())}</td><td>section {E(c)}</td><td>{E(y)}<br><span class="k">“{E(tidy(q))}”</span></td></tr>' for a, k, c, y, q in C["missing"])
        low = "".join(f'<tr><td>₹{f[2]}</td><td>{E(f[3]) if len(f) > 3 else ""}</td><td>{E(T(list(C["acts"])[f[0]]))}, s. {E(f[1].upper())}</td></tr>' for f in sorted(s.fin, key=lambda f: f[2]) if f[2] <= 50)
        page("docs/checkup", "The check-up of 802 Acts", f"""<div class="head"><h1>The check-up of {len(C['acts'])} Acts</h1><p class="lede">We ran four simple tests on {len(C['acts'])} Acts of Parliament, using an open copy of India's laws.</p></div>
<h2>What was checked</h2><p>The text is <a href="https://github.com/kanoonhq/open-laws">open-laws</a>, built from India Code and the Gazette. It is a copy and it stops at 2023, so some of these Acts have been amended or replaced since. Amending Acts are left out, because they talk about the sections of other Acts. So are Acts that another Act in the collection repeals. State amendments printed inside a section are ignored. That leaves {len(C['acts'])} Acts and {C['sections']:,} sections.</p>
<h2>1. Does it cite a law that has been repealed?</h2><p>{sum(a.get('dead', 0) for a in C['acts'].values()):,} sections do. Each repeal is quoted from the Act that made it. The General Clauses Act usually carries such a reference over to the new law, so this is a trap for readers more than for courts. <a href="../../cases/the-old-codes/">The laws they cite</a></p>
<h2>2. Does it cite a section of its own that is not there?</h2><p>A script found 72 places that looked like it. Each was then read against the whole Act, and {len(C['missing'])} were kept.</p><div class="scroll"><table><thead><tr><th>Where</th><th>Cites</th><th>Why it is broken</th></tr></thead><tbody>{mis}</tbody></table></div>
<h2>3. Does it speak of something that no longer exists?</h2><p>Some of these are history told on purpose. Most are words nobody went back to change.</p>{tab(C['fossil'], 'Speaks of')}
<h2>4. Does it use a State's old name?</h2>{tab(C['oldname'], 'Says')}
<h2>The smallest fines</h2><p>Not an error, but a fact worth seeing. These are the fines of ₹50 or less, each read by eye. Daily and further fines are left out. A few of these Acts have since been replaced.</p><div class="scroll"><table><thead><tr><th>Fine</th><th>For</th><th>Where</th></tr></thead><tbody>{low}</tbody></table></div>
<h2>Big laws and small</h2><p>An Act's problems are the number of its sections that fail any of the four tests, counted once for each test. The Acts are sorted by length and cut into five equal groups. From the shortest to the longest, the share with at least one problem is {', '.join(s.any)}. The problems per 1,000 words are {', '.join(s.per)}. A long Act has more chances to fail, which is why the first number rises. That the second falls is the surprise.</p>
<h2>The voice of the law</h2><p>Counts of words in the same Acts. Each point on the curves takes in every Act passed within twelve years of it, as it stood in 2023, so an old Act includes its later amendments. “As may be prescribed” counts the ways an Act leaves something to rules.</p>
<h2>What is proved</h2><p>These four tests are scripts and readings, not theorems. For the three old criminal codes each citation is also in Lean, with the sentence around it: <a href="{REPO}Leanvidhan/Central.lean">the files</a>.</p>""", f"Four tests run on every section of {len(C['acts'])} Acts of Parliament: repealed laws, missing sections, vanished offices and old names.")

    def fixed(s):
        sub = {"{FAULTS}": str(len(s.faults["faults"])), "{EDITS}": str(s.sum["edits"]), "{TESTS}": str(len(s.charter)), "{REPO}": REPO, "{THMS}": str(sum(x["k"] == "theorem" for x in s.thm)),
               "{BILLS}": "".join(f'<option value="{b}">{b[1:]}th Amendment Bill</option>'.replace("132th", "132nd").replace("131th", "131st") for b in sorted(s.agree["bills"], reverse=True))}
        src = [f.read_text("utf8") for f in (ROOT / "Leanvidhan").rglob("*.lean")]
        n = lambda p: sum(len(re.findall(p, x, re.M)) for x in src)
        news = "".join(f'<li><time datetime="{d}">{day(d)}</time><p>{E(t)} <a href="{u}">More</a></p></li>' for d, t, u in J("updates.json"))
        lines = sum(x.count(chr(10)) for x in src)
        # what each theorem is about: a rule written as a program (Cases, and the models of Parliament, the federation,
        # the President and amendment), the checker itself (Kernel, Lang), or else the words of the text and their history
        about = Counter()
        for f in (ROOT / "Leanvidhan").rglob("*.lean"):
            r = f.relative_to(ROOT / "Leanvidhan").parts
            k = "model" if r[0] == "Cases" or (r[0] == "Model" and f.stem in ("Amendment", "Federation", "Parliament", "President")) else "kernel" if r[0] in ("Kernel", "Lang") else "text"
            about[k] += len(re.findall(r"^theorem ", f.read_text("utf8"), re.M))
        assert sum(about.values()) == n(r"^theorem ") and min(about.values()) > 0, about
        state = [(f"{lines:,}", f"lines of Lean in {len(src)} files, every one checked by the computer"), (f"{n(r'^theorem '):,}", "statements proved, each checked by Lean"), (str(n(r"\bsorry\b")), "gaps left in the proofs. Lean calls a gap <code>sorry</code>"), ("3", "basic assumptions, the standard ones in Lean"), (f"{s.sum['edits']}", "changes made to the 1949 text, all re-run"), ("2,623", "rules noted, each with a checked quote")]
        assert state[2][0] == "0"
        age = lambda r: 2026.4 - (int(r["s"][:4]) + (int(r["s"][5:7]) - 1) / 12)
        rows = [r for *_, R in s.G for r in R if r["s"]]
        dated = [f for f in s.faults["faults"] if f.get("since")]
        crim = sum(r["n"] for r in rows if r["t"] in ("Code of Criminal Procedure, 1973", "Indian Penal Code, 1860", "Indian Evidence Act, 1872"))
        assert crim > 1000, crim
        pr = sum(f["grade"] == "proved" for f in s.faults["faults"])
        from explore import atoms
        sub |= {"{NEWS}": news, "{STATE}": "".join(f"<div><dt>{a}</dt><dd>{b}</dd></div>" for a, b in state), "{PROVED}": str(pr), "{KTEXT}": str(about["text"]), "{KMODEL}": str(about["model"]), "{KKERNEL}": str(about["kernel"]), "{BROKEN}": f"{s.broken:,}", "{LEANLINES}": f"{lines:,}", "{NACTS}": str(len(s.ck["acts"])), "{PRESPOW}": str(s.pow_now["President"]["power"]), "{PARLPOW}": str(s.pow_now["Parliament"]["power"]), "{OLDN}": f"{sum(r['n'] for r in rows if age(r) > 50):,}", "{NEWN}": f"{crim:,}", "{FIXN}": str(sum(1 for f in dated if f.get("until"))), "{DATEDN}": str(len(dated)), "{ANY0}": s.any[0], "{ANY4}": s.any[4], "{PER0}": s.per[0], "{PER4}": s.per[4], "{STSEC}": f"{s.ck['sections']:,}", "{FINES}": f"{len(s.fin):,}", "{FACTS}": str(len({f[0] for f in s.fin})), "{LOW}": str(sum(f[2] <= 100 for f in s.fin)),
                "{THREADS}": f"{sum(len(atoms(v)) for v in s.V.values()):,}"}
        for path, f, t, d, js, cls in (("", "home", "The Indian Constitution Lean Formalisation Project", "The Constitution of India as checked code, and a language for writing law and testing what it changes.", "home.js", "home"),
                                  ("explore/charts", "charts", "More charts", "Which parts of the Constitution change most, which laws mention which, and how the wording of laws has changed.", "charts.js", "home"),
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
    for f in list(SITE.glob("*.js")) + [SITE / "style.css", SITE / "fonts.css", SITE / "icon.svg", SITE / "icon.png", SITE / "icon-192.png", SITE / "icon-512.png", SITE / "favicon.ico", SITE / "site.webmanifest", SITE / "hero.webp"]:
        shutil.copy(f, OUT / f.name)
    shutil.copytree(SITE / "fonts", OUT / "fonts")
    shutil.copy(SITE / "card.png", OUT / "card.png")
    (OUT / "src").mkdir()
    for b in s.agree["bills"]:
        shutil.copy(ROOT / "Leanvidhan" / "Bills" / f"{b}.lean", OUT / "src" / f"{b}.lean")
    explore.Explore(s, page, day, nth, ERA, PDF).build()
    s.bills(); s.fault_page(); s.cases(); s.proofs(); s.sources(); s.fixed()
    library.lean(page); library.shelves(page, s); library.guides(page); s.docs(); s.checkup()
    library.index(s, [(k, v[0], v[1]) for k, v in s.CASES.items()], OUT)
    for d in ("history", "rules"):
        shutil.copytree(DATA / d, OUT / "data" / d)
    page("404", "Not found", '<div class="w head pad"><h1>There is no such page</h1><p class="lede">The official edition has nine references like that.</p><div class="row"><a class="btn solid" href="/">Start again</a><a class="btn" href="/law/">Find an article</a></div></div>', "", here="none")
    (OUT / "404.html").write_text((OUT / "404" / "index.html").read_text("utf8").replace('"../', '"/').replace("data-up=\"/\"", 'data-up="/"'), "utf8")
    shutil.rmtree(OUT / "404")
    for o, n in [*places.MOVE.items(), ("time", "")]:                        # addresses that were live before
        olds = [o] + ([f"{o}/{p.name}" for p in (OUT / n).iterdir() if p.is_dir() and o != "lean"] if n and o != "bills" else [f"bills/{x}" for x in (129, 130, 131, 132)] if o == "bills" else [])
        for q in olds:
            t = "/" + (places.move(q) + "/" if n else "")
            (OUT / q).mkdir(parents=True, exist_ok=True)
            js = f'location.replace("{t}"+location.hash)' if o != "time" else """var m=/^#([0-9A-Z]+)(?:@(.+))?$/.exec(location.hash);location.replace(m?"/law/"+m[1]+"/"+(m[2]?"#"+m[2]:""):"/")"""
            (OUT / q / "index.html").write_text(f'<!doctype html><meta charset="utf-8"><title>Moved</title><link rel="canonical" href="{BASE.rstrip("/")}{t}"><meta name="robots" content="noindex"><script>{js}</script><noscript><meta http-equiv="refresh" content="0;url={t}"></noscript><a href="{t}">Moved here</a>\n', "utf8")
    library.sitemap(OUT, BASE)
    n = len(list(OUT.rglob("index.html")))
    print(f"site/dist: {n} pages, {sum(f.stat().st_size for f in OUT.rglob('*') if f.is_file()) // 1024} KB")


if __name__ == "__main__":
    main()
