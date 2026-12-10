"""One register of everything found wrong -> data/faults.json

Grades say how a fault is known, and the site never shows a fault without its grade:
  proved      a Lean theorem states the fault itself, from the words
  model       a Lean theorem proves it of the rule written as a model (seats, days, rupees); the model is a reading
  mechanical  a script found it in the official edition, and it is there to see
  official    the edition itself says so, in a footnote
  read        found by reading; doubts from data/rules also needed a second reading to agree.
              A `thm` on a reading checks only its words, never the reading

`since` is the day the fault began, where the history shows it, and `by` is what brought it in.
"""
import json, re, sys
from collections import Counter
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from gen_lean import name
from replay import core

FAMILY = {
    "dangling reference": "Reference", "repealed law cited": "Reference",
    "words lost": "Print", "words that do not belong": "Print", "wrong word": "Print", "spelling": "Print", "superseded text": "Print",
    "missing footnote": "Apparatus", "wrong footnote": "Apparatus",
    "void but printed": "Status", "printed, never in force": "Status", "spent": "Status",
    "impossible rule": "Logic", "rule defeats itself": "Logic", "two rules, one case": "Logic", "conflicting rules": "Logic",
    "mirror broken": "Alignment", "cannot be parsed": "Grammar",
}

# Second readings of the doubts in data/rules, made against the official page and the Act. Rejected ones are kept, with the reason.
SECOND = {
    ("68", "misaligned"): ("mirror broken", "A vacancy in the office of President must be filled within six months",
        "Article 62(2) gives an outer limit of six months. Article 68(2), the same clause for the Vice-President, says only \"as soon as possible\"."),
    ("243U", "misaligned"): ("mirror broken", "A Municipality is heard before it is dissolved. A Panchayat is not.",
        "Articles 243U(1) and 243E(1) are otherwise the same clause. The proviso that gives a hearing is in one and not the other."),
    ("243ZS", "misaligned"): ("mirror broken", "Parts IX and IXA can be adapted for a Union territory; Part IXB can only be switched off",
        "Articles 243L and 243ZB let the President apply the Part \"subject to such exceptions and modifications\". Article 243ZS lets the President only direct that it shall not apply."),
    ("243ZS", "grammar"): ("cannot be parsed", "A sentence without its verb",
        "\"...and shall, in their application to a Union territory, having no Legislative Assembly as if the references...\" Articles 243L and 243ZB have \"have effect as if\". The slip is in the 97th Amendment itself."),
    ("244", "grammar"): ("cannot be parsed", "A State that is not there", "Two commas in a row, in both clauses: \"the States of Assam, , Meghalaya, Tripura and Mizoram\". Left over from amendments placed one on another."),
    ("256", "grammar"): ("cannot be parsed", "A sentence that ends in a colon", "Nothing follows \"necessary for that purpose:\". The 1949 text has a full stop."),
    ("308", "stale"): ("spent", "Part XIV excludes \"the State of Jammu and Kashmir\"", "It has been a Union territory since 31 October 2019 (Jammu and Kashmir Reorganisation Act, 2019)."),
    ("334A", "overlap"): ("two rules, one case", "Women's reservation ends after fifteen years, and continues until Parliament decides",
        "Clause (1) says the provisions \"shall cease to have effect\" after fifteen years. Clause (2) says the seats \"shall continue till such date as the Parliament may by law determine\". The 132nd Amendment Bill would replace both with one rule."),
    ("336", "stale"): ("spent", "Railway posts for Anglo-Indians, until 1960", "Every period in the article ran out ten years after the commencement."),
    ("356", "stale"): ("spent", "A proviso for one Proclamation of 1987", "It can apply only to the Proclamation of 11 May 1987 in Punjab, which ended in 1992."),
}
SECOND_THM = {
    ("243ZS", "grammar"): "Grammar.art243ZS_missing_verb",
    ("244", "grammar"): "Grammar.art244_double_comma",
    ("256", "grammar"): "Grammar.art256_trailing_colon",
}
REJECTED = {("120", "stale"): "The period is over but its result is not: Parliament provided otherwise in the Official Languages Act, 1963.", ("210", "stale"): "As article 120.",
            ("159", "grammar"): "An oath set as a fraction, \"swear in the name of God\" over \"solemnly affirm\". The page reads correctly.",
            ("371J", "grammar"): "Right, and the cause is the print: the Act has \"seats in educational\". Filed as a print fault."}


