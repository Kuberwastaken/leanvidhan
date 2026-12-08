"""The Lean sources and the guides as pages, and the search index. Used by build.py."""
import html, json, re, shutil

import places
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
E = html.escape
TOK = re.compile(r'(?P<c>/-.*?-/|--[^\n]*)|(?P<s>"(?:[^"\\]|\\.)*")|(?P<k>\b(?:theorem|def|abbrev|structure|inductive|instance|namespace|end|import|open|variable|where|by|fun|let|have|show|match|with|if|then|else|do|return|syntax|macro|elab|elab_rules|macro_rules|initialize|opaque|unsafe|partial|private|deriving|section|bill|clause|cite|test|statute|at|says|in|replace|after|insert|strike|create|add|substitute|within|source|page|sha|text)\b)|(?P<a>\ba\d{1,3}[A-Z]{0,2}\b)', re.S)
GROUPS = [("Kernel", "The foundation", "What a text is, how it is edited, quoted and searched."), ("Lang", "The language", "Bills, tests, the linter, and statutes."),
          ("Charter", "The tests", "What the Constitution says today that a bill might undo."), ("Bills", "Bills", "Four bills before Parliament since 2024."),
          ("Cases", "Cases", "What the words of a law do when they are followed."), ("Model", "Models", "Parts of the Constitution as mathematics."),
          ("Findings", "Findings", ""), ("Refs", "References", ""), ("Tests", "Testing the checker", ""), ("Const", "The Constitution", "Every article with every edit. Generated."),
          ("Rules", "The rules", "Who must, may or must not do what. Generated."), ("Acts", "The Amendment Acts", "The words each Act inserted, found in the Act. Generated."), ("Central", "Central Acts", "Citations of the old criminal codes. Generated.")]


def paint(s):
    """Highlight, then split into lines without leaving a tag open across one."""
    out, i = "", 0
    for m in TOK.finditer(s):
        out += E(s[i:m.start()])
        k = m.lastgroup
        out += "\n".join(f'<span class="{k}">{E(x)}</span>' if x else "" for x in m[0].split("\n"))
        i = m.end()
    return (out + E(s[i:])).rstrip("\n").split("\n")


def mod(f):
    return f.relative_to(ROOT / "Leanvidhan").with_suffix("").as_posix()


def lean(page):
    files = sorted((ROOT / "Leanvidhan").rglob("*.lean"))
    by = {}
    for f in files:
        m, s = mod(f), f.read_text("utf8")
        t = re.search(r"^# (.+)$", s, re.M)
        title = t[1] if t else m.split("/")[-1]
        if not t and m.startswith("Acts/"):
            title = f"Act {int(m[-3:])}" if m[-3:].isdigit() else title
        by.setdefault(m.split("/")[0], []).append((m, title, s.count("\n"), f))
        ln = "".join(f'<span class="l" id="L{i}">{x}\n</span>' for i, x in enumerate(paint(s), 1))
        page(f"lean/{m}", title, f'<div class="w head"><p class="crumb"><a href="{"../" * (m.count("/") + 1)}">The Lean</a> / {E(m)}.lean</p><h1 class="small">{E(title)}</h1><div class="row"><a class="btn" href="{"../" * (m.count("/") + 2)}raw/{m}.lean" download>Download the file</a></div></div><div class="w"><pre class="lean src"><code>{ln}</code></pre></div>',
             f"{m}.lean, part of the Constitution of India in Lean 4.", here="proofs")
        d = ROOT / "site" / "dist" / "raw" / f"{m}.lean"
        d.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(f, d)
    n = sum(x[2] for v in by.values() for x in v)
    out = ""
    for g, t, d in GROUPS:
        v = by.get(g, [])
        li = "".join(f'<li><a href="{m}/">{E(title)}</a> <span class="k">{E(m)}, {k:,} lines</span></li>' for m, title, k, _ in v)
        big = len(v) > 12
        out += f'<section class="part"><div><h2>{t}</h2><p class="k">{d}</p></div><div>' + (f'<details><summary>{len(v)} files</summary><ul class="plain">{li}</ul></details>' if big else f'<ul class="plain">{li}</ul>') + "</div></section>"
    page("lean", "The Lean", f'<div class="w head"><h1>All of the Lean</h1><p class="lede">{len(files)} files, {n:,} lines, and nothing imported but Lean itself. Start with <a href="Cases/ThirtyDays/">a short case</a> or <a href="Kernel/Text/">the foundation</a>.</p></div><div class="w pad">{out}</div>', "Every Lean file behind the site.", here="proofs")


