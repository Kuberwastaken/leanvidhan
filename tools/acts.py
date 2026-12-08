"""The words of each Amendment Act, from the Legislative Department's PDFs -> data/acts.jsonl

Layout: {"n", "year", "words", "file", "grade"}  grade: text (the PDF has a real or good text layer),
ocr (a scanned Gazette page with its publisher's OCR), mirror (not from the Department), scan (no text at all).
"""
import html, json, os, re, sys
from pathlib import Path
import fitz
ROOT = Path(__file__).resolve().parent.parent
CACHE = Path(os.environ.get("LEANVIDHAN_CACHE", ROOT.parent / "leanvidhan-cache" / "src"))
sys.path.insert(0, str(ROOT / "tools"))
from canon import canon_chars

COMMON = {"the", "of", "in", "and", "shall", "be", "for", "to", "article", "constitution", "act", "amendment", "clause", "words", "following", "inserted", "substituted"}


def tidy(t):
    t = canon_chars(t)
    t = re.sub(r"(?<=[a-z])-\s*\n\s*(?=[a-z])", "", t)
    t = re.sub(r"\s+", " ", t)
    return re.sub(r"\s+([;:,.)])", r"\1", t).strip()


def pdf(f):
    d = fitz.open(f)
    return tidy("\n".join(p.get_text("text", sort=True) for p in d))


def main():
    out, weak = [], []
    for n in range(1, 107):
        best = None
        for f in sorted((CACHE / "acts").glob(f"a{n:03d}-*.pdf")):
            t = pdf(f)
            w = re.findall(r"[A-Za-z]+", t)
            good = sum(x.lower() in COMMON for x in w)
            enact = "enacted by Parliament" in t
            score = good + (2000 if enact else 0)
            if good > 25 and (best is None or score > best[0]):
                best = (score, f.name, t, good / max(1, len(w)))
        scans = sorted({g.name[:6] for g in (CACHE / "scan").glob(f"a{n:03d}-*.txt")}) if (n >= 94 or n in (66, 72)) else []
        for stem in scans:                       # Windows OCR of the Gazette page images
            t = tidy("\n".join(g.read_text("utf-8-sig") for g in sorted((CACHE / "scan").glob(stem + "-p*.txt"))))
            good = sum(x.lower() in COMMON for x in re.findall(r"[A-Za-z]+", t))
            score = good * 1.1 + (2000 if "enacted by Parliament" in t else 0)
            if good > 25 and (best is None or score > best[0]):
                best = (score, stem + ".pdf", t, 1)
        if n == 37 and best is None:
            raw = (CACHE / "acts" / "a037-mirror.html").read_text("latin-1")
            raw = re.sub(r"(?is)<(script|style).*?</\1>", " ", raw)
            best = (0, "a037-mirror.html", tidy(html.unescape(re.sub(r"<[^>]+>", " ", raw))), 1)
        if best is None:
            weak.append(n); out.append({"n": n, "file": None, "grade": "scan", "words": ""}); continue
        grade = "mirror" if n == 37 else "text" if (n <= 93 and n not in (66, 72)) or n == 99 else "ocr"
        out.append({"n": n, "file": best[1], "grade": grade, "words": best[2]})
    with open(ROOT / "data" / "acts.jsonl", "w", encoding="utf8", newline="\n") as f:
        for r in out:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print("no usable text:", weak, " total words:", sum(len(r["words"].split()) for r in out))
    for r in out:
        if "enacted by Parliament" not in r["words"]:
            print("  no enacting formula:", r["n"], r["file"], r["words"][:80].encode("ascii", "replace").decode())


if __name__ == "__main__":
    main()
