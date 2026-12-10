#!/usr/bin/env bash
# Nothing assumed: no sorry, no native code in proofs, no new axioms; and every Part's history theorem is there.
set -e
cd "$(dirname "$0")/.."
bad=$(grep -rnE '\bsorry\b|native_decide|^axiom |@\[extern' Leanvidhan Leanvidhan.lean || true)
[ -z "$bad" ] || { echo "$bad"; exit 1; }
# implemented_by in two places only: the elaborator that finds a quotation, which the kernel re-checks, and the linter, which proves nothing
[ "$(grep -rln 'implemented_by' Leanvidhan | sort | tr '\n' ' ')" = "Leanvidhan/Kernel/Cite.lean Leanvidhan/Lang/Lint.lean " ] || { echo "unexpected implemented_by"; exit 1; }
for f in Leanvidhan/Const/*.lean; do
  grep -q '_ok : .*all Article.ok = true := by decide +kernel' "$f" && grep -q '_accounted : ' "$f" || { echo "no theorem in $f"; exit 1; }
done
out=$(lake env lean Audit.lean)
echo "$out"
extra=$(echo "$out" | tr '\n' ' ' | grep -oE '\[[^]]*\]' | tr -d '[] ' | tr ',' '\n' | sort -u | grep -vE '^(propext|Classical\.choice|Quot\.sound)?$' || true)
[ -z "$extra" ] || { echo "unexpected axioms: $extra"; exit 1; }
echo "audit passed"
