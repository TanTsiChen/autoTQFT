#!/usr/bin/env python3
"""Default-unrun real rank-three action over exact historical replay.

The first historical deep replay completes before a fresh output root is
created.  Its sealed capability feeds the build directly, so build performs
exactly one candidate reopen.  Durable validation mints a second capability
through one fresh historical replay and replays each of the sixteen exact-N
fibres once.
"""

from __future__ import annotations

import argparse
import os

import canonical_identity as CI
import solver_verifier_bounded_rank3_historical_replay as HISTORICAL
import solver_verifier_bounded_rank3_historical_three_database_action_executor as ACTION
import solver_verifier_bounded_rank3_three_database_action_integration as OLD


IMPORTED_REPO = ACTION.REPO

_PRODUCTION_HISTORICAL_REOPEN = HISTORICAL.reopen_candidate_batch
_PRODUCTION_HISTORICAL_VALIDATE_RECEIPT = HISTORICAL.validate_receipt
_PRODUCTION_ACTION_GUARD = ACTION._require_production_callpoints
_PRODUCTION_ACTION_RUN = ACTION.run
_PRODUCTION_ACTION_VALIDATE = ACTION.validate_dossier
_PRODUCTION_ACTION_EXECUTION_DOCUMENT = ACTION.execution_document
_PRODUCTION_ACTION_PROJECTION = ACTION.base_action_projection
_PRODUCTION_LOAD_EXACT = ACTION.BASE._load_exact
_PRODUCTION_CANONICAL_BYTES = CI.canonical_bytes
_PRODUCTION_RESOLVE_EXISTING = OLD._resolve_existing
_PRODUCTION_FRESH_OUTPUT = OLD._fresh_output_root
_PRODUCTION_SHA256_FILE = OLD._sha256_file
_PRODUCTION_REQUIRE_CLEAN = OLD._require_clean_exact_commit
_PRODUCTION_REQUIRE_SAME = OLD._require_same_clean_commit
_PRODUCTION_ASSERT_BASE_CLAIM = OLD._assert_claim_boundary
_PRODUCTION_EXTERNAL_CALLPOINTS = (
    _PRODUCTION_HISTORICAL_REOPEN,
    _PRODUCTION_HISTORICAL_VALIDATE_RECEIPT,
    _PRODUCTION_ACTION_GUARD,
    _PRODUCTION_ACTION_RUN,
    _PRODUCTION_ACTION_VALIDATE,
    _PRODUCTION_ACTION_EXECUTION_DOCUMENT,
    _PRODUCTION_ACTION_PROJECTION,
    _PRODUCTION_LOAD_EXACT,
    _PRODUCTION_CANONICAL_BYTES,
    _PRODUCTION_RESOLVE_EXISTING,
    _PRODUCTION_FRESH_OUTPUT,
    _PRODUCTION_SHA256_FILE,
    _PRODUCTION_REQUIRE_CLEAN,
    _PRODUCTION_REQUIRE_SAME,
    _PRODUCTION_ASSERT_BASE_CLAIM,
)


class HistoricalRank3ActionIntegrationRejected(AssertionError):
    """The real historical-action integration lost its frozen contract."""


def _assert_claim(execution):
    document = _PRODUCTION_ACTION_EXECUTION_DOCUMENT(execution)
    if (
            document.get("schema") != ACTION.SCHEMA or
            document.get("body", {}).get("candidate_validation_profile") !=
                HISTORICAL.LEGACY_PROFILE):
        raise HistoricalRank3ActionIntegrationRejected(
            "historical action used another versioned profile")
    receipt = _PRODUCTION_HISTORICAL_VALIDATE_RECEIPT(
        document["body"]["candidate_historical_replay"])
    topology = receipt["body"]["execution_topology"]
    if (
            topology["persisted_validator_execution_count"] != 1 or
            topology["full_archive_reopen_count"] != 1 or
            topology["python_identity_validation_replay_count"] != 31 or
            any(topology[key] != 0 for key in (
                "candidate_c4_execution_count",
                "candidate_c5_execution_count",
                "candidate_julia_sp2_execution_count",
                "complete_n_fibre_execution_count"))):
        raise HistoricalRank3ActionIntegrationRejected(
            "historical action changed the replay topology")
    base = _PRODUCTION_ACTION_PROJECTION(execution)
    _PRODUCTION_ASSERT_BASE_CLAIM(base)
    if base["body"]["candidate_result"] != receipt["body"]["result"]:
        raise HistoricalRank3ActionIntegrationRejected(
            "historical action projection lost the exact candidate join")
    return base


