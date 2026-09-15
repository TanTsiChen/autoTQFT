"""Exact controls for the proved-parent matrix C7 executor."""

import copy
import json
import os
import pickle

from autotqft.evidence import exact_json as CI
import solver_verifier_contract as CONTRACT
from autotqft.verification import receipt as RECEIPT
import solver_verifier_frozen_family as FAMILY
import solver_verifier_matrix_equivalence_executor as EXECUTOR
from solver_verifier_equivalence_executor_test import exercise_evidence_assembly


HERE = os.path.dirname(os.path.abspath(__file__))


def rejects(action, label):
    try:
        action()
    except (TypeError, ValueError, RuntimeError):
        return
    raise AssertionError(
        "matrix pair executor accepted " + label)


def _reference(identity, raw, schema="spec@v2"):
    return CONTRACT.artifact_reference(identity, schema, raw)


def _positive_receipt(subject, suffix, profile):
    runtime = _reference(
        "runtime-" + suffix, b"runtime:" + suffix.encode("ascii"),
        "runtime-contract@v1")
    implementation = _reference(
        "implementation-" + suffix,
        b"implementation:" + suffix.encode("ascii"),
        "validator-implementation@v1")
    component = _reference(
        "component-" + suffix, b"component:" + suffix.encode("ascii"),
        "validator-component@v1")
    evidence = _reference(
        "evidence-" + suffix, b"evidence:" + suffix.encode("ascii"),
        "exact-predicate-evidence@v1")
    plan = [
        {
            "predicate_id": "contract",
            "cost_class": "C0_contract_bytes",
            "depends_on": [],
            "proposition": "exact-contract-and-indexing@v1",
        },
        {
            "predicate_id": "based_ring",
            "cost_class": "C1_based_ring",
            "depends_on": ["contract"],
            "proposition": "exact-based-ring-validity@v1",
        },
        {
            "predicate_id": "local_blocks",
            "cost_class": "C3_local_blocks",
            "depends_on": ["based_ring"],
            "proposition": "complete-exact-coordinate-blocks@v1",
        },
        {
            "predicate_id": "pentagon",
            "cost_class": "C4_global_coherence",
            "depends_on": ["local_blocks"],
            "proposition": "exact-pentagon-coherence@v1",
        },
        {
            "predicate_id": "braiding",
            "cost_class": "C5_child_profile",
            "depends_on": ["pentagon"],
            "proposition": "exact-hexagon-coherence@v1",
        },
    ]
    trace = [{
        "predicate_id": item["predicate_id"],
        "outcome": "PROVED",
        "evidence_artifacts": [evidence],
    } for item in plan]
    return RECEIPT.build_primary(
        subject=subject,
        proposition_profile=profile,
        verification_route_profile="exact-matrix-closed-object@v1",
        runtime_contract=runtime,
        implementation=implementation,
        component_closure=[component],
        predicate_plan=plan,
        execution_trace=trace,
        outcome="PROVED")


def _family(raw_a, raw_b, profile="fusion-category-validity@v1"):
    subject_a = _reference("a4-matrix-presentation-a", raw_a)
    subject_b = _reference("a4-matrix-presentation-b", raw_b)
    receipt_a = _positive_receipt(subject_a, "a4-matrix-a", profile)
    receipt_b = _positive_receipt(subject_b, "a4-matrix-b", profile)
    family = FAMILY.build_frozen_parent_family(profile, [
        {
            "subject_reference": subject_b,
            "subject_bytes": raw_b,
            "receipt": receipt_b,
        },
        {
            "subject_reference": subject_a,
            "subject_bytes": raw_a,
            "receipt": receipt_a,
        },
    ])
    resolved = FAMILY.resolve_frozen_parent_family(
        family,
        subject_bytes_by_id={
            subject_a["artifact_id"]: raw_a,
            subject_b["artifact_id"]: raw_b,
        },
        receipt_bytes_by_id={
            receipt_a["receipt_id"]: CI.canonical_bytes(receipt_a),
            receipt_b["receipt_id"]: CI.canonical_bytes(receipt_b),
        })
    return resolved, (receipt_a, receipt_b)


