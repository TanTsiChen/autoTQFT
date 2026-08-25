#!/usr/bin/env python3
"""Focused exact joins for the factorized lane-neutral adapter."""

from __future__ import annotations

import copy
import contextlib
import io

import canonical_identity as CI
import solver_verifier_contract as CONTRACT
import solver_verifier_lane_neutral_verified_category as COMMON
import solver_verifier_lane_neutral_verified_category_test as FIXTURE
import theory_factorized_braided_verified_category_adapter as ADAPTER
import theory_factorized_braided_lane_neutral_real_integration_test as REAL


def _must_reject(action, label):
    try:
        action()
    except ADAPTER.FactorizedBraidedVerifiedCategoryAdapterRejected:
        return
    raise AssertionError("factorized verified-category adapter accepted " + label)


def _document_reference(document, id_field, schema):
    raw = CI.canonical_bytes(document)
    return CONTRACT.artifact_reference(
        document[id_field], schema, raw), raw


def _fixture():
    common_member, store = FIXTURE._fixture()
    body = common_member["body"]
    fusion_subject = body["physical_fusion_presentation"]
    braided_subject = body["physical_braided_presentation"]
    fusion_receipt = body["primary_fusion_validity_receipt"]
    braided_receipt = body["primary_braided_validity_receipt"]
    identity = {
        "schema": ADAPTER.SOURCE.IDENTITY.SCHEMA,
        "result_id": "factorized-focused-discovery",
        "candidate_record_id": "factorized-focused-candidate",
    }
    parent = {
        "schema": ADAPTER.SOURCE.IDENTITY.BRAIDED.SCHEMA,
        "result_id": "factorized-focused-parent",
    }
    identity_reference, identity_raw = _document_reference(
        identity, "result_id", identity["schema"])
    parent_reference, parent_raw = _document_reference(
        parent, "result_id", parent["schema"])
    source = {
        "identity": identity,
        "identity_raw": identity_raw,
        "parent": parent,
        "parent_raw": parent_raw,
        "fusion_subject": fusion_subject,
        "fusion_subject_raw": store[fusion_subject["artifact_id"]],
        "fusion_receipt_reference": fusion_receipt,
        "fusion_receipt_raw": store[fusion_receipt["artifact_id"]],
        "braided_subject": braided_subject,
        "braided_subject_raw": store[braided_subject["artifact_id"]],
        "braided_receipt_reference": braided_receipt,
        "braided_receipt_raw": store[braided_receipt["artifact_id"]],
        "logical_n": CI.loads_exact_json(
            store[body["logical_n"]["artifact_id"]].decode("utf-8")),
        "logical_f": CI.loads_exact_json(
            store[body["logical_f"]["artifact_id"]].decode("utf-8")),
        "logical_r": CI.loads_exact_json(
            store[body["logical_r"]["artifact_id"]].decode("utf-8")),
        "fusion_sp2_identity": copy.deepcopy(
            body["fusion_source_sp2_identity"]),
        "braided_sp2_identity": copy.deepcopy(
            body["braided_source_sp2_identity"]),
    }
    origins = []
    origin_closure = {}
    for name in ("fusion", "braided"):
        proposal_reference = (
            fusion_subject if name == "fusion" else braided_subject)
        proposal_raw = store[proposal_reference["artifact_id"]]
        producer_raw = CI.canonical_bytes({
            "schema": ADAPTER.SOURCE.PROPOSAL.CATEGORY_OUTPUT_SCHEMA,
            "fixture": name,
        })
        producer_reference = CONTRACT.artifact_reference(
            "factorized-focused-" + name + "-producer",
            ADAPTER.SOURCE.PROPOSAL.CATEGORY_OUTPUT_SCHEMA, producer_raw)
        origin = ADAPTER.SOURCE.PROPOSAL._origin_document(
            "category_coordinates", "focused-" + name + "-route",
            "source_blind_discovery", [proposal_reference],
            [producer_reference], "focused-raw-" + name, 1,
            proposal_reference)
        raw = CI.canonical_bytes(origin)
        reference = CONTRACT.artifact_reference(
            origin["origin_id"], origin["schema"], raw)
        origins.append((reference, raw))
        origin_closure[proposal_reference["artifact_id"]] = (
            proposal_reference, proposal_raw)
        origin_closure[producer_reference["artifact_id"]] = (
            producer_reference, producer_raw)
    source["origin_assignments"] = tuple(origins)
    source["origin_closure_assignments"] = tuple(
        origin_closure[artifact_id] for artifact_id in sorted(origin_closure))
    c6_root = {
        "schema": ADAPTER.C6.SCHEMA,
        "assurance_id": "factorized-focused-c6",
        "body": {
            "source_discovery": identity_reference,
            "paths": {
                "fusion": {
                    "subject": fusion_subject,
                    "primary_receipt": fusion_receipt,
                    "independent_receipt": body[
                        "independent_fusion_validity_receipt"],
                    "assurance_receipt": body[
                        "fusion_assurance_receipt"],
                },
                "braided": {
                    "subject": braided_subject,
                    "parent_fusion_subject": fusion_subject,
                    "primary_receipt": braided_receipt,
                    "independent_receipt": body[
                        "independent_braided_validity_receipt"],
                    "assurance_receipt": body[
                        "braided_assurance_receipt"],
                },
            },
        },
    }
    c6_reference, c6_raw = _document_reference(
        c6_root, "assurance_id", ADAPTER.C6.SCHEMA)
    c7_root = {
        "schema": ADAPTER.C7.SCHEMA,
        "assurance_id": "factorized-focused-c7",
        "body": {
            "source_braided_identity": identity_reference,
            "row": {
                "subject": braided_subject,
                "fusion_category_identity_id": source[
                    "fusion_sp2_identity"]["id"],
                "braided_category_identity_id": source[
                    "braided_sp2_identity"]["id"],
                "fusion_outcome": "PROVED",
                "braided_outcome": "PROVED",
            },
        },
    }
    c7_reference, c7_raw = _document_reference(
        c7_root, "assurance_id", ADAPTER.C7.SCHEMA)
    evidence_ids = {
        fusion_subject["artifact_id"], braided_subject["artifact_id"],
        fusion_receipt["artifact_id"], braided_receipt["artifact_id"],
        body["independent_fusion_validity_receipt"]["artifact_id"],
        body["fusion_assurance_receipt"]["artifact_id"],
        body["independent_braided_validity_receipt"]["artifact_id"],
        body["braided_assurance_receipt"]["artifact_id"],
    }
    evidence = {
        artifact_id: raw for artifact_id, raw in store.items()
        if artifact_id in evidence_ids}
    c6_artifacts = dict(evidence)
    c6_artifacts[c6_reference["artifact_id"]] = c6_raw
    c7_artifacts = {c7_reference["artifact_id"]: c7_raw}
    return (
        source, c6_root, c6_reference, c6_artifacts,
        c7_root, c7_reference, c7_artifacts)


