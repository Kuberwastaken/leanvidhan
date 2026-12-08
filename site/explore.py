"""Explore: every law by year, every article by version. Used by build.py."""
import html, json, re
from collections import defaultdict
from pathlib import Path
from gen_lean import article as lean_article
from library import paint
from rules import find, lines

ROOT = Path(__file__).resolve().parent.parent
E = lambda s: html.escape(str(s), quote=True)
GIST = json.load(open(ROOT / "data" / "gists.json", encoding="utf8"))
T0, T1 = "1950-01-26", "2026-05-01"
W = lambda t: len(t.split())
TYPO = {"Constitutiton (Seventh Amendment) Act, 1956": 7}


def num(d):
    from datetime import date
    return date(*map(int, d.split("-"))).toordinal()


X = lambda d: (num(d) - num(T0)) / (num(T1) - num(T0)) * 100


def slug(a):
    if isinstance(a, int):
        return str(a)
    return re.sub(r"[^a-z0-9]+", "-", re.sub(r"\(\d+ of \d+\)", "", str(a)).lower()).strip("-")


def atoms(v):
    """Every passage the article has had: [edit that wrote it or -1, words, edit that removed it or None]."""
    L = [[-1, v["adopted"], None]] if v["adopted"] else []
    for k, o in enumerate(v["ops"]):
        if o["op"] in ("omit", "create"):
            for x in L:
                if x[2] is None:
                    x[2] = k
            if o["op"] == "create":
                L.append([k, o["new"], None])
            continue
        p, q, c, put, out = o["pos"], o["pos"] + len(o["old"] or ""), 0, False, []
        for x in L:
            if x[2] is not None:
                out.append(x); continue
            a, b = c, c + len(x[1]); c = b
            if b <= p:
                out.append(x); continue
            if a < p:
                out.append([x[0], x[1][:p - a], None])
            if a < q:
                out.append([x[0], x[1][max(0, p - a):q - a], k])
            if not put:
                out.append([k, o["new"] or "", None]); put = True
            if b > q:
                out.append([x[0], x[1][max(0, q - a):], None])
        if not put:
            out.append([k, o["new"] or "", None])
        L = [x for x in out if x[1]]
    return L


def codes(v):
    """The edits as they stand in the Lean file, one string each."""
    s = lean_article(v)
    i = s.find("edits := [\n")
    if i < 0:
        return []
    body = s[i + 11:s.index("\n  today", i)]
    return [x.strip().rstrip(",").removesuffix("]") if x.strip().endswith("]") else x.strip().rstrip(",") for x in re.split(r"\n(?=    ⟨)", body)]


def short(c, n=90):
    return re.sub(r'law!"((?:[^"\\]|\\.){%d})(?:[^"\\]|\\.)+"' % n, r'law!"\1…"', c)


def marked(before, ops):
    """The text with what these edits took out and put in."""
    seg = [[before or "", 0]] if before else []
    for o in ops:
        if o["op"] == "omit":
            seg = [[t, -1 if s == 0 else s] for t, s in seg if s != 1]; continue
        if o["op"] == "create":
            seg = [[t, -1] for t, s in seg if s != 1] + [[o["new"], 1]]; continue
        p, q, c, put, out = o["pos"], o["pos"] + len(o["old"] or ""), 0, False, []
        for t, s in seg:
            if s == -1:
                out.append([t, s]); continue
            a, b = c, c + len(t); c = b
            if b <= p:
                out.append([t, s]); continue
            if a < p:
                out.append([t[:p - a], s])
            if a < q and s == 0:
                out.append([t[max(0, p - a):q - a], -1])
            if not put:
                out.append([o["new"] or "", 1]); put = True
            if b > q:
                out.append([t[max(0, q - a):], s])
        if not put:
            out.append([o["new"] or "", 1])
        seg = [x for x in out if x[0]]
    out = ""
    for i, (t, s) in enumerate(seg):
        if s == 0:
            k = 150
            if len(t) > 2 * k + 40:
                l = re.sub(r"\S*$", "", t[:k]) if i else ""
                r = re.sub(r"^\S*\s", "", t[-k:]) if i + 1 < len(seg) else ""
                t = l + "… " + r
            out += E(t)
        else:
            tag = "ins" if s == 1 else "del"
            if len(t) > 2600:
                t = re.sub(r"\S*$", "", t[:2500]) + "…"
            out += f"<{tag}>{E(t.rstrip())}</{tag}>" + (t[len(t.rstrip()):])
    return out


