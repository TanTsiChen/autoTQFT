#!/usr/bin/env python3
"""Focused controls for lane-neutral category admission."""

import copy
import collections
import hashlib
import os

import canonical_identity as CI
import closed_artifact_closure as CLOSURE
import solver_verifier_causal_symmetry_a1_verified_category_adapter as A1
import solver_verifier_causal_symmetry_a1_verified_category_adapter_test as A1_FIXTURE
import solver_verifier_lane_neutral_category_admission as ADMISSION
import solver_verifier_lane_neutral_level1_cross_lane_join as CROSS_LANE
import solver_verifier_lane_neutral_level1_cross_lane_join_test as JOIN_FIXTURE
import solver_verifier_lane_neutral_verified_category as COMMON


def rejects(action, label):
    try:
        action()
    except Exception:
        return
    raise AssertionError("accepted " + label)


def remint(document):
    document["admission_id"] = ADMISSION.ADMISSION_PREFIX + hashlib.sha256(
        CI.canonical_bytes([ADMISSION.ADMISSION_TAG, document["body"]])
    ).hexdigest()
    return document


def fixture():
    source, source_store = A1_FIXTURE._source_fixture()
    handoff, generated = A1._compile_validated_source(
        source, source_store.__getitem__,
        _test_token=A1._SYNTHETIC_TEST_TOKEN)
    store = dict(source_store)
    store.update({artifact_id: raw
                  for artifact_id, (raw, _schema) in generated.items()})
    symmetry_members = []
    for row in handoff["body"]["members"]:
        raw = store[row["verified_category_member"]["artifact_id"]]
        symmetry_members.append(CI.loads_exact_json(raw.decode("utf-8")))
    category_member, category_store = JOIN_FIXTURE._category_member(
        symmetry_members[0])
    for artifact_id, raw in category_store.items():
        prior = store.get(artifact_id)
        if prior is not None and prior != raw:
            raise AssertionError("fixture address collision")
        store[artifact_id] = raw
    cross_lane, assignments = CROSS_LANE.build_level_one_cross_lane_join(
        category_member, category_store, symmetry_members[0], store)
    for reference, raw in assignments:
        store[reference["artifact_id"]] = raw
    return [category_member, *symmetry_members], [cross_lane], store


