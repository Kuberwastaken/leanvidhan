"""The replay's blind spot: a change that a later Act undid leaves no trace at either end.

So ask the question from the other side. For every Act, every article its
operative words name as a target must either have an edit by that Act or a note
that mentions it. Exit status 1 if any is unexplained.
"""
import json, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from fetch import ordinal
from replay import Book, H
from solve import mentions

ONES = " First Second Third Fourth Fifth Sixth Seventh Eighth Ninth Tenth Eleventh Twelfth Thirteenth Fourteenth Fifteenth Sixteenth Seventeenth Eighteenth Nineteenth".split(" ")


def named_in(notes, n):
    t = " ".join(notes)
    found = {int(x) for x in re.findall(r"\b(\d{1,3})(?:st|nd|rd|th)\b", t)}
    for m in re.finditer(r"\b((?:One Hundred and |One Hundred )?(?:(?:Twent|Thirt|Fort|Fift|Sixt|Sevent|Eight|Ninet)(?:y|ieth)(?:-\w+)?|" + "|".join(ONES[1:]) + r"))\b", t):
        try:
            found.add(ordinal(m[1]))
        except ValueError:
            pass
    return n in found


def targets(B):
    """solve.mentions, plus two drafting habits it does not read: the Seventh Amendment's Schedule
    ("Article 16.- In clause (3)...") and lettered lists ("(b) in article 80, in clause (1), the words...")."""
    m = mentions(B.acts.values())
    for n, act in B.acts.items():
        w = act["words"][max(act["words"].find("enacted by Parliament"), 0):]
        if n == 7:
            s = w[w.find("THE SCHEDULE"):]
            for x in re.finditer(r"Articles? ([\d, A-Zand]+?)\s?\.\s?-", s):
                for y in re.findall(r"\d{1,3}[A-Z]{0,2}", x[1]):
                    m.setdefault(y, set()).add(7)
        for x in re.finditer(r"\([a-z]{1,3}\) (?:in |for |after )?article (\d{1,3}[A-Z]{0,2})(?: shall be| of the Constitution|, (?:in |for |the |after |clause))(.{0,160})", w):
            if re.search(r"omitted|substituted|inserted|added|for the words|the words", x[2]):
                m.setdefault(x[1], set()).add(n)
    return {a: v for a, v in m.items() if a in B.today}       # anything else is a misread number


def main():
    B = Book()
    bad = 0
    for a, acts in sorted(targets(B).items(), key=lambda x: (int(re.match(r"\d+", x[0])[0]), x[0])):
        f = H / f"{a}.json"
        h = json.load(open(f, encoding="utf8")) if f.exists() else {"edits": []}
        have = {e["act"] for e in h["edits"]}
        for n in sorted(acts - have):
            if named_in(h.get("notes", []), n):
                continue
            w = B.acts[n]["words"]
            k = w.find("enacted by Parliament")
            m = re.search(rf"(?:In|After|For|To|in|after|for|to|of|Article|article) (?:new )?(?:articles? )?{a}\b(?: of the Constitution)?.{{0,150}}", w[max(k, 0):])
            print(f"{a:>6}  Act {n:>3}: {m[0][:190] if m else '?'}".encode("ascii", "replace").decode())
            bad += 1
    print("unexplained:", bad)
    return bad > 0


if __name__ == "__main__":
    sys.exit(main())