def main():
    V = json.load(open(ROOT / "build" / "versions.json", encoding="utf8"))
    notes = [json.loads(l) for l in open(ROOT / "data" / "notes.jsonl", encoding="utf8")]
    T = {r["id"]: r for r in map(json.loads, open(ROOT / "data" / "today.jsonl", encoding="utf8")) if "words" in r}
    refs = json.load(open(ROOT / "data" / "references.json", encoding="utf8"))
    cen = json.load(open(ROOT / "data" / "central.json", encoding="utf8"))
    good = {f["art"]: f for f in json.load(open(ROOT / "data" / "findings.json", encoding="utf8"))}
    F = []

    def add(kind, art, head, why, grade, **k):
        F.append({"kind": kind, "family": FAMILY[kind], "art": art, "head": head, "why": why, "grade": grade, **k})

    # 1. where the edition departs from the law
    for a, v in V.items():
        n = 0
        for o in v["ops"]:
            if o["e"]["act"] != "PRINT":
                continue
            old, new = " ".join((o.get("old") or "").split()), " ".join((o.get("new") or "").split())
            x, y = old.split(), new.split()
            if a in ("367", "370"):
                kind = "superseded text"
            elif a == "168":
                kind = "printed, never in force"
            elif a in ("25", "84"):
                kind = "spelling"
            elif len(y) > len(x):
                kind = "words that do not belong"
            elif len(y) < len(x):
                kind = "words lost"
            else:
                kind = "wrong word"
            why = next((t[7:] if t.startswith("PRINT: ") else t for t in v["notes"] if "rint" in t or "edition" in t), "No Act explains the difference.")
            g = good.get(a)
            head = g["head"] if g and not n else {"words lost": "Words dropped", "wrong word": "A changed word", "spelling": "A changed spelling", "words that do not belong": "Words added",
                                                "printed, never in force": "Printed, never in force", "superseded text": "Old text kept"}[kind] + f" in article {a}"
            add(kind, a, head, g["why"] if g and not n else why, "proved" if g and not n else "read", law=g["law"] if g and not n else old[:420], print=g["print"] if g and not n else new[:420],
                page=g["page"] if g and not n else T[a]["pages"][0], since="2026-05-01", by="the 2026 edition", thm=f"Findings.gone_{a}" if g and not n else None, w=g["weight"] if g and not n else 0)
            n += 1
    # 2. references
    for r in refs["broken"]:
        add("dangling reference", r["from"], f"Article {r['from']} points at {r['to']}{'(' + r['clause'] + ')' if r['clause'] else ''}", f"\"{r['words']}\": {r['why']}.", "proved",
            since=r["since"], until=r["until"], by=r["act"], thm="dangling_dangle" if not r["why"].startswith("no clause") else "clauseLost_lost")
    for r in cen["stale"]:
        nm = r["act"].title().replace(" Of ", " of ").replace(" And ", " and ").replace(" In ", " in ")
        add("repealed law cited", None, f"{r['sections']} sections of {r['acts']} Acts cite the {nm}, {r['year']}", f"Repealed by the {r['by']}, s. {r['by_sec']}. \"{r['quote'][:260]}\"",
            "proved" if r["act"] in ("indian penal code", "indian evidence act") or (r["act"], r["year"]) == ("code of criminal procedure", 1973) else "mechanical", count=r["sections"], since=r["by_date"], by=r["by"],
            thm={"indian penal code": "Central.Ipc.how_many", "indian evidence act": "Central.Evidence.how_many"}.get(r["act"], "Central.Crpc.how_many" if r["year"] == 1973 and "criminal" in r["act"] else None))
    # 3. the footnotes
    seen = set()
    for a, r in T.items():
        for d, *_, pg in [(x[0], x[3]) for x in r["spans"]] + [(x[0], x[2]) for x in r["gaps"]]:
            k = f"{pg}:{d}"
            if d and k not in r["notes"] and k not in seen and a[0] != "A":
                seen.add(k)
                where = {"S": "Schedule "}.get(a[0], "article ") + a.lstrip("S")
                add("missing footnote", a, f"Footnote {d} on page {pg + 1} does not exist", f"The text of {where} carries a superscript {d}. There is no such note on the page.", "mechanical", page=pg + 1)
    for a, v in V.items():
        for t in v["notes"]:
            for s in re.split(r"(?<=[.])\s+(?=[A-Z\"])", t):
                if re.search(r"footnote", s, re.I) and re.search(r"misquot|against|wrong|missing|no footnote|omits|only the last|says|gives no|quotes|dates|no date|does not|prints one|repeats|lacks", s) and not s.startswith("PRINT"):
                    if re.search(r"says|quotes|dates|misquot|against|wrong|repeats|gives no", s) and not re.search(r"footnote to them reads|own footnote says|struck-down wording|come from today|says it was|s\. 3, ibid|has no footnote", s):
                        add("wrong footnote", a, f"A footnote to article {a}", s, "read", page=T[a]["pages"][0])
    # 4. status
    done = set()
    for n in notes:
        if n["kind"] == "struck" and n["art"][0] not in "SA" and (n["art"], n["text"]) not in done:
            done.add((n["art"], n["text"]))
            m = re.search(r"in(?: the case of)? (.+?)(?: in its judg| AIR|,? \(?\d{4}|\.$)", n["text"])
            add("void but printed", n["art"], f"Held void, still printed in article {n['art']}", n["text"], "official", page=int(n["note"].split(":")[0]) + 1, since=n["date"], by=m[1][:90] if m else None)
    for a, why, by in (("368", "Clauses (4) and (5), added by the 42nd Amendment: no court may question an amendment, and there is no limit on the power to amend. The edition's footnote: \"This section has been declared invalid by the Supreme Court in Minerva Mills Ltd. and Others Vs. Union of India and Others AIR 1980 SC 1789.\"", "Minerva Mills"),
                       ("371D", "Clause (5) and its proviso. The edition's footnote: \"In P. Sambamurthy and Others Vs. State of Andhra Pradesh and Others (1987) 1 S.C.C. 362, the Supreme Court declared cl. (5) of art. 371D along with the proviso to be unconstitutional and void.\"", "P. Sambamurthy")):
        add("void but printed", a, f"Held void, still printed in article {a}", why, "official", page=T[a]["pages"][-1], by=by)
    # 5. readings
    for f in sorted((ROOT / "data" / "rules").glob("*.json")):
        d = json.load(open(f, encoding="utf8"))
        for u in d.get("doubts", []):
            k = (d["art"], u["kind"])
            if k in SECOND:
                kind, head, why = SECOND[k]
                o = u.get("other") or {}
                t = V[d["art"]]["today"]
                owner = None
                thm = SECOND_THM.get(k)
                add(kind, d["art"], head, why, "proved" if thm else "read", q=u["q"], other=o.get("art"), other_q=o.get("q"), page=T[d["art"]]["pages"][0], **({"thm": thm} if thm else {}))
            elif k not in REJECTED:
                raise SystemExit(f"doubt without a second reading: {k}")
    # 6. bills and other laws
    add("impossible rule", "334A", "Half of one seat", "The 132nd Amendment Bill requires \"an increase of fifty per cent.\" in the seats of each State and Union territory. In 19 of the 36 the number is odd, and no whole number is half as much again.",
        "model", bill="132", since="2026-11-30", by="132nd Amendment Bill, cl. 9", thm="Cases.FiftyPerCent.no_lawful_allocation", page=3)
    add("rule defeats itself", "83", "The House that never gets five years again", "On the literal words of the 129th Amendment Bill a mid-term House has a full term of five years too. When its shortened time runs out, that is sooner than its full term, so the next House is cut short as well, and so on for ever.",
        "model", bill="129", since="2024-12-17", by="129th Amendment Bill, cl. 3", thm="Cases.UnexpiredTerm.never_five_years_again", page=2)
    add("rule defeats itself", "172", "The same for every State Assembly", "Clause 4 of the 129th Amendment Bill gives Assemblies the same words, with the same result.", "read", bill="129", since="2024-12-17", by="129th Amendment Bill, cl. 4", page=3)
    add("conflicting rules", None, "A multiple of the Lok Sabha seats, and half as many again", "Sections 8 and 10 of the Delimitation (Second) Bill, 2026. In 11 of the 28 States no rounding of the halves satisfies both, and in 12 on the Government's Lok Sabha figures. Section 10 says that it prevails.",
        "model", bill="132", since="2026-11-30", by="Delimitation (Second) Bill, 2026", thm="Cases.FiftyPerCent.eleven_states_cannot")
    add("cannot be parsed", "239AA", "An \"if\" without a \"then\"", "The clause the 130th Amendment Bill adds for Delhi begins \"if a Minister, who for any period...\" and never reaches its main clause. The same clause for the Union and the States has no \"if\".",
        "read", bill="130", since="2025-08-20", by="130th Amendment Bill, cl. 4", thm="Cases.ThirtyDays.stray_if", page=2)
    add("rule defeats itself", None, "The relief that does not relieve", "Marginal relief above Rs 12 lakh is meant to see that nobody loses by earning more. A 4% cess is added after it, so each further Rs 1,000 costs Rs 1,040.",
        "model", since="2026-04-01", by="Finance Act, 2026, s. 3(15)", thm="Cases.TheRaise.thousand_costs_1040")
    # 7. misprints in the Schedules, the appendices and the footnotes, which have no history to replay
    for kind, art, head, page, pr, law, why in (
            ("spelling", "S9", "\"Entent\" for \"extent\" in the Ninth Schedule", 375, "to the entent of the contravention", "to the extent of the contravention",
             "The 17th Amendment, which added the Explanation, has \"to the extent of the contravention\"."),
            ("spelling", None, "A misspelt heading in Appendix III", 402, "DECLRATION UNDER ARTICLE 370(3) OF THE CONSTITUTION", "DECLARATION UNDER ARTICLE 370(3) OF THE CONSTITUTION",
             "It should read \"DECLARATION\": what follows is the President's declaration under clause (3) of article 370, C.O. 273."),
            ("spelling", "22", "\"Dehli\" in a footnote to article 22", 43, "the High Court for the Union territory of Dehli", "the High Court for the Union territory of Delhi",
             "The footnote quotes clause (4) as the 44th Amendment would substitute it. The Act has \"Union territory of Delhi\"."),
            ("words that do not belong", "S1", "\"The the\" in a footnote to the First Schedule", 288, "by the the Bombay Reorganisation Act", "by the Bombay Reorganisation Act",
             "\"The\" is printed twice."),
            ("spelling", "S4", "\"Amenement\" in a footnote to the Fourth Schedule", 306, "Constitution (Thirty-sixth Amenement) Act, 1975", "Constitution (Thirty-sixth Amendment) Act, 1975",
             "The Act is the Constitution (Thirty-sixth Amendment) Act, 1975, as the edition names it elsewhere."),
            ("spelling", "332", "\"Constitition\" in a footnote to article 332", 222, "Constitition (Seventy-second Amendment) Act, 1992", "Constitution (Seventy-second Amendment) Act, 1992",
             "The Act is the Constitution (Seventy-second Amendment) Act, 1992."),
            ("spelling", "341", "\"Constitutiton\" in a footnote to articles 341 and 342", 232, "Constitutiton (Seventh Amendment) Act, 1956", "Constitution (Seventh Amendment) Act, 1956",
             "The Act is the Constitution (Seventh Amendment) Act, 1956. The one footnote serves both articles."),
            ("spelling", "268A", "\"Notifed\" in a footnote to article 268A", 184, "date not notifed", "date not notified",
             "Elsewhere the edition has \"date not notified\"."),
            ("spelling", "S6", "\"Recognisation\" for \"Reorganisation\" in a footnote to the Sixth Schedule", 336, "North-Eastern Areas (Recognisation) Act, 1971", "North-Eastern Areas (Reorganisation) Act, 1971",
             "The Act is the North-Eastern Areas (Reorganisation) Act, 1971 (81 of 1971), as the edition names it elsewhere."),
            ("spelling", "S6", "\"Paraghaph\" in a footnote to the Sixth Schedule", 312, "for sub-paraghaph (1)", "for sub-paragraph (1)",
             "It should read \"sub-paragraph\", as elsewhere in the Schedule."),
            ("spelling", "S10", "\"Hollohon\" in a footnote to the Tenth Schedule", 379, "Kihoto Hollohon Vs.", "Kihoto Hollohan Vs.",
             "The case is Kihoto Hollohan v. Zachillhu, decided by the Supreme Court in 1992.")):
        add(kind, art, head, why, "mechanical", law=law, print=pr, page=page, since="2026-05-01", by="the 2026 edition")
    for i, f in enumerate(F):
        f["id"] = i + 1
    out = {"families": sorted(set(FAMILY.values())), "kinds": FAMILY, "faults": F, "rejected": [{"art": a, "kind": k, "why": w} for (a, k), w in REJECTED.items()]}
    json.dump(out, open(ROOT / "data" / "faults.json", "w", encoding="utf8", newline="\n"), ensure_ascii=False, indent=0)
    print(len(F), "faults", dict(Counter(f["family"] for f in F)), dict(Counter(f["grade"] for f in F)))
    print(dict(Counter(f["kind"] for f in F)))


if __name__ == "__main__":
    main()
