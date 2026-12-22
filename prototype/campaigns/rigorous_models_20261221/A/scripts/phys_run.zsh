#!/bin/zsh
# Run from A. Keep the script status separate from Darwin time's sysctl status.
set -u
. ../theory.env
printf 'job\tpython_status\ttime_status\n' >results/phys_replay.tsv
for name in terms moments category local laurent geometry data audit; do
    base=results/phys_$name
    printf 'pending\n' > "$base.exit"
    /usr/bin/time -l /bin/zsh -c '
        "$AUTOTQFT_PYTHON" -B "scripts/phys_$1.py"
        ret=$?
        printf "%s\n" "$ret" > "$2.exit"
        exit "$ret"
    ' task "$name" "$base" >"$base.log" 2>"$base.time"
    rc=$?
    ret=$(cat "$base.exit")
    printf '%s\t%s\t%s\n' "$name" "$ret" "$rc" >>results/phys_replay.tsv
    cat "$base.time"
    [[ $ret == 0 ]] || exit 1
    if [[ $rc != 0 ]] && ! grep -q 'kern.clockrate: Operation not permitted' "$base.time"; then exit "$rc"; fi
    tail -4 "$base.log"
done
