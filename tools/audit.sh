#!/usr/bin/env bash
# Nothing assumed: no sorry, no native code in proofs, no new axioms; and every Part's history theorem is there.
set -e
cd "$(dirname "$0")/.."
bad=$(grep -rnE '\bsorry\b|native_decide|^axiom |@\[extern' Leanvidhan Leanvidhan.lean || true)
[ -z "$bad" ] || { echo "$bad"; exit 1; }
# one use of implemented_by, in the elaborator that finds a quotation; the kernel re-checks what it finds
[ "$(grep -rln 'implemented_by' Leanvidhan)" = "Leanvidhan/Kernel/Cite.lean" ] || { echo "unexpected implemented_by"; exit 1; }
for f in Leanvidhan/Const/*.lean; do
  grep -q '_ok : .*all Article.ok = true := by decide +kernel' "$f" && grep -q '_accounted : ' "$f" || { echo "no theorem in $f"; exit 1; }
done
if [ -d build/lib ]; then export LEAN_PATH=build/lib; out=$(elan run "leanprover/lean4:$(sed 's/.*://' lean-toolchain | tr -d '\r\n')" lean Audit.lean); else out=$(lake env lean Audit.lean); fi
echo "$out"
extra=$(echo "$out" | tr '\n' ' ' | grep -oE '\[[^]]*\]' | tr -d '[] ' | tr ',' '\n' | sort -u | grep -vE '^(propext|Classical.choice|Quot.sound|)$' || true)
[ -z "$extra" ] || { echo "unexpected axioms: $extra"; exit 1; }
echo "audit passed"
