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
    for name, url, what in FIXED:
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
