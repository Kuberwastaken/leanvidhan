import Leanvidhan.Lang.Statute
/-!
# Laws a check would have caught

Six ordinary rules that were made, caused trouble, and in most cases had to be changed. For each, the fault is a fact about the wording that can be
stated and proved before anybody votes. The checks are simple ones:

1. Does everything the law points to exist?
2. Can the people it is for ever use it?
3. When one law replaces another, is anything lost?
4. Would two careful readers agree on what it forbids?
5. Does it say what happens in every case?
6. Are two identical things treated alike?

The models are small and leave a good deal out. Each says what it keeps.
-/
namespace Vidhan.Cases.CaughtEarly

/-! ## 1. A drug law that pointed at the wrong paragraph (2014 to 2021)

Section 27A of the NDPS Act punishes whoever finances the activities in "sub-clauses (i) to (v) of clause (viiia) of section 2". In 2014 that clause
was relettered (viiib), and a new (viiia) with no sub-clauses took its place. Section 27A was not changed until 2021. -/

statute ndps27A "Narcotic Drugs and Psychotropic Substances Act, 1985, s. 27A, before 2021" at 20011002
  source "https://prsindia.org/files/bills_acts/bills_parliament/2021/Narcotic%20Drugs%20and%20Psychotropic%20Substances%20(Amendment)%20Bill,%202021.pdf" page 3 sha "898d5f5dc23759386a26c4ea43716ebc631bf9541e574c8d856e53242f1f9b17"
  text "Whoever indulges in financing, directly or indirectly, any, of the activities specified in sub-clauses (i) to (v) of clause (viiia) of section 2 or harbours any person engaged in any of the aforementioned activities, shall be punishable with rigorous imprisonment for a term which shall not be less than ten years"

statute ndps2014 "NDPS (Amendment) Act, 2014, s. 2(b)" at 20140501
  source "https://prsindia.org/files/bills_acts/acts_parliament/2014/the-narcotic-drugs-and-psychotropic-substances-(amendment)-act,-2014.pdf" page 1 sha "b64af45bb88570684ecc8cd7d9a9bd4288f4434af675e0533487880bbed8c8fc"
  text "clause (viiia) shall be relettered as clause (viiib) and before, clause (viiib) as so relettered, the following clause shall be inserted, namely:-- (viiia) \"essential narcotic drug\" means a narcotic drug notified by the Central Government for medical and scientific use;"

cite points_at_viiia : ndps27A at 20140501 says "sub-clauses (i) to (v) of clause (viiia) of section 2"
cite viiia_moved : ndps2014 at 20140501 says "clause (viiia) shall be relettered as clause (viiib)"

/-- How many sub-clauses each lettered clause of section 2 has. Only the two that matter. -/
abbrev Clauses := String → Nat
def before2014 : Clauses := fun c => if c = "viiia" then 5 else 0
def after2014 : Clauses := fun c => if c = "viiib" then 5 else 0

/-- A reference to sub-clauses (i) to (v) lands if the clause has five. -/
def lands (s : Clauses) (c : String) : Bool := decide (5 ≤ s c)

theorem landed_before : lands before2014 "viiia" = true := by decide
theorem pointed_at_nothing : lands after2014 "viiia" = false := by decide
theorem one_letter_mends_it : lands after2014 "viiib" = true := by decide

/-! ## 2. Adoption leave that ran out first (2017 to 2026)

Leave was given to a mother who adopts a child "below the age of three months". A parent who gives a child up has two months to change their mind, and
until then the child may not be adopted. Ages are in months. Everything after those two months is counted as taking no time at all. -/

statute mba5_4 "Maternity Benefit Act, 1961, s. 5(4)" at 20170401
  source "https://github.com/kanoonhq/open-laws" page 0 sha "152e4fec70f45e0660f07be7b916414fd0c7c0b1fa8f7af11a9fddb375212c88"
  text "A woman who legally adopts a child below the age of three months or a commissioning mother shall be entitled to maternity benefit for a period of twelve weeks from the date the child is handed over to the adopting mother or the commissioning mother, as the case may be."

statute jja35_3 "Juvenile Justice Act, 2015, s. 35(3)" at 20160115
  source "https://github.com/kanoonhq/open-laws" page 0 sha "152e4fec70f45e0660f07be7b916414fd0c7c0b1fa8f7af11a9fddb375212c88"
  text "The parents or guardian who surrendered the child, shall be given two months time to reconsider their decision"

cite under_three_months : mba5_4 at 20170401 says "a child below the age of three months"
cite two_months_to_reconsider : jja35_3 at 20170401 says "shall be given two months time to reconsider their decision"

/-- `start` is the child's age when given up, `rest` the time all later steps take. -/
def ageWhenAdopted (start rest : Nat) : Nat := start + 2 + rest
def getsLeave (age : Nat) : Prop := age < 3

/-- If the child was a month old or more when given up, the mother can never get the leave, however fast everyone works. -/
theorem no_leave_after_one_month (start rest : Nat) (h : 1 ≤ start) : ¬ getsLeave (ageWhenAdopted start rest) := by
  unfold getsLeave ageWhenAdopted; omega

