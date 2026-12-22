#!/bin/sh
. ../theory.env || exit 1
mkdir -p results/r4
if [ "$#" -eq 0 ]; then
    set -- c57_symbols c57_verify c57_mirror c57_independent c57_variant c57_local c57_fibers c57_open c57_paths c57_sew c57_gap c57_bound c57_ribbon c57_scope r4_lit_audit r4_audit
fi
for check in "$@"
do
    dest=results/r4/$check
    /usr/bin/time -l sh -c '"$AUTOTQFT_PYTHON" -B "$1" && printf "child completed\n" >&2' r4 "scripts/$check.py" >"$dest.txt" 2>"$dest.time"
    status=$?
    if ! grep -qx 'child completed' "$dest.time" || [ ! -s "$dest.txt" ]; then
        cat "$dest.time" >&2
        exit 1
    fi
    if [ "$status" -ne 0 ] && ! grep -q 'sysctl kern.clockrate' "$dest.time"; then
        cat "$dest.time" >&2
        exit 1
    fi
    echo "$check"
    grep -E 'peak RSS| real ' "$dest.time"
done
