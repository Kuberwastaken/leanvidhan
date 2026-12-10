import Leanvidhan.Bills.B132
/-!
# Case: half of one seat

The 132nd Amendment Bill would put this in the Constitution: the next delimitation "shall provide for an increase of fifty per cent. in the
number of seats allocated to each State and Union territory in the House of the People", and in each Assembly.

Mizoram has one seat. The increase must be half a seat. There is no such delimitation.

The words allow no rounding, unlike articles 81 and 330, which say "so far as practicable" and "as nearly as may be". So some body will
have to round, and which way decides seats. The theorems count where, and test the Government's published table against the words.

Seats today and the Government's projection of 816: the table published by the Law Minister on 28 November 2026, as reproduced at
https://delimitation.in/bills/132nd-amendment/. Neither Bill has a table in it.
-/
namespace Vidhan.Cases.FiftyPerCent

cite each_state : B132.a334A at 20270101 says "the delimitation so undertaken shall provide for an increase of fifty per cent. in-\n(a) the number of seats allocated to each State and Union territory in the House of the People"
cite each_assembly : B132.a334A at 20270101 says "(b) the total number of seats in the Legislative Assembly of each State and Union territory"

/-- Elsewhere the Constitution leaves room for whole numbers. Here it does not. -/
theorem no_room_to_round : (B132.a334A.speaks 20270101 law!"as nearly as may be" || B132.a334A.speaks 20270101 law!"so far as practicable") = false
    ∧ a330.speaks 20260501 law!"as nearly as may be" = true ∧ a81.speaks 20260501 law!"so far as practicable" = true := by
  refine ⟨?_, ?_, ?_⟩ <;> decide +kernel

/-- `new` is `old` increased by fifty per cent. -/
def Half (old new : Nat) : Prop := 2 * new = 3 * old

instance (a b : Nat) : Decidable (Half a b) := inferInstanceAs (Decidable (_ = _))

/-- **An odd number of seats cannot rise by half.** -/
theorem odd_is_impossible {s : Nat} (h : s % 2 = 1) : ¬ ∃ n, Half s n := by
  rintro ⟨n, hn⟩; unfold Half at hn; omega

theorem even_is_exact {s : Nat} (h : s % 2 = 0) : ∃ n, Half s n := ⟨s + s / 2, by unfold Half; omega⟩

structure Place where
  name : String
  /-- a State, rather than a Union territory -/
  state : Bool
  now : Nat
  /-- the Government's table -/
  projected : Nat
  deriving Repr

def places : List Place := [
  ⟨"Uttar Pradesh", true, 80, 120⟩, ⟨"Maharashtra", true, 48, 72⟩, ⟨"West Bengal", true, 42, 63⟩, ⟨"Bihar", true, 40, 60⟩, ⟨"Tamil Nadu", true, 39, 59⟩,
  ⟨"Madhya Pradesh", true, 29, 43⟩, ⟨"Karnataka", true, 28, 42⟩, ⟨"Gujarat", true, 26, 39⟩, ⟨"Andhra Pradesh", true, 25, 38⟩, ⟨"Rajasthan", true, 25, 38⟩,
  ⟨"Odisha", true, 21, 31⟩, ⟨"Kerala", true, 20, 30⟩, ⟨"Telangana", true, 17, 26⟩, ⟨"Assam", true, 14, 21⟩, ⟨"Jharkhand", true, 14, 21⟩, ⟨"Punjab", true, 13, 20⟩,
  ⟨"Chhattisgarh", true, 11, 16⟩, ⟨"Haryana", true, 10, 15⟩, ⟨"Delhi", false, 7, 11⟩, ⟨"Uttarakhand", true, 5, 8⟩, ⟨"Jammu and Kashmir", false, 5, 7⟩,
  ⟨"Himachal Pradesh", true, 4, 6⟩, ⟨"Arunachal Pradesh", true, 2, 3⟩, ⟨"Goa", true, 2, 3⟩, ⟨"Manipur", true, 2, 3⟩, ⟨"Meghalaya", true, 2, 3⟩, ⟨"Tripura", true, 2, 3⟩,
  ⟨"Chandigarh", false, 1, 2⟩, ⟨"Dadra and Nagar Haveli and Daman and Diu", false, 2, 2⟩, ⟨"Mizoram", true, 1, 2⟩, ⟨"Nagaland", true, 1, 2⟩, ⟨"Puducherry", false, 1, 2⟩,
  ⟨"Sikkim", true, 1, 2⟩, ⟨"Andaman and Nicobar Islands", false, 1, 1⟩, ⟨"Ladakh", false, 1, 1⟩, ⟨"Lakshadweep", false, 1, 1⟩]

