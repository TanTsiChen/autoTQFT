#!/bin/zsh
# Run from A. The Darwin sandbox can deny the clock-rate read after child exit.
set -eu
. ../theory.env
name=$1
tag=$2
shift 2
base=results/phys17_$tag
printf 'pending\n' > "$base.exit"
rc=0
/usr/bin/time -l /bin/zsh -c '
    base=$1
    shift
    "$AUTOTQFT_PYTHON" -B "$@"
    rc=$?
    printf "%s\n" "$rc" > "$base.exit"
    exit "$rc"
' task "$base" "scripts/phys17_${name}.py" "$@" > "$base.log" 2> "$base.time" || rc=$?
cat "$base.time"
[[ $(cat "$base.exit") == 0 ]] || { tail "$base.log"; exit 1; }
if [[ $rc != 0 ]] && ! grep -q 'kern.clockrate: Operation not permitted' "$base.time"; then exit "$rc"; fi
tail -3 "$base.log"
