#!/usr/bin/env python3
"""Cheap controls for the exact proposer-v2 solver profile."""

from __future__ import annotations

import copy

import braided_campaign as BRAIDED
import production_specs as PRODUCTION
import solver_verifier_causal_proposal_profile_v2_candidate as PROFILE


def _must_fail(action):
    try:
        action()
    except PROFILE.CausalProposalProfileRejected:
        return
    raise AssertionError("malformed proposer-v2 profile was accepted")


def main():
    expected = dict(PRODUCTION.SOLVER_ENVIRONMENT)
    assert expected == BRAIDED.FROZEN_SOLVER_ENVIRONMENT
    assert len(expected) == 14

    poisoned = {
        "JULIA_BIN": "/portable/julia",
        "JULIA_VERIFY_PROJECT": "/portable/project",
        "UNRELATED_OPERATIONAL_CONTROL": "retained",
    }
    for key in PROFILE._SCRUB_KEYS:
        poisoned[key] = "ambient-forged-value"
    clean = PROFILE.build_profiled_environment(poisoned)
    PROFILE.validate_profiled_environment(clean)
    assert {key: clean[key] for key in expected} == expected
    assert clean["UNRELATED_OPERATIONAL_CONTROL"] == "retained"
    assert clean["JULIA_BIN"] == "/portable/julia"
    assert clean["JULIA_VERIFY_PROJECT"] == "/portable/project"
    forbidden = set(PROFILE._SCRUB_KEYS) - set(expected)
    assert not forbidden.intersection(clean)

    document = PROFILE.profile_document()
    PROFILE.validate_profile_document(document)
    assert document["ambient_scrub_precedes_exact_profile_install"] is True
    assert document["source_blind"] is True
    assert document["solver_executed"] is False
    assert document["verifier_executed"] is False
    assert all(
        document[field] is False for field in PROFILE._FALSE_AUTHORITY_FIELDS)

    changed = copy.deepcopy(document)
    changed["solver_environment"]["AUTOTQFT_PENTAGON_PRESOLVE"] = "0"
    _must_fail(lambda: PROFILE.validate_profile_document(changed))
    changed = dict(clean)
    changed["AUTOTQFT_PENTAGON_PRESOLVE"] = "0"
    _must_fail(lambda: PROFILE.validate_profiled_environment(changed))
    changed = dict(clean)
    changed["KAC_ARCHIVE"] = "/forged/source"
    _must_fail(lambda: PROFILE.validate_profiled_environment(changed))
    _must_fail(lambda: PROFILE.build_profiled_environment({"x": True}))

    saved_scrub = PROFILE._SCRUB_KEYS
    saved_profile = PROFILE._PROFILE_ITEMS
    try:
        PROFILE._SCRUB_KEYS = ()
        PROFILE._PROFILE_ITEMS = ()
        frozen = PROFILE.build_profiled_environment(poisoned)
        PROFILE.validate_profiled_environment(frozen)
        assert {key: frozen[key] for key in expected} == expected
        assert not forbidden.intersection(frozen)
    finally:
        PROFILE._SCRUB_KEYS = saved_scrub
        PROFILE._PROFILE_ITEMS = saved_profile

    print(
        "solver_verifier_causal_proposal_profile_v2_candidate_test: PASS "
        "profile=14 scrubbed=%d authority=false" % len(PROFILE._SCRUB_KEYS))


if __name__ == "__main__":
    main()
