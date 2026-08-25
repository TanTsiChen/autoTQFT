#!/usr/bin/env python3
"""Exact dihedral representation-ring routes in the rank-eight workload.

Two elementary representation categories have rank eight: Rep(D_26), where
the rotation subgroup has order 13, and Rep(D_20), where it has order 10.
This module constructs their integral fusion rings from the dihedral tensor
rules, checks the complete based-ring axioms used by the route, and compares
their exact canonical keys with every rank-eight realization work item.

The abstract representation categories exist and are symmetric, but this
route does not materialize a selected F/R presentation, invoke the category
verifier, exhaust categorifications of either ring, or skip a solver item.
"""

from __future__ import annotations

from collections import defaultdict
import functools
import hashlib
from pathlib import Path

import jsonschema

import canonical_identity as CI
import category_l0_rank8_pointed_construction_candidate as CONSTRUCTION
import kb_identity_v2 as K2


SCHEMA = "category-l0-rank8-dihedral-rep-routes@v1-candidate"
ID_PREFIX = "category-l0-rank8-dihedral-rep-routes-sha256-"
IMPLEMENTATION_PREFIX = (
    "category-l0-rank8-dihedral-rep-routes-implementation-sha256-")
RANK = 8
EXPECTED = {
    "Rep(D26)": {
        "rotation_order": 13,
        "group_order": 26,
        "workload_ordinal": 17,
        "ring_ordinal": 34,
        "fusion_nonzero_row_count": 106,
        "F_coordinate_count": 1399,
        "pentagon_raw_row_count": 289598,
        "based_ring_key_sha256": (
            "2fd180dfeb085a1f790219c570f1bd1b0a3b08914aae89e81fa7ec667ac0b360"),
    },
    "Rep(D20)": {
        "rotation_order": 10,
        "group_order": 20,
        "workload_ordinal": 11,
        "ring_ordinal": 1,
        "fusion_nonzero_row_count": 88,
        "F_coordinate_count": 991,
        "pentagon_raw_row_count": 149312,
        "based_ring_key_sha256": (
            "4a024adc25b83a68f79ba8530aec0966b7157626b957fc88293a940892dc9fda"),
    },
}

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parent
_SCHEMA_PATH = (
    _HERE / "schemas" /
    "category_l0_rank8_dihedral_rep_routes_v1_candidate.schema.json")
_WORKLOAD_PATH = (
    _HERE / "category_l0_rank8_realization_workload_v1_candidate.json")
_SOURCE_PATHS = (
    "prototype/category_l0_rank8_dihedral_rep_routes_candidate.py",
    "prototype/schemas/category_l0_rank8_dihedral_rep_routes_v1_candidate.schema.json",
    "prototype/category_l0_rank8_pointed_construction_candidate.py",
    "prototype/category_l0_rank8_realization_workload_candidate.py",
    "prototype/schemas/category_l0_rank8_realization_workload_v1_candidate.schema.json",
    "prototype/category_l0_rank8_realization_workload_v1_candidate.json",
    "prototype/kb_identity_v2.py",
    "prototype/canonical_identity.py",
    "requirements.txt",
)
_FALSE_AUTHORITIES = {
    "scientific_authority": False,
    "F_R_materialization_authority": False,
    "category_validity_authority": False,
    "category_identity_authority": False,
    "general_solver_skip_authority": False,
    "categorification_exhaustion_authority": False,
    "external_comparison_authority": False,
    "novelty_authority": False,
    "activation_authority": False,
    "admission_authority": False,
    "release_authority": False,
    "writer_authority": False,
    "product_authority": False,
    "resume_authority": False,
    "standalone_authority": False,
}


class Rank8DihedralRepRoutesRejected(ValueError):
    """A dihedral tensor rule, based-ring axiom, or unique route changed."""


def _reject(message):
    raise Rank8DihedralRepRoutesRejected(message)


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _binding(relative):
    raw = (_ROOT / relative).read_bytes()
    return {"path": relative, "byte_count": len(raw), "sha256": _sha256(raw)}


def _implementation_reference():
    bindings = [_binding(relative) for relative in _SOURCE_PATHS]
    return {
        "implementation_id": IMPLEMENTATION_PREFIX + _sha256(
            CI.canonical_bytes(bindings)),
        "source_bindings": bindings,
        "complete_transitive_source_closure_claimed": False,
    }


@functools.lru_cache(maxsize=1)
def _validator():
    try:
        schema = CI.loads_exact_json(_SCHEMA_PATH.read_text(encoding="utf-8"))
        jsonschema.Draft202012Validator.check_schema(schema)
        return jsonschema.Draft202012Validator(schema)
    except (OSError, TypeError, UnicodeDecodeError, ValueError,
            jsonschema.SchemaError) as exc:
        raise Rank8DihedralRepRoutesRejected(
            "dihedral route schema is unavailable") from exc


