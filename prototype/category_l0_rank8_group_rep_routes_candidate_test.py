#!/usr/bin/env python3
"""Independent character-ring controls for rank-eight group routes."""

from __future__ import annotations

from collections import defaultdict
import copy

import category_l0_rank8_group_rep_routes_candidate as ROUTES


def _gaussian_multiply(left, right):
    return (
        left[0] * right[0] - left[1] * right[1],
        left[0] * right[1] + left[1] * right[0])


def _characters(family, rotation_order):
    half = rotation_order // 2
    characters = {}
    if family == "Rep(D26)":
        characters["1"] = ({0: 1}, [(1, 0)] * rotation_order)
        characters["e"] = ({0: 1}, [(-1, 0)] * rotation_order)
        for index in range(1, (rotation_order - 1) // 2 + 1):
            characters["r%d" % index] = (
                {index: 1, -index: 1}, [(0, 0)] * rotation_order)
    elif family == "Rep(D20)":
        for a in range(2):
            for b in range(2):
                characters["x%d%d" % (a, b)] = (
                    {a * half: 1},
                    [((-1) ** (b + a * index), 0)
                     for index in range(rotation_order)])
        for index in range(1, half):
            characters["r%d" % index] = (
                {index: 1, -index: 1}, [(0, 0)] * rotation_order)
    else:
        assert family == "Rep(Dic5)"
        roots = ((1, 0), (0, 1), (-1, 0), (0, -1))
        for index in range(4):
            characters["x%d" % index] = (
                {index * half: 1},
                [tuple(((-1) ** (index * power)) * value
                       for value in roots[index])
                 for power in range(rotation_order)])
        for index in range(1, half):
            characters["r%d" % index] = (
                {index: 1, -index: 1}, [(0, 0)] * rotation_order)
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
    reflection = (0, 0)
    for left, right in zip(product_reflection, target_reflection):
        term = _gaussian_multiply(left, (right[0], -right[1]))
        reflection = (reflection[0] + term[0], reflection[1] + term[1])
    assert reflection[1] == 0
    numerator += reflection[0]
    assert numerator % (2 * rotation_order) == 0
    return numerator // (2 * rotation_order)


def _character_rows(family, rotation_order):
    characters = _characters(family, rotation_order)
    rows = []
    for left, (left_rotation, left_reflection) in characters.items():
        for right, (right_rotation, right_reflection) in characters.items():
            product_rotation = _convolve(left_rotation, right_rotation)
            product_reflection = [
                _gaussian_multiply(a, b)
                for a, b in zip(left_reflection, right_reflection)]
            for target, (target_rotation, target_reflection) in (
                    characters.items()):
                multiplicity = _inner_product(
                    product_rotation, product_reflection,
                    target_rotation, target_reflection, rotation_order)
                if multiplicity:
                    rows.append([left, right, target, multiplicity])
    return rows


def _check_complete_character_table(family, rotation_order):
    characters = _characters(family, rotation_order)
    assert len(characters) == 8
    for left, (left_rotation, left_reflection) in characters.items():
        for right, (right_rotation, right_reflection) in characters.items():
            assert _inner_product(
                left_rotation, left_reflection,
                right_rotation, right_reflection,
                rotation_order) == (1 if left == right else 0)
    dimensions = [sum(rotation.values())
                  for rotation, _reflection in characters.values()]
    assert sum(dimension * dimension for dimension in dimensions) == (
        2 * rotation_order)


def _must_reject(action, label):
    try:
        action()
    except ROUTES.Rank8GroupRepRoutesRejected:
        return
    raise AssertionError(label)


def main():
    document = ROUTES.build_routes()
    assert ROUTES.validate_routes(document) == document
    body = document["body"]
    assert body["route_count"] == 3
    assert body["distinct_matched_work_item_count"] == 3
    assert body["general_work_items_removed_now"] == 0
    assert body["work_items_not_routed_by_this_result"] == 42
    assert all(value is False for value in body["authorities"].values())

    expected_targets = {
        "Rep(D26)": (13, 17, 34, 106, 1399, 289598),
        "Rep(D20)": (10, 11, 1, 88, 991, 149312),
        "Rep(Dic5)": (10, 12, 56, 88, 991, 149312),
    }
    for route in body["routes"]:
        (rotation, workload, ring, n_count, f_count,
         pentagon_count) = expected_targets[route["category_family"]]
        _check_complete_character_table(route["category_family"], rotation)
        assert route["fusion_nonzero_rows"] == _character_rows(
            route["category_family"], rotation)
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
        duals = {row["label"]: row["dual"]
                 for row in route["simple_duals"]}
        if route["category_family"] == "Rep(Dic5)":
            assert duals["x1"] == "x3" and duals["x3"] == "x1"
        else:
            assert all(label == dual for label, dual in duals.items())

    changed = copy.deepcopy(document)
    changed["body"]["routes"][0]["fusion_nonzero_rows"][0][3] = 2
    _must_reject(
        lambda: ROUTES.validate_routes(changed),
        "changed group fusion coefficient survived")

    changed = copy.deepcopy(document)
    changed["body"]["routes"][1]["route"]["ring_ordinal"] = 34
    _must_reject(
        lambda: ROUTES.validate_routes(changed),
        "colliding group route survived")

    assert not ROUTES._validator().is_valid({
        **document,
        "body": {**body, "route_count": True},
    })
    print(
        "category_l0_rank8_group_rep_routes_candidate_test: PASS "
        "D26->34 D20->1 Dic5->56 compared=45x3 authority=false")


if __name__ == "__main__":
    main()
