"""Write the Constitution, its Acts and its history as Lean: Leanvidhan/Const/*.lean and Leanvidhan/Acts/*.lean.

The replay compares letters and digits only. The Lean files are exact, so each
surviving character takes the case and punctuation of today's print, in every
earlier version too. Words that died before 2026 keep the dress of their source.

Also writes build/versions.json, which the site and the reference checker read.
"""
import json, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from replay import BODY, Bad, Book, CORE, H, core, differences, locate

ROMAN = "I II III IV IVA V VI VII VIII IX IXA IXB X XI XII XIII XIV XIVA XV XVI XVII XVIII XIX XX XXI XXII".split()


class Cell:
    __slots__ = ("c", "d", "post")
    def __init__(s, c, d, post=""):
        s.c, s.d, s.post = c, d, post
    def __getitem__(s, i):              # replay.locate reads c[0]
        return s.c


def cells(t):
    out, lead = [], ""
    for ch in t:
        if ch.isascii() and CORE.match(ch.lower()):
            out.append(Cell(ch.lower(), lead + ch)); lead = ""
        elif out and not lead and ch not in '"[':
            out[-1].post += ch
        elif out and ch in '"[' and not out[-1].post.endswith((" ", "-", "\n")) and out[-1].post.strip() == "":
            out[-1].post += ch
        else:
            lead += ch
    if lead and out:
        out[-1].post += lead
    return out


text = lambda cs: "".join(x.d + x.post for x in cs)


def polish(s):
    """Scanner dirt in words that did not survive to 2026. Letters and digits are never touched."""
    s = re.sub(r"\s*[|_^~]+\s*", " ", s)
    s = re.sub(r"(\(\d+[A-Z]?\)|\([a-z]{1,2}\))\.(?=\s)", lambda m: m[1], s)
    s = re.sub(r"(and|or)\.(?=\s\()", lambda m: m[1], s)
    return re.sub(r"\s+", " ", s).strip()


def today_text(B, a):
    r = B.today[a]
    w = r["words"]
    s = list(w)
    for b in r["breaks"]:
        if 0 < b <= len(w) and s[b - 1] == " ":
            s[b - 1] = "\n"
    w = "".join(s)
    m = BODY.match(w) if a != "PREAMBLE" else None
    body = w[m.end():] if m else w
    title = re.sub(r"\s+", " ", m[1]).strip(" .[]") if m else ("Preamble" if a == "PREAMBLE" else "")
    return title, asciify(re.sub(r"[ ]*\n[ ]*", "\n", body).strip()) + "\n"


def asciify(s):
    return "".join(c if c.isascii() else {"\u2033": '"', "\u20b9": "Rs. "}.get(c, "") for c in s)


def versions(B, a):
    """Yield (title, adopted, [(edit, pos, old, new)], [text after each splice], today)."""
    f = H / f"{a}.json"
    h = json.load(open(f, encoding="utf8")) if f.exists() else {"edits": []}
    base = B.adopted.get(a)
    for wrong, right in h.get("base_fix", []):
        base = base.replace(wrong, right)
    st = cells(polish(asciify(base)) + " ") if base else None
    adopted = list(st) if st else None
    ops, snaps = [], []
    edits = sorted(h["edits"], key=lambda e: (e["date"], e["act"] if isinstance(e["act"], int) else 500))
    for e in edits:
        if e.get("new") is None:
            ops.append((e, "omit", None, None, None)); st = None; snaps.append(None); continue
        if st is None:
            st = cells(asciify(e["new"]).strip() + " ")
            ops.append((e, "create", 0, None, list(st))); snaps.append(list(st)); continue
        for i, j in reversed(locate(st, e)):
            new = cells(asciify(e["new"]).strip() + " ") if core(e["new"]) else []
            ops.append((e, "splice", st[:i], st[i:j], new))
            st = st[:i] + new + st[j:]
            snaps.append(st)
    title, tgt = today_text(B, a)
    alive = B.target(a) is not None
    if not alive and st is not None:
        return None
    if alive:
        want = cells(tgt)
        if [x.c for x in want] != [x.c for x in (st or [])]:
            return None
        for x, y in zip(st, want):
            x.d, x.post = y.d, y.post
    out = []
    for (e, kind, pre, old, new) in ops:
        if kind == "omit":
            out.append({"e": e, "op": "omit"})
        elif kind == "create":
            out.append({"e": e, "op": "create", "new": text(new)})
        else:
            out.append({"e": e, "op": "splice", "pos": len(text(pre)), "old": text(old), "new": text(new)})
    return {"id": a, "title": title, "adopted": text(adopted) if adopted else None, "ops": out,
            "snaps": [None if s is None else text(s) for s in snaps], "today": tgt if alive else None,
            "notes": h.get("notes", []), "by": h.get("by", "unchanged"), "part": B.today[a].get("part", ""),
            "chapter": B.today[a].get("chapter", ""), "group": B.today[a].get("group", "")}


