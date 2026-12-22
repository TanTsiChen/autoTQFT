#!/bin/zsh
# From A. Run one process tree at a time, with capped threads and separate exit status.
set -u
. ../theory.env
if (( $# == 0 )); then set -- model words check disk half coverhalf cover symmetry data verify audit docs; fi
for name in "$@"; do
    base=results/phys3_$name
    printf 'pending\n' > "$base.exit"
    /usr/bin/time -l /bin/zsh -c '
        program="scripts/phys3_$1.py"
        case "$1" in cover|symmetry|data) program="scripts/phys2_$1.py" ;; esac
        "$AUTOTQFT_PYTHON" -B "$program"
        ret=$?
        printf "%s\n" "$ret" > "$2.exit"
        exit "$ret"
    ' task "$name" "$base" >"$base.log" 2>"$base.time"
    rc=$?
    ret=$(cat "$base.exit")
    cat "$base.time"
    [[ $ret == 0 ]] || { tail "$base.log"; exit 1; }
    if [[ $rc != 0 ]] && ! grep -q 'kern.clockrate: Operation not permitted' "$base.time"; then exit "$rc"; fi
    tail -5 "$base.log"
done
