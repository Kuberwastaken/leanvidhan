import Leanvidhan.Kernel.Text
/-!
# Articles, amendments and the passage of time

An article is the text adopted in 1949 (if it existed then), a list of dated
edits, and the text the Legislative Department prints today. `Article.ok` runs
the edits and asks whether they lead from the first to the last. Each edit must
find the exact words it claims to remove, in the place it claims to find them.

Days are numbers written yyyymmdd, so 20 June 1979 is `19790620` and comparing
days is comparing numbers.
-/

namespace Vidhan

abbrev Day := Nat

/-- 26 January 1950, when the Constitution came into force (article 394). -/
def commencement : Day := 19500126
/-- The edition every article is compared with: "as on 1st May, 2026". -/
def edition : Day := 20260501

/-- What made a change. -/
inductive Source where
  /-- The Constitution (N-th Amendment) Act -/
  | amendment (n : Nat)
  /-- An ordinary Act or Presidential Order that changes the text under a power the Constitution gives -/
  | instrument (name : String)
  /-- The print gives back older words after a court struck down the Act that replaced them -/
  | court (name : String)
  /-- Nothing in the law explains it: today's print simply differs -/
  | print
  deriving Repr, DecidableEq

inductive Op where
  | create (new : Text)
  | splice (pos : Nat) (old new : Text)
  | omit
  deriving Repr, DecidableEq

structure Edit where
  source : Source
  sec : String
  day : Day
  op : Op
  deriving Repr

/-- Apply one edit. The outer `none` means the edit does not fit the text it was given. -/
def Op.run : Op → Option Text → Option (Option Text)
  | .create new, none => bif Nat.blt new.code (256 ^ new.len) then some (some new) else none
  | .splice i old new, some t =>
    bif t.has i old && Nat.blt new.code (256 ^ new.len) then some (some (t.splice i old.len new)) else none
  | .omit, some _ => some none
  | _, _ => none

/-- An accepted splice really does replace `old` by `new` and touches nothing else. -/
theorem Op.run_splice {i : Nat} {old new t u : Text} (h : (Op.splice i old new).run (some t) = some (some u)) :
    (t.bytes.drop i).take old.len = old.bytes ∧
    u.bytes = t.bytes.take i ++ new.bytes ++ t.bytes.drop (i + old.len) := by
  cases hb : (t.has i old && Nat.blt new.code (256 ^ new.len)) with
  | false => simp [Op.run, hb] at h
  | true =>
    simp only [Op.run, hb, Bool.cond_true, Option.some.injEq] at h
    rw [Bool.and_eq_true] at hb
    subst h
    refine ⟨Text.has_sound hb.1, Text.splice_bytes ?_ (Nat.le_of_ble_eq_true hb.2)⟩
    have h1 := hb.1
    simp only [Text.has, Bool.and_eq_true] at h1
    exact Nat.le_of_ble_eq_true h1.1

structure Article where
  id : String
  title : String
  part : String
  adopted : Option Text
  edits : List Edit
  today : Option Text

/-- Run edits in order, each no earlier than the last. -/
def replay : List Edit → Day → Option Text → Option (Option Text)
  | [], _, t => some t
  | e :: es, d, t => bif Nat.ble d e.day then (match e.op.run t with | some u => replay es e.day u | none => none) else none

def sameText : Option Text → Option Text → Bool
  | none, none => true
  | some a, some b => Nat.beq a.len b.len && Nat.beq a.code b.code
  | _, _ => false

theorem sameText_eq {a b : Option Text} (h : sameText a b = true) : a = b := by
  cases a <;> cases b <;> simp_all [sameText]
  rename_i a b
  cases a; cases b
  simp_all

namespace Article

/-- 1949 text + every edit = today's print. -/
def ok (a : Article) : Bool :=
  match replay a.edits 0 a.adopted with
  | some t => sameText t a.today
  | none => false

theorem ok_sound {a : Article} (h : a.ok = true) : replay a.edits 0 a.adopted = some a.today := by
  unfold ok at h
  split at h
  · rename_i t ht; rw [ht, sameText_eq h]
  · cases h

/-- The edits in force by the end of a day. -/
def upTo (a : Article) (d : Day) : List Edit := a.edits.filter (fun e => Nat.ble e.day d)

/-- The words of the article on a given day; `none` if there was no such article. -/
def on (a : Article) (d : Day) : Option Text := (replay (a.upTo d) 0 a.adopted).getD none

