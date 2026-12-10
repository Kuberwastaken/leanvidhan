import Leanvidhan.Lang.Statute
/-!
# Case: the raise that costs you money

Under the default regime for tax year 2026-27, a resident individual with a total income of ₹12,00,000 pays no income tax. Just above that
line, *marginal relief* is meant to see that nobody loses by earning more: the tax may not exceed the amount by which income passes the line.

Then the Health and Education Cess adds four per cent, to the tax after relief. So of each extra ₹100, ₹104 is payable. The relief that should
make a raise harmless leaves you ₹4 worse off, on every ₹100, all the way to ₹12,70,588. The same happens above ₹50 lakh, ₹1 crore and ₹2 crore,
where the same relief is given against surcharge.

This is no oversight. The Government's memorandum says in terms that no marginal relief is available on the cess. The theorems say exactly
whom it reaches: before rounding, 13,21,528 whole-rupee incomes at which one more rupee makes you poorer, and no others. After the
rounding the Act requires, each further ₹1,000 above ₹12 lakh costs ₹1,040, and every income from ₹12,00,125 to ₹12,73,929 keeps less
than ₹12,00,000 does.

Scope: a resident individual taxed only under the table in section 202(1), so no capital gains or other special-rate income. Income is *total
income*, after deductions. Section 516 rounds the income and then the tax to the nearest ten rupees; the theorems up to the last section
are exact for the formula before that rounding, and the last section applies it.
Money is counted in millionths of a rupee, so that every percentage of a percentage is a whole number.
-/
namespace Vidhan.Cases.TheRaise

/-! ## The law -/

statute ita156 "Income-tax Act, 2025, s. 156(2) and (3)" at 20260401
  source "https://egazette.gov.in/WriteReadData/2025/265620.pdf" page 186 sha "7acfb16fd7f3db8b4f85fc532b6d6924478ef86fa2e5b7683d282f8825f8017c"
  text "(2) Where the total income of a resident individual assessee for any tax year is chargeable to tax under section 202(1), then from income-tax (computed before allowing the deduction under this section) following deductions shall be allowed, if- (a) the income does not exceed twelve lakh rupees, 100% of the income-tax payable or Rs. 60000, whichever is less; (b) the total income exceeds twelve lakh rupees and the income-tax payable on such total income exceeds the amount by which the total income is in excess of twelve lakh rupees, an amount equal to the amount by which the income-tax payable on such total income is in excess of the amount by which the total income exceeds twelve lakh rupees. (3) The deduction under sub-section (2), shall not exceed income-tax payable as per the rates provided in section 202(1)."

statute fa2026_3_5 "Finance Act, 2026, s. 3(5)" at 20260401
  source "https://egazette.gov.in/WriteReadData/2026/271439.pdf" page 15 sha "f01136356e61b2534328153941a68f13afd06fe8587d347757c89101d9cc564f"
  text "the total amount payable as income-tax and surcharge thereon shall not exceed the amount determined as per the following formula:- Tn = Rn + Sn"

statute fa2026_3_15 "Finance Act, 2026, s. 3(15)" at 20260401
  source "https://egazette.gov.in/WriteReadData/2026/271439.pdf" page 29 sha "f01136356e61b2534328153941a68f13afd06fe8587d347757c89101d9cc564f"
  text "shall be further increased by an additional surcharge, for the purposes of the Union, to be called the \"Health and Education Cess on income-tax\", calculated at the rate of 4% of such income-tax and surcharge"

statute memo2026 "Memorandum explaining the provisions in the Finance Bill, 2026" at 20260201
  source "https://www.indiabudget.gov.in/doc/memo.pdf" page 13 sha "78f81425565e23b16424b113d6a91e13292d912a8d55b75c5387f195159f3416"
  text "No marginal relief shall be available in respect of such cess."

