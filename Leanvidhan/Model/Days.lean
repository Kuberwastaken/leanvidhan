import Leanvidhan.Model.Emergency
import Leanvidhan.Model.Restored
import Leanvidhan.Model.Speech
/-!
# A whole timeline, checked at once

A question put to an article on every day since 1950 gives a ribbon: yes from
one day, no from another. The answer can only change on the day of an amendment,
so a ribbon is settled by one look at each version of the text.

`follows a s ends P` is that look: starting at `s`, the answer to `P` turns on at
the first day in `ends`, off at the second, and so on. `follows_sound` says the
ribbon is then right on every day.

These are the bars of the chart at leanvidhan.kuber.studio/cases/what-the-days-allowed.
-/

namespace Vidhan

/-- On or off on day `d`, if it switches on each day in `ends`. -/
def lit (ends : List Day) (d : Day) : Bool := ends.foldr (fun p b => xor (Nat.ble p d) b) false

def Article.follows (a : Article) (s : Day) (ends : List Day) (P : Option Text → Bool) : Bool :=
  (P (a.on s) == lit ends s) && a.edits.all (fun e => Nat.blt e.day s || (P (a.on e.day) == lit ends e.day))
    && ends.all (fun p => Nat.ble p s || a.edits.any (fun e => Nat.beq e.day p))

theorem lit_congr {x d : Nat} : ∀ {ends : List Day}, (∀ p ∈ ends, (p ≤ d ↔ p ≤ x)) → lit ends d = lit ends x
  | [], _ => rfl
  | p :: ps, h => by
    have ih := lit_congr (ends := ps) (fun q hq => h q (List.mem_cons_of_mem _ hq))
    have hp : Nat.ble p d = Nat.ble p x := by
      rw [Bool.eq_iff_iff, Nat.ble_eq, Nat.ble_eq]
      exact h p (by simp)
    simp only [lit, List.foldr_cons] at ih ⊢
    rw [ih, hp]

