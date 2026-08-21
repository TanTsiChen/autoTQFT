#!/usr/bin/env python3
"""Focused scientific and adversarial controls for the rank-five runner."""

from __future__ import annotations

import copy
import inspect
import os
import sys
import tempfile

import jsonschema

import canonical_identity as CI
import causal_discovery_bounded_rank2_pilot as BASE
import causal_discovery_bounded_rank2_pilot_test as BASE_TEST
import causal_discovery_bounded_rank5_runner as RANK5
import causal_discovery_bounded_scientific_projection as PROJECTION


_FUSION_OUTCOMES = {
    "R5_001": ("PROVED",),
    "R5_002": ("PROVED",),
    "R5_003": ("DISPROVED",),
    "R5_004": ("PROVED",),
    "R5_005": (),
    "R5_006": ("PROVED",),
    "R5_007": ("PROVED",),
    "R5_008": ("PROVED",),
    "R5_009": ("PROVED",),
    "R5_010": ("DISPROVED",),
    "R5_011": ("PROVED",),
    "R5_012": (),
    "R5_013": ("PROVED",),
    "R5_014": ("DISPROVED",),
    "R5_015": ("PROVED",),
    "R5_016": ("PROVED",),
}
_BRAIDING_OUTCOMES = {
    ("R5_001", 1): ("PROVED", "DISPROVED"),
    ("R5_002", 1): ("PROVED", "PROVED"),
    # Production verify_many retains this normal return, but intentionally
    # sends no persistent-worker transport for its empty selected batch.
    ("R5_004", 1): (),
    ("R5_006", 1): ("DISPROVED",),
    ("R5_007", 1): ("PROVED",),
    ("R5_008", 1): ("PROVED", "DISPROVED", "PROVED"),
    ("R5_009", 1): ("PROVED",),
    ("R5_011", 1): ("PROVED", "DISPROVED"),
    ("R5_013", 1): (),
    ("R5_015", 1): ("PROVED",),
    ("R5_016", 1): ("DISPROVED", "PROVED"),
}


class _Rank5Attempt(BASE_TEST._Attempt):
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
    except (RANK5.BoundedRank5RunnerRejected, jsonschema.ValidationError,
            ValueError, TypeError):
        return
    raise AssertionError("off-contract bounded rank-5 data was accepted")


def _must_be_unavailable(action):
    try:
        action()
    except RANK5.BoundedRank5RunnerUnavailable:
        return
    raise AssertionError("rank-5 operational failure became a verdict")


