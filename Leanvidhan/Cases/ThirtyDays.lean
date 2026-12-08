import Leanvidhan.Bills.B130
/-!
# Case: twenty-nine days in

The 130th Amendment Bill takes a Minister out of office after "any period of thirty consecutive days" in custody. What it counts is an
unbroken run. One free day starts the count again, and the Minister may be appointed again on release.

So the rule can be met by a day's release in thirty, and it can also be tripped by a detention that ends on the thirtieth day with no
charge. The theorems give the exact reach of the words. Whether that is what Parliament wants is not a question for a proof.
-/
namespace Vidhan.Cases.ThirtyDays

cite thirty_consecutive : B130.a75 at 20270101 says "for any period of thirty consecutive days during holding the office as such, is arrested and detained in custody"
cite by_thirty_first : B130.a75 at 20270101 says "to be tendered by the thirty-first day, after being taken in such custody"
cite may_return : B130.a75 at 20270101 says "nothing in this clause shall prevent such Prime Minister or Minister from being subsequently appointed as the Prime Minister or a Minister, by the President, on his release from custody"

/-- A record of days: `true` is a day in custody. -/
abbrev Diary := Nat → Bool

/-- The clause bites if some thirty days in a row were spent in custody. -/
def Removed (c : Diary) : Prop := ∃ s, ∀ k, k < 30 → c (s + k) = true

/-- In custody on every day but each thirtieth. -/
def almostAlways : Diary := fun d => decide (d % 30 ≠ 29)

/-- **A Minister can spend 29 days of every 30 in custody, for ever, and never lose office under this clause.** -/
theorem never_removed : ¬ Removed almostAlways := by
  rintro ⟨s, h⟩
  have := h (29 - s % 30) (by omega)
  simp only [almostAlways, decide_eq_true_eq] at this
  omega

/-- And no pattern does better: any thirty days without a break in custody trip it. -/
theorem thirty_is_enough {c : Diary} {s : Nat} (h : ∀ k, k < 30 → c (s + k) = true) : Removed c := ⟨s, h⟩

/-- Days in custody among the first `n`. -/
def held (c : Diary) : Nat → Nat
  | 0 => 0
  | n + 1 => held c n + (if c n then 1 else 0)

/-- Over a five-year term that is 1,766 days out of 1,826. -/
theorem five_years_of_it : held almostAlways 1826 = 1766 := by decide +kernel

/-- The clause turns on arrest and detention on an allegation. A charge, trial or conviction is no part of the condition: the word is not there. -/
theorem no_charge_needed : (["charge", "convict", "trial"].all fun w => !(((B130.a75.on 20270101).getD Text.empty).between law!"(5A)" law!"(6)").contains (Text.ofString w)) = true := by
  decide +kernel

/-- The same clause for Delhi begins "if a Minister" and never comes to a "then": the two others have no "if". -/
theorem stray_if : B130.a239AA.speaks 20270101 law!"if a Minister, who for any period of thirty consecutive days" = true
    ∧ B130.a75.speaks 20270101 law!"if a Minister, who" = false ∧ B130.a164.speaks 20270101 law!"if a Minister, who" = false := by
  refine ⟨?_, ?_, ?_⟩ <;> decide +kernel

end Vidhan.Cases.ThirtyDays
