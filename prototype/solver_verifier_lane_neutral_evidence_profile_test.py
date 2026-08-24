#!/usr/bin/env python3
"""Focused no-algebra tests for the shared lane evidence profile."""

import copy

import canonical_identity as CI
import closed_artifact_closure as CLOSURE
import solver_verifier_lane_neutral_evidence_profile as PROFILE
import solver_verifier_lane_neutral_verified_category as COMMON
import solver_verifier_lane_neutral_verified_category_test as FIX


def rejects(action, label):
    try:
        action()
    except (KeyError, TypeError, ValueError, RuntimeError):
        return
    raise AssertionError("lane evidence profile accepted " + label)


def remint(document):
    document["member_id"] = COMMON._content_id(document["body"])
    return document


def member_for_lane(lane):
    member, _store = FIX._fixture()
    exact = copy.deepcopy(member)
    exact["body"]["source_lane"] = lane
    lane_schemas = PROFILE._LANE_SOURCE_SCHEMAS[lane]
    for field, schema in lane_schemas.items():
        exact["body"][field]["artifact_schema"] = schema
    for reference in exact["body"]["origin_support"]:
        reference["artifact_schema"] = PROFILE.PROPOSAL.ORIGIN_SCHEMA
    return COMMON.validate_member(remint(exact))


def stub_validator(raw):
    return raw


def no_occurrences(_document):
    return ()


def compiled_descriptor_control(profile):
    dependency_schemas = sorted({
        schema
        for _role, schemas in profile.dependency_rules
        for schema in schemas})
    stubs = tuple(CLOSURE.ArtifactProfile(
        artifact_schema=schema,
        media_type="application/json",
        byte_validation_profile="focused-exact-bytes@v1",
        identity_validation_profile="focused-content-address@v1",
        dependency_extraction_profile="no-dependencies@v1",
        dependency_rules=(),
        validator=stub_validator,
        dependency_extractor=no_occurrences)
        for schema in dependency_schemas)
    registry = CLOSURE.compile_candidate_profile_registry((profile, *stubs))
    descriptors = {
        row["artifact_schema"]: row
        for row in registry.document["body"]["profiles"]}
    assert set(descriptors) == {COMMON.SCHEMA, *dependency_schemas}
    assert descriptors[COMMON.SCHEMA]["dependency_rules"] == sorted([
        {"role": role, "target_artifact_schemas": list(schemas)}
        for role, schemas in profile.dependency_rules],
        key=lambda row: row["role"])


def main():
    profile = PROFILE.member_artifact_profile()
    assert profile.artifact_schema == COMMON.SCHEMA
    assert profile.identity_validation_profile == PROFILE.IDENTITY_PROFILE
    assert profile.dependency_extraction_profile == (
        PROFILE.DEPENDENCY_PROFILE)
    compiled_descriptor_control(profile)

    observations = {}
    for lane in ("category_coordinates", "symmetry_coordinates"):
        member = member_for_lane(lane)
        raw = CI.canonical_bytes(member)
        assert profile.validator(raw) == member
        occurrences = profile.dependency_extractor(member)
        assert len(occurrences) == 21
        assert len({
            (row.role, row.occurrence) for row in occurrences}) == 21
        observations[lane] = {
            row.role: row.reference["artifact_schema"]
            for row in occurrences
            if row.role.startswith("lane_") and
            row.role != "lane_origin_support"}
        for row in occurrences:
            allowed = dict(profile.dependency_rules)[row.role]
            assert row.reference["artifact_schema"] in allowed
        baseline = tuple(
            (row.role, row.occurrence, row.reference)
            for row in occurrences)
        for consumer in PROFILE.REGISTERED_CONSUMERS:
            retained = PROFILE.consumer_occurrences(consumer, member)
            assert tuple(
                (row.role, row.occurrence, row.reference)
                for row in retained) == baseline
        lane_profile = PROFILE.member_artifact_profile(lane)
        assert lane_profile.validator(raw) == member
        assert lane_profile.dependency_extractor(member) == occurrences
        lane_rules = dict(lane_profile.dependency_rules)
        for field, schema in PROFILE._LANE_SOURCE_SCHEMAS[lane].items():
            assert lane_rules["lane_" + field] == (schema,)
        other_lane = (
            "symmetry_coordinates" if lane == "category_coordinates" else
            "category_coordinates")
        other_member = member_for_lane(other_lane)
        rejects(
            lambda: lane_profile.validator(CI.canonical_bytes(other_member)),
            "a member in the wrong lane-specific profile")
        rejects(
            lambda: lane_profile.dependency_extractor(other_member),
            "wrong-lane dependency extraction")
    assert observations["category_coordinates"] == {
        "lane_" + field: schema for field, schema in
        PROFILE._LANE_SOURCE_SCHEMAS["category_coordinates"].items()}
    assert observations["symmetry_coordinates"] == {
        "lane_" + field: schema for field, schema in
        PROFILE._LANE_SOURCE_SCHEMAS["symmetry_coordinates"].items()}

    crossed = copy.deepcopy(member_for_lane("category_coordinates"))
    crossed["body"]["source_execution_root"]["artifact_schema"] = (
        PROFILE.A1_C7.SCHEMA)
    remint(crossed)
    COMMON.validate_member(crossed)
    rejects(
        lambda: PROFILE.member_occurrences(crossed),
        "a symmetry execution root in the category lane")

    wrong_origin = copy.deepcopy(member_for_lane("symmetry_coordinates"))
    wrong_origin["body"]["origin_support"][0]["artifact_schema"] = (
        "unregistered-origin@v1")
    remint(wrong_origin)
    COMMON.validate_member(wrong_origin)
    rejects(
        lambda: PROFILE.member_occurrences(wrong_origin),
        "an unregistered origin profile")

    rejects(lambda: PROFILE.loads_member(b"{}"), "a non-member document")
    rejects(lambda: PROFILE.loads_member("{}"), "text instead of exact bytes")
    rejects(
        lambda: PROFILE.consumer_occurrences(
            "unregistered_projection", member_for_lane("category_coordinates")),
        "an unregistered evidence consumer")
    rejects(
        lambda: PROFILE.member_artifact_profile("unknown_coordinates"),
        "an unknown lane-specific artifact profile")
    assert PROFILE.CONSUMER_RETENTION_PROFILE == (
        "lane-neutral-member-complete-dependency-retention@v1")
    assert PROFILE.REGISTERED_CONSUMERS == (
        "category_admission", "symmetry_construction_admission",
        "transitive_release_closure", "release_qualification",
        "symmetry_package_routing", "common_writer_traversal")
    print(
        "solver_verifier_lane_neutral_evidence_profile_test: PASS; one "
        "registered common-member dependency shape preserves distinct "
        "category and symmetry source profiles across six complete-retention "
        "consumer routes without algebra or authority")


if __name__ == "__main__":
    main()
