#!/usr/bin/env python3
"""Focused route-coherence tests for the common member successor."""

from __future__ import annotations

import copy

import canonical_identity as CI
import solver_verifier_lane_neutral_evidence_profile_test as BASE_FIXTURE
import solver_verifier_lane_neutral_multi_route_evidence_profile as PROFILE
import solver_verifier_lane_neutral_verified_category as COMMON
import theory_factorized_braided_verified_category_adapter as FACTORIZED
import theory_factorized_braided_verified_category_adapter_test as FACT_FIXTURE


def _must_reject(action, label):
    try:
        action()
    except PROFILE.LaneNeutralMultiRouteEvidenceRejected:
        return
    raise AssertionError("multi-route evidence accepted " + label)


def _factorized_member():
    state = FACT_FIXTURE._fixture()
    result = FACTORIZED._compile_reopened(*state)
    return result["verified_category_member"]


def _factorized_sibling_member():
    member = copy.deepcopy(_factorized_member())
    schemas = PROFILE._ROUTES["category_factorized_sibling_v1"]["schemas"]
    for field in PROFILE._SOURCE_FIELDS:
        member["body"][field]["artifact_schema"] = schemas[field]
    member["body"]["source_member_key"] = "factorized-braided-sibling/test"
    member["member_id"] = COMMON._content_id(member["body"])
    COMMON.validate_member(member)
    return member


def main():
    causal = BASE_FIXTURE.member_for_lane("category_coordinates")
    symmetry = BASE_FIXTURE.member_for_lane("symmetry_coordinates")
    factorized = _factorized_member()
    sibling = _factorized_sibling_member()
    fixtures = {
        "category_causal_v1": causal,
        "category_factorized_v1": factorized,
        "category_factorized_sibling_v1": sibling,
        "symmetry_a1_v1": symmetry,
    }
    for route, member in fixtures.items():
        raw = CI.canonical_bytes(member)
        assert PROFILE.loads_member(raw) == member
        assert PROFILE.route_name(member) == route
        occurrences = PROFILE.member_occurrences(member)
        assert len(occurrences) == 21
        assert len({
            (row.role, row.occurrence) for row in occurrences}) == 21
        assert tuple(
            row.reference["artifact_schema"]
            for row in occurrences if row.role == "lane_origin_support") == (
                PROFILE.PROPOSAL.ORIGIN_SCHEMA,
                PROFILE.PROPOSAL.ORIGIN_SCHEMA)
        for consumer in PROFILE.REGISTERED_CONSUMERS:
            assert PROFILE.consumer_occurrences(
                consumer, member) == occurrences

    all_routes = PROFILE.member_artifact_profile()
    for member in fixtures.values():
        raw = CI.canonical_bytes(member)
        assert all_routes.validator(raw) == member
        assert all_routes.dependency_extractor(member) == (
            PROFILE.member_occurrences(member))
    category = PROFILE.member_artifact_profile((
        "category_causal_v1", "category_factorized_sibling_v1",
        "category_factorized_v1"))
    assert category.validator(CI.canonical_bytes(causal)) == causal
    assert category.validator(CI.canonical_bytes(factorized)) == factorized
    assert category.validator(CI.canonical_bytes(sibling)) == sibling
    _must_reject(
        lambda: category.validator(CI.canonical_bytes(symmetry)),
        "a symmetry member in the category profile")
    rules = dict(category.dependency_rules)
    for field in PROFILE._SOURCE_FIELDS:
        assert rules["lane_" + field] == tuple(sorted({
            PROFILE._ROUTES[route]["schemas"][field]
            for route in (
                "category_causal_v1", "category_factorized_sibling_v1",
                "category_factorized_v1")
        }))

    crossed = copy.deepcopy(factorized)
    crossed["body"]["identity_assurance"] = copy.deepcopy(
        causal["body"]["identity_assurance"])
    crossed["member_id"] = COMMON._content_id(crossed["body"])
    COMMON.validate_member(crossed)
    _must_reject(
        lambda: PROFILE.route_name(crossed),
        "one causal identity root spliced into the factorized route")
    crossed = copy.deepcopy(causal)
    crossed["body"]["local_validity_assurance"] = copy.deepcopy(
        factorized["body"]["local_validity_assurance"])
    crossed["member_id"] = COMMON._content_id(crossed["body"])
    COMMON.validate_member(crossed)
    _must_reject(
        lambda: PROFILE.member_occurrences(crossed),
        "one factorized C6 root spliced into the causal route")
    _must_reject(
        lambda: PROFILE.member_artifact_profile(()),
        "an empty route selection")
    _must_reject(
        lambda: PROFILE.member_artifact_profile(("unknown",)),
        "an unknown route")
    _must_reject(
        lambda: PROFILE.consumer_occurrences("unknown", factorized),
        "an unknown consumer")

    print(
        "solver_verifier_lane_neutral_multi_route_evidence_profile_test="
        "PASS routes=4 category_routes=3 coherent_roots=true "
        "dependencies=21 authority=false")


if __name__ == "__main__":
    main()
