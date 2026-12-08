"""Where things live. Three places: the home page, /explore/ and /docs/. Templates may use the short names on the left."""
import posixpath, re

MOVE = {"docs/workbench": "write", "learn": "docs/learn", "ask": "docs/ask", "proofs": "docs/proofs", "sources": "docs/sources", "faults": "docs/faults", "cases": "docs/cases", "lean": "docs/lean", "bills": "explore"}
DOCS = [("Start", [("docs", "How to use this site"), ("docs/learn", "Write law in six steps")]),
        ("Write", [("write", "Write a law"), ("docs/writing-bills", "Bills, tests and statutes in Lean"), ("docs/ask", "Find when a phrase was used")]),
        ("What we found", [("docs/cases", "Case studies"), ("docs/faults", "Mistakes in the Constitution"), ("docs/checkup", "Problems in 802 other laws")]),
        ("How we know", [("docs/proofs", "How it is checked"), ("docs/lean", "Plain list of code files"), ("docs/reading-rules", "How the rules were read"), ("docs/writing-histories", "How a history is written"), ("docs/sources", "Sources")])]


def move(p):
    """'cases/the-raise' -> 'docs/cases/the-raise'"""
    if p == "docs/workbench":
        return "write"
    head, _, rest = p.partition("/")
    return MOVE[head] + ("/" + rest if rest else "") if head in MOVE else p


def relink(body, old, new):
    """Rewrite the relative links of a page written as if it lived at `old` so that they work at `new`."""
    def f(m):
        h = m[2]
        if re.match(r"(?:[a-z]+:|#|/)", h) or not h:
            return m[0]
        path, sep, frag = h.partition("#")
        q = posixpath.normpath(posixpath.join(old or ".", path)) if path else old
        q = "" if q == "." else q
        assert not q.startswith(".."), (old, h)
        t = re.match(r"([\w]+)@(\d{4}-\d\d-\d\d)$", frag)
        if q == "time":
            q, sep, frag = (f"law/{t[1]}", "#", t[2]) if t else (f"law/{frag}" if frag else "", "", "")
        isdir = path.endswith("/") or path in ("", ".", "..") or "." not in posixpath.basename(q)
        q = move(q)
        up = "../" * len([x for x in new.split("/") if x])
        return f'{m[1]}="{(up + q + ("/" if isdir and q else "")) or "./"}{sep}{frag}"'
    return re.sub(r'\b(href|data-href)="([^"]*)"', f, body)
