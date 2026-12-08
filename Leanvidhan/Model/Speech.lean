import Leanvidhan.Kernel.Search
import Leanvidhan.Const.PartIII
/-!
# What speech may be restricted for

Article 19(2) lists the grounds on which the State may restrict speech. It has
had three texts. This file asks each of them, and proves one thing about all of
them: "the interests of the general public", which is enough to restrict a trade
under clause (6), has never been enough to restrict speech.

The First Amendment deemed its version always to have been in force. Dates here
are the days the words changed on paper; see the edit's `retro` date in the data.
-/

namespace Vidhan.Speech

/-- Clause (2), the limits on speech, as it stood on a day. -/
def limits (t : Option Text) : Text := (t.getD Text.empty).between law!"(2) Nothing in sub-clause (a)" law!"(3) Nothing"
/-- Clause (6), the limits on trade and profession. -/
def tradeLimits (t : Option Text) : Text := (t.getD Text.empty).between law!"(6) Nothing in sub-clause (g)" law!"(7) Nothing"

def grounds : List Text := [law!"security of the State", law!"friendly relations with foreign States", law!"public order", law!"decency or morality",
  law!"contempt of court", law!"defamation", law!"incitement to an offence", law!"sovereignty and integrity of India"]

def row (d : Day) : List Bool := grounds.map (limits (a19.on d)).contains

/-- As adopted: decency or morality, contempt of court, defamation, and the security of the State in other words. No "public order". -/
theorem in_1950 : row 19500126 = [false, false, false, true, true, true, false, false] := by decide +kernel
/-- The First Amendment added friendly relations, public order and incitement... -/
theorem in_1951 : row 19510618 = [true, true, true, true, true, true, true, false] := by decide +kernel
/-- ...and the Sixteenth, sovereignty and integrity. It has been the same list since. -/
theorem since_1963 {d : Nat} (h : 19631005 ≤ d) : row d = [true, true, true, true, true, true, true, true] := by
  have k : a19.always 19631005 (fun t => decide (grounds.map (limits t).contains = [true, true, true, true, true, true, true, true])) = true := by decide +kernel
  simpa [row] using Article.always_sound k h

/-- What the First Amendment gave in return: the restriction must be *reasonable*. The word was not there before. -/
theorem reasonable_since_1951 : (limits (a19.on 19500126)).contains law!"reasonable restrictions" = false
    ∧ ∀ d : Nat, 19510618 ≤ d → (limits (a19.on d)).contains law!"reasonable restrictions" = true := by
  refine ⟨by decide +kernel, fun d h => ?_⟩
  have k : a19.always 19510618 (fun t => (limits t).contains law!"reasonable restrictions") = true := by decide +kernel
  exact Article.always_sound k h

/-- **The public interest has never been a ground for restricting speech**, on any day since 1950, though it has always been one
for restricting a trade. The Supreme Court rested *Sakal Papers* (1962) on this difference between clauses (2) and (6). -/
theorem public_interest_never {d : Nat} (h : 19500126 ≤ d) :
    (limits (a19.on d)).contains law!"interests of the general public" = false ∧
    (tradeLimits (a19.on d)).contains law!"interests of the general public" = true := by
  have k : a19.always 19500126 (fun t => !(limits t).contains law!"interests of the general public" && (tradeLimits t).contains law!"interests of the general public") = true := by
    decide +kernel
  have := Article.always_sound k h
  simpa using this

/-! ## A right that was there and is not -/

/-- The freedom to hold property, sub-clause (f). -/
def property (d : Day) : Bool := a19.speaks d law!"acquire, hold and dispose of property"

theorem property_until_1979 : property 19790619 = true ∧ ∀ d : Nat, 19790620 ≤ d → property d = false := by
  refine ⟨by decide +kernel, fun d h => ?_⟩
  have k : a19.always 19790620 (fun t => !hears t law!"acquire, hold and dispose of property") = true := by decide +kernel
  have := Article.always_sound k h
  simpa [property, Article.speaks] using this

end Vidhan.Speech
