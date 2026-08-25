#!/usr/bin/env python3
"""Focused exact-fixture controls for rank-eight group constructions."""

from __future__ import annotations

import copy

import category_l0_rank8_group_rep_constructions_candidate as CONSTRUCTIONS


def _must_reject(action, label):
    try:
        action()
    except CONSTRUCTIONS.Rank8GroupRepConstructionsRejected:
        return
    raise AssertionError(label)


def main():
    document = CONSTRUCTIONS.build_constructions()
    assert CONSTRUCTIONS.validate_constructions(document) == document
    body = document["body"]
    assert body["member_count"] == 3
    assert body["materialized_spec_count"] == 3
    assert body["general_work_items_removed_now"] == 0
    assert body["work_items_remaining_in_declared_multiplicity_free_workload"] == 42
    assert all(value is False for value in body["authorities"].values())

    expected = {
        "Rep(D20)": (11, 1, 88, 991, 73),
        "Rep(D26)": (17, 34, 106, 1399, 91),
        "Rep(Dic5)": (12, 56, 88, 991, 73),
    }
    for member in body["members"]:
        assert (
            member["workload_ordinal"], member["ring_ordinal"],
            member["fusion_nonzero_row_count"], member["F_coordinate_count"],
            member["R_coordinate_count"]) == expected[
                member["category_family"]]
        assert member["complete_scalar_F_key_universe"] is True
        assert member["complete_scalar_R_key_universe"] is True
        assert member["fresh_general_verifier_replay_required_before_identity"] is True
        assert member["general_verifier_receipt_persisted"] is False
        assert member["category_identity_minted"] is False
        assert member["matched_work_item_removed_from_search_denominator"] is False
        raw = (CONSTRUCTIONS._ROOT /
               member["spec_artifact"]["path"]).read_bytes()
        assert len(raw) == member["spec_artifact"]["byte_count"]
        assert CONSTRUCTIONS._sha256(raw) == member["spec_artifact"]["sha256"]

    changed = copy.deepcopy(document)
    changed["body"]["members"][0]["spec_artifact"]["sha256"] = "0" * 64
    _must_reject(
        lambda: CONSTRUCTIONS.validate_constructions(changed),
        "changed exact group spec binding survived")

    changed = copy.deepcopy(document)
    changed["body"]["members"][2]["category_identity_minted"] = True
    _must_reject(
        lambda: CONSTRUCTIONS.validate_constructions(changed),
        "group construction promoted itself to an identity")

    changed = copy.deepcopy(document)
    changed["body"]["member_count"] = True
    assert not CONSTRUCTIONS._validator().is_valid(changed)

    print(
        "category_l0_rank8_group_rep_constructions_candidate_test: PASS "
        "members=3 specs=3 N/F/R complete verifier_receipt=false authority=false")


if __name__ == "__main__":
    main()
