# Writing a bill, a test or a statute

The quickest way is “Write a law” on the site, which checks as you type. To state theorems as well, write a file here.

```lean
import Leanvidhan.Lang.Lint
import Leanvidhan.Charter
namespace Vidhan

bill Sixteen "Votes at sixteen" at 20270101 where
  clause "2" in a326 replace "eighteen years" with "sixteen years"

#lint Sixteen
#test Sixteen

theorem done : Sixteen.a326.speaks Sixteen.now law!"sixteen years" = true := by decide +kernel

end Vidhan
```

Save it in `Leanvidhan/Bills/` and run `lake env lean Leanvidhan/Bills/Sixteen.lean`.

## Clauses

| Clause | What it does |
|---|---|
| `in a326 replace "…" with "…"` | Swaps words. They must be in the article exactly once. |
| `in a19 within "(2) Nothing" replace "…" with "…"` | The same, for words that occur more than once: the first place after the words in `within`. |
| `in a75 after "…" insert "…"` | Adds words after others. |
| `in a81 strike "…"` | Takes words out. |
| `in a47 add "…"` | Adds to the end of the article. |
| `in a368 substitute "…"` | Replaces the whole article. |
| `strike a324` | Omits an article. |
| `create a21B "Title" "…"` | Adds one. |

Clauses are applied in order, and each sees the work of those before it. A paragraph ends with `\n`. The Preamble is `preamble`.

Inside the bill's namespace `a326` is the article as amended, and `now` is the day it takes effect. An article the bill does not touch keeps its name from outside.

## What the linter looks for

- **dangling**: an article that will point at one that is not there
- **left behind**: a long phrase the bill changes in one article and leaves in another
- **duplicate**: words inserted twice
- **ratify**: a change that the proviso to article 368(2) sends to the States, and why

It reads words, so it can miss an indirect effect on the matters in the proviso. It proves nothing. It tells you where to look.

## Tests

A test is a yes-or-no question about the Constitution that is answered "yes" today. The comment is required, because it is what people see when the test falls.

```lean
/-- Articles 20 and 21 cannot be suspended even in an Emergency. -/
test life_survives_emergency : a359.speaks now law!"(except articles 20 and 21)"
```

Add one to `Leanvidhan/Charter.lean` and every bill is run against it.

## Any other law

```lean
statute ita156 "Income-tax Act, 2025, s. 156(2)" at 20260401
  source "https://egazette.gov.in/WriteReadData/2025/265620.pdf" page 186 sha "7acfb16f…"
  text "…"

cite relief : ita156 at 20260401 says "exceeds twelve lakh rupees"
```

A statute is then an article like any other: it can be quoted, searched and amended. Give the official copy as the source, with the page and the file's sha256. `Leanvidhan/Cases/TheRaise.lean` is a whole case written this way.

## A case

1. Quote the words with `cite`. If the quotation is wrong, the file stops there.
2. Define what you take them to mean, as briefly as you can. This is the step a reader will want to argue with, so keep it in one place.
3. Prove what follows.
4. Say in the file what you left out.