def _add(target, source):
    for label, multiplicity in source.items():
        target[label] += multiplicity


def _odd_dihedral(rotation_order):
    if rotation_order != 13:
        _reject("odd rank-eight dihedral rotation order changed")
    half = (rotation_order - 1) // 2
    labels = ["1", "e"] + ["r%d" % index for index in range(1, half + 1)]

    def normalize(index):
        index %= rotation_order
        return rotation_order - index if index > half else index

    def multiply(left, right):
        if left == "1":
            return {right: 1}
        if right == "1":
            return {left: 1}
        if left == "e" and right == "e":
            return {"1": 1}
        if left == "e" or right == "e":
            return {right if left == "e" else left: 1}
        i = int(left[1:])
        j = int(right[1:])
        output = defaultdict(int)
        for index in (normalize(i + j), normalize(abs(i - j))):
            if index == 0:
                output["1"] += 1
                output["e"] += 1
            else:
                output["r%d" % index] += 1
        return dict(output)

    dimensions = {label: (1 if label in {"1", "e"} else 2)
                  for label in labels}
    return labels, "1", dimensions, multiply


def _even_dihedral(rotation_order):
    if rotation_order != 10:
        _reject("even rank-eight dihedral rotation order changed")
    half = rotation_order // 2
    labels = ["x00", "x01", "x10", "x11"] + [
        "r%d" % index for index in range(1, half)]

    def normalize(index):
        index %= rotation_order
        return rotation_order - index if index > half else index

    def multiply(left, right):
        left_linear = left.startswith("x")
        right_linear = right.startswith("x")
        if left_linear and right_linear:
            return {"x%d%d" % (
                (int(left[1]) + int(right[1])) % 2,
                (int(left[2]) + int(right[2])) % 2): 1}
        if left_linear or right_linear:
            character = left if left_linear else right
            representation = right if left_linear else left
            index = int(representation[1:])
            return {"r%d" % (half - index)
                    if int(character[1]) else representation: 1}
        i = int(left[1:])
        j = int(right[1:])
        output = defaultdict(int)
        for index in (normalize(i + j), normalize(abs(i - j))):
            if index == 0:
                output["x00"] += 1
                output["x01"] += 1
            elif index == half:
                output["x10"] += 1
                output["x11"] += 1
            else:
                output["r%d" % index] += 1
        return dict(output)

    dimensions = {label: (1 if label.startswith("x") else 2)
                  for label in labels}
    return labels, "x00", dimensions, multiply


def _linear_combination_product(left, right, multiply):
    output = defaultdict(int)
    for a, left_count in left.items():
        for b, right_count in right.items():
            for c, multiplicity in multiply(a, b).items():
                output[c] += left_count * right_count * multiplicity
    return dict(output)


def _validate_ring(labels, unit, dimensions, multiply, group_order):
    if len(labels) != RANK or len(set(labels)) != RANK or unit not in labels:
        _reject("dihedral representation ring rank changed")
    for left in labels:
        for right in labels:
            product = multiply(left, right)
            if (
                    not product or
                    any(label not in labels or type(value) is not int or value <= 0
                        for label, value in product.items()) or
                    product != multiply(right, left) or
                    sum(dimensions[label] * value
                        for label, value in product.items()) !=
                        dimensions[left] * dimensions[right] or
                    product.get(unit, 0) != (1 if left == right else 0)):
                _reject("dihedral representation tensor rule changed")
            for third in labels:
                lhs = _linear_combination_product(
                    product, {third: 1}, multiply)
                rhs = _linear_combination_product(
                    {left: 1}, multiply(right, third), multiply)
                if lhs != rhs:
                    _reject("dihedral representation tensor rule is not associative")
    if sum(value * value for value in dimensions.values()) != group_order:
        _reject("dihedral representation dimensions changed group order")


def _fusion_rows(labels, multiply):
    label_order = {label: ordinal for ordinal, label in enumerate(labels)}
    rows = []
    for left in labels:
        for right in labels:
            for target, multiplicity in sorted(
                    multiply(left, right).items(),
                    key=lambda item: label_order[item[0]]):
                rows.append([left, right, target, multiplicity])
    return rows


def _category_input(name):
    expected = EXPECTED[name]
    if name == "Rep(D26)":
        data = _odd_dihedral(expected["rotation_order"])
    elif name == "Rep(D20)":
        data = _even_dihedral(expected["rotation_order"])
    else:
        _reject("unknown rank-eight dihedral representation category")
    labels, unit, dimensions, multiply = data
    _validate_ring(labels, unit, dimensions, multiply, expected["group_order"])
    rows = _fusion_rows(labels, multiply)
    if len(rows) != expected["fusion_nonzero_row_count"]:
        _reject("dihedral representation fusion-row denominator changed")
    return labels, unit, dimensions, rows


