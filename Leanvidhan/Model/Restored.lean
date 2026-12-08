import Leanvidhan.Kernel.Search
import Leanvidhan.Const.PartV_50
import Leanvidhan.Const.PartV_100
import Leanvidhan.Const.PartVI_150
import Leanvidhan.Const.PartVI_200
import Leanvidhan.Const.PartXV
/-!
# There and back

Some articles read today exactly as they did in 1949 and yet were changed in
between. Replaying from 1949 to 2026 cannot find such a change, because leaving
it out gives the same answer. `tools/complete.py` looks for them from the other
side: every article an Act names as a target must have an edit or a note.

From January 1977 to June 1979 the term of the House of the People was six years,
and the President did not have to follow the Election Commission on who was disqualified.
-/

namespace Vidhan.Restored

/-- The same letters, digits and parentheses. -/
def sameWords (a : Article) : Bool :=
  match a.adopted, a.today with
  | some x, some y => sameText (some x.fold) (some y.fold)
  | _, _ => false

/-- Amended, and back to the words of 1949. -/
theorem there_and_back : [a83, a103, a172, a192, a225, a228, a329].all (fun a => !a.edits.isEmpty && sameWords a) = true := by decide +kernel

/-! ## The term of the House -/

def sixYears (d : Day) : Bool := a83.speaks d law!"shall continue for six years from the date appointed for its first meeting"

/-- The House of the People had a six-year term from 3 January 1977 to 19 June 1979, and on no other day. -/
theorem six_year_house {d : Nat} (h : 19500126 ≤ d) : sixYears d = true ↔ 19770103 ≤ d ∧ d < 19790620 := by
  have key : ∀ x y : Nat, a83.quiet x y = true → x ≤ d → d ≤ y → sixYears d = sixYears x :=
    fun x y q h1 h2 => by simp only [sixYears, Article.speaks_const q h1 h2]
  by_cases h1 : d < 19770103
  · rw [key 19500126 19770102 (by decide +kernel) h (by omega)]
    exact ⟨fun c => absurd c (by decide +kernel), fun c => absurd c.1 (by omega)⟩
  by_cases h2 : d < 19790620
  · rw [key 19770103 19790619 (by decide +kernel) (by omega) (by omega)]
    exact ⟨fun _ => by omega, fun _ => by decide +kernel⟩
  · have s : a83.settled 19790620 = true := by decide +kernel
    have e : sixYears d = sixYears 19790620 := by simp only [sixYears, Article.speaks_settled s (show 19790620 ≤ d by omega)]
    rw [e]
    exact ⟨fun c => absurd c (by decide +kernel), fun c => absurd c.2 h2⟩

/-! ## Who decides that a member is disqualified -/

cite bound_by_commission : a103 at 19770102 says "shall obtain the opinion of the Election Commission and shall act according to such opinion"
cite need_only_consult : a103 at 19770103 says "the President shall consult the Election Commission"
cite bound_again : a103 at 19790620 says "shall obtain the opinion of the Election Commission and shall act according to such opinion"

end Vidhan.Restored
