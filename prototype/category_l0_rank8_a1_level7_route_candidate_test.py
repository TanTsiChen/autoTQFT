#!/usr/bin/env python3
"""Focused controls for the rank-eight A1 level-7 structural route."""

from __future__ import annotations

import contextlib
import copy
import io
from pathlib import Path
import tempfile

import canonical_identity as CI
import category_l0_rank8_a1_level7_route_candidate as ROUTE


def _must_reject(action, label):
    try:
        action()
    except ROUTE.Rank8A1Level7RouteRejected:
        return
    raise AssertionError(label)


def main():
    document = ROUTE.build_route()
    assert ROUTE.validate_route(document) == document
    ROUTE._validator().validate(document)
    assert ROUTE.build_route() == document
    body = document["body"]
    assert body["symmetry_source"] == {
        "family": "A1",
        "level": 7,
        "rank": 8,
        "fusion_nonzero_row_count": 120,
        "based_ring_key": body["route"]["based_ring_key"],
        "fusion_rule_independently_checked": True,
    }
    comparison = body["comparison"]
    assert comparison["workload_row_count"] == 45
    assert comparison["compared_row_count"] == 45
    assert comparison["match_count"] == 1
    assert comparison["unmatched_row_count"] == 44
    matching = [row for row in comparison["rows"]
                if row["matches_a1_level7"]]
    assert matching == [{
        "workload_ordinal": 31,
        "ring_ordinal": 14,
        "based_ring_key_sha256": body["route"][
            "based_ring_key"]["sha256"],
        "matches_a1_level7": True,
    }]
    route = body["route"]
    assert route["workload_ordinal"] == 31
    assert route["ring_ordinal"] == 14
    assert route["routing_profile"] == {
        "fusion_coordinate_count": 2975,
        "nonzero_n_coordinate_count": 120,
        "pentagon_raw_row_count": 540352,
    }
    assert route["symmetry_member_materialized"] is False
    assert route["F_R_coordinates_imported"] is False
    assert route["local_verifier_executed"] is False
    assert route["matched_work_item_removed_from_search_denominator"] is False
    assert body["boundary"]["structural_route_established"] is True
    assert body["boundary"][
        "one_general_GB_target_avoidable_if_future_import_verifies"] is True
    assert body["boundary"][
        "other_categorifications_of_same_ring_not_excluded"] is True
    assert body["boundary"]["external_database_consumed"] is False
    assert all(body["authorities"][field] is False
               for field in ROUTE._FALSE_AUTHORITIES)

    implementation = body["implementation"]
    assert implementation["complete_transitive_source_closure_claimed"] is False
    assert [row["path"] for row in implementation["source_bindings"]] == list(
        ROUTE._SOURCE_PATHS)
    for row in implementation["source_bindings"]:
        raw = (ROUTE._ROOT / row["path"]).read_bytes()
        assert row["byte_count"] == len(raw)
        assert row["sha256"] == ROUTE._sha256(raw)

    bad_count = copy.deepcopy(document)
    bad_count["body"]["comparison"]["match_count"] = True
    assert not ROUTE._validator().is_valid(bad_count)
    _must_reject(
        lambda: ROUTE.validate_route(bad_count),
        "Boolean match count survived exact route validation")

    promoted = copy.deepcopy(document)
    promoted["body"]["authorities"]["general_solver_skip_authority"] = True
    _must_reject(
        lambda: ROUTE.validate_route(promoted),
        "structural route promoted itself to a solver skip")

    hidden_match = copy.deepcopy(document)
    hidden_match["body"]["comparison"]["rows"][0][
        "matches_a1_level7"] = True
    _must_reject(
        lambda: ROUTE.validate_route(hidden_match),
        "second A1 match survived exact rebuild")

    output = io.StringIO()
    with contextlib.redirect_stdout(output):
        assert ROUTE.main([]) == 0
    assert output.getvalue() == (
        "rank8 A1 level7 route: UNRUN (use --check or --output)\n")

    with tempfile.TemporaryDirectory() as parent:
        target = Path(parent) / "route.json"
        ROUTE.write_route(target, document)
        raw = target.read_bytes()
        assert raw == CI.canonical_bytes(document)
        assert CI.loads_exact_json(raw.decode("utf-8")) == document
        _must_reject(
            lambda: ROUTE.write_route(target, document),
            "rank-eight A1 route overwrote an existing artifact")

    print(
        "category_l0_rank8_a1_level7_route_candidate_test: PASS "
        "workload=45 unique_match=31/ring14 F=2975 pentagon=540352")


if __name__ == "__main__":
    main()