def _route(name, workload):
    expected = EXPECTED[name]
    labels, unit, dimensions, rows = _category_input(name)
    key = K2.canonical_based_ring(labels, unit, rows)
    key_sha = _sha256(CI.canonical_bytes(key))
    comparisons = []
    matches = []
    for row in workload["body"]["rows"]:
        spec = row["solver_spec"]
        candidate = K2.canonical_based_ring(
            spec["labels"], spec["unit"], spec["N"])
        equal = candidate == key
        comparisons.append({
            "workload_ordinal": row["workload_ordinal"],
            "ring_ordinal": row["ring_ordinal"],
            "matches": equal,
        })
        if equal:
            matches.append(row)
    if len(matches) != 1:
        _reject(name + " route is not unique in the rank-eight workload")
    matched = matches[0]
    profile = matched["routing_profile"]
    if (
            key_sha != expected["based_ring_key_sha256"] or
            matched["workload_ordinal"] != expected["workload_ordinal"] or
            matched["ring_ordinal"] != expected["ring_ordinal"] or
            profile["nonzero_n_coordinate_count"] !=
                expected["fusion_nonzero_row_count"] or
            profile["fusion_coordinate_count"] !=
                expected["F_coordinate_count"] or
            profile["pentagon_raw_row_count"] !=
                expected["pentagon_raw_row_count"]):
        _reject(name + " exact rank-eight route changed")
    return {
        "category_family": name,
        "group_presentation": (
            "<r,s | r^%d=1, s^2=1, s*r*s=r^-1>" %
            expected["rotation_order"]),
        "rotation_order": expected["rotation_order"],
        "group_order": expected["group_order"],
        "rank": RANK,
        "simple_dimensions": [
            {"label": label, "dimension": dimensions[label]}
            for label in labels],
        "fusion_nonzero_rows": rows,
        "fusion_nonzero_row_count": len(rows),
        "based_ring_key_sha256": key_sha,
        "based_ring_automorphism_order": key["automorphism_order"],
        "complete_workload_comparison": comparisons,
        "compared_workload_count": len(comparisons),
        "match_count": 1,
        "route": {
            "workload_ordinal": matched["workload_ordinal"],
            "ring_ordinal": matched["ring_ordinal"],
            "ring_sha256": matched["ring_sha256"],
            "solver_spec_sha256": matched["solver_spec_sha256"],
            "routing_profile": _copy_exact(profile),
        },
        "complete_tensor_rule_checked": True,
        "associativity_checked_for_all_ordered_triples": True,
        "dimension_homomorphism_checked": True,
        "self_dual_unit_coefficient_checked": True,
        "abstract_complex_representation_category_exists": True,
        "abstract_category_is_symmetric_fusion_category": True,
        "F_R_coordinates_materialized": False,
        "category_verifier_executed": False,
        "matched_work_item_removed_from_search_denominator": False,
    }


def _body():
    workload, workload_raw = CONSTRUCTION._load_workload(_WORKLOAD_PATH)
    routes = [_route(name, workload) for name in ("Rep(D26)", "Rep(D20)")]
    if len({row["route"]["workload_ordinal"] for row in routes}) != 2:
        _reject("dihedral representation routes collided")
    return {
        "implementation": _implementation_reference(),
        "input_workload": {
            "workload_id": workload["workload_id"],
            "byte_count": len(workload_raw),
            "sha256": _sha256(workload_raw),
            "work_item_count": 45,
        },
        "routes": routes,
        "route_count": 2,
        "distinct_matched_work_item_count": 2,
        "general_work_items_removed_now": 0,
        "work_items_not_routed_by_this_result": 43,
        "external_database_consumed": False,
        "authorities": dict(_FALSE_AUTHORITIES),
    }


def build_routes():
    body = _body()
    document = {
        "schema": SCHEMA,
        "routes_id": ID_PREFIX + _sha256(CI.canonical_bytes(body)),
        "body": body,
    }
    return validate_routes(document)


def validate_routes(document):
    try:
        _validator().validate(document)
    except jsonschema.ValidationError as exc:
        raise Rank8DihedralRepRoutesRejected(
            "dihedral routes fail their strict schema") from exc
    if document.get("routes_id") != ID_PREFIX + _sha256(
            CI.canonical_bytes(document.get("body"))):
        _reject("dihedral routes content address changed")
    expected_body = _body()
    expected = {
        "schema": SCHEMA,
        "routes_id": ID_PREFIX + _sha256(CI.canonical_bytes(expected_body)),
        "body": expected_body,
    }
    if CI.canonical_bytes(document) != CI.canonical_bytes(expected):
        _reject("dihedral routes differ from exact source inputs")
    return document