def _supervisors(cohort, proposer, verifier):
    ring_by_input = {
        row["input_reference"]["artifact_id"]: row["ring_id"]
        for row in cohort["rings"]
    }

    def fusion(reference, _raw, **keywords):
        assert keywords["proposal_session"] is proposer
        assert keywords["source_mode"] == "source_blind_discovery"
        assert keywords["attempt_nonce"].startswith("rank5-bounded-")
        ring_id = ring_by_input[reference["artifact_id"]]
        proposer.dispatch("fusion", keywords["invocation_ordinal"])
        rows = [
            BASE_TEST._Verification(
                ring_id, ordinal, outcome, "fusion")
            for ordinal, outcome in enumerate(
                _FUSION_OUTCOMES[ring_id], 1)
        ]
        return _Rank5Attempt(
            "synthetic-rank5-%s-f" % ring_id.lower(), "fusion", rows,
            verifier)

    def braiding(parent, **keywords):
        assert keywords["proposal_session"] is proposer
        assert keywords["source_mode"] == "source_blind_discovery"
        assert keywords["attempt_nonce"].startswith("rank5-bounded-")
        proposer.dispatch("braiding", keywords["invocation_ordinal"])
        rows = [
            BASE_TEST._Verification(
                parent.ring_id, ordinal, outcome, "braiding", parent)
            for ordinal, outcome in enumerate(
                _BRAIDING_OUTCOMES[(parent.ring_id, parent.ordinal)], 1)
        ]
        return _Rank5Attempt(
            "synthetic-rank5-%s-r-%02d" % (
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
        "schema": "synthetic-rank5-survivor-identity@v1",
        "result_id": "synthetic-rank5-survivor-%04d" % ordinal,
        "body": {
            "fusion_archive_binding": (
                BASE._PRODUCTION_EXPECTED_ARCHIVE_BINDING(
                    fusion_summary, parent_row)),
            "braided_archive_binding": (
                BASE._PRODUCTION_EXPECTED_ARCHIVE_BINDING(
                    braided_summary, child_row)),
            "fusion_semantic_parent": {
                "id": "synthetic-rank5-f-%04d" % ordinal},
            "semantic_subject": {
                "id": "synthetic-rank5-r-%04d" % ordinal},
            "equivalence_ruleset": "equivalence@v1-joint-fr-gauge@2",
        },
    }


def _remint_validity(document):
    document["validity_freeze_id"] = RANK5._validity_id(document["body"])
    return document


def _projection_differential():
    """Prove shared parameter extraction preserves rank-two science."""
    cohort = BASE.load_cohort()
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

    legacy_runs, legacy_survivors = BASE._execute_search_phase(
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

    extracted_runs, extracted_survivors = BASE._execute_search_phase(
        cohort, base_directory="/synthetic/rank2-b", environment={},
        proposer=proposer_b, verifier=verifier_b,
        supervise_fusion=record_extracted(fusion_b),
        supervise_braiding=record_extracted(braiding_b),
        summarize=BASE_TEST._summary, attempt_namespace="rank2-pilot")
    assert legacy_nonces == extracted_nonces
    assert legacy_nonces and all(
        nonce.startswith("rank2-pilot-") for nonce in legacy_nonces)
    assert legacy_runs == extracted_runs
    assert [row[0] for row in legacy_survivors] == [
        row[0] for row in extracted_survivors]
    locators = [row[0] for row in legacy_survivors]
    assert BASE._identity_occurrence_ids(locators) == (
        BASE._identity_occurrence_ids(
            locators, occurrence_id_prefix="bounded-rank2-survivor-"))

    topology = BASE._topology_observation(
        proposer_a.telemetry, verifier_a.telemetry, legacy_runs)
    validity = BASE._validity_document(
        cohort,
        BASE_TEST._reference(
            "rank2-projection-session", BASE.PROPOSER_CAMPAIGN.SNAPSHOT_SCHEMA),
        legacy_runs, legacy_survivors, topology)
    identities = [_identity(locator, legacy_runs) for locator in locators]
    result = BASE._result_document(validity, identities)
    projection = PROJECTION.scientific_projection(result, validity)

    # Implementation/provenance-only remint must not become false science.
    provenance_only = copy.deepcopy(validity)
    provenance_only["body"]["implementation"]["profile"] += "-successor"
    _reminted_body = provenance_only["body"]
    provenance_only["validity_freeze_id"] = BASE._validity_id(_reminted_body)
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


def main():
    _projection_differential()

    for function in (RANK5.run, RANK5.load_cohort):
        signature = inspect.signature(function)
        assert all(name not in signature.parameters for name in (
            "record_ids", "subset", "first_ordinal", "timeout", "ram_cap",
            "candidate_cap", "rank_cap", "expected_outcomes", "kb_dir",
            "external_database"))

    cohort = RANK5.load_cohort()
    assert cohort["ring_count"] == 16
    assert tuple(row["ring_id"] for row in cohort["rings"]) == (
        RANK5.COHORT_IDS)
    assert [row["cohort_ordinal"] for row in cohort["rings"]] == (
        list(range(1, 17)))
    assert [len(row["input_spec"]["N"]) for row in cohort["rings"]] == (
        [28, 29, 35, 39, 45, 43, 48, 37,
         55, 53, 28, 48, 35, 43, 29, 25])
    assert sum(len(row["input_spec"]["N"])
               for row in cohort["rings"]) == (
                   RANK5.MANIFEST.NONZERO_N_ROW_COUNT) == 620
    assert all(row["categorical_rank"] == 5 for row in cohort["rings"])
    assert cohort["rank5_manifest_id"] == RANK5.MANIFEST.FROZEN_MANIFEST_ID

    hostile = dict(os.environ)
    for key in set(RANK5.BASE.DISCOVERY_CAMPAIGN.EXTERNAL_SOURCE_ENVIRONMENT) | {
            "KB_DIR"}:
        hostile[key] = "/must/not/reach/rank5"
    clean = RANK5._source_blind_environment(hostile)
    assert not (set(RANK5.BASE.DISCOVERY_CAMPAIGN.EXTERNAL_SOURCE_ENVIRONMENT) &
                set(clean))
    assert "KB_DIR" not in clean
    expected_julia_project = os.path.realpath(os.path.join(
        RANK5.REPO, "prototype", "jl"))
    assert os.path.realpath(clean["JULIA_VERIFY_PROJECT"]) == (
        expected_julia_project)
    assert RANK5._require_julia_project(clean, RANK5.REPO) == (
        expected_julia_project)

    with tempfile.TemporaryDirectory(
            prefix="autotqft-bounded-rank5-foreign-") as foreign:
        missing_julia = dict(hostile)
        missing_julia.pop("JULIA_BIN", None)
        missing_julia_output = os.path.join(foreign, "missing-julia-output")
        _must_fail(lambda: RANK5.run(
            output_dir=missing_julia_output, environment=missing_julia))
        assert not os.path.lexists(missing_julia_output)

        _must_fail(lambda: RANK5.load_cohort(repo=foreign))
        _must_fail(lambda: RANK5._implementation_binding(repo=foreign))
        foreign_output = os.path.join(foreign, "foreign-repo-output")
        _must_fail(lambda: RANK5.run(
            output_dir=foreign_output, repo=foreign,
            environment=hostile))
        assert not os.path.lexists(foreign_output)
        _must_fail(lambda: RANK5.main([
            "validate", os.path.join(foreign, "absent-result.json"),
            "--repo", foreign]))

        original_projection_file = RANK5.PROJECTION.__file__
        RANK5.PROJECTION.__file__ = os.path.join(
            foreign, "causal_discovery_bounded_scientific_projection.py")
        try:
            _must_fail(lambda: RANK5.load_cohort())
        finally:
            RANK5.PROJECTION.__file__ = original_projection_file

        original_core_file = RANK5.CORE.__file__
        RANK5.CORE.__file__ = os.path.join(
            foreign, "causal_discovery_bounded_multi_n_runner_core.py")
        try:
            _must_fail(lambda: RANK5.load_cohort())
        finally:
            RANK5.CORE.__file__ = original_core_file

        foreign_environment = dict(hostile)
        foreign_environment["JULIA_VERIFY_PROJECT"] = foreign
        search_entries = []
        search_code = RANK5._PRODUCTION_SEARCH_PHASE.__code__

        def search_profiler(frame, event, _argument):
            if event == "call" and frame.f_code is search_code:
                search_entries.append(True)
            return search_profiler

        project_output = os.path.join(foreign, "foreign-project-output")
        sys.setprofile(search_profiler)
        try:
            _must_fail(lambda: RANK5.run(
                output_dir=project_output,
                environment=foreign_environment))
        finally:
            sys.setprofile(None)
        assert search_entries == []
        assert not os.path.lexists(project_output)

    proposer = BASE_TEST._Proposer()
    verifier = BASE_TEST._Verifier()
    fusion, braiding = _supervisors(cohort, proposer, verifier)
    _must_fail(lambda: RANK5._nonproduction_injected_search_phase(
        cohort, base_directory="/synthetic/rank5", environment=clean,
        proposer=proposer, verifier=verifier,
        supervise_fusion=fusion, supervise_braiding=braiding,
        summarize=BASE_TEST._summary))
    ring_runs, live_survivors = RANK5._nonproduction_injected_search_phase(
        cohort, base_directory="/synthetic/rank5", environment=clean,
        proposer=proposer, verifier=verifier,
        supervise_fusion=fusion, supervise_braiding=braiding,
        summarize=BASE_TEST._summary,
        _token=RANK5._NONPRODUCTION_INJECTED_TEST_SEAM_TOKEN)
    assert [row["fusion_request_ordinal"] for row in ring_runs] == [
        1, 3, 5, 6, 8, 9, 11, 13, 15, 17, 18, 20, 21, 23, 24, 26]
    assert [
        child["request_ordinal"] for run in ring_runs
        for child in run["braiding_attempts"]] == [
            2, 4, 7, 10, 12, 14, 16, 19, 22, 25, 27]
    assert proposer.request_count == 27
    assert proposer.fusion_count == 16
    assert proposer.braiding_count == 11
    assert verifier.primary_batches == 14
    assert verifier.child_batches == 9
    assert len(live_survivors) == 10
    assert [row[0]["survivor_ordinal"] for row in live_survivors] == (
        list(range(1, 11)))

    topology = RANK5._topology_observation(
        proposer.telemetry, verifier.telemetry, ring_runs)
    assert topology["primary_verification_invocation_count"] == 16
    assert topology["braided_child_verification_invocation_count"] == 11
    assert topology["primary_empty_verification_invocation_count"] == 2
    assert topology[
        "braided_child_empty_verification_invocation_count"] == 2
    assert topology["primary_verification_batch_count"] == 14
    assert topology["braided_child_verification_batch_count"] == 9

    # An observed worker count outside the exact nonempty-batch relation
    # remains fail-closed.  Actual/expected are exact, verdict-inert evidence.
    mismatched_telemetry = verifier.telemetry
    mismatched_telemetry["braided_child_batch_count"] += 1
    try:
        RANK5._topology_observation(
            proposer.telemetry, mismatched_telemetry, ring_runs)
    except RANK5.BoundedRank5TopologyUnavailable as exc:
        diagnostic = exc.diagnostic
    else:
        raise AssertionError("rank-5 topology mismatch became PASS")
    assert diagnostic["actual"][
        "braided_child_verification_batch_count"] == 10
    assert diagnostic["expected"][
        "braided_child_verification_batch_count"] == 9
    assert diagnostic["expected"][
        "braided_child_verification_invocation_count"] == 11
    assert diagnostic["expected"][
        "braided_child_empty_verification_invocation_count"] == 2
    assert diagnostic["scientific_authority"] is False
    assert diagnostic["verdict_authority"] is False
    assert diagnostic["persistent_artifact_authority"] is False
    session_binding = BASE_TEST._reference(
        "synthetic-rank5-session", BASE.PROPOSER_CAMPAIGN.SNAPSHOT_SCHEMA)
    validity = RANK5._validity_document(
        cohort, session_binding, ring_runs, live_survivors, topology)
    RANK5._schema_validator().validate(validity)
    implementation_paths = [
        row["relative_path"]
        for row in validity["body"]["implementation"]["files"]]
    assert implementation_paths == [
        "prototype/causal_discovery_bounded_rank5_runner.py",
        "prototype/causal_discovery_bounded_multi_n_runner_core.py",
        "prototype/schemas/"
        "causal_discovery_bounded_rank5_runner_v1_candidate.schema.json",
        "prototype/causal_discovery_bounded_rank2_pilot.py",
        "prototype/causal_discovery_bounded_scientific_projection.py",
        "prototype/causal_discovery_bounded_rank5_manifest.py",
    ]
    core_implementation_row = next(
        row for row in validity["body"]["implementation"]["files"]
        if row["relative_path"].endswith("bounded_multi_n_runner_core.py"))
    with open(RANK5.CORE.__file__, "rb") as core_handle:
        core_raw = core_handle.read()
    assert core_implementation_row["byte_count"] == len(core_raw)
    assert core_implementation_row["sha256"] == RANK5._sha256(core_raw)
    assert validity["body"]["operational_scope"] == {
        "operational_rank_cap_applied": False,
        "operational_count_cap_applied": False,
        "diagnostic_wall_time_stop_seconds": None,
        "diagnostic_process_tree_memory_stop_bytes": None,
        "worker_count": 1,
        "time_for_space_substitution": False,
    }
    assert all(validity["body"][field] is False
               for field in RANK5._FALSE_AUTHORITIES)

    with tempfile.TemporaryDirectory(
            prefix="autotqft-bounded-rank5-focused-") as root:
        foreign_repo = os.path.join(root, "foreign-repository")
        _must_fail(lambda: RANK5._validity_document(
            cohort, session_binding, ring_runs, live_survivors, topology,
            repo=foreign_repo))
        _must_fail(lambda: RANK5.validate_validity_freeze(
            validity, result_root=root, repo=foreign_repo,
            full_archive_reopen=False))
        validity_path = os.path.join(root, RANK5.VALIDITY_FILE)
        RANK5._write_new(validity_path, validity)
        frozen, raw = RANK5._load_exact(
            validity_path, "focused rank-5 validity freeze")
        assert raw == CI.canonical_bytes(validity)
        RANK5.validate_validity_freeze(
            frozen, result_root=root, full_archive_reopen=False)
        freeze_reopened = True

        batch_calls = []
        immediate_calls = []
        joins = []

        def resolve_batch(occurrences, *, environment):
            assert freeze_reopened
            assert environment is clean
            expected = [
                "bounded-rank5-survivor-%04d" % ordinal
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

        _must_fail(lambda: RANK5._nonproduction_injected_identity_phase(
            frozen, live_survivors, environment=clean,
            resolve_batch=resolve_batch,
            validate_immediate_batch=validate_batch, validate_join=join))
        identities = RANK5._nonproduction_injected_identity_phase(
            frozen, live_survivors, environment=clean,
            resolve_batch=resolve_batch,
            validate_immediate_batch=validate_batch, validate_join=join,
            _token=RANK5._NONPRODUCTION_INJECTED_TEST_SEAM_TOKEN)
        assert len(batch_calls) == len(immediate_calls) == 1
        assert len(identities) == len(live_survivors) == 10
        assert joins == list(range(1, 11))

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

        assert RANK5._nonproduction_injected_identity_phase(
            empty_frozen, [], environment=clean,
            resolve_batch=resolve_empty,
            validate_immediate_batch=validate_empty, validate_join=join,
            _token=RANK5._NONPRODUCTION_INJECTED_TEST_SEAM_TOKEN) == []
        assert empty_calls == [True]
        assert joins == list(range(1, 11))

        malformed_joins = []

        def dropped_batch(handle):
            document = validate_batch(handle)
            document["body"]["occurrence_results"].pop()
            return document

        _must_fail(lambda: RANK5._nonproduction_injected_identity_phase(
            frozen, live_survivors, environment=clean,
            resolve_batch=resolve_batch,
            validate_immediate_batch=dropped_batch,
            validate_join=lambda *_args: malformed_joins.append(True),
            _token=RANK5._NONPRODUCTION_INJECTED_TEST_SEAM_TOKEN))
        assert malformed_joins == []

        failure_joins = []

        def unavailable_batch(_occurrences, *, environment):
            assert environment is clean
            raise BASE.SURVIVOR.CausalSurvivorIdentityUnavailable(
                "synthetic unavailable")

        _must_be_unavailable(
            lambda: RANK5._nonproduction_injected_identity_phase(
                frozen, live_survivors, environment=clean,
                resolve_batch=unavailable_batch,
                validate_immediate_batch=lambda _handle: None,
                validate_join=lambda *_args: failure_joins.append(True),
                _token=RANK5._NONPRODUCTION_INJECTED_TEST_SEAM_TOKEN))
        assert failure_joins == []
        assert not os.path.exists(os.path.join(root, RANK5.RESULT_FILE))

        result = RANK5._result_document(frozen, identities)
        _must_fail(lambda: RANK5._result_document(
            frozen, identities, repo=foreign_repo))
        RANK5._schema_validator().validate(result)
        assert result["body"]["identity_kernel_execution_count"] == 10
        assert result["body"][
            "all_exact_valid_identity_occurrences_retained"] is True
        assert result["body"]["first_positive_short_circuit_used"] is False
        assert all(row["status"] == "NOT_EVALUATED"
                   for row in result["body"]["external_databases"])
        assert result["body"]["own_canon"]["lookup_performed"] is False
        projection = RANK5.scientific_projection(result, frozen)
        assert projection["identity_occurrence_count"] == 10
        assert len(projection["validity"]["ring_runs"]) == 16
        assert CI.loads_exact_json(CI.canonical_json(projection)) == projection
        assert RANK5.scientific_projection(result, frozen) == projection

        result_path = os.path.join(root, RANK5.RESULT_FILE)
        RANK5._write_new(result_path, result)
        reopened, reopened_raw = RANK5._load_exact(
            result_path, "focused rank-5 result")
        assert reopened_raw == CI.canonical_bytes(result)
        _must_fail(lambda: RANK5.validate_immediate_result(
            reopened, frozen, result_root=root, repo=foreign_repo,
            _token=RANK5._IMMEDIATE_VALIDATION_TOKEN))
        _must_fail(lambda: RANK5.validate_result(
            reopened, result_root=root, repo=foreign_repo))

        original_identity = (
            RANK5._PRODUCTION_BASE_VALIDATE_IDENTITY_DOCUMENT)
        original_singleton = BASE.SURVIVOR._run_kernel
        original_batch = BASE.SURVIVOR._run_kernel_batch
        original_c4 = BASE.ATTEMPT.ADAPTER.OBJECT.execute_closed_presentation
        original_c5 = (
            BASE.ATTEMPT.ADAPTER.CHILD.execute_braided_child_presentation)
        identity_validations = []
        forbidden = []

        def validate_identity(document):
            identity_validations.append(document["result_id"])
            return document

        def forbidden_execution(*_args, **_kwargs):
            forbidden.append(True)
            raise AssertionError("persisted rank-5 replay reran C4/C5/Julia SP2")

        RANK5._PRODUCTION_VALIDATE_VALIDITY_FREEZE_CORE(
            frozen, result_root=root, repo=RANK5.REPO,
            full_archive_reopen=False)
        RANK5._PRODUCTION_BASE_VALIDATE_IDENTITY_DOCUMENT = validate_identity
        BASE.SURVIVOR._run_kernel = forbidden_execution
        BASE.SURVIVOR._run_kernel_batch = forbidden_execution
        BASE.ATTEMPT.ADAPTER.OBJECT.execute_closed_presentation = (
            forbidden_execution)
        BASE.ATTEMPT.ADAPTER.CHILD.execute_braided_child_presentation = (
            forbidden_execution)
        try:
            replay_body = RANK5._PRODUCTION_VALIDATE_RESULT_ENVELOPE(
                reopened, frozen, raw, RANK5.REPO)
            RANK5._PRODUCTION_VALIDATE_RESULT_IDENTITY_JOINS(
                replay_body, frozen)
        finally:
            RANK5._PRODUCTION_BASE_VALIDATE_IDENTITY_DOCUMENT = original_identity
            BASE.SURVIVOR._run_kernel = original_singleton
            BASE.SURVIVOR._run_kernel_batch = original_batch
            BASE.ATTEMPT.ADAPTER.OBJECT.execute_closed_presentation = original_c4
            BASE.ATTEMPT.ADAPTER.CHILD.execute_braided_child_presentation = (
                original_c5)
        assert len(identity_validations) == 10
        assert forbidden == []

        missing = copy.deepcopy(validity)
        missing["body"]["survivor_locators"].pop()
        _must_fail(lambda: RANK5.validate_validity_freeze(
            _remint_validity(missing), result_root=root,
            full_archive_reopen=False))
        skipped = copy.deepcopy(validity)
        skipped["body"]["ring_runs"][1]["braiding_attempts"].pop()
        _must_fail(lambda: RANK5.validate_validity_freeze(
            _remint_validity(skipped), result_root=root,
            full_archive_reopen=False))
        noncontiguous = copy.deepcopy(validity)
        noncontiguous["body"]["ring_runs"][3][
            "fusion_request_ordinal"] = 80
        _must_fail(lambda: RANK5.validate_validity_freeze(
            _remint_validity(noncontiguous), result_root=root,
            full_archive_reopen=False))
        capped = copy.deepcopy(validity)
        capped["body"]["operational_scope"][
            "operational_count_cap_applied"] = True
        _must_fail(lambda: RANK5._schema_validator().validate(capped))
        invented = copy.deepcopy(result)
        invented["body"]["external_databases"][0]["status"] = "MATCHED"
        _must_fail(lambda: RANK5._schema_validator().validate(invented))
        novelty = copy.deepcopy(result)
        novelty["body"]["novelty_authority"] = True
        _must_fail(lambda: RANK5._schema_validator().validate(novelty))
        core_path_drift = copy.deepcopy(validity)
        core_path_row = next(
            row for row in core_path_drift["body"]["implementation"]["files"]
            if row["relative_path"].endswith(
                "bounded_multi_n_runner_core.py"))
        core_path_row["relative_path"] += ".forged"
        _must_fail(lambda: RANK5.validate_validity_freeze(
            _remint_validity(core_path_drift), result_root=root,
            full_archive_reopen=False))
        core_digest_drift = copy.deepcopy(validity)
        core_digest_row = next(
            row for row in core_digest_drift["body"]["implementation"]["files"]
            if row["relative_path"].endswith(
                "bounded_multi_n_runner_core.py"))
        core_digest_row["sha256"] = "0" * 64
        _must_fail(lambda: RANK5.validate_validity_freeze(
            _remint_validity(core_digest_drift), result_root=root,
            full_archive_reopen=False))

    entered = []

    def synthetic_callpoint(*_args, **_kwargs):
        entered.append(True)
        raise AssertionError("synthetic callpoint entered rank-5 public run")

    def rejected_public_patch(owner, name, replacement):
        original = getattr(owner, name)
        setattr(owner, name, replacement)
        try:
            with tempfile.TemporaryDirectory(
                    prefix="autotqft-rank5-public-binding-") as root:
                output = os.path.join(root, "output")
                _must_fail(lambda: RANK5.run(
                    output_dir=output, environment=hostile))
                assert not os.path.lexists(output)
        finally:
            setattr(owner, name, original)
        assert entered == []

    def rejected_public_dual_patch(
            definition_owner, definition_name, alias_owner, alias_name):
        original_definition = getattr(definition_owner, definition_name)
        original_alias = getattr(alias_owner, alias_name)
        setattr(definition_owner, definition_name, synthetic_callpoint)
        setattr(alias_owner, alias_name, synthetic_callpoint)
        try:
            with tempfile.TemporaryDirectory(
                    prefix="autotqft-rank5-dual-binding-") as root:
                output = os.path.join(root, "output")
                _must_fail(lambda: RANK5.run(
                    output_dir=output, environment=hostile))
                assert not os.path.lexists(output)
        finally:
            setattr(alias_owner, alias_name, original_alias)
            setattr(definition_owner, definition_name, original_definition)
        assert entered == []

    rejected_public_dual_patch(
        RANK5.MANIFEST, "load_cohort",
        RANK5, "_PRODUCTION_MANIFEST_COHORT")
    rejected_public_dual_patch(
        RANK5.CORE, "execute_search_phase",
        RANK5, "_PRODUCTION_CORE_EXECUTE_SEARCH_PHASE")
    rejected_public_dual_patch(
        RANK5.CORE, "topology_observation",
        RANK5, "_PRODUCTION_CORE_TOPOLOGY_OBSERVATION")
    rejected_public_dual_patch(
        RANK5.CORE, "identity_occurrence_ids",
        RANK5, "_PRODUCTION_CORE_IDENTITY_OCCURRENCE_IDS")
    rejected_public_dual_patch(
        RANK5.CORE, "execute_identity_batch_phase",
        RANK5, "_PRODUCTION_CORE_EXECUTE_IDENTITY_BATCH_PHASE")
    rejected_public_dual_patch(
        RANK5.BASE, "_execute_identity_batch_phase",
        RANK5, "_PRODUCTION_BASE_EXECUTE_IDENTITY_BATCH_PHASE")
    rejected_public_dual_patch(
        RANK5, "_execute_search_phase",
        RANK5, "_PRODUCTION_EXECUTE_SEARCH_PHASE")
    rejected_public_dual_patch(
        RANK5, "_verification_invocation_profile",
        RANK5, "_PRODUCTION_VERIFICATION_INVOCATION_PROFILE")
    rejected_public_dual_patch(
        RANK5, "_require_repository",
        RANK5, "_PRODUCTION_REQUIRE_REPOSITORY")
    rejected_public_dual_patch(
        RANK5, "_require_julia_project",
        RANK5, "_PRODUCTION_REQUIRE_JULIA_PROJECT")

    rejected_public_patch(
        RANK5.MANIFEST, "load_cohort", synthetic_callpoint)
    rejected_public_patch(
        RANK5.CORE, "execute_search_phase", synthetic_callpoint)
    rejected_public_patch(
        RANK5.CORE, "topology_observation", synthetic_callpoint)
    rejected_public_patch(
        RANK5.CORE, "identity_occurrence_ids", synthetic_callpoint)
    rejected_public_patch(
        RANK5.CORE, "execute_identity_batch_phase", synthetic_callpoint)
    rejected_public_patch(
        RANK5, "_execute_search_phase", synthetic_callpoint)
    rejected_public_patch(
        RANK5.BASE, "_execute_identity_batch_phase", synthetic_callpoint)
    rejected_public_patch(
        RANK5, "validate_validity_freeze", synthetic_callpoint)
    for production_alias in (
            "_PRODUCTION_LOAD_COHORT",
            "_PRODUCTION_EXECUTE_SEARCH_PHASE",
            "_PRODUCTION_VERIFICATION_INVOCATION_PROFILE",
            "_PRODUCTION_VALIDATE_VALIDITY_FREEZE",
            "_PRODUCTION_EXECUTE_IDENTITY_BATCH_PHASE",
            "_PRODUCTION_IDENTITY_PHASE",
            "_PRODUCTION_RESULT_DOCUMENT",
            "_PRODUCTION_VALIDATE_IMMEDIATE_RESULT"):
        rejected_public_patch(RANK5, production_alias, synthetic_callpoint)

    print(
        "causal_discovery_bounded_rank5_runner_test: rank2 scientific "
        "projection differential + complete rank5 synthetic search/freeze + "
        "one atomic occurrence-preserving SP2 batch + authority controls PASS")


if __name__ == "__main__":
    main()
