# Contributing

Corrections are the most useful thing you can send. If a word, a date or a history is wrong, open an issue with the article, what it says here, and the source that says otherwise (a Gazette page, an Amendment Act, the Government's print).

## Before a pull request

You need [elan](https://github.com/leanprover/elan), Python 3 and Node. These are the checks CI runs; a pull request has to pass all of them.

```sh
lake build                                   # every proof
bash tools/audit.sh                          # no sorry, no native_decide, only Lean's standard axioms
python3 tools/replay.py                      # every history replays to today's text: "differ: 0; broken: 0"
python3 tools/gen_lean.py && git diff --exit-code -- Leanvidhan   # the Lean matches the data it is made from
node tools/agree.mjs                         # the site's checker gives Lean's answer on every bill
python3 site/build.py && node tools/words.mjs
```

## Ground rules

- Much of the Lean under `Leanvidhan/` (the articles in `Const/`, the Acts in `Acts/`) is written by `tools/gen_lean.py` from `data/`. Change the data or the generator, not those files by hand; CI fails if they differ.
- Every text has a source. A new source file is listed with its address and fingerprint in `data/MANIFEST.json`.
- No `sorry`, no `native_decide`, no new axioms.
- Keep claims exact. Say what was checked, and nothing more.

## Licence

By contributing you agree that your work is released under the [Apache License 2.0](LICENSE), like the rest of the project.
