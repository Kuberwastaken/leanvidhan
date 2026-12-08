"""Where things live. Three places: the home page, /explore/ and /docs/. Templates may use the short names on the left."""
import posixpath, re

MOVE = {"write": "docs/workbench", "learn": "docs/learn", "ask": "docs/ask", "proofs": "docs/proofs", "sources": "docs/sources", "faults": "docs/faults", "cases": "docs/cases", "lean": "docs/lean", "bills": "explore"}
DOCS = [("Start", [("docs", "Find your way"), ("docs/learn", "Write law in six steps")]),
        ("Write", [("docs/workbench", "The workbench"), ("docs/writing-bills", "Bills, tests and statutes in Lean"), ("docs/ask", "Ask when it said something")]),
        ("Findings", [("docs/cases", "Case studies"), ("docs/faults", "Every error in the Constitution"), ("docs/checkup", "The check-up of 802 Acts")]),
        ("Trust", [("docs/proofs", "How it is checked"), ("docs/lean", "All of the Lean"), ("docs/reading-rules", "How the rules were read"), ("docs/writing-histories", "How a history is written"), ("docs/sources", "Where every word came from")])]


def move(p):
    """'cases/the-raise' -> 'docs/cases/the-raise'"""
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
