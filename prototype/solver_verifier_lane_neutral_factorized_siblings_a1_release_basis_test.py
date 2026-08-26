#!/usr/bin/env python3
"""Focused six-member factorized-siblings/A1 release-basis controls.

The fixture is synthetic and authority-free.  It reuses the existing four
member A1 fixture and the two released R2_001 braided presentations solely to
exercise the exact finite partition: the two factorized members share F, the
unselected sibling shares R with A1 level one, and the selected sibling does
not.  Production evidence remains owned by the causal connector.
"""

import copy
import json
import os
import sys

import canonical_identity as CI
import closed_artifact_closure as CLOSURE
import solver_verifier_contract as CONTRACT
import solver_verifier_lane_neutral_category_admission as ADMISSION
import solver_verifier_lane_neutral_factorized_siblings_a1_release_basis \
    as BASIS
import solver_verifier_lane_neutral_factorized_siblings_a1_release_basis_profile_registry \
    as REGISTRY
import solver_verifier_lane_neutral_level1_cross_lane_join as CROSS_LANE
import solver_verifier_lane_neutral_multi_route_evidence_profile as EVIDENCE
import solver_verifier_lane_neutral_release_basis as SHARED_BASIS
import solver_verifier_lane_neutral_release_basis_test as BASE_FIXTURE
import solver_verifier_lane_neutral_verified_category as COMMON
import solver_verifier_lane_neutral_verified_category_test as COMMON_FIXTURE
import solver_verifier_causal_symmetry_a1_primary_qualification as PRIMARY
import solver_verifier_category_v2_release_candidate as RELEASE


def rejects(action, label):
    try:
        action()
    except Exception:
        return
    raise AssertionError(
        "factorized-siblings/A1 release basis accepted " + label)


def progress(phase, state):
    print(
        "FACTORIZED_SIBLINGS_A1_RELEASE_BASIS_TEST phase=%s state=%s "
        "authority=false" % (phase, state),
        file=sys.stderr, flush=True)


def _put(store, reference, raw):
    prior = store.get(reference["artifact_id"])
    if prior is not None and prior != raw:
        raise AssertionError("six-member fixture address collision")
    store[reference["artifact_id"]] = raw


def _route_reference(reference, raw, schema):
    return CONTRACT.artifact_reference(
        reference["artifact_id"], schema, raw,
        media_type=reference["media_type"])


def _retag_route(member, store, route, source_key):
    changed = copy.deepcopy(member)
    schemas = EVIDENCE._ROUTES[route]["schemas"]
    for field in EVIDENCE._SOURCE_FIELDS:
        reference = changed["body"][field]
        raw = store[reference["artifact_id"]]
        changed["body"][field] = _route_reference(
            reference, raw, schemas[field])
    changed["body"]["source_member_key"] = source_key
    changed["member_id"] = COMMON._content_id(changed["body"])
    COMMON.validate_member_with_artifacts(changed, store)
    _put(store, COMMON.member_reference(changed), CI.canonical_bytes(changed))
    assert EVIDENCE.route_name(changed) == route
    return changed


