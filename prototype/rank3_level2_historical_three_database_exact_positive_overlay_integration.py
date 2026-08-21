#!/usr/bin/env python3
"""Default-unrun connected harness for the historical rank-three overlay.

``run_integration`` is the narrow same-process handoff for a future real C7
run: it consumes the sealed theorem execution directly and never serializes
that authority.  The CLI remains unavailable because no command-line value
can stand in for that process-local causal parent.
"""

from __future__ import annotations

import argparse

import rank3_level2_historical_three_database_exact_positive_overlay as \
    OVERLAY


IMPORTED_REPO = OVERLAY.REPO


class Rank3Level2HistoricalOverlayIntegrationRejected(ValueError):
    """The connected integration request is malformed."""


class Rank3Level2HistoricalOverlayIntegrationUnavailable(RuntimeError):
    """A same-process sealed theorem execution is unavailable."""


_PRODUCTION_OVERLAY_GUARD = OVERLAY._require_production_callpoints
_PRODUCTION_APPLY = OVERLAY.apply_sparse_exact_positive_overlay
_PRODUCTION_VALIDATE_EXECUTION = OVERLAY.validate_execution
_PRODUCTION_EXECUTION_DOCUMENT = OVERLAY.execution_document
_PRODUCTION_VALIDATE_RESULT = OVERLAY.validate_result
_PRODUCTION_EXECUTION_TYPE = OVERLAY.Rank3Level2HistoricalOverlayExecution
_PRODUCTION_CAPABILITY_AUTHORITY = OVERLAY.CAPABILITY_AUTHORITY
_PRODUCTION_FALSE_AUTHORITIES = OVERLAY._FALSE_AUTHORITIES
_PRODUCTION_CALLPOINTS = (
    _PRODUCTION_OVERLAY_GUARD,
    _PRODUCTION_APPLY,
    _PRODUCTION_VALIDATE_EXECUTION,
    _PRODUCTION_EXECUTION_DOCUMENT,
    _PRODUCTION_VALIDATE_RESULT,
    _PRODUCTION_EXECUTION_TYPE,
    _PRODUCTION_CAPABILITY_AUTHORITY,
    _PRODUCTION_FALSE_AUTHORITIES,
)


def _require_callpoints_core(_expected=_PRODUCTION_CALLPOINTS) -> None:
    current = (
        OVERLAY._require_production_callpoints,
        OVERLAY.apply_sparse_exact_positive_overlay,
        OVERLAY.validate_execution,
        OVERLAY.execution_document,
        OVERLAY.validate_result,
        OVERLAY.Rank3Level2HistoricalOverlayExecution,
        OVERLAY.CAPABILITY_AUTHORITY,
        OVERLAY._FALSE_AUTHORITIES,
    )
    aliases = (
        _PRODUCTION_OVERLAY_GUARD,
        _PRODUCTION_APPLY,
        _PRODUCTION_VALIDATE_EXECUTION,
        _PRODUCTION_EXECUTION_DOCUMENT,
        _PRODUCTION_VALIDATE_RESULT,
        _PRODUCTION_EXECUTION_TYPE,
        _PRODUCTION_CAPABILITY_AUTHORITY,
        _PRODUCTION_FALSE_AUTHORITIES,
    )
    if (
            len(current) != len(_expected) or
            len(aliases) != len(_expected) or
            any(actual is not expected for actual, expected in zip(
                current, _expected)) or
            any(alias is not expected for alias, expected in zip(
                aliases, _expected))):
        raise Rank3Level2HistoricalOverlayIntegrationRejected(
            "historical overlay integration binding changed")
    _PRODUCTION_OVERLAY_GUARD()


def _seal_guard(core):
    def guard():
        if (
                _require_production_callpoints is not guard or
                _PRODUCTION_GUARD is not guard or
                _require_callpoints_core is not core):
            raise Rank3Level2HistoricalOverlayIntegrationRejected(
                "historical overlay integration guard changed")
        core()
    return guard


_require_production_callpoints = _seal_guard(_require_callpoints_core)
_PRODUCTION_GUARD = _require_production_callpoints