cite relief_at_twelve_lakh : ita156 at 20260401 says "an amount equal to the amount by which the income-tax payable on such total income is in excess of the amount by which the total income exceeds twelve lakh rupees"
cite cess_on_what_is_left : fa2026_3_15 at 20260401 says "calculated at the rate of 4% of such income-tax and surcharge"
cite and_they_meant_it : memo2026 at 20260401 says "No marginal relief shall be available in respect of such cess."

/-! ## The computation, step by step -/

/-- Section 202(1): nothing to 4 lakh, then 5, 10, 15, 20, 25 per cent on each further 4 lakh, and 30 per cent above 24 lakh. In hundredths of a rupee. -/
def slab (y : Nat) : Nat :=
  5 * (min y 800000 - 400000) + 10 * (min y 1200000 - 800000) + 15 * (min y 1600000 - 1200000) + 20 * (min y 2000000 - 1600000)
    + 25 * (min y 2400000 - 2000000) + 30 * (y - 2400000)

/-- Section 156(2): nothing up to 12 lakh, and above it no more than the excess. Hundredths. -/
def afterRebate (y : Nat) : Nat := if y ≤ 1200000 then 0 else min (slab y) (100 * (y - 1200000))

/-- Finance Act, 2026, s. 3(4): surcharge of 10, 15 and 25 per cent above 50 lakh, 1 crore and 2 crore; s. 3(5): tax and surcharge together may not pass the
amount due at the line plus the excess over it. Ten-thousandths. The amounts due at the three lines are ₹10,80,000, ₹28,38,000 and ₹64,17,000: see `at_the_lines`. -/
def withSurcharge (y : Nat) : Nat :=
  if y ≤ 5000000 then 100 * afterRebate y
  else if y ≤ 10000000 then min (110 * afterRebate y) (10800000000 + 10000 * (y - 5000000))
  else if y ≤ 20000000 then min (115 * afterRebate y) (28380000000 + 10000 * (y - 10000000))
  else min (125 * afterRebate y) (64170000000 + 10000 * (y - 20000000))

/-- Section 3(15): four per cent on top. Millionths of a rupee. -/
def payable (y : Nat) : Nat := 104 * withSurcharge y

/-- What is left, in millionths of a rupee. -/
def kept (y : Nat) : Nat := 1000000 * y - payable y

theorem at_the_lines : withSurcharge 5000000 = 10800000000 ∧ withSurcharge 10000000 = 28380000000 ∧ withSurcharge 20000000 = 64170000000 := by decide +kernel

/-! The table in pieces, so that each later step is small. -/

theorem slab_mid {y : Nat} (h1 : 1200000 ≤ y) (h2 : y ≤ 1600000) : slab y = 6000000 + 15 * (y - 1200000) := by unfold slab; omega

theorem slab_top {y : Nat} (h : 2400000 ≤ y) : slab y = 30000000 + 30 * (y - 2400000) := by unfold slab; omega

