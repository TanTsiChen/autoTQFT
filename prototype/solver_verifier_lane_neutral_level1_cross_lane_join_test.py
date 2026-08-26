#!/usr/bin/env python3
"""Focused released-spec controls for the level-one cross-lane join."""

import copy
import collections
import hashlib
import json
import os

import jsonschema

import canonical_identity as CI
import closed_artifact_closure as CLOSURE
import solver_verifier_causal_symmetry_a1_primary_qualification as PRIMARY
import solver_verifier_causal_symmetry_a1_verified_category_adapter as A1
import solver_verifier_causal_symmetry_a1_verified_category_adapter_test as A1_FIX
import solver_verifier_contract as CONTRACT
import solver_verifier_lane_neutral_level1_cross_lane_join as JOIN
import solver_verifier_lane_neutral_verified_category as COMMON
import solver_verifier_lane_neutral_verified_category_test as COMMON_FIX


def rejects(action, label):
    try:
        action()
    except (KeyError, TypeError, ValueError, RuntimeError,
            jsonschema.ValidationError):
        return
    raise AssertionError("level-one cross-lane join accepted " + label)


def _put(store, reference, raw):
    prior = store.get(reference["artifact_id"])
    if prior is not None and prior != raw:
        raise AssertionError("focused cross-lane address collision")
    store[reference["artifact_id"]] = raw


def _reference(name, schema):
    raw = CI.canonical_bytes({"focused_cross_lane_fixture": name})
    reference = CONTRACT.artifact_reference(name, schema, raw)
    return reference, raw


def _symmetry_member():
    source, store = A1_FIX._source_fixture()
    result, generated = A1._compile_validated_source(
        source, store.__getitem__, _test_token=A1._SYNTHETIC_TEST_TOKEN)
    row = result["body"]["members"][0]
    raw = generated[row["verified_category_member"]["artifact_id"]][0]
    member = CI.loads_exact_json(raw.decode("utf-8"))
    assert member["body"]["source_lane"] == "symmetry_coordinates"
    assert member["body"]["simple_object_rank"] == 2
    for _artifact_id, (generated_raw, _schema) in generated.items():
        document = CI.loads_exact_json(generated_raw.decode("utf-8"))
        if document.get("schema") == COMMON.SCHEMA:
            reference = COMMON.member_reference(document)
        else:
            reference = CONTRACT.artifact_reference(
                _artifact_id, _schema, generated_raw)
        _put(store, reference, generated_raw)
    _put(store, COMMON.member_reference(member), CI.canonical_bytes(member))
    COMMON.validate_member_with_artifacts(member, store)
    return member, store


