# Leanvidhan

*Lean* + *Samvidhan*. The Constitution of India as it stood on every day from 26 January 1950 to 1 May 2026, with each change checked by the Lean 4 kernel.

The whole text as one continuous cloth, each article in a fixed place, coloured by who wrote the words. First, 1 February 1977, with the 42nd Amendment in red. Then today.

![The Constitution on 1 February 1977: black for 1949, blue for 1951 to 1974, and red threads of the 42nd Amendment throughout](docs/cloth-1977.png)
![The Constitution on 1 May 2026: less red, with green repairs of 1979, a gold block for panchayats and municipalities, and violet for changes since 2000](docs/cloth.png)

Start from the text adopted in 1949. Apply the amendments in order, each one finding the exact words it removes. If the history is right, the result is the Government's current edition, word for word. For all 507 provisions (the Preamble, the 395 original articles and the 111 added since), it is:

```lean
theorem partIII_ok : partIII.all Article.ok = true := by decide +kernel
```

## What it found

**The official edition has drifted from the law.** In 17 articles the 2026 print differs from what the Acts produce, and no Act explains the difference. The worst:

| Article | The law | The 2026 edition |
|---|---|---|
| [320(3)](Leanvidhan/Findings.lean) | "...the State Public Service **Commission, as the case may be, shall be consulted**— (a) on all matters..." | "...the State Public Service (a) on all matters..." A line fell out at a page break, and with it the verb. |
| 217(1) | High Court judges are appointed "on the recommendation of" the NJAC (a rule itself struck down in 2015) | The same, with the tail of the rule it replaced still attached |
| 168(1) | Six States have two Houses | Eight. Madhya Pradesh and Tamil Nadu are listed, but neither provision was brought into force |
| 335 | "reservation in matters **of** promotion" | "reservation in matters **or** promotion" |
| 108(1) | "unless the Bill has **lapsed**" | "unless the Bill has **elapsed**" |

Ten of these are in [`Findings.lean`](Leanvidhan/Findings.lean), each with both quotations proved and checked by eye on the page of the PDF. The rest are small (a dropped "the", a changed spelling) and are in the notes of `data/history/`.

**Nine references point at articles that are not there.** Article 323B still mentions article 329A, omitted in 1979. Another 330 are proved to land. [`Refs.lean`](Leanvidhan/Refs.lean)

**Ten articles were born and died between 1950 and today:** 2A, 31D, 32A, 131A, 144A, 226A, 228A, 257A, 329A and 359A. Seven of them were the work of the 42nd Amendment. Their words are no longer in the official edition. They are here.

**Seven articles went there and back.** Articles 83, 103, 172, 192, 225, 228 and 329 were amended and later returned to their 1949 words. For two and a half years the Lok Sabha had a six-year term. [`Restored.lean`](Leanvidhan/Model/Restored.lean)

## What it proves

Once the text is data, questions about it can be theorems.

| Theorem | In words |
|---|---|
| [`Amendment.stands_iff`](Leanvidhan/Model/Amendment.lean) | A doctrine that protects features of the Constitution survives every sequence of lawful amendments **if and only if** it protects the limit on amendment itself. This is Gödel's loophole, and why *Minerva Mills* (1980) had to follow *Kesavananda* (1973). |
| [`Emergency.life_suspendable_iff`](Leanvidhan/Model/Emergency.lean) | On a day `d` since the commencement, the text let the President shut the courts to a claim for life and liberty exactly when `d` is before 20 June 1979. |
| `Emergency.twenty_one_months_needs_three` | Today an Emergency as long as that of 1975–77 would need three renewals by two-thirds of both Houses. In 1950, none. |
| [`Restored.six_year_house`](Leanvidhan/Model/Restored.lean) | The text gave the Lok Sabha a six-year term from 3 January 1977 to 19 June 1979, and on no other day. |
| [`Speech.public_interest_never`](Leanvidhan/Model/Speech.lean) | On no day since 1950 has "the interests of the general public" been a ground for restricting speech. |
| [`Parliament.ordinance_at_most`](Leanvidhan/Model/Parliament.lean) | No Ordinance can outlive 226 days, a limit no article states. |
| [`President.parliament_2022`](Leanvidhan/Model/President.lean) | Article 55, run as a program on the 2022 figures, gives the Election Commission's totals. |
| `Amendment.parliament_ratifies_itself` | If "the powers of the Legislature of the State" in article 356 include ratification, Parliament can ratify its own amendments by taking over half the States. On the narrower reading it cannot. |

