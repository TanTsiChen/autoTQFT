#!/usr/bin/env python3
"""Focused synthetic controls for factorized rank/N action execution."""

from __future__ import annotations

import copy
import inspect
import os
import tempfile

import solver_verifier_rank2_three_database_action_executor as ACTION
import solver_verifier_rank2_three_database_action_integration as INTEGRATION


def _must_fail(action, errors=(
        ACTION.Rank2ThreeDatabaseActionRejected,
        ACTION.Rank2ThreeDatabaseActionDisagreement)):
    try:
        action()
    except errors:
        return
    raise AssertionError("off-contract rank/N action was accepted")


def _subject(kind):
    rows = [
        ["1", "1", "1", 1],
        ["1", "x", "x", 1],
        ["x", "1", "x", 1],
        ["x", "x", "1", 1],
    ]
    if kind == "fib":
        rows.append(["x", "x", "x", 1])
    if kind == "trivial":
        return {
            "labels": ["1"], "unit": "1", "N": [["1", "1", "1", 1]],
            "zero_coefficients_implicit": True,
        }
    return {
        "labels": ["1", "x"], "unit": "1", "N": rows,
        "zero_coefficients_implicit": True,
    }


def _reference(artifact_id, schema):
    return ACTION.CONTRACT.artifact_reference(artifact_id, schema, b"{}")


def _candidate_group(result_id, subject, ordinals, logical_ids):
    raw = ACTION._canonical_bytes(subject)
    public = {
        "candidate_subject_sha256": ACTION._sha256(raw),
        "exact_rank": len(subject["labels"]),
        "logical_n_ids": logical_ids,
        "candidate_occurrence_ordinals": ordinals,
    }
    return {
        "candidate_group_id": ACTION._group_id(
            "candidate-labelled-n-group",
            {"candidate_result_id": result_id, **public}),
        "subject": subject,
        "subject_raw": raw,
        "subject_sha256": public["candidate_subject_sha256"],
        "exact_rank": public["exact_rank"],
        "logical_n_ids": logical_ids,
        "candidate_occurrence_ordinals": ordinals,
    }


def _row(
        ordinal, *, rank, subject=None,
        role="CATEGORY_REFERENCE_OCCURRENCE",
        applicability="REQUIRED",
        capability="EXACT_RANK_NECESSARY_ONLY"):
    raw = ACTION._canonical_bytes(subject) if subject is not None else None
    return {
        "occurrence_ordinal": ordinal,
        "source_id": "anyonwiki",
        "record_id": "synthetic-reference-%02d" % ordinal,
        "reference_role": role,
        "novelty_applicability": applicability,
        "comparison_capability": capability,
        "exact_rank": rank,
        "fusion_tensor_state": (
            "COMPLETE_SOURCE_COORDINATE_N" if subject is not None else
            "UNAVAILABLE"),
        "invariant_profile_id": (
            "synthetic-profile-%02d" % ordinal if rank is not None else None),
        "reference_subject": subject,
        "reference_subject_raw": raw,
        "reference_subject_sha256": (
            ACTION._sha256(raw) if raw is not None else None),
    }


def _prepared():
    result_id = "synthetic-rank2-result"
    trivial = _subject("trivial")
    z2 = _subject("z2")
    fib = _subject("fib")
    candidate = {
        "document": {},
        "raw": b"{}",
        "reference": _reference(result_id, ACTION.PILOT.RESULT_SCHEMA),
        "result_id": result_id,
        "occurrence_count": 3,
        "groups": [
            _candidate_group(result_id, trivial, [1], ["logical-n-rank1"]),
            _candidate_group(
                result_id, z2, [2, 3], ["logical-n-rank2"]),
        ],
        "validation_call_count": 1,
    }
    rows = [
        _row(
            0, rank=1, subject=trivial,
            capability="EXACT_RANK_AND_N_NECESSARY_ONLY"),
        _row(
            1, rank=2, subject=z2,
            capability="EXACT_RANK_AND_N_NECESSARY_ONLY"),
        _row(
            2, rank=2, subject=fib,
            capability="EXACT_RANK_AND_N_NECESSARY_ONLY"),
        _row(3, rank=2),
        _row(4, rank=None, capability="NO_EXACT_COMPARISON"),
        _row(
            5, rank=2, subject=z2, role="UNRESOLVED_REFERENCE_ROLE",
            applicability="UNRESOLVED_BLOCKING",
            capability="EXACT_RANK_AND_N_NECESSARY_ONLY"),
        _row(
            6, rank=2, subject=z2, role="NONCATEGORY_ASSOCIATED_RECORD",
            applicability="NOT_APPLICABLE",
            capability="EXACT_RANK_AND_N_NECESSARY_ONLY"),
        _row(7, rank=3),
        _row(8, rank=None),
    ]
    actions = {}
    for rank in (1, 2):
        buckets = {key: [] for key in ACTION._ACTION_KEYS}
        for row in rows:
            buckets[ACTION._classify_reference(row, rank)].append(
                row["occurrence_ordinal"])
        actions[rank] = {key: tuple(value) for key, value in buckets.items()}
    reference = {
        "scope": None,
        "document": {},
        "raw": b"{}",
        "reference": _reference(
            "synthetic-three-db-scope", ACTION.SCOPE.SCHEMA),
        "scope_id": "synthetic-three-db-scope",
        "occurrence_count": len(rows),
        "rows": rows,
        "artifact_rows": [],
        "artifact_reopen_count": 0,
        "actions_by_rank": actions,
        "scope_reopen_count": 1,
    }
    return candidate, reference


