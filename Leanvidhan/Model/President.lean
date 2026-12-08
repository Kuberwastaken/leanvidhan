import Leanvidhan.Kernel.Search
import Leanvidhan.Const.PartV_50
/-!
# Electing a President: article 55 as a program

Article 55 is the one article that spells out an algorithm, rounding included.
Here it is run on the figures of the 2022 election. The kernel's answers are the
Election Commission's: 5,43,231 votes for the States, 700 for each member of
Parliament, 10,86,431 in all.

Populations are the 1971 census, because article 55 still says so.
Figures: PRS Legislative Research, "How India will elect its next President"
(2022). Totals: Election Commission of India, press note of 9 June 2022.
-/

namespace Vidhan.President

cite multiples_of_a_thousand : a55 at 20220718 says "as many votes as there are multiples of one thousand in the quotient obtained by dividing the population of the State by the total number of the elected members of the Assembly"
cite round_at_five_hundred : a55 at 20220718 says "if, after taking the said multiples of one thousand, the remainder is not less than five hundred, then the vote of each member referred to in sub-clause (a) shall be further increased by one"
cite share_of_parliament : a55 at 20220718 says "by dividing the total number of votes assigned to the members of the Legislative Assemblies of the States under sub-clauses (a) and (b) by the total number of the elected members of both Houses of Parliament, fractions exceeding one-half being counted as one and other fractions being disregarded"
cite census_of_1971 : a55 at 20220718 says "be construed as a reference to the 1971 census"

/-- Article 55(2)(a) and (b). -/
def mlaVote (population members : Nat) : Nat :=
  let q := population / members
  q / 1000 + if q % 1000 ≥ 500 then 1 else 0

/-- Article 55(2)(c): a fraction of exactly one-half is dropped, not rounded up. -/
def mpVote (stateVotes members : Nat) : Nat :=
  stateVotes / members + if 2 * (stateVotes % members) > members then 1 else 0

structure Assembly where
  name : String
  members : Nat
  population : Nat

def Assembly.votes (a : Assembly) : Nat := a.members * mlaVote a.population a.members

def assemblies2022 : List Assembly := [
  ⟨"Andhra Pradesh", 175, 27800586⟩, ⟨"Arunachal Pradesh", 60, 467511⟩, ⟨"Assam", 126, 14625152⟩, ⟨"Bihar", 243, 42126236⟩,
  ⟨"Chhattisgarh", 90, 11637494⟩, ⟨"Goa", 40, 795120⟩, ⟨"Gujarat", 182, 26697475⟩, ⟨"Haryana", 90, 10036808⟩,
  ⟨"Himachal Pradesh", 68, 3460434⟩, ⟨"Jharkhand", 81, 14227133⟩, ⟨"Karnataka", 224, 29299014⟩, ⟨"Kerala", 140, 21347375⟩,
  ⟨"Madhya Pradesh", 230, 30016625⟩, ⟨"Maharashtra", 288, 50412235⟩, ⟨"Manipur", 60, 1072753⟩, ⟨"Meghalaya", 60, 1011699⟩,
  ⟨"Mizoram", 40, 332390⟩, ⟨"Nagaland", 60, 516449⟩, ⟨"Odisha", 147, 21944615⟩, ⟨"Punjab", 117, 13551060⟩,
  ⟨"Rajasthan", 200, 25765806⟩, ⟨"Sikkim", 32, 209843⟩, ⟨"Tamil Nadu", 234, 41199168⟩, ⟨"Telangana", 119, 15702122⟩,
  ⟨"Tripura", 60, 1556342⟩, ⟨"Uttarakhand", 70, 4491239⟩, ⟨"Uttar Pradesh", 403, 83849905⟩, ⟨"West Bengal", 294, 44312011⟩,
  ⟨"Delhi", 70, 4065698⟩, ⟨"Puducherry", 30, 471707⟩]

def statesTotal : Nat := (assemblies2022.map Assembly.votes).foldl (· + ·) 0

/-- 4,033 members of the Assemblies, 5,43,231 votes. -/
theorem states_2022 : (assemblies2022.map (·.members)).foldl (· + ·) 0 = 4033 ∧ statesTotal = 543231 := by decide +kernel

/-- 776 elected members of Parliament, 700 votes each, and a college of 10,86,431. -/
theorem parliament_2022 : mpVote statesTotal 776 = 700 ∧ statesTotal + 776 * 700 = 1086431 := by decide +kernel

/-- A vote in Uttar Pradesh weighs 208; in Sikkim, 7. -/
theorem heaviest_and_lightest : mlaVote 83849905 403 = 208 ∧ mlaVote 209843 32 = 7 := by decide +kernel

/-- **"Parity between the States as a whole and the Union" is not luck.** Whatever the populations, the two halves of the
college never differ by more than half the number of members of Parliament. -/
theorem parity (s m : Nat) (hm : 0 < m) : 2 * (m * mpVote s m) ≤ 2 * s + m ∧ 2 * s ≤ 2 * (m * mpVote s m) + m := by
  have e := Nat.div_add_mod s m
  have l := Nat.mod_lt s hm
  unfold mpVote
  split <;> rw [Nat.mul_add] <;> constructor <;> omega

/-- In 2022 the difference was 31 votes out of more than ten lakh. -/
theorem parity_2022 : statesTotal - 776 * mpVote statesTotal 776 = 31 := by decide +kernel

end Vidhan.President
