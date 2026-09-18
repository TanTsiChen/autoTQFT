#!/usr/bin/env python3
"""Three complete cohorts share synthetic accounting and failure controls.

These fixtures test orchestration, not category validity or exhaustive search.
The rank-two persisted control additionally checks exact rank-one SP2 algebra.
"""

from __future__ import annotations

from autotqft.identity import spine as SPINE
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

from autotqft.evidence import exact_json as CI
from autotqft.verification import environment as VERIFY_ENVIRONMENT
from autotqft.evidence import reference as REFERENCE
from autotqft.verification import receipt as RECEIPT
import causal_discovery_bounded_multi_n_runner_core as CORE


def _identity_phase(runner, frozen, survivors, *, environment, resolve_batch,
                    validate_join):
    with mock.patch.object(CORE.SURVIVOR, "resolve_braided_survivor_identity_batch", side_effect=resolve_batch), \
         mock.patch.object(runner, "_identity_archive_join", side_effect=validate_join):
        return runner._identity_phase(frozen, survivors, environment=environment)


def _reference(name, schema="synthetic-artifact@v1"):
    raw = ("bounded-rank2-synthetic:" + name).encode("utf-8")
    return REFERENCE.build(name, schema, raw)


def _receipt(subject, outcome, role, parent_receipt_id=None):
    plan = [{
        "predicate_id": "contract",
        "cost_class": "C0_contract_bytes",
        "depends_on": [],
        "proposition": "synthetic-exact-contract@v1",
    }]
    trace = [{
        "predicate_id": "contract",
        "outcome": outcome,
        "evidence_artifacts": [_reference(
            "evidence-" + subject["artifact_id"] + "-" + outcome.lower(),
            "synthetic-exact-evidence@v1")],
    }]
    common = {
        "subject": subject,
        "runtime_contract": _reference(
            "synthetic-runtime", "runtime-contract@v1"),
        "implementation": _reference(
            "synthetic-verifier", "validator-implementation@v1"),
        "component_closure": [_reference(
            "synthetic-component", "validator-component@v1")],
        "predicate_plan": plan,
        "execution_trace": trace,
        "outcome": outcome,
    }
    if role == "fusion":
        return RECEIPT.build_primary(
            proposition_profile="fusion-category-validity@v1",
            verification_route_profile=(
                "shared-process-local-batch-exact-scalar-closed-object@v1"),
            **common)
    return RECEIPT.build_dependent_object_receipt(
        proposition_profile="braided-fusion-category-validity@v1",
        verification_route_profile=(
            "shared-process-local-batch-parent-dependent-scalar-or-matrix-"
            "hexagon@v1"),
        parent_receipt_ids=[parent_receipt_id],
        **common)


class _Verification:
    def __init__(self, ring_id, ordinal, outcome, role, parent=None):
        self.ring_id = ring_id
        self.ordinal = ordinal
        self.role = role
        name = "synthetic-%s-%s-%02d" % (ring_id.lower(), role, ordinal)
        schema = (
            "complete-exact-nf-presentation@v1" if role == "fusion" else
            "complete-exact-nfr-presentation@v1")
        self.reference = _reference(name, schema)
        self.receipt = _receipt(
            self.reference, outcome, role,
            None if parent is None else parent.receipt["receipt_id"])
        self.selection = {"proposal_artifact": copy.deepcopy(self.reference),
                          "origin_ids": ["synthetic-origin-" + name]}


class _Attempt:
    def __init__(self, attempt_id, role, verifications, verifier):
        self.attempt_id = attempt_id
        self.role = role
        self.verifications = tuple(verifications)
        self.proposal_ids = tuple(
            row.reference["artifact_id"] for row in self.verifications)
        self.verifier = verifier

    def verify_many(self, **keywords):
        assert keywords["verifier_session"] is self.verifier
        if not self.verifications:
            assert ("parent_verification" in keywords) == (self.role == "braiding")
            return ()
        if self.role == "fusion":
            assert "parent_verification" not in keywords
            self.verifier.primary_batches += 1
        else:
            assert keywords["parent_verification"] is not None
            self.verifier.child_batches += 1
        return self.verifications


