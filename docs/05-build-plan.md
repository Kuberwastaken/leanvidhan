# 05. Build plan and acceptance checks

| Phase | Output | Acceptance check |
|---|---|---|
| 0 Setup | repo skeleton, toolchain pinned, CI, MANIFEST | `lake build` green on empty kernel; CI green |
| 1 Acquire and verify sources | `data/SOURCES.md`, all VERIFY items resolved, sha256 manifest | every URL opened, licence noted, 106 Acts present, count of amendments confirmed against Legislative Dept |
| 2 Parse 1 May 2024 text | units.jsonl | Articles 1 to 395 plus inserted ones all present; omitted articles kept as units; clause counts spot checked on 25 random articles by hand |
| 3 Parse and replay amendments | instruction JSON for 106 Acts; replay engine | replay of 1950 text plus all Acts equals the 1 May 2024 text with 0 unexplained diffs; each diff listed |
| 4 Status and courts | status events, holdings for about 40 cases | each court status has a quoted holding and a link to the judgment |
| 5 References | reference lists, Lean existence theorems | `lake build` passes; failures proved as failures; numbers reported |
| 6 Rules and faults | Norms, faults, `data/verify/` second readings | every non-proved fault has a second reading; rejected ones kept with reason; sample 30 faults checked by a human |
| 7 Godel/368 module | Lean theorems under 3 readings | `tools/audit.sh` shows no sorry, no extra axioms |
| 8 Bill linter | 1 or 2 demo bills, original and revised | original lists findings; revised returns `[]` |
| 9 Results and site | results exports, static site | Lighthouse accessibility 90+, mobile checked, all links resolve |
| 10 README, limits, release | final README with real counts | counts in README equal `summary.json` |

Suggested demo bill: a Constitution (Amendment) Bill from 2024 to 2026. Candidates from memory (VERIFY they exist and their numbers): the Constitution (129th Amendment) Bill, 2024 (simultaneous elections) and the Constitution (130th Amendment) Bill, 2025 (removal of ministers on prolonged detention). Open PRS or Lok Sabha to get the text. If neither is in the sources, use the 106th Amendment (women's reservation) as a replay demo instead.

Time estimate for Claude Code with a human checking: Phases 0 to 3 are the bulk (PDF parsing of 106 Acts). Phases 5 to 9 are quick because the corpus is small.
