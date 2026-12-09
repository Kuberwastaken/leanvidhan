"""Every bill to amend the Constitution on Parliament's website: who brought it, what became of it, which articles its title names.

Source: sansad.in, the bills API used by the site's own search. Titles are the only thing read, so a bill whose title names no article is counted
but not placed. Early years are thin: the site's record of private members' bills is not complete before the 1990s.

Writes data/attempts.json
"""
import json, os, re, sys
from collections import Counter, defaultdict
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
CACHE = Path(os.environ.get("LEANVIDHAN_CACHE", ROOT.parent / "leanvidhan-cache" / "src"))
NUM = r"\d{1,3}\s?-?[A-Z]{0,2}(?![a-z0-9])"


def main():
    V = json.load(open(ROOT / "build" / "versions.json", encoding="utf8"))
    R = json.load(open(CACHE / "bills" / "constitution_bills.json", encoding="utf8"))
    rows, seen = [], set()
    for r in R:
        t = re.sub(r"\s+", " ", r["billName"]).strip()
        if re.search(r"Scheduled (Castes|Tribes)\)|Application to|Removal of Diff", t) or not re.search(r"amendment|\bamdt", t, re.I):
            continue                        # Orders under the Constitution, not the Constitution
        key = (r["billNumber"], r["billYear"], t)
        if key in seen:
            continue
        seen.add(key)
        arts = []
        new = []
        for m in re.finditer(rf"articles?\s+((?:{NUM})(?:(?:, ?| and |, etc| to |and){NUM})*)", t, re.I):
            for x in re.findall(NUM, m[1]):
                x = re.sub(r"[\s-]", "", x)
                (arts if x in V else new).append(x)
        s = r.get("status") or ""
        fate = "law" if s == "Assented" else "passed" if s == "Passed" else "negatived" if s == "Negatived" else "withdrawn" if s in ("Withdrawn", "Removed") else "pending" if s == "Pending" else "lapsed" if s == "Lapsed" else "unknown"
        rows.append({"y": r["billYear"], "g": r["billType"] == "Government", "f": fate, "a": sorted(set(arts)), "n": sorted(set(new)), "t": t, "k": f"{r['billYear']}/{str(r['billNumber']).strip()}"})
    by = Counter(a for r in rows for a in r["a"])
    print(len(rows), "bills;", sum(not r["g"] for r in rows), "by private members;", Counter(r["f"] for r in rows))
    print("private members' bills that became law or passed:", [(r["y"], r["t"][:70], r["f"]) for r in rows if not r["g"] and r["f"] in ("law", "passed")][:8])
    print("most targeted:", by.most_common(25))
    print("never targeted:", len([a for a in V if V[a]["today"] and a not in by]))
    print("proposed new articles:", Counter(x for r in rows for x in r["n"]).most_common(20))
    json.dump({"bills": rows}, open(ROOT / "data" / "attempts.json", "w", encoding="utf8", newline="\n"), ensure_ascii=False, separators=(",", ":"))


if __name__ == "__main__":
    main()
