#!/usr/bin/env python3
"""Focused exact-graph controls for the lane-neutral release basis.

The positive fixture is explicitly synthetic and grants no scientific
authority.  It reuses the complete four-member A1 fixture and adds one
category-coordinate rank-two presentation with the same exact mathematical
identity solely to exercise the five-member/two-lane partition contract.
Production admission remains owned by the causal category/A1 connector.
"""

import copy
import sys

import canonical_identity as CI
import closed_artifact_closure as CLOSURE
import solver_verifier_causal_symmetry_a1_transitive_closure as TRANSITIVE
import solver_verifier_causal_symmetry_a1_transitive_closure_test as A1_FIXTURE
import solver_verifier_lane_neutral_category_a1_admission_profile_registry \
    as ADMISSION_REGISTRY
import solver_verifier_lane_neutral_category_admission as ADMISSION
import solver_verifier_lane_neutral_level1_cross_lane_join as CROSS_LANE
import solver_verifier_lane_neutral_level1_cross_lane_join_test as JOIN_FIXTURE
import solver_verifier_lane_neutral_release_basis as BASIS
import solver_verifier_lane_neutral_release_basis_profile_registry as REGISTRY
import solver_verifier_lane_neutral_verified_category as COMMON
import solver_verifier_category_v2_release_candidate as RELEASE


def rejects(action, label):
    try:
        action()
    except Exception:
        return
    raise AssertionError("release basis accepted " + label)


def progress(phase, state):
    print(
        "LANE_NEUTRAL_RELEASE_BASIS_TEST phase=%s state=%s authority=false" %
        (phase, state), file=sys.stderr, flush=True)


def guarded_replacement(owner, name, *, public_name=None):
    dependency = getattr(owner, name)
    public = None
    entered = []

    def forged(*_arguments, **_keywords):
        entered.append(name)
        raise AssertionError("forged release-basis callpoint entered")

    setattr(owner, name, forged)
    if public_name is not None:
        public = getattr(BASIS, public_name)
        setattr(BASIS, public_name, forged)
    try:
        rejects(
            lambda: BASIS.validate_root({}),
            "a replaced %s callpoint" % name)
        assert entered == []
    finally:
        setattr(owner, name, dependency)
        if public_name is not None:
            setattr(BASIS, public_name, public)


def _load(artifacts, reference):
    return CI.loads_exact_json(
        artifacts[reference["artifact_id"]].decode("utf-8"))


def _reference_index(value, target):
    if isinstance(value, dict):
        if value.get("schema") == "scientific-artifact-reference@v1":
            target[value["artifact_id"]] = value
            return
        for item in value.values():
            _reference_index(item, target)
    elif isinstance(value, list):
        for item in value:
            _reference_index(item, target)


