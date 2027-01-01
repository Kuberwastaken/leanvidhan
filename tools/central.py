"""Central Acts: who cites whom, and who still cites an Act that has been repealed.

Source: the open-laws corpus (861 central Acts, 36,895 sections), which its maintainers built from India Code and the Gazette. It is a
copy, not the official text, and it stops at 2023. So this layer reports only one thing, which survives both facts: a citation, by name
and year, of an Act whose repeal is itself quoted from the law that repealed it.

A stale citation is usually harmless in law. Section 8 of the General Clauses Act, 1897 reads a reference to a repealed provision as one
to whatever re-enacted it. It costs the reader, who has to know that, and find the new section number.

Writes data/central.json and Leanvidhan/Central/*.lean (every section that still names one of the three criminal codes).
"""
import gzip, json, os, re, sys
from collections import Counter, defaultdict
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
CACHE = Path(os.environ.get("LEANVIDHAN_CACHE", ROOT.parent / "leanvidhan-cache" / "src"))
sys.path.insert(0, str(ROOT / "tools"))
from canon import canon_chars
from gen_lean import NL, NL2, asciify, law, q

W = r"(?:[A-Z][\w&'()\-]*|of|and|the|for|to|in|on|by|with|from|or|against|its)"
CITE = re.compile(rf"(?:the |The )((?:{W})(?:[ ,]+{W})*?,? ?(?:Act|Code|Sanhita|Adhiniyam)),? ?(1[89]\d\d|20[012]\d)")
# The corpus drops spaces and misprints letters: "Procedure,1973", "Code or Criminal Procedure", "oftheCodeof Criminal Procedure", "Procedure) 1973".
PROC = re.compile(r"Code ?o[fr] ?(Criminal|Civil) [Pp]rocedure[,)]? ?(1[89]\d\d)")
PENAL = re.compile(r"Indian? [Pp]enal Code")                         # "India Penal Code", "Indian penal Code"
# A section that only amends another law, "In the Indian Evidence Act, 1872, after section 111, the following section shall be inserted", does not
# rely on the laws it names. checkup.py leaves out amending Acts for the same reason.
AMENDS = re.compile(r"(?:\(1\) )?In the [A-Z][^;:.]{3,120}?(?:Act|Code|Ordinance|Regulation),? ?\d{4}\b(?=.*shall be (?:inserted|substituted|omitted|added))")
WHOLE = re.compile(r"(?:^|\(1\) |appointed day, |in this behalf, )((?:[Tt]he [A-Z][^;:]{6,170}?\d{4}\)?(?: ?\([^)]*\))?(?:,? and |, |,)?){1,5}) ?(?:\(here(?:in)?after[^)]*\) )?(?:is|are|shall stand|stands?) (?:hereby )?repealed")
PARTIAL = re.compile(r"in so far as|section \d|Part [IVX]+ of|except as|as it applies|in force in|as extended|Schedules? to")
# the Insolvency Code's repeal of the two insolvency Acts (s. 243) has not been brought into force
NOT_IN_FORCE = {("provincial insolvency act", 1920), ("presidency towns insolvency act", 1909)}
# When each repeal took effect: the appointed day, not the year the repealing Act was passed. With the source of each date.
REPEAL_DAY = {
    ('code of criminal procedure', 1973): ('2024-07-01', 'https://www.newsonair.gov.in/three-new-criminal-laws-come-into-force'),
    ('indian penal code', 1860): ('2024-07-01', 'https://www.newsonair.gov.in/three-new-criminal-laws-come-into-force'),
    ('companies act', 1956): ('2019-01-30', 'MCA notification S.O. 560(E), appointing 30 January 2019 for s. 465'),
    ('indian evidence act', 1872): ('2024-07-01', 'https://www.newsonair.gov.in/three-new-criminal-laws-come-into-force'),
    ('code of criminal procedure', 1898): ('1974-04-01', 'https://en.wikipedia.org/wiki/Code_of_Criminal_Procedure_(India)'),
    ('land acquisition act', 1894): ('2014-01-01', 'https://en.wikipedia.org/wiki/Right_to_Fair_Compensation_and_Transparency_in_Land_Acquisition,_Rehabilitation_and_Resettlement_Act,_2013'),
    ('arbitration act', 1940): ('1996-08-22', 'G.S.R. 375(E), 22 August 1996'),
    ('indian railways act', 1890): ('1990-07-01', 'S.O. 475(E), 12 June 1990'),
    ('foreign exchange regulation act', 1973): ('2000-06-01', 'https://rbi.org.in/Scripts/NotificationUser.aspx?Id=183&Mode=0'),
    ('indian medical council act', 1956): ('2020-09-25', 'notification repealing the 1956 Act with effect from 25 September 2020'),
    ('unit trust of india act', 1963): ('2003-02-01', 'https://archive.pib.gov.in/release02/lyr2003/rjan2003/15012003/r1501200312.html'),
    ('industrial development bank of india act', 1964): ('2004-10-01', 'https://www.idbi.bank.in/idbi-bank-about-us.aspx (the appointed day)'),
    ('cantonments act', 1924): ('2006-12-18', 'S.R.O. 15(E), 18 December 2006'),
    ('consumer protection act', 1986): ('2020-07-20', 'notification appointing 20 July 2020 for ss. 102-107'),
    ('bureau of indian standards act', 1986): ('2017-10-12', 'in force 12 October 2017'),
    ('mental health act', 1987): ('2018-05-29', 'https://en.wikipedia.org/wiki/Mental_Healthcare_Act,_2017'),
    ('industrial finance corporation act', 1948): ('1993-07-01', 'the appointed day under s. 11(1)'),
    ('trade and merchandise marks act', 1958): ('2003-09-15', 'https://archive.pib.gov.in/release02/lyr2003/rsep2003/15092003/r150920033.html'),
    ('monopolies and restrictive trade practices act', 1969): ('2009-09-01', 'MRTP Act repealed with effect from 1 September 2009'),
    ('administrator general s act', 1913): ('1964-03-01', 'S.O. 588, 11 February 1964'),
    ('indian securities act', 1920): ('2007-12-01', 'https://www.rbi.org.in/Commonperson/english/Scripts/FAQs.aspx?Id=380'),
    ('indian medicine central council act', 1970): ('2021-06-11', 'https://prsindia.org/billtrack/prs-products/prs-bill-summary-3775'),
    ('dangerous drugs act', 1930): ('1985-11-14', 'https://en.wikipedia.org/wiki/Narcotic_Drugs_and_Psychotropic_Substances_Act,_1985'),
    ('delimitation act', 1972): ('2002-06-03', 'assent; the Act has no commencement clause'),
    ('multi state co operative societies act', 1984): ('2002-08-19', 'G.S.R. 571(E), 16 August 2002'),
    ('homoeopathy central council act', 1973): ('2021-07-05', 'https://prsindia.org/billtrack/prs-products/prs-bill-summary-3774'),
    ('punjab agricultural university act', 1961): ('1970-02-02', 's. 1(2), deemed in force'),
    ('emigration act', 1922): ('1983-12-30', 'notification of 30 December 1983'),
    ('opium act', 1878): ('1985-11-14', 'https://en.wikipedia.org/wiki/Narcotic_Drugs_and_Psychotropic_Substances_Act,_1985'),
    ('delhi administration act', 1966): ('1993-11-29', 'S.O. 910(E), 29 November 1993, for s. 56'),
    ('national commission for backward classes act', 1993): ('2018-08-15', 'S.O. 3988(E), 14 August 2018'),
    ('indian arms act', 1878): ('1962-10-01', 'G.S.R. 992, 13 July 1962'),
    ('employment of children act', 1938): ('1986-12-23', 's. 1(3): in force at once, outside Part III'),
    ('prevention of terrorism act', 2002): ('2004-09-21', 's. 1(2), deemed in force'),
}
# Acts in the corpus repealed by an Act the corpus lacks, so no repeal clause in it says so. Each with its source.
REPEALED_OUTSIDE = {
    "A1917-1": "The Inland Vessels Act, 2021 (24 of 2021), s. 114, in force 7 June 2022 (S.O. 2604(E))",   # the 2021 Act is not in open-laws
}
ALIAS = {("evidence act", 1872): ("indian evidence act", 1872)}      # "the Evidence Act, 1872"
CODES = {("indian penal code", 1860): "Ipc", ("code of criminal procedure", 1973): "Crpc", ("indian evidence act", 1872): "Evidence"}


