#!/usr/bin/env python3
"""Focused exact-closure controls for the lane-neutral category handoff."""

import copy
import json
import os

import atlas_f_primary_artifact as F
import atlas_n_primary_artifact as N
import atlas_r_primary_artifact as R
import canonical_identity as CI
import db_schema as DBS
import kb_identity_v2 as K2
import solver_verifier_contract as CONTRACT
import solver_verifier_lane_neutral_verified_category as HANDOFF


def _rejects(action, label):
    try:
        action()
    except (KeyError, TypeError, ValueError, RuntimeError):
        return
    raise AssertionError("lane-neutral handoff accepted " + label)


def _reference(name, schema, raw=None, *, media_type="application/json"):
    if raw is None:
        raw = CI.canonical_bytes({"fixture": name})
    return CONTRACT.artifact_reference(
        name, schema, raw, media_type=media_type), raw


def _n_logical(label="g0"):
    blob = {
        "schema": N.BLOB_SCHEMA,
        "encoding_profile": N.DENSE_ENCODING,
        "basis_labels": [label],
        "unit_label": label,
        "dual_labels": [label],
        "coordinate_order": N.COORDINATE_ORDER,
        "fusion_convention": N.FUSION_CONVENTION,
        "value_language": N.VALUE_LANGUAGE,
        "coefficients": [1],
    }
    return N.decode_n_blob(CI.canonical_bytes(blob))["logical_presentation"]


def _f_logical(n_logical):
    blob = {
        "schema": F.BLOB_SCHEMA,
        "encoding_profile": F.STRICT_UNIT_ENCODING,
        "n_logical_presentation": copy.deepcopy(n_logical),
        "indexing_profile": F.INDEXING_PROFILE,
        "fusion_space_basis_profile": F.FUSION_SPACE_BASIS,
        "source_path_order": F.SOURCE_PATH_ORDER,
        "target_path_order": F.TARGET_PATH_ORDER,
        "associator_direction": F.ASSOCIATOR_DIRECTION,
        "unit_reconstruction": F.UNIT_RECONSTRUCTION,
        "duality_rigidity_convention": F.DUALITY_RIGIDITY,
        "gauge_action": F.GAUGE_ACTION,
        "value_language": F.VALUE_LANGUAGE,
        "coordinate_order": F.COORDINATE_ORDER,
        "omitted_coordinate_semantics": F.STRICT_UNIT_OMISSION,
        "entries": [],
    }
    return F.decode_f_blob(CI.canonical_bytes(blob))["logical_presentation"]


def _r_logical(f_logical):
    blob = {
        "schema": R.BLOB_SCHEMA,
        "encoding_profile": R.STRICT_UNIT_ENCODING,
        "f_logical_presentation": copy.deepcopy(f_logical),
        "indexing_profile": R.INDEXING_PROFILE,
        "fusion_space_basis_profile": R.FUSION_SPACE_BASIS,
        "source_basis_profile": R.SOURCE_BASIS,
        "target_basis_profile": R.TARGET_BASIS,
        "braiding_direction": R.BRAIDING_DIRECTION,
        "unit_reconstruction": R.UNIT_RECONSTRUCTION,
        "gauge_action": R.GAUGE_ACTION,
        "value_language": R.VALUE_LANGUAGE,
        "coordinate_order": R.COORDINATE_ORDER,
        "omitted_coordinate_semantics": R.STRICT_UNIT_OMISSION,
        "entries": [],
    }
    return R.decode_r_blob(CI.canonical_bytes(blob))["logical_presentation"]


def _plan(level, *, assurance=False):
    if assurance:
        return [
            {
                "predicate_id": "contract",
                "cost_class": "C0_contract_bytes",
                "depends_on": [],
                "proposition": "focused-exact-contract@v1",
            },
            {
                "predicate_id": "join",
                "cost_class": "C6_independent_replay",
                "depends_on": ["contract"],
                "proposition": "focused-two-path-join@v1",
            },
        ]
    return [
        {
            "predicate_id": "contract",
            "cost_class": "C0_contract_bytes",
            "depends_on": [],
            "proposition": "focused-exact-contract@v1",
        },
        {
            "predicate_id": "coherence",
            "cost_class": (
                "C4_global_coherence" if level == "F" else
                "C5_child_profile"),
            "depends_on": ["contract"],
            "proposition": "focused-exact-coherence@v1",
        },
    ]


