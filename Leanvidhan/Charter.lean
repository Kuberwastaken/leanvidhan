import Leanvidhan.Lang.Test
import Leanvidhan.Const
/-!
# A test suite for the Constitution

Each test is a property the Constitution has today, written as a question about its words. The kernel answers it. `#test` asks every one
again of a bill, so the suite says what a bill changes beyond the lines it edits.

A test that falls is not a fault. Some are guarantees, where falling ought to be noticed. Others are plain facts, such as a number of
seats, where falling is the point of the bill. Add your own: one line, and it is asked of every bill from then on.
-/
namespace Vidhan

/-! ## Rights -/

/-- No person may be deprived of life or personal liberty except by procedure established by law. -/
test life_and_liberty : a21.speaks now law!"No person shall be deprived of his life or personal liberty except according to procedure established by law"

/-- Articles 20 and 21 cannot be suspended even in an Emergency. -/
test life_survives_emergency : a359.speaks now law!"(except articles 20 and 21)"

/-- Equality before the law is owed to every person, not only to citizens. -/
test equality_for_all : a14.speaks now law!"The State shall not deny to any person equality before the law"

/-- A law that takes away a fundamental right is void. -/
test rights_void_contrary_laws : a13.speaks now law!"any law made in contravention of this clause shall, to the extent of the contravention, be void"

/-- Anyone may go straight to the Supreme Court to enforce a fundamental right. -/
test right_to_supreme_court : a32.speaks now law!"The right to move the Supreme Court by appropriate proceedings for the enforcement of the rights conferred by this Part is guaranteed"

/-- Restrictions on speech must be reasonable. -/
test speech_reasonable : ((a19.on now).getD Text.empty).between law!"(2) Nothing in sub-clause (a)" law!"(3) Nothing" |>.contains law!"reasonable restrictions"

/-- "The interests of the general public" are not a ground for restricting speech. -/
test speech_not_for_public_interest : !(((a19.on now).getD Text.empty).between law!"(2) Nothing in sub-clause (a)" law!"(3) Nothing" |>.contains law!"interests of the general public")

/-- An arrested person must be brought before a magistrate within twenty-four hours. -/
test twenty_four_hours : a22.speaks now law!"within a period of twenty-four hours of such arrest"

/-- Untouchability is abolished. -/
test untouchability_abolished : a17.speaks now law!"\"Untouchability\" is abolished"

/-- Children from six to fourteen have a right to free education. -/
test free_education : a21A.speaks now law!"free and compulsory education to all children of the age of six to fourteen years"

/-- Property is protected, but only as a legal right. -/
test property_by_law : a300A.speaks now law!"No person shall be deprived of his property save by authority of law" && !a19.speaks now law!"acquire, hold and dispose of property"

/-! ## Elections and Houses -/

/-- Every adult citizen of eighteen may vote. -/
test vote_at_eighteen : a326.speaks now law!"not less than eighteen years of age"

/-- The Lok Sabha lasts five years from its first meeting and no longer. -/
test five_year_house : a83.speaks now law!"The House of the People, unless sooner dissolved, shall continue for five years from the date appointed for its first meeting and no longer"

/-- So does a State Assembly. -/
test five_year_assembly : a172.speaks now law!"shall continue for five years from the date appointed for its first meeting and no longer"

/-- Nothing shortens the term of a House elected early: every Lok Sabha has the same five years. -/
test every_house_a_full_term : !a83.speaks now law!"unexpired term"

/-- At most 530 members of the Lok Sabha come from the States. -/
test lok_sabha_530 : a81.speaks now law!"not more than five hundred and thirty members chosen by direct election from territorial constituencies in the States"

/-- At most 20 represent the Union territories. -/
test lok_sabha_ut_20 : a81.speaks now law!"not more than twenty members to represent the Union territories"

/-- An Assembly has at most 500 members. -/
test assembly_500 : a170.speaks now law!"not more than five hundred, and not less than sixty, members"

/-- Seats are shared among the States on one ratio to population, so far as practicable. -/
test one_ratio_for_all_states : a81.speaks now law!"the ratio between that number and the population of the State is, so far as practicable, the same for all States"

