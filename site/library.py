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
    X = [["Page", n, d, u] for n, d, u in (("Ask the Constitution", "every day it said some words", "ask/"), ("Workbench", "write a bill", "write/"), ("Learn", "write law in six steps", "learn/"), ("By year", "every amendment and law", "explore/"), ("By article", "every article, every version", "law/"), ("Faults", "everything found wrong", "faults/"), ("Sources", "where every word came from", "sources/"), ("Proofs", "how it is checked", "proofs/"), ("The Lean", "all the files", "lean/"))]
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
