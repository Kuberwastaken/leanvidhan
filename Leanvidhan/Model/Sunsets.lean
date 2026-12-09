import Leanvidhan.Model.Days
import Leanvidhan.Const
/-!
# Time limits the Constitution set for itself

Article 334 first said that reserved seats for the Scheduled Castes and Scheduled Tribes, and the nomination of Anglo-Indians, would end ten
years after 1950. Each theorem gives the days on which the text named a given number of years. The dates are those on which the words changed.
The 45th Amendment was backdated to 25 January 1980 and the 62nd to 20 December 1989.

Article 336 reduced the posts reserved for Anglo-Indians by a tenth every two years and ended them after ten. The second part follows that sum.
-/

namespace Vidhan.Sunsets

variable {d : Nat}

theorem ten (h : 19500126 ≤ d) : a334.speaks d law!"a period of ten years" = lit [19500126, 19600105] d :=
  Article.follows_sound (P := fun t => hears t law!"a period of ten years") (by decide +kernel) h

theorem twenty (h : 19500126 ≤ d) : a334.speaks d law!"a period of twenty years" = lit [19600105, 19700123] d :=
  Article.follows_sound (P := fun t => hears t law!"a period of twenty years") (by decide +kernel) h

theorem thirty (h : 19500126 ≤ d) : a334.speaks d law!"a period of thirty years" = lit [19700123, 19800414] d :=
  Article.follows_sound (P := fun t => hears t law!"a period of thirty years") (by decide +kernel) h

theorem forty (h : 19500126 ≤ d) : a334.speaks d law!"a period of forty years" = lit [19800414, 19900125] d :=
  Article.follows_sound (P := fun t => hears t law!"a period of forty years") (by decide +kernel) h

theorem fifty (h : 19500126 ≤ d) : a334.speaks d law!"a period of fifty years" = lit [19900125, 20000125] d :=
  Article.follows_sound (P := fun t => hears t law!"a period of fifty years") (by decide +kernel) h

theorem sixty (h : 19500126 ≤ d) : a334.speaks d law!"a period of sixty years" = lit [20000125, 20100125] d :=
  Article.follows_sound (P := fun t => hears t law!"a period of sixty years") (by decide +kernel) h

theorem seventy (h : 19500126 ≤ d) : a334.speaks d law!"a period of seventy years" = lit [20100125, 20200125] d :=
  Article.follows_sound (P := fun t => hears t law!"a period of seventy years") (by decide +kernel) h

/-- Since 2020 the two halves have different limits: eighty years for reserved seats, seventy for nomination. -/
theorem eighty_and_seventy (h : 19500126 ≤ d) :
    a334.speaks d law!"eighty years in respect of clause (a) and seventy years in respect of clause (b)" = lit [20200125] d :=
  Article.follows_sound (P := fun t => hears t law!"eighty years in respect of clause (a) and seventy years in respect of clause (b)") (by decide +kernel) h

/-- Article 336 has never been changed: its limit is still printed, though it ran out in 1960. -/
theorem service_posts_still_printed (h : 19500126 ≤ d) : a336.speaks d law!"at the end of ten years from the commencement of this Constitution all such reservations shall cease" = lit [19500126] d :=
  Article.follows_sound (P := fun t => hears t law!"at the end of ten years from the commencement of this Constitution all such reservations shall cease") (by decide +kernel) h

/-- The target of ten years for free and compulsory education stood until 2010. -/
theorem school_in_ten_years (h : 19500126 ≤ d) : a45.speaks d law!"within a period of ten years from the commencement of this Constitution" = lit [19500126, 20100401] d :=
  Article.follows_sound (P := fun t => hears t law!"within a period of ten years from the commencement of this Constitution") (by decide +kernel) h

/-! ## The phase-out in article 336 -/

/-- Posts reserved in two-year period `n`, in ten-thousandths of the number at the start: a tenth less each time, and none after five periods. -/
def posts (n : Nat) : Nat := if n < 5 then 9 ^ n * 10 ^ (4 - n) else 0

theorem schedule : (List.range 6).map posts = [10000, 9000, 8100, 7290, 6561, 0] := by decide

/-- Nearly two-thirds of the posts were still reserved just before the last day, so most of the phase-out came at once. -/
theorem most_at_the_end : posts 0 - posts 4 < posts 4 - posts 5 := by decide

end Vidhan.Sunsets
