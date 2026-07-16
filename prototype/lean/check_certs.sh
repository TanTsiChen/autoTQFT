#!/usr/bin/env sh
# Regenerate every E4 certificate from its fixture and check it against the
# audited kernel. A green run IS the E4 evidence: each machine-generated theorem
# type-checks, so each based-ring presentation reaches VERIFIED (or a certified
# refutation). No candidate is hand-written in Lean.
set -eu
here="$(cd "$(dirname "$0")" && pwd)"          # prototype/lean
cd "$here"
lake build >/dev/null
rm -rf certs
for f in ../fixtures/*.json; do
  python3 ../gen_lean_cert.py "$f" >/dev/null
done
n=0
for c in certs/*.lean; do
  lake env lean "$c"
  n=$((n + 1))
done
echo "E4: $n generated certificates check against the kernel"
