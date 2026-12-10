"""Every reference from one article to another, on every date -> data/references.json and Leanvidhan/Refs.lean

A reference is followed to the article it names and, where it gives one, the
clause. Targets are looked up in the text of the same day, so the output says
not only which references dangle but from when, until when, and which Act did it.
"""
import json, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from gen_lean import NL, NL2, law, name

END = "2026-05-01"
NUM = r"\d{1,3}(?:-?[A-Z]{1,2})?(?![a-z0-9])"
LIST = rf"{NUM}(?:(?:, | and | or | to | and article | or article |, article |, and ){NUM})*"
REF = re.compile(rf"(?:(?P<cl>clauses?) \((?P<c>\d+[A-Z]*)\)(?:(?: and | or | to |, )\((?P<c2>\d+[A-Z]*)\))* of (?:the said )?)?\barticles? (?P<a>{LIST})")
# "article 5 of the Government of India Act" and the like point outside the Constitution
OUTSIDE = re.compile(r"^ of (?:the|that) (?!Constitution)(?:[A-Z][\w,' ()-]+(?:Act|Order|Treaty)|Order|Act|Instrument)")


def days(v):
    """[(from, to, text)] for one article; `to` is exclusive, None for still so."""
    out, t, d = [], v["adopted"], "1950-01-26"
    for o, s in zip(v["ops"], v["snaps"]):
        e = o["e"]["date"]
        if e > d:
            out.append((d, e, t))
            d = e
        t = s
    out.append((d, None, t))
    # an edit on the commencement day itself (C.O. 3) replaces the adopted text
    return out


def clauses(t):
    """Where each clause begins: its number at the start of the article or of a line. A "(1)" in the middle of a
    sentence ("under clause (1)") is a mention, not the clause. Some earlier texts were kept partly or wholly as one
    line; for a number with no line of its own, its first appearance after a space or a stop is taken, as a clause
    comes before mentions of it. Refs.lean proves that each clause it relies on today starts a line."""
    out = {}
    for m in re.finditer(r"(?:^|(?<=\n))\((\d+[A-Z]*)\)", t):
        out.setdefault(m[1], m.start(1) - 1)
    for m in re.finditer(r"(?:^|(?<=[\s\-.:;]))\((\d+[A-Z]*)\)", t):
        out.setdefault(m[1], m.start(1) - 1)
    return out


def expand(s, order):
    out = []
    for m in re.finditer(rf"({NUM})( to )?", s):
        a = m[1].replace("-", "")
        out.append((a, m.start(1)))
        if m[2]:
            nxt = re.match(NUM, s[m.end():])
            if nxt and a in order and nxt[0] in order:
                out += [(x, -1) for x in order[order.index(a) + 1:order.index(nxt[0])]]
    return out


def main():
    V = json.load(open(ROOT / "build" / "versions.json", encoding="utf8"))
    order = [a for a in V if a != "PREAMBLE"]
    H = {a: days(v) for a, v in V.items()}
    found, broken = [], {}
    for a in V:
        for d0, d1, t in H[a]:
            if not t:
                continue
            t = t.replace(NL, " ")
            for m in REF.finditer(t):
                tail = t[m.end():m.end() + 80]
                if OUTSIDE.match(tail) or "Act, 1935" in tail[:60]:
                    continue
                for b, at in expand(m["a"], order):
                    cl = m["c"] if at == 0 else None
                    for e0, e1, u in (H[b] if b in H else [("1950-01-26", None, None)]):
                        lo, hi = max(d0, e0), min(d1 or "9999", e1 or "9999")
                        if lo >= hi:
                            continue
                        why = None
                        if b not in H:
                            why = "no such article"
                        elif not u:
                            why = "article not in the Constitution"
                        elif cl and cl not in clauses(u):
                            why = f"no clause ({cl})"
                        rec = {"from": a, "words": m[0], "pos": m.start(), "to": b, "clause": cl}
                        if why and at == -1:
                            continue            # inside a range: "articles 268 to 279" names only its ends
                        if why:
                            broken.setdefault((a, m[0], b, cl, why), []).append((lo, hi))
                        elif hi == "9999":
                            found.append(rec | {"at": clauses(u)[cl] if cl else 0})
    gone = []
    for (a, w, b, cl, why), spans in broken.items():
        spans.sort(); merged = []
        for s in spans:
            if merged and merged[-1][1] >= s[0]:
                merged[-1] = (merged[-1][0], max(merged[-1][1], s[1]))
            else:
                merged.append(s)
        for lo, hi in merged:
            cause = next((str(o["e"]["act"]) for o in (V[b]["ops"] if b in V else []) if o["e"]["date"] == lo), None) or next(
                (str(o["e"]["act"]) for o in V[a]["ops"] if o["e"]["date"] == lo), None)
            gone.append({"from": a, "words": w, "to": b, "clause": cl, "why": why, "since": lo, "until": None if hi == "9999" else hi, "act": cause})
    gone.sort(key=lambda r: (r["until"] is not None, r["since"], r["from"]))
    now = [g for g in gone if g["until"] is None]
    json.dump({"resolved_today": found, "broken": gone}, open(ROOT / "data" / "references.json", "w", encoding="utf8", newline="\n"), ensure_ascii=False, indent=0)
    lean(V, found, gone)
    print("references today:", len(found) + len(now), " resolved:", len(found), " dangling today:", len(now), " dangled in the past:", len(gone) - len(now))
    for g in gone:
        print(f"  {g['from']:>6} -> {g['to']}{'(' + g['clause'] + ')' if g['clause'] else ''}  {g['since']}..{g['until'] or ''}  {g['why']}; Act {g['act']}  | {g['words'][:70]}")


