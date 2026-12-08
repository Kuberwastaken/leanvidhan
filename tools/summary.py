"""Every number the README and the site state, counted from the data -> data/summary.json"""
import json, re
from pathlib import Path
R = Path(__file__).resolve().parent.parent
V = json.load(open(R / "build" / "versions.json", encoding="utf8"))
refs = json.load(open(R / "data" / "references.json", encoding="utf8"))
loose = json.load(open(R / "data" / "unverified_passages.json", encoding="utf8"))
hist = [json.load(open(f, encoding="utf8")) for f in (R / "data" / "history").glob("*.json")]
lean = {f: f.read_text("utf8") for f in (R / "Leanvidhan").rglob("*.lean")}
hand = [t for f, t in lean.items() if f.parent.name in ("Kernel", "Model")]
words = lambda t: len((t or "").split())
now49 = sum(words(v["today"]) for v in V.values() if v["adopted"] and not v["ops"])
S = {
    "provisions": len(V), "adopted_1949": sum(bool(v["adopted"]) for v in V.values()), "inserted_later": sum(not v["adopted"] for v in V.values()),
    "in_force_2026": sum(bool(v["today"]) for v in V.values()), "never_amended": sum(bool(v["adopted"]) and not v["ops"] for v in V.values()),
    "inserted_and_gone": sorted((a for a, v in V.items() if not v["adopted"] and v["ops"] and not v["today"]), key=lambda a: (int(re.match(r"\d+", a)[0]), a)),
    "never_in_force": [a for a, v in V.items() if not v["adopted"] and not v["ops"]],
    "edits": sum(len(v["ops"]) for v in V.values()), "amendment_acts_with_edits": len({o["e"]["act"] for v in V.values() for o in v["ops"] if isinstance(o["e"]["act"], int)}),
    "words_1949": sum(words(v["adopted"]) for v in V.values()), "words_2026": sum(words(v["today"]) for v in V.values()),
    "histories_from_footnotes": sum(h.get("by") == "footnotes" for h in hist), "histories_by_reader": sum(h.get("by") == "reader" for h in hist),
    "passages_proved_verbatim": sum(len(re.findall(r"nthNew", t)) for f, t in lean.items() if f.parent.name == "Acts"), "passages_not_proved": len(loose),
    "print_departures": sum(o["e"]["act"] == "PRINT" for v in V.values() for o in v["ops"]), "articles_with_print_departures": sum(any(o["e"]["act"] == "PRINT" for o in v["ops"]) for v in V.values()),
    "references_land": len(refs["resolved_today"]), "references_dangle_today": sum(r["until"] is None for r in refs["broken"]), "references_dangled_before": sum(r["until"] is not None for r in refs["broken"]),
    "citations": sum(len(re.findall(r"^cite ", t, re.M)) for t in lean.values()), "theorems_by_hand": sum(len(re.findall(r"^theorem ", t, re.M)) for t in hand),
    "acts_missing_edits": [n for n in range(1, 107) if n not in {o["e"]["act"] for v in V.values() for o in v["ops"]}],
}
(R / "data" / "summary.json").write_text(json.dumps(S, indent=1) + "\n", "utf8", newline="\n")
print(json.dumps(S, indent=1))