def main():
    state = _fixture()
    compiled = ADAPTER._compile_reopened(*state)
    member = compiled["verified_category_member"]
    source, _c6, c6_reference, c6_artifacts, _c7, c7_reference, c7_artifacts = state
    full_store = compiled["artifact_bytes_by_id"]
    assert COMMON.validate_member_with_artifacts(member, full_store) == member
    assert member["body"]["source_lane"] == "category_coordinates"
    assert member["body"]["local_validity_assurance"] == c6_reference
    assert member["body"]["identity_assurance"] == c7_reference
    assert member["body"]["category_algebra_not_recomputed"] is True
    assert compiled["category_algebra_recomputed"] is False
    assert all(compiled[field] is False for field in (
        "standalone_durable_authority", "scientific_authority",
        "category_admission_authority", "release_authority",
        "writer_authority", "product_authority"))

    changed = copy.deepcopy(state)
    changed[4]["body"]["row"]["fusion_category_identity_id"] = "forged"
    _must_reject(
        lambda: ADAPTER._compile_reopened(*changed),
        "a changed independent-C7 fusion identity")
    changed = copy.deepcopy(state)
    changed[1]["body"]["paths"]["fusion"]["primary_receipt"] = (
        changed[0]["braided_receipt_reference"])
    _must_reject(
        lambda: ADAPTER._compile_reopened(*changed),
        "a crossed primary F/R receipt")
    changed = copy.deepcopy(state)
    changed[0]["fusion_subject_raw"] = CI.canonical_bytes({"forged": True})
    _must_reject(
        lambda: ADAPTER._compile_reopened(*changed),
        "changed physical fusion bytes")

    original = ADAPTER.SOURCE.reopen
    entered = []

    def forged(*_args, **_kwargs):
        entered.append(True)
        return {}

    ADAPTER.SOURCE.reopen = forged
    try:
        _must_reject(
            lambda: ADAPTER.compile_factorized_verified_member(
                "unused", "unused", "unused", "unused", "unused",
                "unused"),
            "a replaced public source reopen callpoint")
        assert entered == []
    finally:
        ADAPTER.SOURCE.reopen = original
    ADAPTER._require_callpoints()

    stream = io.StringIO()
    with contextlib.redirect_stdout(stream):
        assert REAL.main([]) == 0
    assert stream.getvalue() == (
        "theory factorized braided lane-neutral integration: UNRUN "
        "(explicit --run-real required)\n")

    print(
        "theory_factorized_braided_verified_category_adapter_test=PASS "
        "six_receipts=true source_c6_c7_joins=true lane_neutral=true "
        "category_algebra_recomputed=false default_unrun=true "
        "authority=false")


if __name__ == "__main__":
    main()
