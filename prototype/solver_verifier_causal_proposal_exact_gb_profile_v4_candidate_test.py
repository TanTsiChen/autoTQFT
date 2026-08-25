#!/usr/bin/env python3
"""Focused cheap controls for the fixed exact-GB profile family."""

from __future__ import annotations

import copy
import hashlib
import os

import canonical_identity as CI
import solver_verifier_causal_proposal_exact_gb_profile_v4_candidate as PROFILE


def _expect_rejected(function) -> None:
    try:
        function()
    except PROFILE.CausalProposalExactGBProfileV4Rejected:
        return
    raise AssertionError("exact-GB profile fault was accepted")


def main() -> None:
    standard, incremental = PROFILE.validate_exact_pair()
    coverage = PROFILE.profile_document(
        "exact_gb_incremental_coverage_std_v2")
    term_coverage = PROFILE.profile_document(
        "exact_gb_incremental_term_coverage_std_v3")
    batch8 = PROFILE.profile_document(
        "exact_gb_incremental_batch8_std_v4")
    batch8_mstd = PROFILE.profile_document(
        "exact_gb_incremental_batch8_mstd_v5")
    batch4_mstd = PROFILE.profile_document(
        "exact_gb_incremental_batch4_mstd_v6")
    localized_m1 = PROFILE.profile_document(
        "exact_gb_localized_m1_incremental_std_v7")
    assert tuple(PROFILE.ARMS) == (
        "exact_gb_std", "exact_gb_incremental_std_v1",
        "exact_gb_incremental_coverage_std_v2",
        "exact_gb_incremental_term_coverage_std_v3",
        "exact_gb_incremental_batch8_std_v4",
        "exact_gb_incremental_batch8_mstd_v5",
        "exact_gb_incremental_batch4_mstd_v6",
        "exact_gb_localized_m1_incremental_std_v7")
    assert standard["experimental_value"] == "std"
    assert incremental["experimental_value"] == "incremental_std_v1"
    assert coverage["experimental_value"] == "incremental_coverage_std_v2"
    assert term_coverage["experimental_value"] == (
        "incremental_term_coverage_std_v3")
    assert batch8["experimental_value"] == "incremental_batch8_std_v4"
    assert batch8_mstd["experimental_value"] == (
        "incremental_batch8_mstd_v5")
    assert batch4_mstd["experimental_value"] == (
        "incremental_batch4_mstd_v6")
    assert localized_m1["experimental_value"] == (
        "localized_m1_incremental_std_v7")
    for document in (
            standard, incremental, coverage, term_coverage, batch8,
            batch8_mstd, batch4_mstd, localized_m1):
        environment = document["solver_environment"]
        assert len(environment) == 15
        assert environment[PROFILE.PRESOLVE_CONTROL] == "1"
        assert set(environment) <= set(PROFILE.SCRUB_KEYS)
        assert all(
            document[field] is False for field in (
                "scientific_authority", "execution_authority",
                "categorifiability_authority", "category_validity_authority",
                "candidate_search_completeness_authority",
                "exact_backend_equivalence_authority",
                "category_equivalence_authority", "admission_authority",
                "release_authority", "writer_authority",
                "product_authority", "standalone_authority"))
        arm = document["arm"]
        assert PROFILE.validate_profile_document(document, arm) == document
        reference = PROFILE.profile_reference(arm)
        raw = CI.canonical_bytes(document)
        assert reference["byte_count"] == len(raw)
        assert reference["sha256"] == hashlib.sha256(raw).hexdigest()

    differences = {
        key for key in standard["solver_environment"]
        if standard["solver_environment"][key] !=
            incremental["solver_environment"][key]}
    assert differences == {PROFILE.EXACT_GB_CONTROL}
    assert {
        key for key in incremental["solver_environment"]
        if incremental["solver_environment"][key] !=
            coverage["solver_environment"][key]
    } == {PROFILE.EXACT_GB_CONTROL}
    assert {
        key for key in coverage["solver_environment"]
        if coverage["solver_environment"][key] !=
            term_coverage["solver_environment"][key]
    } == {PROFILE.EXACT_GB_CONTROL}
    assert {
        key for key in incremental["solver_environment"]
        if incremental["solver_environment"][key] !=
            batch8["solver_environment"][key]
    } == {PROFILE.EXACT_GB_CONTROL}
    assert {
        key for key in batch8["solver_environment"]
        if batch8["solver_environment"][key] !=
            batch8_mstd["solver_environment"][key]
    } == {PROFILE.EXACT_GB_CONTROL}
    assert {
        key for key in batch8_mstd["solver_environment"]
        if batch8_mstd["solver_environment"][key] !=
            batch4_mstd["solver_environment"][key]
    } == {PROFILE.EXACT_GB_CONTROL}
    assert {
        key for key in incremental["solver_environment"]
        if incremental["solver_environment"][key] !=
            localized_m1["solver_environment"][key]
    } == {PROFILE.EXACT_GB_CONTROL}

    hostile = dict(os.environ)
    for key in PROFILE.SCRUB_KEYS:
        hostile[key] = "HOSTILE"
    hostile["UNRELATED_OPERATIONAL_KEY"] = "DROP_TOO"
    built = PROFILE.build_profiled_environment(
        hostile, "exact_gb_incremental_std_v1")
    assert all(
        built[key] == value
        for key, value in incremental["solver_environment"].items())
    assert built["UNRELATED_OPERATIONAL_KEY"] == "DROP_TOO"
    assert PROFILE.validate_profiled_environment(
        built, "exact_gb_incremental_std_v1") == built
    coverage_built = PROFILE.build_profiled_environment(
        hostile, "exact_gb_incremental_coverage_std_v2")
    assert (
        PROFILE.validate_profiled_environment(
            coverage_built, "exact_gb_incremental_coverage_std_v2") ==
        coverage_built)
    term_coverage_built = PROFILE.build_profiled_environment(
        hostile, "exact_gb_incremental_term_coverage_std_v3")
    assert (
        PROFILE.validate_profiled_environment(
            term_coverage_built,
            "exact_gb_incremental_term_coverage_std_v3") ==
        term_coverage_built)
    batch8_built = PROFILE.build_profiled_environment(
        hostile, "exact_gb_incremental_batch8_std_v4")
    assert (
        PROFILE.validate_profiled_environment(
            batch8_built,
            "exact_gb_incremental_batch8_std_v4") == batch8_built)
    batch8_mstd_built = PROFILE.build_profiled_environment(
        hostile, "exact_gb_incremental_batch8_mstd_v5")
    assert (
        PROFILE.validate_profiled_environment(
            batch8_mstd_built,
            "exact_gb_incremental_batch8_mstd_v5") == batch8_mstd_built)
    batch4_mstd_built = PROFILE.build_profiled_environment(
        hostile, "exact_gb_incremental_batch4_mstd_v6")
    assert (
        PROFILE.validate_profiled_environment(
            batch4_mstd_built,
            "exact_gb_incremental_batch4_mstd_v6") == batch4_mstd_built)
    localized_m1_built = PROFILE.build_profiled_environment(
        hostile, "exact_gb_localized_m1_incremental_std_v7")
    assert (
        PROFILE.validate_profiled_environment(
            localized_m1_built,
            "exact_gb_localized_m1_incremental_std_v7") ==
        localized_m1_built)

    _expect_rejected(lambda: PROFILE.profile_document("incremental"))
    forbidden = next(
        key for key in PROFILE.SCRUB_KEYS
        if key not in incremental["solver_environment"])
    _expect_rejected(lambda: PROFILE.validate_profiled_environment(
        {**built, forbidden: "1"}, "exact_gb_incremental_std_v1"))
    mutated = copy.deepcopy(incremental)
    mutated["solver_environment"][PROFILE.PRESOLVE_CONTROL] = "0"
    _expect_rejected(lambda: PROFILE.validate_profile_document(
        mutated, "exact_gb_incremental_std_v1"))

    public_faults = (
        ("profile_document", lambda original: original("exact_gb_std")),
        (
            "validate_profile_document",
            lambda original: original(standard, "exact_gb_std"),
        ),
        ("profile_reference", lambda original: original("exact_gb_std")),
        (
            "build_profiled_environment",
            lambda original: original({}, "exact_gb_std"),
        ),
        (
            "validate_profiled_environment",
            lambda original: original(
                standard["solver_environment"], "exact_gb_std"),
        ),
        ("validate_exact_pair", lambda original: original()),
    )
    for name, invoke in public_faults:
        original = getattr(PROFILE, name)
        entered = {"value": False}

        def forged(*_args, **_kwargs):
            entered["value"] = True
            return incremental

        try:
            setattr(PROFILE, name, forged)
            _expect_rejected(lambda original=original, invoke=invoke: invoke(original))
            assert entered["value"] is False
        finally:
            setattr(PROFILE, name, original)
    PROFILE.validate_exact_pair()
    print("PASS: exact C4 Groebner profiles are fixed and authority-free")


if __name__ == "__main__":
    main()