theorem Article.follows_sound {a : Article} {s d : Nat} {ends : List Day} {P : Option Text → Bool}
    (h : a.follows s ends P = true) (hd : s ≤ d) : P (a.on d) = lit ends d := by
  unfold follows at h
  rw [Bool.and_eq_true, Bool.and_eq_true] at h
  obtain ⟨⟨h0, he⟩, hp⟩ := h
  obtain ⟨x, hx, h1, h2, h3⟩ := last_edit_before d a.edits s hd
  have e : a.on d = a.on x := by
    have : a.upTo d = a.upTo x := by
      unfold upTo
      apply List.filter_congr
      intro f hf
      rw [Bool.eq_iff_iff]
      exact ⟨fun k => Nat.ble_eq_true_of_le (h3 f hf (Nat.le_of_ble_eq_true k)), fun k => Nat.ble_eq_true_of_le (Nat.le_trans (Nat.le_of_ble_eq_true k) h2)⟩
    unfold on; rw [this]
  have l : lit ends d = lit ends x := by
    apply lit_congr
    intro p hm
    refine ⟨fun k => ?_, fun k => Nat.le_trans k h2⟩
    have := List.all_eq_true.mp hp p hm
    rw [Bool.or_eq_true] at this
    rcases this with c | c
    · exact Nat.le_trans (Nat.le_of_ble_eq_true c) h1
    · obtain ⟨f, hf, r⟩ := List.any_eq_true.mp c
      have r' : f.day = p := Nat.eq_of_beq_eq_true r
      exact r' ▸ h3 f hf (r' ▸ k)
  rw [e, l]
  rcases hx with r | ⟨f, hf, r⟩
  · rw [r]; exact eq_of_beq h0
  · have := List.all_eq_true.mp he f hf
    rw [Bool.or_eq_true] at this
    rcases this with k | k
    · have k' : f.day < s := Nat.le_of_ble_eq_true k
      exact absurd (r ▸ h1) (Nat.not_le_of_lt k')
    · rw [r]; exact eq_of_beq k

namespace Days

variable {d : Nat}

/-- "Internal disturbance" was a ground in article 352 from the first day to 19 June 1979. (For Punjab it came back: see below.) -/
theorem internal_disturbance (h : 19500126 ≤ d) : a352.speaks d law!"internal disturbance" = lit [19500126, 19790620] d :=
  Article.follows_sound (P := fun t => hears t law!"internal disturbance") (by decide +kernel) h

/-- The right to hold property was among the freedoms of article 19 on the same days. -/
theorem property (h : 19500126 ≤ d) : a19.speaks d law!"acquire, hold and dispose of property" = lit [19500126, 19790620] d :=
  Article.follows_sound (P := fun t => hears t law!"acquire, hold and dispose of property") (by decide +kernel) h

/-- The President need only consult the Election Commission, and was not bound by it, from 3 January 1977 to 19 June 1979. -/
theorem only_consult (h : 19500126 ≤ d) : a103.speaks d law!"the President shall consult the Election Commission" = lit [19770103, 19790620] d :=
  Article.follows_sound (P := fun t => hears t law!"the President shall consult the Election Commission") (by decide +kernel) h

/-- A restriction on speech has had to be reasonable since 18 June 1951, and not before. -/
theorem reasonable (h : 19500126 ≤ d) : (Speech.limits (a19.on d)).contains law!"reasonable restrictions" = lit [19510618] d :=
  Article.follows_sound (P := fun t => (Speech.limits t).contains law!"reasonable restrictions") (by decide +kernel) h

/-- "The sovereignty and integrity of India" has been a ground for restricting speech since 5 October 1963, and not before. -/
theorem sovereignty (h : 19500126 ≤ d) : (Speech.limits (a19.on d)).contains law!"sovereignty and integrity of India" = lit [19631005] d :=
  Article.follows_sound (P := fun t => (Speech.limits t).contains law!"sovereignty and integrity of India") (by decide +kernel) h

/-- Article 359 has spared articles 20 and 21 since 20 June 1979, and not before. -/
theorem life_spared (h : 19500126 ≤ d) : a359.speaks d law!"(except articles 20 and 21)" = lit [19790620] d :=
  Article.follows_sound (P := fun t => hears t law!"(except articles 20 and 21)") (by decide +kernel) h

/-- Five years of President's rule in Punjab has been allowed by the words of article 356 since 12 March 1991, and not before. -/
theorem punjab (h : 19500126 ≤ d) : a356.speaks d law!"shall be construed as a reference to five years" = lit [19910312] d :=
  Article.follows_sound (P := fun t => hears t law!"shall be construed as a reference to five years") (by decide +kernel) h

/-! ### The exception

Article 359 has not changed since 1979, so nothing in it shows this. The 59th Amendment put the change in an article of its own, 359A,
which said how Part XVIII was to be read in Punjab. The 63rd took it out again. It was found by asking every article, and not only
article 352, for the words "internal disturbance". -/

/-- Article 359A: in Punjab, read "article 20" where article 359 says "articles 20 and 21". -/
def onlyArticle20 : Text := law!"(c) in article 359, for the words and figures \"articles 20 and 21\", at both the places where they occur, the word and figures \"article 20\" shall be substituted"

theorem punjab_window (h : 19500126 ≤ d) : a359A.speaks d onlyArticle20 = lit [19880330, 19900106] d :=
  Article.follows_sound (P := fun t => hears t onlyArticle20) (by decide +kernel) h

theorem courts_can_be_shut (h : 19500126 ≤ d) : Emergency.courtsCanBeShut d = lit [19500126] d :=
  Article.follows_sound (a := a359) (P := fun t => hears t law!"the President may by order declare that the right to move any court for the enforcement of such of the rights conferred by Part III") (by decide +kernel) h

/-- What a ribbon with two ends says, in plain terms. -/
theorem lit_two {p q : Nat} (h : p ≤ q) : lit [p, q] d = true ↔ p ≤ d ∧ d < q := by
  have e : lit [p, q] d = xor (Nat.ble p d) (xor (Nat.ble q d) false) := rfl
  rw [e]
  cases h1 : Nat.ble p d <;> cases h2 : Nat.ble q d <;>
    simp only [← Bool.not_eq_true, Nat.ble_eq] at h1 h2 <;> simp <;> omega

/-- And with one. -/
theorem lit_one {p : Nat} : lit [p] d = true ↔ p ≤ d := by simp [lit]

/-- On day `d` the text let the President shut the courts of Punjab to a claim for life and liberty. -/
def lifeSuspendableInPunjab (d : Day) : Bool := Emergency.lifeSuspendable d || (Emergency.courtsCanBeShut d && a359A.speaks d onlyArticle20)

/-- **In Punjab the right to life could be suspended until 19 June 1979, and again from 30 March 1988 to 5 January 1990.** -/
theorem life_in_punjab (h : 19500126 ≤ d) :
    lifeSuspendableInPunjab d = true ↔ d < 19790620 ∨ (19880330 ≤ d ∧ d < 19900106) := by
  have c : Emergency.courtsCanBeShut d = true := (courts_can_be_shut h).trans (lit_one.mpr h)
  rw [lifeSuspendableInPunjab, c, Bool.true_and, Bool.or_eq_true, Emergency.life_suspendable_iff h, punjab_window h, lit_two (by decide)]

end Days
end Vidhan