def _trace(plan, evidence):
    rows = sorted(evidence, key=lambda ref: ref["artifact_id"])
    return [
        {
            "predicate_id": item["predicate_id"],
            "outcome": "PROVED",
            "evidence_artifacts": rows,
        }
        for item in plan
    ]


def _receipts(level, subject, f_primary=None, f_independent=None):
    runtime, _ = _reference("focused-runtime-" + level, "runtime@v1")
    primary_impl, _ = _reference(
        "focused-primary-implementation-" + level,
        "implementation@v1")
    independent_impl, _ = _reference(
        "focused-independent-implementation-" + level,
        "implementation@v1")
    component, _ = _reference(
        "focused-component-" + level, "python-source@v1", b"focused",
        media_type="text/plain")
    profile = (
        "fusion-category-validity@v1" if level == "F" else
        "braided-fusion-category-validity@v1")
    plan = _plan(level)
    evidence = [subject, runtime, primary_impl, component]
    if level == "F":
        primary = CONTRACT.build_primary_object_receipt(
            subject=subject, proposition_profile=profile,
            verification_route_profile=(
                "focused-primary-" + level.lower() + "@v1"),
            runtime_contract=runtime, implementation=primary_impl,
            component_closure=[component], predicate_plan=plan,
            execution_trace=_trace(plan, evidence), outcome="PROVED")
    else:
        primary = CONTRACT.build_dependent_object_receipt(
            subject=subject, proposition_profile=profile,
            verification_route_profile="focused-primary-r@v1",
            runtime_contract=runtime, implementation=primary_impl,
            component_closure=[component],
            parent_receipt_ids=[f_primary["artifact_id"]],
            predicate_plan=plan,
            execution_trace=_trace(plan, evidence + [f_primary]),
            outcome="PROVED")
    primary_ref = CONTRACT.document_reference(primary)
    independent = CONTRACT.build_independent_object_receipt(
        subject=subject, proposition_profile=profile,
        verification_route_profile=(
            "focused-independent-" + level.lower() + "@v1"),
        runtime_contract=runtime, implementation=independent_impl,
        component_closure=[component],
        primary_receipt_id=primary["receipt_id"],
        primary_implementation_id=primary_impl["artifact_id"],
        predicate_plan=plan,
        execution_trace=_trace(
            plan, evidence + [primary_ref] +
            ([] if f_independent is None else [f_independent])),
        outcome="PROVED")
    independent_ref = CONTRACT.document_reference(independent)
    assurance_plan = _plan(level, assurance=True)
    assurance = CONTRACT.build_assurance_composite_receipt(
        subject=subject, proposition_profile=profile,
        verification_route_profile=(
            "focused-assurance-" + level.lower() + "@v1"),
        runtime_contract=runtime, implementation=primary_impl,
        component_closure=[component],
        parent_receipt_ids=sorted([
            primary["receipt_id"], independent["receipt_id"]]),
        parent_implementation_ids=sorted([
            primary_impl["artifact_id"], independent_impl["artifact_id"]]),
        predicate_plan=assurance_plan,
        execution_trace=_trace(
            assurance_plan, [primary_ref, independent_ref]),
        outcome="PROVED")
    return (
        primary, independent, assurance,
        primary_ref, independent_ref, CONTRACT.document_reference(assurance))


