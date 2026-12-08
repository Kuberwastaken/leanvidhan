import Leanvidhan.Kernel.Search
import Leanvidhan.Const.PartXVIII
/-!
# The Emergency, as the text allowed it

On 25 June 1975 a Proclamation of Emergency was issued for "internal
disturbance". Two days later an order under article 359 suspended the right to
move any court to enforce articles 14, 21 and 22, and in 1976 the Supreme Court
held (*ADM Jabalpur v. Shivkant Shukla*) that a person detained under it could
not ask a court for liberty.

Nothing here argues about that case. The theorems say what the *words* allowed,
day by day, and when they stopped allowing it. Each predicate is a search of
the official text as it stood on day `d`, so the theorems hold for every day
since the commencement, not for a sample.
-/

namespace Vidhan.Emergency

/-! ## 1. The right to life -/

/-- The President may by order suspend the right to go to court. -/
def courtsCanBeShut (d : Day) : Bool := a359.speaks d law!"the President may by order declare that the right to move any court for the enforcement of such of the rights conferred by Part III"

/-- The text takes articles 20 (fair trial) and 21 (life and liberty) out of that power. -/
def lifeIsSpared (d : Day) : Bool := a359.speaks d law!"(except articles 20 and 21)"

/-- On day `d` the text let the President shut the courts to a claim for life and liberty. -/
def lifeSuspendable (d : Day) : Bool := courtsCanBeShut d && !lifeIsSpared d

/-- **For twenty-nine years article 359 let the right to life be suspended; since 20 June 1979 its words do not.**
A statement about every day from 26 January 1950 on. It is about article 359 alone. From 1988 to 1990 article 359A changed how
article 359 was to be read in Punjab: see `Days.life_in_punjab`. -/
theorem life_suspendable_iff {d : Nat} (h : 19500126 ≤ d) : lifeSuspendable d = true ↔ d < 19790620 := by
  have key : ∀ x y : Nat, a359.quiet x y = true → x ≤ d → d ≤ y → lifeSuspendable d = lifeSuspendable x := by
    intro x y q h1 h2
    simp only [lifeSuspendable, courtsCanBeShut, lifeIsSpared, Article.speaks_const q h1 h2]
  by_cases h1 : d < 19750801
  · rw [key 19500126 19750800 (by decide +kernel) h (by omega)]
    exact ⟨fun _ => by omega, fun _ => by decide +kernel⟩
  by_cases h2 : d < 19770103
  · rw [key 19750801 19770102 (by decide +kernel) (by omega) (by omega)]
    exact ⟨fun _ => by omega, fun _ => by decide +kernel⟩
  by_cases h3 : d < 19790620
  · rw [key 19770103 19790619 (by decide +kernel) (by omega) (by omega)]
    exact ⟨fun _ => by omega, fun _ => by decide +kernel⟩
  · have e : lifeSuspendable d = lifeSuspendable 19790620 := by
      have s : a359.settled 19790620 = true := by decide +kernel
      simp only [lifeSuspendable, courtsCanBeShut, lifeIsSpared, Article.speaks_settled s (show 19790620 ≤ d by omega)]
    rw [e]
    exact ⟨fun c => absurd c (by decide +kernel), fun c => absurd c h3⟩

/-! ## 2. What an Emergency could be declared for -/

def forInternalDisturbance (d : Day) : Bool := a352.speaks d law!"war or external aggression or internal disturbance"
def forArmedRebellion (d : Day) : Bool := a352.speaks d law!"war or external aggression or armed rebellion"

/-- The ground used in 1975 was in the text on 25 June 1975... -/
theorem ground_of_1975 : forInternalDisturbance 19750625 = true := by decide +kernel

/-- ...and has been gone since the 44th Amendment, which put a narrower one in its place. -/
theorem ground_removed {d : Nat} (h : 19790620 ≤ d) : forInternalDisturbance d = false ∧ forArmedRebellion d = true := by
  have s : a352.settled 19790620 = true := by decide +kernel
  constructor
  · rw [forInternalDisturbance, Article.speaks_settled s h]; decide +kernel
  · rw [forArmedRebellion, Article.speaks_settled s h]; decide +kernel

/-! ## 3. Whether a court could look

The 38th Amendment came into force on 1 August 1975, five weeks into the Emergency, and
was deemed always to have been there. The 44th took it out. -/

def beyondCourts (d : Day) : Bool := a352.speaks d law!"shall be final and conclusive and shall not be questioned in any court on any ground"

