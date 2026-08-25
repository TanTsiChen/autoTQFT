#!/usr/bin/env python3
"""Focused immutable-base controls for the factorized profile overlay."""

import canonical_identity as CI
import solver_verifier_lane_neutral_factorized_profile_registry as REGISTRY
import solver_verifier_lane_neutral_multi_route_evidence_profile as EVIDENCE
import solver_verifier_lane_neutral_verified_category as COMMON
import theory_factorized_braided_verified_category_adapter as ADAPTER
import theory_factorized_braided_verified_category_adapter_test as FIXTURE


def main():
    base, registry = REGISTRY._compiled_registry_pair()
    assert len(base._profiles) == REGISTRY.BASE_PROFILE_COUNT == 85
    assert (
        len(registry._profiles) - len(base._profiles) ==
        REGISTRY.OVERLAY_PROFILE_COUNT == 10)
    assert len(registry._profiles) == REGISTRY.COMBINED_PROFILE_COUNT == 95
    base_rows = {
        row["artifact_schema"]: row
        for row in base.document["body"]["profiles"]}
    rows = {
        row["artifact_schema"]: row
        for row in registry.document["body"]["profiles"]}
    assert all(
        rows[schema] == row
        for schema, row in base_rows.items()
        if schema != REGISTRY.CONTRACT.RECEIPT_SCHEMA)
    assert rows[REGISTRY.CONTRACT.RECEIPT_SCHEMA] != base_rows[
        REGISTRY.CONTRACT.RECEIPT_SCHEMA]
    receipt_rules = dict(
        registry._profiles[
            REGISTRY.CONTRACT.RECEIPT_SCHEMA].dependency_rules)
    assert {
        REGISTRY.C6.CORE.C6.INPUT_SCHEMA,
        REGISTRY.C6.CORE.C6.KERNEL_SCHEMA,
    }.issubset(receipt_rules["predicate_evidence"])
    assert REGISTRY.C6.CORE.RUNTIME.SCHEMA in receipt_rules[
        "runtime_contract"]
    assert REGISTRY.C6.CORE.C6.IMPLEMENTATION_SCHEMA in receipt_rules[
        "verifier_implementation"]
    assert {
        REGISTRY.C6.SCHEMA, REGISTRY.C7.SCHEMA,
        REGISTRY.SOURCE.IDENTITY.SCHEMA,
        REGISTRY.SOURCE.IDENTITY.BRAIDED.SCHEMA, COMMON.SCHEMA,
    }.issubset(rows)
    common = registry._profiles[COMMON.SCHEMA]
    result = ADAPTER._compile_reopened(*FIXTURE._fixture())
    receipts = []
    receipt_profile = registry._profiles[REGISTRY.CONTRACT.RECEIPT_SCHEMA]
    for reference, raw in result["artifact_assignments"]:
        if reference["artifact_schema"] == REGISTRY.CONTRACT.RECEIPT_SCHEMA:
            document = receipt_profile.validator(raw)
            receipts.append((
                document["body"]["verifier_role"],
                tuple(receipt_profile.dependency_extractor(document))))
    assert sorted(role for role, _occurrences in receipts) == [
        "assurance_composite_exact_replay",
        "assurance_composite_exact_replay",
        "dependent_exact",
        "independent_exact_replay",
        "independent_exact_replay",
        "primary_exact",
    ]
    assert all(not occurrences for role, occurrences in receipts
               if role in {"primary_exact", "dependent_exact"})
    assert all(occurrences for role, occurrences in receipts
               if role in {
                   "independent_exact_replay",
                   "assurance_composite_exact_replay"})
    member = result["verified_category_member"]
    raw = CI.canonical_bytes(member)
    assert EVIDENCE.route_name(member) == "category_factorized_v1"
    assert common.validator(raw) == member
    occurrences = common.dependency_extractor(member)
    assert len(occurrences) == 21
    assert {
        row.reference["artifact_schema"] for row in occurrences
    }.issubset(registry._profiles)
    assert (
        registry.document["registry_id"] ==
        REGISTRY.COMBINED_PROFILE_REGISTRY_ID ==
        REGISTRY.compile_lane_neutral_factorized_profile_registry_candidate(
        ).document["registry_id"])
    print(
        "solver_verifier_lane_neutral_factorized_profile_registry_test="
        "PASS immutable_base=84 factorized_receipt=1 combined=95 "
        "factorized_common=true "
        "authority=false registry_id=" + registry.document["registry_id"])


if __name__ == "__main__":
    main()
