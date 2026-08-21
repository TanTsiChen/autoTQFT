#!/usr/bin/env python3
"""Focused synthetic controls for the sealed rank-three action successor."""

from __future__ import annotations

import copy
import inspect
import os
import tempfile

import canonical_identity as CI
import solver_verifier_bounded_candidate_batch as BATCH
import solver_verifier_bounded_rank3_three_database_action_integration as INTEGRATION
import solver_verifier_bounded_three_database_action_executor as ACTION


def _must_fail(action, errors=(
        ACTION.BoundedThreeDatabaseActionRejected,
        ACTION.BoundedThreeDatabaseActionDisagreement,
        BATCH.BoundedCandidateBatchRejected,
        BATCH.BoundedCandidateBatchDisagreement)):
    try:
        action()
    except errors:
        return
    raise AssertionError("off-contract bounded action was accepted")


def _logical_n(kind):
    labels = ["1", "x", "y"]
    coefficients = [0] * 27
    for index in (0, 4, 8, 10, 12, 17, 20, 25):
        coefficients[index] = 1
    coefficients[18 + kind] = kind + 1
    payload = {
        "schema": "atlas-n-logical-coordinate-presentation@v2",
        "basis_labels": labels,
        "unit_label": "1",
        "coefficients": coefficients,
    }
    return {
        "schema": "canonical-identity@v1",
        "id": "synthetic-logical-n-%d" % kind,
        "payload": payload,
    }


def _candidate_document():
    multiplicities = ACTION.EXPECTED_CANDIDATE_GROUP_MULTIPLICITIES
    occurrences = []
    ordinal = 1
    for kind, multiplicity in enumerate(multiplicities):
        logical_n = _logical_n(kind)
        for _ in range(multiplicity):
            occurrences.append({
                "survivor_locator": {
                    "ring_id": "synthetic-rank3-%02d" % ordinal,
                    "occurrence_ordinal": ordinal,
                },
                "survivor_identity_result": {
                    "result_id": "synthetic-sp2-%02d" % ordinal,
                    "body": {"logical_n": copy.deepcopy(logical_n)},
                },
                "own_canon_status": "PENDING_NOT_EVALUATED",
            })
            ordinal += 1
    document = {
        "schema": ACTION.BATCH.RANK3.RESULT_SCHEMA,
        "result_id": "synthetic-bounded-rank3-result",
        "body": {"identity_occurrences": occurrences},
    }
    raw = CI.canonical_bytes(document)
    return document, raw


def _candidate_capability():
    document, raw = _candidate_document()
    return BATCH._nonproduction_seal_prevalidated(
        document, raw,
        _token=BATCH._NONPRODUCTION_INJECTED_TEST_SEAM_TOKEN)


def _row(ordinal, *, rank, subject=None, role="CATEGORY_REFERENCE_OCCURRENCE",
         applicability="REQUIRED", capability="EXACT_RANK_NECESSARY_ONLY"):
    raw = ACTION._canonical_bytes(subject) if subject is not None else None
    return {
        "occurrence_ordinal": ordinal,
        "source_id": "anyonwiki",
        "record_id": "synthetic-reference-%04d" % ordinal,
        "reference_role": role,
        "novelty_applicability": applicability,
        "comparison_capability": capability,
        "exact_rank": rank,
        "fusion_tensor_state": (
            "COMPLETE_SOURCE_COORDINATE_N" if subject is not None else
            "UNAVAILABLE"),
        "invariant_profile_id": (
            "synthetic-profile-%04d" % ordinal
            if rank is not None else None),
        "reference_subject": copy.deepcopy(subject),
        "reference_subject_raw": raw,
        "reference_subject_sha256": (
            ACTION._sha256(raw) if raw is not None else None),
    }