/-- The table is a straight line on each 4 lakh, and no line is steeper than 30 per cent. -/
theorem slab_step (y : Nat) : slab y ≤ slab (y + 1) ∧ slab (y + 1) ≤ slab y + 30 := by
  have flat : ∀ _n a b : Nat, min y b - a ≤ min (y + 1) b - a ∧ (min (y + 1) b - a ≤ min y b - a + 1) ∧ (b ≤ y → min (y + 1) b - a = min y b - a) ∧ (y < a → min (y + 1) b - a = min y b - a) := by
    intro _ a b; omega
  unfold slab
  by_cases h1 : y < 800000
  · simp only [(flat 0 800000 1200000).2.2.2 h1, (flat 0 1200000 1600000).2.2.2 (by omega), (flat 0 1600000 2000000).2.2.2 (by omega), (flat 0 2000000 2400000).2.2.2 (by omega)]
    have := flat 0 400000 800000; omega
  by_cases h2 : y < 1200000
  · simp only [(flat 0 400000 800000).2.2.1 (by omega), (flat 0 1200000 1600000).2.2.2 h2, (flat 0 1600000 2000000).2.2.2 (by omega), (flat 0 2000000 2400000).2.2.2 (by omega)]
    have := flat 0 800000 1200000; omega
  by_cases h3 : y < 1600000
  · simp only [(flat 0 400000 800000).2.2.1 (by omega), (flat 0 800000 1200000).2.2.1 (by omega), (flat 0 1600000 2000000).2.2.2 h3, (flat 0 2000000 2400000).2.2.2 (by omega)]
    have := flat 0 1200000 1600000; omega
  by_cases h4 : y < 2000000
  · simp only [(flat 0 400000 800000).2.2.1 (by omega), (flat 0 800000 1200000).2.2.1 (by omega), (flat 0 1200000 1600000).2.2.1 (by omega), (flat 0 2000000 2400000).2.2.2 h4]
    have := flat 0 1600000 2000000; omega
  by_cases h5 : y < 2400000
  · simp only [(flat 0 400000 800000).2.2.1 (by omega), (flat 0 800000 1200000).2.2.1 (by omega), (flat 0 1200000 1600000).2.2.1 (by omega), (flat 0 1600000 2000000).2.2.1 (by omega)]
    have := flat 0 2000000 2400000; omega
  · simp only [(flat 0 400000 800000).2.2.1 (by omega), (flat 0 800000 1200000).2.2.1 (by omega), (flat 0 1200000 1600000).2.2.1 (by omega), (flat 0 1600000 2000000).2.2.1 (by omega), (flat 0 2000000 2400000).2.2.1 (by omega)]
    omega

/-- From ₹12,70,589 the relief has run out and the table applies in full. -/
theorem relief_over {y : Nat} (h : 1270589 ≤ y) : afterRebate y = slab y := by
  have : slab y ≤ 100 * (y - 1200000) := by unfold slab; omega
  unfold afterRebate
  rw [ite_eq_right (by omega), Nat.min_eq_left this]

/-- Up to there the tax is the excess itself. -/
theorem relief_on {y : Nat} (h1 : 1200000 ≤ y) (h2 : y ≤ 1270588) : afterRebate y = 100 * (y - 1200000) := by
  unfold afterRebate
  split
  · omega
  · rw [slab_mid h1 (by omega)]; omega

theorem relief_below {y : Nat} (h : y ≤ 1200000) : afterRebate y = 0 := by unfold afterRebate; rw [ite_eq_left h]

/-- Above 24 lakh the bill before cess, in one line for each stretch. -/
theorem sur0 {y : Nat} (h : y ≤ 5000000) : withSurcharge y = 100 * afterRebate y := by unfold withSurcharge; rw [ite_eq_left h]

theorem sur1 {y : Nat} (h1 : 5000000 ≤ y) (h2 : y ≤ 10000000) :
    withSurcharge y = min (110 * (30000000 + 30 * (y - 2400000))) (10800000000 + 10000 * (y - 5000000)) := by
  unfold withSurcharge
  rw [relief_over (by omega), slab_top (by omega)]
  split
  · omega
  · rfl

theorem sur2 {y : Nat} (h1 : 10000000 ≤ y) (h2 : y ≤ 20000000) :
    withSurcharge y = min (115 * (30000000 + 30 * (y - 2400000))) (28380000000 + 10000 * (y - 10000000)) := by
  unfold withSurcharge
  rw [relief_over (by omega), slab_top (by omega), ite_eq_right (by omega)]
  split
  · omega
  · rfl

theorem sur3 {y : Nat} (h1 : 20000000 ≤ y) :
    withSurcharge y = min (125 * (30000000 + 30 * (y - 2400000))) (64170000000 + 10000 * (y - 20000000)) := by
  unfold withSurcharge
  rw [relief_over (by omega), slab_top (by omega), ite_eq_right (by omega), ite_eq_right (by omega)]
  split
  · omega
  · rfl

