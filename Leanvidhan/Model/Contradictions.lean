import Leanvidhan.Kernel.Search
import Leanvidhan.Const.PartIII
import Leanvidhan.Const.PartIXB
import Leanvidhan.Const.PartX
import Leanvidhan.Const.PartXI
import Leanvidhan.Const.PartXIV
import Leanvidhan.Const.PartXVI
/-!
# Contradictions, override boundaries, and broken clauses

Kernel proofs for faults in the 2026 text that were previously noted by reading,
together with a formal check of how equality clauses interact with reservations.
-/

namespace Vidhan.Contradictions

/-! ## Article 334A: two duration rules for the same reservation -/

/-- Clause (1) ends women's reservation after fifteen years, while clause (2) continues it until Parliament decides by law. -/
theorem art334A_two_rules :
    a334A.speaks 20260501 law!"shall cease to have effect on the expiration of a period of fifteen years" = true ∧
    a334A.speaks 20260501 law!"shall continue till such date as the Parliament may by law determine" = true := by
  decide +kernel

/-! ## Equality and reservations -/

/-- Articles 14, 15, 16, 330, 332 and 335 state both universal equality and SC/ST reservations; in 1950 article 15 had no Scheduled Castes clause, and none of these articles mention article 14 in an override. -/
theorem art14_not_overridden :
    a14.speaks 20260501 law!"The State shall not deny to any person equality before the law" = true ∧
    a15.speaks 20260501 law!"The State shall not discriminate against any citizen on grounds only of religion, race, caste, sex, place of birth or any of them" = true ∧
    a16.speaks 20260501 law!"There shall be equality of opportunity for all citizens" = true ∧
    a15.speaks 20260501 law!"for the Scheduled Castes and the Scheduled Tribes" = true ∧
    a16.speaks 20260501 law!"in favour of the Scheduled Castes and the Scheduled Tribes" = true ∧
    a330.speaks 20260501 law!"Seats shall be reserved in the House of the People for" = true ∧
    a332.speaks 20260501 law!"Seats shall be reserved for the Scheduled Castes and the Scheduled Tribes" = true ∧
    a335.speaks 20260501 law!"The claims of the members of the Scheduled Castes and the Scheduled Tribes shall be taken into consideration" = true ∧
    a15.speaks 19500126 law!"Scheduled Castes" = false ∧
    a15.speaks 20260501 law!"article 14" = false ∧
    a16.speaks 20260501 law!"article 14" = false ∧
    a330.speaks 20260501 law!"article 14" = false ∧
    a332.speaks 20260501 law!"article 14" = false ∧
    a335.speaks 20260501 law!"article 14" = false := by
  decide +kernel

inductive Category
  | general
  | sc_st
  | backward
  | ews
  deriving DecidableEq

structure Citizen where
  cat : Category

def StrictNoPreference (specialBenefit : Citizen → Bool) : Prop :=
  ∀ c : Citizen, specialBenefit c = false

def StrictIdenticalTreatment {α : Type} (treat : Citizen → α) : Prop :=
  ∀ c₁ c₂ : Citizen, treat c₁ = treat c₂

def HasSCSTProvision (specialBenefit : Citizen → Bool) : Prop :=
  (∀ c : Citizen, c.cat = .sc_st → specialBenefit c = true) ∧
  (∃ c : Citizen, c.cat = .general ∧ specialBenefit c = false)

def QualifiedNonDiscrimination (specialBenefit : Citizen → Bool) : Prop :=
  ∀ c : Citizen, c.cat ≠ .sc_st ∧ c.cat ≠ .backward ∧ c.cat ≠ .ews → specialBenefit c = false

/-- Without exceptions, a strict ban on group-based preference contradicts SC/ST reservation provisions. -/
theorem strict_equality_contradicts_reservations
    (specialBenefit : Citizen → Bool)
    (hEq : StrictNoPreference specialBenefit)
    (hRes : HasSCSTProvision specialBenefit) : False := by
  have hTrue : specialBenefit ⟨.sc_st⟩ = true := hRes.1 ⟨.sc_st⟩ rfl
  have hFalse : specialBenefit ⟨.sc_st⟩ = false := hEq ⟨.sc_st⟩
  rw [hTrue] at hFalse
  cases hFalse

/-- Treating every citizen identically also contradicts SC/ST reservation provisions. -/
theorem identical_treatment_contradicts_reservations
    (specialBenefit : Citizen → Bool)
    (hId : StrictIdenticalTreatment specialBenefit)
    (hRes : HasSCSTProvision specialBenefit) : False := by
  obtain ⟨g, _, hg⟩ := hRes.2
  have h1 : specialBenefit ⟨.sc_st⟩ = true := hRes.1 ⟨.sc_st⟩ rfl
  have h2 : specialBenefit ⟨.sc_st⟩ = specialBenefit g := hId ⟨.sc_st⟩ g
  rw [h1, hg] at h2
  cases h2

/-- With explicit carve-outs ("Nothing in this article...") and classification, non-discrimination and SC/ST provisions are jointly satisfiable. -/
theorem qualified_reading_is_consistent :
    ∃ specialBenefit : Citizen → Bool,
      QualifiedNonDiscrimination specialBenefit ∧ HasSCSTProvision specialBenefit := by
  refine ⟨fun c => decide (c.cat = .sc_st), ?_, ?_, ?_⟩
  · intro c ⟨h1, _, _⟩
    simp [h1]
  · intro c hc
    simp [hc]
  · exact ⟨⟨.general⟩, rfl, by decide⟩

/-! ## Broken grammar and stale status in the 2026 text -/

/-- Article 243ZS omits the verb "have effect" before "as if the references". -/
theorem art243ZS_missing_verb :
    a243ZS.speaks 20260501 law!"having no Legislative Assembly as if" = true := by
  decide +kernel

/-- Article 244 keeps a double comma ", ," left over from stacked amendments. -/
theorem art244_double_comma :
    a244.speaks 20260501 law!"Assam, , Meghalaya" = true := by
  decide +kernel

/-- Article 256 ends with a colon where the 1949 text had a full stop. -/
theorem art256_trailing_colon :
    a256.speaks 20260501 law!"necessary for that purpose:" = true := by
  decide +kernel

/-- Article 308 still excludes "the State of Jammu and Kashmir" in 2026. -/
theorem art308_stale_jk :
    a308.speaks 20260501 law!"the State of Jammu and Kashmir" = true := by
  decide +kernel

end Vidhan.Contradictions