def _fixture():
    logical_n = _n_logical()
    logical_f = _f_logical(logical_n)
    logical_r = _r_logical(logical_f)
    r_raw = HANDOFF.RELEASE.canonical_spec_v3_from_logical(
        logical_r, level="R")
    r_spec = CI.loads_exact_json(r_raw.decode("utf-8"))
    f_spec = copy.deepcopy(r_spec)
    f_spec["R"] = {}
    DBS.validate_spec_v3(f_spec)
    f_raw = CI.canonical_bytes(f_spec)
    f_ref = CONTRACT.artifact_reference(
        "focused-physical-f", "complete-exact-nf-presentation@v1", f_raw)
    r_ref = CONTRACT.artifact_reference(
        "focused-physical-r", "complete-exact-nfr-presentation@v1", r_raw)
    f_receipts = _receipts("F", f_ref)
    r_receipts = _receipts(
        "R", r_ref, f_receipts[3], f_receipts[4])
    f_sp2 = K2.mint_spine_identity(
        "F", ["g0"], "g0", [["g0", "g0", "g0", 1]],
        canonical_f_orbit_signature="[]")
    r_sp2 = K2.mint_spine_identity(
        "R", ["g0"], "g0", [["g0", "g0", "g0", 1]],
        canonical_f_orbit_signature="[]",
        canonical_joint_fr_orbit_signature="[]")
    store = {f_ref["artifact_id"]: f_raw, r_ref["artifact_id"]: r_raw}
    unknown = {}
    for name, schema in (
            ("source", "focused-source@v1"),
            ("local", "focused-local@v1"),
            ("identity", "focused-identity@v1"),
            ("origin-evidence", "focused-origin-evidence@v1"),
            ("origin-a", "focused-origin@v1"),
            ("origin-b", "focused-origin@v1")):
        reference, raw = _reference("focused-" + name, schema)
        unknown[name] = reference
        store[reference["artifact_id"]] = raw
    for identity, schema in (
            (logical_n, N.LOGICAL_SCHEMA),
            (logical_f, F.LOGICAL_SCHEMA),
            (logical_r, R.LOGICAL_SCHEMA)):
        store[identity["id"]] = CI.canonical_bytes(identity)
    for receipt in (*f_receipts[:3], *r_receipts[:3]):
        reference = CONTRACT.document_reference(receipt)
        store[reference["artifact_id"]] = CI.canonical_bytes(receipt)
    member, assignments = HANDOFF.build_braided_member_candidate(
        source_lane="symmetry_coordinates", source_member_key="focused/g0",
        simple_object_rank=1,
        source_execution_root=unknown["source"],
        local_validity_assurance=unknown["local"],
        identity_assurance=unknown["identity"],
        origin_evidence=unknown["origin-evidence"],
        origin_support=sorted(
            [unknown["origin-a"], unknown["origin-b"]],
            key=lambda ref: ref["artifact_id"]),
        physical_fusion_presentation=f_ref,
        physical_braided_presentation=r_ref,
        logical_n=logical_n, logical_f=logical_f, logical_r=logical_r,
        primary_fusion_validity_receipt=f_receipts[3],
        independent_fusion_validity_receipt=f_receipts[4],
        fusion_assurance_receipt=f_receipts[5],
        primary_braided_validity_receipt=r_receipts[3],
        independent_braided_validity_receipt=r_receipts[4],
        braided_assurance_receipt=r_receipts[5],
        fusion_source_sp2_identity=f_sp2,
        braided_source_sp2_identity=r_sp2)
    for reference, raw in assignments:
        store[reference["artifact_id"]] = raw
    return member, store