def main():
    candidate, reference = _prepared()
    enumeration_calls = []
    replay_calls = []

    def enumerate_once(source, product):
        enumeration_calls.append((
            ACTION._sha256(ACTION._canonical_bytes(source)),
            ACTION._sha256(ACTION._canonical_bytes(product))))
        return ACTION.FIBRE.enumerate_complete_fibre(source, product)

    def replay_once(result, source, product):
        replay_calls.append((
            ACTION._sha256(ACTION._canonical_bytes(source)),
            ACTION._sha256(ACTION._canonical_bytes(product))))
        return ACTION.FIBRE.replay_result(result, source, product)

    _must_fail(lambda: ACTION._nonproduction_execute_prepared(
        candidate, reference, enumerate_fibre=enumerate_once,
        replay_fibre=replay_once))
    document = ACTION._nonproduction_execute_prepared(
        candidate, reference, enumerate_fibre=enumerate_once,
        replay_fibre=replay_once,
        _token=ACTION._NONPRODUCTION_INJECTED_TEST_SEAM_TOKEN)
    ACTION._schema_validator().validate(document)
    assert len(enumeration_calls) == len(replay_calls) == 3
    assert len(set(enumeration_calls)) == len(enumeration_calls)
    body = document["body"]
    assert body["coverage"]["candidate_occurrence_count"] == 3
    assert body["coverage"]["reference_occurrence_count"] == 9
    assert body["coverage"]["cartesian_occurrence_pair_count"] == 27
    assert body["coverage"][
        "every_candidate_reference_occurrence_accounted_exactly_once"] is True
    assert body["execution_topology"][
        "complete_n_unique_pair_execution_count"] == 3
    assert body["execution_topology"][
        "complete_n_pair_execution_per_occurrence"] is False
    assert [row["body"]["mapping_count"] for row in body[
        "complete_n_fibre_receipts"]] == [1, 1, 0]
    assert [row["body"]["disposition"] for row in body[
        "complete_n_fibre_receipts"]] == [
            "UNRESOLVED_NONEMPTY_UNIT_FIXING_N_FIBRE",
            "UNRESOLVED_NONEMPTY_UNIT_FIXING_N_FIBRE",
            "NECESSARY_EXCLUSION_EMPTY_UNIT_FIXING_N_FIBRE",
        ]
    assert all(row["body"][
        "nonempty_fibre_interpreted_as_exact_positive"] is False
               for row in body["complete_n_fibre_receipts"])
    assert body["coverage"]["disposition_occurrence_pair_counts"] == {
        "NECESSARY_EXCLUSION_EMPTY_UNIT_FIXING_N_FIBRE": 2,
        "NECESSARY_EXCLUSION_EXACT_RANK_MISMATCH": 8,
        "NOT_APPLICABLE_NONCATEGORY_RECORD": 3,
        "UNRESOLVED_COMPATIBLE_RANK_NO_COMPLETE_N": 2,
        "UNRESOLVED_KAC_REFERENCE_ROLE": 3,
        "UNRESOLVED_NO_EXACT_COMPARISON": 3,
        "UNRESOLVED_NONEMPTY_UNIT_FIXING_N_FIBRE": 3,
        "UNRESOLVED_REFERENCE_EXACT_DATA_UNAVAILABLE": 3,
    }
    assert body["scoped_exact_necessary_exclusion_authority"] is True
    assert not any(body[field] for field in ACTION._FALSE_AUTHORITIES)

    tampered = copy.deepcopy(document)
    tampered["body"]["complete_n_fibre_receipts"][0]["body"][
        "complete_fibre_result"]["mapping_count"] = 0
    _must_fail(lambda: ACTION._validate_prepared_dossier(
        tampered, candidate, reference, repo=ACTION.REPO, replay=True))
    schema_tampered = copy.deepcopy(document)
    del schema_tampered["body"]["rank_mismatch_receipts"][0]["body"][
        "theorem_profile"]
    _must_fail(
        lambda: ACTION._schema_validator().validate(schema_tampered),
        errors=(ACTION.jsonschema.ValidationError,))

    cache = {}
    ACTION._cache_exact(cache, "same", b"first", 1, "synthetic")
    _must_fail(lambda: ACTION._cache_exact(
        cache, "same", b"second", 2, "synthetic"),
        errors=(ACTION.Rank2ThreeDatabaseActionDisagreement,))
    _must_fail(lambda: ACTION._safe_artifact_path(None, {}))

    plan = ACTION._plan(candidate, reference, ACTION.REPO)
    failure_calls = []

    def fail_second(source, product):
        failure_calls.append(True)
        if len(failure_calls) == 2:
            raise ACTION.FIBRE.CompleteBasedRingIsomorphismRejected(
                "synthetic pair failure")
        return ACTION.FIBRE.enumerate_complete_fibre(source, product)

    _must_fail(lambda: ACTION._execute_pairs(
        plan, enumerate_fibre=fail_second),
        errors=(ACTION.Rank2ThreeDatabaseActionDisagreement,))
    assert len(failure_calls) == 2

    public = inspect.signature(ACTION.run).parameters
    assert list(public) == [
        "candidate_result_path", "candidate_result_root",
        "reference_scope_path", "artifact_roots", "output_path", "repo"]
    assert not any("callback" in name or "inject" in name for name in public)
    direct_callpoints = (
        (ACTION.FIBRE, "enumerate_complete_fibre"),
        (ACTION.SCOPE, "_source_coordinate_n_key"),
        (ACTION.SCOPE.FrozenThreeDatabaseReferenceScope,
         "plan_candidate_exact_rank"),
    )
    for owner, name in direct_callpoints:
        entered = []

        def injected(*_args, **_kwargs):
            entered.append(True)
            raise AssertionError("injected callpoint entered public executor")

        original = getattr(owner, name)
        setattr(owner, name, injected)
        with tempfile.TemporaryDirectory(
                prefix="autotqft-rank2-three-db-action-focused-") as root:
            output = os.path.join(root, ACTION.DOSSIER_FILE)
            try:
                _must_fail(lambda: ACTION.run(
                    candidate_result_path=os.path.join(root, "missing-result"),
                    candidate_result_root=root,
                    reference_scope_path=os.path.join(root, "missing-scope"),
                    artifact_roots={source_id: root for source_id in
                                    ACTION._SOURCE_IDS},
                    output_path=output))
                assert entered == [] and not os.path.lexists(output)
            finally:
                setattr(owner, name, original)
        ACTION._require_production_callpoints()

    integration_callpoints = (
        (ACTION, "run"),
        (ACTION, "validate_dossier"),
    )
    for owner, name in integration_callpoints:
        entered = []

        def injected(*_args, **_kwargs):
            entered.append(True)
            raise AssertionError("injected integration action entered")

        original = getattr(owner, name)
        setattr(owner, name, injected)
        with tempfile.TemporaryDirectory(
                prefix="autotqft-rank2-three-db-integration-focused-") as root:
            output_root = os.path.join(root, "must-not-create")
            try:
                _must_fail(lambda: INTEGRATION.main([
                    "--candidate-result-root", os.path.join(root, "candidate"),
                    "--reference-scope", os.path.join(root, "scope.json"),
                    "--anyonwiki-artifact-root", root,
                    "--gannon-hoehn-artifact-root", root,
                    "--kac-artifact-root", root,
                    "--output-dir", output_root,
                    "--repo", ACTION.REPO,
                    "--run-real-actions",
                ]), errors=(
                    INTEGRATION.Rank2ThreeDatabaseActionIntegrationRejected,))
                assert entered == [] and not os.path.lexists(output_root)
            finally:
                setattr(owner, name, original)
        INTEGRATION._require_production_callpoints()

    print(
        "rank2_three_database_action_executor=PASS candidates=3 references=9 "
        "pairs=27 unique_fibres=3 exact_positive=false real_e2e=not_run")


if __name__ == "__main__":
    main()