def total (f : Place → Nat) (ps : List Place) : Nat := (ps.map f).foldl (· + ·) 0

/-- The table adds up: 36 places, 543 seats, 816 projected. -/
theorem the_table : places.length = 36 ∧ total (·.now) places = 543 ∧ total (·.projected) places = 816 := by decide +kernel

/-- **In 19 of the 36, no whole number of seats obeys the words.** -/
theorem count_impossible : (places.filter (fun p => p.now % 2 = 1)).length = 19 := by decide +kernel

/-- So no allocation at all satisfies the proviso: one State is enough, and there are nineteen. -/
theorem no_lawful_allocation : ¬ ∃ f : Place → Nat, ∀ p ∈ places, Half p.now (f p) := by
  rintro ⟨f, h⟩
  exact odd_is_impossible (s := 1) rfl ⟨_, h ⟨"Mizoram", true, 1, 2⟩ (by simp [places])⟩

/-- The Government's own table gives exactly half in 16 places and something else in 20: the 19, and one where half was possible. -/
theorem projection_vs_words : (places.filter (fun p => decide (Half p.now p.projected))).length = 16
    ∧ (places.filter (fun p => p.now % 2 = 0 && !decide (Half p.now p.projected))).map (·.name) = ["Dadra and Nagar Haveli and Daman and Diu"] := by decide +kernel

/-- Rounding the halves is worth up to nineteen seats: anything from 805 to 824 is as faithful as 816. -/
theorem room_for_choice : total (fun p => p.now + p.now / 2) places = 805 ∧ total (fun p => p.now + (p.now + 1) / 2) places = 824 := by decide +kernel

/-- Where the table rounds down although half a seat was left over, and where it gives nothing. -/
theorem rounded_down : (places.filter (fun p => p.now % 2 = 1 && p.projected == p.now + p.now / 2)).map (·.name) =
    ["Madhya Pradesh", "Odisha", "Chhattisgarh", "Jammu and Kashmir", "Andaman and Nicobar Islands", "Ladakh", "Lakshadweep"] := by decide +kernel

/-- The ceilings in article 81 are not the problem: even rounding every State up stays under 815, and every Union territory under 35. -/
theorem ceilings_hold : total (fun p => p.now + (p.now + 1) / 2) (places.filter (·.state)) ≤ 815
    ∧ total (fun p => p.now + (p.now + 1) / 2) (places.filter (!·.state)) ≤ 35 := by decide +kernel

/-! ## The Assemblies, and the Act that goes with the amendment

The Delimitation (Second) Bill, 2026 (No. 159) says in section 8 that an Assembly "shall be an integral multiple of the number of seats in the
House of the People allocated to that State", and in section 10, "notwithstanding anything contained in this Act", that both rise by half.
Take the Government's Lok Sabha figures and let each Assembly be rounded either way. -/

structure Pair where
  name : String
  /-- Lok Sabha seats projected -/
  ls : Nat
  /-- Assembly seats today -/
  assembly : Nat

