import Leanvidhan.Kernel.Search
import Leanvidhan.Const.PartV_50
import Leanvidhan.Const.PartV_100
/-!
# Passing things

How few people can make a law, who can be outvoted, how long an Ordinance can
live without Parliament, and how long a Bill can wait for the President.
-/

namespace Vidhan.Parliament

/-! ## An ordinary vote -/

cite simple_majority : a100 at 20260501 says "shall be determined by a majority of votes of the members present and voting"
cite quorum : a100 at 20260501 says "the quorum to constitute a meeting of either House of Parliament shall be one-tenth of the total number of members of the House"

/-- A question put to a House: enough members in the room, and more ayes than noes. Abstainers count for the quorum only. -/
def passes (total present ayes noes : Nat) : Prop := total ≤ 10 * present ∧ ayes + noes ≤ present ∧ present ≤ total ∧ noes < ayes

/-- **One vote can pass a law.** In a House of 543, with 55 in the room and 54 abstaining, a single aye carries. -/
theorem one_vote : passes 543 55 1 0 := by unfold passes; omega

theorem quorum_is_55 {p a n : Nat} (h : passes 543 p a n) : 55 ≤ p := by unfold passes at h; omega

/-! ## The joint sitting

When the Houses disagree on an ordinary Bill they can sit and vote together, and the larger House tends to win. -/

cite joint_sitting : a108 at 20260501 says "is passed by a majority of the total number of members of both Houses present and voting, it shall be deemed for the purposes of this Constitution to have been passed by both Houses"
cite not_money_bills : a108 at 20260501 says "nothing in this clause shall apply to a Money Bill"

def joint (ayesLS noesLS ayesRS noesRS : Nat) : Prop := noesLS + noesRS < ayesLS + ayesRS

/-- With 543 and 245 members all voting, 395 in the House of the People beat everyone else in both Houses; 394 do not. -/
theorem lower_house_alone : joint 395 148 0 245 ∧ ¬ joint 394 149 0 245 := by unfold joint; omega

/-- A Bill every member of the Council opposes still passes if it has the Lok Sabha by a margin of 246. -/
theorem council_outvoted {a n : Nat} (h : n + 245 < a) : joint a n 0 245 := by unfold joint; omega

/-! ## Ordinances

An Ordinance dies six weeks after Parliament reassembles. Parliament must
reassemble within six months. So the text does put a limit on law without a
legislature, but it is a sum nobody wrote down. Time is in days; six months are
at most 184 of them. -/

cite six_months_between_sittings : a85 at 20260501 says "six months shall not intervene between its last sitting in one session and the date appointed for its first sitting in the next session"
cite six_weeks_after : a123 at 20260501 says "shall cease to operate at the expiration of six weeks from the reassembly of Parliament"

structure Ordinance where
  lastSitting : Nat
  made : Nat
  reassembly : Nat
  after : lastSitting ≤ made
  before : made ≤ reassembly
  /-- article 85(1) -/
  inTime : reassembly ≤ lastSitting + 184

def Ordinance.life (o : Ordinance) : Nat := o.reassembly + 42 - o.made

/-- **No Ordinance can outlive 226 days**: about seven and a half months. -/
theorem ordinance_at_most (o : Ordinance) : o.life ≤ 226 := by
  have := o.after; have := o.inTime
  unfold Ordinance.life; omega

/-- The bound is reached by an Ordinance made the day Parliament rises. -/
theorem ordinance_bound_is_sharp : ∃ o : Ordinance, o.life = 226 := ⟨⟨0, 0, 184, by omega, by omega, by omega⟩, rfl⟩

/-- That is the life of one Ordinance. Article 123 has no word against making a lapsed one again; the bar on doing so
routinely came from the Court (*D.C. Wadhwa*, 1987), not from the text. -/
theorem silent_on_repromulgation : (a123.speaks 20260501 law!"again" || a123.speaks 20260501 law!"lapse") = false := by decide +kernel

/-! ## Assent

The President must declare "either that he assents to the Bill, or that he
withholds assent". The article gives no number of days for doing so. -/

cite assents_or_withholds : a111 at 20260501 says "the President shall declare either that he assents to the Bill, or that he withholds assent therefrom"
cite as_soon_as_possible : a111 at 20260501 says "as soon as possible after the presentation to him of a Bill for assent"
cite second_time : a111 at 20260501 says "the President shall not withhold assent therefrom"

/-- No day, week, month or year is mentioned anywhere in article 111, then or now. -/
theorem no_clock_in_111 : [law!"day", law!"week", law!"month", law!"year"].all (fun w => !a111.speaks 20260501 w) = true := by decide +kernel

/-- Article 111 has not been amended since 1949. -/
theorem assent_never_amended : a111.edits = [] := rfl

end Vidhan.Parliament
