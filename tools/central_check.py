"""Which words central.py takes for a citation of the three old criminal codes. Needs no corpus: each line is quoted from a section in it."""
import sys
from central import AMENDS, cites

IPC, CRPC, EVIDENCE = ("indian penal code", 1860), ("code of criminal procedure", 1973), ("indian evidence act", 1872)
CITES = [  # Act and section, its words, the code they cite
    ("Coastal Aquaculture Authority Act, 2005, s. 21", "within the meaning of section 21 of the India Penal Code (45 of 1860).", IPC),
    ("Payment of Bonus Act, 1965, s. 27", "within the meaning of the Indian penal Code (45 of 1860).", IPC),
    ("Passports Act, 1967, s. 13", "the provisions of section 57 of the Code of Criminal procedure, 1973 (2 of 1974) shall", CRPC),
    ("Aircraft Act, 1934, s. 10", "Notwithstanding anything contained in the Code of Criminal Procedure) 1973 (2 of 1974), an offence", CRPC),
    ("Cantonments Act, 2006, s. 302", "under Chapter VIII of the Code of Criminal Procedure,1973 (2 of 1974) either", CRPC),
    ("Competition Act, 2002, s. 53-O", "section 195 and Chapter XXVI of the Code or Criminal Procedure, 1973 (2 of 1974).", CRPC),
    ("Sashastra Seema Bal Act, 2007, s. 108", "sub- section(4) of section 293oftheCodeof Criminal Procedure, 1973 (2 of 1974).", CRPC),
    ("Registration Act, 1908, s. 51", "for the purpose of this Act and of the Evidence Act, 1872 be deemed", EVIDENCE),
    ("Companies Act, 2013, s. 424", "sections 123 and 124 of the Indian Evidence Act,1872 (1 of 1872), requisitioning", EVIDENCE),
]
OTHER = [  # names close to these, which are other laws
    "The Bankers' Books Evidence Act, 1891 (18 of 1891), shall apply", "section 32 of the Code of Criminal Procedure, 1898 (5 of 1898)", "under the Code of Civil Procedure, 1908 (5 of 1908)",
    "either before or after the institution of criminal proceedings under this Act",
]
AMENDING = "In the Indian Evidence Act, 1872, after section 111, the following section shall be inserted, namely:-"   # Terrorist Affected Areas (Special Courts) Act, 1984, s. 20
RELYING = "(1) In the discharge of its functions, the Commission shall be guided by the principles of natural justice"    # Competition Act, 2002, s. 36

bad = [f"{w}: not read as {k}" for w, t, k in CITES if k not in cites(t)]
bad += [f"read as an old code: {t}" for t in OTHER if cites(t) & {IPC, CRPC, EVIDENCE}]
bad += ["an amending section is not recognised"] * (not AMENDS.match(AMENDING)) + ["an ordinary section is taken for an amending one"] * bool(AMENDS.match(RELYING))
print("\n".join(bad) or f"{len(CITES) + len(OTHER) + 2} wordings read correctly")
sys.exit(bool(bad))