def norm(t):
    t = re.sub(r"\(.*?\)", lambda m: m[0] if len(m[0]) > 12 else "", t)
    return re.sub(r"[^a-z]+", " ", re.sub(r"\bthe ", " ", t.lower())).strip()


def cites(t):
    got = {(norm(m[1]), int(m[2])) for m in CITE.finditer(t)}
    got = {ALIAS.get(k, k) for k in got}
    got |= {("code of " + m[1].lower() + " procedure", int(m[2])) for m in PROC.finditer(t)}
    if PENAL.search(t):
        got.add(("indian penal code", 1860))
    return got


def clean(s):
    return re.sub(r"\s+", " ", canon_chars(re.sub(r"\d+\[|\]", "", s.get("full_text") or ""))).strip()


def main():
    A = [json.loads(l) for l in gzip.open(CACHE / "acts_central" / "complete_main.gz", "rt", encoding="utf8")]
    nice = lambda t: re.sub(r"\b(Of|And|The|For|To|In|On|By|With|From|Or)\b", lambda m: m[0].lower(), re.sub(r"\s+", " ", t).strip().title().replace("'S", "'s"))[0:].replace("the ", "The ", 1)
    T = {a["act_id"]: nice(a["title"]) for a in A}
    year = lambda i: int(i[1:5])
    byname = {(norm(re.sub(r",?\s*\d{4}.*$", "", a["title"])), year(a["act_id"])): a["act_id"] for a in A}
    byname[("indian penal code", 1860)] = next(a["act_id"] for a in A if "PENAL CODE" in a["title"].upper())
    for c, y in (("criminal", 1973), ("civil", 1908)):
        for a in A:
            if f"CODE OF {c.upper()} PROCEDURE" in a["title"].upper() and year(a["act_id"]) in (y, y + 1) and "EXTENSION" not in a["title"].upper() and "AMENDMENT" not in a["title"].upper():
                byname[(f"code of {c} procedure", y)] = a["act_id"]
    text, where, edges, repeal = {}, defaultdict(list), Counter(), {}
    for a in A:
        for s in a["sections"]:
            t = text[(a["act_id"], s["slug"])] = clean(s)
            for k in cites(t):
                if byname.get(k) != a["act_id"]:
                    where[k].append((a["act_id"], s["slug"]))
                    if k in byname:
                        edges[(a["act_id"], byname[k])] += 1
    for (aid, slug), t in text.items():
        if "repealed" not in t:
            continue
        for m in WHOLE.finditer(t):
            if PARTIAL.search(m[0]) or "mendment" in m[0]:
                continue
            for k in cites(m[0]):
                if k in where and k[1] < year(aid) and k not in NOT_IN_FORCE and (k not in repeal or year(aid) < year(repeal[k][0])):
                    repeal[k] = (aid, slug, m[0].strip())
    dead = {byname[k] for k in repeal if k in byname} | set(REPEALED_OUTSIDE)   # a repealed Act's own citations do not count
    for k in where:
        where[k] = [x for x in where[k] if x[0] not in dead and not AMENDS.match(text[x])]
    stale = []
    for k, (aid, slug, quote) in repeal.items():
        w = [x for x in where[k] if x[0] != aid]
        if not w or re.search("amend|repealing", k[0]):
            continue
        day = REPEAL_DAY[k][0]                                       # a new repeal fails here until its day is looked up
        stale.append({"act": k[0], "year": k[1], "by": T[aid], "by_year": year(aid), "by_date": day, "by_sec": slug, "quote": quote, "sections": len(w), "acts": len({x for x, _ in w}),
                      "enacted_after": sum(year(x) > int(day[:4]) for x, _ in w), "where": w})
    stale.sort(key=lambda r: -r["sections"])
    used = {x for e in edges for x in e}
    indeg = Counter()
    for (x, y), n in edges.items():
        indeg[y] += n
    out = {"source": {"name": "open-laws v0.1.1", "url": "https://github.com/kanoonhq/open-laws", "acts": len(A), "sections": len(text), "words": sum(len(t.split()) for t in text.values())},
           "acts": {a: {"t": T[a], "y": year(a), "n": sum(1 for x in text if x[0] == a), "in": indeg[a]} for a in T},
           "edges": [[x, y, n] for (x, y), n in sorted(edges.items())], "stale": stale}
    json.dump(out, open(ROOT / "data" / "central.json", "w", encoding="utf8", newline=NL), ensure_ascii=False, separators=(",", ":"))
    lean(T, text, where, repeal)
    print(f"{len(A)} Acts, {len(text)} sections, {len(edges)} links between Acts, {sum(edges.values())} citing sections")
    print(f"{len(stale)} repealed Acts still cited, in {len({x for r in stale for x in r['where']})} sections of {len({x for r in stale for x, _ in r['where']})} Acts")
    for r in stale[:16]:
        print(f"  {r['sections']:>4} sections, {r['acts']:>3} Acts ({r['enacted_after']} enacted after the repeal): {r['act']} {r['year']}; {r['by']}, s. {r['by_sec']}")


