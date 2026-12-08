"""Replay the amendments: 1949 text + every recorded edit = today's official text.

Histories live in data/history/<article>.json:

  {"art": "21A", "edits": [
     {"act": 86, "sec": "2", "date": "2010-04-01", "old": null, "new": "The State shall provide ..."}]}

An edit finds `old` in the text as it stands and puts `new` in its place.
  old null        the article does not exist yet; `new` is its whole body
  new null        the article is omitted; `old` is not needed
  old "A ... B"   everything from the words A to the words B inclusive (three dots, spaces round them)
  after "words"   with old "": insert `new` right after these words; with old: pick the occurrence that follows them
                  after "^" means the very beginning of the article
  nth 2           use the second occurrence; "all" applies to every occurrence
  retro "date"    the Act deems the change to have had effect from this earlier date
  whole true      `old` is the entire body (substitution of the article)

Words are compared by letters, digits and parentheses only: punctuation, case and
spacing are not evidence of an amendment, and OCR cannot be trusted on them.

  python tools/replay.py            check everything, print a summary
  python tools/replay.py 19 368     check these articles and show every step
  python tools/replay.py --show 19  print the text after each edit
"""
import json, re, sys
from difflib import SequenceMatcher
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
H = ROOT / "data" / "history"
BODY = re.compile(r"^\d+[- ]?[A-Z]*\. ?(.*?)\.? ?\. ?- ?", re.S)
CORE = re.compile(r"[a-z0-9()]")


class Bad(Exception):
    pass


def cells(s):
    """Split text into core characters, each carrying the punctuation before it."""
    out, pre = [], ""
    for c in s:
        if CORE.match(c.lower()) and c.isascii():
            out.append([c.lower(), pre, c]); pre = ""
        else:
            pre += c
    return out, pre


def core(s):
    return "".join(c for c in s.lower() if CORE.match(c) and c.isascii())


def show(cs, tail=""):
    return ("".join(p + c for _, p, c in cs) + tail).strip()


def locate(state, e):
    s = "".join(c[0] for c in state)
    if e.get("whole"):
        return [(0, len(s))]
    old = e.get("old") or ""
    if not old:
        if e.get("after") == "^":
            return [(0, 0)]
        a = core(e.get("after") or "")
        if not a:
            raise Bad("an insertion needs `after`")
        hits = [(m.end(), m.end()) for m in re.finditer(re.escape(a), s)]
    elif " ... " in old:
        x, y = (core(z) for z in old.split(" ... ", 1))
        hits = []
        for m in re.finditer(re.escape(x), s):
            k = s.find(y, m.end())
            if k >= 0:
                hits.append((m.start(), k + len(y)))
    else:
        hits = [(m.start(), m.end()) for m in re.finditer(re.escape(core(old)), s)]
    if old and e.get("after"):           # both: `old` must follow directly on these words
        a = core(e["after"])
        hits = [h for h in hits if (h[0] == 0 if e["after"] == "^" else s[:h[0]].endswith(a))]
    if e.get("in"):                      # restrict to a region "A ... B" of the article
        r = locate(state, {"old": e["in"]})[0]
        hits = [h for h in hits if r[0] <= h[0] and h[1] <= r[1]]
    if not hits:
        raise Bad(f"words not found: {(old or e.get('after'))[:90]!r}")
    nth = e.get("nth")
    if nth == "all":
        return hits
    if nth:
        if nth > len(hits):
            raise Bad(f"only {len(hits)} occurrence(s)")
        return [hits[nth - 1]]
    if len(hits) > 1:
        raise Bad(f"{len(hits)} occurrences of {(old or e.get('after'))[:60]!r}: give nth, in, or more words")
    return hits


def apply(state, e):
    if e.get("new") is None:
        return None
    new, _ = cells(" " + e["new"])
    if state is None:
        if e.get("old") is not None:
            raise Bad("article does not exist at this point")
        return new
    if e.get("old") is None and not e.get("after"):
        raise Bad("article already exists")
    for i, j in reversed(locate(state, e)):
        state = state[:i] + [list(c) for c in new] + state[j:]
    return state


def load(name):
    return [json.loads(l) for l in open(ROOT / "data" / name, encoding="utf8")]