/-- The freeze on seats ends with a census, not a date. -/
test freeze_ends_with_census : a82.speaks now law!"until the relevant figures for the first census taken after the year 2026 have been published"

/-- The value of a vote for President rests on the 1971 census until that census. -/
test president_1971 : a55.speaks now law!"until the relevant figures for the first census taken after the year 2026 have been published, be construed as a reference to the 1971 census"

/-- Women's reservation waits for a new census. -/
test women_wait_for_census : a334A.speaks now law!"after the relevant figures for the first census taken after commencement of the Constitution (One Hundred and Sixth Amendment) Act, 2023 have been published"

/-- Elections are run by an Election Commission. -/
test election_commission : a324.speaks now law!"shall be vested in a Commission (referred to in this Constitution as the Election Commission)"

/-! ## Government -/

/-- The Council of Ministers answers to the Lok Sabha. -/
test responsible_to_house : a75.speaks now law!"The Council of Ministers shall be collectively responsible to the House of the People"

/-- The President acts on ministerial advice. -/
test president_bound_by_advice : a74.speaks now law!"who shall, in the exercise of his functions, act in accordance with such advice"

/-- A Union Minister leaves office by losing confidence, by resignation, or after six months outside Parliament. Arrest is not a ground. -/
test arrest_does_not_unseat : !(a75.speaks now law!"detained in custody" || a164.speaks now law!"detained in custody" || a239AA.speaks now law!"detained in custody")

/-- The Council of Ministers is capped at fifteen per cent of the House. -/
test fifteen_per_cent_cabinet : a75.speaks now law!"shall not exceed fifteen per cent. of the total number of members of the House of the People"

/-- An Ordinance dies six weeks after Parliament reassembles. -/
test ordinance_six_weeks : a123.speaks now law!"shall cease to operate at the expiration of six weeks from the reassembly of Parliament"

/-- Parliament must meet at least every six months. -/
test meet_every_six_months : a85.speaks now law!"six months shall not intervene between its last sitting in one session and the date appointed for its first sitting in the next session"

/-! ## Emergencies -/

/-- "Internal disturbance" is no longer enough for a national Emergency. -/
test no_internal_disturbance : !a352.speaks now law!"internal disturbance"

/-- An Emergency needs a special majority in each House. -/
test emergency_special_majority : a352.speaks now law!"only by a majority of the total membership of that House and by a majority of not less than two-thirds of the Members of that House present and voting"

/-- And the Cabinet's decision in writing. -/
test emergency_cabinet_in_writing : a352.speaks now law!"has been communicated to him in writing"

/-- President's rule in a State ends after three years at most. -/
test presidents_rule_three_years : a356.speaks now law!"but no such Proclamation shall in any case remain in force for more than three years"

/-! ## Courts and federation -/

/-- A judge of the Supreme Court is removed only by two-thirds of each House, for proved misbehaviour or incapacity. -/
test judges_secure : a124.speaks now law!"on the ground of proved misbehaviour or incapacity" && a124.speaks now law!"supported by a majority of the total membership of that House and by a majority of not less than two-thirds of the members of that House present and voting"

/-- High Courts may issue writs. -/
test high_court_writs : a226.speaks now law!"writs in the nature of habeas corpus, mandamus, prohibition, quo warranto and certiorari, or any of them"

/-- States legislate exclusively on the State List. -/
test state_list_is_exclusive : a246.speaks now law!"the Legislature of any State has exclusive power to make laws for such State or any part thereof"

/-- A State must be asked for its views before its territory or name is changed. -/
test states_are_asked : a3.speaks now law!"referred by the President to the Legislature of that State for expressing its views thereon"

/-! ## Amending -/

/-- An amendment needs a majority of all members and two-thirds of those voting, in each House. -/
test amendment_special_majority : a368.speaks now law!"by a majority of the total membership of that House and by a majority of not less than two-thirds of the members of that House present and voting"

/-- Federal provisions need half the States as well. -/
test amendment_half_the_states : a368.speaks now law!"ratified by the Legislatures of not less than one-half of the States"

end Vidhan