def _exercise_progress_transport():
    observed = {}
    original_run = EXECUTOR.subprocess.run

    class Completed:
        returncode = 7

    def fake_run(argv, **kwargs):
        observed["argv"] = tuple(argv)
        observed["kwargs"] = dict(kwargs)
        return Completed()

    try:
        EXECUTOR.subprocess.run = fake_run
        kernel = EXECUTOR._run_kernel(
            b"{}", b"{}", "fusion_category", {}, b"{}",
            implementation_snapshot={
                relative: b"source"
                for relative in EXECUTOR._JULIA_SNAPSHOT_FILES
            },
            environment={
                "JULIA_BIN": "/operational/fake-julia",
                "JULIA_VERIFY_PROJECT": "/operational/fake-project",
            })
    finally:
        EXECUTOR.subprocess.run = original_run

    assert kernel["proof_kind"] == "RUNTIME_FAILURE"
    assert observed["kwargs"]["stdout"] is EXECUTOR.subprocess.DEVNULL
    assert observed["kwargs"]["stderr"] is None
    assert observed["kwargs"]["check"] is False
    assert observed["argv"][-1].endswith("proved-parent-pair.json")

    try:
        EXECUTOR.subprocess.run = fake_run
        experimental = EXECUTOR._run_kernel(
            b"{}", b"{}", "fusion_category", {}, b"{}",
            implementation_snapshot={
                relative: b"source"
                for relative in EXECUTOR._JULIA_SNAPSHOT_FILES
            },
            environment={
                "JULIA_BIN": "/operational/fake-julia",
                "JULIA_VERIFY_PROJECT": "/operational/fake-project",
            },
            coefficient_home_experiment=(
                EXECUTOR.RELATIVE_COEFFICIENT_HOME_EXPERIMENT))
    finally:
        EXECUTOR.subprocess.run = original_run
    assert experimental["proof_kind"] == "RUNTIME_FAILURE"
    assert observed["argv"][-1] == (
        EXECUTOR.RELATIVE_COEFFICIENT_HOME_EXPERIMENT)
    assert experimental["evidence"] == {
        "nondefault_coefficient_home_experiment": True,
        "coefficient_home_construction_requested":
            EXECUTOR.RELATIVE_COEFFICIENT_HOME_EXPERIMENT,
        "coefficient_home_construction_observed": "NOT_REACHED",
        "default_coefficient_home_route_changed": False,
    }


