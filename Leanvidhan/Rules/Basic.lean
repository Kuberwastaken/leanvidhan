import Leanvidhan.Kernel.Search
/-!
# Typed rules

A rule is a reading of some words: who must, may or must not do what. `quote` and `pos` tie it to them.
-/
namespace Vidhan

inductive RuleKind
  | duty | ban | power | right | immunity | definition | creation | qualification | limit | procedure | effect | override | goal | saving
  deriving DecidableEq, Repr

structure Rule where
  kind : RuleKind
  who : String
  what : String
  pos : Nat
  quote : Text

/-- The rules read from one article. `lines` are the stretches of text between line breaks that have words in them. -/
structure Reading where
  article : Article
  lines : List (Nat × Nat)
  rules : List Rule

/-- Every quotation is in the article as printed in 2026, where it is said to be. -/
def Reading.quotes (r : Reading) : Bool := match r.article.today with | some t => r.rules.all (fun x => t.has x.pos x.quote) | none => false

/-- Nothing was skipped: in each line some rule begins. -/
def Reading.complete (r : Reading) : Bool := r.lines.all (fun l => r.rules.any (fun x => Nat.ble l.1 x.pos && Nat.blt x.pos l.2))

end Vidhan
