#!/bin/zsh
# From A. Run one process tree at a time, with capped threads and separate exit status.
set -u
. ../theory.env
if (( $# == 0 )); then set -- terms picture primary flux old_laurent gauge check cover charge loops symmetry data verify audit; fi
for name in "$@"; do
    base=results/phys2_$name
    printf 'pending\n' > "$base.exit"
    /usr/bin/time -l /bin/zsh -c '
        program="scripts/phys2_$1.py"
        if [[ $1 == old_laurent ]]; then program=scripts/phys_laurent.py; fi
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
