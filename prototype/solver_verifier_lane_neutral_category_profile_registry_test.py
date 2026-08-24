#!/usr/bin/env python3
"""Focused controls for the category-coordinate common-member overlay."""

import canonical_identity as CI
import solver_verifier_category_v2_release_origin_support_profile_registry \
    as BASE
import solver_verifier_lane_neutral_category_profile_registry as REGISTRY
import solver_verifier_lane_neutral_evidence_profile as EVIDENCE
import solver_verifier_lane_neutral_evidence_profile_test as FIX
import solver_verifier_lane_neutral_verified_category as COMMON


def rejects(action, label):
    try:
        action()
    except (KeyError, TypeError, ValueError, RuntimeError):
        return
    raise AssertionError("lane-neutral category registry accepted " + label)


def main():
    base, registry = REGISTRY._compiled_registry_pair()
    assert len(base._profiles) == BASE.COMBINED_PROFILE_COUNT == 85
    assert len(registry._profiles) == REGISTRY.COMBINED_PROFILE_COUNT == 86
    assert set(registry._profiles) == {*base._profiles, COMMON.SCHEMA}
    base_rows = {
        row["artifact_schema"]: row
        for row in base.document["body"]["profiles"]}
    rows = {
        row["artifact_schema"]: row
        for row in registry.document["body"]["profiles"]}
    assert all(rows[schema] == row for schema, row in base_rows.items())

    common = registry._profiles[COMMON.SCHEMA]
    rules = dict(common.dependency_rules)
    for field, schema in EVIDENCE._LANE_SOURCE_SCHEMAS[
            "category_coordinates"].items():
        assert rules["lane_" + field] == (schema,)
    symmetry_schemas = set(EVIDENCE._LANE_SOURCE_SCHEMAS[
        "symmetry_coordinates"].values())
    assert not symmetry_schemas.intersection({
        schema for schemas in rules.values() for schema in schemas})
    assert {
        schema for schemas in rules.values() for schema in schemas
    }.issubset(registry._profiles)

    category = FIX.member_for_lane("category_coordinates")
    symmetry = FIX.member_for_lane("symmetry_coordinates")
    assert common.validator(CI.canonical_bytes(category)) == category
    assert len(common.dependency_extractor(category)) == 21
    rejects(
        lambda: common.validator(CI.canonical_bytes(symmetry)),
        "a symmetry-coordinate member")
    rejects(
        lambda: common.dependency_extractor(symmetry),
        "symmetry-coordinate occurrences")

    assert registry.document["registry_id"] == (
        REGISTRY.COMBINED_PROFILE_REGISTRY_ID)
    assert REGISTRY.compile_lane_neutral_category_profile_registry_candidate(
    ).document == registry.document
    print(
        "solver_verifier_lane_neutral_category_profile_registry_test: "
        "PASS; immutable 85-profile category base plus one exact common "
        "member profile, with all 21 dependencies retained and no authority")


if __name__ == "__main__":
    main()
