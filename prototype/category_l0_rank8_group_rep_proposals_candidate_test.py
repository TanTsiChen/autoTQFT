#!/usr/bin/env python3
"""Focused exact controls for rank-eight group-representation proposals."""

from __future__ import annotations

import copy

import canonical_identity as CI
import category_l0_rank8_group_rep_constructions_candidate as CONSTRUCTIONS
import category_l0_rank8_group_rep_proposals_candidate as PROPOSALS
import category_l0_rank8_pointed_construction_candidate as WORKLOAD
import db_schema as DBS


EXPECTED = {
    "Rep(D20)": {
        "workload": 11, "ring": 1, "N": 88, "F": 991, "R": 73,
        "isomorphisms": 4,
        "input_sha256": (
            "9c791abef184066ea08072ae2e9af09fa1b0470ddbc09262771d1d40d87c5bd8"),
        "proposal_bytes": 31232,
        "proposal_sha256": (
            "4147ce37b49ee0ba56796fac893bdba61bfddeecee42c132d71f15abd49ae7ad"),
        "mapping": {
            "x00": "1", "x01": "8", "x10": "2", "x11": "3",
            "r1": "4", "r2": "6", "r3": "5", "r4": "7",
        },
    },
    "Rep(D26)": {
        "workload": 17, "ring": 34, "N": 106, "F": 1399, "R": 91,
        "isomorphisms": 6,
        "input_sha256": (
            "1e1db849f51325a6aad23f972d0e48f230d27560394fd4a6e1327c23ee832320"),
        "proposal_bytes": 43302,
        "proposal_sha256": (
            "03b73319ac89a271b06cdacff34b062199609f52928b03394afa48351367d15c"),
        "mapping": {
            "1": "1", "e": "2", "r1": "3", "r2": "8",
            "r3": "4", "r4": "7", "r5": "5", "r6": "6",
        },
    },
    "Rep(Dic5)": {
        "workload": 12, "ring": 56, "N": 88, "F": 991, "R": 73,
        "isomorphisms": 4,
        "input_sha256": (
            "8dd691826977f593dc8a8ad698639d11806419e21e312c822d1e7018209349e6"),
        "proposal_bytes": 43274,
        "proposal_sha256": (
            "20dceeee36bcb4f3cd99292334ed5325cfdd2859836989e5329e951c3382dfab"),
        "mapping": {
            "x0": "1", "x1": "7", "x2": "2", "x3": "8",
            "r1": "3", "r2": "6", "r3": "5", "r4": "4",
        },
    },
}


def _must_reject(action, label):
    try:
        action()
    except PROPOSALS.Rank8GroupRepProposalRejected:
        return
    raise AssertionError(label)


def _inverse_coordinates(coordinates, mapping, arity):
    inverse = {target: source for source, target in mapping.items()}
    assert len(inverse) == len(mapping)
    result = {}
    for key, value in coordinates.items():
        parts = key.split("|")
        assert len(parts) == arity
        source_key = "|".join(inverse[part] for part in parts)
        assert source_key not in result
        result[source_key] = copy.deepcopy(value)
    return result


def main():
    routed = PROPOSALS.routed_inputs()
    assert [family for family, _raw in routed] == list(PROPOSALS._EXPECTED_ORDER)
    proposal_ids = []
    for family, input_raw in routed:
        expected = EXPECTED[family]
        document = PROPOSALS.build_proposal(input_raw)
        assert PROPOSALS.validate_proposal(
            document, input_raw=input_raw) == document
        proposal_ids.append(document["proposal_id"])
        body = document["body"]
        assert body["input"]["workload_ordinal"] == expected["workload"]
        assert body["input"]["ring_ordinal"] == expected["ring"]
        assert body["input"]["sha256"] == expected["input_sha256"]
        assert body["source_fixture"]["category_family"] == family
        assert body["relabeling"]["isomorphism_count"] == expected[
            "isomorphisms"]
        mapping = {
            row["source"]: row["target"]
            for row in body["relabeling"]["source_to_target"]}
        assert mapping == expected["mapping"]
        spec = body["proposal"]["spec"]
        DBS.validate_spec_v3(spec)
        assert len(spec["N"]) == expected["N"]
        assert len(spec["F"]) == expected["F"]
        assert len(spec["R"]) == expected["R"]
        assert body["proposal"]["byte_count"] == expected["proposal_bytes"]
        assert body["proposal"]["sha256"] == expected["proposal_sha256"]
        assert spec["labels"] == [str(index) for index in range(1, 9)]
        assert spec["unit"] == "1"
        assert spec["F"] and spec["R"]

        source, _source_raw = CONSTRUCTIONS._parse_fixture(
            CONSTRUCTIONS._EXPECTED[family])
        assert _inverse_coordinates(spec["F"], mapping, 6) == source["F"]
        assert _inverse_coordinates(spec["R"], mapping, 3) == source["R"]
        assert sorted(CI.canonical_bytes(value) for value in spec["F"].values()) == (
            sorted(CI.canonical_bytes(value) for value in source["F"].values()))
        assert sorted(CI.canonical_bytes(value) for value in spec["R"].values()) == (
            sorted(CI.canonical_bytes(value) for value in source["R"].values()))
        assert body["boundary"] == {
            "source_blind_exact_N_route": True,
            "untrusted_complete_presentation": True,
            "fresh_attempt_archive_required": True,
            "fresh_general_verifier_required": True,
            "fresh_category_identity_required": True,
            "general_search_item_removed": False,
        }
        assert all(value is False for value in body["authorities"].values())

        changed = copy.deepcopy(document)
        changed["body"]["proposal"]["spec"]["F"].pop(
            next(iter(changed["body"]["proposal"]["spec"]["F"])))
        _must_reject(
            lambda: PROPOSALS.validate_proposal(changed, input_raw=input_raw),
            family + " missing F coordinate survived")

        changed = copy.deepcopy(document)
        changed["body"]["relabeling"]["source_to_target"][1]["target"] = "1"
        _must_reject(
            lambda: PROPOSALS.validate_proposal(changed, input_raw=input_raw),
            family + " relabeling mutation survived")

        assert not PROPOSALS._validator().is_valid({
            **document,
            "body": {
                **body,
                "proposal": {
                    **body["proposal"],
                    "F_coordinate_count": True,
                },
            },
        })

    assert len(set(proposal_ids)) == 3

    workload, _raw = WORKLOAD._load_workload(PROPOSALS._WORKLOAD_PATH)
    unrelated = next(
        row for row in workload["body"]["rows"]
        if row["workload_ordinal"] not in {11, 12, 17})
    _must_reject(
        lambda: PROPOSALS.build_proposal(
            CI.canonical_bytes(unrelated["solver_spec"])),
        "unrouted rank-eight input survived")
    _must_reject(
        lambda: PROPOSALS.build_proposal(routed[0][1] + b"\n"),
        "newline-framed input survived")

    print(
        "category_l0_rank8_group_rep_proposals_candidate_test: PASS "
        "members=3 N=282 F=3381 R=237 isomorphisms=4+6+4 "
        "source_blind=true fresh_verifier_required=true authority=false")


if __name__ == "__main__":
    main()
