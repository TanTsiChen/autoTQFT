#!/usr/bin/env sh
# Generate and check based-ring fixture theorems in one disposable directory.
# Theorems retain their kernel/native_decide trust scope; this is not a
# category-verification or project-wide release gate.
set -eu
here="$(cd "$(dirname "$0")" && pwd)"          # prototype/lean
cd "$here"
export PYTHONPATH="$here/.."
certs=$(mktemp -d "${AUTOTQFT_WORK:-${TMPDIR:-/tmp}}/autotqft-lean-certs.XXXXXX")
cleanup() {
  status=$?
  if [ "$status" -eq 0 ]; then
    rm -rf "$certs"
  else
    printf 'Lean check did not complete; generated inputs retained at %s\n' "$certs" >&2
  fi
}
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM
lake build
for f in ../fixtures/*.json; do
  [ -f "$f" ] || continue
  "${AUTOTQFT_PYTHON:-python3}" -B ../gen_lean_cert.py "$f" "$certs" >/dev/null
done
n=0
for c in "$certs"/*.lean; do
  [ -f "$c" ] || continue
  lake env lean "$c"
  n=$((n + 1))
done
[ "$n" -gt 0 ] || { echo 'No based-ring theorem was generated or checked' >&2; exit 1; }
echo "Lean: $n generated based-ring theorems checked; no category or release claim"
