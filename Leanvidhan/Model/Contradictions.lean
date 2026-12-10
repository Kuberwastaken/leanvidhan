import Leanvidhan.Kernel.Search
import Leanvidhan.Const.PartIXB
import Leanvidhan.Const.PartX
import Leanvidhan.Const.PartXI
import Leanvidhan.Const.PartXIV
import Leanvidhan.Const.PartXVI
/-!
# Faults in the 2026 text, proved

Kernel proofs for faults that were noted by reading: the words are in the text as printed.
-/

namespace Vidhan.Contradictions

/-! ## Article 334A: two duration rules for the same reservation -/

/-- Clause (1) ends women's reservation after fifteen years, while clause (2) continues it until Parliament decides by law. -/
theorem art334A_two_rules :
    a334A.speaks 20260501 law!"shall cease to have effect on the expiration of a period of fifteen years" = true ∧
    a334A.speaks 20260501 law!"shall continue till such date as the Parliament may by law determine" = true := by
  decide +kernel

/-! ## Broken grammar and stale status in the 2026 text -/

/-- Article 243ZS omits the verb "have effect" before "as if the references". -/
theorem art243ZS_missing_verb :
    a243ZS.speaks 20260501 law!"having no Legislative Assembly as if" = true := by
  decide +kernel

/-- Article 244 keeps a double comma ", ," left over from stacked amendments. -/
theorem art244_double_comma :
    a244.speaks 20260501 law!"Assam, , Meghalaya" = true := by
  decide +kernel

/-- Article 256 ends with a colon, and nothing follows it. -/
theorem art256_trailing_colon :
    a256.speaks 20260501 law!"necessary for that purpose:" = true := by
  decide +kernel

/-- Article 308 still excludes "the State of Jammu and Kashmir" in 2026. -/
theorem art308_stale_jk :
    a308.speaks 20260501 law!"the State of Jammu and Kashmir" = true := by
  decide +kernel

end Vidhan.Contradictions
