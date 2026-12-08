"""What the site and the browser engine need from the Lean sources.

  data/charter.json    the tests of Leanvidhan/Charter.lean, as small expressions the browser can evaluate
  data/theorems.json   every theorem, citation and test, with its comment and where it is
  data/lean_runs.json  what Lean itself says of each bill (the output of #lint and #test)
"""
import json, re, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
STR = r'"((?:[^"\\]|\\.)*)"'
un = lambda s: s.replace('\\"', '"').replace("\\n", "\n").replace("\\\\", "\\")


def expr(t):
    """Boolean Lean terms as used in the charter -> nested lists."""
    t = t.strip()
    depth, parts, cur, ops, i, instr = 0, [], "", [], 0, False
    while i < len(t):
        c = t[i]
        if c == '"' and (i == 0 or t[i - 1] != "\\"):
            instr = not instr
        if not instr:
            depth += (c == "(") - (c == ")")
            if depth == 0 and t[i:i + 2] in ("&&", "||"):
                parts.append(cur); ops.append(t[i:i + 2]); cur = ""; i += 2; continue
        cur += c; i += 1
    parts.append(cur)
    if len(parts) > 1:
        assert len(set(ops)) == 1, t
        return ["and" if ops[0] == "&&" else "or"] + [expr(p) for p in parts]
    if t.startswith("!"):
        return ["not", expr(t[1:])]
    m = re.fullmatch(rf"a(\w+)\.speaks now law!{STR}", t)
    if m:
        return ["has", m[1], un(m[2])]
    m = re.fullmatch(rf"\(?\(\(a(\w+)\.on now\)\.getD Text\.empty\)\.between law!{STR} law!{STR} \|>\.contains law!{STR}\)?", t)
    if m:
        return ["part", m[1], un(m[2]), un(m[3]), un(m[4])]
    if t.startswith("(") and t.endswith(")"):
        return expr(t[1:-1])
    raise SystemExit(f"cannot export the test {t!r}")


def charter():
    s = (ROOT / "Leanvidhan" / "Charter.lean").read_text("utf8")
    out, sec = [], ""
    for m in re.finditer(r"/-! ## (.+?) -/|/-- (.*?) -/\ntest (\w+) : (.+)", s):
        if m[1]:
            sec = m[1]; continue
        out.append({"n": m[3], "d": m[2], "s": sec, "e": expr(m[4])})
    return out


def theorems():
    out = []
    for f in sorted((ROOT / "Leanvidhan").rglob("*.lean")):
        rel = f.relative_to(ROOT).as_posix()
        kind = rel.split("/")[1].replace(".lean", "")
        if kind in ("Acts", "Rules", "Central") and f.stem != "Basic" and kind != "Central":
            continue
        ns = []
        s = f.read_text("utf8")
        for m in re.finditer(r"^(namespace|end) ([\w.]+)|(?:/-- ((?:(?!-/).)*?) -/\s*\n)?(?:omit [^\n]* in\s*\n)?^(theorem|cite|test) ([\w.']+)\s*(.*?)(?= := |\n\n|\ncite |\ntheorem |\n/--|\Z)", s, re.M | re.S):
            if m[1] == "namespace":
                ns.append(m[2]); continue
            if m[1] == "end":
                if ns:
                    ns.pop()
                continue
            full = ".".join(ns + [m[5]])
            full = full[7:] if full.startswith("Vidhan.") else full
            st = re.sub(r"\s+", " ", m[6]).strip(" :")
            arts = sorted(set(re.findall(r"\ba(\d{1,3}[A-Z]{0,2})\b", st)))
            out.append({"n": full, "k": m[4], "d": re.sub(r"\s+", " ", (m[3] or "")).strip(), "st": st[:420], "f": rel, "l": s[:m.start(4)].count("\n") + 1, "a": arts, "g": kind})
    return out


def runs():
    ver = (ROOT / "lean-toolchain").read_text().split(":")[1].strip()
    out = {}
    for f in sorted((ROOT / "Leanvidhan" / "Bills").glob("*.lean")):
        r = subprocess.run(["elan", "run", f"leanprover/lean4:{ver}", "lean", str(f)], cwd=ROOT, capture_output=True, text=True, encoding="utf8", env={**__import__("os").environ, "LEAN_PATH": ".lake/build/lib/lean"})
        t = r.stdout
        out[f.stem] = {"clauses": int(re.search(r"(\d+) clauses fit", t)[1]), "findings": re.findall(r"^  (dangling|left behind|duplicate|ratify) +(.+)$", t, re.M),
                       "tests": int(re.search(r"(\d+) tests", t)[1]), "fell": re.findall(r"^  ✗ (\w+):", t, re.M), "raw": t}
    return out


def main():
    d = ROOT / "data"
    w = lambda n, x: (d / n).write_text(json.dumps(x, ensure_ascii=False, indent=0) + "\n", "utf8", newline="\n")
    c = charter(); w("charter.json", c)
    t = theorems(); w("theorems.json", t)
    print(len(c), "tests;", len([x for x in t if x["k"] == "theorem"]), "theorems,", len([x for x in t if x["k"] == "cite"]), "citations")
    if "--runs" in sys.argv:
        r = runs(); w("lean_runs.json", r)
        for k, v in r.items():
            print(k, v["clauses"], "clauses;", len(v["findings"]), "findings;", "fell:", v["fell"])


if __name__ == "__main__":
    main()
