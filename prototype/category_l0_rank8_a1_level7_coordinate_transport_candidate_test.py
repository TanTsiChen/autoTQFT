#!/usr/bin/env python3
"""Focused exact controls for the A1 level-7 rank-eight transport."""

from __future__ import annotations

import copy

import canonical_identity as CI
import category_l0_rank8_a1_level7_coordinate_transport_candidate as T
import db_schema as DBS
import symmetry_a1_s1 as A1


def _must_reject(action, label):
    try:
        action()
    except T.Rank8A1Level7CoordinateTransportRejected:
        return
    raise AssertionError(label)


def main():
    primary = A1.generate_primary(7)
    primary_raw = CI.canonical_bytes(primary) + b"\n"
    assert len(primary_raw) == 250613
    assert T._sha256(primary_raw) == (
        "8ca9ebd53dfdca9fe470cc1b288fb51036ed5f6945877d1cad23bd6142fb910d")
    document = T.build_transport(primary_raw)
    assert T.validate_transport(document, primary_raw=primary_raw) == document
    body = document["body"]
    assert body["route"]["workload_ordinal"] == 31
    assert body["route"]["ring_ordinal"] == 14
    assert body["relabeling"]["isomorphism_count"] == 1
    assert body["relabeling"]["source_to_target"] == [
        {"source": source, "target": T.EXPECTED_SOURCE_TO_TARGET[source]}
        for source in [str(index) for index in range(8)]]
    spec = body["transport"]["transported_spec"]
    DBS.validate_spec_v3(spec)
    assert len(spec["N"]) == 120
    assert len(spec["F"]) == 2975
    assert len(spec["R"]) == 105
    assert spec["ring"] == "L0_R8_014"
    assert spec["labels"] == [str(index) for index in range(1, 9)]
    assert spec["unit"] == "1"
    assert body["transport"]["transported_spec_byte_count"] == 249906
    assert body["transport"]["transported_spec_sha256"] == (
        "71c52a3adb03a63b22ff63b8a5c054ca767ce5008a90266c12c75972a537962d")
    assert body["transport"]["coordinate_values_changed"] is False
    assert body["boundary"]["general_search_item_removed"] is False
    assert all(value is False for value in body["authorities"].values())

    source_values = sorted(
        CI.canonical_bytes(value) for value in primary["spec"]["F"].values())
    target_values = sorted(
        CI.canonical_bytes(value) for value in spec["F"].values())
    assert source_values == target_values
    source_r_values = sorted(
        CI.canonical_bytes(value) for value in primary["spec"]["R"].values())
    target_r_values = sorted(
        CI.canonical_bytes(value) for value in spec["R"].values())
    assert source_r_values == target_r_values
    inverse = {
        target: source
        for source, target in T.EXPECTED_SOURCE_TO_TARGET.items()}
    assert T._transport_coordinates(spec["F"], inverse, 6, "inverse F") == (
        primary["spec"]["F"])
    assert T._transport_coordinates(spec["R"], inverse, 3, "inverse R") == (
        primary["spec"]["R"])

    changed = copy.deepcopy(document)
    changed["body"]["transport"]["transported_spec"]["F"].pop(
        next(iter(changed["body"]["transport"]["transported_spec"]["F"])))
    _must_reject(
        lambda: T.validate_transport(changed, primary_raw=primary_raw),
        "missing transported F coordinate survived")

    changed = copy.deepcopy(document)
    changed["body"]["relabeling"]["source_to_target"][1]["target"] = "4"
    _must_reject(
        lambda: T.validate_transport(changed, primary_raw=primary_raw),
        "changed unique relabeling survived")

    changed = copy.deepcopy(primary)
    changed["spec"]["N"][0][3] = 2
    _must_reject(
        lambda: T.build_transport(CI.canonical_bytes(changed) + b"\n"),
        "changed source fusion tensor survived")

    assert not T._validator().is_valid({
        **document,
        "body": {**body, "transport": {
            **body["transport"], "F_coordinate_count": True}},
    })
    print(
        "category_l0_rank8_a1_level7_coordinate_transport_candidate_test: "
        "PASS N=120 F=2975 R=105 unique_mapping=1 authority=false")


if __name__ == "__main__":
    main()