class _Proposer:
    instances = []

    def __init__(self, **_keywords):
        self.request_count = 0
        self.fusion_count = 0
        self.braiding_count = 0
        self.session_id = "synthetic-persistent-proposer-session"
        self.snapshot_manifest_raw = CI.canonical_bytes({
            "schema": "synthetic-proposer-snapshot@v1",
            "session_id": self.session_id,
        })
        self.closed = False
        self.__class__.instances.append(self)

    @property
    def next_request_ordinal(self):
        return self.request_count + 1

    def dispatch(self, mode, ordinal):
        assert ordinal == self.next_request_ordinal
        self.request_count += 1
        if mode == "fusion":
            self.fusion_count += 1
        else:
            self.braiding_count += 1

    def close(self):
        self.closed = True

    @property
    def telemetry(self):
        return {
            "worker_process_started_count": 1,
            "worker_restart_count": 0,
            "worker_poison_count": 0,
            "request_count": self.request_count,
            "fusion_request_count": self.fusion_count,
            "braiding_request_count": self.braiding_count,
        }


class _Verifier:
    instances = []

    def __init__(self, **_keywords):
        self.primary_batches = 0
        self.child_batches = 0
        self.closed = False
        self.__class__.instances.append(self)

    def close(self):
        self.closed = True

    @property
    def telemetry(self):
        return {
            "worker_process_started_count": 1,
            "worker_restart_count": 0,
            "worker_poison_count": 0,
            "primary_batch_count": self.primary_batches,
            "braided_child_batch_count": self.child_batches,
        }


def _summary(attempt, verifications, role):
    assert attempt.role == role
    assert tuple(verifications) == attempt.verifications
    rows = [{
        "proposal_reference": copy.deepcopy(row.reference),
        "selection": copy.deepcopy(row.selection),
        "receipt": copy.deepcopy(row.receipt),
    } for row in verifications]
    terminal_raw = ("terminal:" + attempt.attempt_id).encode("utf-8")
    return {}, {
        "role": role,
        "attempt_id": attempt.attempt_id,
        "terminal_manifest_id": "manifest-" + attempt.attempt_id,
        "terminal_reference": REFERENCE.build(
            "terminal-" + attempt.attempt_id,
            "causal-category-attempt-terminal@v1-candidate", terminal_raw),
        "proposal_bundle": _reference("bundle-" + attempt.attempt_id,
                                      CORE.ATTEMPT.COMPLETION.BUNDLE_SCHEMA),
        "proposal_ids": list(attempt.proposal_ids),
        "verification_rows": rows,
        "all_archived_proposals_locally_verified": True,
    }


