#!/bin/sh
# Run from C. Save the child's exit code separately from Darwin time.
set -eu
. ../theory.env
dest=results/r23/$1
shift
rc=0
/usr/bin/time -l sh -c '
  status_file="$1"
  shift
  "$@"
  status=$?
  printf "%s\n" "$status" > "$status_file"
  exit "$status"
' timed_check "$dest.status" "$AUTOTQFT_PYTHON" -B "$@" >"$dest.txt" 2>"$dest.time" || rc=$?
cat "$dest.txt" "$dest.time"
test "$rc" -eq 0 || grep -q 'time: sysctl kern.clockrate' "$dest.time"
test "$(cat "$dest.status")" = 0
test -s "$dest.txt"