A model is only as good as its link to the text, so every step quotes the article it rests on:

```lean
cite half_the_states : a368 at 20260501 says "ratified by the Legislatures of not less than one-half of the States"
```

If those words are not in article 368 on that day, the file does not compile, and the error shows what the article did say.

## How it works

**Text is a number.** A provision is its bytes read in base 256. Lean's kernel does arithmetic on numbers of any size natively, so cutting a clause out of an article, or checking a quotation, is a division and a comparison. [`Text.splice_bytes`](Leanvidhan/Kernel/Text.lean) proves once that this arithmetic is text editing: what stood before and after the cut is untouched. All of Part III, with every amendment to it, checks in a few seconds.

**The 1949 text** is rebuilt from four witnesses: a transcription of the calligraphed original, the Gazette Extraordinary of 26 November 1949, and two early Government prints. They vote on every doubtful word, and today's print never outvotes them. `data/collation.jsonl` logs each decision.

**The history** is 704 edits. For 147 provisions it was derived mechanically by undoing the edition's own footnotes. For 164 a reader (Claude, a language model) worked from the Acts. Neither route is trusted: a history counts only if it replays exactly. The other 196 provisions have nothing to explain.

**The blind spot.** A change that a later Act undid leaves no trace at either end, so the replay succeeds without it. [`tools/complete.py`](tools/complete.py) therefore asks from the other side: every article that an Act names as a target must have an edit by that Act, or a note saying why not. It found ten articles with changes the replay had not needed.

**The Acts.** 396 inserted passages are proved to be in the Act credited with them, letter for letter. Another 84 are not, mostly because the Gazette scan is too damaged to match; `data/unverified_passages.json` lists them with how much does match.

## Limits

- The proofs are about words. They do not say what a court would hold, and a model of an article is one reading of it.
- Replay shows that a history is consistent with both ends and with the words each Act removes. A date in the middle is as good as the footnote or Act it came from.
- Texts are compared by letters, digits and parentheses. Punctuation and capitals follow the 2026 print.
- The twelve Schedules are not replayed. Several are changed by ordinary Acts and orders that were not collected. Thirteen Amendment Acts touch only Schedules, and the 88th never came into force, so 92 of the 106 appear here.
- The edition prints some provisions that courts have struck down, such as 368(4) and (5) and the 99th Amendment. They are kept as printed, with notes.
- The 37th Amendment is not in the Department's catalogue and was read from a mirror. The 103rd is there only in Malayalam, so its words come from today's print.

This is not an official text and not legal advice. The official text is at [legislative.gov.in](https://www.legislative.gov.in).

## Run it

```sh
lake build            # checks everything; core Lean only, no Mathlib
bash tools/audit.sh   # no sorry, no native_decide, only Lean's standard axioms

python tools/replay.py              # the replay, in Python
python tools/complete.py            # every Act's every target is accounted for
python tools/replay.py --show 359   # one article after each amendment
python site/build.py && python -m http.server -d site/dist
```

To rebuild the data from the sources, with PyMuPDF installed: `fetch.py`, `parse_today.py`, `collate_1949.py`, `notes.py`, `acts.py`, `solve.py`, `gen_lean.py`, `refs.py`, `findings.py`, `summary.py`, all in `tools/`, in that order. `data/MANIFEST.json` has the URL and checksum of every source. The scanned Acts also go through `ocr_scans.ps1`, which uses the OCR built into Windows.

| Where | What |
|---|---|
| `Leanvidhan/Kernel` | text, history, citations and search, written by hand |
| `Leanvidhan/Const`, `Acts`, `Refs`, `Findings` | generated from `data/` |
| `Leanvidhan/Model` | the models, written by hand |
| `data/history` | how each article changed, with notes; [how to write one](docs/writing-histories.md) |
| `site` | the page pictured above, which replays the amendments in the browser |

## Sources

The Legislative Department, Ministry of Law and Justice, for the 2026 edition and the Amendment Acts. The Internet Archive for the early texts. PRS Legislative Research and the Election Commission of India for the 2022 presidential figures.
