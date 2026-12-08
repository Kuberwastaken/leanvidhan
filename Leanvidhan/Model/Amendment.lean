import Leanvidhan.Kernel.Search
import Leanvidhan.Const.PartI
import Leanvidhan.Const.PartIII
import Leanvidhan.Const.PartXVIII
import Leanvidhan.Const.PartXX
/-!
# Can the Constitution be amended into something else?

In 1947 Kurt Gödel told a judge he had found a way to turn the United States
into a dictatorship without breaking its constitution. The usual reconstruction
is a two-step: first amend the amending clause, then do what it used to forbid.

India is the country where this was tried in the open, and litigated.

* 1967, *Golak Nath*: an amendment is a "law", so article 13(2) forbids one that
  takes away fundamental rights.
* 1971, 24th Amendment: adds article 13(4) and article 368(3). Not a word of any
  right is touched. Only the rule that protected them goes. **Step one.**
* 1971-72, 25th Amendment: cuts into the rights to property, equality and speech. **Step two.**
* 1973, *Kesavananda Bharati*: both steps were open, but no amendment may
  destroy the basic structure.
* 1976, 42nd Amendment: adds article 368(4) and (5): no court may question an
  amendment, and there is "no limitation whatever". **Step one again**, aimed at the new rule.
* 1980, *Minerva Mills*: void. A limited amending power is itself part of the basic structure.

The theorem at the centre of this file, `stands_iff`, says the last move was not
optional. A doctrine of protected features survives every sequence of lawful
amendments **if and only if** it protects the limit on amendment itself.

This is a model of readings of a text, not a legal opinion.
-/

namespace Vidhan.Amendment

/-! ## The words -/

cite rights_protected : a13 at 19500126 says "The State shall not make any law which takes away or abridges the rights conferred by this Part"
cite step_one_article_13 : a13 at 19711105 says "Nothing in this article shall apply to any amendment of this Constitution made under article 368."
cite step_one_article_368 : a368 at 19711105 says "Nothing in article 13 shall apply to any amendment made under this article."
cite step_one_again : a368 at 19770103 says "shall be called in question in any court on any ground"
cite no_limitation_whatever : a368 at 19770103 says "there shall be no limitation whatever on the constituent power of Parliament to amend"

/-- The 24th Amendment left the guarantee itself, article 13(2), exactly as it was. -/
theorem guarantee_untouched : a13.speaks 19711105 law!"The State shall not make any law which takes away or abridges the rights conferred by this Part" = true := by decide +kernel

/-- Clauses (4) and (5) were held void in 1980. They are still printed. -/
theorem void_but_printed : a368.speaks 20260501 law!"there shall be no limitation whatever" = true := by decide +kernel

/-! ## The two-step, in general

A constitution has features, and each is either standing or not. One of them is
the *limit*: the rule under which courts strike down amendments. A doctrine says
which features are protected. While the limit stands, an amendment may not knock
down a protected feature. Once it has fallen, nobody is left to object. -/

variable {F : Type} [DecidableEq F]

abbrev Constitution (F : Type) := F → Bool
abbrev Doctrine (F : Type) := F → Bool

