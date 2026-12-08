import Leanvidhan.Kernel.Cite
/-!
# Asking the text questions, on every day at once

`contains` searches a text. The kernel runs the search, so both answers are
proofs: the words are there, or they are nowhere in it.

`on_const` says an article cannot change between amendments. Together they turn
"did article 359 spare the right to life on day `d`?" into a theorem about every
day since 1950, checked by looking at a handful of versions.
-/

namespace Vidhan

namespace Text

def scan (t q : Text) : Nat → Bool
  | 0 => t.has 0 q
  | i + 1 => t.has (i + 1) q || scan t q i

/-- `q` stands somewhere in `t`. -/
def contains (t q : Text) : Bool := scan t q (t.len - q.len)

theorem scan_iff (t q : Text) : ∀ n, scan t q n = true ↔ ∃ i, i ≤ n ∧ t.has i q = true
  | 0 => by
    constructor
    · intro h; exact ⟨0, Nat.le_refl _, h⟩
    · rintro ⟨i, hi, h⟩
      have : i = 0 := by omega
      subst this; exact h
  | n + 1 => by
    simp only [scan, Bool.or_eq_true, scan_iff t q n]
    constructor
    · rintro (h | ⟨i, hi, h⟩)
      · exact ⟨n + 1, Nat.le_refl _, h⟩
      · exact ⟨i, by omega, h⟩
    · rintro ⟨i, hi, h⟩
      by_cases e : i = n + 1
      · subst e; exact Or.inl h
      · exact Or.inr ⟨i, by omega, h⟩

theorem contains_iff {t q : Text} : t.contains q = true ↔ ∃ i, t.has i q = true := by
  unfold contains
  rw [scan_iff]
  constructor
  · rintro ⟨i, _, h⟩; exact ⟨i, h⟩
  · rintro ⟨i, h⟩
    refine ⟨i, ?_, h⟩
    simp only [has, Bool.and_eq_true] at h
    have := Nat.le_of_ble_eq_true h.1
    omega

end Text

/-- The article, on that day, has these words in it. `false` if there is no such article. -/
def Article.speaks (a : Article) (d : Day) (q : Text) : Bool :=
  match a.on d with
  | some t => t.contains q
  | none => false

theorem Article.speaks_iff {a : Article} {d : Day} {q : Text} : a.speaks d q = true ↔ Says a d q := by
  unfold speaks Says
  cases h : a.on d with
  | none => simp
  | some t =>
    simp only [Text.contains_iff]
    constructor
    · rintro ⟨i, hi⟩; exact ⟨t, i, rfl, hi⟩
    · rintro ⟨u, i, hu, hi⟩
      cases hu; exact ⟨i, hi⟩

/-- No edit falls in the days after `x` up to `y`. -/
def Article.quiet (a : Article) (x y : Day) : Bool := a.edits.all (fun e => Nat.ble e.day x || Nat.blt y e.day)

/-- Between amendments an article does not change. -/
theorem Article.on_const {a : Article} {x y d : Nat} (h : a.quiet x y = true) (h1 : x ≤ d) (h2 : d ≤ y) : a.on d = a.on x := by
  have : a.upTo d = a.upTo x := by
    unfold upTo
    apply List.filter_congr
    intro e he
    have := List.all_eq_true.mp h e he
    simp only [Bool.or_eq_true] at this
    rw [Bool.eq_iff_iff]
    rcases this with h' | h'
    · have := Nat.le_of_ble_eq_true h'
      exact ⟨fun _ => h', fun _ => Nat.ble_eq_true_of_le (by omega)⟩
    · have h3 : y < e.day := Nat.le_of_ble_eq_true h'
      constructor
      · intro h4; have := Nat.le_of_ble_eq_true h4; omega
      · intro h4; have := Nat.le_of_ble_eq_true h4; omega
  unfold on; rw [this]

/-- After the last edit nothing changes again, as far as this edition knows. -/
def Article.settled (a : Article) (x : Day) : Bool := a.edits.all (fun e => Nat.ble e.day x)

theorem Article.on_settled {a : Article} {x d : Nat} (h : a.settled x = true) (h1 : x ≤ d) : a.on d = a.on x := by
  have : a.upTo d = a.upTo x := by
    unfold upTo
    apply List.filter_congr
    intro e he
    have h2 := Nat.le_of_ble_eq_true (List.all_eq_true.mp h e he)
    rw [Nat.ble_eq_true_of_le h2, Nat.ble_eq_true_of_le (Nat.le_trans h2 h1)]
  unfold on; rw [this]

theorem Article.speaks_const {a : Article} {x y d : Nat} {q : Text} (h : a.quiet x y = true) (h1 : x ≤ d) (h2 : d ≤ y) : a.speaks d q = a.speaks x q := by
  unfold speaks; rw [on_const h h1 h2]

theorem Article.speaks_settled {a : Article} {x d : Nat} {q : Text} (h : a.settled x = true) (h1 : x ≤ d) : a.speaks d q = a.speaks x q := by
  unfold speaks; rw [on_settled h h1]

end Vidhan