/-- Even for a child given up on the day of birth, one month for all the remaining steps is already too long. -/
theorem no_leave_if_the_rest_takes_a_month (start rest : Nat) (h : 1 ≤ rest) : ¬ getsLeave (ageWhenAdopted start rest) := by
  unfold getsLeave ageWhenAdopted; omega

/-! ## 3. A crime that vanished in the rewrite (since 2024)

After 2018, section 377 of the Penal Code still punished forced sex with "any man, woman or animal". The Bharatiya Nyaya Sanhita left it out, and
its definition of rape, section 63, has only a woman as the victim. Kept here: adult victims, and these two sections. Other offences, such as
causing hurt, still apply. -/

statute ipc377 "Indian Penal Code, s. 377" at 18620101
  source "https://github.com/kanoonhq/open-laws" page 0 sha "152e4fec70f45e0660f07be7b916414fd0c7c0b1fa8f7af11a9fddb375212c88"
  text "Whoever voluntarily has carnal intercourse against the order of nature with any man, woman or animal, shall be punished"

cite any_man_woman_or_animal : ipc377 at 20240630 says "with any man, woman or animal"

inductive Victim | woman | man | animal deriving DecidableEq

def oldCode : Victim → Bool := fun _ => true
def newCode : Victim → Bool | .woman => true | _ => false

/-- Exactly whom the rewrite dropped. -/
theorem who_was_dropped (v : Victim) : (oldCode v = true ∧ newCode v = false) ↔ v = .man ∨ v = .animal := by cases v <;> decide

/-! ## 4. Jail for an "annoying" message (2009 to 2015)

Section 66A of the Information Technology Act turned on words the Act never defines. -/

statute ita66A "Information Technology Act, 2000, s. 66A" at 20091027
  source "https://github.com/kanoonhq/open-laws" page 0 sha "152e4fec70f45e0660f07be7b916414fd0c7c0b1fa8f7af11a9fddb375212c88"
  text "(a) any information that is grossly offensive or has menacing character; or (b) any information which he knows to be false, but for the purpose of causing annoyance, inconvenience, danger, obstruction, insult, injury, criminal intimidation, enmity, hatred or ill will"

cite grossly_offensive : ita66A at 20091027 says "any information that is grossly offensive or has menacing character"

/-- What a reader takes the undefined words of clause (a) to cover. -/
structure Reading (Message : Type) where
  offensive : Message → Bool
  menacing : Message → Bool

def crime (r : Reading M) (m : M) : Bool := r.offensive m || r.menacing m

/-- For any message at all there is a reading that makes it a crime and one that does not. The text rules out neither. -/
theorem any_message_either_way (m : M) : ∃ r s : Reading M, crime r m = true ∧ crime s m = false :=
  ⟨⟨fun _ => true, fun _ => true⟩, ⟨fun _ => false, fun _ => false⟩, rfl, rfl⟩

/-! ## 5. Headlights that are always on (since 2017)

Every two-wheeler made from 1 April 2017 must have a headlamp that comes on with the engine, or a daytime running lamp. The rule does not say
which beam. Kept here: the headlamp alone. Technical standards made under the rule are left out. -/

statute cmvr105bb "Central Motor Vehicles Rules, 1989, r. 105(1)(bb)" at 20170401
  source "https://ebook.commerciallawpublishers.com/fa/cmvr/files/basic-html/page169.html" page 169 sha "a291b54cf6ddc1dad2c3954baafd2e445104a643dbf292587bfb771f5edbc05a"
  text "every two wheeler manufactured on and after the 1st April, 2017, shall have one or two head lamps, conforming to the applicable standards in force for performance and installation requirements as notified by the Central Government from time to time vide according to sub-rule (1) of rule 124, which shall automatically switch on when the engine is running"

cite on_with_the_engine : cmvr105bb at 20170401 says "which shall automatically switch on when the engine is running"

inductive Lamp | off | low | high deriving DecidableEq

def rule2017 (made : Nat) (l : Lamp) : Bool := decide (made < 20170401) || l != .off
/-- The change proposed in August 2026, for vehicles made from April 2028. -/
def draft2026 (made : Nat) (l : Lamp) : Bool := rule2017 made l && (decide (made < 20280401) || l == .low)

theorem no_switch (h : 20170401 ≤ made) : rule2017 made .off = false := by simp [rule2017]; omega
/-- Nothing in the rule keeps the lamp off high beam. -/
theorem high_beam_allowed : rule2017 made .high = true := by simp [rule2017]
theorem draft_mends_it (h : 20280401 ≤ made) : draft2026 made .high = false := by simp [draft2026]; omega

/-! ## 6. Three taxes on popcorn (2024 to 2025)

The GST Council's explanation of December 2024: 5% loose, 12% in a labelled pack, 18% with sugar. From 22 September 2025, 5% for all. -/

structure Popcorn where
  sweet : Bool
  packed : Bool

def gst2024 (p : Popcorn) : Nat := if p.sweet then 18 else if p.packed then 12 else 5
def gst2025 (_ : Popcorn) : Nat := 5

/-- Seal the bag and the tax more than doubles. -/
theorem the_bag_matters : gst2024 ⟨false, false⟩ = 5 ∧ gst2024 ⟨false, true⟩ = 12 := by decide
theorem one_rate_now (p q : Popcorn) : gst2025 p = gst2025 q := rfl

end Vidhan.Cases.CaughtEarly