def _synthetic_admission_fixture():
    c6, c7, handoff, archives = A1_FIXTURE._executions()
    a1 = TRANSITIVE.build_a1_transitive_closure(
        c6, c7, handoff, archives)
    TRANSITIVE.validate_a1_transitive_closure(a1)
    old_registry_id = a1.manifest["body"]["profile_registry"]["artifact_id"]
    assignments = {}
    for artifact_id in a1.artifact_ids:
        if artifact_id == old_registry_id:
            continue
        assignments[artifact_id] = (
            a1.artifact_reference(artifact_id),
            a1.artifact_bytes(artifact_id))
    artifacts = {
        artifact_id: raw
        for artifact_id, (_reference, raw) in assignments.items()}
    symmetry_members = [
        _load(artifacts, a1.artifact_reference(artifact_id))
        for artifact_id in a1.root_ids]
    symmetry_members.sort(
        key=lambda member: member["body"]["simple_object_rank"])
    for member in symmetry_members:
        COMMON.validate_member_with_artifacts(member, artifacts)

    # This released-spec helper remains a test fixture, not the causal
    # category compiler.  It supplies the distinct R2_001 pair-4 presentation
    # needed to exercise the exact cross-lane membership proposition.
    category_member, category_store = JOIN_FIXTURE._category_member(
        symmetry_members[0])
    category_references = {}
    _reference_index(category_member, category_references)
    category_reference = COMMON.member_reference(category_member)
    category_references[category_reference["artifact_id"]] = (
        category_reference)
    for artifact_id, raw in category_store.items():
        reference = category_references.get(artifact_id)
        if reference is None:
            continue
        prior = assignments.get(artifact_id)
        if prior is not None and prior != (reference, raw):
            raise AssertionError("category/A1 fixture address collision")
        assignments[artifact_id] = (reference, raw)
    artifacts = {
        artifact_id: raw
        for artifact_id, (_reference, raw) in assignments.items()}
    join, join_assignments = CROSS_LANE.build_level_one_cross_lane_join(
        category_member, artifacts, symmetry_members[0], artifacts)
    for reference, raw in join_assignments:
        assignments[reference["artifact_id"]] = (reference, raw)
    artifacts = {
        artifact_id: raw
        for artifact_id, (_reference, raw) in assignments.items()}
    admission, admission_assignments = ADMISSION.build_admission_candidate(
        (category_member, *symmetry_members), (join,), artifacts)
    for reference, raw in admission_assignments:
        assignments[reference["artifact_id"]] = (reference, raw)
    artifacts = {
        artifact_id: raw
        for artifact_id, (_reference, raw) in assignments.items()}
    ADMISSION.validate_admission_with_artifacts(admission, artifacts)
    return (
        admission, (category_member, *symmetry_members), artifacts,
        tuple(assignments[key] for key in sorted(assignments)))


def _remint_root(document):
    changed = copy.deepcopy(document)
    changed["root_id"] = BASIS._content_id(
        BASIS.ROOT_PREFIX, BASIS.ROOT_TAG, changed["body"])
    return changed


