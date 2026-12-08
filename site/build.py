"""Build the static site into site/dist: one page, one data file, fonts. No server, no tracking.

The page gets the 1949 text and the edits, and replays them itself.
"""
import json, re, shutil
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
SITE, OUT = ROOT / "site", ROOT / "site" / "dist"


def main():
    V = json.load(open(ROOT / "build" / "versions.json", encoding="utf8"))
    acts = {}
    for a in map(json.loads, open(ROOT / "data" / "acts.jsonl", encoding="utf8")):
        m = re.search(r"Amendment\s*\)\s*Act,? ?((?:19|20)\d\d)", a["words"], re.I)
        acts[a["n"]] = int(m[1]) if m else None
    for n in map(json.loads, open(ROOT / "data" / "notes.jsonl", encoding="utf8")):
        for m in re.finditer(r"Constitution \(([\w -]+) Amendment\)\s*Act,? ?(\d{4})", n["text"]):
            from sys import path
            path.insert(0, str(ROOT / "tools"))
            from fetch import ordinal
            k = ordinal(m[1])
            acts[k] = int(m[2])
    arts = []
    for a, v in V.items():
        ops = [[o["e"]["act"], str(o["e"].get("sec") or ""), o["e"]["date"], o["op"], o.get("pos", 0), len(o.get("old") or ""),
                o.get("new") or "", o["e"].get("retro") or ""] for o in v["ops"]]
        arts.append({"id": a, "t": v["title"], "p": v["part"], "a": v["adopted"], "o": ops, "n": v["notes"]})
    refs = json.load(open(ROOT / "data" / "references.json", encoding="utf8"))
    data = {"acts": acts, "arts": arts, "findings": json.load(open(ROOT / "data" / "findings.json", encoding="utf8")),
            "refs": {"good": len(refs["resolved_today"]), "broken": refs["broken"]}}
    OUT.mkdir(exist_ok=True)
    (OUT / "data.json").write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), "utf8", newline="\n")
    shutil.copytree(SITE / "fonts", OUT / "fonts", dirs_exist_ok=True)
    for f in ("index.html", "style.css", "app.js", "fonts.css"):
        shutil.copy(SITE / f, OUT / f)
    size = sum(f.stat().st_size for f in OUT.rglob("*") if f.is_file()) // 1024
    print(f"site/dist: {size} KB; Acts without a year:", [n for n, y in acts.items() if not y])


if __name__ == "__main__":
    main()
