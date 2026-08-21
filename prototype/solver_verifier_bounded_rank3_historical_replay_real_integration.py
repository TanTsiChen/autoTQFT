#!/usr/bin/env python3
"""Default-unrun real validation-only harness for the ``1508504`` bridge.

This harness performs no three-database action and enters no complete-N fibre.
With the explicit opt-in it validates the registered historical result through
the exact clean detached legacy checkout and checks the sealed 31-occurrence,
four-group candidate projection.
"""

from __future__ import annotations

import argparse
import os

import solver_verifier_bounded_rank3_historical_replay as HISTORICAL
import solver_verifier_bounded_rank3_three_database_action_integration as OLD


IMPORTED_REPO = HISTORICAL.REPO

_PRODUCTION_HISTORICAL_GUARD = HISTORICAL._require_production_callpoints
_PRODUCTION_HISTORICAL_REOPEN = HISTORICAL.reopen_candidate_batch
_PRODUCTION_HISTORICAL_REQUIRE = HISTORICAL.require_candidate_batch
_PRODUCTION_RESOLVE_EXISTING = OLD._resolve_existing
_PRODUCTION_REQUIRE_CLEAN = OLD._require_clean_exact_commit
_PRODUCTION_REQUIRE_SAME = OLD._require_same_clean_commit
_PRODUCTION_EXTERNAL_CALLPOINTS = (
    _PRODUCTION_HISTORICAL_GUARD,
    _PRODUCTION_HISTORICAL_REOPEN,
    _PRODUCTION_HISTORICAL_REQUIRE,
    _PRODUCTION_RESOLVE_EXISTING,
    _PRODUCTION_REQUIRE_CLEAN,
    _PRODUCTION_REQUIRE_SAME,
)


class HistoricalRank3ReplayIntegrationRejected(AssertionError):
    """The validation-only real harness lost its exact contract."""


def _require_callpoints_core(_expected=_PRODUCTION_EXTERNAL_CALLPOINTS):
    current = (
        HISTORICAL._require_production_callpoints,
        HISTORICAL.reopen_candidate_batch,
        HISTORICAL.require_candidate_batch,
        OLD._resolve_existing,
        OLD._require_clean_exact_commit,
        OLD._require_same_clean_commit,
    )
    aliases = (
        _PRODUCTION_HISTORICAL_GUARD,
        _PRODUCTION_HISTORICAL_REOPEN,
        _PRODUCTION_HISTORICAL_REQUIRE,
        _PRODUCTION_RESOLVE_EXISTING,
        _PRODUCTION_REQUIRE_CLEAN,
        _PRODUCTION_REQUIRE_SAME,
    )
    if (
            len(current) != len(_expected) or
            len(aliases) != len(_expected) or
            any(actual is not expected for actual, expected in zip(
                current, _expected)) or
            any(alias is not expected for alias, expected in zip(
                aliases, _expected))):
        raise HistoricalRank3ReplayIntegrationRejected(
            "historical replay integration callpoint binding changed")
    _PRODUCTION_HISTORICAL_GUARD()


def _seal_guard(core):
    def guard():
        if (
                _require_production_callpoints is not guard or
                _PRODUCTION_GUARD is not guard or
                _require_callpoints_core is not core):
            raise HistoricalRank3ReplayIntegrationRejected(
                "historical replay integration guard binding changed")
        core()
    return guard


_require_production_callpoints = _seal_guard(_require_callpoints_core)
_PRODUCTION_GUARD = _require_production_callpoints


def _main_core(argv=None):
    parser = argparse.ArgumentParser(description=(
        "validate the frozen rank-three result through exact commit 1508504"))
    parser.add_argument("--candidate-result-root", required=True)
    parser.add_argument("--candidate-validator-repo", required=True)
    parser.add_argument("--repo", default=IMPORTED_REPO)
    parser.add_argument(
        "--run-real-historical-replay", action="store_true")
    arguments = parser.parse_args(argv)
    if not arguments.run_real_historical_replay:
        raise HistoricalRank3ReplayIntegrationRejected(
            "real historical replay requires --run-real-historical-replay")
    repo = _PRODUCTION_RESOLVE_EXISTING(
        arguments.repo, "current repository", directory=True)
    commit = _PRODUCTION_REQUIRE_CLEAN(repo)
    candidate_root = _PRODUCTION_RESOLVE_EXISTING(
        arguments.candidate_result_root, "candidate result root",
        directory=True)
    legacy_repo = _PRODUCTION_RESOLVE_EXISTING(
        arguments.candidate_validator_repo, "historical validator repository",
        directory=True)
    candidate_path = _PRODUCTION_RESOLVE_EXISTING(
        os.path.join(candidate_root, HISTORICAL.CURRENT_RANK3.RESULT_FILE),
        "historical rank-three result", directory=False)
    capability = _PRODUCTION_HISTORICAL_REOPEN(
        result_path=candidate_path, result_root=candidate_root,
        legacy_repo=legacy_repo, repo=repo)
    prepared = _PRODUCTION_HISTORICAL_REQUIRE(capability)
    multiplicities = tuple(
        len(row["candidate_occurrence_ordinals"])
        for row in prepared["groups"])
    receipt = prepared["historical_replay_receipt"]
    topology = receipt["body"]["execution_topology"]
    if (
            prepared["result_id"] != HISTORICAL.EXPECTED_RESULT_ID or
            prepared["occurrence_count"] != 31 or
            multiplicities != (16, 6, 6, 3) or
            topology["persisted_validator_execution_count"] != 1 or
            topology["full_archive_reopen_count"] != 1 or
            topology["python_identity_validation_replay_count"] != 31 or
            any(topology[key] != 0 for key in (
                "candidate_c4_execution_count",
                "candidate_c5_execution_count",
                "candidate_julia_sp2_execution_count",
                "complete_n_fibre_execution_count"))):
        raise HistoricalRank3ReplayIntegrationRejected(
            "historical replay changed its exact candidate topology")
    _PRODUCTION_REQUIRE_SAME(repo, commit)
    print(
        "bounded_rank3_historical_replay_integration=PASS "
        "commit=%s legacy_commit=%s occurrences=31 groups=16,6,6,3 "
        "archive_reopens=1 python_identity_replays=31 "
        "c4=0 c5=0 julia_sp2=0 fibre=0 receipt_id=%s" %
        (commit, HISTORICAL.LEGACY_COMMIT, receipt["receipt_id"]))
    return 0


_PRODUCTION_MAIN_CORE = _main_core


def _make_public_main(core, guard):
    def public(argv=None):
        if (
                main is not public or
                _PRODUCTION_PUBLIC_MAIN is not public or
                _main_core is not core or
                _PRODUCTION_MAIN_CORE is not core or
                _require_production_callpoints is not guard or
                _PRODUCTION_GUARD is not guard):
            raise HistoricalRank3ReplayIntegrationRejected(
                "historical replay integration public main binding changed")
        guard()
        return core(argv)
    return public


main = _make_public_main(_PRODUCTION_MAIN_CORE, _PRODUCTION_GUARD)
main.__name__ = "main"
_PRODUCTION_PUBLIC_MAIN = main


if __name__ == "__main__":
    raise SystemExit(_PRODUCTION_PUBLIC_MAIN())
