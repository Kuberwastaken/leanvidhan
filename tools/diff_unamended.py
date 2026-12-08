"""List every place where an article with no amendment recorded differs from the text adopted in 1949."""
import json, re, sys, difflib
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from align import key
R = Path(__file__).resolve().parent.parent / "data"
d = json.load(open(R / "adopted.json", encoding="utf8"))
T = {r["id"]: r for r in map(json.loads, open(R / "today.jsonl", encoding="utf8")) if "words" in r}
body = lambda r: re.sub(r"^\d+[A-Z-]*\. .*?\. ?- ?", "", r["words"])
same = diff = 0
for n in map(str, range(1, 396)):
    a, b = d[n].split(), body(T[n]).split()
    ka, kb = [key(x) for x in a], [key(x) for x in b]
    if "".join(ka) == "".join(kb):
        same += 1; continue
    if T[n]["spans"] or T[n]["gaps"]:
        continue
    diff += 1
    for t, i, j, k, l in difflib.SequenceMatcher(None, ka, kb, autojunk=False).get_opcodes():
        if t != "equal" and "".join(ka[i:j]) != "".join(kb[k:l]):
            print(n, "|", (" ".join(a[max(0, i-3):j])[:120] + "  =>  " + " ".join(b[max(0, k-3):l])[:120]).encode("ascii", "replace").decode())
print("identical:", same, " unamended yet different:", diff)