def pairs : List Pair := [
  ⟨"Andhra Pradesh", 38, 175⟩, ⟨"Arunachal Pradesh", 3, 60⟩, ⟨"Assam", 21, 126⟩, ⟨"Bihar", 60, 243⟩, ⟨"Chhattisgarh", 16, 90⟩, ⟨"Goa", 3, 40⟩, ⟨"Gujarat", 39, 182⟩,
  ⟨"Haryana", 15, 90⟩, ⟨"Himachal Pradesh", 6, 68⟩, ⟨"Jharkhand", 21, 81⟩, ⟨"Karnataka", 42, 224⟩, ⟨"Kerala", 30, 140⟩, ⟨"Madhya Pradesh", 43, 230⟩,
  ⟨"Maharashtra", 72, 288⟩, ⟨"Manipur", 3, 60⟩, ⟨"Meghalaya", 3, 60⟩, ⟨"Mizoram", 2, 40⟩, ⟨"Nagaland", 2, 60⟩, ⟨"Odisha", 31, 147⟩, ⟨"Punjab", 20, 117⟩,
  ⟨"Rajasthan", 38, 200⟩, ⟨"Sikkim", 2, 32⟩, ⟨"Tamil Nadu", 59, 234⟩, ⟨"Telangana", 26, 119⟩, ⟨"Tripura", 3, 60⟩, ⟨"Uttar Pradesh", 120, 403⟩,
  ⟨"Uttarakhand", 8, 70⟩, ⟨"West Bengal", 63, 294⟩]

/-- Some rounding of "half as many again" is a whole multiple of the Lok Sabha seats. -/
def bothRules (p : Pair) : Bool := (p.assembly + p.assembly / 2) % p.ls == 0 || (p.assembly + (p.assembly + 1) / 2) % p.ls == 0

/-- On the Government's Lok Sabha figures, in 12 of the 28 States no rounding of the Assembly obeys both sections. -/
theorem twelve_states_cannot : (pairs.filter (fun p => !bothRules p)).map (·.name) =
    ["Andhra Pradesh", "Bihar", "Chhattisgarh", "Jharkhand", "Madhya Pradesh", "Odisha", "Punjab", "Rajasthan", "Tamil Nadu", "Telangana", "Uttar Pradesh", "Uttarakhand"] := by decide +kernel

/-- Half as many again, rounded down and rounded up. -/
def eitherWay (s : Nat) : List Nat := [s + s / 2, s + (s + 1) / 2]

/-- Some rounding of the Lok Sabha seats and some rounding of the Assembly obey both sections. -/
def anyRounding (p : Pair) : Bool :=
  match places.find? (·.name == p.name) with
  | some q => (eitherWay p.assembly).any fun a => (eitherWay q.now).any fun l => a % l == 0
  | none => false

/-- **In 11 of the 28 States the two sections cannot both be obeyed, however both halves are rounded.** Section 10 says it prevails.
Uttarakhand is the one the Government's table loses: 7 Lok Sabha seats rather than 8 allow 105 in the Assembly, 15 times 7. -/
theorem eleven_states_cannot : (pairs.filter (fun p => !anyRounding p)).map (·.name) =
    ["Andhra Pradesh", "Bihar", "Chhattisgarh", "Jharkhand", "Madhya Pradesh", "Odisha", "Punjab", "Rajasthan", "Tamil Nadu", "Telangana", "Uttar Pradesh"] := by decide +kernel

/-- The Government's figures are one of the roundings: each is half as many again as today, one way or the other. -/
theorem table_is_a_rounding : pairs.all (fun p => match places.find? (·.name == p.name) with | some q => (eitherWay q.now).contains p.ls | none => false) = true := by decide +kernel

/-! ## The votes -/

/-- Article 368(2), as in `Amendment.carries`. -/
def carries (total voting ayes : Nat) : Bool := decide (total < 2 * ayes) && decide (2 * voting ≤ 3 * ayes)

/-- 17 April 2026: the 131st, 298 to 230 in a House of 543. A majority of the House, and not two-thirds of those voting. It needed 352. -/
theorem april : carries 543 528 298 = false ∧ 543 < 2 * 298 ∧ carries 543 528 352 = true ∧ carries 543 528 351 = false := by decide

/-- 1 December 2026: the 132nd, 363 to 166. Ten votes to spare. -/
theorem december_lok_sabha : carries 543 529 363 = true ∧ carries 543 529 353 = true ∧ carries 543 529 352 = false := by decide

/-- 3 December 2026: 177 to 65 in the Rajya Sabha, as reported. -/
theorem december_rajya_sabha : carries 245 242 177 = true ∧ carries 245 242 161 = false := by decide

end Vidhan.Cases.FiftyPerCent
