#!/usr/bin/env python3
"""Both frozen cohorts share one suite; pre-cut scientific bytes stay fixed."""

from __future__ import annotations

import copy
import hashlib
import inspect
import os
from pathlib import Path
import shutil
import sys
import tempfile
from unittest import mock

import jsonschema

import canonical_identity as CI
import causal_discovery_bounded_multi_n_runner_core as BASE

LOW_RANK = BASE.BoundedCohortRunner(2)
import causal_discovery_bounded_rank2_pilot_test as BASE_TEST
import causal_discovery_bounded_multi_n_runner_core as CORE
import causal_discovery_bounded_scientific_projection as PROJECTION


def _check_runner(rank):
    if rank == 3:
        _FUSION_OUTCOMES = {
            "R3_001": ("PROVED", "DISPROVED"),
            "R3_002": ("PROVED", "PROVED"),
            "R3_003": ("DISPROVED",),
            "R3_004": ("PROVED",),
        }
        _BRAIDING_OUTCOMES = {
            ("R3_001", 1): ("PROVED", "DISPROVED"),
            ("R3_002", 1): ("PROVED", "PROVED"),
            # Production verify_many retains this normal return, but intentionally
            # sends no persistent-worker transport for its empty selected batch.
            ("R3_002", 2): (),
            ("R3_004", 1): ("PROVED", "PROVED", "DISPROVED"),
        }
        n_counts = [10, 11, 14, 9]
        fusion_ordinals, braiding_ordinals = [1, 3, 6, 7], [2, 4, 5, 8]
        primary_batches, child_batches, survivor_count = 4, 3, 5
        _FOCUSED_SCIENTIFIC_PROJECTION_SHA256 = "b93f7be84870479c0a37e3bef61f5a3003955869a482c75e5bf2c60e7026f07f"
        _FOCUSED_SCIENTIFIC_PROJECTION_BYTE_COUNT = 79671
    else:
        _FUSION_OUTCOMES = {
            "R4_001": ("PROVED",),
            "R4_002": ("PROVED",),
            "R4_003": ("DISPROVED",),
            "R4_004": ("PROVED",),
            "R4_005": (),
            "R4_006": ("PROVED",),
            "R4_007": ("PROVED",),
            "R4_008": ("PROVED",),
            "R4_009": ("PROVED",),
            "R4_010": ("DISPROVED",),
        }
        _BRAIDING_OUTCOMES = {
            ("R4_001", 1): ("PROVED", "DISPROVED"),
            ("R4_002", 1): ("PROVED", "PROVED"),
            # Production verify_many retains this normal return, but intentionally
            # sends no persistent-worker transport for its empty selected batch.
            ("R4_004", 1): (),
            ("R4_006", 1): ("DISPROVED",),
            ("R4_007", 1): ("PROVED",),
            ("R4_008", 1): ("PROVED", "DISPROVED", "PROVED"),
            ("R4_009", 1): ("PROVED",),
        }
        n_counts = [16, 20, 24, 22, 30, 25, 16, 24, 18, 19]
        fusion_ordinals = [1, 3, 5, 6, 8, 9, 11, 13, 15, 17]
        braiding_ordinals = [2, 4, 7, 10, 12, 14, 16]
        primary_batches, child_batches, survivor_count = 9, 6, 7
        _FOCUSED_SCIENTIFIC_PROJECTION_SHA256 = "556717168a3b26ebc6c2100809dea65af23c1a23f707968efca5a60870c9b7ff"
        _FOCUSED_SCIENTIFIC_PROJECTION_BYTE_COUNT = 125710

    RUNNER = CORE.BoundedCohortRunner(rank)
    initial_runner_state = vars(RUNNER).copy()

    class _Attempt(BASE_TEST._Attempt):
        def verify_many(self, **keywords):
            if self.verifications:
                return super().verify_many(**keywords)
            assert keywords["verifier_session"] is self.verifier
            if self.role == "fusion":
                assert "parent_verification" not in keywords
            else:
                assert keywords["parent_verification"] is not None
            return ()


    def _must_fail(action):
        try:
            action()
        except (CORE.BoundedCohortRejected, jsonschema.ValidationError,
                ValueError, TypeError):
            return
        raise AssertionError(f"off-contract bounded rank-{rank} data was accepted")


    def _must_be_unavailable(action):
        try:
            action()
        except CORE.BoundedCohortUnavailable:
            return
        raise AssertionError(f"rank-{rank} operational failure became a verdict")


    def _supervisors(cohort, proposer, verifier):
        ring_by_input = {
            row["input_reference"]["artifact_id"]: row["ring_id"]
            for row in cohort["rings"]
        }

        def fusion(reference, _raw, **keywords):
            assert keywords["proposal_session"] is proposer
            assert keywords["source_mode"] == "source_blind_discovery"
            assert keywords["attempt_nonce"].startswith(f"rank{rank}-bounded-")
            ring_id = ring_by_input[reference["artifact_id"]]
            proposer.dispatch("fusion", keywords["invocation_ordinal"])
            rows = [
                BASE_TEST._Verification(
                    ring_id, ordinal, outcome, "fusion")
                for ordinal, outcome in enumerate(
                    _FUSION_OUTCOMES[ring_id], 1)
            ]
            return _Attempt(
                f"synthetic-rank{rank}-%s-f" % ring_id.lower(), "fusion", rows,
                verifier)

        def braiding(parent, **keywords):
            assert keywords["proposal_session"] is proposer
            assert keywords["source_mode"] == "source_blind_discovery"
            assert keywords["attempt_nonce"].startswith(f"rank{rank}-bounded-")
            proposer.dispatch("braiding", keywords["invocation_ordinal"])
            rows = [
                BASE_TEST._Verification(
                    parent.ring_id, ordinal, outcome, "braiding", parent)
                for ordinal, outcome in enumerate(
                    _BRAIDING_OUTCOMES[(parent.ring_id, parent.ordinal)], 1)
            ]
            return _Attempt(
                f"synthetic-rank{rank}-%s-r-%02d" % (
                    parent.ring_id.lower(), parent.ordinal),
                "braiding", rows, verifier)

        return fusion, braiding


    def _identity(locator, ring_runs):
        ordinal = locator["survivor_ordinal"]
        run = ring_runs[locator["cohort_ordinal"] - 1]
        fusion_summary = run["fusion_attempt"]
        parent_row = fusion_summary["verification_rows"][
            locator["parent_verification_ordinal"] - 1]
        braided_summary = run["braiding_attempts"][
            locator["braiding_attempt_ordinal"] - 1]["attempt"]
        child_row = braided_summary["verification_rows"][
            locator["child_verification_ordinal"] - 1]
        return {
            "schema": f"synthetic-rank{rank}-survivor-identity@v1",
            "result_id": f"synthetic-rank{rank}-survivor-%04d" % ordinal,
            "body": {
                "fusion_archive_binding": (
                    BASE._PRODUCTION_EXPECTED_ARCHIVE_BINDING(
                        fusion_summary, parent_row)),
                "braided_archive_binding": (
                    BASE._PRODUCTION_EXPECTED_ARCHIVE_BINDING(
                        braided_summary, child_row)),
                "fusion_semantic_parent": {
                    "id": f"synthetic-rank{rank}-f-%04d" % ordinal},
                "semantic_subject": {
                    "id": f"synthetic-rank{rank}-r-%04d" % ordinal},
                "equivalence_ruleset": "equivalence@v1-joint-fr-gauge@2",
            },
        }


    def _remint_validity(document):
        document["validity_freeze_id"] = RUNNER._validity_id(document["body"])
        return document


    def _projection_differential():
        """Prove shared parameter extraction preserves rank-two science."""
        cohort = LOW_RANK.load_cohort()
        proposer_a = BASE_TEST._Proposer()
        verifier_a = BASE_TEST._Verifier()
        fusion_a, braiding_a = BASE_TEST._supervisors(
            cohort, proposer_a, verifier_a)
        legacy_nonces = []

        def record_legacy(supervisor):
            def recorded(*args, **kwargs):
                legacy_nonces.append(kwargs["attempt_nonce"])
                return supervisor(*args, **kwargs)
            return recorded

        legacy_runs, legacy_survivors = LOW_RANK._execute_search_phase(
            cohort, base_directory="/synthetic/rank2-a", environment={},
            proposer=proposer_a, verifier=verifier_a,
            supervise_fusion=record_legacy(fusion_a),
            supervise_braiding=record_legacy(braiding_a),
            summarize=BASE_TEST._summary)
        proposer_b = BASE_TEST._Proposer()
        verifier_b = BASE_TEST._Verifier()
        fusion_b, braiding_b = BASE_TEST._supervisors(
            cohort, proposer_b, verifier_b)
        extracted_nonces = []

        def record_extracted(supervisor):
            def recorded(*args, **kwargs):
                extracted_nonces.append(kwargs["attempt_nonce"])
                return supervisor(*args, **kwargs)
            return recorded

        extracted_runs, extracted_survivors = LOW_RANK._execute_search_phase(
            cohort, base_directory="/synthetic/rank2-b", environment={},
            proposer=proposer_b, verifier=verifier_b,
            supervise_fusion=record_extracted(fusion_b),
            supervise_braiding=record_extracted(braiding_b),
            summarize=BASE_TEST._summary)
        assert legacy_nonces == extracted_nonces
        assert legacy_nonces and all(
            nonce.startswith("rank2-pilot-") for nonce in legacy_nonces)
        assert legacy_runs == extracted_runs
        assert [row[0] for row in legacy_survivors] == [
            row[0] for row in extracted_survivors]
        locators = [row[0] for row in legacy_survivors]
        assert BASE.identity_occurrence_ids(locators, occurrence_id_prefix='bounded-rank2-survivor-') == (
            BASE.identity_occurrence_ids(
                locators, occurrence_id_prefix="bounded-rank2-survivor-"))

        topology = LOW_RANK._topology_observation(
            proposer_a.telemetry, verifier_a.telemetry, legacy_runs)
        validity = LOW_RANK._validity_document(
            cohort,
            BASE_TEST._reference(
                "rank2-projection-session", BASE.PROPOSER_CAMPAIGN.SNAPSHOT_SCHEMA),
            legacy_runs, legacy_survivors, topology)
        identities = [_identity(locator, legacy_runs) for locator in locators]
        result = LOW_RANK._result_document(validity, identities)
        projection = PROJECTION.scientific_projection(result, validity)

        # Implementation/provenance-only remint must not become false science.
        provenance_only = copy.deepcopy(validity)
        provenance_only["body"]["implementation"]["profile"] += "-successor"
        _reminted_body = provenance_only["body"]
        provenance_only["validity_freeze_id"] = LOW_RANK._validity_id(_reminted_body)
        reminted_result = copy.deepcopy(result)
        reminted_result["body"]["validity_freeze"]["artifact_id"] = (
            provenance_only["validity_freeze_id"])
        reminted_result["body"]["validity_freeze"]["sha256"] = "f" * 64
        reminted_result["body"]["validity_freeze"]["byte_count"] += 1
        assert PROJECTION.scientific_projection(
            reminted_result, provenance_only) == projection

        # A real scientific mutation remains visible even when rehashed.
        scientific_change = copy.deepcopy(validity)
        scientific_change["body"]["ring_runs"][0]["fusion_attempt"][
            "verification_rows"][0]["receipt"]["body"]["outcome"] = "DISPROVED"
        assert PROJECTION.scientific_projection(
            result, scientific_change) != projection
        cap_change = copy.deepcopy(validity)
        cap_change["body"]["operational_scope"][
            "operational_count_cap_applied"] = True
        assert PROJECTION.scientific_projection(
            result, cap_change) != projection
        identity_change = copy.deepcopy(result)
        identity_change["body"]["identity_occurrences"][0][
            "survivor_identity_result"]["body"]["semantic_subject"]["id"] += "-x"
        assert PROJECTION.scientific_projection(
            identity_change, validity) != projection


    _projection_differential()

    for function in (RUNNER.run, RUNNER.load_cohort):
        signature = inspect.signature(function)
        assert all(name not in signature.parameters for name in (
            "record_ids", "subset", "first_ordinal", "timeout", "ram_cap",
            "candidate_cap", "rank_cap", "expected_outcomes", "kb_dir",
            "external_database"))

    cohort = RUNNER.load_cohort()
    assert cohort["ring_count"] == len(n_counts)
    assert tuple(row["ring_id"] for row in cohort["rings"]) == (
        RUNNER.cohort_ids)
    assert [row["cohort_ordinal"] for row in cohort["rings"]] == (
        list(range(1, len(n_counts) + 1)))
    assert [len(row["input_spec"]["N"]) for row in cohort["rings"]] == (
        n_counts)
    assert sum(len(row["input_spec"]["N"])
               for row in cohort["rings"]) == (
                   RUNNER.n_row_count) == sum(n_counts)
    assert all(row["categorical_rank"] == rank for row in cohort["rings"])
    assert cohort[f"rank{rank}_manifest_id"] == RUNNER.frozen_manifest_id

    hostile = dict(os.environ)
    for key in set(BASE.DISCOVERY_CAMPAIGN.EXTERNAL_SOURCE_ENVIRONMENT) | {
            "KB_DIR"}:
        hostile[key] = f"/must/not/reach/rank{rank}"
    clean = RUNNER._source_blind_environment(hostile)
    assert not (set(BASE.DISCOVERY_CAMPAIGN.EXTERNAL_SOURCE_ENVIRONMENT) &
                set(clean))
    assert "KB_DIR" not in clean
    expected_julia_project = os.path.realpath(os.path.join(
        CORE.REPO, "prototype", "jl"))
    assert os.path.realpath(clean["JULIA_VERIFY_PROJECT"]) == (
        expected_julia_project)
    assert RUNNER._require_julia_project(clean, CORE.REPO) == (
        expected_julia_project)

    with tempfile.TemporaryDirectory(
            prefix=f"autotqft-bounded-rank{rank}-foreign-") as foreign:
        missing_julia = dict(hostile)
        missing_julia.pop("JULIA_BIN", None)
        missing_julia_output = os.path.join(foreign, "missing-julia-output")
        _must_fail(lambda: RUNNER.run(
            output_dir=missing_julia_output, environment=missing_julia))
        assert not os.path.lexists(missing_julia_output)

        _must_fail(lambda: RUNNER.load_cohort(repo=foreign))
        _must_fail(lambda: RUNNER._implementation_binding(repo=foreign))
        foreign_output = os.path.join(foreign, "foreign-repo-output")
        _must_fail(lambda: RUNNER.run(
            output_dir=foreign_output, repo=foreign,
            environment=hostile))
        assert not os.path.lexists(foreign_output)
        _must_fail(lambda: CORE.main(["--rank", str(rank),
            "validate", os.path.join(foreign, "absent-result.json"),
            "--repo", foreign]))

        original_projection_file = PROJECTION.__file__
        PROJECTION.__file__ = os.path.join(
            foreign, "causal_discovery_bounded_scientific_projection.py")
        try:
            _must_fail(lambda: RUNNER.load_cohort())
        finally:
            PROJECTION.__file__ = original_projection_file

        original_core_file = CORE.__file__
        CORE.__file__ = os.path.join(
            foreign, "causal_discovery_bounded_multi_n_runner_core.py")
        try:
            _must_fail(lambda: RUNNER.load_cohort())
        finally:
            CORE.__file__ = original_core_file

        foreign_environment = dict(hostile)
        foreign_environment["JULIA_VERIFY_PROJECT"] = foreign
        search_entries = []
        search_code = RUNNER._search_phase.__code__

        def search_profiler(frame, event, _argument):
            if event == "call" and frame.f_code is search_code:
                search_entries.append(True)
            return search_profiler

        project_output = os.path.join(foreign, "foreign-project-output")
        sys.setprofile(search_profiler)
        try:
            _must_fail(lambda: RUNNER.run(
                output_dir=project_output,
                environment=foreign_environment))
        finally:
            sys.setprofile(None)
        assert search_entries == []
        assert not os.path.lexists(project_output)

    proposer = BASE_TEST._Proposer()
    verifier = BASE_TEST._Verifier()
    fusion, braiding = _supervisors(cohort, proposer, verifier)
    _must_fail(lambda: RUNNER._nonproduction_injected_search_phase(
        cohort, base_directory=f"/synthetic/rank{rank}", environment=clean,
        proposer=proposer, verifier=verifier,
        supervise_fusion=fusion, supervise_braiding=braiding,
        summarize=BASE_TEST._summary))
    ring_runs, live_survivors = RUNNER._nonproduction_injected_search_phase(
        cohort, base_directory=f"/synthetic/rank{rank}", environment=clean,
        proposer=proposer, verifier=verifier,
        supervise_fusion=fusion, supervise_braiding=braiding,
        summarize=BASE_TEST._summary,
        _token=CORE._NONPRODUCTION_INJECTED_TEST_SEAM_TOKEN)
    assert [row["fusion_request_ordinal"] for row in ring_runs] == fusion_ordinals
    assert [
        child["request_ordinal"] for run in ring_runs
        for child in run["braiding_attempts"]] == braiding_ordinals
    assert proposer.request_count == len(fusion_ordinals) + len(braiding_ordinals)
    assert proposer.fusion_count == len(fusion_ordinals)
    assert proposer.braiding_count == len(braiding_ordinals)
    assert verifier.primary_batches == primary_batches
    assert verifier.child_batches == child_batches
    assert len(live_survivors) == survivor_count
    assert [row[0]["survivor_ordinal"] for row in live_survivors] == (
        list(range(1, survivor_count + 1)))

    topology = RUNNER._topology_observation(
        proposer.telemetry, verifier.telemetry, ring_runs)
    assert topology["primary_verification_invocation_count"] == len(fusion_ordinals)
    assert topology["braided_child_verification_invocation_count"] == len(braiding_ordinals)
    assert topology["primary_empty_verification_invocation_count"] == (1 if rank == 4 else 0)
    assert topology[
        "braided_child_empty_verification_invocation_count"] == 1
    assert topology["primary_verification_batch_count"] == primary_batches
    assert topology["braided_child_verification_batch_count"] == child_batches

    # An observed worker count outside the exact nonempty-batch relation
    # remains fail-closed.  Actual/expected are exact, verdict-inert evidence.
    mismatched_telemetry = verifier.telemetry
    mismatched_telemetry["braided_child_batch_count"] += 1
    try:
        RUNNER._topology_observation(
            proposer.telemetry, mismatched_telemetry, ring_runs)
    except CORE.BoundedCohortTopologyUnavailable as exc:
        diagnostic = exc.diagnostic
    else:
        raise AssertionError(f"rank-{rank} topology mismatch became PASS")
    assert diagnostic["actual"][
        "braided_child_verification_batch_count"] == child_batches + 1
    assert diagnostic["expected"][
        "braided_child_verification_batch_count"] == child_batches
    assert diagnostic["expected"][
        "braided_child_verification_invocation_count"] == len(braiding_ordinals)
    assert diagnostic["expected"][
        "braided_child_empty_verification_invocation_count"] == 1
    assert diagnostic["scientific_authority"] is False
    assert diagnostic["verdict_authority"] is False
    assert diagnostic["persistent_artifact_authority"] is False
    session_binding = BASE_TEST._reference(
        f"synthetic-rank{rank}-session", BASE.PROPOSER_CAMPAIGN.SNAPSHOT_SCHEMA)
    validity = RUNNER._validity_document(
        cohort, session_binding, ring_runs, live_survivors, topology)
    RUNNER._schema_validator().validate(validity)
    implementation_paths = [
        row["relative_path"]
        for row in validity["body"]["implementation"]["files"]]
    assert len(implementation_paths) == len(set(implementation_paths))
    assert "prototype/causal_discovery_bounded_rank2_pilot.py" not in implementation_paths
    assert implementation_paths.count(
        "prototype/causal_discovery_bounded_multi_n_runner_core.py") == 1
    core_implementation_row = next(
        row for row in validity["body"]["implementation"]["files"]
        if row["relative_path"].endswith("bounded_multi_n_runner_core.py"))
    with open(CORE.__file__, "rb") as core_handle:
        core_raw = core_handle.read()
    assert core_implementation_row["byte_count"] == len(core_raw)
    assert core_implementation_row["sha256"] == CORE._sha256(core_raw)
    assert validity["body"]["operational_scope"] == {
        "operational_rank_cap_applied": False,
        "operational_count_cap_applied": False,
        "diagnostic_wall_time_stop_seconds": None,
        "diagnostic_process_tree_memory_stop_bytes": None,
        "worker_count": 1,
        "time_for_space_substitution": False,
    }
    assert all(validity["body"][field] is False
               for field in CORE._FALSE_AUTHORITIES)

    with tempfile.TemporaryDirectory(
            prefix=f"autotqft-bounded-rank{rank}-focused-") as root:
        foreign_repo = os.path.join(root, "foreign-repository")
        _must_fail(lambda: RUNNER._validity_document(
            cohort, session_binding, ring_runs, live_survivors, topology,
            repo=foreign_repo))
        _must_fail(lambda: RUNNER.validate_validity_freeze(
            validity, result_root=root, repo=foreign_repo,
            full_archive_reopen=False))
        validity_path = os.path.join(root, RUNNER.validity_file)
        RUNNER._write_new(validity_path, validity)
        frozen, raw = RUNNER._load_exact(
            validity_path, f"focused rank-{rank} validity freeze")
        assert raw == CI.canonical_bytes(validity)
        RUNNER.validate_validity_freeze(
            frozen, result_root=root, full_archive_reopen=False)
        freeze_reopened = True

        batch_calls = []
        immediate_calls = []
        joins = []

        def resolve_batch(occurrences, *, environment):
            assert freeze_reopened
            assert environment is clean
            expected = [
                f"bounded-rank{rank}-survivor-%04d" % ordinal
                for ordinal in range(1, len(live_survivors) + 1)
            ]
            assert [row["occurrence_id"] for row in occurrences] == expected
            assert [
                (row["fusion_verification"], row["braided_verification"])
                for row in occurrences
            ] == [(row[1], row[2]) for row in live_survivors]
            batch_calls.append(tuple(expected))
            return {"occurrences": list(occurrences)}

        def validate_batch(handle):
            immediate_calls.append(True)
            occurrence_ids = [
                row["occurrence_id"] for row in handle["occurrences"]]
            return {
                "body": {
                    "occurrence_ids": occurrence_ids,
                    "occurrence_results": [
                        {"occurrence_id": occurrence_id,
                         "result": _identity(locator, ring_runs)}
                        for occurrence_id, (locator, _fusion, _braided) in zip(
                            occurrence_ids, live_survivors)
                    ],
                    "occurrence_count": len(occurrence_ids),
                    "kernel_process_launch_count": 1 if occurrence_ids else 0,
                    "braided_identity_evaluation_count": len(occurrence_ids),
                    "c4_execution_count": 0,
                    "c5_execution_count": 0,
                    "all_occurrences_reopened_before_kernel_launch": True,
                    "all_occurrences_evaluated": True,
                    "occurrence_order_preserved": True,
                    "mathematical_identity_deduplication_used": False,
                    "atomic_full_batch_result": True,
                },
            }

        def join(identity, locator, frozen_cohort, frozen_runs):
            assert frozen_cohort == cohort and frozen_runs == ring_runs
            assert identity["result_id"].endswith(
                "%04d" % locator["survivor_ordinal"])
            joins.append(locator["survivor_ordinal"])

        _must_fail(lambda: RUNNER._nonproduction_injected_identity_phase(
            frozen, live_survivors, environment=clean,
            resolve_batch=resolve_batch,
            validate_immediate_batch=validate_batch, validate_join=join))
        identities = RUNNER._nonproduction_injected_identity_phase(
            frozen, live_survivors, environment=clean,
            resolve_batch=resolve_batch,
            validate_immediate_batch=validate_batch, validate_join=join,
            _token=CORE._NONPRODUCTION_INJECTED_TEST_SEAM_TOKEN)
        assert len(batch_calls) == len(immediate_calls) == 1
        assert len(identities) == len(live_survivors) == survivor_count
        assert joins == list(range(1, survivor_count + 1))

        empty_frozen = copy.deepcopy(frozen)
        empty_frozen["body"]["survivor_locators"] = []
        empty_calls = []

        def resolve_empty(occurrences, *, environment):
            assert environment is clean
            assert occurrences == []
            empty_calls.append(True)
            return {"occurrences": []}

        def validate_empty(handle):
            document = validate_batch(handle)
            assert document["body"]["kernel_process_launch_count"] == 0
            assert document["body"][
                "braided_identity_evaluation_count"] == 0
            return document

        assert RUNNER._nonproduction_injected_identity_phase(
            empty_frozen, [], environment=clean,
            resolve_batch=resolve_empty,
            validate_immediate_batch=validate_empty, validate_join=join,
            _token=CORE._NONPRODUCTION_INJECTED_TEST_SEAM_TOKEN) == []
        assert empty_calls == [True]
        assert joins == list(range(1, survivor_count + 1))

        malformed_joins = []

        def dropped_batch(handle):
            document = validate_batch(handle)
            document["body"]["occurrence_results"].pop()
            return document

        _must_fail(lambda: RUNNER._nonproduction_injected_identity_phase(
            frozen, live_survivors, environment=clean,
            resolve_batch=resolve_batch,
            validate_immediate_batch=dropped_batch,
            validate_join=lambda *_args: malformed_joins.append(True),
            _token=CORE._NONPRODUCTION_INJECTED_TEST_SEAM_TOKEN))
        assert malformed_joins == []

        failure_joins = []

        def unavailable_batch(_occurrences, *, environment):
            assert environment is clean
            raise BASE.SURVIVOR.CausalSurvivorIdentityUnavailable(
                "synthetic unavailable")

        _must_be_unavailable(
            lambda: RUNNER._nonproduction_injected_identity_phase(
                frozen, live_survivors, environment=clean,
                resolve_batch=unavailable_batch,
                validate_immediate_batch=lambda _handle: None,
                validate_join=lambda *_args: failure_joins.append(True),
                _token=CORE._NONPRODUCTION_INJECTED_TEST_SEAM_TOKEN))
        assert failure_joins == []
        assert not os.path.exists(os.path.join(root, RUNNER.result_file))

        result = RUNNER._result_document(frozen, identities)
        _must_fail(lambda: RUNNER._result_document(
            frozen, identities, repo=foreign_repo))
        RUNNER._schema_validator().validate(result)
        assert result["body"]["identity_kernel_execution_count"] == survivor_count
        assert result["body"][
            "all_exact_valid_identity_occurrences_retained"] is True
        assert result["body"]["first_positive_short_circuit_used"] is False
        assert all(row["status"] == "NOT_EVALUATED"
                   for row in result["body"]["external_databases"])
        assert result["body"]["own_canon"]["lookup_performed"] is False
        projection = RUNNER.scientific_projection(result, frozen)
        assert projection["identity_occurrence_count"] == survivor_count
        assert len(projection["validity"]["ring_runs"]) == len(n_counts)
        projection_raw = CI.canonical_bytes(projection)
        assert len(projection_raw) == _FOCUSED_SCIENTIFIC_PROJECTION_BYTE_COUNT
        assert hashlib.sha256(projection_raw).hexdigest() == (
            _FOCUSED_SCIENTIFIC_PROJECTION_SHA256)

        result_path = os.path.join(root, RUNNER.result_file)
        RUNNER._write_new(result_path, result)
        reopened, reopened_raw = RUNNER._load_exact(
            result_path, f"focused rank-{rank} result")
        assert reopened_raw == CI.canonical_bytes(result)
        _must_fail(lambda: RUNNER.validate_immediate_result(
            reopened, frozen, result_root=root, repo=foreign_repo,
            _token=CORE._IMMEDIATE_VALIDATION_TOKEN))
        _must_fail(lambda: RUNNER.validate_result(
            reopened, result_root=root, repo=foreign_repo))

        original_freeze = RUNNER.validate_validity_freeze
        original_identity = (
            BASE._PRODUCTION_VALIDATE_IDENTITY_DOCUMENT)
        original_singleton = BASE.SURVIVOR._run_kernel
        original_batch = BASE.SURVIVOR._run_kernel_batch
        original_c4 = BASE.ATTEMPT.ADAPTER.OBJECT.execute_closed_presentation
        original_c5 = (
            BASE.ATTEMPT.ADAPTER.CHILD.execute_braided_child_presentation)
        identity_validations = []
        forbidden = []

        def freeze_without_archive_io(
                document, *, result_root, repo=CORE.REPO,
                full_archive_reopen=True):
            assert full_archive_reopen is True
            return original_freeze(
                document, result_root=result_root, repo=repo,
                full_archive_reopen=False)

        def validate_identity(document):
            identity_validations.append(document["result_id"])
            return document

        def forbidden_execution(*_args, **_kwargs):
            forbidden.append(True)
            raise AssertionError(f"persisted rank-{rank} replay reran C4/C5/Julia SP2")

        RUNNER.validate_validity_freeze = (
            freeze_without_archive_io)
        BASE._PRODUCTION_VALIDATE_IDENTITY_DOCUMENT = validate_identity
        BASE.SURVIVOR._run_kernel = forbidden_execution
        BASE.SURVIVOR._run_kernel_batch = forbidden_execution
        BASE.ATTEMPT.ADAPTER.OBJECT.execute_closed_presentation = (
            forbidden_execution)
        BASE.ATTEMPT.ADAPTER.CHILD.execute_braided_child_presentation = (
            forbidden_execution)
        try:
            assert RUNNER.validate_result(
                reopened, result_root=root) == reopened
            # A completed archive is not invalidated by retirement of its
            # producer source. Reading must not even ask for current hashes.
            RUNNER._implementation_binding = forbidden_execution
            try:
                assert RUNNER.validate_result(reopened, result_root=root) == reopened
            finally:
                del RUNNER._implementation_binding
        finally:
            del RUNNER.validate_validity_freeze
            BASE._PRODUCTION_VALIDATE_IDENTITY_DOCUMENT = original_identity
            BASE.SURVIVOR._run_kernel = original_singleton
            BASE.SURVIVOR._run_kernel_batch = original_batch
            BASE.ATTEMPT.ADAPTER.OBJECT.execute_closed_presentation = original_c4
            BASE.ATTEMPT.ADAPTER.CHILD.execute_braided_child_presentation = (
                original_c5)
        assert len(identity_validations) == 2 * survivor_count
        assert forbidden == []

        missing = copy.deepcopy(validity)
        missing["body"]["survivor_locators"].pop()
        _must_fail(lambda: RUNNER.validate_validity_freeze(
            _remint_validity(missing), result_root=root,
            full_archive_reopen=False))
        skipped = copy.deepcopy(validity)
        skipped["body"]["ring_runs"][1]["braiding_attempts"].pop()
        _must_fail(lambda: RUNNER.validate_validity_freeze(
            _remint_validity(skipped), result_root=root,
            full_archive_reopen=False))
        noncontiguous = copy.deepcopy(validity)
        noncontiguous["body"]["ring_runs"][3][
            "fusion_request_ordinal"] = 80
        _must_fail(lambda: RUNNER.validate_validity_freeze(
            _remint_validity(noncontiguous), result_root=root,
            full_archive_reopen=False))
        capped = copy.deepcopy(validity)
        capped["body"]["operational_scope"][
            "operational_count_cap_applied"] = True
        _must_fail(lambda: RUNNER._schema_validator().validate(capped))
        invented = copy.deepcopy(result)
        invented["body"]["external_databases"][0]["status"] = "MATCHED"
        _must_fail(lambda: RUNNER._schema_validator().validate(invented))
        novelty = copy.deepcopy(result)
        novelty["body"]["novelty_authority"] = True
        _must_fail(lambda: RUNNER._schema_validator().validate(novelty))
        core_path_drift = copy.deepcopy(validity)
        core_path_row = next(
            row for row in core_path_drift["body"]["implementation"]["files"]
            if row["relative_path"].endswith(
                "bounded_multi_n_runner_core.py"))
        core_path_row["relative_path"] += ".forged"
        # Changed self-consistent producer metadata is readable historical
        # provenance, but must not be accepted as this fresh execution.
        archived = _remint_validity(core_path_drift)
        RUNNER.validate_validity_freeze(archived, result_root=root, full_archive_reopen=False)
        fresh_drift = copy.deepcopy(result)
        fresh_drift["body"]["implementation"] = archived["body"]["implementation"]
        _must_fail(lambda: RUNNER.validate_immediate_result(
            fresh_drift, archived, result_root=root,
            _token=CORE._IMMEDIATE_VALIDATION_TOKEN))
        core_digest_drift = copy.deepcopy(validity)
        core_digest_row = next(
            row for row in core_digest_drift["body"]["implementation"]["files"]
            if row["relative_path"].endswith(
                "bounded_multi_n_runner_core.py"))
        core_digest_row["sha256"] = "0" * 64
        _must_fail(lambda: RUNNER.validate_validity_freeze(
            core_digest_drift, result_root=root, full_archive_reopen=False))
        for invalid_path in ("../outside.py", "/absolute.py", "./local.py", "a//b.py", "a\\b.py"):
            malformed = copy.deepcopy(validity)
            malformed["body"]["implementation"]["files"][0]["relative_path"] = invalid_path
            _must_fail(lambda: RUNNER.validate_validity_freeze(
                _remint_validity(malformed), result_root=root, full_archive_reopen=False))
        duplicated = copy.deepcopy(validity)
        duplicated["body"]["implementation"]["files"].append(
            copy.deepcopy(duplicated["body"]["implementation"]["files"][0]))
        _must_fail(lambda: RUNNER.validate_validity_freeze(
            _remint_validity(duplicated), result_root=root, full_archive_reopen=False))

    entered = []

    def synthetic_callpoint(*_args, **_kwargs):
        entered.append(True)
        raise AssertionError(f"synthetic callpoint entered rank-{rank} public run")

    def rejected_public_patch(owner, name):
        original = getattr(owner, name)
        own_attribute = name in vars(owner)
        setattr(owner, name, synthetic_callpoint)
        try:
            with tempfile.TemporaryDirectory(prefix="autotqft-cohort-binding-") as root:
                output = os.path.join(root, "output")
                _must_fail(lambda: RUNNER.run(output_dir=output, environment=hostile))
                assert not os.path.lexists(output)
        finally:
            if own_attribute:
                setattr(owner, name, original)
            else:
                delattr(owner, name)
        assert entered == []

    # Check actual dependencies, captured external calls and class/instance methods.
    for owner, names in (
            (PROJECTION, ("scientific_projection",)),
            (CORE, ("execute_search_phase", "verification_invocation_profile",
                    "topology_observation", "identity_occurrence_ids",
                    "execute_identity_batch_phase")),
            (BASE, ("_PRODUCTION_RESOLVE_IDENTITY_BATCH", "_PRODUCTION_VALIDATE_IDENTITY_DOCUMENT")),
    ):
        for name in names:
            rejected_public_patch(owner, name)
    for name, value in vars(CORE.BoundedCohortRunner).items():
        if callable(value) and name not in ("run", "__init__"):
            rejected_public_patch(RUNNER, name)
            rejected_public_patch(CORE.BoundedCohortRunner, name)

    for bad_rank in (True, False, 1, 5, "3", None):
        _must_fail(lambda: CORE.BoundedCohortRunner(bad_rank))
    foreign_contract = CORE.BoundedCohortRunner(7 - rank)
    _must_fail(lambda: foreign_contract.validate_validity_freeze(
        validity, result_root="/synthetic/cohort", full_archive_reopen=False))
    assert vars(RUNNER) == initial_runner_state
    assert callable(RUNNER.run)
    RUNNER._require_production_callpoints()
    print(f"bounded cohort rank {rank}: pre-cut exact projection, complete accounting, "
          "atomic identity, archive/authority/callpoint controls PASS")


