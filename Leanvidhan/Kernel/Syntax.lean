import Lean
import Leanvidhan.Kernel.Text
/-!
`law!"..."` writes a `Text` as its words. The source file stays readable; the
environment holds the number. Encoding splits in halves, so a whole Act is quick.
-/
open Lean Elab Term Meta

namespace Vidhan

partial def encodeBytes (b : ByteArray) (lo hi : Nat) : Nat :=
  if hi ≤ lo then 0
  else if hi = lo + 1 then (b.get! lo).toNat
  else
    let mid := (lo + hi) / 2
    encodeBytes b lo mid + (encodeBytes b mid hi) <<< (8 * (mid - lo))

def mkText (s : String) : Text := let b := s.toUTF8; ⟨b.size, encodeBytes b 0 b.size⟩

def textExpr (t : Text) : Expr := mkApp2 (mkConst ``Text.mk) (mkRawNatLit' t.len) (mkRawNatLit' t.code)
where mkRawNatLit' (n : Nat) : Expr := mkNatLit n

elab:max "law!" s:str : term => return textExpr (mkText s.getString)

end Vidhan
