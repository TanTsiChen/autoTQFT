"""Real object-receipt to frozen-family to C7 integration control."""

import copy
import os

from autotqft.evidence import exact_json as CI
from autotqft.verification import receipt as RECEIPT
from autotqft.evidence import reference as REFERENCE
from autotqft.identity import presentation_pair as EQUIVALENCE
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

    resolved = RECEIPT.SuppliedParents(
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
    pair_execution = EQUIVALENCE.execute_exact_presentation_pair(
        resolved, subject_b["artifact_id"], subject_a["artifact_id"],
        "braided_fusion_category")
    record, artifacts = pair_execution
    pair = EQUIVALENCE.loads_exact_presentation_pair(artifacts[record["pair"]["artifact_id"]])
    assert pair["body"]["categorical_profile"] == "braided_fusion_category"
    assert sorted(row["parent_receipt_id"] for row in pair["body"]["members"]) == sorted([
        receipt_a["receipt_id"], receipt_b["receipt_id"]])
    kernel = CI.loads_canonical_document(artifacts[record["kernel"]["artifact_id"]])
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
        "complete C7 evidence passed")


if __name__ == "__main__":
    main()