def main():
    member, store = _fixture()
    assert HANDOFF.validate_member_with_artifacts(member, store) == member
    assert len(store) > 15
    assert member["body"]["category_algebra_not_recomputed"] is True
    assert all(member["body"][field] is False for field in (
        "category_admission_authority", "release_authority",
        "own_canon_reference_authority", "three_database_comparison_authority",
        "novelty_authority", "writer_authority", "product_authority"))

    mathematical_bytes = CI.canonical_json({
        "f": member["body"]["fusion_mathematical_category_identity"],
        "r": member["body"]["braided_mathematical_category_identity"],
    })
    for forbidden in ("source_lane", "origin", "evidence", "assurance"):
        assert forbidden not in mathematical_bytes

    for field in (
            "source_execution_root", "local_validity_assurance",
            "identity_assurance", "origin_evidence"):
        partial = dict(store)
        partial.pop(member["body"][field]["artifact_id"])
        _rejects(
            lambda partial=partial: HANDOFF.validate_member_with_artifacts(
                member, partial),
            "a missing " + field)
    partial = dict(store)
    partial.pop(member["body"]["origin_support"][0]["artifact_id"])
    _rejects(
        lambda: HANDOFF.validate_member_with_artifacts(member, partial),
        "a missing origin-support byte string")

    changed_store = dict(store)
    origin_id = member["body"]["origin_support"][0]["artifact_id"]
    changed_store[origin_id] = CI.canonical_bytes({"forged": True})
    _rejects(
        lambda: HANDOFF.validate_member_with_artifacts(member, changed_store),
        "changed bytes under an origin address")

    changed = copy.deepcopy(member)
    changed["body"]["category_admission_authority"] = True
    changed["member_id"] = HANDOFF._content_id(changed["body"])
    _rejects(lambda: HANDOFF.validate_member(changed), "admission authority")

    changed = copy.deepcopy(member)
    changed["body"]["origin_support"] = []
    changed["member_id"] = HANDOFF._content_id(changed["body"])
    _rejects(lambda: HANDOFF.validate_member(changed), "empty origin support")

    changed_store = dict(store)
    changed_store[member["body"]["fusion_membership"]["artifact_id"]] = (
        changed_store[
            member["body"]["braided_membership"]["artifact_id"]])
    _rejects(
        lambda: HANDOFF.validate_member_with_artifacts(member, changed_store),
        "crossed F/R membership bytes")

    independent_ref = member["body"][
        "independent_fusion_validity_receipt"]
    independent = CI.loads_exact_json(
        store[independent_ref["artifact_id"]].decode("utf-8"))
    changed = copy.deepcopy(independent)
    changed["body"]["parent_receipt_ids"] = [
        member["body"]["primary_braided_validity_receipt"]["artifact_id"]]
    changed["body"]["reuse_key"] = CONTRACT.verification_reuse_key(
        changed["body"])
    changed = CONTRACT._mint_document(
        CONTRACT.RECEIPT_SCHEMA, changed["body"])
    changed_ref = CONTRACT.document_reference(changed)
    changed_member = copy.deepcopy(member)
    changed_member["body"]["independent_fusion_validity_receipt"] = changed_ref
    changed_member["member_id"] = HANDOFF._content_id(changed_member["body"])
    changed_store = dict(store)
    changed_store[changed_ref["artifact_id"]] = CI.canonical_bytes(changed)
    _rejects(
        lambda: HANDOFF.validate_member_with_artifacts(
            changed_member, changed_store),
        "an independent F receipt parented by the wrong primary receipt")

    repo = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    rank_two_path = os.path.join(
        repo, "symmetry", "a1_s1_levels_1_4_release_v1", "members",
        "level-0001", "construction_replay_identity.json")
    with open(rank_two_path, encoding="utf-8") as handle:
        rank_two_r = json.load(handle)["payload"]["candidate"]["spec"]
    rank_two_f = copy.deepcopy(rank_two_r)
    rank_two_f["R"] = {}
    rank_two_f_raw = CI.canonical_bytes(rank_two_f)
    rank_two_r_raw = CI.canonical_bytes(rank_two_r)
    rank_two_f_ref = CONTRACT.artifact_reference(
        "focused-splice-rank-two-physical-f",
        "complete-exact-nf-presentation@v1", rank_two_f_raw)
    rank_two_r_ref = CONTRACT.artifact_reference(
        "focused-splice-rank-two-physical-r",
        "complete-exact-nfr-presentation@v1", rank_two_r_raw)
    rank_two_f_receipts = _receipts("F", rank_two_f_ref)
    rank_two_r_receipts = _receipts(
        "R", rank_two_r_ref, rank_two_f_receipts[3],
        rank_two_f_receipts[4])
    spliced_store = dict(store)
    spliced_store[rank_two_f_ref["artifact_id"]] = rank_two_f_raw
    spliced_store[rank_two_r_ref["artifact_id"]] = rank_two_r_raw
    for receipt in (*rank_two_f_receipts[:3], *rank_two_r_receipts[:3]):
        reference = CONTRACT.document_reference(receipt)
        spliced_store[reference["artifact_id"]] = CI.canonical_bytes(receipt)
    spliced = copy.deepcopy(member)
    spliced["body"].update({
        "physical_fusion_presentation": rank_two_f_ref,
        "physical_braided_presentation": rank_two_r_ref,
        "primary_fusion_validity_receipt": rank_two_f_receipts[3],
        "independent_fusion_validity_receipt": rank_two_f_receipts[4],
        "fusion_assurance_receipt": rank_two_f_receipts[5],
        "primary_braided_validity_receipt": rank_two_r_receipts[3],
        "independent_braided_validity_receipt": rank_two_r_receipts[4],
        "braided_assurance_receipt": rank_two_r_receipts[5],
    })
    spliced["member_id"] = HANDOFF._content_id(spliced["body"])
    assert HANDOFF.validate_member(spliced) == spliced
    _rejects(
        lambda: HANDOFF.validate_member_with_artifacts(
            spliced, spliced_store),
        "rank-two physical/receipt evidence spliced onto rank-one logical, "
        "SP2, mathematical-identity, and membership evidence")

    print(
        "solver_verifier_lane_neutral_verified_category_test: common exact "
        "N/F/R, physical-parent, receipt, SP2, route-neutral mathematical "
        "identity/membership, and every opaque support-byte join passed; "
        "authority elevation, origin omission/change, crossed membership, "
        "and rank-two-physical/rank-one-logical splice failed closed without "
        "category algebra")


if __name__ == "__main__":
    main()
