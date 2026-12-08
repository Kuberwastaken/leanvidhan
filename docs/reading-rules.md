# Reading an article into rules

Every paragraph of the Constitution in force is read into typed rules: who must, may or must not do what, when, and unless what.
A rule is a reading. What is *checked* is that it quotes the article exactly and that no paragraph was skipped.

Write one file per article: `data/rules/<article>.json`

```json
{"art": "85", "rules": [
  {"k": "power", "who": "President", "to": "Parliament", "what": "summon each House to meet", "when": "from time to time", "q": "The President shall from time to time summon each House of Parliament to meet"},
  {"k": "limit", "who": "President", "what": "no more than six months between two sessions", "num": [6, "months"], "q": "six months shall not intervene between its last sitting in one session and the date appointed for its first sitting in the next session"}
 ],
 "doubts": []}
```

## Fields

| | |
|---|---|
| `k` | the kind, from the list below |
| `who` | the holder: whoever has the duty, power, right, or is bound. From the list of actors below |
| `to` | optional: whoever it is owed to or exercised over, from the same list |
| `what` | the action or content, in plain words, under 15 words, starting with a verb where it is an action |
| `if` | optional list of conditions, short |
| `unless` | optional list of exceptions, short |
| `when` | optional time or deadline, in words |
| `num` | optional `[number, unit]` where the rule turns on a number: `[14,"days"]`, `[0.6667,"of members present and voting"]`, `[35,"years of age"]` |
| `q` | the exact words the rule rests on, copied from the article: one unbroken stretch, usually 6 to 40 words |

## Kinds

`duty` must do · `ban` must not · `power` may do, and it changes legal position · `right` is entitled to · `immunity` cannot be sued, questioned or made to ·
`definition` a word means something · `creation` sets up a body or office · `qualification` who can hold an office, or is barred ·
`limit` a ceiling, floor, term, age or majority · `procedure` how a step is taken · `effect` a legal result that follows by itself ·
`override` applies notwithstanding, or is subject to, something else · `goal` a directive or aspiration no court enforces · `saving` keeps something old alive

Choose the most specific. `shall have power` and `may` are powers. `shall` followed by an actor's action is a duty. "Nothing in this article shall prevent the State from..." is a power.

## Actors

President, Vice-President, Prime Minister, Union Ministers, Union Government, Parliament, Lok Sabha, Rajya Sabha, Speaker, Chairman, Members of Parliament,
Governor, Chief Minister, State Ministers, State Government, State Legislature, Legislative Assembly, Legislative Council, Members of State Legislatures,
Supreme Court, Chief Justice of India, High Court, Judges, Subordinate courts, All courts, Attorney-General, Advocate-General, Comptroller and Auditor-General,
Election Commission, Public Service Commission, Finance Commission, GST Council, Commission for classes (SC, ST, OBC, language), Tribunals,
Panchayat, Municipality, Co-operative society, Union territory administrator, Autonomous council, Public servants, The State, Everyone, Citizens, Minorities, Scheduled Castes and Tribes, Backward classes, Women and children, Workers, Other

"The State" is the State of article 12. A single State's government is "State Government". Use `Other` sparingly.

## Coverage

Each line of the article (as `tools/rules.py --text <article>` prints it) must contain the start of at least one quotation. Long lines usually hold several rules.
Every proviso, Explanation and lettered item counts. For a bare list, one rule per item is right when each item is its own rule, and it may be short.

## Doubts

While reading, note anything that looks wrong **in the text itself**. Only what you can show with words from the Constitution:

```json
{"kind": "contradiction", "q": "exact words", "other": {"art": "83", "q": "exact words there"}, "why": "one or two sentences: what cannot both hold, or what cannot be worked out"}
```

Kinds: `contradiction` two rules cannot both be followed · `overlap` two provisions cover one case differently · `circular` a thing is defined or decided by itself ·
`impossible` a condition nothing can meet · `gap` a case the rule must decide and does not · `double-definition` · `undefined-term` a technical term used and defined nowhere ·
`stale` refers to something that no longer exists, or a date long past · `misaligned` provisions that mirror each other (Union and State, President and Governor) but differ without evident reason ·
`grammar` a sentence that cannot be parsed · `wrong-word`

A broad or vague standard is not a fault. Nor is a policy you dislike, nor something another article plainly resolves. Zero doubts is a normal result.
Doubts are re-read by someone else who has only the text, and dropped unless confirmed.

Done means `python tools/rules.py <article> ...` reports `ok` for each article.
