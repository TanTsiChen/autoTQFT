#!/usr/bin/env python3
"""Focused exact-count tests for the scalar fusion structural profiler."""

from __future__ import annotations

import copy
import json
import os

import causal_discovery_scalar_fusion_structural_profile as PROFILE


HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)


def _spec(ring_id, row):
    labels = [str(index) for index in range(1, row["rank"] + 1)]
    return {
        "schema": "spec@v3",
        "indexing": "scalar@v1",
        "ring": ring_id,
        "cat": "",
        "labels": labels,
        "unit": "1",
        "N": row["N"],
        "F": {},
        "R": {},
        "unrecognised": [],
        "multiplicity_free": True,
    }


def _load_rank(rank):
    path = os.path.join(REPO, "rings", "rings_rank%d.json" % rank)
    with open(path, "r", encoding="utf-8") as handle:
        return json.load(handle)["replay"]["rings"]


def _must_fail(action):
    try:
        action()
    except PROFILE.ScalarFusionStructuralProfileRejected:
        return
    raise AssertionError("malformed structural-profile input was accepted")


def main():
    rank4_expected = [
        (16, 27, 6, 1024, 256),
        (20, 71, 10, 2848, 928),
        (24, 163, 14, 7424, 4128),
        (22, 99, 12, 4666, 1478),
        (30, 335, 20, 16886, 12649),
        (25, 161, 15, 7921, 3364),
        (16, 27, 6, 1024, 256),
        (24, 163, 14, 7424, 4128),
        (18, 47, 8, 1872, 540),
        (19, 63, 9, 2683, 922),
    ]
    rank5_expected = [
        (28, 106, 5840, 1408),
        (29, 128, 7589, 2137),
        (35, 238, 14411, 4641),
        (39, 330, 24459, 7601),
        (45, 664, 50381, 34577),
        (43, 566, 41675, 26337),
        (48, 910, 68104, 68760),
        (37, 250, 18725, 4279),
        (55, 1180, 102091, 87308),
        (53, 914, 83237, 46267),
        (28, 106, 5840, 1408),
        (48, 910, 68104, 68760),
        (35, 238, 14411, 4641),
        (43, 566, 41675, 26337),
        (29, 128, 7589, 2137),
        (25, 64, 3125, 625),
    ]

    rank4_profiles = [
        PROFILE.profile_spec(_spec("R4_%03d" % ordinal, row))
        for ordinal, row in enumerate(_load_rank(4), 1)]
    assert [
        (
            profile["nonzero_n_coordinate_count"],
            profile["fusion_coordinate_count"],
            profile["gauge_character_rank"],
            profile["pentagon_raw_row_count"],
            profile["pentagon_structurally_nonzero_rhs_term_count"],
        )
        for profile in rank4_profiles
    ] == rank4_expected

    rank5_profiles = [
        PROFILE.profile_spec(_spec("R5_%03d" % ordinal, row))
        for ordinal, row in enumerate(_load_rank(5), 1)]
    assert [
        (
            profile["nonzero_n_coordinate_count"],
            profile["fusion_coordinate_count"],
            profile["pentagon_raw_row_count"],
            profile["pentagon_structurally_nonzero_rhs_term_count"],
        )
        for profile in rank5_profiles
    ] == rank5_expected

    expected_false = {
        "solver_executed", "verifier_executed",
        "candidate_search_completeness_authority",
        "categorifiability_authority", "category_validity_authority",
        "category_equivalence_authority", "admission_authority",
        "release_authority", "writer_authority", "product_authority",
    }
    for profile in rank4_profiles + rank5_profiles:
        assert profile["operational_routing_input_only"] is True
        assert all(profile[field] is False for field in expected_false)

    base = _spec("R4_001", _load_rank(4)[0])
    for mutation in (
            lambda value: value.update({"F": {"x": "1"}}),
            lambda value: value.update({"multiplicity_free": False}),
            lambda value: value["N"].append(copy.deepcopy(value["N"][0])),
            lambda value: value["N"][0].__setitem__(3, True)):
        changed = copy.deepcopy(base)
        mutation(changed)
        _must_fail(lambda changed=changed: PROFILE.profile_spec(changed))

    print(
        "causal_discovery_scalar_fusion_structural_profile_test: PASS "
        "rank4=10 rank5=16 authority=false")


if __name__ == "__main__":
    main()
