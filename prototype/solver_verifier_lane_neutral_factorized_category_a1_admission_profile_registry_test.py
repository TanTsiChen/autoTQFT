#!/usr/bin/env python3
"""Focused exact-route checks for the factorized-category/A1 registry."""

from dataclasses import replace

import canonical_identity as CI
import closed_artifact_closure as CLOSURE
import solver_verifier_causal_symmetry_a1_transitive_closure as TRANSITIVE
import solver_verifier_causal_symmetry_a1_transitive_closure_test as A1_FIXTURE
import solver_verifier_contract as CONTRACT
import solver_verifier_lane_neutral_category_admission as ADMISSION
import solver_verifier_lane_neutral_factorized_category_a1_admission_profile_registry \
    as PROFILE
import solver_verifier_lane_neutral_level1_cross_lane_join as CROSS_LANE
import solver_verifier_lane_neutral_multi_route_evidence_profile as EVIDENCE
import solver_verifier_lane_neutral_verified_category as COMMON
import theory_factorized_braided_verified_category_adapter as FACTORIZED
import theory_factorized_braided_verified_category_adapter_test as \
    FACTORIZED_FIXTURE


def _factorized_result():
    return FACTORIZED._compile_reopened(*FACTORIZED_FIXTURE._fixture())


def _a1_closure():
    c6, c7, handoff, archives = A1_FIXTURE._executions()
    closure = TRANSITIVE.build_a1_transitive_closure(
        c6, c7, handoff, archives)
    TRANSITIVE.validate_a1_transitive_closure(closure)
    return closure


def main():
    base, registry = PROFILE._compiled_registry_pair()
    assert registry is PROFILE._compile_unchecked()
    assert registry is (
        PROFILE.
        compile_lane_neutral_factorized_category_a1_admission_profile_registry_candidate())
    assert len(base._profiles) == PROFILE.BASE_PROFILE_COUNT == 95
    assert len(registry._profiles) == PROFILE.COMBINED_PROFILE_COUNT == 149

    base_rows = {
        row["artifact_schema"]: row
        for row in base.document["body"]["profiles"]}
    rows = {
        row["artifact_schema"]: row
        for row in registry.document["body"]["profiles"]}
    changed = {
        schema for schema, row in base_rows.items()
        if rows.get(schema) != row}
    assert changed == set(PROFILE._SHARED_LEAF_SCHEMAS) | {
        CONTRACT.RECEIPT_SCHEMA, COMMON.SCHEMA}
    assert len(changed) == PROFILE.CHANGED_BASE_PROFILE_COUNT == 5
    assert CROSS_LANE.SCHEMA in rows
    assert ADMISSION.SCHEMA in rows
    assert all(
        target in rows
        for profile in registry._profiles.values()
        for _role, targets in profile.dependency_rules
        for target in targets)

    factorized = _factorized_result()
    category_member = factorized["verified_category_member"]
    common = registry._profiles[COMMON.SCHEMA]
    assert EVIDENCE.route_name(category_member) == "category_factorized_v1"
    assert common.validator(CI.canonical_bytes(category_member)) == (
        category_member)

    a1 = _a1_closure()
    a1_members = []
    for artifact_id in a1.root_ids:
        raw = a1.artifact_bytes(artifact_id)
        member = common.validator(raw)
        assert EVIDENCE.route_name(member) == "symmetry_a1_v1"
        a1_members.append(member)
    assert sorted(
        row["body"]["simple_object_rank"] for row in a1_members) == [2, 3, 4, 5]

    receipt = registry._profiles[CONTRACT.RECEIPT_SCHEMA]
    factorized_receipt = base._profiles[CONTRACT.RECEIPT_SCHEMA]
    factorized_roles = []
    factorized_by_schema = {}
    for reference, raw in factorized["artifact_assignments"]:
        factorized_by_schema.setdefault(reference["artifact_schema"], raw)
        if reference["artifact_schema"] != CONTRACT.RECEIPT_SCHEMA:
            continue
        document = receipt.validator(raw)
        role = document["body"]["verifier_role"]
        factorized_roles.append(role)
        assert tuple(receipt.dependency_extractor(document)) == tuple(
            factorized_receipt.dependency_extractor(document))
    assert sorted(factorized_roles) == [
        "assurance_composite_exact_replay",
        "assurance_composite_exact_replay",
        "dependent_exact",
        "independent_exact_replay",
        "independent_exact_replay",
        "primary_exact",
    ]

    a1_receipt = PROFILE.A1_BASE._compile_unchecked()._profiles[
        CONTRACT.RECEIPT_SCHEMA]
    a1_roles = []
    a1_by_schema = {}
    for artifact_id in a1.artifact_ids:
        reference = a1.artifact_reference(artifact_id)
        raw = a1.artifact_bytes(artifact_id)
        a1_by_schema.setdefault(reference["artifact_schema"], raw)
        if reference["artifact_schema"] != CONTRACT.RECEIPT_SCHEMA:
            continue
        document = receipt.validator(raw)
        a1_roles.append(document["body"]["verifier_role"])
        assert tuple(receipt.dependency_extractor(document)) == tuple(
            a1_receipt.dependency_extractor(document))
    assert a1_roles
    assert {"primary_exact", "dependent_exact"}.issubset(a1_roles)

    for schema in PROFILE._SHARED_LEAF_SCHEMAS:
        assert schema in factorized_by_schema
        assert schema in a1_by_schema
        profile = registry._profiles[schema]
        assert profile.validator(factorized_by_schema[schema]) is not None
        assert profile.validator(a1_by_schema[schema]) is not None

    changed_profiles = dict(registry._profiles)
    changed_profiles[COMMON.SCHEMA] = replace(
        changed_profiles[COMMON.SCHEMA],
        identity_validation_profile="forged-factorized-a1-member@v1")
    forged = CLOSURE.compile_candidate_profile_registry(tuple(
        changed_profiles[schema] for schema in sorted(changed_profiles)))
    assert forged.document["registry_id"] != registry.document["registry_id"]

    print(
        "solver_verifier_lane_neutral_factorized_category_a1_admission_"
        "profile_registry_test=PASS base=95 a1_unique=52 shared_leaf=3 "
        "changed_base=5 final=2 combined=149 factorized_receipts=6 "
        "a1_receipts=%d authority=false registry_id=%s" % (
            len(a1_roles), registry.document["registry_id"]))


if __name__ == "__main__":
    main()
