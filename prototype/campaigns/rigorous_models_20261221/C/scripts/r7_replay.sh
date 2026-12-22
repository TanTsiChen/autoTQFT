#!/bin/sh
set -eu
. ../theory.env
for script in c98_cell c98_diagram c98_local_reader c98_strip c98_bounds c98_certificate c98_spectral_reader c98_cocycle c98_recouple c98_reader c98_identify c98_ribbon c108_handles r7_lit_audit r7_audit; do
    printf '%s\n' "$script"
    sh scripts/r7_job.sh "$script" "$script"
done
