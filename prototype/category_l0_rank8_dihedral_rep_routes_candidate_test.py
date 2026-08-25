#!/usr/bin/env python3
"""Independent character-ring controls for the rank-eight dihedral routes."""

from __future__ import annotations

from collections import defaultdict
import copy

import category_l0_rank8_dihedral_rep_routes_candidate as ROUTES


def _characters(rotation_order):
    half = rotation_order // 2
    characters = {}
    if rotation_order % 2:
        characters["1"] = ({0: 1}, [1] * rotation_order)
        characters["e"] = ({0: 1}, [-1] * rotation_order)
        for index in range(1, (rotation_order - 1) // 2 + 1):
            characters["r%d" % index] = (
                {index: 1, -index: 1}, [0] * rotation_order)
    else:
        for a in range(2):
            for b in range(2):
                characters["x%d%d" % (a, b)] = (
                    {a * half: 1},
                    [(-1) ** (b + a * index)
                     for index in range(rotation_order)])
        for index in range(1, half):
            characters["r%d" % index] = (
                {index: 1, -index: 1}, [0] * rotation_order)
    return characters


def _convolve(left, right, *, invert_right=False):
    output = defaultdict(int)
    for a, left_value in left.items():
        for b, right_value in right.items():
            output[a + (-b if invert_right else b)] += (
                left_value * right_value)
    return dict(output)


def _inner_product(product_rotation, product_reflection,
                   target_rotation, target_reflection, rotation_order):
    rotation = _convolve(
        product_rotation, target_rotation, invert_right=True)
    numerator = rotation_order * sum(
        coefficient for exponent, coefficient in rotation.items()
        if exponent % rotation_order == 0)
    numerator += sum(
        left * right
        for left, right in zip(product_reflection, target_reflection))
    assert numerator % (2 * rotation_order) == 0
    return numerator // (2 * rotation_order)


def _character_rows(rotation_order):
    characters = _characters(rotation_order)
    rows = []
    for left, (left_rotation, left_reflection) in characters.items():
        for right, (right_rotation, right_reflection) in characters.items():
            product_rotation = _convolve(left_rotation, right_rotation)
            product_reflection = [
                a * b for a, b in zip(left_reflection, right_reflection)]
            for target, (target_rotation, target_reflection) in (
                    characters.items()):
                multiplicity = _inner_product(
                    product_rotation, product_reflection,
                    target_rotation, target_reflection, rotation_order)
                if multiplicity:
                    rows.append([left, right, target, multiplicity])
    return rows


def _must_reject(action, label):
    try:
        action()
    except ROUTES.Rank8DihedralRepRoutesRejected:
        return
    raise AssertionError(label)


def main():
    document = ROUTES.build_routes()
    assert ROUTES.validate_routes(document) == document
    body = document["body"]
    assert body["route_count"] == 2
    assert body["distinct_matched_work_item_count"] == 2
    assert body["general_work_items_removed_now"] == 0
    assert body["work_items_not_routed_by_this_result"] == 43
    assert all(value is False for value in body["authorities"].values())

    expected_targets = {
        "Rep(D26)": (13, 17, 34, 106, 1399, 289598),
        "Rep(D20)": (10, 11, 1, 88, 991, 149312),
    }
    for route in body["routes"]:
        (rotation, workload, ring, n_count, f_count,
         pentagon_count) = expected_targets[route["category_family"]]
        assert route["fusion_nonzero_rows"] == _character_rows(rotation)
        assert route["route"]["workload_ordinal"] == workload
        assert route["route"]["ring_ordinal"] == ring
        assert route["fusion_nonzero_row_count"] == n_count
        assert route["route"]["routing_profile"] == {
            "fusion_coordinate_count": f_count,
            "nonzero_n_coordinate_count": n_count,
            "pentagon_raw_row_count": pentagon_count,
        }
        assert sum(row["matches"]
                   for row in route["complete_workload_comparison"]) == 1
        assert route["abstract_complex_representation_category_exists"] is True
        assert route["F_R_coordinates_materialized"] is False
        assert route["matched_work_item_removed_from_search_denominator"] is False

    changed = copy.deepcopy(document)
    changed["body"]["routes"][0]["fusion_nonzero_rows"][0][3] = 2
    _must_reject(
        lambda: ROUTES.validate_routes(changed),
        "changed dihedral fusion coefficient survived")

    changed = copy.deepcopy(document)
    changed["body"]["routes"][1]["route"]["ring_ordinal"] = 34
    _must_reject(
        lambda: ROUTES.validate_routes(changed),
        "colliding dihedral route survived")

    assert not ROUTES._validator().is_valid({
        **document,
        "body": {**body, "route_count": True},
    })
    print(
        "category_l0_rank8_dihedral_rep_routes_candidate_test: PASS "
        "Rep(D26)->ring34 Rep(D20)->ring1 compared=45x2 authority=false")


if __name__ == "__main__":
    main()