def shelves(page, s):
    """The library: every article, Act and file as a book in a room."""
    import explore
    from gen_lean import article
    L = ROOT / "Leanvidhan"
    rooms, books, text = [], [], []
    def room(k, n, short, d, g, c):
        rooms.append({"k": k, "n": n, "s": short, "d": d, "g": g, "c": c, "b": []})
    def book(k, t, short, d, src, u, f, c):
        rooms[-1]["b"].append(len(books))
        books.append({"k": k, "t": t, "s": short, "d": d, "l": src.count("\n") + 1, "u": u, "f": f, "c": c, "r": len(rooms) - 1})
        text.append(src)
    where = {}
    for f in (L / "Const").glob("*.lean"):
        for i, l in enumerate(f.read_text("utf8").split("\n"), 1):
            if m := re.match(r"def (\w+) : Article", l):
                where[m[1]] = f"docs/lean/Const/{f.stem}/#L{i}"
    wrap = lambda t: re.sub(r'(law!"(?:[^"\\]|\\.){1,}?")', lambda m: m[0], t)
    G1, G2, G3, G4 = "The Constitution", "The amendments", "The rules we noted", "Proofs and tools"
    era = lambda v: 0 if not v["ops"] else max((6 if not isinstance(o["e"]["act"], int) else 1 if o["e"]["act"] <= 36 else 2 if o["e"]["act"] <= 42 else 3 if o["e"]["act"] <= 44 else 4 if o["e"]["act"] <= 79 else 5, o["e"]["date"])[::-1] for o in v["ops"])[1]
    part = None
    for a, v in s.V.items():
        if v["part"] != part:
            part = v["part"]
            pre = a == "PREAMBLE"
            room("preamble" if pre else part, "The Preamble" if pre else f"Part {part}", "Pre" if pre else part, "We, the people of India" if pre else s.part.get(part, ""), G1, 0)
        n = "preamble" if a == "PREAMBLE" else "a" + a
        book(n, "The Preamble" if a == "PREAMBLE" else f"Article {a}", "P" if a == "PREAMBLE" else a, v["title"] if a != "PREAMBLE" else "", article(v), f"law/{a}/", where[n], era(v))
    dec = None
    for n in range(1, 107):
        f = L / "Acts" / f"A{n:03d}.lean"
        y = s.acts[n]["y"]
        if y // 10 * 10 != dec:
            dec = y // 10 * 10
            room(f"{dec}s", f"Amendments of the {dec}s", f"{dec}s", "One book for each amendment, with the words it added", G2, 0)
        if f.exists():
            g = explore.GIST[str(n)]
            book(f"act{n}", f"{n}{'th' if 10 < n % 100 < 14 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')} Amendment, {y}", str(n), g["name"], f.read_text("utf8"), f"explore/{n}/", f"docs/lean/Acts/A{n:03d}/", 1 if n <= 36 else 2 if n <= 42 else 3 if n <= 44 else 4 if n <= 79 else 5)
    room("rules", "The rules", "Rules", "Who must, may or must not do what, part by part", G3, 0)
    for f in sorted((L / "Rules").glob("*.lean")):
        p = f.stem.replace("Part", "").replace("_", " from ")
        book(f"Rules/{f.stem}", f"Rules in Part {p}" if f.stem.startswith("Part") else "Rules in the Preamble", p.split(" ")[0] if f.stem.startswith("Part") else "P", "", f.read_text("utf8"), f"docs/lean/Rules/{f.stem}/", f"docs/lean/Rules/{f.stem}/", 0)
    for k, n, short, d in (("Kernel", "How text works", "Text", "What a text is, and how to cut, compare and quote it"), ("Lang", "The language for bills", "Bills", "How to write an amendment as code"), ("Cases", "Case studies", "Cases", "What happens when you follow a rule to the letter"), ("Model", "How the Constitution works", "Models", "Emergencies, elections, amendments and speech, as mathematics"), ("Drafts", "Bills before Parliament", "Drafts", "Four amendments that are not law yet"), ("Central", "Other laws", "Laws", "Where other laws mention the old criminal codes"), ("Checks", "Mistakes and tests", "Checks", "The mistakes we proved, and tests of the checker itself")):
        room(k, n, short, d, G4, 0)
        fs = {"Drafts": sorted((L / "Bills").glob("*.lean")), "Checks": [L / "Findings.lean", L / "Refs.lean", L / "Charter.lean", L / "Tests" / "Mutation.lean"]}.get(k) or sorted((L / k).glob("*.lean"))
        for f in fs:
            src, m = f.read_text("utf8"), mod(f)
            t = re.search(r"^# (.+)$", src, re.M)
            book(m, re.sub(r"^Case: (.)", lambda z: z[1].upper(), t[1]) if t else f.stem, f.stem[:9], "", src, f"docs/lean/{m}/", f"docs/lean/{m}/", 0)
    rooms[:] = [r for r in rooms if r["b"]]
    for i, r in enumerate(rooms):
        for j in r["b"]:
            books[j]["r"] = i
    out = ROOT / "site" / "dist"
    w = lambda n, x: (out / n).write_text(json.dumps(x, ensure_ascii=False, separators=(",", ":")), "utf8", newline="\n")
    # every theorem that says in words what it proves, with its own lines and no others
    key, files, proofs = {b["k"]: i for i, b in enumerate(books)}, {}, []
    for t in s.thm:
        m = t["f"][len("Leanvidhan/"):-5]
        if t["k"] != "theorem" or not t["d"] or m not in key or m.startswith(("Kernel", "Tests")) or "_accounted" in t["n"]:
            continue
        L2 = files.setdefault(t["f"], (ROOT / t["f"]).read_text("utf8").split("\n"))
        i = j = t["l"] - 1
        while j + 1 < len(L2) and L2[j + 1].strip() and not re.match(r"(/--|theorem|def|end|cite|@|/-!)", L2[j + 1]):
            j += 1
        d = re.sub(r"\s+", " ", re.sub(r"[*`]", "", t["d"])).strip()
        if len(d) > 34 and not d.startswith("...") and not d.endswith("..."):
            proofs.append({"n": t["n"], "d": d, "c": "\n".join(L2[i:j + 1]), "b": m, "l": t["l"]})
    w("library.json", {"proofs": proofs, "rooms": rooms, "books": books, "groups": {G1: "One room for each part. One book for each article.", G2: "One room for each decade. One book for each amendment.", G3: "What every line of the Constitution lets, makes or forbids someone to do.", G4: "Proofs about how the law behaves, the mistakes we found, and the tools."}})
    w("library-text.json", text)
    page("library", "Library", (ROOT / "site" / "library.html").read_text("utf8"), "Browse and search all the Lean code behind the Constitution of India, by subject, with a random proof to start from.", "shelves.js", cls="libp")


