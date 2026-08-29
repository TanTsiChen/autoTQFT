#!/usr/bin/env python3
"""Focused controls for the exact four-edge A1 proposal catalog closure."""

import pickle
import sys
import time

import atlas_claim_bundle as BUNDLES
import atlas_edge_catalog as ATLAS_CATALOG
import canonical_identity as CI
import solver_verifier_cr1_a1_construction_edge_admission as ADMISSION
import solver_verifier_cr1_a1_construction_edge_admission_test as \
    ADMISSION_TEST
import solver_verifier_cr1_a1_construction_edge_catalog as EDGE_CATALOG


_STARTED_NS = time.monotonic_ns()


def rejects(action, label, contains=None):
    try:
        action()
    except (AttributeError, KeyError, TypeError, ValueError) as exc:
        if contains is not None:
            assert contains in str(exc), (label, exc)
        return
    raise AssertionError("A1 construction-edge catalog accepted " + label)


def progress(phase, state):
    print(
        "A1_CONSTRUCTION_EDGE_CATALOG_TEST phase=%s state=%s "
        "elapsed_ns=%d authority=false" % (
            phase, state, time.monotonic_ns() - _STARTED_NS),
        file=sys.stderr, flush=True)


def _source_join_fixture():
    progress("source-join-fixture", "STARTED")
    joined = ADMISSION_TEST._join_execution()
    progress("source-join-fixture", "RETURNED")
    return joined


