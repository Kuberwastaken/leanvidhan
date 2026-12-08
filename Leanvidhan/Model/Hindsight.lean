import Leanvidhan.Model.Days
import Leanvidhan.Const
/-!
# Amendments that would have failed

Eleven basic protections, asked of every day since 1950. Each theorem gives the exact days on which the text took the protection away.
Only four amendments ever switched one off: the 38th, 39th, 42nd and 59th. Later amendments switched all but one back on. The last,
article 368(4), was struck down by the Supreme Court in *Minerva Mills* (1980) and is still printed.

Two of the protections, the last two here, did not exist at all until 1979.
-/

namespace Vidhan.Hindsight

variable {d : Nat}

/-- No court may question why an Emergency was declared. -/
theorem emergency_beyond_courts (h : 19500126 ≤ d) : a352.speaks d law!"shall be final and conclusive and shall not be questioned in any court on any ground" = lit [19750801, 19790620] d :=
  Article.follows_sound (P := fun t => hears t law!"shall be final and conclusive and shall not be questioned in any court on any ground") (by decide +kernel) h

/-- No court may question why the President made an Ordinance. -/
theorem ordinance_beyond_courts (h : 19500126 ≤ d) : a123.speaks d law!"shall be final and conclusive" = lit [19750801, 19790620] d :=
  Article.follows_sound (P := fun t => hears t law!"shall be final and conclusive") (by decide +kernel) h

/-- No court may question why a State was put under President's rule. -/
theorem takeover_beyond_courts (h : 19500126 ≤ d) : a356.speaks d law!"shall be final and conclusive" = lit [19750801, 19790620] d :=
  Article.follows_sound (P := fun t => hears t law!"shall be final and conclusive") (by decide +kernel) h

/-- The Prime Minister's own election is beyond the ordinary courts. -/
theorem prime_minister_beyond_courts (h : 19500126 ≤ d) : a329A.speaks d law!"holds the office of Prime Minister at the time of such election" = lit [19750810, 19790620] d :=
  Article.follows_sound (P := fun t => hears t law!"holds the office of Prime Minister at the time of such election") (by decide +kernel) h

/-- The Lok Sabha has six years between elections. -/
theorem six_years (h : 19500126 ≤ d) : a83.speaks d law!"six years from the date appointed" = lit [19770103, 19790620] d :=
  Article.follows_sound (P := fun t => hears t law!"six years from the date appointed") (by decide +kernel) h

/-- High Courts may not strike down a national law. -/
theorem high_courts_barred (h : 19500126 ≤ d) : a226A.speaks d law!"the High Court shall not consider the constitutional validity of any Central law" = lit [19770201, 19780413] d :=
  Article.follows_sound (P := fun t => hears t law!"the High Court shall not consider the constitutional validity of any Central law") (by decide +kernel) h

/-- A law against "anti-national activities" may override equality and free speech. -/
theorem anti_national (h : 19500126 ≤ d) : a31D.speaks d law!"the prevention or prohibition of anti-national activities" = lit [19770103, 19780413] d :=
  Article.follows_sound (P := fun t => hears t law!"the prevention or prohibition of anti-national activities") (by decide +kernel) h

/-- The President need not follow the Election Commission on who is disqualified. -/
theorem commission_only_consulted (h : 19500126 ≤ d) : a103.speaks d law!"the President shall consult the Election Commission" = lit [19770103, 19790620] d :=
  Article.follows_sound (P := fun t => hears t law!"the President shall consult the Election Commission") (by decide +kernel) h

/-- No court may question an amendment. Struck down in 1980, still printed. -/
theorem amendments_beyond_courts (h : 19500126 ≤ d) : a368.speaks d law!"shall be called in question in any court on any ground" = lit [19770103] d :=
  Article.follows_sound (P := fun t => hears t law!"shall be called in question in any court on any ground") (by decide +kernel) h

/-- Unrest inside the country was enough for a national Emergency until 1979... -/
theorem unrest_is_enough (h : 19500126 ≤ d) : a352.speaks d law!"internal disturbance" = lit [19500126, 19790620] d := Days.internal_disturbance h

/-- ...and again, for Punjab, from 1988 to 1990. The right to life has the same history: `Days.life_in_punjab`. -/
theorem unrest_is_enough_in_punjab (h : 19500126 ≤ d) : a359A.speaks d law!"internal disturbance" = lit [19880330, 19900106] d :=
  Article.follows_sound (P := fun t => hears t law!"internal disturbance") (by decide +kernel) h

end Vidhan.Hindsight
