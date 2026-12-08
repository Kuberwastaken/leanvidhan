# Leanvidhan

*Lean* + *Samvidhan*. The Constitution of India as checked code, and a language in which anyone can write law and see what it would change. **[leanvidhan.kuber.studio](https://leanvidhan.kuber.studio)**

```lean
bill Sixteen "Votes at sixteen" at 20270101 where
  clause "2" in a326 replace "eighteen years" with "sixteen years"

#lint Sixteen   -- what it leaves dangling, and whether the States must agree
#test Sixteen   -- which of 39 properties of the Constitution would no longer hold
```

If those words are not in article 326 on that day, the bill does not compile. If they are, `Sixteen.a326` is the article as amended, and theorems can be stated about it. [How to write one](docs/writing-bills.md).

The whole text as one continuous cloth, each article in a fixed place, coloured by who wrote the words. First, 1 February 1977, with the 42nd Amendment in red. Then today.

![The Constitution on 1 February 1977: black for 1949, blue for 1951 to 1974, and red threads of the 42nd Amendment throughout](docs/cloth-1977.png)
![The Constitution on 1 May 2026: less red, with green repairs of 1979, a gold block for panchayats and municipalities, and violet for changes since 2000](docs/cloth.png)

## Why

Ordinary language leaves gaps, and in a law those gaps hurt people. Mathematicians now write problems in Lean so that a computer can check any claimed answer. This does the same for law, so that its problems can be stated, searched for, counted and tested before a bill is passed.

## What it found

**Ten bad rules a check would have caught.** A drug law that pointed at the wrong paragraph for seven years, adoption leave almost nobody could use, headlights that must be on but may be on high beam, and four amendments that took basic protections away. [`CaughtEarly.lean`](Leanvidhan/Cases/CaughtEarly.lean), [`Hindsight.lean`](Leanvidhan/Model/Hindsight.lean)

**An amendment now before the States asks for half a seat.** The 132nd Amendment Bill gives each State and Union territory "an increase of fifty per cent." in its Lok Sabha seats. In 19 of the 36 the number is odd, so no allocation obeys it. [`FiftyPerCent.lean`](Leanvidhan/Cases/FiftyPerCent.lean)

**A raise that costs you money.** Above ₹12 lakh a relief is meant to see that nobody loses by earning more. A 4% cess is added after it, so ₹100 more income costs ₹104. Proved for every income of a resident taxed at the ordinary slab rates in 2026-27, with the 13,21,528 whole-rupee incomes at which one more rupee leaves you poorer, and a repair. [`TheRaise.lean`](Leanvidhan/Cases/TheRaise.lean)

**A House that never gets five years again.** On the literal words of the 129th Amendment Bill (simultaneous elections), one early dissolution cuts short every later House. [`UnexpiredTerm.lean`](Leanvidhan/Cases/UnexpiredTerm.lean)

**Twenty-nine days in.** Under the 130th Amendment Bill a Minister can spend 29 days of every 30 in custody and never lose office. [`ThirtyDays.lean`](Leanvidhan/Cases/ThirtyDays.lean)

**The official edition has drifted from the law.** In 23 articles the 2026 print differs from what the Acts produce, and no Act explains the difference. The worst:

| Article | The law | The 2026 edition |
|---|---|---|
| [320(3)](Leanvidhan/Findings.lean) | "...the State Public Service **Commission, as the case may be, shall be consulted**— (a) on all matters..." | "...the State Public Service (a) on all matters..." A line fell out at a page break, and with it the verb. |
| 217(1) | High Court judges are appointed "on the recommendation of" the NJAC (a rule itself struck down in 2015) | The same, with the tail of the rule it replaced still attached |
| 168(1) | Six States have two Houses | Eight. Madhya Pradesh and Tamil Nadu are listed, but neither provision was brought into force |
| 335 | "reservation in matters **of** promotion" | "reservation in matters **or** promotion" |
| 108(1) | "unless the Bill has **lapsed**" | "unless the Bill has **elapsed**" |

Sixteen of these are in [`Findings.lean`](Leanvidhan/Findings.lean), each with both quotations proved and checked by eye on the page of the PDF.

**Nine references point at articles that are not there.** Another 330 are proved to land. [`Refs.lean`](Leanvidhan/Refs.lean)

**A check-up of 802 Acts of Parliament.** 1,657 of their sections cite a repealed law, eight cite a section that is not there, and 161 speak of things that are gone, such as Part B States and annas. The shortest fifth of Acts has 0.81 problems per 1,000 words and the longest 0.30, yet 89% of the longest have at least one. These are scripts and readings, not proofs. [`checkup.py`](tools/checkup.py)

All 142 faults, sorted by kind and by how each is known, are in [`data/faults.json`](data/faults.json).

## What it proves

| Theorem | In words |
|---|---|
| [`Amendment.stands_iff`](Leanvidhan/Model/Amendment.lean) | A doctrine that protects features of the Constitution survives every sequence of lawful amendments **if and only if** it protects the limit on amendment itself. This is Gödel's loophole, and why *Minerva Mills* (1980) had to follow *Kesavananda* (1973). |
| [`Emergency.life_suspendable_iff`](Leanvidhan/Model/Emergency.lean) | On a day `d` since the commencement, article 359 let the President shut the courts to a claim for life and liberty exactly when `d` is before 20 June 1979. That is article 359. |
| [`Days.life_in_punjab`](Leanvidhan/Model/Days.lean) | In Punjab it could be done again from 30 March 1988 to 5 January 1990, through an article since removed, 359A. |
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

Any other law can be entered the same way, with its words, its date and its source. The tax case is written like that.

## How it works

**The history is replayed.** Start from the text adopted in 1949. Apply the amendments in order, each one finding the exact words it removes. If the history is right, the result is the Government's current edition, word for word. For all 507 provisions (the Preamble, the 395 original articles and the 111 added since), it is:

```lean
theorem partIII_ok : partIII.all Article.ok = true := by decide +kernel
```

**Text is a number.** A provision is its bytes read in base 256. Lean's kernel does arithmetic on numbers of any size natively, so cutting a clause out of an article, or checking a quotation, is a division and a comparison. [`Text.splice_bytes`](Leanvidhan/Kernel/Text.lean) proves once that this arithmetic is text editing: what stood before and after the cut is untouched. All of Part III, with every amendment to it, checks in a few seconds.

**The 1949 text** is rebuilt from four witnesses: a transcription of the calligraphed original, the Gazette Extraordinary of 26 November 1949, and two early Government prints. They vote on every doubtful word, and today's print never outvotes them. `data/collation.jsonl` logs each decision.

**The history** is 710 edits. For 141 provisions it was derived mechanically by undoing the edition's own footnotes. For 170 a reader (Claude, a language model) worked from the Acts. Neither route is trusted: a history counts only if it replays exactly. The other 196 provisions have nothing to explain.

**The blind spot.** A change that a later Act undid leaves no trace at either end, so the replay succeeds without it. [`tools/complete.py`](tools/complete.py) therefore asks from the other side: every article that an Act names as a target must have an edit by that Act, or a note saying why not. It found ten articles with changes the replay had not needed.

**The Acts.** 399 inserted passages are proved to be in the Act credited with them, letter for letter. Another 81 are not, mostly because the Gazette scan is too damaged to match; `data/unverified_passages.json` lists them with how much does match.

**The rules.** Every line of the 472 provisions in force is read into rules: who must, may or must not do what. There are 2,623, each quoting its article. [How they were read](docs/reading-rules.md).

**Does the checker notice?** Each edit was spoiled in up to five ways: left out, moved a byte, misquoted, misspelt, made twice. The kernel rejects 2,955 of the 2,974 results. The 19 it accepts are all in articles since omitted, where there is no text of today to compare with. [`Mutation.lean`](Leanvidhan/Tests/Mutation.lean)

**Two engines.** The site runs bills in the browser with a second implementation of the language. `tools/agree.mjs` checks that it gives Lean's answer on every bill here, and refuses 368 spoiled ones. The workbench also hands any bill over as a single file that stock Lean can check.

## Limits

- The 2,623 rules were read by a language model, once. The kernel checks that every quotation is in its article and that no line was skipped. It does not check that a rule means what the line means.
- The 39 tests are a choice. A bill that fails none may still be a bad bill, and one that fails several may be doing what it set out to do.
- The central Acts come from an open corpus, not from the Gazette, and it stops at 2023.
- The proofs are about words. They do not say what a court would hold, and a model of an article is one reading of it.
- Replay shows that a history is consistent with both ends and with the words each Act removes. A date in the middle is as good as the footnote or Act it came from.
- Texts are compared by letters, digits and parentheses. Punctuation and capitals follow the 2026 print.
- The twelve Schedules are not replayed. Several are changed by ordinary Acts and orders that were not collected. Thirteen Amendment Acts touch only Schedules, and the 88th never came into force, so 92 of the 106 appear here.
- The edition prints some provisions that courts have struck down, such as 368(4) and (5) and the 99th Amendment. They are kept as printed, with notes.
- The 37th Amendment is not in the Department's catalogue and was read from a mirror. The 103rd is there only in Malayalam, so its words come from today's print.

This is not an official text and not legal advice. The official text is at [legislative.gov.in](https://www.legislative.gov.in).

## Run it

```sh
lake build            # checks everything, in a few minutes; core Lean only, no Mathlib
bash tools/audit.sh   # no sorry, no native_decide, only Lean's standard axioms

python tools/replay.py              # the replay, in Python
python tools/complete.py            # every Act's every target is accounted for
python tools/replay.py --show 359   # one article after each amendment

python tools/gen_lean.py            # needed once before the site
python site/build.py && python -m http.server -d site/dist
```

To rebuild the data from the sources, with PyMuPDF installed: `fetch.py`, `parse_today.py`, `collate_1949.py`, `notes.py`, `acts.py`, `solve.py`, `gen_lean.py`, `refs.py`, `findings.py`, `rules_lean.py`, `bills.py`, `central.py`, `checkup.py`, `attempts.py`, `faults.py`, `export.py`, `summary.py`, all in `tools/`, in that order. `data/MANIFEST.json` has the URL and checksum of every source. The scanned Acts also go through `ocr_scans.ps1`, which uses the OCR built into Windows.

| Where | What |
|---|---|
| `Leanvidhan/Kernel` | text, history, citations and search |
| `Leanvidhan/Lang`, `Charter.lean` | the language for bills, tests and statutes, and the 39 tests |
| `Leanvidhan/Bills`, `Cases` | four bills as Lean, and what their words do |
| `Leanvidhan/Model` | models of the Constitution, written by hand |
| `Leanvidhan/Const`, `Acts`, `Refs`, `Findings`, `Rules`, `Central` | generated from `data/` |
| `data/history`, `data/rules` | how each article changed ([how to write one](docs/writing-histories.md)), and the rules in it |
| `site` | the site: the home page is a case study in figures, `explore` has every law by year and every article by version, `docs` has the rest |
| `data/gists.json` | one plain sentence on what each amendment did, written by a language model from the Act |

## Sources

The Legislative Department, Ministry of Law and Justice, for the 2026 edition and the Amendment Acts. Parliament's website and the Gazette of India for bills and tax law. The Internet Archive for the early texts. PRS Legislative Research and the Election Commission of India for the 2022 presidential figures. [open-laws](https://github.com/kanoonhq/open-laws) for the central Acts.

## Licence

[Apache 2.0](LICENSE) for the code, proofs, readings and site. The law itself is not ours to license. See [NOTICE](NOTICE).
