import Leanvidhan.Const
/-!
# Does the checker notice?

A checker that accepts everything also accepts the truth. So every edit in the history is spoiled, one at a time, in each of five ways,
and the kernel is asked about the spoiled article.

* `drop`: leave the edit out
* `shift`: make the same cut one byte further on
* `typoOld`: change one letter of the words it claims to remove
* `typoNew`: change one letter of the words it puts in
* `twice`: make the edit twice

A mutant that is still accepted is a *survivor*. Survivors are not hidden: they are listed, and each says something true about the method.
-/
namespace Vidhan.Tests

inductive Mutation | drop | shift | typoOld | typoNew | twice
  deriving Repr, DecidableEq

def Mutation.all : List Mutation := [.drop, .shift, .typoOld, .typoNew, .twice]

/-- Change the first letter. Nothing to change in an empty text. -/
def spoil (t : Text) : Option Text := if t.len = 0 then none else some ⟨t.len, if t.code % 256 = 120 then t.code + 1 else t.code - t.code % 256 + 120⟩

/-- The spoiled edit, or `none` where this mutation does not apply. `drop` gives no edits, `twice` gives two. -/
def Mutation.on : Mutation → Edit → Option (List Edit)
  | .drop, _ => some []
  | .twice, e => some [e, e]
  | .shift, ⟨s, c, d, .splice i o n⟩ => some [⟨s, c, d, .splice (i + 1) o n⟩]
  | .typoOld, ⟨s, c, d, .splice i o n⟩ => (spoil o).map fun o => [⟨s, c, d, .splice i o n⟩]
  | .typoNew, ⟨s, c, d, .splice i o n⟩ => (spoil n).map fun n => [⟨s, c, d, .splice i o n⟩]
  | .typoNew, ⟨s, c, d, .create n⟩ => (spoil n).map fun n => [⟨s, c, d, .create n⟩]
  | _, _ => none

/-- Every mutant of an article, with the position of the edit. -/
def mutants (a : Article) : List (Nat × Mutation × Article) :=
  (List.range a.edits.length).flatMap fun k => Mutation.all.filterMap fun m =>
    match a.edits.drop k with
    | e :: rest => (m.on e).map fun es => (k, m, { a with edits := a.edits.take k ++ es ++ rest })
    | [] => none

/-- Mutants the checker accepts. -/
def survivors (a : Article) : List (Nat × Mutation) := (mutants a).filterMap fun (k, m, b) => if b.ok then some (k, m) else none

def count (f : Article → Nat) : Nat := (constitution.map f).foldl (· + ·) 0

/-- 2,974 mutants of 710 edits. -/
theorem how_many : count (fun a => (mutants a).length) = 2974 := by decide +kernel

/-- **In an article that is in force today, the checker rejects every mutant.** No edit can be dropped, moved, misquoted or repeated
without the replay failing. -/
theorem none_survive_in_force : constitution.all (fun a => a.today.isNone || (survivors a).isEmpty) = true := by decide +kernel

/-- The nineteen that survive are in articles that have been omitted. There is no text of today to compare the end with, so a slip after
the last cut goes unseen by the replay. The words an Act inserted are checked a second way, against the Act: see `Acts`. -/
theorem nineteen_survive : count (fun a => (survivors a).length) = 19 := by decide +kernel

end Vidhan.Tests