def _reference(capability):
    candidate = BATCH.require_candidate_batch(capability)
    subjects = [copy.deepcopy(group["subject"])
                for group in candidate["groups"]]
    rows = []

    def append_many(count, **kwargs):
        for _ in range(count):
            rows.append(_row(len(rows), **kwargs))

    append_many(2629, rank=2)
    append_many(
        653, rank=3, role="NONCATEGORY_ASSOCIATED_RECORD",
        applicability="NOT_APPLICABLE")
    append_many(
        426, rank=3, subject=subjects[0],
        role="UNRESOLVED_REFERENCE_ROLE",
        applicability="UNRESOLVED_BLOCKING",
        capability="EXACT_RANK_AND_N_NECESSARY_ONLY")
    append_many(40, rank=3)
    append_many(22, rank=None, capability="NO_EXACT_COMPARISON")
    for count, subject in zip((33, 21, 13, 11), subjects):
        append_many(
            count, rank=3, subject=subject,
            capability="EXACT_RANK_AND_N_NECESSARY_ONLY")
    assert len(rows) == ACTION.EXPECTED_REFERENCE_OCCURRENCE_COUNT
    buckets = {key: [] for key in ACTION._ACTION_KEYS}
    for row in rows:
        key = ACTION.LEGACY._classify_reference(row, 3)
        buckets[key].append(row["occurrence_ordinal"])
    raw = b"{}"
    reference = {
        "scope": None,
        "document": {},
        "raw": raw,
        "reference": ACTION.LEGACY.CONTRACT.artifact_reference(
            "synthetic-three-database-scope", ACTION.LEGACY.SCOPE.SCHEMA,
            raw),
        "scope_id": "synthetic-three-database-scope",
        "occurrence_count": len(rows),
        "rows": rows,
        "artifact_rows": [],
        "artifact_reopen_count": 0,
        "actions_by_rank": {
            3: {key: tuple(value) for key, value in buckets.items()}},
        "scope_reopen_count": 1,
    }
    return reference


def _fibre_result(source, product):
    source_sha = ACTION._sha256(ACTION._canonical_bytes(source))
    product_sha = ACTION._sha256(ACTION._canonical_bytes(product))
    return {
        "mapping_count": int(source_sha[:2] == product_sha[:2]),
        "source_subject_sha256": source_sha,
        "product_subject_sha256": product_sha,
        "synthetic_test_only": True,
    }