class Explore:
    def __init__(x, s, page, day, nth, ERA, PDF):
        x.s, x.page, x.day, x.nth, x.ERA, x.PDF = s, page, day, nth, ERA, PDF
        x.L = {}
        for n in range(1, 107):
            x.L[n] = {"a": n, "y": s.acts[n]["y"], "eds": defaultdict(list), "in": 0, "out": 0, "left": 0, "by": defaultdict(int), "dates": set()}
        x.A = {a: atoms(v) for a, v in s.V.items()}
        x.code = {a: codes(v) for a, v in s.V.items()}
        key = lambda e: TYPO.get(e["act"], e["act"])
        for a, v in s.V.items():
            for k, o in enumerate(v["ops"]):
                n = key(o["e"])
                if n not in x.L:
                    m = re.search(r"\b(19|20)\d\d\b", str(n))
                    x.L[n] = {"a": n, "y": int(m[0]) if m and not str(n).startswith("C.O") else int(o["e"]["date"][:4]), "eds": defaultdict(list), "in": 0, "out": 0, "left": 0, "by": defaultdict(int), "dates": set()}
                l = x.L[n]
                l["eds"][a].append(k); l["dates"].add(o["e"]["date"])
            for src, w, dead in x.A[a]:
                n = W(w)
                if src >= 0:
                    l = x.L[key(v["ops"][src]["e"])]
                    l["in"] += n
                    if dead is None:
                        l["left"] += n
                    else:
                        l["by"][key(v["ops"][dead]["e"])] += n
                if dead is not None:
                    x.L[key(v["ops"][dead]["e"])]["out"] += n

    def name(x, n):
        return f"{x.nth(n)} Amendment" if isinstance(n, int) else "The official print, 2026" if n == "PRINT" else "Presidential Order " + n if n.startswith("C.O") else re.sub(r" \(\d+ of \d+\)", "", n)

    # ---------------------------------------------------------------- by year
    def years(x):
        s, rows = x.s, defaultdict(list)
        top = max(max(l["in"], l["out"]) for l in x.L.values())
        bar = lambda n: f"{(n / top) ** .5 * 100:.1f}%"
        for n, l in x.L.items():
            g = GIST[str(n)]
            arts = list(l["eds"])
            nums = [a for a in arts if a != "PREAMBLE"]
            chips = ", ".join(nums[:14]) + (f" and {len(nums) - 14} more" if len(nums) > 14 else "")
            ks = [(a, k) for a in arts for k in l["eds"][a]]
            code = "\n".join(f"-- {'the Preamble' if a == 'PREAMBLE' else 'article ' + a}\n{short(x.code[a][k], 70)}" for a, k in ks[:2]) + (f"\n-- and {len(ks) - 2} more" if len(ks) > 2 else "") if ks else "-- no article changes, so there is no edit"
            big = str(n) if isinstance(n, int) else "Order" if str(n).startswith("C.O") else "Print" if n == "PRINT" else "Act"
            rows[l["y"]].append((0 if isinstance(n, int) else 1, n if isinstance(n, int) else 0, f'''<a class="act e{x.ERA(n)}" data-t="{'amendment' if isinstance(n, int) else 'other'}" href="{slug(n)}/"><span class="no{'' if isinstance(n, int) else ' wd'}">{big}</span><span class="ab"><b>{E(g["name"])}</b><span class="pl">{E(g["line"])}</span><code class="ln8">{chr(10).join(paint(code))}</code><span class="k">{("The Preamble" + (", and a" if nums else "") if len(nums) < len(arts) else "A") * bool(arts) + (f"rticle{'s' if len(nums) > 1 else ''} {E(chips)}" if nums else "") if arts else "Schedules only"}</span></span><span class="io" aria-label="{l['in']} words in, {l['out']} out"><i class="i" style="width:{bar(l['in'])}"></i><em>{f"+{l['in']:,}" if l['in'] else ""}</em><i class="o" style="width:{bar(l['out'])}"></i><em>{f"−{l['out']:,}" if l['out'] else ""}</em></span></a>'''))
        for b, (st, _, _, what, _) in s.STATUS.items():
            r, n = s.agree["bills"][b], int(b[1:])
            src = (ROOT / "Leanvidhan" / "Bills" / f"{b}.lean").read_text("utf8")
            cl = re.findall(r'^  clause .*$', src, re.M)
            code = "\n".join(re.sub(r'"((?:[^"\\]|\\.){60})(?:[^"\\]|\\.)+"', r'"\1…"', c.strip()) for c in cl[:2]) + f"\n-- and {len(cl) - 2} more"
            rows[2024 if n == 129 else 2025 if n == 130 else 2026].append((2, n, f'''<a class="act bl" data-t="bill" href="{n}/"><span class="no">{n}</span><span class="ab"><b>{E(what)}</b><span class="pl">A bill, not yet law. {E(st)}. {len(r["steps"])} clauses fit the text, and {len(r["fell"])} of {r["tests"]} tests would no longer hold.</span><code class="ln8">{chr(10).join(paint(code))}</code><span class="k">Bill</span></span><span class="io"></span></a>'''))
        law = lambda y, name, line, code, href, kind: rows[y].append((3, 0, f'''<a class="act st8" data-t="other" href="{href}"><span class="no wd">Act</span><span class="ab"><b>{name}</b><span class="pl">{line}</span><code class="ln8">{chr(10).join(paint(code))}</code><span class="k">{kind}</span></span><span class="io"></span></a>'''))
        law(2026, "Income tax for 2026-27", "The slabs, the relief above ₹12 lakh, the surcharge and the cess, as a function from what you earn to what you keep.", "def kept (y : Nat) : Nat := 1000000 * y - payable y\ntheorem four_paise_poorer (h : Band y) : kept (y + 1) + 40000 = kept y", "../cases/the-raise/", "Income-tax Act, 2025 and Finance Act, 2026")
        law(2024, "The old criminal codes, still cited", "The Penal Code, the Code of Criminal Procedure and the Evidence Act were replaced. Here is every section of a central Act that still names them.", "-- one line for each citation, with the sentence around it", "../lean/Central/", "861 central Acts")
        out, rail = "", ""
        yw = {y: sum(l["in"] + l["out"] for l in x.L.values() if l["y"] == y) for y in range(1950, 2027)}
        m = max(yw.values())
        for y in range(1950, 2027):
            r = "".join(h for _, _, h in sorted(rows[y], key=lambda t: t[:2]))
            rail += f'<a href="#y{y}"{"" if r else " class=no-y"}><span>{y if y % 10 == 0 else ""}</span><i style="width:{(yw[y] / m) ** .5 * 100:.0f}%"></i></a>'
            if y == 1950:
                r = f'''<a class="act e0" data-t="other" href="../law/"><span class="no wd">1949</span><span class="ab"><b>The Constitution is adopted</b><span class="pl">A Preamble and 395 articles, in force from 26 January 1950. 56,380 words, of which 45,160 are still there.</span><code class="ln8">{chr(10).join(paint('def a21 : Article where' + chr(10) + '  adopted := some law!"No person shall be deprived of his life or personal liberty except according to procedure established by law. "'))}</code><span class="k">396 provisions</span></span><span class="io"></span></a>''' + r
            if r:
                out += f'<section class="yr" id="y{y}"><h2>{y}</h2><div>{r}</div></section>'
        body = f'''<div class="w xh"><h1>Every law, year by year</h1><p class="lede">All 106 amendments, the ordinary Acts and orders that also changed the text, and the bills now pending. Every change to an article is written in Lean, and runs.</p>{x.nav("year")}
<div class="ctl"><div class="tabs" id="xm" role="group" aria-label="Show"><button data-m="plain" aria-pressed="true">In plain words</button><button data-m="lean" aria-pressed="false">In Lean</button></div><label>Find <input id="xq" type="search" placeholder="panchayat, 1976, article 19" autocomplete="off"></label></div></div>
<div class="w years"><nav class="rail" aria-label="Years">{rail}</nav><div id="xl">{out}</div></div>'''
        x.page("explore", "Explore", body, "Every amendment to the Constitution of India, year by year, in plain words and in Lean 4.", "explore.js", here="explore", cls="xp")

    def nav(x, on):
        return f'<nav class="subn" aria-label="Explore"><a href="../explore/"{" aria-current=page" if on == "year" else ""}>By year</a><a href="../law/"{" aria-current=page" if on == "art" else ""}>By article</a></nav>'

    # ---------------------------------------------------------------- one law
    def law(x, n, prev, nxt):
        s, l, g = x.s, x.L[n], GIST[str(n)]
        src = ""
        if isinstance(n, int) and f"acts/{s.acts[n]['file']}" in s.url:
            src = f'<a href="{E(s.url["acts/" + s.acts[n]["file"]]["url"])}">Read the Act</a>'
        dates = sorted(l["dates"])
        when = "Changed no article, only the Schedules." if not dates else f"In force {x.day(dates[0])}" + (f" to {x.day(dates[-1])}, in {len(dates)} steps." if len(dates) > 1 else ".")
        fate = ""
        if l["in"] and n != "PRINT":
            by = sorted(l["by"].items(), key=lambda t: -t[1])
            seg = f'<i class="e{x.ERA(n)}" style="width:{l["left"] / l["in"] * 100:.2f}%"></i>' + "".join(f'<i class="gone8 e{x.ERA(b)}" style="width:{c / l["in"] * 100:.2f}%" title="{E(x.name(b))}"></i>' for b, c in by)
            txt = f'It wrote {l["in"]:,} words. ' + ("All of them are still law." if l["left"] == l["in"] else (f'{l["left"]:,} are still law. ' if l["left"] else "None is still law. ") + "The rest went with " + ", ".join(f'<a href="../{slug(b)}/">{"the " if isinstance(b, int) else ""}{E(x.name(b))}</a> ({c:,})' for b, c in by[:4]) + (f" and {len(by) - 4} others" if len(by) > 4 else "") + ".")
            fate = f'<div class="fate"><div class="fb">{seg}</div><p>{txt}</p></div>'
        rows = ""
        for a, ks in l["eds"].items():
            v = s.V[a]
            for d in sorted({v["ops"][k]["e"]["date"] for k in ks}):
                kk = [k for k in ks if v["ops"][k]["e"]["date"] == d]
                before = v["adopted"] if kk[0] == 0 else v["snaps"][kk[0] - 1]
                code = "\n".join(short(x.code[a][k], 260) for k in kk)
                t = "The Preamble" if a == "PREAMBLE" else f"{a}. {v['title']}"
                rows += f'<section class="chg" id="a{a}"><div><h3><a href="../../law/{a}/#{d}">{E(t)}</a></h3><p class="law df">{marked(before, [v["ops"][k] for k in kk])}</p></div><pre class="lean src plainsrc"><code>{chr(10).join(paint(code))}</code></pre></section>'
        thm = f"act{n}_wrote" if isinstance(n, int) else ""
        ok = thm and (ROOT / "Leanvidhan" / "Acts" / f"A{n:03d}.lean").exists() if isinstance(n, int) else False
        pf = f'<p class="k">The words it put in are checked against the text of the Act: <a href="../../lean/Acts/A{n:03d}/"><code>{thm}</code></a>.</p>' if ok else ""
        lab = lambda m: f"{m}" if isinstance(m, int) else x.name(m)
        body = f'''<div class="w ah"><p class="crumb"><a href="../">Explore</a> <a href="../#y{l["y"]}">{l["y"]}</a></p><div class="big8"><span class="no e{x.ERA(n)}">{n if isinstance(n, int) else ""}</span><div><h1>{E(g["name"])}</h1><p class="lede">{E(g["line"])}</p></div></div>
<div class="two8"><div><p>{E(g["more"])}</p><p class="k">{E(x.name(n))}{f", {l['y']}" if isinstance(n, int) else ""}. {when} {src}</p></div>{fate or "<div></div>"}</div></div>
<div class="w">{f'<div class="chh"><h2>{len(l["eds"])} article{"s" if len(l["eds"]) != 1 else ""} changed</h2><h2>The same, in Lean</h2></div>{rows}{pf}' if rows else '<p>The Schedules are not yet in Lean, so there is nothing to run here.</p>'}
<nav class="pn">{f'<a href="../{slug(prev)}/"><span class="k">Before</span>{E(x.name(prev))}: {E(GIST[str(prev)]["name"])}</a>' if prev else "<span></span>"}{f'<a href="../{slug(nxt)}/"><span class="k">After</span>{E(x.name(nxt))}: {E(GIST[str(nxt)]["name"])}</a>' if nxt else ""}</nav></div>'''
        x.page(f"explore/{slug(n)}", f"{x.name(n)}: {g['name']}", body, f"{g['line']} {g['more']}", here="explore", cls="actp")

    # ---------------------------------------------------------------- by article
    def vers(x, a):
        """[from, to, who wrote it or None if gone, index of the last edit]"""
        v = x.s.V[a]
        out = [[T0, None, 0, -1]] if v["adopted"] else []
        for k, o in enumerate(v["ops"]):
            d, w = o["e"]["date"], None if o["op"] == "omit" else TYPO.get(o["e"]["act"], o["e"]["act"])
            if out and out[-1][0] == d:
                out[-1][2:] = [w, k]
            else:
                if out:
                    out[-1][1] = d
                out.append([d, None, w, k])
        if out:
            out[-1][1] = T1
        return out

    def track(x, a, tag="i"):
        h = ""
        for i, (d, e, w, k) in enumerate(x.vers(a)):
            if w is None:
                continue
            t = f"{x.day(d)} to {'today' if e == T1 else x.day(e)}: {'as adopted' if w == 0 else x.name(w)}"
            st = f"left:{X(d):.2f}%;width:{max(.25, X(e) - X(d)):.2f}%"
            c = 0 if w == 0 else x.ERA(w)
            h += f'<button class="e{c}" style="{st}" data-i="{i}" data-d="{d}" aria-label="{E(t)}" title="{E(t)}"></button>' if tag == "button" else f'<i class="e{c}" style="{st}"></i>'
        return h

    def ledger(x):
        s = x.s
        nf = defaultdict(int)
        for f in s.faults["faults"]:
            if f["art"]:
                nf[f["art"]] += 1
        out, part = "", None
        for a, v in s.V.items():
            if v["part"] != part:
                part = v["part"]
                out += f'<h2 class="lp8" id="part-{part}">{"Preamble" if a == "PREAMBLE" else f"Part {part}"}<span>{E(s.part.get(part, "")) if a != "PREAMBLE" else ""}</span></h2>'
            n = len({o["e"]["date"] for o in v["ops"]})
            fl = " ".join(k for k, c in (("same", n == 0), ("gone", not v["today"]), ("fault", nf[a] > 0), ("many", n >= 5), ("new", not v["adopted"])) if c)
            out += f'<a class="lr{"" if v["today"] else " off"}" href="{a}/" data-f="{fl}" data-n="{n}"><b>{a if a != "PREAMBLE" else ""}</b><span class="lt">{E(v["title"] if a != "PREAMBLE" else "We, the people of India")}</span><span class="tk">{x.track(a)}</span><span class="ct">{n or ""}</span><span class="ct">{len(s.rules.get(a, [])) or ""}</span><span class="ct">{"●" if nf[a] else ""}</span></a>'
        ax = "".join(f'<span style="left:{X(f"{y}-01-26"):.1f}%">{y}</span>' for y in range(1950, 2021, 10))
        body = f'''<div class="w xh"><h1>Every article, every version</h1><p class="lede">{s.sum["provisions"]} provisions on one clock. A change of colour is a change of words. Open one to read it on any day, with its rules and its Lean.</p>{x.nav("art")}
<div class="ctl"><div class="tabs" id="lf" role="group" aria-label="Which articles"></div><label>Find <input id="lq" type="search" placeholder="21, speech, Governor" autocomplete="off"></label></div></div>
<div class="w led"><div class="lr lhd"><b></b><span class="lt" id="lcount"></span><span class="tk ax">{ax}</span><span class="ct">Changes</span><span class="ct">Rules</span><span class="ct">Faults</span></div><div id="ll">{out}</div><div id="lv" hidden><span></span></div></div>'''
        x.page("law", "Every article", body, "Every article of the Constitution of India on one timeline, with every version it has had.", "ledger.js", here="explore", cls="xp")

    def article(x, a, prev, nxt, where):
        s, v = x.s, x.s.V[a]
        t, E1 = v["today"], x.ERA
        V = x.vers(a)
        rs = sorted(((*find(t, r["q"]), r) for r in s.rules.get(a, [])), key=lambda q: q[0]) if t else []
        rows = ""
        if t:
            for p0, p1 in lines(t):
                mine = [(i, r) for i, (p, q, r) in enumerate(rs) if p0 <= p < p1]
                txt, cur = "", p0
                for p, q, i in sorted({(rs[i][0], min(rs[i][1], p1), i) for i, _ in mine}):
                    if p < cur:
                        continue
                    txt += E(t[cur:p]) + f'<mark data-r="{i}">{E(t[p:q])}</mark>'
                    cur = q
                txt += E(t[cur:p1])
                li = ""
                for i, r in mine:
                    ex = "".join(f'<span class="c">{w} {E("; ".join(r[k]) if isinstance(r[k], list) else r[k])}</span>' for k, w in (("if", "if"), ("unless", "unless"), ("when", "when")) if r.get(k))
                    li += f'<li data-r="{i}">{s.rule_head(r)} {E(r["what"])}{ex}</li>'
                rows += f'<div class="ln"><p class="law">{txt}</p><ul class="rl">{li}</ul></div>'
        ln = lambda r, k: f'<a href="../{r[k]}/" title="{E(s.V[r[k]]["title"])}">{r[k]}</a>'
        outs, ins = (", ".join(dict.fromkeys(ln(r, k) for r in q)) for q, k in ((s.out_refs[a], "to"), (s.in_refs[a], "from")))
        fl = "".join(f'<li><a href="../../faults/#f{f["id"]}">{E(f["head"])}</a></li>' for f in s.faults["faults"] if f["art"] == a or f.get("other") == a)
        th = [q for q in s.thm if a in q["a"] and q["g"] not in ("Findings", "Refs")]
        thl = "".join(f'<li><a href="{s.REPO}{q["f"]}#L{q["l"]}">{E(re.sub(r"[*]{2}", "", q["d"])) or "<code>" + E(q["n"]) + "</code>"}</a></li>' for q in th[:10])
        f, l = where
        src = short(lean_article(v), 420)
        pg = s.T[a]["pages"]
        title = v["title"] if a != "PREAMBLE" else "We, the people of India"
        data = {"a": v["adopted"], "o": [[TYPO.get(o["e"]["act"], o["e"]["act"]), str(o["e"].get("sec") or ""), o["e"]["date"], o["op"], o.get("pos", 0), len(o.get("old") or ""), o.get("new") or ""] for o in v["ops"]],
                "v": [[d, e, None if w is None else 0 if w == 0 else x.name(w), slug(w) if w else "", k, 0 if not w else E1(w)] for d, e, w, k in V], "t": bool(t)}
        ax = "".join(f'<span style="left:{X(f"{y}-01-26"):.1f}%">{y}</span>' for y in (1950, 1960, 1970, 1980, 1990, 2000, 2010, 2020))
        n = len([q for q in V if q[2] is not None])
        dn = "" if t or V else '<p class="lede">It was enacted, but never brought into force.</p>'
        peers = [b for b in s.V if s.V[b]["part"] == v["part"]]
        side = "".join(f'<a href="../{b}/"{" aria-current=page" if b == a else ""}{" class=off" if not s.V[b]["today"] else ""}><b>{b if b != "PREAMBLE" else ""}</b>{E(s.V[b]["title"] if b != "PREAMBLE" else "Preamble")}</a>' for b in peers)
        blob = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<" + chr(92) + "/")
        body = f'''<div class="w artw"><aside class="idx"><p class="crumb"><a href="../">Every article</a></p><h2><a href="../#part-{v["part"]}">{f"Part {v['part']}" if a != "PREAMBLE" else "Preamble"}</a></h2><p class="k">{E(s.part.get(v["part"], "")) if a != "PREAMBLE" else ""}</p><nav aria-label="Articles in this Part">{side}</nav></aside>
<article class="am"><header><span class="an">{a if a != "PREAMBLE" else ""}</span><h1>{E(title)}</h1></header>{dn}
<div class="vt"><div class="vtt" id="vt">{x.track(a, "button")}</div><div class="vax">{ax}</div></div>
<div class="vsay"><p id="vsay">{n} version{"s" if n != 1 else ""}{"" if n > 1 else ". Never changed since " + (x.day(V[0][0]) if V else "")}.</p><div class="tabs" id="vm" role="group" aria-label="Show"></div></div>
<div id="today">{rows or ('<p class="law">' + E(next((q for q in reversed([v["adopted"]] + v["snaps"]) if q), "")) + "</p>" if V else "")}</div><div id="then" hidden></div>
<div id="leanv" hidden><pre class="lean src plainsrc"><code>{chr(10).join(paint(src))}</code></pre><p class="k">Lean starts from <code>adopted</code>, makes each edit in turn, and checks that it arrives at <code>today</code>. <a href="{s.REPO}{f}#L{l}">The whole file</a></p></div>
<footer class="af">{f"<div><h2>Names</h2><p>{outs}</p></div>" if outs else ""}{f"<div><h2>Named by</h2><p>{ins}</p></div>" if ins else ""}{f"<div><h2>Faults</h2><ul>{fl}</ul></div>" if fl else ""}{f"<div><h2>Proved about it</h2><ul>{thl}</ul></div>" if thl else ""}{"<div><h2>Notes</h2>" + "".join(f"<p>{E(q)}</p>" for q in v["notes"]) + "</div>" if v["notes"] else ""}
<div><h2>Source</h2><p><a href="{x.PDF}#page={pg[0]}">Constitution of India, 1 May 2026, PDF page {pg[0]}</a>. <a href="{s.REPO}data/history/{a}.json">Its history as data</a>{f', <a href="{s.REPO}data/rules/{a}.json">its rules</a>' if t else ""}.{f' <a href="../../write/#amend-{a}">Amend it</a>.' if t else ""}</p></div></footer>
<nav class="pn">{f'<a href="../{prev}/"><span class="k">Before</span>{"Preamble" if prev == "PREAMBLE" else prev + ". " + E(s.V[prev]["title"])}</a>' if prev else "<span></span>"}{f'<a href="../{nxt}/"><span class="k">After</span>{nxt}. {E(s.V[nxt]["title"])}</a>' if nxt else ""}</nav>
</article></div><script type="application/json" id="art">{blob}</script>'''
        x.page(f"law/{a}", (f"Article {a}: " if a != "PREAMBLE" else "Preamble: ") + title, body, f"{title}. Every version since 1950, the rules in it, and the Lean that checks it.", "article.js", here="explore", cls="artp")

    def build(x):
        x.years()
        order = sorted(x.L, key=lambda n: (x.L[n]["y"], 0 if isinstance(n, int) else 1, n if isinstance(n, int) else 0, str(n)))
        for i, n in enumerate(order):
            x.law(n, order[i - 1] if i else None, order[i + 1] if i + 1 < len(order) else None)
        x.ledger()
        ids, mods = list(x.s.V), {}
        for f in (ROOT / "Leanvidhan" / "Const").glob("*.lean"):
            for i, l in enumerate(f.read_text("utf8").split("\n"), 1):
                m = re.match(r"def (\w+) : Article", l)
                if m:
                    mods[m[1]] = (f"Leanvidhan/Const/{f.name}", i)
        for i, a in enumerate(ids):
            x.article(a, ids[i - 1] if i else None, ids[i + 1] if i + 1 < len(ids) else None, mods["preamble" if a == "PREAMBLE" else "a" + a])
