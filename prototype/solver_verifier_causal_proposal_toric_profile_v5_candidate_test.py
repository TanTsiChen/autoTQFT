#!/usr/bin/env python3
"""Focused cheap controls for the fixed full-determinant toric profile."""

from __future__ import annotations

import copy
import hashlib
import os

import canonical_identity as CI
import solver_verifier_causal_proposal_toric_profile_v5_candidate as PROFILE


def _expect_rejected(function) -> None:
    try:
        function()
    except PROFILE.CausalProposalToricProfileV5Rejected:
        return
    raise AssertionError("toric profile fault was accepted")


def main() -> None:
    baseline, toric = PROFILE.validate_toric_successor()
    bounded_baseline, bounded = PROFILE.validate_toric_successor(
        PROFILE.BOUNDED_ARM)
    assert bounded_baseline == baseline
    assert tuple(PROFILE.ARMS) == (PROFILE.ARM, PROFILE.BOUNDED_ARM)
    assert toric == PROFILE.profile_document(PROFILE.ARM)
    assert bounded == PROFILE.profile_document(PROFILE.BOUNDED_ARM)
    assert toric["experimental_control"] == (
        PROFILE.FULL_DETERMINANT_CONTROL)
    assert toric["experimental_value"] == "1"
    assert toric["fixed_exact_gb_value"] == PROFILE.FALLBACK_STRATEGY
    assert toric["fixed_toric_branch_value"] == "12"
    assert toric["fixed_toric_exact_probe_value"] == "0"
    environment = toric["solver_environment"]
    assert len(environment) == 18
    assert environment[PROFILE.PRESOLVE_CONTROL] == "1"
    assert environment[PROFILE.EXACT_GB_CONTROL] == PROFILE.FALLBACK_STRATEGY
    differences = {
        key
        for key in set(baseline["solver_environment"]) | set(environment)
        if baseline["solver_environment"].get(key) != environment.get(key)
    }
    assert differences == {
        PROFILE.FULL_DETERMINANT_CONTROL,
        PROFILE.BRANCH_VARIABLE_CONTROL,
        PROFILE.EXACT_PROBE_CONTROL,
    }
    bounded_environment = bounded["solver_environment"]
    assert len(bounded_environment) == 19
    assert bounded_environment[PROFILE.BOUNDED_STAGE_CONTROL] == "900"
    assert bounded["fixed_bounded_stage_control"] == (
        PROFILE.BOUNDED_STAGE_CONTROL)
    assert bounded["fixed_bounded_stage_value"] == "900"
    assert {
        key
        for key in set(environment) | set(bounded_environment)
        if environment.get(key) != bounded_environment.get(key)
    } == {PROFILE.BOUNDED_STAGE_CONTROL}
    assert all(
        document[field] is False
        for document in (toric, bounded)
        for field in (
            "scientific_authority", "execution_authority",
            "categorifiability_authority", "category_validity_authority",
            "candidate_search_completeness_authority",
            "toric_certificate_qualification_authority",
            "exact_backend_equivalence_authority",
            "category_equivalence_authority", "admission_authority",
            "release_authority", "writer_authority", "product_authority",
            "standalone_authority"))
    for arm, document in (
            (PROFILE.ARM, toric), (PROFILE.BOUNDED_ARM, bounded)):
        reference = PROFILE.profile_reference(arm)
        raw = CI.canonical_bytes(document)
        assert reference["byte_count"] == len(raw)
        assert reference["sha256"] == hashlib.sha256(raw).hexdigest()
    assert PROFILE.profile_reference(PROFILE.ARM)["sha256"] == (
        "43bb096e31d49327ab190170f1b2cafeea228807956168a3032f07098e82340c")

    hostile = dict(os.environ)
    for key in PROFILE.SCRUB_KEYS:
        hostile[key] = "HOSTILE"
    hostile["UNRELATED_OPERATIONAL_KEY"] = "RETAIN"
    built = PROFILE.build_profiled_environment(hostile, PROFILE.ARM)
    assert built["UNRELATED_OPERATIONAL_KEY"] == "RETAIN"
    assert PROFILE.validate_profiled_environment(built, PROFILE.ARM) == built
    forbidden = next(
        key for key in PROFILE.SCRUB_KEYS if key not in environment)
    _expect_rejected(lambda: PROFILE.validate_profiled_environment(
        {**built, forbidden: "1"}, PROFILE.ARM))
    mutated = copy.deepcopy(toric)
    mutated["solver_environment"][PROFILE.BRANCH_VARIABLE_CONTROL] = "11"
    _expect_rejected(lambda: PROFILE.validate_profile_document(
        mutated, PROFILE.ARM))
    _expect_rejected(lambda: PROFILE.profile_document("toric"))

    bounded_built = PROFILE.build_profiled_environment(
        hostile, PROFILE.BOUNDED_ARM)
    assert bounded_built[PROFILE.BOUNDED_STAGE_CONTROL] == "900"
    assert PROFILE.validate_profiled_environment(
        bounded_built, PROFILE.BOUNDED_ARM) == bounded_built
    _expect_rejected(lambda: PROFILE.validate_profiled_environment(
        built, PROFILE.BOUNDED_ARM))

    public_faults = (
        ("profile_document", lambda original: original(PROFILE.ARM)),
        (
            "validate_profile_document",
            lambda original: original(toric, PROFILE.ARM),
        ),
        ("profile_reference", lambda original: original(PROFILE.ARM)),
        (
            "build_profiled_environment",
            lambda original: original({}, PROFILE.ARM),
        ),
        (
            "validate_profiled_environment",
            lambda original: original(environment, PROFILE.ARM),
        ),
        ("validate_toric_successor", lambda original: original()),
    )
    for name, invoke in public_faults:
        original = getattr(PROFILE, name)
        entered = {"value": False}

        def forged(*_args, **_kwargs):
            entered["value"] = True
            return toric

        try:
            setattr(PROFILE, name, forged)
            _expect_rejected(
                lambda original=original, invoke=invoke: invoke(original))
            assert entered["value"] is False
        finally:
            setattr(PROFILE, name, original)
    PROFILE.validate_toric_successor()
    PROFILE.validate_toric_successor(PROFILE.BOUNDED_ARM)
    print("PASS: toric profiles are fixed, bounded, and authority-free")


if __name__ == "__main__":
    main()