def main():
    capability = _candidate_capability()
    candidate = BATCH.require_candidate_batch(capability)
    reference = _reference(capability)
    assert capability.profile == BATCH.PROFILE
    assert capability.occurrence_count == 31
    assert len(candidate["occurrence_index"]) == 31
    assert [len(row["candidate_occurrence_ordinals"])
            for row in candidate["groups"]] == [16, 6, 6, 3]
    assert {row["exact_rank"] for row in candidate["groups"]} == {3}
    assert [row["candidate_occurrence_ordinal"]
            for row in candidate["occurrence_index"]] == list(range(1, 32))

    enumerate_calls = []
    validate_calls = []
    replay_calls = []

    def enumerate_once(source, product):
        enumerate_calls.append((
            ACTION._sha256(ACTION._canonical_bytes(source)),
            ACTION._sha256(ACTION._canonical_bytes(product))))
        return _fibre_result(source, product)

    def validate_once(result):
        validate_calls.append(result["source_subject_sha256"])
        return copy.deepcopy(result)

    def replay_once(result, source, product):
        replay_calls.append((
            ACTION._sha256(ACTION._canonical_bytes(source)),
            ACTION._sha256(ACTION._canonical_bytes(product))))
        expected = _fibre_result(source, product)
        if result != expected:
            raise ACTION.FIBRE.CompleteBasedRingIsomorphismRejected(
                "synthetic replay disagreement")
        return copy.deepcopy(result)

    _must_fail(lambda: ACTION._nonproduction_execute_prepared(
        capability, reference, enumerate_fibre=enumerate_once,
        validate_fibre=validate_once, replay_fibre=replay_once))
    document = ACTION._nonproduction_execute_prepared(
        capability, reference, enumerate_fibre=enumerate_once,
        validate_fibre=validate_once, replay_fibre=replay_once,
        _token=ACTION._NONPRODUCTION_INJECTED_TEST_SEAM_TOKEN)
    ACTION._schema_validator().validate(document)
    assert len(enumerate_calls) == len(validate_calls) == len(replay_calls) == 16
    assert len(set(enumerate_calls)) == 16
    body = document["body"]
    coverage = body["coverage"]
    topology = body["execution_topology"]
    assert coverage["candidate_occurrence_count"] == 31
    assert coverage["reference_occurrence_count"] == 3848
    assert coverage["cartesian_occurrence_pair_count"] == 119288
    assert sum(coverage["disposition_occurrence_pair_counts"].values()) == 119288
    assert coverage["disposition_occurrence_pair_counts"][
        "NECESSARY_EXCLUSION_EXACT_RANK_MISMATCH"] == 81499
    assert coverage["disposition_occurrence_pair_counts"][
        "NOT_APPLICABLE_NONCATEGORY_RECORD"] == 20243
    assert coverage["disposition_occurrence_pair_counts"][
        "UNRESOLVED_KAC_REFERENCE_ROLE"] == 13206
    assert coverage["disposition_occurrence_pair_counts"][
        "UNRESOLVED_COMPATIBLE_RANK_NO_COMPLETE_N"] == 1240
    assert coverage["disposition_occurrence_pair_counts"][
        "UNRESOLVED_NO_EXACT_COMPARISON"] == 682
    fibre_coverage = sum(
        count for status, count in
        coverage["disposition_occurrence_pair_counts"].items()
        if status in (
            "NECESSARY_EXCLUSION_EMPTY_UNIT_FIXING_N_FIBRE",
            "UNRESOLVED_NONEMPTY_UNIT_FIXING_N_FIBRE"))
    assert fibre_coverage == 2418
    assert topology["candidate_result_full_reopen_count"] == 1
    assert topology["reference_scope_reopen_count"] == 1
    assert topology["candidate_exact_n_group_count"] == 4
    assert topology["reference_complete_n_subject_group_count"] == 4
    assert topology["complete_n_unique_pair_execution_count"] == 16
    assert topology["candidate_c4_execution_count"] == 0
    assert topology["candidate_c5_execution_count"] == 0
    assert topology["candidate_julia_sp2_execution_count"] == 0
    assert body["scoped_exact_necessary_exclusion_authority"] is True
    assert body["standalone_without_bound_inputs_authority"] is False
    assert not any(body[field] for field in ACTION._FALSE_AUTHORITIES)
    assert all(row["body"]["exact_positive_allowed"] is False
               for row in body["rank_mismatch_receipts"])
    assert all(row["body"]["exact_positive_allowed"] is False
               for row in body["complete_n_fibre_receipts"])

    tampered = copy.deepcopy(document)
    tampered["body"]["coverage"]["cartesian_occurrence_pair_count"] -= 1
    _must_fail(lambda: ACTION._validate_prepared_dossier(
        tampered, candidate, reference, repo=ACTION.REPO, replay=True,
        replay_fibre=replay_once))
    tampered = copy.deepcopy(document)
    tampered["body"]["complete_n_fibre_receipts"].pop()
    _must_fail(lambda: ACTION._validate_prepared_dossier(
        tampered, candidate, reference, repo=ACTION.REPO, replay=True,
        replay_fibre=replay_once))
    tampered = copy.deepcopy(document)
    tampered["body"]["candidate_occurrence_index"][0][
        "candidate_occurrence_ordinal"] = 2
    _must_fail(lambda: ACTION._validate_prepared_dossier(
        tampered, candidate, reference, repo=ACTION.REPO, replay=True,
        replay_fibre=replay_once))

    cache = {}
    ACTION._cache_exact(cache, "collision", b"one", 1, "synthetic")
    _must_fail(lambda: ACTION._cache_exact(
        cache, "collision", b"two", 2, "synthetic"), errors=(
            ACTION.BoundedThreeDatabaseActionDisagreement,))
    _must_fail(lambda: BATCH.BoundedCandidateBatch({}))
    forged = object.__new__(BATCH.BoundedCandidateBatch)
    forged._prepared = candidate
    forged._seal = object()
    _must_fail(lambda: BATCH.require_candidate_batch(forged))
    malformed, malformed_raw = _candidate_document()
    malformed["body"]["identity_occurrences"].pop()
    malformed_raw = CI.canonical_bytes(malformed)
    _must_fail(lambda: BATCH._nonproduction_seal_prevalidated(
        malformed, malformed_raw,
        _token=BATCH._NONPRODUCTION_INJECTED_TEST_SEAM_TOKEN))

    plan = ACTION._plan(candidate, reference, ACTION.REPO)
    failure_calls = []

    def fail_second(source, product):
        failure_calls.append(True)
        if len(failure_calls) == 2:
            raise ACTION.FIBRE.CompleteBasedRingIsomorphismRejected(
                "synthetic pair failure")
        return _fibre_result(source, product)

    _must_fail(lambda: ACTION._execute_pairs(
        plan, enumerate_fibre=fail_second), errors=(
            ACTION.BoundedThreeDatabaseActionDisagreement,))
    assert len(failure_calls) == 2

    public = inspect.signature(ACTION.run).parameters
    assert list(public) == [
        "candidate_profile", "candidate_result_path",
        "candidate_result_root", "reference_scope_path", "artifact_roots",
        "output_path", "repo"]
    assert not any("callback" in name or "inject" in name for name in public)
    _must_fail(lambda: BATCH.reopen_candidate_batch(
        "not-registered", result_path="missing", result_root="missing"))

    direct_callpoints = (
        (BATCH.RANK3, "validate_result"),
        (BATCH, "_derive_prepared"),
        (ACTION.LEGACY, "_prepare_reference"),
        (ACTION.FIBRE, "enumerate_complete_fibre"),
        (ACTION, "_prepare_inputs"),
        (ACTION, "_load_exact"),
    )
    for owner, name in direct_callpoints:
        entered = []

        def injected(*_args, **_kwargs):
            entered.append(True)
            raise AssertionError("injected production callpoint entered")

        original = getattr(owner, name)
        setattr(owner, name, injected)
        with tempfile.TemporaryDirectory(
                prefix="autotqft-bounded-action-focused-") as root:
            output = os.path.join(root, ACTION.DOSSIER_FILE)
            try:
                _must_fail(lambda: ACTION.run(
                    candidate_profile=BATCH.PROFILE,
                    candidate_result_path=os.path.join(root, "missing"),
                    candidate_result_root=root,
                    reference_scope_path=os.path.join(root, "scope"),
                    artifact_roots={source_id: root
                                    for source_id in ACTION._SOURCE_IDS},
                    output_path=output))
                assert entered == [] and not os.path.lexists(output)
            finally:
                setattr(owner, name, original)
        ACTION._require_production_callpoints()

    with tempfile.TemporaryDirectory(
            prefix="autotqft-bounded-action-integration-focused-") as root:
        arguments = [
            "--candidate-result-root", root,
            "--reference-scope", os.path.join(root, "scope"),
            "--anyonwiki-artifact-root", root,
            "--gannon-hoehn-artifact-root", root,
            "--kac-artifact-root", root,
            "--output-dir", os.path.join(root, "output"),
            "--repo", ACTION.REPO,
        ]
        _must_fail(lambda: INTEGRATION.main(arguments), errors=(
            INTEGRATION.BoundedRank3ThreeDatabaseActionIntegrationRejected,))
        assert not os.path.lexists(os.path.join(root, "output"))
        for name in ("run", "validate_dossier"):
            entered = []

            def injected(*_args, **_kwargs):
                entered.append(True)
                raise AssertionError("injected integration action entered")

            original = getattr(ACTION, name)
            setattr(ACTION, name, injected)
            try:
                _must_fail(lambda: INTEGRATION.main([
                    *arguments, "--run-real-rank3-actions"]), errors=(
                    INTEGRATION.
                    BoundedRank3ThreeDatabaseActionIntegrationRejected,))
                assert entered == []
                assert not os.path.lexists(os.path.join(root, "output"))
            finally:
                setattr(ACTION, name, original)
            INTEGRATION._require_production_callpoints()

    print(
        "bounded_three_database_action_executor=PASS candidates=31 "
        "references=3848 pairs=119288 unique_fibres=16 "
        "exact_positive=false real_rank3_action=not_run")


if __name__ == "__main__":
    main()
