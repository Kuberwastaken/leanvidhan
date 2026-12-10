import Leanvidhan.Lang.Test
import Leanvidhan.Const
/-!
# Linting a bill

`#lint B132` reads the Constitution as the bill would leave it and reports

* **dangling**: words the bill puts in that name an article or clause which will not be there, and old references it breaks
* **left behind**: a phrase the bill replaces that still stands in another article it does not touch
* **duplicate**: a clause number inserted where the article already has one
* **ratify**: articles on the proviso to 368(2), which need half the State legislatures as well

These are searches of the text, so they run as ordinary code. What must be trusted, that each clause fits, is proved when the bill compiles.
-/
open Lean Elab Command Meta Term

namespace Vidhan

inductive LintFinding
  | dangling (article target : String)
  | leftBehind (sec phrase article : String)
  | duplicate (article number : String)
  | ratify (article why : String)
  deriving Repr, BEq

instance : ToString LintFinding where
  toString
    | .dangling a t => s!"dangling     article {a} points at {t}, which will not be there"
    | .leftBehind c p a => s!"left behind  clause {c} replaces “{p}”, but article {a} still says it"
    | .duplicate a n => s!"duplicate    article {a} will have two clauses numbered {n}"
    | .ratify a w => s!"ratify       article {a} is on the proviso to 368(2): {w}"

def digits (cs : List Char) : String := String.ofList (cs.takeWhile fun c => c.isDigit || c.isUpper)

/-- Numbers of the articles a text names, as "article 19" or "articles 14, 19 and 21". -/
partial def namedArticles (s : String) : Array String := Id.run do
  let ws := ((s.replace "\n" " ").splitOn " ").toArray
  let mut out := #[]
  let mut i := 0
  while i < ws.size do
    if ws[i]! == "article" || ws[i]! == "articles" then
      let mut j := i + 1
      while j < ws.size do
        let w := digits ws[j]!.toList
        if w != "" && w.front.isDigit then
          out := out.push w
          j := j + 1
        else if #["and", "or", "to", "article"].contains ws[j]! then j := j + 1
        else break
      i := j
    else i := i + 1
  return out

/-- The clauses a text names as "clause (2) of article 118", as (article, "(2)"). -/
def namedClauses (s : String) : Array (String × String) := Id.run do
  let ws := ((s.replace "\n" " ").splitOn " ").toArray
  let mut out := #[]
  for i in [0:ws.size] do
    if i + 4 < ws.size && ws[i]! == "clause" && ws[i + 2]! == "of" && ws[i + 3]! == "article" then
      let x := ws[i + 1]!
      let n := digits ws[i + 4]!.toList
      if x.startsWith "(" && x.endsWith ")" && x.length ≤ 6 && n != "" && n.front.isDigit then out := out.push (n, x)
  return out

/-- Whether an article's words have a clause numbered `x`, a line beginning "(x)". -/
def hasClause (t x : String) : Bool := t.startsWith x || (t.splitOn ("\n" ++ x)).length > 1

/-- The proviso to article 368(2), by article number. Schedules are not modelled. -/
def entrenched (id : String) : Option String :=
  let n := (digits (id.toList.takeWhile Char.isDigit)).toNat?.getD 0
  if ["54", "55", "73", "162", "241", "279A"].contains id then some "clause (a) names it"
  else if 124 ≤ n && n ≤ 147 then some "the Union judiciary, Chapter IV of Part V"
  else if 214 ≤ n && n ≤ 231 then some "the High Courts, Chapter V of Part VI"
  else if 245 ≤ n && n ≤ 255 then some "legislative relations, Chapter I of Part XI"
  else if ["80", "81", "82"].contains id then some "the representation of States in Parliament"
  else if id == "368" then some "the amending article itself"
  else none

unsafe def evalAllUnsafe (e : Expr) : MetaM (List (String × Option String)) := do
  let ty ← mkAppM ``List #[← mkAppM ``Prod #[mkConst ``String, ← mkAppM ``Option #[mkConst ``String]]]
  evalExpr (List (String × Option String)) ty e
@[implemented_by evalAllUnsafe] opaque evalAll (e : Expr) : MetaM (List (String × Option String))

/-- Every article and its words on a day. -/
def wordsOn (as : List Article) (d : Day) : List (String × Option String) := as.map fun a => (a.id, (a.on d).map Text.words)

def lint (r : BillRecord) : CommandElabM (Array LintFinding) := do
  let (old, new) ← liftTermElabM do
    let d := mkNatLit r.day
    let ch := Lean.mkConst (r.name ++ `changed)
    return (← evalAll (← mkAppM ``wordsOn #[Lean.mkConst ``constitution, d]), ← evalAll (← mkAppM ``wordsOn #[ch, d]))
  let code := old.filter (fun x => !(new.any (·.1 == x.1))) ++ new
  let alive := fun (n : String) => code.any (fun x => x.1 == n && x.2.isSome)
  let before := fun (n : String) => old.any (fun x => x.1 == n && x.2.isSome)
  let wordsOf := fun (l : List (String × Option String)) (n : String) => ((l.find? (·.1 == n)).bind (·.2)).getD ""
  let mut out : Array LintFinding := #[]
  -- new words naming nothing
  for (_, k, o, w) in r.steps do
    let id := (k.toString.drop 1).toString
    for n in namedArticles w do
      unless alive n || (namedArticles o).contains n do out := out.push (.dangling id s!"article {n}")
    for (n, x) in namedClauses w do
      unless !alive n || hasClause (wordsOf code n) x || (namedClauses o).contains (n, x) do out := out.push (.dangling id s!"clause {x} of article {n}")
  -- old references the bill breaks
  for (id, t) in code do
    if let some t := t then
      for n in namedArticles t do
        if before n && !alive n then out := out.push (.dangling id s!"article {n}")
      for (n, x) in namedClauses t do
        if alive n && hasClause (wordsOf old n) x && !hasClause (wordsOf code n) x then out := out.push (.dangling id s!"clause {x} of article {n}")
  -- phrases replaced here and forgotten elsewhere
  for (c, _, o, w) in r.steps do
    if (o.splitOn " ").length ≥ 9 && w != "" then
      for (id, t) in code do
        if let some t := t then
          if (t.splitOn o).length > 1 then out := out.push (.leftBehind c (if o.length > 90 then (o.take 87).toString ++ "..." else o) id)
  -- two clauses with one number
  for (_, k, _, w) in r.steps do
    let id := (k.toString.drop 1).toString
    let num := (w.trimAsciiStart.toString.splitOn ")").head! ++ ")"
    if w.trimAsciiStart.startsWith "(" && num.length ≤ 5 then
      if let some (some t) := (new.find? (·.1 == id)).map (·.2) then
        if (t.splitOn ("\n" ++ num)).length + (if t.startsWith num then 1 else 0) > 2 then out := out.push (.duplicate id num)
  for (id, _) in new do
    if let some w := entrenched id then out := out.push (.ratify id w)
  return out.foldl (fun a x => if a.contains x then a else a.push x) #[]

elab "#lint " b:ident : command => do
  let some r := (billExt.getState (← getEnv)).find? (fun r => r.name == b.getId || b.getId.isSuffixOf r.name) | throwErrorAt b "no bill called {b.getId}"
  let fs ← lint r
  logInfo (m!"{r.title}\n{r.steps.size} clauses fit the text. {fs.size} findings" ++ (if fs.isEmpty then m!"" else m!"\n" ++ MessageData.joinSep (fs.toList.map (fun f => m!"  {toString f}")) m!"\n"))

end Vidhan