_PRODUCTION_ASSERT_CLAIM = _assert_claim
_PRODUCTION_INTERNAL_CALLPOINTS = (_PRODUCTION_ASSERT_CLAIM,)


def _require_callpoints_core(
        _expected=_PRODUCTION_EXTERNAL_CALLPOINTS,
        _internal_expected=_PRODUCTION_INTERNAL_CALLPOINTS):
    current = (
        HISTORICAL.reopen_candidate_batch,
        HISTORICAL.validate_receipt,
        ACTION._require_production_callpoints,
        ACTION.run,
        ACTION.validate_dossier,
        ACTION.execution_document,
        ACTION.base_action_projection,
        ACTION.BASE._load_exact,
        CI.canonical_bytes,
        OLD._resolve_existing,
        OLD._fresh_output_root,
        OLD._sha256_file,
        OLD._require_clean_exact_commit,
        OLD._require_same_clean_commit,
        OLD._assert_claim_boundary,
    )
    aliases = (
        _PRODUCTION_HISTORICAL_REOPEN,
        _PRODUCTION_HISTORICAL_VALIDATE_RECEIPT,
        _PRODUCTION_ACTION_GUARD,
        _PRODUCTION_ACTION_RUN,
        _PRODUCTION_ACTION_VALIDATE,
        _PRODUCTION_ACTION_EXECUTION_DOCUMENT,
        _PRODUCTION_ACTION_PROJECTION,
        _PRODUCTION_LOAD_EXACT,
        _PRODUCTION_CANONICAL_BYTES,
        _PRODUCTION_RESOLVE_EXISTING,
        _PRODUCTION_FRESH_OUTPUT,
        _PRODUCTION_SHA256_FILE,
        _PRODUCTION_REQUIRE_CLEAN,
        _PRODUCTION_REQUIRE_SAME,
        _PRODUCTION_ASSERT_BASE_CLAIM,
    )
    internal_current = (_assert_claim,)
    internal_aliases = (_PRODUCTION_ASSERT_CLAIM,)
    if (
            len(current) != len(_expected) or
            len(aliases) != len(_expected) or
            len(internal_current) != len(_internal_expected) or
            len(internal_aliases) != len(_internal_expected) or
            any(actual is not expected for actual, expected in zip(
                current, _expected)) or
            any(alias is not expected for alias, expected in zip(
                aliases, _expected)) or
            any(actual is not expected for actual, expected in zip(
                internal_current, _internal_expected)) or
            any(alias is not expected for alias, expected in zip(
                internal_aliases, _internal_expected))):
        raise HistoricalRank3ActionIntegrationRejected(
            "historical action integration callpoint binding changed")
    _PRODUCTION_ACTION_GUARD()


def _seal_guard(core):
    def guard():
        if (
                _require_production_callpoints is not guard or
                _PRODUCTION_GUARD is not guard or
                _require_callpoints_core is not core):
            raise HistoricalRank3ActionIntegrationRejected(
                "historical action integration guard binding changed")
        core()
    return guard


_require_production_callpoints = _seal_guard(_require_callpoints_core)
_PRODUCTION_GUARD = _require_production_callpoints