def _category_member(
        symmetry_member, *, overlap_origin=None, overlap_origin_raw=None):
    repo = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    path = os.path.join(
        repo, "symmetry", "a1_s1_category_crosspath_level_1_release_v1",
        "evidence", "category", "R2_001", "solved_R2_001_2_R2.json")
    with open(path, encoding="utf-8") as handle:
        spec = json.load(handle)
    PRIMARY.DBS.validate_spec_v3(spec)
    logical = PRIMARY._logical_coordinates(spec)
    r_raw = CI.canonical_bytes(spec)
    f_spec = copy.deepcopy(spec)
    f_spec["R"] = {}
    PRIMARY.DBS.validate_spec_v3(f_spec)
    f_raw = CI.canonical_bytes(f_spec)
    f_ref = CONTRACT.artifact_reference(
        "focused-category-r2-001-pair4-f",
        "complete-exact-nf-presentation@v1", f_raw)
    r_ref = CONTRACT.artifact_reference(
        "focused-category-r2-001-pair4-r",
        "complete-exact-nfr-presentation@v1", r_raw)
    f_receipts = COMMON_FIX._receipts("F", f_ref)
    r_receipts = COMMON_FIX._receipts(
        "R", r_ref, f_receipts[3], f_receipts[4])
    store = {}
    _put(store, f_ref, f_raw)
    _put(store, r_ref, r_raw)
    for identity, schema in (
            (logical["logical_n"], PRIMARY.N_ARTIFACT.LOGICAL_SCHEMA),
            (logical["logical_f"], PRIMARY.F_ARTIFACT.LOGICAL_SCHEMA),
            (logical["logical_r"], PRIMARY.R_ARTIFACT.LOGICAL_SCHEMA)):
        raw = CI.canonical_bytes(identity)
        _put(store, CONTRACT.artifact_reference(identity["id"], schema, raw),
             raw)
    for receipt in (*f_receipts[:3], *r_receipts[:3]):
        raw = CI.canonical_bytes(receipt)
        _put(store, CONTRACT.document_reference(receipt), raw)
    support = {}
    for name, schema in (
            ("source", "focused-category-source@v1"),
            ("local", "focused-category-local-validity@v1"),
            ("identity", "focused-category-independent-c7@v1"),
            ("origin-evidence", "focused-category-cr1-root@v1"),
            ("origin-a", "scientific-proposal-origin@v1-candidate"),
            ("origin-b", "scientific-proposal-origin@v1-candidate")):
        reference, raw = _reference("focused-category-" + name, schema)
        support[name] = reference
        _put(store, reference, raw)
    origins = [support["origin-a"], support["origin-b"]]
    if overlap_origin is not None:
        origins[0] = copy.deepcopy(overlap_origin)
        if type(overlap_origin_raw) is not bytes:
            raise AssertionError("overlap origin bytes are absent")
        store[overlap_origin["artifact_id"]] = overlap_origin_raw
    origins.sort(key=lambda row: row["artifact_id"])
    member, assignments = COMMON.build_braided_member_candidate(
        source_lane="category_coordinates",
        source_member_key="category/r2-001/pair-0004",
        simple_object_rank=2,
        source_execution_root=support["source"],
        local_validity_assurance=support["local"],
        identity_assurance=support["identity"],
        origin_evidence=support["origin-evidence"],
        origin_support=origins,
        physical_fusion_presentation=f_ref,
        physical_braided_presentation=r_ref,
        logical_n=logical["logical_n"],
        logical_f=logical["logical_f"],
        logical_r=logical["logical_r"],
        primary_fusion_validity_receipt=f_receipts[3],
        independent_fusion_validity_receipt=f_receipts[4],
        fusion_assurance_receipt=f_receipts[5],
        primary_braided_validity_receipt=r_receipts[3],
        independent_braided_validity_receipt=r_receipts[4],
        braided_assurance_receipt=r_receipts[5],
        fusion_source_sp2_identity=symmetry_member["body"][
            "fusion_source_sp2_identity"],
        braided_source_sp2_identity=symmetry_member["body"][
            "braided_source_sp2_identity"])
    for reference, raw in assignments:
        _put(store, reference, raw)
    _put(store, COMMON.member_reference(member), CI.canonical_bytes(member))
    COMMON.validate_member_with_artifacts(member, store)
    return member, store