/-- An amendment from `c` to `c'` that a court applying `D` would let stand. -/
def Lawful (limit : F) (D : Doctrine F) (c c' : Constitution F) : Prop :=
  c limit = true → ∀ f, D f = true → c f = true → c' f = true

/-- Any number of lawful amendments, one after another. -/
inductive Reach (limit : F) (D : Doctrine F) : Constitution F → Constitution F → Prop
  | refl (c) : Reach limit D c c
  | step {a b c} : Reach limit D a b → Lawful limit D b c → Reach limit D a c

/-- Everything standing: the Constitution before anyone tries anything. -/
def whole : Constitution F := fun _ => true

/-- Nothing left at all. -/
def ruin : Constitution F := fun _ => false

/-- A doctrine stands if no sequence of lawful amendments ever removes what it protects. -/
def Stands (limit : F) (D : Doctrine F) : Prop := ∀ c, Reach limit D whole c → ∀ f, D f = true → c f = true

omit [DecidableEq F] in
/-- Protecting the limit is enough: what is protected survives any number of amendments. -/
theorem stands_of_protects_limit {limit : F} {D : Doctrine F} (h : D limit = true) : Stands limit D := by
  intro c hc
  induction hc with
  | refl => intro f _; rfl
  | step _ hl ih => exact fun f hf => hl (ih limit h) f hf (ih f hf)

/-- **The two-step.** If the limit itself is not protected, knock down only the limit, then everything. Both
amendments are lawful when made. -/
theorem two_step {limit : F} {D : Doctrine F} (h : D limit = false) : Reach limit D whole ruin := by
  have one : Lawful limit D whole (fun f => decide (f ≠ limit)) := by
    intro _ f hf _
    have : f ≠ limit := by intro e; rw [e, h] at hf; cases hf
    simp [this]
  have two : Lawful limit D (fun f => decide (f ≠ limit)) ruin := by
    intro hl; simp at hl
  exact .step (.step (.refl _) one) two

/-- The first step takes away nothing but the limit: every right still stands after it. -/
theorem first_step_looks_harmless {limit f : F} (hf : f ≠ limit) : (fun g => decide (g ≠ limit)) f = true := by simp [hf]

/-- **Why *Minerva Mills* had to follow *Kesavananda*.** A doctrine that protects anything at all survives every lawful
sequence of amendments if and only if it protects the limit on amendment. -/
theorem stands_iff {limit : F} {D : Doctrine F} (something : ∃ f, D f = true) : Stands limit D ↔ D limit = true := by
  constructor
  · intro h
    cases hl : D limit with
    | true => rfl
    | false =>
      obtain ⟨f, hf⟩ := something
      exact absurd (h ruin (two_step hl) f hf) (by simp [ruin])
  · exact stands_of_protects_limit

/-! ## The four doctrines India has lived under -/

inductive Feature where
  /-- courts may strike down an amendment -/
  | limitedPower
  | fundamentalRights
  | democracy
  | federalism
  | judicialReview
  deriving DecidableEq, Repr

open Feature

/-- *Shankari Prasad* (1951), *Sajjan Singh* (1965): no provision is out of reach. -/
def anything : Doctrine Feature := fun _ => false
/-- *Golak Nath* (1967): fundamental rights, by way of article 13(2). -/
def golakNath : Doctrine Feature := fun f => decide (f = fundamentalRights)
/-- *Kesavananda Bharati* (1973), if the basic structure did not include the limit on amendment. -/
def kesavanandaAlone : Doctrine Feature := fun f => decide (f ≠ limitedPower)
/-- *Minerva Mills* (1980): it does. -/
def minervaMills : Doctrine Feature := fun _ => true

/-- *Golak Nath* protected rights for as long as nobody amended article 13. The 24th Amendment did. -/
theorem golakNath_falls : ¬ Stands limitedPower golakNath := by
  rw [stands_iff ⟨fundamentalRights, rfl⟩]; decide

/-- A basic structure without the limit in it would have fallen to the 42nd Amendment's article 368(4) and (5). -/
theorem kesavananda_alone_falls : ¬ Stands limitedPower kesavanandaAlone := by
  rw [stands_iff ⟨democracy, rfl⟩]; decide

/-- With it, no sequence of amendments of any length removes any of these features. -/
theorem minervaMills_stands : Stands limitedPower minervaMills := stands_of_protects_limit rfl

/-! ## Votes

Article 368(2) counts two ways at once: a majority of *all* members, and
two-thirds of those *present and voting*. -/

cite total_membership : a368 at 20260501 says "by a majority of the total membership of that House and by a majority of not less than two-thirds of the members of that House present and voting"
cite half_the_states : a368 at 20260501 says "ratified by the Legislatures of not less than one-half of the States"

/-- `ayes` of `voting` members carry an amendment in a House of `total`. -/
def carries (total voting ayes : Nat) : Prop := total < 2 * ayes ∧ 2 * voting ≤ 3 * ayes ∧ ayes ≤ voting ∧ voting ≤ total

instance (t v a : Nat) : Decidable (carries t v a) := inferInstanceAs (Decidable (_ ∧ _ ∧ _ ∧ _))

/-- The fewest votes that can ever amend the Constitution in a House of 543: 272, and only if enough members stay away. -/
theorem fewest_in_lok_sabha : carries 543 408 272 ∧ ∀ v a, carries 543 v a → 272 ≤ a := by
  refine ⟨by decide, ?_⟩
  rintro v a ⟨h, _⟩; omega

/-- With every member voting it takes 362. -/
theorem full_lok_sabha : carries 543 543 362 ∧ ∀ a, carries 543 543 a → 362 ≤ a := by
  refine ⟨by decide, ?_⟩
  rintro a ⟨_, h, _⟩; omega

/-- In a full House of 245, 82 members can block any amendment. -/
theorem blocking_third_rajya_sabha : (∀ a, carries 245 245 a → 245 - a < 82) ∧ carries 245 245 (245 - 81) := by
  refine ⟨?_, by decide⟩
  rintro a ⟨_, h, h2, _⟩; omega

/-! ## Who ratifies, when Parliament is the Legislature

The federal provisions need half the State Legislatures as well. But article 356
lets Parliament exercise "the powers of the Legislature of the State", and
article 3 lets an ordinary law make and unmake States. Read literally, the two
Houses could supply the ratifications themselves.

`Broad` is that literal reading. `Narrow` insists on the words "passed by those
Legislatures". The text does not choose between them in so many words; the
theorems only say what follows from each. -/

cite powers_of_the_legislature : a356 at 20260501 says "declare that the powers of the Legislature of the State shall be exercisable by or under the authority of Parliament"
cite passed_by_those_legislatures : a368 at 20260501 says "by resolutions to that effect passed by those Legislatures"
cite form_a_new_state : a3 at 20260501 says "form a new State by separation of territory from any State or by uniting two or more States or parts of States"
cite for_expressing_its_views : a3 at 20260501 says "referred by the President to the Legislature of that State for expressing its views thereon"
cite not_an_amendment : a4 at 20260501 says "No such law as aforesaid shall be deemed to be an amendment of this Constitution for the purposes of article 368."

/-- States whose legislatures support an amendment, oppose it, or are under President's rule. -/
structure Union where
  friendly : Nat
  hostile : Nat
  presidentsRule : Nat

def Union.states (u : Union) : Nat := u.friendly + u.hostile + u.presidentsRule

inductive Reading | broad | narrow
  deriving DecidableEq

def ratifies : Reading → Union → Prop
  | .broad, u => u.states ≤ 2 * (u.friendly + u.presidentsRule)
  | .narrow, u => u.states ≤ 2 * u.friendly

/-- Put `k` hostile States under President's rule. Approval is an ordinary majority of each House. -/
def takeOver (u : Union) (k : Nat) : Union := ⟨u.friendly, u.hostile - k, u.presidentsRule + k⟩

/-- On the broad reading a coalition holding Parliament and *no* State legislature can ratify its own amendment by taking
over half the States. -/
theorem parliament_ratifies_itself (n : Nat) : ratifies .broad (takeOver ⟨0, 2 * n, 0⟩ n) := by
  simp only [ratifies, takeOver, Union.states]; omega

/-- With 28 States: fourteen, and not one fewer. -/
theorem fourteen_of_twenty_eight : ratifies .broad (takeOver ⟨0, 28, 0⟩ 14) ∧ ∀ k, k ≤ 28 → ratifies .broad (takeOver ⟨0, 28, 0⟩ k) → 14 ≤ k := by
  constructor
  · simp only [ratifies, takeOver, Union.states]; omega
  · intro k hk h; simp only [ratifies, takeOver, Union.states] at h; omega

/-- On the narrow reading President's rule never helps: it can only remove a friendly vote, not add one. -/
theorem narrow_closes_it (u : Union) (k : Nat) (hk : k ≤ u.hostile) (h : ratifies .narrow (takeOver u k)) : ratifies .narrow u := by
  simp only [ratifies, takeOver, Union.states] at *; omega

/-- Article 3: cut `k` new States out of friendly ones, and unite `m` hostile ones into their neighbours, by ordinary law. -/
def redraw (u : Union) (k m : Nat) : Union := ⟨u.friendly + k, u.hostile - m, u.presidentsRule⟩

/-- The map is a way round even the narrow reading. One friendly State is enough to start: either divide it until the new
States outnumber the rest, or merge the hostile ones into one. The States concerned are asked for their views, not their consent. -/
theorem redraw_by_division (h : Nat) : ratifies .narrow (redraw ⟨1, h + 1, 0⟩ h 0) := by
  simp only [ratifies, redraw, Union.states]; omega

theorem redraw_by_merger (h : Nat) : ratifies .narrow (redraw ⟨1, h + 1, 0⟩ 0 h) := by
  simp only [ratifies, redraw, Union.states]; omega

end Vidhan.Amendment