/-- Never more tax than income, so `kept` is a true subtraction. -/
theorem payable_le (y : Nat) : payable y ≤ 1000000 * y := by
  unfold payable
  by_cases a : y ≤ 5000000
  · rw [sur0 a]
    by_cases b : y ≤ 1200000
    · rw [relief_below b]; omega
    · by_cases c : y ≤ 1270588
      · rw [relief_on (by omega) c]; omega
      · rw [relief_over (by omega)]
        have : slab y ≤ 30 * y := by unfold slab; omega
        omega
  by_cases b : y ≤ 10000000
  · rw [sur1 (by omega) b]; omega
  by_cases c : y ≤ 20000000
  · rw [sur2 (by omega) c]; omega
  · rw [sur3 (by omega)]; omega

/-! ## Who loses by earning more -/

/-- The four stretches of income, each starting at a line. -/
def Band (y : Nat) : Prop :=
  (1200000 ≤ y ∧ y < 1270588) ∨ (5000000 ≤ y ∧ y < 5161194) ∨ (10000000 ≤ y ∧ y < 10196946) ∨ (20000000 ≤ y ∧ y < 20892800)

instance (y : Nat) : Decidable (Band y) := inferInstanceAs (Decidable (_ ∨ _ ∨ _ ∨ _))

/-- **In these stretches each further rupee of income costs ₹1.04 in tax**: you keep four paise less than before. -/
theorem four_paise_poorer {y : Nat} (h : Band y) : kept (y + 1) + 40000 = kept y := by
  have l0 := payable_le y
  have l1 := payable_le (y + 1)
  unfold kept
  suffices e : payable (y + 1) = payable y + 1040000 by omega
  clear l0 l1
  unfold payable
  unfold Band at h
  rcases h with h | h | h | h
  · rw [sur0 (by omega), sur0 (by omega), relief_on (by omega) (by omega), relief_on (by omega) (by omega)]; omega
  · rw [sur1 (by omega) (by omega), sur1 (by omega) (by omega)]; omega
  · rw [sur2 (by omega) (by omega), sur2 (by omega) (by omega)]; omega
  · rw [sur3 (by omega), sur3 (by omega)]; omega

/-- **And nowhere else.** Outside them, one more rupee never leaves you with less. -/
theorem nowhere_else {y : Nat} (h : ¬ Band y) : kept y ≤ kept (y + 1) := by
  have l0 := payable_le y
  have l1 := payable_le (y + 1)
  unfold kept
  suffices e : payable (y + 1) ≤ payable y + 1000000 by omega
  clear l0 l1
  unfold payable
  unfold Band at h
  by_cases a : y < 1200000
  · rw [sur0 (by omega), sur0 (by omega), relief_below (by omega), relief_below (by omega)]; omega
  by_cases b : y = 1270588
  · subst b; decide +kernel
  by_cases c : y < 5000000
  · rw [sur0 (by omega), sur0 (by omega), relief_over (by omega), relief_over (by omega)]
    have := slab_step y; omega
  by_cases d : y < 10000000
  · rw [sur1 (by omega) (by omega), sur1 (by omega) (by omega)]; omega
  by_cases e : y < 20000000
  · rw [sur2 (by omega) (by omega), sur2 (by omega) (by omega)]; omega
  · rw [sur3 (by omega), sur3 (by omega)]; omega

/-- How many whole-rupee incomes that is: 70,588 and 1,61,194 and 1,96,946 and 8,92,800. -/
theorem how_many : (1270588 - 1200000) + (5161194 - 5000000) + (10196946 - 10000000) + (20892800 - 20000000) = 1321528 := by decide

/-- **If your total income is between ₹12,00,001 and ₹12,73,933, you would keep more by earning exactly ₹12,00,000.** -/
theorem better_to_stop_at_twelve_lakh {y : Nat} (h1 : 1200000 < y) (h2 : y ≤ 1273933) : kept y < kept 1200000 := by
  have e : kept 1200000 = 1200000000000 := by decide +kernel
  rw [e]
  unfold kept payable
  rw [sur0 (by omega)]
  by_cases c : y ≤ 1270588
  · rw [relief_on (by omega) c]; omega
  · rw [relief_over (by omega), slab_mid (by omega) (by omega)]; omega