def _check_manifest(rank):
    runner = CORE.BoundedCohortRunner(rank)
    assert set(inspect.signature(runner.load_manifest).parameters) == {"path", "repo"}
    assert set(inspect.signature(runner._load_manifest_records).parameters) == {"path", "repo"}
    source_bytes = runner.manifest_path.read_bytes()
    manifest = runner.load_manifest()
    assert manifest == CI.loads_exact_json(source_bytes.decode("utf-8"))
    assert manifest["manifest_id"] == runner.frozen_manifest_id
    assert manifest["manifest_id"] == runner._manifest_identity(manifest["body"])
    assert all(value is False for value in manifest["body"]["authority_boundaries"].values())
    records = runner._load_manifest_records()["records"]
    assert tuple(row["ring_id"] for row in records) == runner.cohort_ids
    assert [row["cohort_ordinal"] for row in records] == list(range(1, runner.record_count + 1))
    assert sum(len(row["source_record"]["N"]) for row in records) == runner.n_row_count
    assert all(row["source_record"]["rank"] == rank for row in records)
    assert [hashlib.sha256(CI.canonical_bytes(row["source_record"])).hexdigest()
            for row in records] == [row["source_record_sha256"]
                for row in manifest["body"]["cohort"]["records"]]

    def reject(action, label):
        try:
            action()
        except (ValueError, TypeError):
            return
        raise AssertionError("frozen manifest accepted " + label)

    with tempfile.TemporaryDirectory(prefix="bounded-manifest-control-") as temporary:
        directory = Path(temporary)
        source_root = directory / "source-only"
        source_root.mkdir()
        shutil.copytree(Path(CORE.REPO, "rings"), source_root / "rings")
        assert not (source_root / "kb").exists() and not (source_root / "sources").exists()
        poisoned = {name: str(directory / ("absent-" + name)) for name in (
            "KB_DIR", "ANYONWIKI_DIR", "GANNONHOEHN_DIR", "KAC_ARCHIVE")}
        with mock.patch.dict(os.environ, poisoned, clear=False):
            assert runner.load_manifest(repo=source_root) == manifest
            assert runner._load_manifest_records(repo=source_root)["records"] == records
        source = source_root / "rings" / f"rings_rank{rank}.json"
        changed_source = CI.loads_exact_json(source.read_text(encoding="utf-8"))
        changed_source["replay"]["rings"][0]["N"][0][3] = 2
        source.write_bytes(CI.canonical_bytes(changed_source))
        reject(lambda: runner.load_manifest(repo=source_root), "changed released N")
        reject(lambda: runner._manifest_source_binding(
            source_root, "../outside.json", "rings@v2"), "an escaping source path")

        changed_path = directory / "changed.json"
        mutations = [
            (lambda d: d["body"]["cohort"]["records"].pop(), "omitted source record"),
            (lambda d: d["body"]["cohort"]["records"].reverse(), "reordered source records"),
            (lambda d: d["body"]["cohort"]["records"].__setitem__(
                1, copy.deepcopy(d["body"]["cohort"]["records"][0])), "duplicate source record"),
            (lambda d: d["body"]["cohort"]["records"][0].__setitem__(
                "source_record_sha256", "f" * 64), "changed source record digest"),
            (lambda d: d["body"]["source_binding"]["rank_file"].__setitem__(
                "sha256", "e" * 64), "changed released rank-file pin"),
            (lambda d: d["body"]["selection_contract"].__setitem__(
                "external_database_used_for_selection", True), "external selection input"),
            (lambda d: d["body"]["selection_contract"].__setitem__(
                "historical_solver_result_used_for_selection", True), "historical solver input"),
            (lambda d: d["body"]["future_execution_contract"].__setitem__(
                "arbitrary_subset_may_claim_cohort_completion", True), "subset authority"),
            (lambda d: d["body"]["future_execution_contract"].__setitem__(
                "timeout_ram_candidate_count_or_rank_scientific_cap_applied", True), "scientific cap"),
            (lambda d: d["body"]["authority_boundaries"].__setitem__(
                "search_execution_authority", True), "execution authority"),
            (lambda d: d["body"].__setitem__("unexpected", 1), "extra body property"),
        ]
        if rank == 4:
            contract = manifest["body"]["future_execution_contract"]
            assert contract["one_atomic_exact_sp2_batch_for_all_retained_occurrences_required"]
            assert contract["empty_survivor_set_must_launch_zero_sp2_processes"]
            assert contract["every_normal_f_return_must_be_preserved"]
            assert contract["every_normal_r_return_must_be_preserved"]
            assert contract["own_canon_result_status_required"] == "PENDING_NOT_EVALUATED"
            assert contract["three_database_result_status_required"] == "NOT_EVALUATED"
            mutations.extend([
                (lambda d: d["body"]["future_execution_contract"].__setitem__(
                    "one_atomic_exact_sp2_batch_for_all_retained_occurrences_required", False),
                    "non-atomic SP2 contract"),
                (lambda d: d["body"]["future_execution_contract"].__setitem__(
                    "own_canon_result_status_required", "EXACT_KNOWN_MATCH"), "own-canon claim"),
                (lambda d: d["body"]["future_execution_contract"].__setitem__(
                    "three_database_result_status_required", "THREE_DATABASE_UNMATCHED"),
                    "three-database claim"),
            ])
        for mutate, label in mutations:
            changed = copy.deepcopy(manifest)
            mutate(changed)
            changed["manifest_id"] = runner._manifest_identity(changed["body"])
            changed_path.write_bytes(CI.canonical_bytes(changed))
            reject(lambda: runner.load_manifest(changed_path), label)
        changed_path.write_bytes(b'{"schema":"x","schema":"y"}')
        reject(lambda: runner.load_manifest(changed_path), "duplicate-key JSON")
        reject(lambda: runner.load_manifest(True), "non-path input")
    assert runner.manifest_path.read_bytes() == source_bytes
    print(f"bounded manifest rank {rank}: complete sources, exact bytes and adversarial controls PASS")


def main():
    for rank in (3, 4):
        _check_manifest(rank)
        _check_runner(rank)


if __name__ == "__main__":
    main()