def _run_core(
        *, base_action_dossier_path, candidate_result_path,
        reference_scope_path, theorem_execution, repo):
    execution = _PRODUCTION_APPLY(
        base_action_dossier_path=base_action_dossier_path,
        candidate_result_path=candidate_result_path,
        reference_scope_path=reference_scope_path,
        theorem_execution=theorem_execution,
        repo=repo)
    if _PRODUCTION_VALIDATE_EXECUTION(execution) is not execution:
        raise Rank3Level2HistoricalOverlayIntegrationRejected(
            "overlay execution validator replaced the capability")
    control = _PRODUCTION_EXECUTION_DOCUMENT(execution)
    if _PRODUCTION_VALIDATE_RESULT(control) != control:
        raise Rank3Level2HistoricalOverlayIntegrationRejected(
            "overlay serialized control changed during validation")
    body = control["body"]
    if (
            type(execution) is not _PRODUCTION_EXECUTION_TYPE or
            execution.authority != _PRODUCTION_CAPABILITY_AUTHORITY or
            execution.exact_positive_match_count != 4 or
            execution.three_database_unmatched is not False or
            body["sparse_pair_override_count"] != 4 or
            body["cartesian_occurrence_pair_count"] != 119288 or
            body["unmodified_occurrence_pair_count"] != 119284 or
            [row["candidate_occurrence_ordinal"]
             for row in body["candidate_occurrences"]] != [3, 8] or
            any(body[field] is not False
                for field in _PRODUCTION_FALSE_AUTHORITIES) or
            body["execution_topology"][
                "complete_n_fibre_replay_count"] != 0 or
            body["execution_topology"]["candidate_c4_execution_count"] != 0 or
            body["execution_topology"]["candidate_c5_execution_count"] != 0 or
            body["execution_topology"][
                "candidate_julia_sp2_execution_count"] != 0):
        raise Rank3Level2HistoricalOverlayIntegrationRejected(
            "historical overlay result crossed its exact claim boundary")
    return execution, control


_PRODUCTION_RUN_CORE = _run_core


def _bind_public_run(core, guard):
    def public(
            *, base_action_dossier_path, candidate_result_path,
            reference_scope_path, theorem_execution, repo=IMPORTED_REPO):
        """Consume one sealed theorem execution in the same process."""
        if (
                run_integration is not public or
                _PRODUCTION_RUN_INTEGRATION is not public or
                _run_core is not core or
                _PRODUCTION_RUN_CORE is not core or
                _require_production_callpoints is not guard or
                _PRODUCTION_GUARD is not guard):
            raise Rank3Level2HistoricalOverlayIntegrationRejected(
                "historical overlay integration public surface changed")
        guard()
        return core(
            base_action_dossier_path=base_action_dossier_path,
            candidate_result_path=candidate_result_path,
            reference_scope_path=reference_scope_path,
            theorem_execution=theorem_execution,
            repo=repo)
    return public


run_integration = _bind_public_run(_PRODUCTION_RUN_CORE, _PRODUCTION_GUARD)
_PRODUCTION_RUN_INTEGRATION = run_integration


def _argument_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=(
        "connect one real A1 levels-2--4 theorem execution to the exact "
        "historical rank-three action dossier"))
    parser.add_argument("--base-action-dossier", required=True)
    parser.add_argument("--candidate-result", required=True)
    parser.add_argument("--reference-scope", required=True)
    parser.add_argument("--repo", default=IMPORTED_REPO)
    parser.add_argument(
        "--run-real-rank3-level2-historical-overlay", action="store_true")
    return parser


def main(argv=None) -> int:
    arguments = _argument_parser().parse_args(argv)
    if not arguments.run_real_rank3_level2_historical_overlay:
        raise Rank3Level2HistoricalOverlayIntegrationRejected(
            "real historical rank-three overlay requires its explicit flag")
    _require_production_callpoints()
    # Deliberately before inspecting any path: the theorem authority cannot be
    # serialized through this CLI.  A real C7 harness must call
    # run_integration in the same process.
    raise Rank3Level2HistoricalOverlayIntegrationUnavailable(
        "same-process sealed levels-2--4 theorem execution required")


if __name__ == "__main__":
    raise SystemExit(main())
