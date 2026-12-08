"""Fetch every official source into the cache directory and record it in data/MANIFEST.json.

Raw PDFs are not committed: the manifest holds URL, sha256 and size, so a later
run can tell whether the publisher has changed a file.

  python tools/fetch.py            fetch what is missing, then write the manifest
  LEANVIDHAN_CACHE=dir             where raw files live (default ../leanvidhan-cache/src)
"""
import hashlib, json, os, re, sys, time, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CACHE = Path(os.environ.get("LEANVIDHAN_CACHE", ROOT.parent / "leanvidhan-cache" / "src"))
UA = {"User-Agent": "Mozilla/5.0"}
CMS = "https://www.legislative.gov.in/cms/wp-json/custom/api/search?s=constitution%20amendment%20act"
IA = "https://archive.org/download/"

FIXED = [
    ("coi2026.pdf", "https://www.legislative.gov.in/static/uploads/2025/07/c9fe9c9b6840524844316f74bb1c556c.pdf",
     "Constitution of India as on 1st May, 2026. Legislative Department. The target text."),
    ("coi2024.pdf", "https://www.legislative.gov.in/static/uploads/2025/06/fd9a27d23b774726afa29aca882d4a13.pdf",
     "Constitution of India as on 1st May, 2024. Legislative Department. Cross-check."),
    ("ia/G.xml", IA + "TheConstitutionOfIndia1949/E-2358-1949-0000-109779_djvu.xml",
     "OCR of the Gazette of India Extraordinary, 26 November 1949: the Constitution as first published."),
    ("ia/D.xml", IA + "the-constitution-of-india-illustrated-original-version-digital-transcription/"
     "The%20Constitution%20of%20India%20%28Illustrated%20Original%20Version%2C%20Digital%20Transcription%29_djvu.xml",
     "Transcription of the calligraphed original (1,000-copy photolithographic edition)."),
    ("ia/U.xml", IA + "in.ernet.dli.2015.501445/2015.501445.constitution-of_djvu.xml",
     "OCR of a Government print of the Constitution, Delhi University Library copy."),
    ("ia/E.xml", IA + "in.gov.ignca.7550/7550_djvu.xml",
     "OCR of the Ministry of Law edition as modified up to 1 September 1951."),
]

SANSAD = "https://sansad.in/getFile/BillsTexts/LSBillTexts/"
EGZ = "https://egazette.gov.in/WriteReadData/"
PRS = "https://prsindia.org/files/bills_acts/bills_parliament/"
EXTRA = [
    ("bills/b132_ls.pdf", SANSAD + "PassedLoksabha/1581222026100519AM.pdf?source=legislation", "The Constitution (One Hundred and Thirty-second Amendment) Bill, 2026, as passed by the Lok Sabha"),
    ("bills/b132_intro.pdf", SANSAD + "Asintroduced/as%20intro11302026123910PM.pdf?source=legislation", "The same Bill as introduced, with its statement of objects and reasons"),
    ("bills/delim2.pdf", SANSAD + "PassedLoksabha/1591222026100549AM.pdf?source=legislation", "The Delimitation (Second) Bill, 2026, as passed by the Lok Sabha"),
    ("bills/b131_intro.pdf", SANSAD + "Asintroduced/AS%20INTRO416202612944PM.pdf?source=legislation", "The Constitution (One Hundred and Thirty-first Amendment) Bill, 2026, as introduced"),
    ("bills/b130.pdf", PRS + "2025/Constitution_(130th_Amendment)_Bill,2025.pdf", "The Constitution (One Hundred and Thirtieth Amendment) Bill, 2025, as introduced. Copy at PRS Legislative Research"),
    ("bills/b129.pdf", PRS + "2024/Constitution_(One_Hundred_and_Twenty-Ninth_Amendment)_Bill,_2024.pdf", "The Constitution (One Hundred and Twenty-ninth Amendment) Bill, 2024, as introduced. Copy at PRS Legislative Research"),
    ("tax/income_tax_act_2025_egazette_265620.pdf", EGZ + "2025/265620.pdf", "Income-tax Act, 2025 (30 of 2025). Gazette of India, 21 August 2025"),
    ("tax/ita2025_corrigenda_egazette_269669.pdf", EGZ + "2026/269669.pdf", "Corrigenda to the Income-tax Act, 2025. 30 January 2026"),
    ("tax/finance_act_2026_egazette_271439.pdf", EGZ + "2026/271439.pdf", "Finance Act, 2026 (4 of 2026). Gazette of India, 30 March 2026"),
    ("tax/finance_act_2026_corrigenda_egazette_271980.pdf", EGZ + "2026/271980.pdf", "Corrigenda to the Finance Act, 2026. 22 April 2026"),
    ("tax/act21_2026_taxation_other_laws_passed_both_houses.pdf", SANSAD + "PassedBothHouses/TAXATION824202654015PM.pdf?source=legislation", "Taxation and Other Laws (Amendment) Act, 2026 (21 of 2026), as passed by both Houses"),
    ("tax/income_tax_rules_2026_egazette_271092.pdf", EGZ + "2026/271092.pdf", "Income-tax Rules, 2026. Gazette of India, 20 March 2026"),
    ("tax/memo_finance_bill_2026.pdf", "https://www.indiabudget.gov.in/doc/memo.pdf", "Memorandum explaining the Finance Bill, 2026"),
    ("acts_central/complete_main.gz", "https://raw.githubusercontent.com/kanoonhq/open-laws/a9a464df89cbbf5013aa83d74fadf98b4f0cbba9/data/indian_central_acts_complete.jsonl.gz", "open-laws: 861 central Acts, section by section, built from India Code and the Gazette. Not official"),
    ("eci2022.pdf", "https://www.ceomanipur.nic.in/Documents/PressNote/presidential%20Election%202022/PN_56_09062022.pdf", "Election Commission of India, press note 56 of 9 June 2022: the presidential election and its votes. Copy at the Chief Electoral Officer, Manipur"),
    ("prs2022.html", "https://prsindia.org/theprsblog/how-india-will-elect-its-next-president", "PRS Legislative Research, How India will elect its next President: 1971 populations and seats"),
]

