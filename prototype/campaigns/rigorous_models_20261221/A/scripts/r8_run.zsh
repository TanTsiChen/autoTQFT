#!/bin/zsh
set -u
. ../theory.env
if (( $# == 0 )); then
    set -- build pairs check pairs_check gap sharp upper cross termwise category screen audit
fi
if [[ ! -s results/r8_replay.tsv ]]; then
    printf 'script\tpython_status\ttimer_status\n' > results/r8_replay.tsv
fi
for name in "$@"; do
    base=results/r8_${name}
    printf pending > "$base.exit"
    /usr/bin/time -l /bin/zsh -c '
        "$AUTOTQFT_PYTHON" -B "scripts/r8_$1.py"
        ret=$?
        printf "%d\n" "$ret" > "$2.exit"
        exit "$ret"
    ' timed "$name" "$base" > "$base.log" 2> "$base.time"
    rc=$?
    ret=$(cat "$base.exit")
    cat "$base.time"
    [[ $ret == 0 ]] || exit 1
    if [[ $rc != 0 ]] && ! grep -q 'kern.clockrate: Operation not permitted' "$base.time"; then exit "$rc"; fi
    printf '%s\t%s\t%s\n' "$name" "$ret" "$rc" >> results/r8_replay.tsv
    tail -5 "$base.log"
done