/-- Once the last edit is made, the article reads as it does today. -/
theorem on_of_settled {a : Article} {d : Day} (h : a.ok = true) (hd : ∀ e ∈ a.edits, e.day ≤ d) : a.on d = a.today := by
  have : a.upTo d = a.edits := by
    unfold upTo
    rw [List.filter_eq_self]
    intro e he
    exact Nat.ble_eq_true_of_le (hd e he)
  unfold on
  rw [this, ok_sound h]; rfl

/-- Before the first edit, the article reads as adopted. -/
theorem on_of_untouched {a : Article} {d : Day} (hd : ∀ e ∈ a.edits, d < e.day) : a.on d = a.adopted := by
  have : a.upTo d = [] := by
    unfold upTo
    rw [List.filter_eq_nil_iff]
    intro e he hb
    exact absurd (Nat.le_of_ble_eq_true hb) (Nat.not_le_of_lt (hd e he))
  unfold on
  rw [this]; rfl

/-- Changed at some time, yet today word for word what it was in 1949. -/
def thereAndBack (a : Article) : Bool := !a.edits.isEmpty && sameText a.adopted a.today && a.adopted.isSome

end Article

/-! ## Who wrote each word

`blame` follows every run of bytes back to where it came from: source `0` is the
text of 1949, source `k+1` is the `k`-th edit. -/

structure Run where
  src : Nat
  pos : Nat
  len : Nat
  deriving Repr, DecidableEq

def takeRuns : Nat → List Run → List Run
  | 0, _ => []
  | _, [] => []
  | n, r :: rs => bif Nat.ble r.len n then r :: takeRuns (n - r.len) rs else [⟨r.src, r.pos, n⟩]

def dropRuns : Nat → List Run → List Run
  | 0, rs => rs
  | _, [] => []
  | n, r :: rs => bif Nat.ble r.len n then dropRuns (n - r.len) rs else ⟨r.src, r.pos + n, r.len - n⟩ :: rs

def blameGo : List Edit → Nat → List Run → List Run
  | [], _, rs => rs
  | e :: es, k, rs =>
    match e.op with
    | .create new => blameGo es (k + 1) [⟨k, 0, new.len⟩]
    | .splice i old new =>
      blameGo es (k + 1) (takeRuns i rs ++ (bif Nat.beq new.len 0 then [] else [⟨k, 0, new.len⟩]) ++ dropRuns (i + old.len) rs)
    | .omit => blameGo es (k + 1) []

def Article.blame (a : Article) : List Run :=
  blameGo a.edits 1 (match a.adopted with | some t => [⟨0, 0, t.len⟩] | none => [])

def Edit.new (e : Edit) : Text := match e.op with | .create t => t | .splice _ _ t => t | .omit => Text.empty

def nthNew : List Edit → Nat → Text
  | [], _ => Text.empty
  | e :: _, 0 => e.new
  | _ :: es, k + 1 => nthNew es k

/-- The words a run points at. -/
def Article.fetch (a : Article) (r : Run) : Text :=
  match r.src with
  | 0 => (a.adopted.getD Text.empty).slice r.pos r.len
  | k + 1 => (nthNew a.edits k).slice r.pos r.len

def glue : List Text → Text
  | [] => Text.empty
  | t :: ts => let r := glue ts; ⟨t.len + r.len, t.code + 256 ^ t.len * r.code⟩

/-- Every word of today's article is accounted for: the runs, read from their sources and
laid end to end, are today's text. -/
def Article.accounted (a : Article) : Bool := sameText (some (glue (a.blame.map a.fetch))) (some (a.today.getD Text.empty))

/-! ## Quoting an Act

Acts and articles were typeset by different hands, so a quotation is compared
by its letters, digits and parentheses. `fold` does that inside the kernel. -/

def foldByte (b : Nat) : Nat :=
  bif Nat.ble 97 b && Nat.ble b 122 then b
  else bif Nat.ble 65 b && Nat.ble b 90 then b + 32
  else bif Nat.ble 48 b && Nat.ble b 57 then b
  else bif Nat.beq b 40 || Nat.beq b 41 then b else 0

def foldGo : Nat → Nat → Nat → Nat → Nat → Text
  | 0, _, n, _, acc => ⟨n, acc⟩
  | k + 1, c, n, p, acc =>
    bif Nat.beq (foldByte (c % 256)) 0 then foldGo k (c / 256) n p acc
    else foldGo k (c / 256) (n + 1) (p * 256) (acc + p * foldByte (c % 256))

def Text.fold (t : Text) : Text := foldGo t.len t.code 0 1 0

end Vidhan