def _selected_factorized_member(symmetry, sibling, store):
    repo = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    release_root = os.path.join(
        repo, "symmetry", "a1_s1_category_crosspath_level_1_release_v1")
    path = os.path.join(
        release_root, "evidence", "category", "R2_001",
        "solved_R2_001_2_R1.json")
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
        "focused-selected-factorized-r2-001-f",
        "complete-exact-nf-presentation@v1", f_raw)
    r_ref = CONTRACT.artifact_reference(
        "focused-selected-factorized-r2-001-r",
        "complete-exact-nfr-presentation@v1", r_raw)
    f_receipts = COMMON_FIXTURE._receipts("F", f_ref)
    r_receipts = COMMON_FIXTURE._receipts(
        "R", r_ref, f_receipts[3], f_receipts[4])
    _put(store, f_ref, f_raw)
    _put(store, r_ref, r_raw)
    for receipt in (*f_receipts[:3], *r_receipts[:3]):
        _put(
            store, CONTRACT.document_reference(receipt),
            CI.canonical_bytes(receipt))
    for identity, schema in (
            (logical["logical_n"], PRIMARY.N_ARTIFACT.LOGICAL_SCHEMA),
            (logical["logical_f"], PRIMARY.F_ARTIFACT.LOGICAL_SCHEMA),
            (logical["logical_r"], PRIMARY.R_ARTIFACT.LOGICAL_SCHEMA)):
        raw = CI.canonical_bytes(identity)
        _put(
            store,
            CONTRACT.artifact_reference(identity["id"], schema, raw), raw)

    selected_schemas = EVIDENCE._ROUTES[
        "category_factorized_v1"]["schemas"]
    source = {}
    for field in EVIDENCE._SOURCE_FIELDS:
        reference = sibling["body"][field]
        raw = store[reference["artifact_id"]]
        source[field] = _route_reference(
            reference, raw, selected_schemas[field])
    with open(os.path.join(
            release_root, "evidence", "crosspath_replay.json"),
            encoding="utf-8") as handle:
        replay = json.load(handle)
    rows = [
        row for row in replay["category_presentations"]
        if row["spec"].endswith("solved_R2_001_2_R1.json")]
    if len(rows) != 1:
        raise AssertionError("selected R2_001 spine evidence is not unique")
    spine = rows[0]["ordinary_spine_integration"]
    fusion_sp2 = spine["f_spine_identity"]
    braided_sp2 = spine["r_spine_identity"]
    assert fusion_sp2 == symmetry["body"]["fusion_source_sp2_identity"]
    selected, assignments = COMMON.build_braided_member_candidate(
        source_lane="category_coordinates",
        source_member_key="factorized-braided/selected-r2-001-r1",
        simple_object_rank=2,
        source_execution_root=source["source_execution_root"],
        local_validity_assurance=source["local_validity_assurance"],
        identity_assurance=source["identity_assurance"],
        origin_evidence=source["origin_evidence"],
        origin_support=sibling["body"]["origin_support"],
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
        fusion_source_sp2_identity=fusion_sp2,
        braided_source_sp2_identity=braided_sp2)
    for reference, raw in assignments:
        _put(store, reference, raw)
    _put(store, COMMON.member_reference(selected), CI.canonical_bytes(selected))
    COMMON.validate_member_with_artifacts(selected, store)
    assert EVIDENCE.route_name(selected) == "category_factorized_v1"
    return selected


def _fixture():
    old_admission, old_members, artifacts, source_assignments = (
        BASE_FIXTURE._synthetic_admission_fixture())
    del old_admission
    sibling_source, *symmetry = old_members
    store = dict(artifacts)
    sibling = _retag_route(
        sibling_source, store, "category_factorized_sibling_v1",
        "factorized-braided-sibling/unselected-r2-001-r2")
    selected = _selected_factorized_member(symmetry[0], sibling, store)
    assert selected["body"]["fusion_mathematical_category_identity"] == (
        sibling["body"]["fusion_mathematical_category_identity"])
    assert selected["body"]["braided_mathematical_category_identity"] != (
        symmetry[0]["body"]["braided_mathematical_category_identity"])
    assert sibling["body"]["braided_mathematical_category_identity"] == (
        symmetry[0]["body"]["braided_mathematical_category_identity"])

    join, join_assignments = CROSS_LANE.build_level_one_cross_lane_join(
        sibling, store, symmetry[0], store)
    for reference, raw in join_assignments:
        _put(store, reference, raw)
    members = (selected, sibling, *symmetry)
    admission, admission_assignments = ADMISSION.build_admission_candidate(
        members, (join,), store)
    for reference, raw in admission_assignments:
        _put(store, reference, raw)
    ADMISSION.validate_admission_with_artifacts(admission, store)
    assignments = {
        reference["artifact_id"]: (reference, raw)
        for reference, raw in source_assignments}
    references = {}
    BASE_FIXTURE._reference_index(admission, references)
    BASE_FIXTURE._reference_index(join, references)
    for member in members:
        BASE_FIXTURE._reference_index(member, references)
        references[COMMON.member_reference(member)["artifact_id"]] = (
            COMMON.member_reference(member))
    for artifact_id, raw in store.items():
        reference = references.get(artifact_id)
        if reference is not None:
            assignments[artifact_id] = (reference, raw)
    return admission, members, store, tuple(
        assignments[key] for key in sorted(assignments))


def guarded_replacement(owner, name, *, public_name=None):
    original = getattr(owner, name)
    public_original = None
    entered = []

    def forged(*_arguments, **_keywords):
        entered.append(name)
        raise AssertionError("forged six-member basis callpoint entered")

    setattr(owner, name, forged)
    if public_name is not None:
        public_original = getattr(BASIS, public_name)
        setattr(BASIS, public_name, forged)
    try:
        rejects(
            lambda: BASIS.validate_factorized_siblings_a1_release_basis_root(
                {}), "a replaced " + name + " callpoint")
        assert entered == []
    finally:
        setattr(owner, name, original)
        if public_name is not None:
            setattr(BASIS, public_name, public_original)


