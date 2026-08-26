#!/usr/bin/env python3
"""Focused profile-union controls for the category/A1 admission registry."""

import collections

import canonical_identity as CI
import closed_artifact_closure as CLOSURE
import solver_verifier_lane_neutral_category_a1_admission_profile_registry \
    as REGISTRY
import solver_verifier_lane_neutral_category_admission as ADMISSION
import solver_verifier_lane_neutral_category_admission_test as FIXTURE
import solver_verifier_lane_neutral_level1_cross_lane_join as CROSS_LANE


def rejects(action, label):
    try:
        action()
    except Exception:
        return
    raise AssertionError("category/A1 admission registry accepted " + label)


def main():
    members, joins, store = FIXTURE.fixture()
    admission, generated = ADMISSION.build_admission_candidate(
        members, joins, store)
    for reference, raw in generated:
        store[reference["artifact_id"]] = raw
    unchecked = REGISTRY._compile_unchecked()
    expected_id = unchecked.document["registry_id"]
    assert expected_id == REGISTRY.COMBINED_PROFILE_REGISTRY_ID
    registry = (
        REGISTRY.
        compile_lane_neutral_category_a1_admission_profile_registry_candidate())
    base, compiled = REGISTRY._compiled_registry_pair()
    assert compiled is registry
    assert len(base._profiles) == REGISTRY.BASE_PROFILE_COUNT == 141
    assert len(registry._profiles) == REGISTRY.COMBINED_PROFILE_COUNT == 143
    assert set(registry._profiles) - set(base._profiles) == {
        CROSS_LANE.SCHEMA, ADMISSION.SCHEMA}
    base_rows = {
        row["artifact_schema"]: row
        for row in base.document["body"]["profiles"]}
    rows = {
        row["artifact_schema"]: row
        for row in registry.document["body"]["profiles"]}
    assert all(rows[schema] == row for schema, row in base_rows.items())

    admission_profile = registry._profiles[ADMISSION.SCHEMA]
    admission_raw = CI.canonical_bytes(admission)
    assert admission_profile.validator(admission_raw) == admission
    admission_occurrences = admission_profile.dependency_extractor(admission)
    assert collections.Counter(
        row.role for row in admission_occurrences) == {
            "source_member": 5,
            "source_membership": 10,
            "source_origin": admission["body"]["origin_occurrence_count"],
            "class_member": 10,
            "class_membership": 10,
            "cross_lane_join": 1,
        }
    assert all(isinstance(row, CLOSURE.DependencyOccurrence)
               for row in admission_occurrences)
    join = joins[0]
    join_profile = registry._profiles[CROSS_LANE.SCHEMA]
    join_raw = CI.canonical_bytes(join)
    assert join_profile.validator(join_raw) == join
    join_occurrences = join_profile.dependency_extractor(join)
    assert collections.Counter(row.role for row in join_occurrences) == {
        "source_member": 2,
        "source_membership": 2,
        "source_origin": (
            len(join["body"]["category_origin_support"]) +
            len(join["body"]["symmetry_origin_support"])),
        "pair_disposition": 1,
    }
    for profile in (admission_profile, join_profile):
        assert all(
            target in registry._profiles
            for _role, targets in profile.dependency_rules
            for target in targets)
    rejects(
        lambda: admission_profile.validator(admission_raw + b"\n"),
        "noncanonical admission bytes")
    rejects(
        lambda: join_profile.validator(join_raw + b"\n"),
        "noncanonical join bytes")

    old = REGISTRY.COMBINED_PROFILE_REGISTRY_ID
    REGISTRY.COMBINED_PROFILE_REGISTRY_ID = "changed-registry"
    try:
        rejects(
            REGISTRY.
            compile_lane_neutral_category_a1_admission_profile_registry_candidate,
            "a reminted registry identity")
    finally:
        REGISTRY.COMBINED_PROFILE_REGISTRY_ID = old

    print(
        "solver_verifier_lane_neutral_category_a1_admission_profile_"
        "registry_test: PASS; the immutable 141-profile category/A1 base "
        "gained exactly the reviewed join and admission profiles, and their "
        "complete direct occurrence contracts target the 143-profile "
        "universe with no scientific or lifecycle authority")


if __name__ == "__main__":
    main()