UNITS = "zeroth first second third fourth fifth sixth seventh eighth ninth tenth eleventh twelfth thirteenth " \
        "fourteenth fifteenth sixteenth seventeenth eighteenth nineteenth".split()
TENS = {"twent": 20, "thirt": 30, "fort": 40, "fift": 50, "sixt": 60, "sevent": 70, "eight": 80, "ninet": 90}


def ordinal(words):
    """'Forty-second' -> 42, 'One Hundred and Sixth' -> 106, '103rd' -> 103."""
    w = re.sub(r"[\s-]+", " ", words.lower()).strip()
    if m := re.match(r"(\d+)(st|nd|rd|th)", w):
        return int(m[1])
    n = 0
    if w.startswith("one hundred"):
        n, w = 100, w[len("one hundred"):].replace("and ", "").strip()
        if w in ("", "th"):
            return 100
        if w == "one":
            return 101
    for t, v in TENS.items():
        if w == t + "ieth":
            return n + v
        if m := re.match(t + r"y (\w+)$", w):
            u = {"eight": "eighth"}.get(m[1], m[1])
            return n + v + UNITS.index(u)
    return n + UNITS.index(w)


def get(url, dest):
    if dest.exists() and dest.stat().st_size:
        return
    dest.parent.mkdir(parents=True, exist_ok=True)
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=180) as r:
        dest.write_bytes(r.read())
    time.sleep(1.0)


def acts():
    """The Department's own catalogue: number -> candidate PDF records."""
    listing = CACHE / "search.json"
    get(CMS, listing)
    out = {}
    for e in json.loads(listing.read_text("utf8"))["data"]:
        m = re.match(r"(SOR)?[ ,]*The\s+Const\w+\s+\(([^)]*?)\s*Amendment\s*\)\s*Act", e["title"], re.I)
        if not m or not m[2].strip():
            continue
        pdfs = re.findall(r'https?://[^"\ ]+?\.pdf', json.dumps(e).replace("\/", "/"))
        out.setdefault((ordinal(m[2]), "sor" if m[1] else "act"), []).append(
            {"id": e["id"], "title": e["title"].replace("\xa0", " "), "pdfs": sorted(set(pdfs))})
    return out


def main():
    man = []
    for name, url, what in FIXED + EXTRA:
        get(url, CACHE / name)
        man.append((name, url, what))
    cat = acts()
    missing = []
    for n in range(1, 107):
        recs = cat.get((n, "act"), [])
        if not any(r["pdfs"] for r in recs):
            missing.append(n)
            continue
        k = 0
        for r in recs:
            for u in r["pdfs"]:
                name = f"acts/a{n:03d}-{k}.pdf"
                try:
                    get(u, CACHE / name)
                except Exception as ex:
                    print("failed", n, u, ex)
                    continue
                man.append((name, u, r["title"]))
                k += 1
    rows = []
    for name, url, what in man:
        b = (CACHE / name).read_bytes()
        rows.append({"file": name, "url": url, "what": what, "bytes": len(b), "sha256": hashlib.sha256(b).hexdigest()})
    (ROOT / "data").mkdir(exist_ok=True)
    (ROOT / "data" / "MANIFEST.json").write_text(json.dumps(rows, indent=1, ensure_ascii=False) + "\n", "utf8", newline="\n")
    print(len(rows), "files; no PDF in the catalogue for", missing)


if __name__ == "__main__":
    main()
