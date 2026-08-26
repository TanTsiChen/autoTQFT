#!/usr/bin/env python3
"""Focused controls for the ADR-0050 P0/P1/P2/P3 comparison boundary."""

import copy
import os
import pickle
import sys
import tempfile

import canonical_identity as CI
import solver_verifier_causal_product_current_view as PRODUCT
import solver_verifier_causal_product_lane_neutral_comparison as COMPARISON
import solver_verifier_category_v2_release_candidate as RELEASE
import solver_verifier_contract as CONTRACT
import solver_verifier_lane_neutral_factorized_siblings_a1_product_projection \
    as SOURCE_PROJECTION
import solver_verifier_proposal_adapters as ORIGIN


def rejects(action, label):
    try:
        action()
    except (AttributeError, KeyError, TypeError, ValueError):
        return
    raise AssertionError("lane-neutral product comparison accepted " + label)


def progress(phase, state):
    print(
        "LANE_NEUTRAL_PRODUCT_COMPARISON_TEST phase=%s state=%s "
        "authority=false" % (phase, state),
        file=sys.stderr, flush=True)


def _reference(name, schema):
    raw = CI.canonical_bytes({"schema": schema, "name": name})
    return CONTRACT.artifact_reference(name, schema, raw), raw


def _origin(raw_origin_id, solver_index, *, route="focused-route"):
    input_reference, input_raw = _reference(
        "focused-comparison-input", "focused-comparison-input@v1")
    producer_reference, producer_raw = _reference(
        "focused-comparison-producer", "focused-comparison-producer@v1")
    proposal_reference, proposal_raw = _reference(
        "focused-comparison-proposal",
        "complete-exact-nfr-presentation@v1")
    document = ORIGIN._origin_document(
        "category_coordinates", route, "source_blind_discovery",
        [input_reference], [producer_reference], raw_origin_id, solver_index,
        proposal_reference)
    raw = CI.canonical_bytes(document)
    reference = CONTRACT.artifact_reference(
        document["origin_id"], SOURCE_PROJECTION._ORIGIN_SCHEMA, raw)
    artifacts = {
        input_reference["artifact_id"]: input_raw,
        producer_reference["artifact_id"]: producer_raw,
        proposal_reference["artifact_id"]: proposal_raw,
        reference["artifact_id"]: raw,
    }
    return reference, artifacts


def _origin_info(origin_reference):
    membership, _raw = _reference(
        "focused-comparison-membership", RELEASE.MEMBERSHIP_SCHEMA)
    return {
        "assurance": {"body": {
            "origin_artifacts": [origin_reference],
            "source_lane": "category_coordinates",
            "membership_claim": membership,
        }},
        "source_member": {"body": {
            "source_member_key":
                "factorized-braided-sibling/focused-comparison",
        }},
    }


def _resolver_and_origin_contracts():
    progress("resolver-origin-contracts", "STARTED")
    rejects(
        lambda: COMPARISON._canonical_rows(
            [{"ordinal": 1}, {"ordinal": 1}],
            lambda row: row["ordinal"], "focused repeated rows"),
        "a repeated canonical row")
    artifact_raw = b"focused authenticated bytes"
    manual = PRODUCT.ResolvedCausalProductCurrentView(
        PRODUCT._empty_snapshot(), None, {}, {"focused-artifact": artifact_raw})
    assert manual.authenticated_artifact_closure is False
    assert manual.artifact_ids == ("focused-artifact",)
    assert manual.artifact_bytes("focused-artifact") == artifact_raw
    rejects(
        lambda: manual.artifact_bytes("absent"),
        "an absent resolver artifact")
    rejects(
        lambda: manual.artifact_bytes(1),
        "a non-text resolver artifact ID")
    rejects(
        lambda: setattr(manual, "_artifact_raw", {}),
        "mutable resolver state")
    rejects(lambda: pickle.dumps(manual), "a pickled resolver")
    rejects(
        lambda: COMPARISON.project_current_view(manual, {}),
        "a caller-constructed unresolved current view")

    with tempfile.TemporaryDirectory(
            prefix="autotqft-product-comparison-empty-") as root:
        reopened = PRODUCT.open_current_view(os.path.join(root, "product"))
        assert reopened.authenticated_artifact_closure is True
        assert reopened.head is None
        rejects(
            lambda: COMPARISON.project_current_view(reopened, {}),
            "an empty authenticated current view")

    reference_a, artifacts_a = _origin("raw-coordinate-a", 1)
    reference_b, artifacts_b = _origin("raw-coordinate-b", 999)
    semantic_a, raw_a = COMPARISON._origin_projection(
        _origin_info(reference_a), artifacts_a)
    semantic_b, raw_b = COMPARISON._origin_projection(
        _origin_info(reference_b), artifacts_b)
    assert semantic_a == semantic_b
    assert raw_a != raw_b
    assert raw_a[0]["raw_origin_id"] == "raw-coordinate-a"
    assert raw_b[0]["solver_index"] == 999

    reference_c, artifacts_c = _origin(
        "raw-coordinate-c", 1, route="different-semantic-route")
    semantic_c, _raw_c = COMPARISON._origin_projection(
        _origin_info(reference_c), artifacts_c)
    assert semantic_c != semantic_a
    progress("resolver-origin-contracts", "RETURNED")