def inline(s):
    s = re.sub(r"`([^`]+)`", lambda m: f"<code>{m[1]}</code>", E(s, quote=False))
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"(?<![\w*])\*([^*]+)\*(?!\w)", r"<i>\1</i>", s)
    return re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', s)


def markdown(s):
    """The little of Markdown that docs/ uses."""
    out, L, i = [], s.split("\n"), 0
    while i < len(L):
        l = L[i]
        if l.startswith("```"):
            j = L.index("```", i + 1)
            code = "\n".join(L[i + 1:j])
            out.append('<pre class="lean src plainsrc"><code>' + ("\n".join(paint(code)) if l[3:] == "lean" else E(code)) + "</code></pre>"); i = j + 1
        elif m := re.match(r"(#+) (.+)", l):
            out.append(f"<h{len(m[1])}>{inline(m[2])}</h{len(m[1])}>"); i += 1
        elif l.startswith("|"):
            rows = []
            while i < len(L) and L[i].startswith("|"):
                rows.append([c.strip() for c in re.split(r"(?<!\\)\|", L[i].strip()[1:-1])]); i += 1
            out.append('<div class="scroll"><table><thead><tr>' + "".join(f"<th>{inline(c)}</th>" for c in rows[0]) + "</tr></thead><tbody>" + "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in rows[2:]) + "</tbody></table></div>")
        elif re.match(r"(- |\d+\. )", l):
            tag, items = "ul" if l[0] == "-" else "ol", []
            while i < len(L) and L[i].strip():
                if re.match(r"(- |\d+\. )", L[i]):
                    items.append(re.sub(r"^(- |\d+\. )", "", L[i]))
                else:
                    items[-1] += " " + L[i].strip()
                i += 1
            out.append(f"<{tag} class='steps'>" + "".join(f"<li>{inline(x)}</li>" for x in items) + f"</{tag}>")
        elif l.strip():
            p = []
            while i < len(L) and L[i].strip() and not re.match(r"(```|#|\||- |\d+\. )", L[i]):
                p.append(L[i]); i += 1
            if not p:
                p = [l]; i += 1
            out.append(f"<p>{inline(' '.join(p))}</p>")
        else:
            i += 1
    return "\n".join(out)


def guides(page):
    for f, here in (("writing-bills", "write"), ("reading-rules", "proofs"), ("writing-histories", "proofs")):
        s = (ROOT / "docs" / f"{f}.md").read_text("utf8")
        t = re.match(r"# (.+)", s)[1]
        page(f"docs/{f}", t, f'<div class="w head prose">{markdown(s)}</div><div class="pad"></div>', t, here=here)


def index(s, cases, out):
    """[kind, name, what, address]: everything on the site that has an address, except the words of the articles."""
    X = [["Page", n, d, u] for n, d, u in (("Ask the Constitution", "every day it said some words", "ask/"), ("Workbench", "write a bill", "write/"), ("Learn", "write law in six steps", "learn/"), ("By year", "every amendment and law", "explore/"), ("By article", "every article, every version", "law/"), ("Faults", "everything found wrong", "faults/"), ("Sources", "where every word came from", "sources/"), ("Proofs", "how it is checked", "proofs/"), ("Library", "browse and search all the code", "library/"))]
    X += [["Case", t, d, f"cases/{k}/"] for k, t, d in cases]
    X += [["Article", "Preamble" if a == "PREAMBLE" else a, v["title"] if a != "PREAMBLE" else "We, the people of India", f"law/{a}/"] for a, v in s.V.items()]
    X += [["Bill", f"{b[1:]}", s.agree["bills"][b]["title"], f"explore/{b[1:]}/"] for b in s.agree["bills"]]
    import explore
    X += [["Amendment" if k.isdigit() else "Law", k if k.isdigit() else g["name"], g["name"] + ". " + g["line"] if k.isdigit() else g["line"], f"explore/{explore.slug(int(k) if k.isdigit() else k)}/"] for k, g in explore.GIST.items() if k not in explore.TYPO]
    X += [["Fault", f["head"], f["kind"], f"faults/#f{f['id']}"] for f in s.faults["faults"]]
    X += [["Theorem", t["n"], t["d"], "lean/" + t["f"][len("Leanvidhan/"):-5] + f"/#L{t['l']}"] for t in s.thm]
    X = [[k, n, d, places.move(u.split("#")[0].rstrip("/")) + "/" + ("#" + u.split("#")[1] if "#" in u else "")] for k, n, d, u in X]
    (out / "search.json").write_text(json.dumps(X, ensure_ascii=False, separators=(",", ":")), "utf8", newline="\n")


def sitemap(out, base):
    u = sorted(p.parent.relative_to(out).as_posix() for p in out.rglob("index.html"))
    (out / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"<url><loc>{base}{'' if x == '.' else x + '/'}</loc></url>\n" for x in u) + "</urlset>\n", "utf8", newline="\n")
    (out / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {base}sitemap.xml\n", "utf8", newline="\n")