def _rank_one_exact_identity(locator, cohort, ring_runs):
    """Build a cheap, mathematically valid identity for persisted replay."""
    coordinates = CORE.SURVIVOR._logical_coordinates(
        cohort["rings"][0]["input_spec"], include_r=True)
    n_payload = coordinates["N"]["payload"]
    sparse_n = CORE.SURVIVOR._sparse_n(n_payload)
    empty_signature = CI.canonical_json({
        "schema": "scalar-gauge-orbit-signature@v2",
        "lattice_canonicalization": "autotqft-saturated-row-hnf@v1",
        "support_pattern": [],
        "saturated_kernel_basis": [],
        "invariant_vector": [],
    })
    fusion_subject = SPINE.mint_spine_identity(
        "F", n_payload["basis_labels"], n_payload["unit_label"], sparse_n,
        canonical_f_orbit_signature=empty_signature)
    braided_subject = SPINE.mint_spine_identity(
        "R", n_payload["basis_labels"], n_payload["unit_label"], sparse_n,
        canonical_f_orbit_signature=empty_signature,
        canonical_joint_fr_orbit_signature=empty_signature)
    kernel = {
        "schema": CORE.SURVIVOR.KERNEL_SCHEMA,
        "profile_outcome": "PROVED",
        "equivalence_ruleset": "equivalence@v1-joint-fr-gauge@2",
        "fusion_parent_equivalence_ruleset": "equivalence@v1",
        "canonicalization": (
            "canonical-based-ring-aut-n-saturated-joint-character-lattice@v1"),
        "gauge_signature_schema": "scalar-gauge-orbit-signature@v2",
        "complete_f_coordinate_universe": True,
        "complete_r_coordinate_universe": True,
        "complete_joint_coordinate_universe": True,
        "scalar_f_coordinate_count": 0,
        "scalar_r_coordinate_count": 0,
        "joint_coordinate_count": 0,
        "scalar_gauge_vertex_count": 0,
        "f_character_lattice_rank": 0,
        "joint_character_lattice_rank": 0,
        "based_ring_automorphism_order": 1,
        "fusion_semantic_parent": fusion_subject,
        "semantic_subject": braided_subject,
        "semantic_orbit_identity_computed": True,
        "solution_family_exhaustion_computed": False,
        "solution_set_orbit_partition_computed": False,
        "global_braiding_enumeration_computed": False,
        "upstream_validity_receipts_consumed_by_python": True,
        "local_category_algebra_recomputed": False,
        "unknown_coordinates_selected": False,
        "solver_invoked": False,
        "reference_catalogue_loaded": False,
        "pairwise_reference_comparison_computed": False,
        "admission_authority": False,
        "released_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
    run = ring_runs[locator["cohort_ordinal"] - 1]
    parent_row = run["fusion_attempt"]["verification_rows"][
        locator["parent_verification_ordinal"] - 1]
    braided_summary = run["braiding_attempts"][
        locator["braiding_attempt_ordinal"] - 1]["attempt"]
    child_row = braided_summary["verification_rows"][
        locator["child_verification_ordinal"] - 1]
    body = {
        "authority": CORE.SURVIVOR.AUTHORITY,
        "scope": (
            "one_archive_qualified_complete_multiplicity_free_scalar_"
            "braided_presentation"),
        "fusion_archive_binding":
            CORE._expected_archive_binding(
                run["fusion_attempt"], parent_row),
        "braided_archive_binding":
            CORE._expected_archive_binding(
                braided_summary, child_row),
        "logical_n": coordinates["N"],
        "logical_f": coordinates["F"],
        "logical_r": coordinates["R"],
        "implementation": CORE.SURVIVOR._implementation_binding(),
        "kernel": kernel,
        "fusion_semantic_parent": fusion_subject,
        "semantic_subject": braided_subject,
        "one_presentation_orbit_identity_established": True,
        "equivalence_ruleset": "equivalence@v1-joint-fr-gauge@2",
        "persistent_artifact_emitted": False,
        **{field: False for field in CORE.SURVIVOR._FALSE_FIELDS},
    }
    return {
        "schema": CORE.SURVIVOR.RESULT_SCHEMA,
        "result_id": CORE.SURVIVOR._result_id(body),
        "body": body,
    }



def _check_runner(rank):
    if rank == 2:
        _FUSION_OUTCOMES = {
            "R1_001": ("PROVED", "DISPROVED"),
            "R2_001": ("PROVED", "PROVED", "DISPROVED"),
            "R2_002": ("PROVED",),
        }
        _BRAIDING_OUTCOMES = {
            ("R1_001", 1): ("PROVED", "DISPROVED"),
            ("R2_001", 1): ("PROVED", "PROVED"),
            ("R2_001", 2): ("DISPROVED", "PROVED"),
            ("R2_002", 1): ("PROVED", "PROVED"),
        }
        n_counts = [1, 4, 5]
        fusion_ordinals, braiding_ordinals = [1, 3, 6], [2, 4, 5, 7]
        primary_batches, child_batches, survivor_count = 3, 4, 6
    elif rank == 3:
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

    RUNNER = CORE.BoundedCohortRunner(rank)
    initial_runner_state = vars(RUNNER).copy()
    nonce_prefix = "rank2-pilot-" if rank == 2 else f"rank{rank}-bounded-"
    attempt_prefix = "synthetic-attempt" if rank == 2 else f"synthetic-rank{rank}"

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
            assert keywords["attempt_nonce"].startswith(nonce_prefix)
            ring_id = ring_by_input[reference["artifact_id"]]
            proposer.dispatch("fusion", keywords["invocation_ordinal"])
            rows = [
                _Verification(
                    ring_id, ordinal, outcome, "fusion")
                for ordinal, outcome in enumerate(
                    _FUSION_OUTCOMES[ring_id], 1)
            ]
            return _Attempt(
                f"{attempt_prefix}-{ring_id.lower()}-f", "fusion", rows,
                verifier)

        def braiding(parent, **keywords):
            assert keywords["proposal_session"] is proposer
            assert keywords["source_mode"] == "source_blind_discovery"
            assert keywords["attempt_nonce"].startswith(nonce_prefix)
            proposer.dispatch("braiding", keywords["invocation_ordinal"])
            rows = [
                _Verification(
                    parent.ring_id, ordinal, outcome, "braiding", parent)
                for ordinal, outcome in enumerate(
                    _BRAIDING_OUTCOMES[(parent.ring_id, parent.ordinal)], 1)
            ]
            return _Attempt(
                f"{attempt_prefix}-%s-r-%02d" % (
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
                    CORE._expected_archive_binding(
                        fusion_summary, parent_row)),
                "braided_archive_binding": (
                    CORE._expected_archive_binding(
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
    assert sum(len(row["input_spec"]["N"]) for row in cohort["rings"]) == sum(n_counts)
    if rank != 2:
        assert RUNNER.n_row_count == sum(n_counts)
    if rank == 2:
        assert [row["categorical_rank"] for row in cohort["rings"]] == [1, 2, 2]
    else:
        assert all(row["categorical_rank"] == rank for row in cohort["rings"])
        assert cohort[f"rank{rank}_manifest_id"] == RUNNER.frozen_manifest_id

    hostile = dict(os.environ)
    for key in set(VERIFY_ENVIRONMENT.EXTERNAL_SOURCE_ENVIRONMENT) | {
            "KB_DIR"}:
        hostile[key] = f"/must/not/reach/rank{rank}"
    clean = RUNNER._source_blind_environment(hostile)
    assert not (set(VERIFY_ENVIRONMENT.EXTERNAL_SOURCE_ENVIRONMENT) &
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

    proposer = _Proposer()
    verifier = _Verifier()
    fusion, braiding = _supervisors(cohort, proposer, verifier)
    attempts = {}

    def recorded_summary(attempt, verifications, role):
        attempts[attempt.attempt_id] = attempt
        return _summary(attempt, verifications, role)

    with mock.patch.object(CORE.ATTEMPT, "supervise_scalar_fusion", side_effect=fusion), \
         mock.patch.object(CORE.ATTEMPT, "supervise_scalar_braiding", side_effect=braiding), \
         mock.patch.object(CORE.ATTEMPT, "summarize_verified_attempt", side_effect=recorded_summary):
        ring_runs, live_survivors = RUNNER._search_phase(
            cohort, base_directory=f"/synthetic/rank{rank}", environment=clean,
            proposer=proposer, verifier=verifier)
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

    # Reverification uses the same full F/R accounting with a fresh verifier,
    # no proposer, including rejected F/R proposals and empty returned batches.
    replay_verifier = _Verifier()

    def reopen(_base, attempt_id, manifest_id):
        assert manifest_id == "manifest-" + attempt_id
        prior = attempts[attempt_id]
        return _Attempt(attempt_id, prior.role, prior.verifications, replay_verifier)

    with mock.patch.object(CORE.ATTEMPT, "load_completed_attempt", side_effect=reopen), \
         mock.patch.object(CORE.ATTEMPT, "summarize_verified_attempt", side_effect=_summary), \
         mock.patch.object(CORE.ATTEMPT, "supervise_scalar_fusion", side_effect=AssertionError("replay proposed F")), \
         mock.patch.object(CORE.ATTEMPT, "supervise_scalar_braiding", side_effect=AssertionError("replay proposed R")):
        replayed = []
        for ring, stored in zip(cohort["rings"], ring_runs):
            actual, live = RUNNER.verify_ring_attempts(ring, base_directory="recorded",
                environment=clean, verifier=replay_verifier, recorded_run=stored,
                survivor_start=len(replayed) + 1)
            assert actual == stored
            replayed.extend(live)
        assert replayed == live_survivors
        assert (replay_verifier.primary_batches, replay_verifier.child_batches) == (primary_batches, child_batches)
        broken = copy.deepcopy(ring_runs[0])
        broken["braiding_attempts"] = []
        _must_fail(lambda: RUNNER.verify_ring_attempts(cohort["rings"][0], base_directory="recorded",
            environment=clean, verifier=replay_verifier, recorded_run=broken))

    topology = RUNNER._topology_observation(
        proposer.telemetry, verifier.telemetry, ring_runs)
    if rank == 2:
        assert not any(key.endswith("_invocation_count") for key in topology)
    else:
        assert topology["primary_verification_invocation_count"] == len(fusion_ordinals)
        assert topology["braided_child_verification_invocation_count"] == len(braiding_ordinals)
        assert topology["primary_empty_verification_invocation_count"] == (1 if rank == 4 else 0)
        assert topology["braided_child_empty_verification_invocation_count"] == 1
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
        "braided_child_empty_verification_invocation_count"] == (0 if rank == 2 else 1)
    assert diagnostic["scientific_authority"] is False
    assert diagnostic["verdict_authority"] is False
    assert diagnostic["persistent_artifact_authority"] is False
    original_runs = CI.canonical_bytes(ring_runs)
    bad_proposer = proposer.telemetry
    bad_proposer["worker_process_started_count"] = 2
    _must_be_unavailable(lambda: RUNNER._topology_observation(
        bad_proposer, verifier.telemetry, ring_runs))
    assert CI.canonical_bytes(ring_runs) == original_runs
    assert [row["receipt"]["body"]["outcome"] for run in ring_runs
            for row in run["fusion_attempt"]["verification_rows"]] == [
                outcome for ring_id in RUNNER.cohort_ids
                for outcome in _FUSION_OUTCOMES[ring_id]]
    session_binding = _reference(
        "synthetic-persistent-proposer-session" if rank == 2 else f"synthetic-rank{rank}-session",
        CORE.PROPOSAL_ADAPTER.SNAPSHOT_SCHEMA)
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

        verifier_counts = (verifier.primary_batches, verifier.child_batches)
        batch_calls = []
        joins = []

        def resolve_batch(occurrences, *, environment):
            assert freeze_reopened
            assert environment is clean
            assert (verifier.primary_batches, verifier.child_batches) == verifier_counts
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
            return [{"occurrence_id": occurrence_id, "result": _identity(locator, ring_runs)}
                    for occurrence_id, (locator, _fusion, _braided) in zip(expected, live_survivors)]

        def join(identity, locator, frozen_cohort, frozen_runs):
            assert frozen_cohort == cohort and frozen_runs == ring_runs
            assert identity["result_id"].endswith(
                "%04d" % locator["survivor_ordinal"])
            joins.append(locator["survivor_ordinal"])

        identities = _identity_phase(RUNNER,
            frozen, live_survivors, environment=clean,
            resolve_batch=resolve_batch,
            validate_join=join)
        assert len(batch_calls) == 1
        assert len(identities) == len(live_survivors) == survivor_count
        assert joins == list(range(1, survivor_count + 1))
        assert (verifier.primary_batches, verifier.child_batches) == verifier_counts

        empty_frozen = copy.deepcopy(frozen)
        empty_frozen["body"]["survivor_locators"] = []
        empty_calls = []

        def resolve_empty(occurrences, *, environment):
            assert environment is clean
            assert occurrences == []
            empty_calls.append(True)
            return []

        assert _identity_phase(RUNNER,
            empty_frozen, [], environment=clean,
            resolve_batch=resolve_empty,
            validate_join=join) == []
        assert empty_calls == [True]
        assert joins == list(range(1, survivor_count + 1))

        malformed_joins = []

        def dropped_batch(occurrences, *, environment):
            return resolve_batch(occurrences, environment=environment)[:-1]

        def reversed_batch(occurrences, *, environment):
            return list(reversed(resolve_batch(occurrences, environment=environment)))

        for malformed in (dropped_batch, reversed_batch):
            _must_fail(lambda: _identity_phase(RUNNER,
                frozen, live_survivors, environment=clean,
                resolve_batch=malformed,
                validate_join=lambda *_args: malformed_joins.append(True)))
        assert malformed_joins == []

        failure_joins = []
        failed_worker_calls = []

        def unavailable_batch(_occurrences, *, environment):
            assert environment is clean
            failed_worker_calls.append(len(_occurrences))
            raise CORE.SURVIVOR.CausalSurvivorIdentityUnavailable(
                "synthetic unavailable")

        _must_be_unavailable(
            lambda: _identity_phase(RUNNER,
                frozen, live_survivors, environment=clean,
                resolve_batch=unavailable_batch,
                validate_join=lambda *_args: failure_joins.append(True)))
        assert failure_joins == []
        assert failed_worker_calls == [survivor_count]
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
        assert result["body"]["own_canon"] == {
            "status": "PENDING_NOT_EVALUATED", "lookup_performed": False,
            "match_count": None, "empty_lookup_interpreted_as_new_identity": False,
        }
        assert result["body"]["persisted_validator_replays_python_identity_validation"] is True
        assert result["body"]["persisted_validator_reruns_sp2_kernel"] is False
        projection = RUNNER.scientific_projection(result, frozen)
        assert projection["identity_occurrence_count"] == survivor_count
        assert len(projection["validity"]["ring_runs"]) == len(n_counts)
        assert projection["validity"]["ring_runs"] == ring_runs
        assert projection["validity"]["survivor_locators"] == frozen["body"]["survivor_locators"]
        assert [row["survivor_locator"] for row in projection["identity_occurrences"]] == (
            frozen["body"]["survivor_locators"])
        # A view owns its values, not the original recorded proof objects.
        original_ring = projection["validity"]["ring_runs"][0]["ring_id"]
        projection["validity"]["ring_runs"][0]["ring_id"] = "display-only"
        assert frozen["body"]["ring_runs"][0]["ring_id"] == original_ring
        projection["validity"]["ring_runs"][0]["ring_id"] = original_ring
        for key in projection["validity"]:
            incomplete = copy.deepcopy(frozen)
            del incomplete["body"][key]
            _must_fail(lambda: RUNNER.scientific_projection(result, incomplete))
        incomplete = copy.deepcopy(result)
        del incomplete["body"]["identity_occurrences"][0]["survivor_identity_result"]["body"]["semantic_subject"]
        _must_fail(lambda: RUNNER.scientific_projection(incomplete, frozen))

        # Implementation/provenance-only remint must not become false science.
        provenance_only = copy.deepcopy(validity)
        provenance_only["body"]["implementation"]["profile"] += "-successor"
        _reminted_body = provenance_only["body"]
        provenance_only["validity_freeze_id"] = RUNNER._validity_id(_reminted_body)
        reminted_result = copy.deepcopy(result)
        reminted_result["body"]["validity_freeze"]["artifact_id"] = (
            provenance_only["validity_freeze_id"])
        reminted_result["body"]["validity_freeze"]["sha256"] = "f" * 64
        reminted_result["body"]["validity_freeze"]["byte_count"] += 1
        assert RUNNER.scientific_projection(
            reminted_result, provenance_only) == projection

        # A real scientific mutation remains visible even when rehashed.
        scientific_change = copy.deepcopy(validity)
        scientific_change["body"]["ring_runs"][0]["fusion_attempt"][
            "verification_rows"][0]["receipt"]["body"]["outcome"] = "DISPROVED"
        assert RUNNER.scientific_projection(
            result, scientific_change) != projection
        cap_change = copy.deepcopy(validity)
        cap_change["body"]["operational_scope"][
            "operational_count_cap_applied"] = True
        assert RUNNER.scientific_projection(
            result, cap_change) != projection
        identity_change = copy.deepcopy(result)
        identity_change["body"]["identity_occurrences"][0][
            "survivor_identity_result"]["body"]["semantic_subject"]["id"] += "-x"
        assert RUNNER.scientific_projection(
            identity_change, validity) != projection


        result_path = os.path.join(root, RUNNER.result_file)
        # The rank-two fixture uses actual rank-one SP2 algebra for every
        # occurrence; these are synthetic joins, not proofs of the cohort rings.
        persisted = RUNNER._result_document(frozen, [
            _rank_one_exact_identity(locator, cohort, ring_runs)
            for locator in frozen["body"]["survivor_locators"]
        ]) if rank == 2 else result
        RUNNER._write_new(result_path, persisted)
        reopened, reopened_raw = RUNNER._load_exact(
            result_path, f"focused rank-{rank} result")
        assert reopened_raw == CI.canonical_bytes(persisted)
        _must_fail(lambda: RUNNER.validate_result(
            reopened, result_root=root, repo=foreign_repo))

        original_freeze = RUNNER._read_validity_freeze
        original_identity = (
            CORE.SURVIVOR.validate_recorded_identity)
        original_batch = CORE.SURVIVOR.SCALAR_IDENTITY.compute_complete_scalar_braided_identity_batch
        original_c4 = CORE.ATTEMPT.LOCAL_BATCH.OBJECT.execute_closed_presentation
        original_c5 = (
            CORE.ATTEMPT.LOCAL_BATCH.execute_braided_child_presentation)
        identity_validations = []
        lattice_validations = []
        lattice = CORE.SURVIVOR.SCALAR_IDENTITY.GAUGE_LATTICE
        original_lattice = lattice.validate_canonical_saturated_left_kernel
        forbidden = []

        def freeze_without_archive_io(
                document, *, result_root, repo=CORE.REPO,
                full_archive_reopen=True):
            assert full_archive_reopen is True
            original_freeze(
                document, result_root=result_root, repo=repo,
                full_archive_reopen=False)
            # Explicit synthetic presentation transport for the synthetic
            # archive joins. Real full-archive reads are qualified separately.
            raw = CI.canonical_bytes(cohort["rings"][0]["input_spec"])
            return [(raw, raw) for _ in document["body"]["survivor_locators"]]

        def validate_identity(document, fusion_raw, braided_raw):
            identity_validations.append(document["result_id"])
            return original_identity(document, fusion_raw, braided_raw) if rank == 2 else document

        def validate_lattice(matrix, basis):
            lattice_validations.append((copy.deepcopy(matrix), copy.deepcopy(basis)))
            return original_lattice(matrix, basis)

        def forbidden_execution(*_args, **_kwargs):
            forbidden.append(True)
            raise AssertionError(f"persisted rank-{rank} replay reran C4/C5/Julia SP2")

        RUNNER._read_validity_freeze = (
            freeze_without_archive_io)
        CORE.SURVIVOR.validate_recorded_identity = validate_identity
        lattice.validate_canonical_saturated_left_kernel = validate_lattice
        CORE.SURVIVOR.SCALAR_IDENTITY.compute_complete_scalar_braided_identity_batch = forbidden_execution
        CORE.ATTEMPT.LOCAL_BATCH.OBJECT.execute_closed_presentation = (
            forbidden_execution)
        CORE.ATTEMPT.LOCAL_BATCH.execute_braided_child_presentation = (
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
            del RUNNER._read_validity_freeze
            CORE.SURVIVOR.validate_recorded_identity = original_identity
            lattice.validate_canonical_saturated_left_kernel = original_lattice
            CORE.SURVIVOR.SCALAR_IDENTITY.compute_complete_scalar_braided_identity_batch = original_batch
            CORE.ATTEMPT.LOCAL_BATCH.OBJECT.execute_closed_presentation = original_c4
            CORE.ATTEMPT.LOCAL_BATCH.execute_braided_child_presentation = (
                original_c5)
        # Two independent complete reads, without the retired immediate mode.
        assert len(identity_validations) == 2 * survivor_count
        assert len(lattice_validations) == (4 * survivor_count if rank == 2 else 0)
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
        noncontiguous["body"]["ring_runs"][-1][
            "fusion_request_ordinal"] = 80
        _must_fail(lambda: RUNNER.validate_validity_freeze(
            _remint_validity(noncontiguous), result_root=root,
            full_archive_reopen=False))
        for cap in ("operational_count_cap_applied", "operational_rank_cap_applied"):
            capped = copy.deepcopy(validity)
            capped["body"]["operational_scope"][cap] = True
            _must_fail(lambda: RUNNER._schema_validator().validate(capped))
        short_circuit = copy.deepcopy(result)
        short_circuit["body"]["first_positive_short_circuit_used"] = True
        _must_fail(lambda: RUNNER._schema_validator().validate(short_circuit))
        invented_lookup = copy.deepcopy(result)
        invented_lookup["body"]["own_canon"]["empty_lookup_interpreted_as_new_identity"] = True
        _must_fail(lambda: RUNNER._schema_validator().validate(invented_lookup))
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
        # Historical producer metadata is readable. An unbound result edit
        # must still fail the ordinary complete reader.
        archived = _remint_validity(core_path_drift)
        RUNNER.validate_validity_freeze(archived, result_root=root, full_archive_reopen=False)
        fresh_drift = copy.deepcopy(result)
        fresh_drift["body"]["implementation"] = archived["body"]["implementation"]
        _must_fail(lambda: RUNNER.validate_result(fresh_drift, result_root=root))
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

    # Exact cohort configuration remains enforced before output creation.
    configuration_fields = ("cohort_ids", "result_file", "schema_path")
    if rank != 2:
        configuration_fields += ("manifest_schema",)
    for field in configuration_fields:
        original = getattr(RUNNER, field)
        setattr(RUNNER, field, "changed")
        try:
            with tempfile.TemporaryDirectory(prefix="autotqft-cohort-config-") as root:
                output = os.path.join(root, "output")
                _must_fail(lambda: RUNNER.run(output_dir=output, environment=hostile))
                assert not os.path.lexists(output)
        finally:
            setattr(RUNNER, field, original)

    for bad_rank in (True, False, 1, 5, "3", None):
        _must_fail(lambda: CORE.BoundedCohortRunner(bad_rank))
    foreign_contract = CORE.BoundedCohortRunner(3 if rank == 4 else 4)
    _must_fail(lambda: foreign_contract.validate_validity_freeze(
        validity, result_root="/synthetic/cohort", full_archive_reopen=False))
    assert vars(RUNNER) == initial_runner_state
    assert callable(RUNNER.run)
    RUNNER._require_configuration()
    print(f"bounded cohort rank {rank}: complete accounting and scientific projection, "
          "atomic identity, archive/authority/configuration controls PASS")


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
    for rank in (2, 3, 4):
        if rank != 2:
            _check_manifest(rank)
        _check_runner(rank)


if __name__ == "__main__":
    main()
