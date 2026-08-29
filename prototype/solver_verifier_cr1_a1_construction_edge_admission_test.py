#!/usr/bin/env python3
"""Focused controls for evidence-backed four-edge A1 proposal admission."""

import copy
import pickle
import sys

import atlas_claim_state as STATE
import canonical_identity as CI
import solver_verifier_cr1_a1_construction_edge_admission as ADMISSION
import solver_verifier_cr1_a1_construction_edge_claim as EDGE
import solver_verifier_cr1_a1_construction_edge_replay_join as JOIN
import solver_verifier_cr1_a1_construction_edge_replay_join_test as JOIN_TEST


def rejects(action, label, contains=None):
    try:
        action()
    except (AttributeError, KeyError, TypeError, ValueError) as exc:
        if contains is not None:
            assert contains in str(exc), (label, exc)
        return
    raise AssertionError("A1 construction-edge admission accepted " + label)


def progress(phase, state):
    print(
        "A1_CONSTRUCTION_EDGE_ADMISSION_TEST phase=%s state=%s "
        "authority=false" % (phase, state), file=sys.stderr, flush=True)


def _join_execution():
    progress("edge-fixtures", "STARTED")
    fixtures, presentation_raws = JOIN_TEST._fixtures()
    edges = JOIN_TEST._edges(fixtures, presentation_raws)
    progress("edge-fixtures", "RETURNED")
    progress("independent-a1-closure", "STARTED")
    closure = JOIN_TEST._closure()
    progress("independent-a1-closure", "RETURNED")
    progress("four-edge-evidence-join", "STARTED")
    joined = JOIN.join_four_a1_construction_edges(
        [edges[level] for level in sorted(edges)], closure)
    progress("four-edge-evidence-join", "RETURNED")
    return joined