def main():
    _exercise_progress_transport()
    fixture = os.path.join(HERE, "fixtures", "mult_control_a4.spec.json")
    classification_fixture = os.path.join(
        HERE, "fixtures", "a4_neargroup_classification_certificate.json")
    original = json.load(open(fixture, encoding="utf-8"))
    first = copy.deepcopy(original)
    second = copy.deepcopy(original)
    first["cat"] = "a4-matrix-receipt-control-a"
    second["cat"] = "a4-matrix-receipt-control-b"
    raw_a = json.dumps(
        first, sort_keys=True, separators=(",", ":")).encode("utf-8")
    raw_b = json.dumps(
        second, sort_keys=True, separators=(",", ":")).encode("utf-8")
    resolved, parents = _family(raw_a, raw_b)

    execution = EXECUTOR.execute_exact_matrix_presentation_pair(
        resolved,
        "a4-matrix-presentation-b",
        "a4-matrix-presentation-a",
        "fusion_category")
    exercise_evidence_assembly(execution, resolved)
    receipt = execution.receipt
    CONTRACT.validate_verification_receipt(receipt)
    body = receipt["body"]
    assert body["verification_scope"] == "exact_presentation_pair"
    assert body["outcome"] == "PROVED"
    assert body["parent_receipt_ids"] == sorted(
        parent["receipt_id"] for parent in parents)
    assert [
        item["cost_class"] for item in body["predicate_plan"]
    ] == ["C0_contract_bytes", "C7_identity_equivalence"]
    assert body["solver_invoked"] is False
    assert body["search_authority"] is False
    assert body["writer_authority"] is False

    kernel_reference = body["execution_trace"][1][
        "evidence_artifacts"][0]
    kernel = CI.loads_exact_json(
        execution.artifact_bytes(
            kernel_reference["artifact_id"]).decode("utf-8"))
    assert kernel["outcome"] == "EQUIVALENT"
    assert kernel["proof_kind"] == (
        "EXACT_MATRIX_GAUGE_WITNESS_ORBIT_MATCH")
    assert kernel["evidence"]["proved_parent_receipt_mode"] is True
    assert kernel["evidence"][
        "repeated_object_verification_skipped"] is True
    assert kernel["evidence"][
        "scientific_process_runtime_attested"] is True
    assert kernel["evidence"]["global_quotient_claimed"] is False

    classification = json.load(open(classification_fixture, encoding="utf-8"))
    twisted = next(
        row["representative_spec"] for row in classification["classes"]
        if "nontrivial" in row["class_id"])
    twisted_raw = json.dumps(
        twisted, sort_keys=True, separators=(",", ":")).encode("utf-8")
    distinct_resolved, distinct_parents = _family(raw_a, twisted_raw)
    distinct_execution = EXECUTOR.execute_exact_matrix_presentation_pair(
        distinct_resolved,
        "a4-matrix-presentation-a",
        "a4-matrix-presentation-b",
        "fusion_category")
    exercise_evidence_assembly(distinct_execution, distinct_resolved)
    distinct_receipt = distinct_execution.receipt
    CONTRACT.validate_verification_receipt(distinct_receipt)
    distinct_body = distinct_receipt["body"]
    assert distinct_body["outcome"] == "DISPROVED"
    assert distinct_body["parent_receipt_ids"] == sorted(
        parent["receipt_id"] for parent in distinct_parents)
    distinct_kernel_reference = distinct_body["execution_trace"][1][
        "evidence_artifacts"][0]
    distinct_kernel = CI.loads_exact_json(
        distinct_execution.artifact_bytes(
            distinct_kernel_reference["artifact_id"]).decode("utf-8"))
    assert distinct_kernel["outcome"] == "DISTINCT"
    assert distinct_kernel["proof_kind"] == (
        "EXACT_ALL_ISOMORPHISM_UNIT_IDEAL_ORBIT_EXCLUSION")
    assert distinct_kernel["evidence"][
        "based_ring_isomorphism_search_exhausted"] is True
    assert len(distinct_kernel["evidence"][
        "unit_ideal_certificates"]) == 2
    assert distinct_kernel["evidence"][
        "repeated_object_verification_skipped"] is True
    assert distinct_kernel["evidence"]["global_quotient_claimed"] is False

    relative_execution = EXECUTOR.execute_exact_matrix_presentation_pair(
        distinct_resolved,
        "a4-matrix-presentation-a",
        "a4-matrix-presentation-b",
        "fusion_category",
        coefficient_home_experiment=(
            EXECUTOR.RELATIVE_COEFFICIENT_HOME_EXPERIMENT))
    exercise_evidence_assembly(relative_execution, distinct_resolved)
    relative_receipt = relative_execution.receipt
    CONTRACT.validate_verification_receipt(relative_receipt)
    relative_body = relative_receipt["body"]
    assert relative_body["outcome"] == distinct_body["outcome"]
    relative_kernel_reference = relative_body["execution_trace"][1][
        "evidence_artifacts"][0]
    relative_kernel = CI.loads_exact_json(
        relative_execution.artifact_bytes(
            relative_kernel_reference["artifact_id"]).decode("utf-8"))
    assert relative_kernel["outcome"] == distinct_kernel["outcome"]
    assert relative_kernel["proof_kind"] == distinct_kernel["proof_kind"]
    assert relative_kernel["evidence"][
        "nondefault_coefficient_home_experiment"] is True
    assert relative_kernel["evidence"][
        "coefficient_home_construction_requested"] == (
            EXECUTOR.RELATIVE_COEFFICIENT_HOME_EXPERIMENT)
    assert relative_kernel["evidence"][
        "coefficient_home_construction_observed"] == (
            EXECUTOR.RELATIVE_COEFFICIENT_HOME_EXPERIMENT)
    assert relative_kernel["evidence"][
        "default_coefficient_home_route_changed"] is False

    relative_pair = EXECUTOR.PAIR_CONTRACT.build_exact_presentation_pair(
        distinct_resolved,
        "a4-matrix-presentation-a",
        "a4-matrix-presentation-b",
        "fusion_category")
    relative_ordered_ids = [
        row["subject"]["artifact_id"]
        for row in relative_pair["body"]["members"]]
    relative_candidate_raw = distinct_resolved.subject_bytes(
        relative_ordered_ids[0])
    relative_reference_raw = distinct_resolved.subject_bytes(
        relative_ordered_ids[1])
    EXECUTOR._validate_kernel(
        relative_kernel, relative_pair,
        relative_candidate_raw, relative_reference_raw)
    rejects(
        lambda: EXECUTOR._validate_kernel(
            relative_kernel, relative_pair,
            relative_candidate_raw, relative_reference_raw,
            coefficient_home_experiment=None),
        "an experimental kernel as a default-route result")
    partial_experiment = copy.deepcopy(relative_kernel)
    del partial_experiment["evidence"][
        "default_coefficient_home_route_changed"]
    rejects(
        lambda: EXECUTOR._validate_kernel(
            partial_experiment, relative_pair,
            relative_candidate_raw, relative_reference_raw,
            coefficient_home_experiment=(
                EXECUTOR.RELATIVE_COEFFICIENT_HOME_EXPERIMENT)),
        "partial coefficient-home experiment evidence")
    wrong_observation = copy.deepcopy(relative_kernel)
    wrong_observation["evidence"][
        "coefficient_home_construction_observed"] = "unknown-route"
    rejects(
        lambda: EXECUTOR._validate_kernel(
            wrong_observation, relative_pair,
            relative_candidate_raw, relative_reference_raw,
            coefficient_home_experiment=(
                EXECUTOR.RELATIVE_COEFFICIENT_HOME_EXPERIMENT)),
        "an unregistered observed coefficient-home route")
    rejects(
        lambda: EXECUTOR.execute_exact_matrix_presentation_pair(
            distinct_resolved,
            "a4-matrix-presentation-a",
            "a4-matrix-presentation-b",
            "fusion_category",
            coefficient_home_experiment="unknown-route"),
        "an unregistered coefficient-home experiment")

    for reference in (
            [body["subject"], body["runtime_contract"],
             body["implementation"]] +
            body["component_closure"] +
            body["execution_trace"][0]["evidence_artifacts"] +
            body["execution_trace"][1]["evidence_artifacts"]):
        raw = execution.artifact_bytes(reference["artifact_id"])
        assert CONTRACT.artifact_reference(
            reference["artifact_id"], reference["artifact_schema"], raw,
            media_type=reference["media_type"]) == reference

    rejects(lambda: pickle.dumps(execution), "a serializable execution")
    rejects(lambda: copy.copy(execution), "a copyable execution")

    fusion_resolved, _ = _family(raw_a, raw_b)
    rejects(
        lambda: EXECUTOR.execute_exact_matrix_presentation_pair(
            fusion_resolved,
            "a4-matrix-presentation-a",
            "a4-matrix-presentation-b",
            "braided_fusion_category"),
        "fusion-only parents as braided parents")

    print(
        "solver_verifier_matrix_equivalence_executor_test: exact frozen "
        "matrix parents, in-process runtime attestation, C0-to-C7 receipt, "
        "complete equivalent and all-isomorphism unit-ideal decisions, no "
        "repeated local validity, and no quotient/identity/writer authority "
        "passed")


if __name__ == "__main__":
    main()
