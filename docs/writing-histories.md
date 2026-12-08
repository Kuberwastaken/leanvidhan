# Writing an article's history

`data/history/<article>.json` says how an article got from its 1949 words to today's.
`tools/solve.py` writes the ones the edition's footnotes fully explain (`"by": "footnotes"`).
The rest are written by a reader of the Acts (`"by": "reader"`).

## What to read

| File | Holds |
|---|---|
| `data/acts.jsonl` | the words of each Amendment Act (`n`, `words`, `grade`); `ocr` grades have scanning errors |
| `data/notes.jsonl` | the edition's footnotes, resolved to Act, section and date in force |
| `data/adopted.json` | article bodies as adopted in 1949 |
| `data/today.jsonl` | the edition of 1 May 2026, with bracket spans and footnotes |
| `data/worklist.json` | articles still open, with every Act whose words name them |

The format of an edit is documented at the top of `tools/replay.py`.

## Rules

1. Take `new` from the Act, word for word. Where the Act's scan is damaged, use the spelling in today's print.
   Never compose legal text.
2. Record **every** change, including ones a later Act undid. Articles 31D, 32A, 131A, 144A, 226A, 228A, 257A, 329A
   and 359A were born and died between editions: their words are only in the Acts. Some articles that look untouched
   were changed by the 42nd Amendment and put back by the 43rd or 44th.
3. `date` is the day the change came into force (the footnote's "w.e.f."), not the day of assent. For a provision never
   brought into force, leave the edit out and say so in `"notes"`. Retrospective changes get the Act's own commencement
   as `date` and the deemed date as `retro`.
4. An Act that only *mentions* an article (inside words it inserts elsewhere, "after article 2 insert 2A", or a
   temporary modification for a period) makes no edit. Say so in `"notes"` so nobody looks again.
5. Changes not made by a Constitution Amendment Act have a string as `act`: the Act or Order by name
   ("Andhra Pradesh Reorganisation Act, 2014", "C.O. 272"). A court's striking down does not edit the text; put it in `"notes"`.
   If the edition nevertheless prints the older text, use `"act": "COURT"` and name the case in `sec`.
6. If the 1949 text is damaged (a heading or a line from the next article stuck to it, a garbled word), do not hide it in
   an edit. Put the correction in `"base_fix": [["words as they stand", "words on the page"]]`, only where the early witnesses support it.
7. If today's print differs from what the law should say, and no Act explains it, that is a finding. Use
   `"act": "PRINT", "sec": "", "date": "2026-05-01"` and explain in `"notes"`. Check first that it is not your own slip.

Done means `python tools/replay.py <article>` prints `MATCHES today's official text`.
Provenance below 1.0 on a text-grade Act usually means you typed something the Act does not say.
