"""Real object-receipt to frozen-family to C7 integration control."""

import copy
import os

from autotqft.evidence import exact_json as CI
from autotqft.verification import receipt as RECEIPT
from autotqft.evidence import reference as REFERENCE
import solver_verifier_equivalence_executor as EQUIVALENCE
import solver_verifier_solution_domain as DOMAIN
from autotqft.verification import closed_object as OBJECT


HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    if not (os.environ.get("JULIA_BIN") and os.environ.get(
            "JULIA_VERIFY_PROJECT")):
        print(
            "solver_verifier_receipt_chain_test: runtime unavailable; "
            "no scientific verdict")
        return
    fixture = os.path.join(
        HERE, "fixtures", "scalar_refinement_z3_parent.spec.json")
    original = CI.loads_exact_json(open(fixture, encoding="utf-8").read())
    first = copy.deepcopy(original)
    second = copy.deepcopy(original)
    first["cat"] = "receipt-chain-z3-a"
    second["cat"] = "receipt-chain-z3-b"
    raw_a = CI.canonical_bytes(first)
    raw_b = CI.canonical_bytes(second)
    subject_a = REFERENCE.build(
        "receipt-chain-z3-a", "complete-exact-nfr-presentation@v1", raw_a)
    subject_b = REFERENCE.build(
        "receipt-chain-z3-b", "complete-exact-nfr-presentation@v1", raw_b)

    object_a = OBJECT.execute_closed_presentation(
        subject_a, raw_a, "braided_fusion_category")
    object_b = OBJECT.execute_closed_presentation(
        subject_b, raw_b, "braided_fusion_category")
    receipt_a = object_a.receipt
    receipt_b = object_b.receipt
    assert receipt_a["body"]["outcome"] == "PROVED"
    assert receipt_b["body"]["outcome"] == "PROVED"

    family = DOMAIN.build_frozen_parent_family(
        "braided-fusion-category-validity@v1", [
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
    resolved = DOMAIN.resolve_frozen_parent_family(
        family,
        subject_bytes_by_id={
            subject_a["artifact_id"]: raw_a,
            subject_b["artifact_id"]: raw_b,
        },
        receipt_bytes_by_id={
            receipt_a["receipt_id"]:
                object_a.artifact_bytes(receipt_a["receipt_id"]),
            receipt_b["receipt_id"]:
                object_b.artifact_bytes(receipt_b["receipt_id"]),
        })
    pair_execution = EQUIVALENCE.execute_exact_presentation_pair(
        resolved, subject_b["artifact_id"], subject_a["artifact_id"],
        "braided_fusion_category")
    pair_receipt = pair_execution.receipt
    RECEIPT.validate_scoped(pair_receipt)
    body = pair_receipt["body"]
    assert body["outcome"] == "PROVED"
    assert body["verification_scope"] == "exact_presentation_pair"
    assert body["parent_receipt_ids"] == sorted([
        receipt_a["receipt_id"], receipt_b["receipt_id"]])
    assert [row["cost_class"] for row in body["predicate_plan"]] == [
        "C0_contract_bytes", "C7_identity_equivalence"]
    kernel_reference = body["execution_trace"][-1][
        "evidence_artifacts"][0]
    kernel = CI.loads_exact_json(
        pair_execution.artifact_bytes(
            kernel_reference["artifact_id"]).decode("utf-8"))
    assert kernel["outcome"] == "EQUIVALENT"
    assert kernel["evidence"][
        "closed_object_proposition_consumed_from_parent_receipts"] == (
            "braided-fusion-category-validity@v1")
    assert kernel["evidence"][
        "repeated_object_verification_skipped"] is True
    assert kernel["evidence"]["global_quotient_claimed"] is False
    print(
        "solver_verifier_receipt_chain_test: two real typed Z3 object "
        "receipts, exact frozen-family resolution, and parent-consuming "
        "C0/C7 equivalence receipt passed")


if __name__ == "__main__":
    main()