def main():
    shared = {"nfc": "catalog retention", "values": [1, True, None]}
    representative = {
        "left": [shared, {"nested": shared}],
        "right": {"shared": shared},
    }
    assert EDGE_CATALOG._retention_bytes(representative) == \
        CI.canonical_bytes(representative)

    joined = _source_join_fixture()

    progress("proposal-admission-fixture", "STARTED")
    admission = ADMISSION.build_a1_construction_edge_admission(
        joined, progress_observer=progress)
    progress("proposal-admission-fixture", "RETURNED")

    observer_events = []

    def broken_progress(phase, state):
        progress(phase, state)
        observer_events.append((phase, state))
        raise RuntimeError("operational observer failure")

    progress("selected-edge-catalog", "STARTED")
    execution = EDGE_CATALOG.build_a1_construction_edge_catalog(
        admission, progress_observer=broken_progress)
    assert observer_events[0] == (
        "source-proposal-admission-replay", "STARTED")
    for phase in (
            "edge-catalog-revision-mint",
            "edge-catalog-revision-set-validation",
            "catalog-member-projection",
            *("catalog-member-projection-level-%d" % level
              for level in EDGE_CATALOG._LEVELS),
            "catalog-result-content-id",
            "catalog-result-validation"):
        assert (phase, "STARTED") in observer_events
        assert (phase, "RETURNED") in observer_events
        assert observer_events.index((phase, "STARTED")) < \
            observer_events.index((phase, "RETURNED"))
    expected_seal_events = [
        ("catalog-result-canonicalization", "STARTED"),
        ("catalog-result-canonicalization", "RETURNED"),
    ]
    for key in EDGE_CATALOG._RETAINED_KEYS:
        phase = "retained-canonicalization:" + key
        expected_seal_events += [(phase, "STARTED"), (phase, "RETURNED")]
    assert observer_events[-len(expected_seal_events):] == \
        expected_seal_events
    progress("selected-edge-catalog", "RETURNED")

    progress("selected-edge-catalog-reopen", "STARTED")
    opened = EDGE_CATALOG.reopen_catalog_execution(
        execution, progress_observer=progress)
    progress("selected-edge-catalog-reopen", "RETURNED")
    result = opened["result"]
    body = result["body"]
    reference_events = []
    reference = EDGE_CATALOG.result_reference(
        result,
        progress_observer=lambda phase, state: reference_events.append(
            (phase, state)))
    assert reference["artifact_id"] == result["catalog_id"]
    assert reference_events == [
        ("catalog-result-exact-copy", "STARTED"),
        ("catalog-result-exact-copy", "RETURNED"),
        ("catalog-result-structure-validation", "STARTED"),
        ("catalog-result-content-id-validation", "STARTED"),
        ("catalog-result-content-id-validation", "RETURNED"),
        ("catalog-result-structure-validation", "RETURNED"),
        ("catalog-result-reference-canonicalization", "STARTED"),
        ("catalog-result-reference-canonicalization", "RETURNED"),
    ]
    assert body["levels"] == [1, 2, 3, 4]
    assert body["member_count"] == 4
    assert body["catalog_current_edge_count"] == 4
    assert all(body[field] is True for field in EDGE_CATALOG._TRUE_FIELDS)
    assert all(body[field] is False for field in EDGE_CATALOG._FALSE_FIELDS)

    source_body = opened["source_admission"]["result"]["body"]
    assert source_body["proposal_edge_replaced"] is False
    assert source_body["selected_edge_catalog_scope_established"] is False
    assert source_body["product_edge_adequacy_established"] is False

    scope_body = opened["edge_catalog_scope"]["canonical_identity"][
        "payload"]
    assert scope_body["expected_edge_claim_key_count"] == 4
    assert scope_body["optional_edge_claim_keys"] == []
    assert scope_body["support_claim_keys"] == []
    assert scope_body["scope_semantics"] == (
        "closed_selected_run_not_universal_relation_completeness")
    assert scope_body["product_authority"] is False

    progress("claim-bundle-reopen", "STARTED")
    roots, logical = BUNDLES.validated_physical_documents(
        opened["claim_bundle"])
    progress("claim-bundle-reopen", "RETURNED")
    assert len(roots) == 4
    assert len(logical) == 4
    assert {row["claim_id"] for row in roots} == {
        row["claim_id"] for row in logical}

    expected_body = opened["expected_run_receipt"]["canonical_identity"][
        "payload"]
    assert expected_body["matched_root_count"] == 4
    assert expected_body["matched_logical_count"] == 4
    assert expected_body["comparison_outcome"] == (
        "EXACT_ROOT_AND_LOGICAL_CLOSURE_MATCH")
    assert expected_body["product_authority"] is False

    availability_body = opened["availability_fold"]["canonical_identity"][
        "payload"]
    assert availability_body["availability_outcome"] == "AVAILABLE"
    assert len(availability_body["claim_availability"]) == 4
    assert all(
        row["availability_state"] == "AVAILABLE"
        for row in availability_body["claim_availability"])
    assert availability_body[
        "product_current_availability_established"] is False
    assert availability_body["product_authority"] is False

    policy_body = opened["policy_fold"]["canonical_identity"]["payload"]
    assert policy_body["policy_coverage_outcome"] == "COVERED"
    assert len(policy_body["current_claims"]) == 4
    assert len(policy_body["claim_key_coverage"]) == 4
    assert all(
        row["status"] == "SATISFIED"
        for row in policy_body["claim_key_coverage"])
    assert policy_body["product_current_policy_coverage_established"] is False
    assert policy_body["product_authority"] is False

    conflict_body = opened["conflict_report"]["canonical_identity"]["payload"]
    assert conflict_body["conflict_outcome"] == "CONFLICT_FREE"
    assert conflict_body["conflicting_key_count"] == 0
    assert conflict_body["current_claim_count"] == 4
    assert len(conflict_body["claim_key_groups"]) == 4
    assert conflict_body[
        "product_current_conflict_status_established"] is False
    assert conflict_body["product_authority"] is False

    revision = opened["edge_catalog_revision"]
    progress("generic-edge-catalog-revision-replay", "STARTED")
    ATLAS_CATALOG.validate_edge_catalog_revision(
        revision, opened["catalog_context"])
    progress("generic-edge-catalog-revision-replay", "RETURNED")
    revision_body = revision["canonical_identity"]["payload"]
    assert revision_body["accounting"]["admitted_claim_count"] == 4
    assert revision_body["accounting"]["current_claim_count"] == 4
    assert revision_body["accounting"]["product_current_edge_count"] == 4
    assert revision_body["accounting"][
        "validation_annex_current_edge_count"] == 0
    assert revision_body["validation_annex_current_edges"] == []
    assert revision_body["current_support_claims"] == []
    assert revision_body["product_current_edge_catalog_established"] is False
    assert revision_body["product_authority"] is False

    result_claims = {
        row["proposal_edge_claim"]["id"] for row in body["members"]
    }
    revision_claims = {
        row["id"] for row in revision_body["product_current_edges"]
    }
    source_claims = {
        row["proposal_edge_claim"]["id"]
        for row in source_body["members"]
    }
    assert result_claims == revision_claims == source_claims
    assert all(
        row["catalog_current_edge"] == row["proposal_edge_claim"]
        for row in body["members"])

    progress("adversarial", "STARTED")
    rejects(
        lambda: EDGE_CATALOG.build_a1_construction_edge_catalog(object()),
        "a caller-selected admission", "exact proposal-admission")
    rejects(
        lambda: EDGE_CATALOG.A1ConstructionEdgeCatalogExecution(
            admission, {}),
        "a caller-constructed capability", "exact factory")
    rejects(lambda: pickle.dumps(execution), "serialization")

    retained = execution._result_raw
    object.__setattr__(execution, "_result_raw", b"{}")
    try:
        rejects(lambda: execution.result, "retained-result mutation")
    finally:
        object.__setattr__(execution, "_result_raw", retained)
    assert execution.result == result

    original = ATLAS_CATALOG.mint_edge_catalog_revision
    entered = []

    def replaced(*_args, **_kwargs):
        entered.append(True)
        raise AssertionError("replaced catalog revision minter entered")

    ATLAS_CATALOG.mint_edge_catalog_revision = replaced
    try:
        rejects(
            lambda: EDGE_CATALOG.validate_execution(execution),
            "a replaced catalog route", "route changed")
        assert entered == []
    finally:
        ATLAS_CATALOG.mint_edge_catalog_revision = original

    with open(EDGE_CATALOG.__file__, encoding="utf-8") as handle:
        source = handle.read()
    for forbidden in (
            "import solver_verifier_causal_product_lane_neutral_comparison",
            "import current_view", "import writer", "import product"):
        assert forbidden not in source
    assert "mint_edge_catalog_writer_proposal" not in source
    progress("adversarial", "RETURNED")

    print(
        "solver_verifier_cr1_a1_construction_edge_catalog_test: PASS; the "
        "exact four unchanged admitted construction claims close one "
        "selected-run bundle, availability/policy folds, global exact-value "
        "conflict report, and proposal edge-catalog revision; all four enter "
        "the construction-lineage partition while universal completeness, "
        "P2, release, writer, product, and scientific authorities remain "
        "false")


if __name__ == "__main__":
    main()