def lean(V, found, gone):
    """Leanvidhan/Refs.lean: good references proved good, dangling ones proved to dangle."""
    H = {a: days(v) for a, v in V.items()}
    on = lambda a, d: next(t for lo, hi, t in H[a] if lo <= d and (hi is None or d < hi))
    cid = lambda c: law(f"({c})") if c else "Text.empty"
    good = []
    for r in found:
        t = V[r["from"]]["today"]
        good.append(f"  ⟨{name(r['from'])}, {r['pos']}, {law(t[r['pos']:r['pos'] + len(r['words'])])}, {name(r['to'])}, {r['at']}, {cid(r['clause'])}⟩")
    bad, lost = [], []                    # no such article; article there, clause missing
    for g in gone:
        t = on(g["from"], g["since"])
        i = t.replace(NL, " ").find(g["words"])
        (bad if on(g["to"], g["since"]) is None else lost).append(f"  ({g['since'].replace('-', '')}, ⟨{name(g['from'])}, {i}, {law(t[i:i + len(g['words'])])}, {name(g['to'])}, 0, {cid(g['clause'])}⟩)")
    now = sum(g["until"] is None for g in gone)
    src = ["import Leanvidhan.Const", "import Leanvidhan.Kernel.Search", "/-!", "# References", "",
           f"{len(found)} references from one article to another are proved to land: the words are in the article that makes the",
           "reference, the article they name is in the Constitution today, and so is the clause, at the start of a line.", "",
           f"The {now} that do not land today, and {len(bad) + len(lost) - now} more that did not for a while, are proved to dangle on the day they broke.",
           "Generated by tools/refs.py. Do not edit.", "-/", "namespace Vidhan", "",
           "/-- `src` says `words` at `pos`; they name `dst`, where `clause` stands at `at`. -/", "structure Ref where", "  src : Article", "  pos : Nat", "  words : Text",
           "  dst : Article", "  at' : Nat", "  clause : Text", "",
           "def Ref.saidOn (r : Ref) (d : Day) : Bool := match r.src.on d with | some t => t.has r.pos r.words | none => false", "",
           "def Ref.lands (r : Ref) : Bool :=", "  (match r.src.today with | some t => t.has r.pos r.words | none => false) &&", "  (match r.dst.today with | some u => u.has r.at' r.clause && (r.at' == 0 || u.has (r.at' - 1) " + law(NL) + ") | none => false)", "",
           "/-- On day `d` the reference is made and the article it names does not exist. -/", "def Ref.danglesOn (r : Ref) (d : Day) : Bool := r.saidOn d && (r.dst.on d).isNone", "",
           "def references : List Ref := [", NL2.join(good) + "]", "", "theorem references_land : references.all Ref.lands = true := by decide +kernel", "",
           "/-- With the day each one broke. -/", "def dangling : List (Day × Ref) := [", NL2.join(bad) + "]", "",
           "theorem dangling_dangle : dangling.all (fun r => r.2.danglesOn r.1) = true := by decide +kernel", "",
           "/-- The article is there but the clause is not. -/", "def clauseLost : List (Day × Ref) := [", NL2.join(lost) + "]", "",
           "theorem clauseLost_lost : clauseLost.all (fun r => r.2.saidOn r.1 && (r.2.dst.on r.1).isSome && !r.2.dst.speaks r.1 r.2.clause) = true := by decide +kernel", "", "end Vidhan", ""]
    (ROOT / "Leanvidhan" / "Refs.lean").write_text(NL.join(src), "utf8", newline=NL)


if __name__ == "__main__":
    main()
