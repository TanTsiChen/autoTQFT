"""Exact genuine-multiplicity control for the typed object executor."""

import os

import canonical_identity as CI
import solver_verifier_contract as CONTRACT
from autotqft.verification import closed_object as EXECUTOR


HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    certificate_path = os.path.join(
        HERE, "fixtures", "a4_neargroup_classification_certificate.json")
    certificate = CI.loads_exact_json(
        open(certificate_path, encoding="utf-8").read())
    presentation = certificate["classes"][0]["representative_spec"]
    raw = CI.canonical_bytes(presentation)
    subject = CONTRACT.artifact_reference(
        "typed-closed-object-a4-matrix-control",
        "complete-exact-nf-presentation@v1", raw)

    if not (os.environ.get("JULIA_BIN") and os.environ.get(
            "JULIA_VERIFY_PROJECT")):
        print(
            "solver_verifier_object_matrix_test: runtime unavailable; "
            "no scientific verdict")
        return
    execution = EXECUTOR.execute_closed_presentation(
        subject, raw, "fusion_category")
    receipt = execution.receipt
    CONTRACT.validate_verification_receipt(receipt)
    body = receipt["body"]
    assert body["outcome"] == "PROVED"
    assert body["verification_scope"] == "one_closed_presentation"
    assert body["verification_route_profile"] == (
        "exact-matrix-closed-object@v1")
    assert [row["cost_class"] for row in body["predicate_plan"]] == [
        "C0_contract_bytes", "C4_global_coherence"]
    kernel_reference = body["execution_trace"][-1][
        "evidence_artifacts"][0]
    kernel = CI.loads_exact_json(
        execution.artifact_bytes(
            kernel_reference["artifact_id"]).decode("utf-8"))
    assert kernel["indexing"] == "multiplicity@v2"
    assert kernel["fusion"]["outcome"] == "PROVED"
    assert kernel["solver_invoked"] is False
    assert kernel["equivalence_computed"] is False
    print(
        "solver_verifier_object_matrix_test: exact A4 N=2 matrix "
        "fusion-object receipt and no solver/set/equivalence authority passed")


if __name__ == "__main__":
    main()