def main():
    progress("fixture", "STARTED")
    admission, members, artifacts, source_assignments = _fixture()
    progress("fixture", "RETURNED")
    progress("basis", "STARTED")
    result = BASIS.build_factorized_siblings_a1_release_basis_candidate(
        admission, members, artifacts)
    combined = dict(artifacts)
    for reference, raw in result["generated_assignments"]:
        _put(combined, reference, raw)
    root = BASIS.validate_factorized_siblings_a1_release_basis_root_with_artifacts(
        result["root"], combined)
    body = root["body"]
    assert (body["member_count"], body["assurance_count"],
            body["class_count"], body["pair_proof_count"]) == (6, 12, 5, 11)
    assert len(result["assurances"]) == 12
    assert all(body[field] is False for field in BASIS._FALSE_AUTHORITY_FIELDS)
    assert all(result[field] is False for field in (
        "scientific_authority", "release_qualification_established",
        "release_authority", "writer_authority", "product_authority"))

    registry = (
        REGISTRY.
        compile_factorized_siblings_a1_release_basis_profile_registry_candidate())
    assert len(registry._profiles) == REGISTRY.COMBINED_PROFILE_COUNT == 159
    assert BASIS.ROOT_SCHEMA in registry._profiles
    raw = combined[BASIS.factorized_siblings_a1_release_basis_root_reference(
        root)["artifact_id"]]
    profile = registry._profiles[BASIS.ROOT_SCHEMA]
    assert profile.validator(raw) == root
    occurrences = profile.dependency_extractor(root)
    assert len(occurrences) == 32
    assert all(isinstance(row, CLOSURE.DependencyOccurrence)
               for row in occurrences)
    assert len({(row.role, row.occurrence)
                for row in occurrences}) == len(occurrences)
    source_ids = {reference["artifact_id"]
                  for reference, _raw in source_assignments}
    generated_ids = [reference["artifact_id"]
                     for reference, _raw in result["generated_assignments"]]
    assert len(generated_ids) == len(set(generated_ids))
    assert not source_ids.intersection(generated_ids)
    progress("basis", "RETURNED")

    progress("adversarial", "STARTED")
    def build_without_join():
        no_join_artifacts = dict(artifacts)
        no_join_admission, no_join_assignments = (
            ADMISSION.build_admission_candidate(
                members, (), no_join_artifacts))
        for reference, raw in no_join_assignments:
            _put(no_join_artifacts, reference, raw)
        BASIS.build_factorized_siblings_a1_release_basis_candidate(
            no_join_admission, members, no_join_artifacts)

    rejects(
        build_without_join,
        "an admission that omitted the exact cross-lane join")

    missing = dict(combined)
    missing.pop(body["supports"][0]["assurance"]["artifact_id"])
    rejects(
        lambda: BASIS.
        validate_factorized_siblings_a1_release_basis_root_with_artifacts(
            root, missing), "one missing assurance")

    changed = copy.deepcopy(root)
    changed["body"]["member_count"] = True
    rejects(
        lambda: BASIS.validate_factorized_siblings_a1_release_basis_root(
            changed), "bool as member count")

    changed = copy.deepcopy(root)
    changed["body"]["pair_dispositions"] = changed["body"][
        "pair_dispositions"][:-1]
    rejects(
        lambda: BASIS.validate_factorized_siblings_a1_release_basis_root(
            changed), "one missing pair proof")

    changed_artifacts = dict(combined)
    member_id = body["source_members"][0]["artifact_id"]
    changed_artifacts[member_id] += b" "
    rejects(
        lambda: BASIS.
        validate_factorized_siblings_a1_release_basis_root_with_artifacts(
            root, changed_artifacts), "changed member bytes")

    guarded_replacement(RELEASE, "build_selected_scope")
    guarded_replacement(COMMON, "validate_member_with_artifacts")
    guarded_replacement(
        SHARED_BASIS, "build_assurance_exact_join_batch_candidate")
    guarded_replacement(
        SHARED_BASIS, "validate_assurance_exact_join_batch_candidate")
    guarded_replacement(
        RELEASE, "build_partition_candidate",
        public_name="loads_factorized_siblings_a1_release_basis_root")

    old_tag = BASIS.ROOT_TAG
    BASIS.ROOT_TAG = old_tag + "-changed"
    try:
        rejects(
            lambda: BASIS.validate_factorized_siblings_a1_release_basis_root(
                {}), "a changed root tag")
    finally:
        BASIS.ROOT_TAG = old_tag
    progress("adversarial", "RETURNED")

    print(
        "solver_verifier_lane_neutral_factorized_siblings_a1_release_basis_"
        "test=PASS members=6 assurances=12 braided_classes=5 pair_proofs=11 "
        "cross_lane_joins=1 profiles=159 authority=false")


if __name__ == "__main__":
    main()
