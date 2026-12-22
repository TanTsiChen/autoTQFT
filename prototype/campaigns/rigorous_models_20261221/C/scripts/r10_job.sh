#!/bin/sh
# Timed single job. Darwin time may exit 1 on the sysctl warning even if its
# command succeeded. Record the wrapped process's status separately.
set -eu
. ../theory.env
tag="$1"
script="$2"
shift 2
dest="results/r10/$tag"
rc=0
/usr/bin/time -l sh -c '
  status_file="$1"
  shift
  "$@"
  status=$?
  printf "%s\n" "$status" > "$status_file"
  exit "$status"
' timed_check "$dest.status" "$AUTOTQFT_PYTHON" -B "scripts/$script.py" "$@" >"$dest.txt" 2>"$dest.time" || rc=$?
cat "$dest.txt" "$dest.time"
test "$rc" -eq 0 || grep -q 'time: sysctl kern.clockrate' "$dest.time"
test "$(cat "$dest.status")" = 0
test -s "$dest.txt" && ! grep -q 'Traceback\|DISPROVED\|INPUT_INVALID\|UNRESOLVED' "$dest.txt" "$dest.time"