def main():
    progress("fixture", "STARTED")
    admission, members, artifacts, source_assignments = (
        _synthetic_admission_fixture())
    progress("fixture", "RETURNED")
    progress("release_basis", "STARTED")
    result = BASIS.build_release_basis_candidate(
        admission, members, artifacts)
    combined = dict(artifacts)
    for reference, raw in result["generated_assignments"]:
        combined[reference["artifact_id"]] = raw
    root = BASIS.validate_root_with_artifacts(result["root"], combined)
    body = root["body"]
    assert body["member_count"] == 5
    assert body["assurance_count"] == 10
    assert body["class_count"] == 4
    assert body["pair_proof_count"] == 7
    assert len(result["assurances"]) == 10
    assert {row["category_level"] for row in body["supports"]} == {"F", "R"}
    assert all(body[field] is False for field in BASIS._FALSE_AUTHORITY_FIELDS)
    assert all(result[field] is False for field in (
        "scientific_authority", "release_qualification_established",
        "release_authority", "writer_authority", "product_authority"))

    registry = (
        REGISTRY.compile_lane_neutral_release_basis_profile_registry_candidate())
    assert len(registry._profiles) == REGISTRY.COMBINED_PROFILE_COUNT == 145
    base = (
        ADMISSION_REGISTRY.
        compile_lane_neutral_category_a1_admission_profile_registry_candidate())
    base_rows = {
        row["artifact_schema"]: row
        for row in base.document["body"]["profiles"]}
    rows = {
        row["artifact_schema"]: row
        for row in registry.document["body"]["profiles"]}
    assert all(rows[schema] == row for schema, row in base_rows.items())
    assert set(rows) - set(base_rows) == {
        BASIS.ASSURANCE_SCHEMA, BASIS.ROOT_SCHEMA}
    source_ids = {reference["artifact_id"]
                  for reference, _raw in source_assignments}
    generated_ids = [reference["artifact_id"]
                     for reference, _raw in result["generated_assignments"]]
    assert len(generated_ids) == len(set(generated_ids))
    assert not source_ids.intersection(generated_ids)
    fresh_artifacts = {
        artifact_id: bytes(bytearray(raw))
        for artifact_id, raw in combined.items()}
    root_raw = fresh_artifacts[BASIS.root_reference(root)["artifact_id"]]
    reopened_root = BASIS.loads_root(root_raw)
    assert BASIS.validate_root_with_artifacts(
        reopened_root, fresh_artifacts) == root
    root_profile = registry._profiles[BASIS.ROOT_SCHEMA]
    assert root_profile.validator(root_raw) == root
    root_occurrences = root_profile.dependency_extractor(root)
    assert all(isinstance(row, CLOSURE.DependencyOccurrence)
               for row in root_occurrences)
    assert len({(row.role, row.occurrence)
                for row in root_occurrences}) == len(root_occurrences)
    progress("release_basis", "RETURNED")

    progress("adversarial", "STARTED")
    missing_assurance_id = body["supports"][0]["assurance"]["artifact_id"]
    missing_assurance = dict(combined)
    missing_assurance.pop(missing_assurance_id)
    rejects(
        lambda: BASIS.validate_root_with_artifacts(root, missing_assurance),
        "a root missing one release-basis assurance")

    changed = copy.deepcopy(root)
    changed["body"]["supports"][0]["membership"] = copy.deepcopy(
        changed["body"]["supports"][1]["membership"])
    changed["body"]["support_accounting_sha256"] = BASIS._sha256(
        CI.canonical_bytes(changed["body"]["supports"]))
    changed = _remint_root(changed)
    rejects(
        lambda: BASIS.validate_root_with_artifacts(changed, combined),
        "a crossed F/R support membership")

    changed = copy.deepcopy(root)
    changed["body"]["member_count"] = True
    changed = _remint_root(changed)
    rejects(lambda: BASIS.validate_root(changed), "bool as member count")

    changed = copy.deepcopy(root)
    changed["body"]["pair_dispositions"] = changed["body"][
        "pair_dispositions"][:-1]
    changed["body"]["pair_proof_count"] = 6
    changed["body"]["pair_accounting_sha256"] = BASIS._sha256(
        CI.canonical_bytes(changed["body"]["pair_dispositions"]))
    changed = _remint_root(changed)
    rejects(lambda: BASIS.validate_root(changed), "a missing pair proof")

    changed = copy.deepcopy(result["assurances"][0])
    changed["body"]["release_authority"] = True
    changed["assurance_id"] = BASIS._content_id(
        BASIS.ASSURANCE_PREFIX, BASIS.ASSURANCE_TAG, changed["body"])
    rejects(
        lambda: BASIS.validate_assurance(changed),
        "an assurance claiming release authority")

    changed_artifacts = dict(combined)
    member_id = body["source_members"][0]["artifact_id"]
    changed_artifacts[member_id] += b" "
    rejects(
        lambda: BASIS.validate_root_with_artifacts(root, changed_artifacts),
        "changed source-member bytes")

    guarded_replacement(RELEASE, "build_selected_scope")
    guarded_replacement(COMMON, "validate_member_with_artifacts")
    guarded_replacement(BASIS, "_validate_assurance_join")
    guarded_replacement(
        RELEASE, "build_partition_candidate", public_name="loads_root")

    original_tag = BASIS.ROOT_TAG
    BASIS.ROOT_TAG = original_tag + "-changed"
    try:
        rejects(
            lambda: BASIS.validate_root({}),
            "a changed root protocol tag")
    finally:
        BASIS.ROOT_TAG = original_tag
    progress("adversarial", "RETURNED")

    print(
        "solver_verifier_lane_neutral_release_basis_test: PASS; one exact "
        "five-member synthetic contract scope produced ten F/R assurances, "
        "four complete R-identity classes and seven necessary pair proofs, "
        "reopened from fresh exact bytes beside the exact 145-profile "
        "production descriptor, and retained zero "
        "scientific, qualification, release, writer, or product authority")


if __name__ == "__main__":
    main()
