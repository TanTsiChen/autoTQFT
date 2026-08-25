#!/usr/bin/env python3
"""Focused 7+38 accounting controls for the rank-eight workload."""

from __future__ import annotations

import contextlib
import copy
import io

import category_l0_rank8_a1_level7_independent_c7_candidate as A1_C7
import category_l0_rank8_a1_level7_verified_positive_workload_accounting_candidate as ACCOUNT
import category_l0_rank8_verified_positive_workload_accounting_candidate_test as BASE_FIXTURE


def _a1():
    return {
        "assurance_id": A1_C7.ID_PREFIX + "1" * 64,
        "manifest_id": "closed-artifact-closure-manifest-sha256-" + "2" * 64,
        "source_identity_id": (
            "category-l0-rank8-a1-level7-category-identity-sha256-" +
            "3" * 64),
        "member_count": 1,
        "source": "A1_LEVEL_7",
        "workload_ordinal": 31,
        "ring_ordinal": 14,
        "based_ring_automorphism_order": 8,
        "joint_replay_count": 1,
        "invariant_candidate_count": 16,
        "all_independent_sp2_envelopes_agreed": True,
        "public_durable_reopen_passed": True,
        **dict(A1_C7._FALSE_AUTHORITIES),
    }


def _rejects(action, label):
    try:
        action()
    except ACCOUNT.Rank8A1Level7WorkloadAccountingRejected:
        return
    raise AssertionError("rank8 7+38 accounting accepted " + label)


def main():
    stream = io.StringIO()
    with contextlib.redirect_stdout(stream):
        assert ACCOUNT.main([]) == 0
    assert stream.getvalue() == (
        "rank8 A1 level7 7+38 workload accounting: UNRUN "
        "(Python API only)\n")

    pointed = BASE_FIXTURE._pointed()
    group = BASE_FIXTURE._group()
    a1 = _a1()
    document = ACCOUNT.build(pointed, group, a1)
    body = document["body"]
    assert body["input_work_item_count"] == 45
    assert body["resolved_work_item_count"] == 7
    assert body["remaining_work_item_count"] == 38
    assert body["predecessor_accounting"]["resolved_work_item_count"] == 6
    assert [row["workload_ordinal"] for row in body["resolved_rows"]] == [
        1, 2, 3, 11, 12, 17, 31]
    assert [row["workload_ordinal"] for row in body["remaining_rows"]] == [
        ordinal for ordinal in range(1, 46)
        if ordinal not in {1, 2, 3, 11, 12, 17, 31}]
    a1_row = body["resolved_rows"][-1]
    assert a1_row["ring_ordinal"] == 14
    assert a1_row["resolution_route"] == "A1_LEVEL7_SYMMETRY_C7"
    assert a1_row["realization_label"] == "A1_LEVEL_7"
    assert a1_row["solver_skip_activated"] is False
    assert all(value is False for value in body["authorities"].values())
    assert ACCOUNT.validate(document, pointed, group, a1) == document
    assert len(body["implementation"]["source_bindings"]) == 13
    for binding in body["implementation"]["source_bindings"]:
        raw = (ACCOUNT._ROOT / binding["path"]).read_bytes()
        assert binding == {
            "path": binding["path"],
            "byte_count": len(raw),
            "sha256": ACCOUNT._sha256(raw),
        }

    changed = copy.deepcopy(a1)
    changed["workload_ordinal"] = 30
    _rejects(
        lambda: ACCOUNT.build(pointed, group, changed),
        "a changed A1 workload ordinal")
    changed = copy.deepcopy(a1)
    changed["category_identity_authority"] = True
    _rejects(
        lambda: ACCOUNT.build(pointed, group, changed),
        "A1 category identity authority")
    changed = copy.deepcopy(document)
    changed["body"]["resolved_work_item_count"] = True
    _rejects(
        lambda: ACCOUNT.validate(changed, pointed, group, a1),
        "bool as resolved count")
    changed = copy.deepcopy(document)
    changed["body"]["authorities"]["general_solver_skip_authority"] = True
    _rejects(
        lambda: ACCOUNT.validate(changed, pointed, group, a1),
        "solver-skip authority")

    calls = []

    def pointed_reopen(*arguments):
        calls.append(("pointed", arguments))
        return pointed

    def group_reopen(*arguments):
        calls.append(("group", arguments))
        return group

    def a1_reopen(*arguments):
        calls.append(("a1", arguments))
        return a1

    route = ACCOUNT._bind_archived_builder(
        pointed_reopen, group_reopen, a1_reopen)
    assert route(tuple(range(10)), tuple(range(8)), tuple(range(8))) == document
    assert [kind for kind, _arguments in calls] == ["pointed", "group", "a1"]
    _rejects(
        lambda: route(tuple(range(10)), tuple(range(8)), tuple(range(7))),
        "an incomplete A1 archive argument set")

    print(
        "category_l0_rank8_a1_level7_verified_positive_workload_"
        "accounting_candidate_test: PASS input=45 resolved=7 remaining=38 "
        "pointed=3 group=3 a1=1 solver_skip=false authority=false")


if __name__ == "__main__":
    main()