def lean(T, text, where, repeal):
    """Each section that names a repealed criminal code, with its words, and the words that repealed the code."""
    d = ROOT / "Leanvidhan" / "Central"
    d.mkdir(exist_ok=True)
    for f in d.glob("*.lean"):
        f.unlink()
    form = {"Ipc": PENAL, "Crpc": re.compile(r"Code ?o[fr] ?Criminal [Pp]rocedure[,)]? ?1973"), "Evidence": re.compile(r"Evidence Act,? ?1872")}
    say = {"Ipc": "Indian Penal Code", "Crpc": "Code of Criminal Procedure, 1973", "Evidence": "Evidence Act, 1872"}
    mods = []
    for k, name in CODES.items():
        aid, slug, quote = repeal[k]
        rows, forms = [], Counter()
        for x, s in where[k]:
            if x == aid:
                continue
            t = asciify(text[(x, s)])
            m = form[name].search(t)
            i = m.start()                                            # every section counted in central.json is in Lean, however it spells the name
            forms[m[0]] += 1
            # enough of the section to read the citation in its sentence
            lo, hi = max(0, i - 220), min(len(t), i + 260)
            lo = t.find(" ", lo) + 1 if lo else 0
            hi = t.rfind(" ", 0, hi) if hi < len(t) else hi
            rows.append(f"  ⟨{q(asciify(T[x]))}, {q(s)}, {law(t[lo:hi])}, {i - lo}⟩")
        chunks = [rows[i:i + 200] for i in range(0, len(rows), 200)]
        src = ["import Leanvidhan.Kernel.Syntax", "/-!", f"# Sections that still cite the {say[name]}", "",
               f"{len(rows)} sections of central Acts, from the open-laws corpus, with the sentence around each citation. The kernel checks that the name, in one of the spellings listed in `named`, stands where it is said to.",
               f"The Code was repealed by the {asciify(T[aid])}, section {slug}, in force from 1 July 2024. Section 8 of the General Clauses Act, 1897 carries such references over to the new law.",
               "Generated by tools/central.py. Do not edit.", "-/", f"namespace Vidhan.Central.{name}", "",
               "structure Citing where", "  act : String", "  sec : String", "  words : Text", "  pos : Nat", "",
               f"/-- {asciify(T[aid])}, section {slug}. -/", f"def repeal : Text := {law(asciify(quote))}", "", "/-- The name as the sections print it, misprints and missing spaces included. -/",
               f"def named : List Text := [{', '.join(law(f) for f, _ in sorted(forms.items(), key=lambda x: (-x[1], x[0])))}]", ""]
        for i, c in enumerate(chunks):
            src += [f"def part{i} : List Citing := [", NL2.join(c) + "]", "", f"theorem part{i}_names_it : part{i}.all (fun c => named.any (c.words.has c.pos)) = true := by decide +kernel", ""]
        src += [f"def citing : List Citing := {' ++ '.join(f'part{i}' for i in range(len(chunks)))}", "", f"theorem how_many : citing.length = {len(rows)} := by decide +kernel", "", f"end Vidhan.Central.{name}", ""]
        (d / f"{name}.lean").write_text(NL.join(src), "utf8", newline=NL)
        mods.append(name)
    (ROOT / "Leanvidhan" / "Central.lean").write_text(NL.join([f"import Leanvidhan.Central.{m}" for m in mods] + [""]), "utf8", newline=NL)


if __name__ == "__main__":
    main()