def _real_contract():
    product_directory = os.environ.get(
        "AUTOTQFT_LANE_NEUTRAL_CAUSAL_PRODUCT_DIRECTORY")
    if product_directory is None:
        return "UNRUN"
    if not product_directory:
        raise AssertionError("real causal-product directory is empty")

    progress("real-product-projection", "STARTED")
    resolved = COMPARISON.project_product_directory(
        product_directory,
        progress_observer=lambda phase: progress(phase, "OBSERVED"))
    progress("real-product-projection", "RETURNED")
    document = resolved.document
    assert COMPARISON.validate_comparison(document) == document
    body = document["body"]
    scope, p0, p1, p2, p3 = (
        body[name] for name in ("scope", "p0", "p1", "p2", "p3"))
    assert scope["selected_r_member_count"] == 6
    assert sum(
        row["selection_kind"] == "a1_level"
        for row in scope["selected_r_members"]) == 4
    assert sum(
        row["selection_kind"] == "factorized_sibling"
        for row in scope["selected_r_members"]) == 2
    changed_scope_resolution = copy.deepcopy(scope)
    changed_scope_resolution["selected_r_members"][0][
        "membership_claim"]["artifact_id"] += "-changed-resolution"
    assert COMPARISON._scope_identity_body(changed_scope_resolution) == \
        COMPARISON._scope_identity_body(scope)
    assert (
        p0["record_count"], p0["fusion_category_count"],
        p0["braided_category_count"]) == (9, 4, 5)
    assert (
        p1["membership_count"], p1["logical_presentation_count"],
        p1["physical_presentation_count"]) == (11, 11, 11)
    assert p1["current_scope_closure"]["derived_f_parent_count"] == 5
    assert p1["presentation_membership_closure_complete"] is True
    assert p1["edge_accounting_complete"] is False
    assert p2["evidence_obligation_count"] == 12
    assert p2["raw_origin_occurrence_count"] >= \
        p2["semantic_origin_obligation_count"] > 0
    assert p2["projected_membership_evidence_obligations_satisfied"] is True
    assert p2["edge_evidence_adequacy_established"] is False
    assert p3["evidence_occurrence_count"] == 12
    assert p3["transaction_receipt_count"] == 0
    assert p3["complete_transaction_receipt_accounting"] is False
    assert body["category_algebra_recomputed"] is False
    assert body["equivalence_recomputed"] is False
    assert all(body[field] is False for field in
               COMPARISON._FALSE_AUTHORITY_FIELDS)

    comparison_raw = resolved.artifact_bytes(document["comparison_id"])
    assert comparison_raw == CI.canonical_bytes(document)
    rejects(
        lambda: resolved.artifact_bytes("absent-comparison-artifact"),
        "an absent comparison artifact")
    rejects(
        lambda: setattr(resolved, "_document_raw", b"{}"),
        "mutable comparison state")
    rejects(lambda: pickle.dumps(resolved), "a pickled comparison")

    changed = copy.deepcopy(document)
    changed["body"]["p0"]["record_count"] = 8
    rejects(
        lambda: COMPARISON.validate_comparison(changed),
        "a P0 body under its old root")

    changed = copy.deepcopy(document)
    changed["body"]["current_scope_authority"] = True
    rejects(
        lambda: COMPARISON.validate_comparison(changed),
        "current-scope authority")

    rejects(
        lambda: COMPARISON.validate_comparison_with_artifacts(
            document, {document["comparison_id"]: comparison_raw}),
        "an incomplete direct dependency closure")
    return "PASS"


def main():
    _resolver_and_origin_contracts()
    real = _real_contract()
    print(
        "solver_verifier_causal_product_lane_neutral_comparison_test=PASS "
        "semantic_scope=true p0_p1_p2_p3=true raw_origin_boundary=true "
        "real=%s authority=false" % real)


if __name__ == "__main__":
    main()