def _main_core(argv=None):
    parser = argparse.ArgumentParser(description=(
        "run rank-three database actions after exact historical replay"))
    parser.add_argument("--candidate-result-root", required=True)
    parser.add_argument("--candidate-validator-repo", required=True)
    parser.add_argument("--reference-scope", required=True)
    parser.add_argument("--anyonwiki-artifact-root", required=True)
    parser.add_argument("--gannon-hoehn-artifact-root", required=True)
    parser.add_argument("--kac-artifact-root", required=True)
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--repo", default=IMPORTED_REPO)
    parser.add_argument("--run-real-rank3-historical-actions",
                        action="store_true")
    arguments = parser.parse_args(argv)
    if not arguments.run_real_rank3_historical_actions:
        raise HistoricalRank3ActionIntegrationRejected(
            "real historical actions require explicit opt-in")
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
        "candidate result", directory=False)
    scope_path = _PRODUCTION_RESOLVE_EXISTING(
        arguments.reference_scope, "reference scope", directory=False)
    artifact_roots = {
        "anyonwiki": _PRODUCTION_RESOLVE_EXISTING(
            arguments.anyonwiki_artifact_root, "AnyonWiki artifact root",
            directory=True),
        "gannon_hoehn": _PRODUCTION_RESOLVE_EXISTING(
            arguments.gannon_hoehn_artifact_root, "GHY artifact root",
            directory=True),
        "kac": _PRODUCTION_RESOLVE_EXISTING(
            arguments.kac_artifact_root, "Kac artifact root", directory=True),
    }
    if _PRODUCTION_SHA256_FILE(
            candidate_path) != HISTORICAL.EXPECTED_RESULT_SHA256:
        raise HistoricalRank3ActionIntegrationRejected(
            "candidate result differs from registered historical bytes")

    # The complete deep replay precedes output-root creation and every fibre.
    build_batch = _PRODUCTION_HISTORICAL_REOPEN(
        result_path=candidate_path, result_root=candidate_root,
        legacy_repo=legacy_repo, repo=repo)
    protected = [
        os.path.realpath(repo), legacy_repo, candidate_root,
        os.path.realpath(os.path.dirname(scope_path)),
        *artifact_roots.values(),
    ]
    output_root = _PRODUCTION_FRESH_OUTPUT(arguments.output_dir, protected)
    output_path = os.path.join(output_root, ACTION.DOSSIER_FILE)
    build_execution = _PRODUCTION_ACTION_RUN(
        candidate_batch=build_batch,
        reference_scope_path=scope_path,
        artifact_roots=artifact_roots,
        output_path=output_path,
        repo=repo)
    document = _PRODUCTION_ACTION_EXECUTION_DOCUMENT(build_execution)
    base = _PRODUCTION_ASSERT_CLAIM(build_execution)

    durable_batch = _PRODUCTION_HISTORICAL_REOPEN(
        result_path=candidate_path, result_root=candidate_root,
        legacy_repo=legacy_repo, repo=repo)
    durable_execution = _PRODUCTION_ACTION_VALIDATE(
        document, candidate_batch=durable_batch,
        reference_scope_path=scope_path,
        artifact_roots=artifact_roots,
        repo=repo)
    validated = _PRODUCTION_ACTION_EXECUTION_DOCUMENT(durable_execution)
    if validated != document:
        raise HistoricalRank3ActionIntegrationRejected(
            "durable historical action validation changed the dossier")
    reopened, raw = _PRODUCTION_LOAD_EXACT(
        output_path, "historical rank-three action dossier")
    if reopened != document or raw != _PRODUCTION_CANONICAL_BYTES(document):
        raise HistoricalRank3ActionIntegrationRejected(
            "historical action dossier changed after publication")
    _PRODUCTION_REQUIRE_SAME(repo, commit)
    print(
        "bounded_rank3_historical_action_integration=PASS "
        "commit=%s legacy_commit=%s candidate_occurrences=31 "
        "reference_occurrences=3848 occurrence_pairs=119288 "
        "unique_fibre_pairs=16 build_candidate_scope_reopens=1/1 "
        "durable_candidate_scope_reopens=1/1 "
        "historical_python_identity_replays=31+31 "
        "c4=0 c5=0 julia_sp2=0 exact_positive=false dossier_id=%s" %
        (commit, HISTORICAL.LEGACY_COMMIT, document["dossier_id"]))
    assert base["schema"] == ACTION.BASE.SCHEMA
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
            raise HistoricalRank3ActionIntegrationRejected(
                "historical action integration public main binding changed")
        guard()
        return core(argv)
    return public


main = _make_public_main(_PRODUCTION_MAIN_CORE, _PRODUCTION_GUARD)
main.__name__ = "main"
_PRODUCTION_PUBLIC_MAIN = main


if __name__ == "__main__":
    raise SystemExit(_PRODUCTION_PUBLIC_MAIN())
