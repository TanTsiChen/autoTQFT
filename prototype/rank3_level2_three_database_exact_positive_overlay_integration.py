#!/usr/bin/env python3
"""Default-unrun integration for the inactive rank-three level-two overlay.

The current registration intentionally fails before any scientific input or
output path is opened.  A future activation must preserve this gate, consume
the exact real action dossier and sealed level-two theorem execution, and keep
the four occurrence pairs content-bound.
"""

from __future__ import annotations

import argparse

import rank3_level2_three_database_exact_positive_overlay as OVERLAY


IMPORTED_REPO = OVERLAY.REPO

_PRODUCTION_REQUIRE_ACTIVATION = OVERLAY.require_activated_registration
_PRODUCTION_APPLY = OVERLAY.apply_exact_positive_overlay
_PRODUCTION_VALIDATE_RESULT = OVERLAY.validate_result
_PRODUCTION_VALIDATE_EXECUTION = OVERLAY.validate_execution
_PRODUCTION_CALLPOINTS = (
    _PRODUCTION_REQUIRE_ACTIVATION,
    _PRODUCTION_APPLY,
    _PRODUCTION_VALIDATE_RESULT,
    _PRODUCTION_VALIDATE_EXECUTION,
)


class Rank3Level2ExactPositiveOverlayIntegrationRejected(ValueError):
    """The default-unrun integration request is malformed."""


def _require_production_callpoints(_expected=_PRODUCTION_CALLPOINTS) -> None:
    current = (
        OVERLAY.require_activated_registration,
        OVERLAY.apply_exact_positive_overlay,
        OVERLAY.validate_result,
        OVERLAY.validate_execution,
    )
    aliases = (
        _PRODUCTION_REQUIRE_ACTIVATION,
        _PRODUCTION_APPLY,
        _PRODUCTION_VALIDATE_RESULT,
        _PRODUCTION_VALIDATE_EXECUTION,
    )
    if (
            len(current) != len(_expected) or
            len(aliases) != len(_expected) or
            any(actual is not expected for actual, expected in zip(
                current, _expected)) or
            any(alias is not expected for alias, expected in zip(
                aliases, _expected))):
        raise OVERLAY.Rank3Level2ExactPositiveOverlayUnavailable(
            "inactive rank-three level-two integration binding changed")


def run_integration(
        *, base_action_dossier_path, candidate_result_path,
        reference_scope_path, theorem_execution, output_path,
        repo=IMPORTED_REPO):
    """Remain unavailable before inspecting any supplied runtime value."""
    _require_production_callpoints()
    _PRODUCTION_REQUIRE_ACTIVATION(repo=repo)
    execution = _PRODUCTION_APPLY(
        base_action_dossier_path=base_action_dossier_path,
        candidate_result_path=candidate_result_path,
        reference_scope_path=reference_scope_path,
        theorem_execution=theorem_execution,
        output_path=output_path,
        repo=repo)
    _PRODUCTION_VALIDATE_EXECUTION(
        execution,
        base_action_dossier_path=base_action_dossier_path,
        candidate_result_path=candidate_result_path,
        reference_scope_path=reference_scope_path,
        theorem_execution=theorem_execution,
        repo=repo)
    return execution


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=(
        "run the future rank-three A1 level-two exact-positive overlay"))
    parser.add_argument("--base-action-dossier", required=True)
    parser.add_argument("--candidate-result", required=True)
    parser.add_argument("--reference-scope", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--repo", default=IMPORTED_REPO)
    parser.add_argument(
        "--run-real-rank3-level2-overlay", action="store_true")
    arguments = parser.parse_args(argv)
    if not arguments.run_real_rank3_level2_overlay:
        raise Rank3Level2ExactPositiveOverlayIntegrationRejected(
            "real rank-three level-two overlay requires its explicit flag")
    _require_production_callpoints()

    # This is deliberately before any path normalization, open, output
    # creation, or theorem/C7 orchestration.  It is typed-unavailable now.
    _PRODUCTION_REQUIRE_ACTIVATION(repo=arguments.repo)
    raise AssertionError("inactive overlay integration returned")


if __name__ == "__main__":
    raise SystemExit(main())
