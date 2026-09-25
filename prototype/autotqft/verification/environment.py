"""Source-blind environment boundary shared by exact verification stages."""

from __future__ import annotations

import os


EXTERNAL_SOURCE_ENVIRONMENT = frozenset({
    "AUTOTQFT_EXTERNAL_DB_ROOT",
    "ANYONWIKI_DIR",
    "GANNONHOEHN_DIR",
    "KAC_ARCHIVE",
    "KAC_BIN",
    "KAC_SOURCE_CAPTURE",
    "KAC_VALIDATION_DERIVED",
})
PRIOR_PRODUCT_ENVIRONMENT = frozenset({"KB_DIR"})
# Candidate-search controls are not inputs to an ordinary exact verification.
# Keep diagnostic output, runtime selection and operational thread/time controls.
THEORY_CONTROL_ENVIRONMENT = frozenset({
    "AUTOTQFT_C4_BOUNDED_GB",
    "AUTOTQFT_C4_BOUNDED_STAGE_BUDGET",
    "AUTOTQFT_C4_CANDIDATE_SEARCH",
    "AUTOTQFT_C4_CANDIDATE_WINDOW",
    "AUTOTQFT_C4_CANDIDATE_WINDOW_MIN_GENERATORS",
    "AUTOTQFT_C4_CERTIFICATE_FIRST",
    "AUTOTQFT_C4_EXACT_GB",
    "AUTOTQFT_C4_EXACT_PROBE_BUDGET",
    "AUTOTQFT_C4_GAUGE_BASIS",
    "AUTOTQFT_C4_GAUGE_COMPLEMENT",
    "AUTOTQFT_C4_GENERATOR_CORE",
    "AUTOTQFT_C4_GENERATOR_CORE_THRESHOLD",
    "AUTOTQFT_C4_SLICE_DEGREE_BOUNDS",
    "AUTOTQFT_C4_STRATA_COVER",
    "AUTOTQFT_C4_STRATA_DEGREE_BOUNDS",
    "AUTOTQFT_C4_STRATA_GAUGE",
    "AUTOTQFT_C4_TORIC_EXACT_PROBE_BUDGET",
    "AUTOTQFT_C4_TORIC_FULL_DETERMINANT",
    "AUTOTQFT_C4_TORIC_MAX_BRANCH_VARIABLES",
    "AUTOTQFT_C4_UNBOUNDED_FALLBACK",
    "AUTOTQFT_C4_WITNESS_SMAX",
    "AUTOTQFT_CAMPAIGN_IDENTITY",
    "AUTOTQFT_CAMPAIGN_OPERATIONAL",
    "AUTOTQFT_PENTAGON_ENGINE",
    "AUTOTQFT_PENTAGON_PRESOLVE",
    "AUTOTQFT_PRESOLVE_BUDGET",
    "AUTOTQFT_PRESOLVE_FALLBACK_MAX_POPS",
    "AUTOTQFT_PRESOLVE_MAX_POPS",
    "AUTOTQFT_PRESOLVE_STATS_ONLY",
    "AUTOTQFT_PRESOLVE_UNITS",
    "AUTOTQFT_REPLAY_ID",
})


def scrub_source_blind(environment=None):
    """Remove external-source, prior-product, and theory-control inputs."""
    clean = dict(os.environ if environment is None else environment)
    forbidden = (
        EXTERNAL_SOURCE_ENVIRONMENT |
        PRIOR_PRODUCT_ENVIRONMENT |
        THEORY_CONTROL_ENVIRONMENT)
    for name in forbidden:
        clean.pop(name, None)
    return clean