theorem beyond_courts_window {d : Nat} (h : 19500126 ≤ d) : beyondCourts d = true ↔ 19750801 ≤ d ∧ d < 19790620 := by
  have key : ∀ x y : Nat, a352.quiet x y = true → x ≤ d → d ≤ y → beyondCourts d = beyondCourts x :=
    fun x y q h1 h2 => by simp only [beyondCourts, Article.speaks_const q h1 h2]
  by_cases h1 : d < 19750801
  · rw [key 19500126 19750800 (by decide +kernel) h (by omega)]
    exact ⟨fun c => absurd c (by decide +kernel), fun c => absurd c.1 (by omega)⟩
  by_cases h2 : d < 19770103
  · rw [key 19750801 19770102 (by decide +kernel) (by omega) (by omega)]
    exact ⟨fun _ => by omega, fun _ => by decide +kernel⟩
  by_cases h3 : d < 19790620
  · rw [key 19770103 19790619 (by decide +kernel) (by omega) (by omega)]
    exact ⟨fun _ => by omega, fun _ => by decide +kernel⟩
  · have s : a352.settled 19790620 = true := by decide +kernel
    have e : beyondCourts d = beyondCourts 19790620 := by simp only [beyondCourts, Article.speaks_settled s (show 19790620 ≤ d by omega)]
    rw [e]
    exact ⟨fun c => absurd c (by decide +kernel), fun c => absurd c.2 h3⟩

/-! ## 4. How long it could last

The words first, then a model of them. Time is counted in months from the Proclamation. -/

cite first_approval_1950 : a352 at 19500126 says "shall cease to operate at the expiration of two months unless before the expiration of that period it has been approved by resolutions of both Houses of Parliament"
cite first_approval_now : a352 at 20260501 says "cease to operate at the expiration of one month unless before the expiration of that period it has been approved by resolutions of both Houses of Parliament"
cite renewal_now : a352 at 20260501 says "A Proclamation so approved shall, unless revoked, cease to operate on the expiration of a period of six months from the date of the passing of the second of the resolutions approving the Proclamation"
cite special_majority_now : a352 at 20260501 says "only by a majority of the total membership of that House and by a majority of not less than two-thirds of the Members of that House present and voting"
cite cabinet_in_writing : a352 at 20260501 says "unless the decision of the Union Cabinet (that is to say, the Council consisting of the Prime Minister and other Ministers of Cabinet rank appointed under article 75) that such a Proclamation may be issued has been communicated to him in writing"

/-- In 1950 nothing in article 352 made an approved Proclamation end: the words "six months" are nowhere in it. -/
theorem no_renewal_in_1950 : a352.speaks 19500126 law!"six months" = false := by decide +kernel

/-- A rule for how a Proclamation lives: `first` months to win approval, then `term` months per approval (`none`: for ever). -/
structure Clock where
  first : Nat
  term : Option Nat

/-- Article 352 as adopted, and since the 44th Amendment. -/
def clock1950 : Clock := ⟨2, none⟩
def clock1979 : Clock := ⟨1, some 6⟩

/-- Month `m` is covered, if approval came in month `a` and continuance was then voted `k` times. -/
def Clock.alive (c : Clock) (a k m : Nat) : Prop :=
  m < c.first ∨ (a < c.first ∧ match c.term with | none => True | some t => m < a + t * (k + 1))

/-- One approval, and the 1950 Emergency never has to come back to Parliament. -/
theorem once_approved_for_ever (m : Nat) : clock1950.alive 0 0 m := Or.inr ⟨by decide, trivial⟩

/-- Now `k` renewals buy at most `6(k+1)` months after the approval, whatever anyone intends. -/
theorem lapses_without_votes {a k m : Nat} (h : clock1979.alive a k m) : m < 1 + 6 * (k + 1) := by
  unfold Clock.alive clock1979 at h
  simp only at h
  omega

/-- So an Emergency as long as the last one (21 months, June 1975 to March 1977) would need at least three renewals,
each by two-thirds of both Houses. -/
theorem twenty_one_months_needs_three {a k : Nat} (h : clock1979.alive a k 20) : 3 ≤ k := by
  have := lapses_without_votes h
  omega

/-! ## 5. President's rule in a State -/

cite states_rule_approval : a356 at 20260501 says "cease to operate at the expiration of two months unless before the expiration of that period it has been approved by resolutions of both Houses of Parliament"
cite states_rule_ceiling : a356 at 20260501 says "but no such Proclamation shall in any case remain in force for more than three years"
cite states_rule_second_year : a356 at 20260501 says "for any period beyond the expiration of one year from the date of issue of such Proclamation shall not be passed by either House of Parliament unless"
cite punjab_five_years : a356 at 20260501 says "in the case of the Proclamation issued under clause (1) on the 11th day of May, 1987 with respect to the State of Punjab, the reference in the first proviso to this clause to \"three years\" shall be construed as a reference to five years"

/-- The ceiling for Punjab, read off the text: three years, then three and a half, four, five. Three amendments in
eleven months moved one number for one State. -/
def punjabCeiling (d : Day) : Nat :=
  bif a356.speaks d law!"shall be construed as a reference to five years" then 60
  else bif a356.speaks d law!"shall be construed as a reference to four years" then 48
  else bif a356.speaks d law!"three years and six months" then 42 else 36

theorem punjab_ceiling_moves :
    [19900106, 19900416, 19901004, 19910312].map punjabCeiling = [36, 42, 48, 60] := by decide +kernel

/-- The proviso is still printed, nearly thirty-nine years after the Proclamation it names. It can apply to no other. -/
theorem punjab_still_there : punjabCeiling 20260501 = 60 := by decide +kernel

end Vidhan.Emergency