def main():
    symmetry, symmetry_store = _symmetry_member()
    category, category_store = _category_member(symmetry)
    assert category["body"]["braided_mathematical_category_identity"] == (
        symmetry["body"]["braided_mathematical_category_identity"])
    assert category["body"]["braided_membership"] != (
        symmetry["body"]["braided_membership"])

    document, assignments = JOIN.build_level_one_cross_lane_join(
        category, category_store, symmetry, symmetry_store)
    combined = dict(symmetry_store)
    combined.update(category_store)
    for reference, raw in assignments:
        _put(combined, reference, raw)
    assert JOIN.validate_join_with_artifacts(document, combined) == document
    body = document["body"]
    assert body["category_braided_membership"] != (
        body["symmetry_braided_membership"])
    assert body["category_origin_support"] == (
        category["body"]["origin_support"])
    assert body["symmetry_origin_support"] == (
        symmetry["body"]["origin_support"])
    pair_raw = combined[body["pair_disposition"]["artifact_id"]]
    pair = JOIN.RELEASE.loads_pair_disposition(pair_raw)
    assert pair["canonical_identity"]["payload"]["disposition"] == (
        "EQUIVALENT")
    assert all(body[field] is False for field in JOIN._FALSE_FIELDS)
    mathematical_raw = CI.canonical_json(
        body["braided_mathematical_category_identity"])
    assert "origin" not in mathematical_raw
    assert "source_lane" not in mathematical_raw

    join_raw = CI.canonical_bytes(document)
    profile = JOIN.join_artifact_profile()
    assert profile.artifact_schema == JOIN.SCHEMA
    assert profile.validator(join_raw) == document
    occurrences = profile.dependency_extractor(document)
    role_counts = collections.Counter(row.role for row in occurrences)
    assert role_counts == {
        "source_member": 2,
        "source_membership": 2,
        "source_origin": (
            len(body["category_origin_support"]) +
            len(body["symmetry_origin_support"])),
        "pair_disposition": 1,
    }
    assert len({row.occurrence for row in occurrences}) == len(occurrences)
    assert all(isinstance(row, CLOSURE.DependencyOccurrence)
               for row in occurrences)
    rejects(
        lambda: profile.validator(join_raw + b" "),
        "noncanonical join profile bytes")

    partial = dict(combined)
    partial.pop(body["category_origin_support"][0]["artifact_id"])
    rejects(
        lambda: JOIN.validate_join_with_artifacts(document, partial),
        "a missing category origin")

    changed = copy.deepcopy(document)
    changed["body"]["release_authority"] = True
    rejects(lambda: JOIN.validate_join(changed), "release authority")

    changed = copy.deepcopy(document)
    changed["body"]["category_braided_membership"] = copy.deepcopy(
        body["symmetry_braided_membership"])
    rejects(lambda: JOIN.validate_join(changed), "one repeated membership")

    changed = copy.deepcopy(document)
    changed["body"]["simple_object_rank"] = True
    rejects(lambda: JOIN.validate_join(changed), "bool as rank")

    changed = copy.deepcopy(document)
    changed["body"]["category_origin_support"][0][
        "artifact_schema"] = "spec@v3"
    changed["join_id"] = JOIN.JOIN_PREFIX + hashlib.sha256(
        CI.canonical_bytes([JOIN.JOIN_TAG, changed["body"]])).hexdigest()
    assert JOIN.validate_join(changed) == changed
    rejects(
        lambda: JOIN.join_dependency_occurrences(changed),
        "an origin crossing the registered proposal-origin profile")

    overlap = symmetry["body"]["origin_support"][0]
    overlapped_category, overlapped_store = _category_member(
        symmetry, overlap_origin=overlap,
        overlap_origin_raw=symmetry_store[overlap["artifact_id"]])
    rejects(
        lambda: JOIN.build_level_one_cross_lane_join(
            overlapped_category, overlapped_store,
            symmetry, symmetry_store),
        "one cross-lane origin alias")

    forged = {"entered": 0}
    originals = (
        (JOIN.RELEASE, "compare_memberships",
         JOIN.RELEASE.compare_memberships),
        (JOIN.COMMON, "validate_member_with_artifacts",
         JOIN.COMMON.validate_member_with_artifacts),
    )

    def forbidden(*_arguments, **_keywords):
        forged["entered"] += 1
        raise AssertionError("forged cross-lane callpoint entered")

    try:
        for owner, name, _original in originals:
            setattr(owner, name, forbidden)
        rejects(
            lambda: JOIN.build_level_one_cross_lane_join(
                category, category_store, symmetry, symmetry_store),
            "replaced production callpoints")
    finally:
        for owner, name, original in originals:
            setattr(owner, name, original)
    assert forged == {"entered": 0}
    assert "_build_public_api" not in vars(JOIN)

    with open(JOIN.SCHEMA_PATH, encoding="utf-8") as handle:
        schema = json.load(handle)
    jsonschema.Draft202012Validator.check_schema(schema)

    print(
        "solver_verifier_lane_neutral_level1_cross_lane_join_test: PASS; "
        "released R2_001 pair-4 and A1 level-one positive presentations "
        "retain two memberships and disjoint origin sets over one exact "
        "braided mathematical identity without algebra, admission, release, "
        "reference, writer, or product authority")


if __name__ == "__main__":
    main()