NL, NL2 = chr(10), "," + chr(10)
q = lambda s: '"' + s.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n") + '"'
law = lambda s: "law!" + q(s)
name = lambda a: "preamble" if a == "PREAMBLE" else "a" + a


def source(e):
    a = e["act"]
    if isinstance(a, int):
        return f".amendment {a}"
    if a == "PRINT":
        return ".print"
    if a == "COURT":
        return f".court {q(e.get('sec') or '')}"
    return f".instrument {q(asciify(a))}"


def article(v):
    n = name(v["id"])
    L = [f"/-- Article {v['id']}. {asciify(v['title'])} -/" if v["id"] != "PREAMBLE" else "/-- The Preamble -/", f"def {n} : Article where",
         f"  id := {q(v['id'])}", f"  title := {q(asciify(v['title']))}", f"  part := {q(v['part'])}",
         f"  adopted := {'some ' + law(v['adopted']) if v['adopted'] else 'none'}"]
    if not v["ops"]:
        L.append("  edits := []")
    else:
        L.append("  edits := [")
        rows = []
        for o in v["ops"]:
            e = o["e"]
            day = e["date"].replace("-", "")
            op = ".omit" if o["op"] == "omit" else f".create {law(o['new'])}" if o["op"] == "create" else f".splice {o['pos']} {law(o['old'])} {law(o['new'])}"
            rows.append(f"    ⟨{source(e)}, {q(asciify(str(e.get('sec') or '')))}, {day}, {op}⟩")
        L.append(",\n".join(rows) + "]")
    L.append(f"  today := {'some ' + law(v['today']) if v['today'] else 'none'}")
    return "\n".join(L)


def acts(B, V, where):
    """One module per Act: its words, and a proof that what it is credited with are its words."""
    out = ROOT / "Leanvidhan" / "Acts"
    out.mkdir(parents=True, exist_ok=True)
    for f in out.glob("*.lean"):
        f.unlink()
    by, loose, files = {}, [], []
    for a, v in V.items():
        for k, o in enumerate(v["ops"]):
            n = o["e"]["act"]
            if isinstance(n, int) and core(o.get("new") or ""):
                by.setdefault(n, []).append((a, k, core(o["new"])))
    proved = 0
    for n in sorted(by):
        t, rows, mods = B.actcore.get(n, ""), [], set()
        for a, k, c in by[n]:
            i = t.find(c)
            if i < 0:
                loose.append({"act": n, "art": a, "edit": k, "share": B.provenance(n, c), "grade": B.acts[n]["grade"]}); continue
            rows.append(f"  ({i}, nthNew {name(a)}.edits {k})"); mods.add(where[a])
        if not rows:
            continue
        proved += len(rows)
        files.append(f"A{n:03d}")
        src = [f"import Leanvidhan.Const.{m}" for m in sorted(mods)] + [
            "/-! Generated by tools/gen_lean.py. Do not edit. -/", "namespace Vidhan", "",
            f"/-- The Constitution ({n}) Amendment Act: the words of the Legislative Department's PDF ({B.acts[n]['file']}), letters, digits and parentheses. -/",
            f"def act{n} : Text := {law(t)}", "", "/-- Where in the Act each inserted passage stands. -/",
            f"def act{n}_quotes : List (Nat × Text) := [", NL2.join(rows) + "]", "",
            "/-- Every passage listed is in the Act, letter for letter. -/",
            f"theorem act{n}_wrote : act{n}_quotes.all (fun q => act{n}.has q.1 q.2.fold) = true := by decide +kernel", "", "end Vidhan", ""]
        (out / f"A{n:03d}.lean").write_text(NL.join(src), "utf8", newline=NL)
    json.dump(loose, open(ROOT / "data" / "unverified_passages.json", "w", encoding="utf8", newline=NL), indent=0)
    print("passages proved to be the Act's own words:", proved, "; not proved:", len(loose))
    return files