def main():
    joined = _join_execution()

    observer_events = []

    def broken_progress(phase, state):
        progress(phase, state)
        observer_events.append((phase, state))
        raise RuntimeError("operational observer failure")

    progress("proposal-admission", "STARTED")
    execution = ADMISSION.build_a1_construction_edge_admission(
        joined, progress_observer=broken_progress)
    assert observer_events
    progress("proposal-admission-reopen", "STARTED")
    opened = ADMISSION.reopen_admission_execution(execution)
    progress("proposal-admission-reopen", "RETURNED")
    result = opened["result"]
    body = result["body"]
    assert ADMISSION.result_reference(result)["artifact_id"] == result[
        "admission_id"]
    assert body["levels"] == [1, 2, 3, 4]
    assert body["member_count"] == 4
    assert body["admission_receipt_count"] == 4
    assert body["proposal_validation_suite_role_cover_complete"] is True
    assert body["proposal_admission_receipts_established"] is True
    assert body["proposal_closed_admission_manifest_established"] is True
    assert body[
        "proposal_baseline_valid_active_state_fold_established"] is True
    assert all(body[field] is False for field in ADMISSION._FALSE_FIELDS)
    assert len(opened["views"]) == 4
    assert len(opened["admission_receipts"]) == 4

    suite_body = opened["validation_suite"]["canonical_identity"]["payload"]
    assert [row["role"] for row in suite_body["component_bindings"]] == list(
        STATE.validation_suite_roles())
    assert suite_body["released_content_bound_components"] is False
    assert suite_body["product_authority"] is False

    manifest_body = opened["admission_manifest"]["canonical_identity"][
        "payload"]
    assert manifest_body["claim_count"] == 4
    assert manifest_body["dependency_edge_index"] == []
    assert manifest_body["product_authority"] is False

    state_body = opened["claim_state_fold"]["canonical_identity"]["payload"]
    assert len(state_body["claim_states"]) == 4
    assert all(
        row["effective_validity"] == "VALID" and
        row["lifecycle_state"] == "ACTIVE"
        for row in state_body["claim_states"])
    assert state_body["released_admission_established"] is False
    assert state_body["product_current_validity_established"] is False
    assert state_body["product_authority"] is False

    receipt_by_claim = {
        receipt["canonical_identity"]["payload"]["claim"]["id"]: receipt
        for receipt in opened["admission_receipts"]
    }
    progress("source-edge-reopen", "STARTED")
    _source_result, joined_edges, _source_closure = (
        JOIN.reopen_join_sources(joined))
    progress("source-edge-reopen", "RETURNED")
    for level, view, member in zip(
            body["levels"], opened["views"], body["members"]):
        package = view["package"]
        claim = view["claim"]
        claim_identity = claim["canonical_identity"]
        assert package["body"]["level"] == level
        assert package["body"]["scientific_edge_admission_established"] is False
        assert package["body"]["product_edge_adequacy_established"] is False
        assert member["proposal_edge_claim"]["id"] == claim["claim_id"]
        assert member["admission_receipt"]["id"] == receipt_by_claim[
            claim["claim_id"]]["receipt_id"]
        STATE.validate_admission_receipt(
            receipt_by_claim[claim["claim_id"]], opened["state_context"])
        # The composite context independently reopens every unchanged MC-4
        # claim; admission does not mint a replacement record.
        assert EDGE.reopen_resolved_atlas_claim(
            joined_edges[level - 1])["claim"] == claim
        assert claim_identity["payload"]["assurance_bundle"] == (
            receipt_by_claim[claim["claim_id"]]["canonical_identity"][
                "payload"]["assurance_bundle"])
    progress("proposal-admission", "RETURNED")

    progress("adversarial", "STARTED")
    rejects(
        lambda: ADMISSION.build_a1_construction_edge_admission(object()),
        "a caller-selected source", "exact evidence-join")
    rejects(
        lambda: ADMISSION.A1ConstructionEdgeAdmissionExecution(joined, {}),
        "a caller-constructed capability", "exact factory")
    rejects(lambda: setattr(execution, "_result_raw", b"{}"), "mutation")
    rejects(lambda: pickle.dumps(execution), "serialization")

    # A claim carrying another level's assurance is not a new admissible edge.
    first = opened["views"][0]["claim"]
    second = opened["views"][1]["claim"]
    changed_payload = copy.deepcopy(first["canonical_identity"]["payload"])
    changed_payload["assurance_bundle"] = copy.deepcopy(
        second["canonical_identity"]["payload"]["assurance_bundle"])
    forged_identity = CI.mint_identity(
        first["canonical_identity"]["domain"],
        first["canonical_identity"]["namespace"], changed_payload)
    forged = {
        "schema": first["schema"],
        "claim_id": forged_identity["id"],
        "canonical_identity": forged_identity,
    }
    rejects(
        lambda: STATE.mint_admission_receipt(
            forged, opened["validation_suite"],
            context=opened["state_context"]),
        "a cross-level assurance substitution")

    retained = execution._receipt_raws
    object.__setattr__(execution, "_receipt_raws", tuple(reversed(retained)))
    try:
        progress("reordered-receipt-replay", "STARTED")
        rejects(
            lambda: ADMISSION.validate_execution(execution),
            "reordered admission receipts", "changed after issuance")
        progress("reordered-receipt-replay", "RETURNED")
    finally:
        object.__setattr__(execution, "_receipt_raws", retained)

    original = JOIN.validate_execution
    entered = []

    def replaced(_execution):
        entered.append(True)
        raise AssertionError("replaced join validator entered")

    JOIN.validate_execution = replaced
    try:
        rejects(
            lambda: ADMISSION.validate_execution(execution),
            "a replaced join validator", "route changed")
        assert entered == []
    finally:
        JOIN.validate_execution = original

    with open(ADMISSION.__file__, encoding="utf-8") as handle:
        source = handle.read()
    for forbidden in (
            "import atlas_edge_catalog", "import current_view",
            "import writer", "import product"):
        assert forbidden not in source
    progress("adversarial", "RETURNED")

    print(
        "solver_verifier_cr1_a1_construction_edge_admission_test: PASS; "
        "the exact four joined proposal claims enter the existing MC-4 "
        "proposal admission suite/receipt/manifest/state path without claim "
        "replacement; cross-level assurance, forged capability, route "
        "replacement, mutation, receipt reordering, and serialization fail "
        "closed; catalog/P2/release/writer/product authorities remain false")


if __name__ == "__main__":
    main()
