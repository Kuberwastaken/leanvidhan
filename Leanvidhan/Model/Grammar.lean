import Leanvidhan.Kernel.Search
import Leanvidhan.Const.PartIXB
import Leanvidhan.Const.PartX
import Leanvidhan.Const.PartXI
/-!
# Broken grammar in the 2026 text, proved

Each fault here is the words themselves, so a theorem that the words are in the text as printed proves the fault.
Faults that need more than the words, such as a rule made stale by a later Act, are graded as readings instead.
-/

namespace Vidhan.Grammar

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

end Vidhan.Grammar
