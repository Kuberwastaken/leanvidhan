import Leanvidhan.Bills.B129
/-!
# Case: the House that never gets five years again

The 129th Amendment Bill keeps Union and State elections in step. If the Lok Sabha falls early, the next one serves only what was left
of the five years. The idea is that after that the five-year cycle resumes.

The words do something else. Clause (3) says the full term of *the* House is five years from *its* first meeting. A mid-term House has a
first meeting too, so it has a full term of five years, although clause (5) lets it sit for less. When its shortened time runs out, that
"shall operate as a dissolution", and it comes sooner than the expiry of its full term. So clause (4) gives it an unexpired term, and
clause (5) gives the next House only that.

Read that way, one early dissolution shortens every House that follows, for ever. Read as it was surely meant, with the full term fixed
by the last general election, it does not. The theorems state both. The repair is a few words in clause (3).

Days are counted from a first meeting, five years are `T` days, and the gap between a dissolution and the next first meeting is ignored:
it does not change the argument.
-/
namespace Vidhan.Cases.UnexpiredTerm

/-! ## The words -/

cite full_term : B129.a83 at 20270101 says "The five-year period from the date of first meeting of the House of the People shall be referred to as the full term of the House of the People."
cite unexpired_term : B129.a83 at 20270101 says "Where the House of the People is dissolved sooner than the expiry of its full term, the period between its date of dissolution and five years from the date of the first meeting shall be referred to as its unexpired term."
cite next_house : B129.a83 at 20270101 says "shall continue for such period as is equal to the unexpired term of the immediately preceding House of the People and expiration of this period shall operate as a dissolution of the House."

/-! ## The literal reading: every House has its own five years -/

/-- How long the next House may sit, when this one sat for `sat` days. A House that sat its full `T` days is followed by a House with `T`. -/
def next (T sat : Nat) : Nat := if sat < T then T - sat else T

/-- Terms of the Houses that follow, if every later House sits for all the time it is allowed. -/
def terms (T sat : Nat) : Nat → Nat
  | 0 => next T sat
  | n + 1 => next T (terms T sat n)

/-- **One early dissolution, and no House ever has five years again**, even if none is ever dissolved early again. -/
theorem never_five_years_again {T sat : Nat} (h0 : 0 < sat) (h1 : sat < T) : ∀ n, 0 < terms T sat n ∧ terms T sat n < T
  | 0 => by simp only [terms, next, h1, ite_true]; omega
  | n + 1 => by
    obtain ⟨a, b⟩ := never_five_years_again h0 h1 n
    simp only [terms, next, b, ite_true]; omega

/-- The terms swing between what was left and what had been served. -/
theorem they_alternate {T sat : Nat} (h0 : 0 < sat) (h1 : sat < T) : ∀ n, terms T sat (2 * n) = T - sat ∧ terms T sat (2 * n + 1) = sat
  | 0 => by
    have e : terms T sat 0 = T - sat := by simp only [terms, next, h1, ite_true]
    refine ⟨e, ?_⟩
    show next T (terms T sat 0) = sat
    rw [e]; unfold next; split <;> omega
  | n + 1 => by
    obtain ⟨_, b⟩ := they_alternate h0 h1 n
    have e : 2 * (n + 1) = 2 * n + 1 + 1 := by omega
    have c : terms T sat (2 * n + 1 + 1) = T - sat := by rw [terms, b]; unfold next; split <;> omega
    refine ⟨by rw [e, c], ?_⟩
    rw [e, terms, c]; unfold next; split <;> omega

/-- A House that falls after four years: one year, four, one, four, one, four. -/
theorem after_four_years : (List.range 6).map (terms 5 4) = [1, 4, 1, 4, 1, 4] := by decide

/-! ## The intended reading: one full term per general election -/

/-- Time used in the current cycle after a House that had `left` to run sat for `sat` of it. At the end of the cycle a new one of `T` begins. -/
def nextIntended (T left sat : Nat) : Nat := if sat < left then left - sat else T

/-- A House that sits out its time is followed by one with the full term. -/
theorem intended_recovers (T left : Nat) : nextIntended T left left = T := by simp [nextIntended]

/-- The two readings agree on the first mid-term House, which is why the trouble is easy to miss... -/
theorem agree_at_first {T sat : Nat} (h : sat < T) : next T sat = nextIntended T T sat := by simp [next, nextIntended, h]

/-- ...and part at the second. -/
theorem part_at_second {T sat : Nat} (h0 : 0 < sat) (h1 : sat < T) : next T (next T sat) ≠ nextIntended T (next T sat) (next T sat) := by
  rw [intended_recovers]
  unfold next; repeat' split
  all_goals omega

end Vidhan.Cases.UnexpiredTerm
