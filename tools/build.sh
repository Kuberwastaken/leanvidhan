#!/usr/bin/env bash
# Build everything with plain `lean`, in dependency order, skipping what is up to date. `lake build` does the same job.
cd "$(dirname "$0")/.."
export LEAN_PATH=build/lib
V=$(sed 's/.*://' lean-toolchain | tr -d '\r\n')
one() { f=$1; o="build/lib/${f%.lean}.olean"; mkdir -p "$(dirname "$o")"
  [ "$o" -nt "$f" ] && { [ -z "$2" ] || [ "$o" -nt "$2" ]; } && return 0
  elan run "leanprover/lean4:$V" lean "$f" -o "$o" || { echo "FAILED $f"; return 1; }; }
export -f one; export V
K=build/lib/Leanvidhan/Kernel/Cite.olean
for f in Text Syntax History Cite Search; do one Leanvidhan/Kernel/$f.lean || exit 1; done
ls Leanvidhan/Const/*.lean | xargs -P ${JOBS:-3} -I{} bash -c 'one {} build/lib/Leanvidhan/Kernel/History.olean' || exit 1
one Leanvidhan/Const.lean || exit 1
ls Leanvidhan/Acts/*.lean 2>/dev/null | xargs -P ${JOBS:-3} -I{} bash -c 'one {} build/lib/Leanvidhan/Const.olean' || exit 1
one Leanvidhan/Acts.lean || exit 1
one Leanvidhan/Refs.lean build/lib/Leanvidhan/Const.olean || exit 1
for f in Emergency Amendment President Parliament Speech Federation Restored; do one Leanvidhan/Model/$f.lean build/lib/Leanvidhan/Const.olean || exit 1; done
one Leanvidhan/Findings.lean build/lib/Leanvidhan/Const.olean || exit 1
echo "all layers built"