def main():
    B = Book()
    V, skipped = {}, []
    for a in B.today:
        if a[0] in "SA":
            continue
        try:
            v = versions(B, a)
        except Bad as x:
            v = None
        if v is None:
            skipped.append(a)
        else:
            V[a] = v
    (ROOT / "build").mkdir(exist_ok=True)
    json.dump(V, open(ROOT / "build" / "versions.json", "w", encoding="utf8"), ensure_ascii=False)
    out = ROOT / "Leanvidhan" / "Const"
    out.mkdir(parents=True, exist_ok=True)
    for f in out.glob("*.lean"):
        f.unlink()
    parts = {}
    for a, v in V.items():
        key = "Opening" if a == "PREAMBLE" else "Part" + v["part"]
        if v["part"] in ("V", "VI", "XII", "XXI"):        # long Parts are cut by article number
            key += "_" + str((int(re.match(r"\d+", a)[0])) // 50 * 50)
        parts.setdefault(key, []).append(v)
    for k, vs in parts.items():
        names = [name(v["id"]) for v in vs]
        src = ["import Leanvidhan.Kernel.Syntax", "import Leanvidhan.Kernel.History",
               "/-! Generated by tools/gen_lean.py from data/. Do not edit: edit the data and run it again. -/", "namespace Vidhan", ""]
        src += [article(v) + "\n" for v in vs]
        src += [f"def {k[0].lower() + k[1:]} : List Article := [{', '.join(names)}]", "",
                "/-- Each article here: the 1949 text, put through every edit in order, is today's official text. -/",
                f"theorem {k[0].lower() + k[1:]}_ok : {k[0].lower() + k[1:]}.all Article.ok = true := by decide +kernel", "",
                "/-- Each word of today's text here is traced to 1949 or to a named edit. -/",
                f"theorem {k[0].lower() + k[1:]}_accounted : {k[0].lower() + k[1:]}.all Article.accounted = true := by decide +kernel", "", "end Vidhan", ""]
        (out / f"{k}.lean").write_text("\n".join(src), "utf8", newline="\n")
    files = acts(B, V, {v["id"]: k for k, vs in parts.items() for v in vs})
    for mod, names, what in (("Const", list(parts), "The Constitution, Part by Part."), ("Acts", files, "The Amendment Acts and what each one wrote.")):
        src = [f"import Leanvidhan.{mod}.{k}" for k in names] + [f"/-! {what} Generated by tools/gen_lean.py. -/", ""]
        if mod == "Const":
            low = [k[0].lower() + k[1:] for k in names]
            src += ["namespace Vidhan", "", "/-- Every provision, in order. -/", f"def constitution : List Article := {' ++ '.join(low)}", "", "end Vidhan", ""]
        (ROOT / "Leanvidhan" / f"{mod}.lean").write_text(NL.join(src), "utf8", newline=NL)
    print(len(V), "articles in", len(parts), "files; not yet matching:", len(skipped), " ".join(skipped))


if __name__ == "__main__":
    main()
