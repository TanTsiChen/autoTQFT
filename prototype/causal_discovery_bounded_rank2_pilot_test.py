"""Cheap synthetic controls for the bounded rank<=2 discovery pilot."""

import copy
import os
import tempfile

import jsonschema

import canonical_identity as CI
import causal_discovery_bounded_multi_n_runner_core as PILOT

LOW_RANK = PILOT.BoundedCohortRunner(2)
import solver_verifier_contract as CONTRACT


def _reference(name, schema="synthetic-artifact@v1"):
    raw = ("bounded-rank2-synthetic:" + name).encode("utf-8")
    return CONTRACT.artifact_reference(name, schema, raw)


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
        return CONTRACT.build_primary_object_receipt(
            proposition_profile="fusion-category-pentagon@v1",
            verification_route_profile=(
                "shared-process-local-batch-exact-scalar-closed-object@v1"),
            **common)
    return CONTRACT.build_dependent_object_receipt(
        proposition_profile="braided-category-hexagon@v1",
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
        self.qualification = {
            "schema": "synthetic-selection-qualification@v1",
            "qualification_id": "qualification-" + name,
            "body": {"selected_proposal": copy.deepcopy(self.reference)},
        }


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


def _supervisors(cohort, proposer, verifier):
    ring_by_input = {
        row["input_reference"]["artifact_id"]: row["ring_id"]
        for row in cohort["rings"]
    }

    def fusion(reference, _raw, **keywords):
        assert keywords["proposal_session"] is proposer
        assert keywords["source_mode"] == "source_blind_discovery"
        ring_id = ring_by_input[reference["artifact_id"]]
        proposer.dispatch("fusion", keywords["invocation_ordinal"])
        rows = [
            _Verification(ring_id, ordinal, outcome, "fusion")
            for ordinal, outcome in enumerate(_FUSION_OUTCOMES[ring_id], 1)
        ]
        return _Attempt(
            "synthetic-attempt-%s-f" % ring_id.lower(), "fusion", rows,
            verifier)

    def braiding(parent, **keywords):
        assert keywords["proposal_session"] is proposer
        assert keywords["source_mode"] == "source_blind_discovery"
        proposer.dispatch("braiding", keywords["invocation_ordinal"])
        rows = [
            _Verification(
                parent.ring_id, ordinal, outcome, "braiding", parent)
            for ordinal, outcome in enumerate(
                _BRAIDING_OUTCOMES[(parent.ring_id, parent.ordinal)], 1)
        ]
        return _Attempt(
            "synthetic-attempt-%s-r-%02d" %
            (parent.ring_id.lower(), parent.ordinal),
            "braiding", rows, verifier)

    return fusion, braiding


def _summary(attempt, verifications, role):
    assert attempt.role == role
    assert tuple(verifications) == attempt.verifications
    rows = [{
        "proposal_reference": copy.deepcopy(row.reference),
        "selection_qualification": copy.deepcopy(row.qualification),
        "receipt": copy.deepcopy(row.receipt),
    } for row in verifications]
    terminal_raw = ("terminal:" + attempt.attempt_id).encode("utf-8")
    return {}, {
        "role": role,
        "attempt_id": attempt.attempt_id,
        "terminal_manifest_id": "manifest-" + attempt.attempt_id,
        "terminal_reference": CONTRACT.artifact_reference(
            "terminal-" + attempt.attempt_id,
            "causal-category-attempt-terminal@v1-candidate", terminal_raw),
        "proposal_ids": list(attempt.proposal_ids),
        "verification_rows": rows,
        "all_archived_proposals_locally_verified": True,
    }


def _must_fail(action):
    try:
        action()
    except (PILOT.BoundedCohortRejected, jsonschema.ValidationError,
            ValueError):
        return
    raise AssertionError("off-contract bounded-rank2 pilot data was accepted")


def _must_be_unavailable(action):
    try:
        action()
    except PILOT.BoundedCohortUnavailable:
        return
    raise AssertionError("operational topology failure became a verdict")


def _remint_validity(document):
    changed = copy.deepcopy(document)
    changed["validity_freeze_id"] = LOW_RANK._validity_id(changed["body"])
    return changed


def _rank_one_exact_identity(locator, cohort, ring_runs):
    """Build a cheap, mathematically valid identity for persisted replay."""
    coordinates = PILOT.SURVIVOR._logical_coordinates(
        cohort["rings"][0]["input_spec"], include_r=True)
    n_payload = coordinates["N"]["payload"]
    sparse_n = PILOT.SURVIVOR._sparse_n(n_payload)
    empty_signature = CI.canonical_json({
        "schema": "scalar-gauge-orbit-signature@v2",
        "lattice_canonicalization": "autotqft-saturated-row-hnf@v1",
        "support_pattern": [],
        "saturated_kernel_basis": [],
        "invariant_vector": [],
    })
    fusion_subject = PILOT.SURVIVOR.K2.mint_spine_identity(
        "F", n_payload["basis_labels"], n_payload["unit_label"], sparse_n,
        canonical_f_orbit_signature=empty_signature)
    braided_subject = PILOT.SURVIVOR.K2.mint_spine_identity(
        "R", n_payload["basis_labels"], n_payload["unit_label"], sparse_n,
        canonical_f_orbit_signature=empty_signature,
        canonical_joint_fr_orbit_signature=empty_signature)
    kernel = {
        "schema": PILOT.SURVIVOR.KERNEL_SCHEMA,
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
        "authority": PILOT.SURVIVOR.AUTHORITY,
        "scope": (
            "one_archive_qualified_complete_multiplicity_free_scalar_"
            "braided_presentation"),
        "fusion_archive_binding":
            PILOT._PRODUCTION_EXPECTED_ARCHIVE_BINDING(
                run["fusion_attempt"], parent_row),
        "braided_archive_binding":
            PILOT._PRODUCTION_EXPECTED_ARCHIVE_BINDING(
                braided_summary, child_row),
        "logical_n": coordinates["N"],
        "logical_f": coordinates["F"],
        "logical_r": coordinates["R"],
        "implementation": PILOT.SURVIVOR._implementation_binding(),
        "kernel": kernel,
        "fusion_semantic_parent": fusion_subject,
        "semantic_subject": braided_subject,
        "one_presentation_orbit_identity_established": True,
        "equivalence_ruleset": "equivalence@v1-joint-fr-gauge@2",
        "persistent_artifact_emitted": False,
        **{field: False for field in PILOT.SURVIVOR._FALSE_FIELDS},
    }
    return {
        "schema": PILOT.SURVIVOR.RESULT_SCHEMA,
        "result_id": PILOT.SURVIVOR._result_id(body),
        "body": body,
    }


def main():
    cohort = LOW_RANK.load_cohort()
    assert [row["ring_id"] for row in cohort["rings"]] == [
        "R1_001", "R2_001", "R2_002"]
    assert [row["categorical_rank"] for row in cohort["rings"]] == [1, 2, 2]
    assert [len(row["input_spec"]["N"]) for row in cohort["rings"]] == [1, 4, 5]

    hostile = dict(os.environ)
    for name in PILOT.DISCOVERY_CAMPAIGN.EXTERNAL_SOURCE_ENVIRONMENT:
        hostile[name] = "/forbidden/external-answer-key"
    hostile["KB_DIR"] = "/forbidden/prior-product"
    clean = LOW_RANK._source_blind_environment(hostile)
    assert not (
        set(PILOT.DISCOVERY_CAMPAIGN.EXTERNAL_SOURCE_ENVIRONMENT) & set(clean))
    assert "KB_DIR" not in clean

    proposer = _Proposer()
    verifier = _Verifier()
    fusion, braiding = _supervisors(cohort, proposer, verifier)
    _must_fail(lambda: LOW_RANK._nonproduction_injected_search_phase(
        cohort, base_directory="/synthetic/archive", environment=clean,
        proposer=proposer, verifier=verifier,
        supervise_fusion=fusion, supervise_braiding=braiding,
        summarize=_summary))
    ring_runs, live_survivors = LOW_RANK._nonproduction_injected_search_phase(
        cohort, base_directory="/synthetic/archive", environment=clean,
        proposer=proposer, verifier=verifier,
        supervise_fusion=fusion, supervise_braiding=braiding,
        summarize=_summary,
        _token=PILOT._NONPRODUCTION_INJECTED_TEST_SEAM_TOKEN)
    assert [row["fusion_request_ordinal"] for row in ring_runs] == [1, 3, 6]
    assert [
        child["request_ordinal"] for run in ring_runs
        for child in run["braiding_attempts"]] == [2, 4, 5, 7]
    assert proposer.request_count == 7
    assert proposer.fusion_count == 3
    assert proposer.braiding_count == 4
    assert verifier.primary_batches == 3
    assert verifier.child_batches == 4
    assert len(live_survivors) == 6
    assert [row[0]["survivor_ordinal"] for row in live_survivors] == list(
        range(1, 7))

    topology = LOW_RANK._topology_observation(
        proposer.telemetry, verifier.telemetry, ring_runs)
    session_binding = _reference(
        "synthetic-persistent-proposer-session",
        PILOT.PROPOSER_CAMPAIGN.SNAPSHOT_SCHEMA)
    validity = LOW_RANK._validity_document(
        cohort, session_binding, ring_runs, live_survivors, topology)
    LOW_RANK._schema_validator().validate(validity)
    assert validity["body"]["operational_scope"] == {
        "operational_rank_cap_applied": False,
        "operational_count_cap_applied": False,
        "diagnostic_wall_time_stop_seconds": None,
        "diagnostic_process_tree_memory_stop_bytes": None,
        "worker_count": 1,
        "time_for_space_substitution": False,
    }
    assert validity["body"]["telemetry_verdict_authority"] is False
    with tempfile.TemporaryDirectory(
            prefix="autotqft-bounded-rank2-pilot-focused-") as root:
        path = os.path.join(root, LOW_RANK.validity_file)
        with open(path, "xb") as handle:
            handle.write(CI.canonical_bytes(validity))
        frozen, raw = LOW_RANK._load_exact(path, "synthetic validity freeze")
        assert raw == CI.canonical_bytes(validity)
        LOW_RANK.validate_validity_freeze(
            frozen, result_root=root, full_archive_reopen=False)
        freeze_validated = True

        verifier_counts_before_identity = (
            verifier.primary_batches, verifier.child_batches)
        batch_calls = []
        immediate_batch_calls = []

        def resolve_batch(occurrences, *, environment):
            assert freeze_validated
            assert environment is clean
            assert (verifier.primary_batches, verifier.child_batches) == (
                verifier_counts_before_identity)
            expected_ids = [
                "bounded-rank2-survivor-%04d" % ordinal
                for ordinal in range(1, len(live_survivors) + 1)
            ]
            assert [row["occurrence_id"] for row in occurrences] == expected_ids
            assert [
                (row["fusion_verification"], row["braided_verification"])
                for row in occurrences
            ] == [(row[1], row[2]) for row in live_survivors]
            batch_calls.append(tuple(expected_ids))
            return {
                "schema": "synthetic-sp2-batch-handle@v1",
                "occurrences": list(occurrences),
            }

        def immediate_batch(handle):
            immediate_batch_calls.append(handle["schema"])
            occurrence_ids = [
                row["occurrence_id"] for row in handle["occurrences"]]
            occurrence_results = [
                {
                    "occurrence_id": occurrence_id,
                    "result": {
                        "schema": "synthetic-survivor-identity@v1",
                        "call_ordinal": ordinal,
                    },
                }
                for ordinal, occurrence_id in enumerate(occurrence_ids, 1)
            ]
            return {
                "schema": "synthetic-survivor-identity-batch@v1",
                "body": {
                    "occurrence_ids": occurrence_ids,
                    "occurrence_results": occurrence_results,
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

        joined = []

        def join(identity, locator, frozen_cohort, frozen_runs):
            assert frozen_cohort == cohort
            assert frozen_runs == ring_runs
            assert identity["call_ordinal"] == locator["survivor_ordinal"]
            joined.append(locator["survivor_ordinal"])

        _must_fail(lambda: LOW_RANK._nonproduction_injected_identity_phase(
            frozen, live_survivors, environment=clean,
            resolve_batch=resolve_batch,
            validate_immediate_batch=immediate_batch,
            validate_join=join))
        identities = LOW_RANK._nonproduction_injected_identity_phase(
            frozen, live_survivors, environment=clean,
            resolve_batch=resolve_batch,
            validate_immediate_batch=immediate_batch,
            validate_join=join,
            _token=PILOT._NONPRODUCTION_INJECTED_TEST_SEAM_TOKEN)
        assert len(batch_calls) == len(immediate_batch_calls) == 1
        assert len(identities) == len(live_survivors) == 6
        assert [row["call_ordinal"] for row in identities] == list(
            range(1, 7))
        assert joined == list(range(1, 7))
        assert (verifier.primary_batches, verifier.child_batches) == (
            verifier_counts_before_identity)

        # A batch-worker failure is operational.  It cannot expose a partial
        # occurrence list, enter one archive join, or mint a result artifact.
        failed_worker_calls = []
        failed_worker_validation_calls = []
        failed_worker_joins = []

        def unavailable_batch(occurrences, *, environment):
            assert environment is clean
            failed_worker_calls.append(len(occurrences))
            raise PILOT.SURVIVOR.CausalSurvivorIdentityUnavailable(
                "synthetic batch worker unavailable")

        def forbidden_failed_worker_validation(_handle):
            failed_worker_validation_calls.append(True)
            raise AssertionError("failed batch worker produced a handle")

        _must_be_unavailable(
            lambda: LOW_RANK._nonproduction_injected_identity_phase(
                frozen, live_survivors, environment=clean,
                resolve_batch=unavailable_batch,
                validate_immediate_batch=forbidden_failed_worker_validation,
                validate_join=lambda *_arguments: failed_worker_joins.append(
                    True),
                _token=PILOT._NONPRODUCTION_INJECTED_TEST_SEAM_TOKEN))
        assert failed_worker_calls == [len(live_survivors)]
        assert failed_worker_validation_calls == []
        assert failed_worker_joins == []
        assert not os.path.lexists(os.path.join(root, LOW_RANK.result_file))

        # Even a validator-returned batch cannot release a prefix: topology is
        # checked in full before the first occurrence archive join.
        malformed_joins = []

        def dropped_occurrence_batch(handle):
            document = immediate_batch(handle)
            document["body"]["occurrence_results"].pop()
            return document

        _must_fail(lambda: LOW_RANK._nonproduction_injected_identity_phase(
            frozen, live_survivors, environment=clean,
            resolve_batch=resolve_batch,
            validate_immediate_batch=dropped_occurrence_batch,
            validate_join=lambda *_arguments: malformed_joins.append(True),
            _token=PILOT._NONPRODUCTION_INJECTED_TEST_SEAM_TOKEN))
        assert malformed_joins == []

        result = LOW_RANK._result_document(frozen, identities)
        LOW_RANK._schema_validator().validate(result)
        _must_fail(lambda: LOW_RANK.validate_immediate_result(
            result, frozen, result_root=root))
        assert result["body"]["identity_kernel_execution_count"] == 6
        assert result["body"][
            "all_exact_valid_identity_occurrences_retained"] is True
        assert result["body"]["first_positive_short_circuit_used"] is False
        assert result["body"]["own_canon"] == {
            "status": "PENDING_NOT_EVALUATED",
            "lookup_performed": False,
            "match_count": None,
            "empty_lookup_interpreted_as_new_identity": False,
        }
        assert [row["status"] for row in result["body"][
            "external_databases"]] == ["NOT_EVALUATED"] * 3
        assert result["body"][
            "persisted_validator_replays_python_identity_validation"] is True
        assert result["body"][
            "persisted_validator_reruns_sp2_kernel"] is False

        # Persist and reopen a production-shaped result whose survivor
        # documents pass the real deep Python identity validator.  The
        # synthetic validity archive lacks on-disk attempt roots, so this one
        # focused seam skips only that unrelated archive-I/O layer.  The
        # public persisted validator, identity join, and survivor algebra are
        # otherwise the production call chain.
        exact_identities = [
            _rank_one_exact_identity(locator, cohort, ring_runs)
            for locator in frozen["body"]["survivor_locators"]
        ]
        persisted_result = LOW_RANK._result_document(frozen, exact_identities)
        result_path = os.path.join(root, LOW_RANK.result_file)
        LOW_RANK._write_new(result_path, persisted_result)
        reopened_result, reopened_raw = LOW_RANK._load_exact(
            result_path, "focused persisted pilot result")
        assert reopened_raw == CI.canonical_bytes(persisted_result)

        original_freeze_validator = (
            LOW_RANK.validate_validity_freeze)
        original_identity_validator = (
            PILOT._PRODUCTION_VALIDATE_IDENTITY_DOCUMENT)
        lattice = PILOT.SURVIVOR.SCALAR_IDENTITY.GAUGE_LATTICE
        original_lattice_validator = (
            lattice.validate_canonical_saturated_left_kernel)
        original_singleton_sp2 = PILOT.SURVIVOR._run_kernel
        original_batch_sp2 = PILOT.SURVIVOR._run_kernel_batch
        original_c4 = PILOT.ATTEMPT.ADAPTER.OBJECT.execute_closed_presentation
        original_c5 = (
            PILOT.ATTEMPT.ADAPTER.CHILD.execute_braided_child_presentation)
        deep_identity_validation_calls = []
        python_identity_lattice_validation_calls = []
        forbidden_post_freeze_execution_calls = []

        def focused_validity_without_archive_io(
                document, *, result_root, repo=PILOT.REPO,
                full_archive_reopen=True):
            assert full_archive_reopen is True
            return original_freeze_validator(
                document, result_root=result_root, repo=repo,
                full_archive_reopen=False)

        def counted_identity_validation(document):
            deep_identity_validation_calls.append(document["result_id"])
            return original_identity_validator(document)

        def counted_identity_lattice_validation(matrix, basis):
            python_identity_lattice_validation_calls.append(
                (copy.deepcopy(matrix), copy.deepcopy(basis)))
            return original_lattice_validator(matrix, basis)

        def forbidden_post_freeze_execution(*_arguments, **_keywords):
            forbidden_post_freeze_execution_calls.append(True)
            raise AssertionError(
                "persisted result validation reran C4, C5, or Julia SP2")

        LOW_RANK.validate_validity_freeze = (
            focused_validity_without_archive_io)
        PILOT._PRODUCTION_VALIDATE_IDENTITY_DOCUMENT = (
            counted_identity_validation)
        lattice.validate_canonical_saturated_left_kernel = (
            counted_identity_lattice_validation)
        PILOT.SURVIVOR._run_kernel = forbidden_post_freeze_execution
        PILOT.SURVIVOR._run_kernel_batch = forbidden_post_freeze_execution
        PILOT.ATTEMPT.ADAPTER.OBJECT.execute_closed_presentation = (
            forbidden_post_freeze_execution)
        PILOT.ATTEMPT.ADAPTER.CHILD.execute_braided_child_presentation = (
            forbidden_post_freeze_execution)
        try:
            assert LOW_RANK.validate_result(
                reopened_result, result_root=root) == reopened_result
        finally:
            del LOW_RANK.validate_validity_freeze
            PILOT._PRODUCTION_VALIDATE_IDENTITY_DOCUMENT = (
                original_identity_validator)
            lattice.validate_canonical_saturated_left_kernel = (
                original_lattice_validator)
            PILOT.SURVIVOR._run_kernel = original_singleton_sp2
            PILOT.SURVIVOR._run_kernel_batch = original_batch_sp2
            PILOT.ATTEMPT.ADAPTER.OBJECT.execute_closed_presentation = original_c4
            PILOT.ATTEMPT.ADAPTER.CHILD.execute_braided_child_presentation = (
                original_c5)
        assert len(deep_identity_validation_calls) == len(exact_identities) == 6
        # Each deep survivor validation replays both the F and joint F/R
        # saturated-character-lattice checks.  This is deliberately honest
        # Python identity-validation replay, not a second Julia SP2 execution.
        assert len(python_identity_lattice_validation_calls) == (
            2 * len(exact_identities))
        assert forbidden_post_freeze_execution_calls == []

        missing = copy.deepcopy(validity)
        missing["body"]["survivor_locators"].pop()
        _must_fail(lambda: LOW_RANK.validate_validity_freeze(
            _remint_validity(missing), result_root=root,
            full_archive_reopen=False))

        skipped_parent = copy.deepcopy(validity)
        skipped_parent["body"]["ring_runs"][1]["braiding_attempts"].pop()
        _must_fail(lambda: LOW_RANK.validate_validity_freeze(
            _remint_validity(skipped_parent), result_root=root,
            full_archive_reopen=False))

        noncontiguous = copy.deepcopy(validity)
        noncontiguous["body"]["ring_runs"][2]["fusion_request_ordinal"] = 60
        _must_fail(lambda: LOW_RANK.validate_validity_freeze(
            _remint_validity(noncontiguous), result_root=root,
            full_archive_reopen=False))

        capped = copy.deepcopy(validity)
        capped["body"]["operational_scope"][
            "operational_rank_cap_applied"] = True
        _must_fail(lambda: LOW_RANK._schema_validator().validate(capped))

        short_circuit = copy.deepcopy(result)
        short_circuit["body"]["first_positive_short_circuit_used"] = True
        _must_fail(lambda: LOW_RANK._schema_validator().validate(short_circuit))

        invented_external = copy.deepcopy(result)
        invented_external["body"]["external_databases"][0][
            "status"] = "MATCHED"
        _must_fail(lambda: LOW_RANK._schema_validator().validate(
            invented_external))

        invented_empty_lookup = copy.deepcopy(result)
        invented_empty_lookup["body"]["own_canon"][
            "empty_lookup_interpreted_as_new_identity"] = True
        _must_fail(lambda: LOW_RANK._schema_validator().validate(
            invented_empty_lookup))

        escalated = copy.deepcopy(result)
        escalated["body"]["novelty_authority"] = True
        _must_fail(lambda: LOW_RANK._schema_validator().validate(escalated))

    # Topology counters are verdict-inert operational observations.  A
    # mismatch is typed unavailable and cannot alter one receipt or mint a
    # validity/result artifact.
    ring_runs_before_topology_failure = CI.canonical_bytes(ring_runs)
    bad_proposer_telemetry = proposer.telemetry
    bad_proposer_telemetry["worker_process_started_count"] = 2
    _must_be_unavailable(lambda: LOW_RANK._topology_observation(
        bad_proposer_telemetry, verifier.telemetry, ring_runs))
    assert CI.canonical_bytes(ring_runs) == ring_runs_before_topology_failure
    assert [
        row["receipt"]["body"]["outcome"]
        for run in ring_runs
        for row in run["fusion_attempt"]["verification_rows"]
    ] == [
        outcome for ring_id in LOW_RANK.cohort_ids
        for outcome in _FUSION_OUTCOMES[ring_id]
    ]

    # Public run rejects synthetic/replaced production capabilities before it
    # creates an output root.  Synthetic execution remains confined to the
    # token-gated private phase seams exercised above.
    def rejected_public_patch(owner, name, replacement):
        original = getattr(owner, name)
        own_attribute = name in vars(owner)
        setattr(owner, name, replacement)
        try:
            with tempfile.TemporaryDirectory(
                    prefix="autotqft-bounded-rank2-public-binding-") as root:
                output = os.path.join(root, "output")
                _must_fail(lambda: LOW_RANK.run(
                    output_dir=output, environment=hostile))
                assert not os.path.lexists(output)
        finally:
            if own_attribute:
                setattr(owner, name, original)
            else:
                delattr(owner, name)

    def synthetic_callpoint(*_arguments, **_keywords):
        raise AssertionError("synthetic callpoint entered public run")

    rejected_public_patch(
        PILOT.PROPOSER_CAMPAIGN, "CausalProposalCampaignSession", _Proposer)
    rejected_public_patch(
        PILOT.LOCAL_CAMPAIGN, "LocalVerificationCampaignSession", _Verifier)
    rejected_public_patch(
        PILOT.ATTEMPT, "supervise_scalar_fusion", synthetic_callpoint)
    rejected_public_patch(
        PILOT.ATTEMPT, "supervise_scalar_braiding", synthetic_callpoint)
    rejected_public_patch(
        PILOT.BRAIDED, "_attempt_summary", synthetic_callpoint)
    rejected_public_patch(
        PILOT.BRAIDED, "_reopen_attempt_summary", synthetic_callpoint)
    rejected_public_patch(
        PILOT.SURVIVOR, "resolve_braided_survivor_identity_batch",
        synthetic_callpoint)
    rejected_public_patch(
        PILOT.SURVIVOR, "validate_immediate_batch_result",
        synthetic_callpoint)
    rejected_public_patch(
        type(LOW_RANK), "validate_validity_freeze", synthetic_callpoint)
    rejected_public_patch(
        PILOT.IDENTITY_JOIN, "_expected_archive_binding",
        synthetic_callpoint)
    rejected_public_patch(
        type(LOW_RANK), "_validate_identity_document", synthetic_callpoint)
    rejected_public_patch(
        type(LOW_RANK), "_identity_archive_join", synthetic_callpoint)
    rejected_public_patch(type(LOW_RANK), "_identity_join", synthetic_callpoint)
    for production_alias in (
            "_PRODUCTION_PROPOSER_SESSION",
            "_PRODUCTION_RESOLVE_IDENTITY_BATCH",
            "_PRODUCTION_VALIDATE_IMMEDIATE_IDENTITY_BATCH"):
        rejected_public_patch(PILOT, production_alias, synthetic_callpoint)
    for name in ("_search_phase", "validate_validity_freeze", "_execute_identity_batch_phase",
                 "_identity_phase", "_identity_join", "_result_document"):
        rejected_public_patch(type(LOW_RANK), name, synthetic_callpoint)
        rejected_public_patch(LOW_RANK, name, synthetic_callpoint)
    LOW_RANK._require_production_callpoints()

    print(
        "causal_discovery_bounded_rank2_pilot_test: exact L0 cohort + "
        "synthetic multi-parent/multi-survivor freeze-before-SP2 controls + "
        "one atomic occurrence-preserving SP2 batch + deep persisted "
        "identity-validation replay pass")


if __name__ == "__main__":
    main()
