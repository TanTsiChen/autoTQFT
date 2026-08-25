#!/usr/bin/env python3
"""Focused 6+39 partition controls for rank-eight positive realizations."""

from __future__ import annotations

import contextlib
import copy
import io

import category_l0_rank8_group_rep_independent_c7_candidate as GROUP_C7
import category_l0_rank8_pointed_selected_scope_candidate as POINTED
import category_l0_rank8_verified_positive_workload_accounting_candidate as ACCOUNT


def _pointed():
    return {
        "scope_id": "category-l0-rank8-pointed-selected-scope-sha256-" + "1" * 64,
        "manifest_id": "closed-artifact-closure-manifest-sha256-" + "2" * 64,
        "ring_ordinals": [7, 71, 89],
        "group_isomorphism_types": ["C2xC2xC2", "C4xC2", "C8"],
        "selected_scope_class_count": 3,
        "remaining_general_realization_work_item_count": 42,
        "selected_scope_partition_established": True,
        "public_durable_reopen_passed": True,
        **dict(POINTED._FALSE_AUTHORITIES),
    }


def _group():
    return {
        "assurance_id": "category-l0-rank8-group-rep-independent-c7-sha256-" + "3" * 64,
        "manifest_id": "closed-artifact-closure-manifest-sha256-" + "4" * 64,
        "source_identity_id": "category-l0-rank8-group-rep-category-identity-sha256-" + "5" * 64,
        "member_count": 3,
        "category_families": ["Rep(D20)", "Rep(D26)", "Rep(Dic5)"],
        "based_ring_automorphism_orders": [4, 6, 4],
        "joint_replay_count": 3,
        "invariant_candidate_count": 28,
        "all_independent_sp2_envelopes_agreed": True,
        "public_durable_reopen_passed": True,
        **dict(GROUP_C7._FALSE_AUTHORITIES),
    }


def _rejects(action, label):
    try:
        action()
    except ACCOUNT.Rank8VerifiedPositiveWorkloadAccountingRejected:
        return
    raise AssertionError("rank8 workload accounting accepted " + label)


def main():
    stream = io.StringIO()
    with contextlib.redirect_stdout(stream):
        assert ACCOUNT.main([]) == 0
    assert stream.getvalue() == (
        "rank8 verified-positive workload accounting: UNRUN (Python API only)\n")

    pointed = _pointed()
    group = _group()
    document = ACCOUNT.build(pointed, group)
    body = document["body"]
    assert body["input_work_item_count"] == 45
    assert body["resolved_work_item_count"] == 6
    assert body["remaining_work_item_count"] == 39
    assert [row["workload_ordinal"] for row in body["resolved_rows"]] == [
        1, 2, 3, 11, 12, 17]
    assert [row["workload_ordinal"] for row in body["remaining_rows"]] == [
        ordinal for ordinal in range(1, 46)
        if ordinal not in {1, 2, 3, 11, 12, 17}]
    assert [row["realization_label"] for row in body["resolved_rows"]] == [
        "C2xC2xC2", "C4xC2", "C8", "Rep(D20)", "Rep(Dic5)", "Rep(D26)"]
    assert all(row["solver_skip_activated"] is False
               for row in body["resolved_rows"])
    assert all(value is False for value in body["authorities"].values())
    assert ACCOUNT.validate(document, pointed, group) == document

    wrong_order = copy.deepcopy(group)
    wrong_order["category_families"] = list(reversed(
        wrong_order["category_families"]))
    _rejects(lambda: ACCOUNT.build(pointed, wrong_order),
             "a reordered group assurance cohort")
    promoted = copy.deepcopy(document)
    promoted["body"]["authorities"]["general_solver_skip_authority"] = True
    _rejects(lambda: ACCOUNT.validate(promoted, pointed, group),
             "solver-skip authority")
    bool_count = copy.deepcopy(document)
    bool_count["body"]["resolved_work_item_count"] = True
    _rejects(lambda: ACCOUNT.validate(bool_count, pointed, group),
             "bool as a count")
    missing = copy.deepcopy(pointed)
    missing["ring_ordinals"] = [7, 71, 34]
    _rejects(lambda: ACCOUNT.build(missing, group),
             "an overlapping or changed pointed row")

    calls = []
    def pointed_reopen(*arguments):
        calls.append(("pointed", arguments))
        return pointed
    def group_reopen(*arguments):
        calls.append(("group", arguments))
        return group
    route = ACCOUNT._bind_archived_builder(pointed_reopen, group_reopen)
    rebuilt = route(tuple(range(10)), tuple(range(8)))
    assert rebuilt == document
    assert [kind for kind, _arguments in calls] == ["pointed", "group"]
    _rejects(lambda: route(tuple(range(9)), tuple(range(8))),
             "an incomplete pointed archive argument set")

    print(
        "category_l0_rank8_verified_positive_workload_accounting_candidate_test: "
        "PASS input=45 resolved=6 remaining=39 pointed=3 group=3 "
        "solver_skip=false authority=false")


if __name__ == "__main__":
    main()
