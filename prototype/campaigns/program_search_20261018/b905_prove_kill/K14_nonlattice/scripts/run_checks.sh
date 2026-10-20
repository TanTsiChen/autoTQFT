#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
source "$HOME/miniforge3/etc/profile.d/conda.sh"
conda activate instrMCPdev

if [[ "${1:-}" == "--full" ]]; then
    python scripts/resource_guard.py scripts/affine_screen.py > results/affine_screen_run.log
    python scripts/resource_guard.py scripts/ternary_orbifolds.py > results/ternary_codes_run.log
    unset K14_RESUME_INDEX
    export DYLD_FALLBACK_LIBRARY_PATH="/opt/homebrew/lib:/usr/lib:$CONDA_PREFIX/lib"
    ../K1/gap/bin/gap -A -q -b -l ../K1/gap/share/gap \
        -m 64m -o 1536m -K 2048m scripts/ternary_rank_bounds.g \
        > results/gap_run.log 2>&1
    # GAP can return zero after an interactive error; reject such a log.
    if rg -q '^Error,|pre-set memory limit|user interrupt' results/gap_run.log; then
        cat results/gap_run.log
        exit 1
    fi
    ../K1/gap/bin/gap -A -q -b -l ../K1/gap/share/gap \
        -m 64m -o 1536m -K 2048m scripts/round2_affine_outer.g \
        > results/round2_affine_outer.log 2>&1
    if rg -q '^Error,|pre-set memory limit|user interrupt' results/round2_affine_outer.log; then
        cat results/round2_affine_outer.log
        exit 1
    fi
    python scripts/resource_guard.py scripts/round3_d4_models.py
    python scripts/resource_guard.py scripts/round3_torus_outer.py
    python scripts/resource_guard.py scripts/round3_module_outer.py
    ../K1/gap/bin/gap -A -q -b -l ../K1/gap/share/gap \
        -m 64m -o 1536m -K 2048m scripts/round3_outer.g \
        > results/round3_outer.log 2>&1
    if rg -q '^Error,|pre-set memory limit|user interrupt' results/round3_outer.log; then
        cat results/round3_outer.log
        exit 1
    fi
    python scripts/resource_guard.py scripts/round3_rank20_probe.py
    python scripts/resource_guard.py scripts/round3_lift_probe.py
    python scripts/resource_guard.py scripts/round3_lift_solve.py
fi
python scripts/resource_guard.py scripts/affine_module_checks.py
python scripts/resource_guard.py scripts/round2_symplectic.py
python scripts/resource_guard.py scripts/round2_c2.py
python scripts/resource_guard.py scripts/round2_d4_frontier.py
python scripts/resource_guard.py scripts/verify_certificates.py
python scripts/resource_guard.py scripts/round3_glue.py
python scripts/resource_guard.py scripts/round3_inner_verify.py
python scripts/resource_guard.py scripts/round3_outer_bounds.py
python scripts/resource_guard.py scripts/round3_rank20_verify.py
python scripts/resource_guard.py scripts/round3_next_families.py
python scripts/resource_guard.py scripts/round4_outer_probe.py > results/round4_outer_probe.log
python scripts/resource_guard.py scripts/round4_frontier_verify.py
python scripts/resource_guard.py scripts/round4_continuation.py
python scripts/resource_guard.py scripts/round5_compensated.py
python scripts/resource_guard.py scripts/round5_compensated_verify.py
python scripts/resource_guard.py scripts/round5_e8_absorption.py
python scripts/resource_guard.py scripts/round5_inner_bound.py
python scripts/resource_guard.py scripts/round5_continuation.py
python scripts/resource_guard.py scripts/round6_gap.py
python scripts/resource_guard.py scripts/round6_cartan.py
python scripts/resource_guard.py scripts/round6_outer.py
python scripts/resource_guard.py scripts/round6_complement_outer.py
python scripts/resource_guard.py scripts/round6_complement_enum.py
python scripts/resource_guard.py scripts/round6_nontoral_probe.py
python scripts/resource_guard.py scripts/round6_continuation.py
python scripts/resource_guard.py scripts/round6_rank18.py
python scripts/resource_guard.py scripts/round6_verify.py
python scripts/resource_guard.py scripts/round7_quantum_bound.py
python scripts/resource_guard.py scripts/round7_verify.py
python scripts/resource_guard.py scripts/round7_c4_extensions.py
python scripts/resource_guard.py scripts/round7_extensions_verify.py