/-- From ₹12,73,934 the raise is worth having. -/
theorem worth_it_from {y : Nat} (h1 : 1273934 ≤ y) (h2 : y ≤ 1600000) : kept 1200000 < kept y := by
  have e : kept 1200000 = 1200000000000 := by decide +kernel
  rw [e]
  unfold kept payable
  rw [sur0 (by omega), relief_over (by omega), slab_mid (by omega) h2]; omega

/-- The worst of it at 12 lakh: earn ₹70,588 more and keep ₹2,823.52 less. At 2 crore: earn ₹8,92,800 more and keep ₹35,712 less. -/
theorem worst : kept 1200000 - kept 1270588 = 2823520000 ∧ kept 20000000 - kept 20892800 = 35712000000 := by decide +kernel

/-! ## With the rounding of section 516

Section 516 rounds the total income, and then the tax, to the nearest ten rupees, dropping paise first: a last figure of five or more
goes up, less than five goes down. So ₹12,00,001 is taxed as ₹12,00,000 and owes nothing, and income moves in steps of ten rupees.
The theorems above are exact for the formula before rounding. These are what a taxpayer actually pays. -/

/-- To the nearest ten rupees, five going up. -/
def round10 (n : Nat) : Nat := if 5 ≤ n % 10 then n - n % 10 + 10 else n - n % 10

/-- The tax actually due, in rupees: total income rounded, tax computed, paise dropped, tax rounded. -/
def due (y : Nat) : Nat := round10 (payable (round10 y) / 1000000)

/-- What is left, in rupees. -/
def keptRounded (y : Nat) : Nat := y - due y

/-- **Each further ₹1,000 above ₹12 lakh costs ₹1,040 in tax**, exactly, all the way to ₹12,70,000. -/
theorem thousand_costs_1040 : (List.range 70).all (fun k => due (1200000 + 1000 * (k + 1)) == 1040 * (k + 1)) = true := by decide +kernel

/-- **Every income from ₹12,00,125 to ₹12,73,929 keeps less than ₹12,00,000 does.** -/
theorem worse_off_rounded : (List.range 73805).all (fun i => keptRounded (1200125 + i) < 1200000) = true := by decide +kernel

/-- Just above the line the rounding is coarse: up to ₹12,00,004 the income is taxed as ₹12,00,000, and below ₹12,00,125 some incomes keep
up to ₹4 more than the line. -/
theorem near_the_line : keptRounded 1200004 = 1200004 ∧ (List.range 125).all (fun i => keptRounded (1200000 + i) ≤ 1200004) = true := by decide +kernel

/-- From ₹12,00,005 to ₹12,73,929, 73,865 whole-rupee incomes keep less than the line. -/
theorem how_many_rounded : ((List.range 73925).filter (fun i => keptRounded (1200005 + i) < 1200000)).length = 73865 := by decide +kernel

/-- And at ₹12,73,930 the raise has paid for itself. -/
theorem even_rounded : keptRounded 1273929 < 1200000 ∧ keptRounded 1273930 = 1200000 := by decide +kernel

/-! ## The repair

Take the cess first, then give the relief: cap the whole bill, cess included, at the amount due at the line plus the excess. -/

def payableRepaired (y : Nat) : Nat := if y ≤ 1200000 then 0 else min (104 * 100 * slab y) (1000000 * (y - 1200000))

/-- Up to 50 lakh, with that one change, earning more never leaves anyone with less. -/
theorem repaired {y : Nat} (h : y < 5000000) : payableRepaired (y + 1) ≤ payableRepaired y + 1000000 := by
  have := slab_step y
  unfold payableRepaired
  generalize slab y = a at *
  generalize slab (y + 1) = b at *
  split <;> split <;> omega

end Vidhan.Cases.TheRaise
