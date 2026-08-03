"""Exact Vec(S3) empty-braiding C8 integration and tamper controls."""

import copy
import hashlib
import os
import pickle
import subprocess
import tempfile

import canonical_identity as CI
import solver_verifier_braiding_domain_accounting as ACCOUNTING
import solver_verifier_contract as CONTRACT
import solver_verifier_frozen_family as FAMILY
import solver_verifier_object_executor as OBJECT
import solver_verifier_scalar_braiding_coverage as COVERAGE


HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)


def rejects(action, label):
    try:
        action()
    except (TypeError, ValueError, RuntimeError):
        return
    raise AssertionError("scalar braiding empty C8 accepted " + label)


def _empty_inputs(parent_execution, parent_reference, coverage, witness_raw):
    parent_receipt = parent_execution.receipt
    parent_receipt_reference = CONTRACT.document_reference(parent_receipt)
    request = CONTRACT.build_solver_request(
        query_kind="propose_empty_domain_certificate",
        target_profile="braided-fusion-category-validity@v1",
        presentation_profile="complete-exact-nfr-presentation@v1",
        input_artifacts=[parent_reference, parent_receipt_reference],
        exact_coordinate_domain=parent_reference,
        solver_route_profile="exact-scalar-hexagon-emptiness@v1",
        equivalence_profile="joint-fr-equivalence@v1",
        source_mode="synthetic_regression")
    logical_name = coverage["witness"]["file"]
    candidate = COVERAGE.build_scalar_braiding_empty_candidate(
        request, parent_reference, parent_receipt, coverage,
        {logical_name: witness_raw})
    bundle = CONTRACT.build_solver_proposal_bundle(
        request=request,
        execution_outcome="COMPLETED",
        proposals=[],
        certificate_candidates=[{
            "certificate_kind": "empty_locus",
            "artifact": COVERAGE.candidate_reference(candidate),
            "scientific_authority": False,
        }],
        resume_frontiers=[],
        raw_engine_candidates_seen=0,
        complete_presentations_materialized=0,
        all_raw_candidate_dispositions_accounted=True)
    return request, candidate, bundle, logical_name


