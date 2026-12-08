#!/usr/bin/env bash
# Compile one module with plain `lean` (lake is slow to start on some laptops).
#   tools/lean.sh Leanvidhan/Kernel/Text.lean ...
set -e
cd "$(dirname "$0")/.."
V=$(sed 's/.*://' lean-toolchain | tr -d '\r\n')
export LEAN_PATH=build/lib
for f in "$@"; do
  o="build/lib/${f%.lean}.olean"; mkdir -p "$(dirname "$o")"
  elan run "leanprover/lean4:$V" lean "$f" -o "$o" || { echo "FAILED $f"; exit 1; }
done
