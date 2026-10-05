"""Read complete category products, independently of their research consumers.

The original receipt selects a proof. An unrelated old RESULT cannot override
it, and a damaged receipt cannot fall back to a different archive. Needed
compact archives keep their original reader, loaded only for that format.
These call-local views add no stored protocol, verifier or proof authority.
"""

import os
from pathlib import Path

from autotqft.evidence import construction as CONSTRUCTION
from autotqft.verification import closed_object as CLOSED, receipt as RECEIPT


def marker(root):
    """Select a recorded format, not its validity; malformed markers still count."""
    for name in ("RECEIPT.json", "RESULT.json"):
        if os.path.lexists(Path(root) / name):
            return name
    return None


def read(root, *, include_construction=True):
    """Check one original complete NF/NFR product without executing its producer.

    The returned bytes and references belong to this checked read, not a cache.
    Optional construction claims have their own binding; callers needing only
    the proof may omit them. Old summaries never supply a missing proof closure.
    """
    selected = marker(root)
    if selected == "RESULT.json":
        from autotqft.evidence.finite_symmetry import inspect_retained_result
        original = inspect_retained_result(root)
        # Historical packaging ends here. Current consumers receive the same
        # mathematical information, not the old construction document nesting.
        inspected = {key: original[key] for key in (
            "result", "result_reference", "complete_presentation_reference",
            "complete_spec_raw", "construction_artifacts", "artifact_bytes", "proof_inputs")}
        inspected.update(execution=None, provenance={
            "candidate_raw": original["source_candidate_raw"],
            "parameter_raw": original["source_parameter_raw"], "mode": original["source_mode"]})
        if include_construction and "construction_data" in original:
            inspected["construction"] = original["construction_data"]["construction"]["body"]
        inspected["proposition_profile"] = {
            "complete-exact-nf-presentation@v1": "fusion-category-validity@v1",
            "complete-exact-nfr-presentation@v1": "braided-fusion-category-validity@v1",
        }[inspected["complete_presentation_reference"]["artifact_schema"]]
        return inspected
    if selected is None:
        raise ValueError("No retained category proof or original compact archive.")
    execution = CLOSED.reopen_closed_execution(root)
    receipt = execution.receipt
    body = receipt["body"]
    if (body["outcome"] != "PROVED" or body["proposition_profile"] not in {
            "fusion-category-validity@v1", "braided-fusion-category-validity@v1"}):
        raise ValueError("A category input requires a complete positive proof of N/F or N/F/R.")
    inspected = {
        "execution": execution, "proposition_profile": body["proposition_profile"],
        "result": receipt, "result_reference": RECEIPT.document_reference(receipt),
        "complete_presentation_reference": body["subject"],
        "complete_spec_raw": execution.artifact_bytes(body["subject"]["artifact_id"]),
        "construction_artifacts": {"availability": "not_recorded_by_complete_verification", "references": {}},
        "artifact_bytes": {ref["artifact_id"]: execution.artifact_bytes(ref["artifact_id"])
                           for ref in RECEIPT.artifact_references(receipt).values()},
    }
    inspected["artifact_bytes"][receipt["receipt_id"]] = execution.artifact_bytes(receipt["receipt_id"])
    recorded = CONSTRUCTION.read(root, execution) if include_construction else None
    if recorded is not None:
        information, reference, raw = recorded
        inspected["construction"] = information["information"]
        inspected["construction_artifacts"] = {"availability": "retained", "references": {"construction": reference}}
        inspected["artifact_bytes"][reference["artifact_id"]] = raw
    return inspected


def read_artifacts(root, references):
    """Read advertised original members in order, preserving duplicate requests."""
    if marker(root) == "RESULT.json":
        from autotqft.evidence.finite_symmetry import read_retained_artifacts
        return read_retained_artifacts(root, references)
    inspected = read(root)
    receipt = inspected["result"]
    known = RECEIPT.artifact_references(receipt)
    reference = inspected["result_reference"]
    known[reference["artifact_id"]] = reference
    for reference in inspected["construction_artifacts"]["references"].values():
        known[reference["artifact_id"]] = reference
    rows = []
    for reference in references:
        if known.get(reference["artifact_id"]) != reference:
            raise ValueError("Requested category member differs from the original proof closure.")
        rows.append(inspected["artifact_bytes"][reference["artifact_id"]])
    return rows
