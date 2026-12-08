import Leanvidhan.Kernel.Search
import Leanvidhan.Const.PartXI
/-!
# Who may make which law

Article 246 divides every subject among three lists, article 248 gives the rest
to Parliament, and article 254 settles collisions. Written as a function, the
scheme has two properties worth proving: there is never a subject nobody can
legislate on, and never a collision the text does not decide.
-/

namespace Vidhan.Federation

cite union_list : a246 at 20260501 says "Parliament has exclusive power to make laws with respect to any of the matters enumerated in List I"
cite concurrent_list : a246 at 20260501 says "the Legislature of any State also, have power to make laws with respect to any of the matters enumerated in List III"
cite state_list : a246 at 20260501 says "the Legislature of any State has exclusive power to make laws for such State or any part thereof with respect to any of the matters enumerated in List II"
cite the_rest : a248 at 20260501 says "Parliament has exclusive power to make any law with respect to any matter not enumerated in the Concurrent List or State List"
cite both_for_gst : a246A at 20260501 says "have power to make laws with respect to goods and services tax imposed by the Union or by such State"

/-- Where a subject is found. A subject may be in more than one list; article 246 says which prevails. -/
structure Subject where
  inUnion : Bool
  inConcurrent : Bool
  inState : Bool

/-- The ways the Constitution lets Parliament make law on a State subject. -/
structure Doors where
  /-- 249: the Council of States resolves, by two-thirds, that it is in the national interest -/
  nationalInterest : Bool := false
  /-- 250: a Proclamation of Emergency is in operation -/
  emergency : Bool := false
  /-- 252: two or more States ask -/
  statesAsk : Bool := false
  /-- 253: to carry out a treaty -/
  treaty : Bool := false

cite door_249 : a249 at 20260501 says "by resolution supported by not less than two-thirds of the members present and voting that it is necessary or expedient in the national interest"
cite door_250 : a250 at 20260501 says "while a Proclamation of Emergency is in operation, have power to make laws for the whole or any part of the territory of India with respect to"
cite door_252 : a252 at 20260501 says "If it appears to the Legislatures of two or more States to be desirable"
cite door_253 : a253 at 20260501 says "for implementing any treaty, agreement or convention with any other country"

def Doors.any (o : Doors) : Bool := o.nationalInterest || o.emergency || o.statesAsk || o.treaty

/-- Exclusively a State matter: in List II, and in neither of the lists that prevail over it. -/
def Subject.stateOnly (s : Subject) : Bool := s.inState && !s.inUnion && !s.inConcurrent

def parliamentMay (s : Subject) (o : Doors) : Bool := !s.stateOnly || o.any
def stateMay (s : Subject) : Bool := (s.inConcurrent || s.inState) && !s.inUnion

/-- **No gap.** Every subject, listed or not, has a legislature that can act on it. -/
theorem no_gap (s : Subject) (o : Doors) : parliamentMay s o = true ∨ stateMay s = true := by
  rcases s with ⟨u, c, t⟩
  rcases o with ⟨a, b, d, e⟩
  cases u <;> cases c <;> cases t <;> simp [parliamentMay, stateMay, Subject.stateOnly]

/-- Anything nobody thought of in 1950 belongs to Parliament alone. -/
theorem residue (o : Doors) : parliamentMay ⟨false, false, false⟩ o = true ∧ stateMay ⟨false, false, false⟩ = false := by
  rcases o with ⟨a, b, d, e⟩; simp [parliamentMay, stateMay, Subject.stateOnly]

/-- With no door open, a State subject is out of Parliament's reach. -/
theorem closed_doors (s : Subject) (h : s.stateOnly = true) : parliamentMay s {} = false := by simp [parliamentMay, h, Doors.any]

/-! ## Collisions on the Concurrent List -/

cite union_prevails : a254 at 20260501 says "the law made by Parliament, whether passed before or after the law made by the Legislature of such State, or, as the case may be, the existing law, shall prevail"
cite unless_assented : a254 at 20260501 says "if it has been reserved for the consideration of the President and has received his assent, prevail in that State"
cite parliament_may_return : a254 at 20260501 says "nothing in this clause shall prevent Parliament from enacting at any time any law with respect to the same matter"

/-- Article 254, for one State: `u` is when Parliament last legislated on the matter, `t` when the State did. -/
def stateLawPrevails (u t : Nat) (assented : Bool) : Bool := assented && decide (u < t)

/-- A State law without assent never prevails, however late it comes. -/
theorem no_assent_no_effect (u t : Nat) : stateLawPrevails u t false = false := rfl

/-- And one with assent prevails only until Parliament speaks again. -/
theorem parliament_has_the_last_word (u t : Nat) : ∃ u', u < u' ∧ ∀ b, stateLawPrevails u' t b = false := by
  refine ⟨u + t + 1, by omega, fun b => ?_⟩
  cases b
  · rfl
  · simp [stateLawPrevails]; omega

end Vidhan.Federation