def main():
    members, joins, store = fixture()
    result, assignments = ADMISSION.build_admission_candidate(
        members, joins, store)
    result_ref, result_raw = assignments[0]
    combined = dict(store)
    combined[result_ref["artifact_id"]] = result_raw
    assert ADMISSION.validate_admission(result) == result
    assert ADMISSION.validate_admission_with_artifacts(
        result, combined) == result
    assert ADMISSION.admission_reference(result) == result_ref
    body = result["body"]

    profile = ADMISSION.admission_artifact_profile()
    assert profile.artifact_schema == ADMISSION.SCHEMA
    assert profile.validator(result_raw) == result
    occurrences = profile.dependency_extractor(result)
    role_counts = collections.Counter(row.role for row in occurrences)
    assert role_counts == {
        "source_member": body["source_member_count"],
        "source_membership": body["membership_count"],
        "source_origin": body["origin_occurrence_count"],
        "class_member": body["membership_count"],
        "class_membership": body["membership_count"],
        "cross_lane_join": body["cross_lane_join_count"],
    }
    assert len({row.occurrence for row in occurrences}) == len(occurrences)
    assert all(isinstance(row, CLOSURE.DependencyOccurrence)
               for row in occurrences)
    rejects(
        lambda: profile.validator(result_raw + b" "),
        "noncanonical admission profile bytes")

    assert body["source_lanes"] == [
        "category_coordinates", "symmetry_coordinates"]
    assert body["source_member_count"] == 5
    assert body["category_class_count"] == 8
    assert body["fusion_category_class_count"] == 4
    assert body["braided_category_class_count"] == 4
    assert body["membership_count"] == 10
    assert body["cross_lane_join_count"] == 1
    assert sum(row["membership_count"] == 2
               for row in body["category_classes"]) == 2
    assert sum(row["membership_count"] == 1
               for row in body["category_classes"]) == 6
    assert all(body[field] is True for field in ADMISSION._TRUE_FIELDS)
    assert all(body[field] is False for field in ADMISSION._FALSE_FIELDS)

    source_origins = {
        row["member"]["artifact_id"]: row["origin_support"]
        for row in body["source_members"]}
    assert len(source_origins) == 5
    assert body["origin_occurrence_count"] == sum(
        len(origins) for origins in source_origins.values())

    rejects(
        lambda: ADMISSION.build_admission_candidate(members, [], store),
        "a cross-lane identity merge without its exact join")
    rejects(
        lambda: ADMISSION.build_admission_candidate(
            members, [joins[0], joins[0]], store),
        "a duplicate cross-lane join")
    rejects(
        lambda: ADMISSION.build_admission_candidate(
            [members[0], members[0], *members[1:]], joins, store),
        "a duplicate source member")

    partial = dict(combined)
    missing_origin = body["source_members"][0]["origin_support"][0][
        "artifact_id"]
    partial.pop(missing_origin)
    rejects(
        lambda: ADMISSION.validate_admission_with_artifacts(result, partial),
        "an omitted source origin")

    changed = copy.deepcopy(result)
    changed["body"]["release_authority"] = True
    rejects(lambda: ADMISSION.validate_admission(remint(changed)),
            "release authority")

    changed = copy.deepcopy(result)
    changed["body"]["source_member_count"] = True
    rejects(lambda: ADMISSION.validate_admission(remint(changed)),
            "bool-as-int source-member accounting")

    changed = copy.deepcopy(result)
    changed["body"]["source_members"][0]["origin_support"][0][
        "artifact_schema"] = "spec@v3"
    changed = remint(changed)
    assert ADMISSION.validate_admission(changed) == changed
    rejects(
        lambda: ADMISSION.admission_dependency_occurrences(changed),
        "an origin crossing the registered proposal-origin profile")

    changed = copy.deepcopy(result)
    changed["body"]["category_classes"][0]["membership_bindings"][0][
        "membership"] = copy.deepcopy(
            changed["body"]["source_members"][0]["braided_membership"])
    rejects(lambda: ADMISSION.validate_admission(remint(changed)),
            "a crossed F/R membership binding")

    guarded = (
        (ADMISSION.CI, "canonical_bytes"),
        (ADMISSION.CI, "loads_exact_json"),
        (ADMISSION.CI, "compare_identity_for_write"),
        (ADMISSION.CI, "IdentityCollisionError"),
        (ADMISSION.CONTRACT, "artifact_reference"),
        (ADMISSION.CONTRACT, "_validate_artifact_reference"),
        (COMMON, "validate_member"),
        (COMMON, "validate_member_with_artifacts"),
        (COMMON, "member_reference"),
        (CROSS_LANE, "validate_join"),
        (CROSS_LANE, "validate_join_with_artifacts"),
        (CROSS_LANE, "join_reference"),
        (ADMISSION.RELEASE, "validate_mathematical_identity"),
        (COMMON, "SCHEMA"),
        (ADMISSION.RELEASE, "MEMBERSHIP_SCHEMA"),
        (CROSS_LANE, "SCHEMA"),
        (ADMISSION.CLOSURE, "DependencyOccurrence"),
        (ADMISSION.CLOSURE, "ArtifactProfile"),
        (ADMISSION.PROPOSAL, "ORIGIN_SCHEMA"),
        (ADMISSION.hashlib, "sha256"),
        (ADMISSION.builtins, "open"),
        (ADMISSION.jsonschema, "Draft202012Validator"),
    )
    for owner, name in guarded:
        original = getattr(owner, name)
        entered = {"count": 0}

        def forged(*_args, **_kwargs):
            entered["count"] += 1
            return None

        setattr(owner, name, forged)
        try:
            rejects(
                lambda: ADMISSION.build_admission_candidate(
                    members, joins, store),
                "a replaced admission dependency " + name)
            assert entered["count"] == 0
        finally:
            setattr(owner, name, original)

    source_text = open(ADMISSION.__file__, encoding="utf-8").read()
    for forbidden in (
            "import solver_verifier_causal_family_admission",
            "import solver_verifier_causal_family_release_package",
            "import current_view", "import writer", "import product"):
        assert forbidden not in source_text
    assert os.path.isfile(ADMISSION.SCHEMA_PATH)

    print(
        "solver_verifier_lane_neutral_category_admission_test: five exact "
        "category/symmetry members formed four F and four R identity "
        "classes; the level-one cross-lane pair retained both memberships "
        "and origin sets; missing joins, crossed bindings, authority "
        "elevation, bool-as-int counts, and replaced routes failed closed")


if __name__ == "__main__":
    main()
