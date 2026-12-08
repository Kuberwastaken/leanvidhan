import Leanvidhan.Kernel.Cite
/-!
# Any other law

    statute ita156 "Income-tax Act, 2025, s. 156(2)" at 20260401
      source "https://egazette.gov.in/WriteReadData/2025/265620.pdf" page 186 sha "7acfb16f..."
      text "Where the total income of ..."

enters a piece of law: its words, the day they came into force, and where they were read. From then on it is an `Article` like those of the
Constitution. It can be quoted with `cite`, searched, asked about on a date, and amended by a `bill`.

The words are as good as whoever copied them. The source line is there so that anyone can check.
-/
open Lean Elab Command

namespace Vidhan

structure SourceNote where
  url : String
  page : Nat
  sha : String
  deriving Repr, Inhabited

structure StatuteRecord where
  name : Name
  title : String
  day : Nat
  source : SourceNote
  deriving Inhabited

initialize statuteExt : SimplePersistentEnvExtension StatuteRecord (Array StatuteRecord) ←
  registerSimplePersistentEnvExtension { addEntryFn := Array.push, addImportedFn := fun xs => xs.foldl (· ++ ·) #[] }

syntax (docComment)? "statute " ident str " at " num ppLine &"source " str &" page " num &" sha " str ppLine &"text " str : command

elab_rules : command
  | `($[$doc:docComment]? statute $n $t at $d source $u page $p sha $h text $w) => do
    elabCommand (← `($[$doc:docComment]? def $n : Article where
      id := $t
      title := $t
      part := ""
      adopted := none
      edits := [⟨.instrument $t, "", $d, .create (law!$w)⟩]
      today := some (law!$w)))
    modifyEnv (statuteExt.addEntry · { name := (← getCurrNamespace) ++ n.getId, title := t.getString, day := d.getNat, source := ⟨u.getString, p.getNat, h.getString⟩ })

end Vidhan