def main():
    julia = os.environ.get("JULIA_BIN", "").strip()
    project = os.environ.get("JULIA_VERIFY_PROJECT", "").strip()
    if not (julia and project):
        print(
            "solver_verifier_scalar_braiding_empty_test: runtime "
            "unavailable; no scientific verdict")
        return
    with tempfile.TemporaryDirectory(
            prefix="autotqft-vec-s3-empty-r-") as temporary:
        subprocess.run(
            [
                julia,
                "--startup-file=no",
                "--history-file=no",
                "--project=" + project,
                os.path.join(
                    HERE, "jl", "scientific_scalar_braiding_empty_fixture.jl"),
                temporary,
            ],
            cwd=REPO,
            check=True,
            stdout=subprocess.DEVNULL)
        parent_raw = open(os.path.join(
            temporary, "vec-s3-parent.spec.json"), "rb").read()
        coverage_raw = open(os.path.join(
            temporary, "vec-s3-hexagon-empty-coverage.json"), "rb").read()
        witness_raw = open(os.path.join(
            temporary, "vec-s3-hexagon-empty-witness.json"), "rb").read()

    parent_document = CI.loads_exact_json(parent_raw.decode("utf-8"))
    coverage = CI.loads_exact_json(coverage_raw.decode("utf-8"))
    assert CI.canonical_bytes(parent_document) == parent_raw
    parent_reference = CONTRACT.artifact_reference(
        "scalar-braiding-empty-vec-s3-f-parent",
        "complete-exact-nf-presentation@v1", parent_raw)
    parent_execution = OBJECT.execute_closed_presentation(
        parent_reference, parent_raw, "fusion_category")
    parent_receipt = parent_execution.receipt
    assert parent_receipt["body"]["outcome"] == "PROVED"
    assert coverage["dim"] == -1
    assert coverage["vdim"] == 0
    assert coverage["extracted"] == 0
    assert coverage["witness"]["kind"] in {"empty", "vdim"}

    request, candidate, bundle, logical_name = _empty_inputs(
        parent_execution, parent_reference, coverage, witness_raw)
    assert candidate["body"]["proposal_bindings"] == []
    assert candidate["body"]["coverage_route"] == (
        "replayed_hexagon_empty_witness")
    execution = COVERAGE.execute_scalar_braiding_empty_locus(
        request, bundle, parent_execution, candidate,
        witness_bytes_by_logical_name={logical_name: witness_raw})
    receipt = execution.receipt
    CONTRACT.validate_verification_receipt(receipt)
    body = receipt["body"]
    assert body["outcome"] == "PROVED"
    assert body["verification_scope"] == "declared_empty_locus"
    assert body["parent_receipt_ids"] == [parent_receipt["receipt_id"]]
    assert [row["cost_class"] for row in body["predicate_plan"]] == [
        "C0_contract_bytes", "C8_set_claims"]
    kernel_ids = [
        artifact_id for artifact_id in execution.artifact_ids
        if artifact_id.startswith(
            "scalar-braiding-coverage-kernel-sha256-")]
    assert len(kernel_ids) == 1
    kernel = CI.loads_exact_json(
        execution.artifact_bytes(kernel_ids[0]).decode("utf-8"))
    assert kernel["coverage_route"] == "replayed_hexagon_empty_witness"
    assert kernel["solution_family_coverage_replayed"] is True
    assert kernel["fusion_validity_recomputed"] is False
    assert kernel["braided_child_validity_recomputed"] is False
    assert kernel["exact_equivalence_computed"] is False
    assert kernel["global_quotient_computed"] is False

    parent_receipt_raw = parent_execution.artifact_bytes(
        parent_receipt["receipt_id"])
    fusion_family = FAMILY.build_frozen_parent_family(
        "fusion-category-validity@v1", [{
            "subject_reference": parent_reference,
            "subject_bytes": parent_raw,
            "receipt": parent_receipt,
        }])
    resolved_fusion_family = FAMILY.resolve_frozen_parent_family(
        fusion_family,
        subject_bytes_by_id={parent_reference["artifact_id"]: parent_raw},
        receipt_bytes_by_id={
            parent_receipt["receipt_id"]: parent_receipt_raw})
    accounting_input = ACCOUNTING.build_braiding_domain_accounting_input(
        resolved_fusion_family, [], [execution])
    accounting_execution = ACCOUNTING.execute_braiding_domain_accounting(
        accounting_input, resolved_fusion_family, [], [execution])
    accounting_receipt = accounting_execution.receipt
    CONTRACT.validate_verification_receipt(accounting_receipt)
    assert accounting_receipt["body"]["outcome"] == "PROVED"
    assert accounting_receipt["body"]["verification_scope"] == (
        "family_materialization_accounting")
    assert accounting_input["body"]["terminal_domains"][0][
        "terminal_kind"] == "empty_locus"
    assert accounting_input["body"]["positive_braided_family"] is None
    assert accounting_input["body"]["global_joint_quotient_receipt"] is None
    rejects(
        lambda: ACCOUNTING.build_braiding_domain_accounting_input(
            resolved_fusion_family, [], [execution, execution]),
        "two terminal empty-locus receipts for one F parent")

    tampered_witness = CI.loads_exact_json(witness_raw.decode("utf-8"))
    tampered_witness["claim"]["vdim"] = 1
    tampered_raw = CI.canonical_bytes(tampered_witness)
    tampered_coverage = copy.deepcopy(coverage)
    tampered_coverage["witness"]["sha256"] = hashlib.sha256(
        tampered_raw).hexdigest()
    bad_request, bad_candidate, bad_bundle, bad_name = _empty_inputs(
        parent_execution, parent_reference, tampered_coverage, tampered_raw)
    bad_execution = COVERAGE.execute_scalar_braiding_empty_locus(
        bad_request, bad_bundle, parent_execution, bad_candidate,
        witness_bytes_by_logical_name={bad_name: tampered_raw})
    assert bad_execution.receipt["body"]["outcome"] == "UNRESOLVED"

    rejects(lambda: pickle.dumps(execution), "a serializable execution")
    rejects(
        lambda: pickle.dumps(accounting_execution),
        "a serializable accounting execution")
    rejects(
        lambda: COVERAGE.build_scalar_braiding_coverage_candidate(
            request, parent_reference, parent_receipt, [], coverage,
            {logical_name: witness_raw}),
        "an empty locus through the positive-family builder")
    rejects(
        lambda: COVERAGE.execute_scalar_braiding_empty_locus(
            request, bundle, parent_execution, candidate,
            witness_bytes_by_logical_name={}),
        "missing exact witness bytes")
    print(
        "solver_verifier_scalar_braiding_empty_test: proved Vec(S3) has no "
        "scalar R child by fresh complete-hexagon replay, rejected a tampered "
        "claim, retained only the F-parent dependency, and invoked no child, "
        "quotient, identity, or writer authority; receipt-only terminal-domain "
        "accounting also closed")


if __name__ == "__main__":
    main()