class Book:
    def __init__(self):
        self.today = {r["id"]: r for r in load("today.jsonl") if "words" in r}
        self.adopted = json.load(open(ROOT / "data" / "adopted.json", encoding="utf8"))
        self.acts = {a["n"]: a for a in load("acts.jsonl")}
        self.actcore = {n: core(a["words"]) for n, a in self.acts.items()}

    def target(self, a):
        w = self.today[a]["words"]
        if len(w) < 600 and re.search(r"Omitted by|Rep\. by|[Oo]mitted\b", w[-330:]) and a not in ("238", "232") or a in ("238", "232"):
            return None
        return BODY.sub("", w, count=1).strip()

    def provenance(self, act, new):
        """Are the inserted words the Act's own?  1.0 = verbatim."""
        c = core(new or "")
        if not c or not isinstance(act, int):
            return None
        t = self.actcore.get(act, "")
        if not t:
            return None
        if c in t:
            return 1.0
        got = sum(len(c[i:i + 24]) for i in range(0, len(c), 24) if c[i:i + 24] in t)
        return round(got / len(c), 3)

    def run(self, a, verbose=False):
        f = H / f"{a}.json"
        h = json.load(open(f, encoding="utf8")) if f.exists() else {"art": a, "edits": []}
        base = self.adopted.get(a)
        for wrong, right in h.get("base_fix", []):
            if base.count(wrong) != 1:
                raise Bad(f"{a}: base_fix must match exactly once: {wrong[:60]!r}")
            base = base.replace(wrong, right)
        st = cells(base)[0] if base else None
        steps = [(None, st)]
        edits = sorted(h["edits"], key=lambda e: (e["date"], e["act"] if isinstance(e["act"], int) else 500))
        for e in edits:
            try:
                st = apply(st, e)
            except Bad as x:
                raise Bad(f"{a}: Act {e['act']} s. {e.get('sec')}: {x}")
            steps.append((e, st))
            if verbose:
                print(f"  Act {e['act']} s.{e.get('sec')} {e['date']}: ok  provenance={self.provenance(e['act'], e.get('new'))}")
        return edits, steps


def differences(st, tgt, n=12):
    if st is None or tgt is None:
        return [] if (st is None) == (tgt is None) else [("status", "exists" if st else "omitted", "exists" if tgt else "omitted")]
    a, b = "".join(c[0] for c in st), core(tgt)
    if a == b:
        return []
    wa, wb = show(st).split(), tgt.split()
    ka, kb = [core(x) for x in wa], [core(x) for x in wb]
    out = []
    for op, i, j, k, l in SequenceMatcher(None, ka, kb, autojunk=False).get_opcodes():
        if op != "equal" and "".join(ka[i:j]) != "".join(kb[k:l]):
            out.append((" ".join(wa[max(0, i - 4):i]), " ".join(wa[i:j]), " ".join(wb[k:l])))
    return out[:n] or [("", "segmentation only", "")]


def main(argv):
    B = Book()
    arts = [a for a in argv if not a.startswith("-")]
    P = lambda s: print(s.encode("ascii", "replace").decode())
    if arts:
        bad = 0
        for a in arts:
            P(f"{a}: {'adopted 1949' if a in B.adopted else 'inserted later'}; today {'exists' if B.target(a) else 'omitted'}")
            try:
                edits, steps = B.run(a, verbose=True)
            except Bad as x:
                P(f"  FAIL {x}"); bad += 1; continue
            if "--show" in argv:
                for e, st in steps:
                    P(f"--- {'1949' if e is None else 'after Act ' + str(e['act']) + ' ' + e['date']}\n{show(st) if st else '(no article)'}")
            d = differences(steps[-1][1], B.target(a))
            for before, got, want in d:
                P(f"  DIFF after '{before}': replay has '{got[:200]}' | official has '{want[:200]}'")
            bad += bool(d)
            P("  " + ("DIFFERS" if d else "MATCHES today's official text"))
        return bad
    ok = fail = diff = 0
    low = []
    for a in B.today:
        if a[0] in "SA":
            continue
        try:
            edits, steps = B.run(a)
        except Bad as x:
            fail += 1; continue
        if differences(steps[-1][1], B.target(a), 1):
            diff += 1; low.append(a)
        else:
            ok += 1
    print(f"articles replayed exactly: {ok}; differ: {diff}; broken: {fail}")
    print("differ:", " ".join(low))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
