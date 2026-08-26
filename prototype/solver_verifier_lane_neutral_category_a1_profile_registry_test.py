#!/usr/bin/env python3
"""Focused controls for the combined category/A1 profile registry."""

import solver_verifier_causal_symmetry_a1_evidence_profile as A1
import solver_verifier_lane_neutral_category_a1_profile_registry as REGISTRY
import solver_verifier_lane_neutral_evidence_profile as EVIDENCE
import solver_verifier_lane_neutral_verified_category as COMMON


def main():
    base, unchecked = REGISTRY._compiled_registry_pair()
    registry = (
        REGISTRY.compile_lane_neutral_category_a1_profile_registry_candidate())
    assert registry is unchecked
    assert len(base._profiles) == REGISTRY.BASE_PROFILE_COUNT == 86
    assert len(registry._profiles) == REGISTRY.COMBINED_PROFILE_COUNT == 141
    assert registry.document["registry_id"] == (
        REGISTRY.COMBINED_PROFILE_REGISTRY_ID)

    a1_profiles = A1.all_a1_artifact_profiles()
    a1_by_schema = {
        profile.artifact_schema: profile for profile in a1_profiles}
    assert len(a1_profiles) == len(a1_by_schema) == (
        REGISTRY.A1_PROFILE_COUNT)
    assert set(a1_by_schema).isdisjoint(base._profiles)
    assert set(registry._profiles) == set(base._profiles) | set(a1_by_schema)

    base_rows = {
        row["artifact_schema"]: row
        for row in base.document["body"]["profiles"]}
    rows = {
        row["artifact_schema"]: row
        for row in registry.document["body"]["profiles"]}
    receipt_schema = A1.CONTRACT.RECEIPT_SCHEMA
    assert {
        schema for schema, row in base_rows.items() if rows[schema] != row
    } == {COMMON.SCHEMA, receipt_schema}
    for schema, profile in a1_by_schema.items():
        assert registry._profiles[schema].artifact_schema == schema
        assert registry._profiles[schema].dependency_rules == (
            profile.dependency_rules)

    common = registry._profiles[COMMON.SCHEMA]
    assert common.dependency_rules == (
        EVIDENCE.member_artifact_profile().dependency_rules)
    common_rules = dict(common.dependency_rules)
    for field in EVIDENCE._LANE_SOURCE_SCHEMAS["category_coordinates"]:
        assert set(common_rules["lane_" + field]) == {
            EVIDENCE._LANE_SOURCE_SCHEMAS[lane][field]
            for lane in ("category_coordinates", "symmetry_coordinates")}
    assert all(
        target in registry._profiles
        for profile in registry._profiles.values()
        for _role, targets in profile.dependency_rules
        for target in targets)

    base_receipt = base._profiles[receipt_schema]
    receipt = registry._profiles[receipt_schema]
    assert (
        receipt.validator is base_receipt.validator and
        receipt.dependency_extractor is base_receipt.dependency_extractor and
        receipt.artifact_schema == base_receipt.artifact_schema and
        receipt.media_type == base_receipt.media_type and
        receipt.byte_validation_profile ==
            base_receipt.byte_validation_profile and
        receipt.identity_validation_profile ==
            base_receipt.identity_validation_profile and
        receipt.dependency_extraction_profile ==
            base_receipt.dependency_extraction_profile)
    base_receipt_rules = dict(base_receipt.dependency_rules)
    receipt_rules = dict(receipt.dependency_rules)
    additions = dict(A1.A1_VERIFICATION_RECEIPT_RULE_ADDITIONS)
    assert set(receipt_rules) == set(base_receipt_rules)
    assert sum(len(targets) for targets in additions.values()) == \
        A1.A1_VERIFICATION_RECEIPT_RULE_ADDITION_COUNT == 19
    for role in receipt_rules:
        assert set(receipt_rules[role]) == (
            set(base_receipt_rules[role]) | set(additions.get(role, ())))

    print(
        "solver_verifier_lane_neutral_category_a1_profile_registry_test: "
        "PASS; one 141-profile successor preserved all 84 immutable category "
        "descriptors, widened the common member to both source lanes, added "
        "only 19 observed A1 receipt-role targets, and registered all 55 "
        "direct A1 profiles without lifecycle authority")


if __name__ == "__main__":
    main()
