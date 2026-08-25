#!/usr/bin/env python3
"""Exact finite-group representation-ring routes in the rank-eight workload.

Three elementary representation categories have rank eight: Rep(D_26),
Rep(D_20), and Rep(Dic_5), the representation category of the order-20
dicyclic group.  This module constructs their integral fusion rings from
their exact tensor rules, checks the complete based-ring axioms used by the
route, and compares their canonical keys with every rank-eight work item.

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


SCHEMA = "category-l0-rank8-group-rep-routes@v1-candidate"
ID_PREFIX = "category-l0-rank8-group-rep-routes-sha256-"
IMPLEMENTATION_PREFIX = (
    "category-l0-rank8-group-rep-routes-implementation-sha256-")
RANK = 8
EXPECTED = {
    "Rep(D26)": {
        "kind": "odd_dihedral",
        "group_presentation": "<r,s | r^13=1, s^2=1, s*r*s=r^-1>",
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
        "kind": "even_dihedral",
        "group_presentation": "<r,s | r^10=1, s^2=1, s*r*s=r^-1>",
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
    "Rep(Dic5)": {
        "kind": "dicyclic",
        "group_presentation": (
            "<a,x | a^10=1, x^2=a^5, x*a*x^-1=a^-1>"),
        "rotation_order": 10,
        "group_order": 20,
        "workload_ordinal": 12,
        "ring_ordinal": 56,
        "fusion_nonzero_row_count": 88,
        "F_coordinate_count": 991,
        "pentagon_raw_row_count": 149312,
        "based_ring_key_sha256": (
            "e570d8f6974348e45233738e2e08f43a5e67a577c7d89be29a12833a08e90bd3"),
    },
}

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parent
_SCHEMA_PATH = (
    _HERE / "schemas" /
    "category_l0_rank8_group_rep_routes_v1_candidate.schema.json")
_WORKLOAD_PATH = (
    _HERE / "category_l0_rank8_realization_workload_v1_candidate.json")
_SOURCE_PATHS = (
    "prototype/category_l0_rank8_group_rep_routes_candidate.py",
    "prototype/schemas/category_l0_rank8_group_rep_routes_v1_candidate.schema.json",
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


class Rank8GroupRepRoutesRejected(ValueError):
    """A group tensor rule, based-ring axiom, or unique route changed."""


def _reject(message):
    raise Rank8GroupRepRoutesRejected(message)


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
        raise Rank8GroupRepRoutesRejected(
            "group representation route schema is unavailable") from exc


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
    duals = {label: label for label in labels}
    return labels, "1", dimensions, duals, multiply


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
    duals = {label: label for label in labels}
    return labels, "x00", dimensions, duals, multiply


def _dicyclic(rotation_order):
    if rotation_order != 10:
        _reject("rank-eight dicyclic rotation order changed")
    half = rotation_order // 2
    labels = ["x%d" % index for index in range(4)] + [
        "r%d" % index for index in range(1, half)]

    def normalize(index):
        index %= rotation_order
        return rotation_order - index if index > half else index

    def multiply(left, right):
        left_linear = left.startswith("x")
        right_linear = right.startswith("x")
        if left_linear and right_linear:
            return {"x%d" % (
                (int(left[1]) + int(right[1])) % 4): 1}
        if left_linear or right_linear:
            character = left if left_linear else right
            representation = right if left_linear else left
            index = int(representation[1:])
            return {"r%d" % (half - index)
                    if int(character[1]) % 2 else representation: 1}
        i = int(left[1:])
        j = int(right[1:])
        output = defaultdict(int)
        for index in (normalize(i + j), normalize(abs(i - j))):
            if index == 0:
                output["x0"] += 1
                output["x2"] += 1
            elif index == half:
                output["x1"] += 1
                output["x3"] += 1
            else:
                output["r%d" % index] += 1
        return dict(output)

    dimensions = {label: (1 if label.startswith("x") else 2)
                  for label in labels}
    duals = {label: label for label in labels}
    duals.update({"x1": "x3", "x3": "x1"})
    return labels, "x0", dimensions, duals, multiply


def _linear_combination_product(left, right, multiply):
    output = defaultdict(int)
    for a, left_count in left.items():
        for b, right_count in right.items():
            for c, multiplicity in multiply(a, b).items():
                output[c] += left_count * right_count * multiplicity
    return dict(output)


def _validate_ring(labels, unit, dimensions, duals, multiply, group_order):
    if len(labels) != RANK or len(set(labels)) != RANK or unit not in labels:
        _reject("group representation ring rank changed")
    if (
            set(duals) != set(labels) or
            any(duals.get(duals[label]) != label for label in labels) or
            duals[unit] != unit or
            any(dimensions[duals[label]] != dimensions[label]
                for label in labels)):
        _reject("group representation duality changed")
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
                    product.get(unit, 0) !=
                        (1 if right == duals[left] else 0)):
                _reject("group representation tensor rule changed")
            for third in labels:
                lhs = _linear_combination_product(
                    product, {third: 1}, multiply)
                rhs = _linear_combination_product(
                    {left: 1}, multiply(right, third), multiply)
                if lhs != rhs:
                    _reject("group representation tensor rule is not associative")
    if sum(value * value for value in dimensions.values()) != group_order:
        _reject("group representation dimensions changed group order")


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
    if expected["kind"] == "odd_dihedral":
        data = _odd_dihedral(expected["rotation_order"])
    elif expected["kind"] == "even_dihedral":
        data = _even_dihedral(expected["rotation_order"])
    elif expected["kind"] == "dicyclic":
        data = _dicyclic(expected["rotation_order"])
    else:
        _reject("unknown rank-eight group representation category")
    labels, unit, dimensions, duals, multiply = data
    _validate_ring(
        labels, unit, dimensions, duals, multiply, expected["group_order"])
    rows = _fusion_rows(labels, multiply)
    if len(rows) != expected["fusion_nonzero_row_count"]:
        _reject("group representation fusion-row denominator changed")
    return labels, unit, dimensions, duals, rows


def _route(name, workload):
    expected = EXPECTED[name]
    labels, unit, dimensions, duals, rows = _category_input(name)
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
        "group_presentation": expected["group_presentation"],
        "rotation_order": expected["rotation_order"],
        "group_order": expected["group_order"],
        "rank": RANK,
        "simple_dimensions": [
            {"label": label, "dimension": dimensions[label]}
            for label in labels],
        "simple_duals": [
            {"label": label, "dual": duals[label]}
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
        "exact_duality_unit_coefficient_checked": True,
        "abstract_complex_representation_category_exists": True,
        "abstract_category_is_symmetric_fusion_category": True,
        "F_R_coordinates_materialized": False,
        "category_verifier_executed": False,
        "matched_work_item_removed_from_search_denominator": False,
    }


def _body():
    workload, workload_raw = CONSTRUCTION._load_workload(_WORKLOAD_PATH)
    routes = [_route(name, workload) for name in (
        "Rep(D26)", "Rep(D20)", "Rep(Dic5)")]
    if len({row["route"]["workload_ordinal"] for row in routes}) != 3:
        _reject("group representation routes collided")
    return {
        "implementation": _implementation_reference(),
        "input_workload": {
            "workload_id": workload["workload_id"],
            "byte_count": len(workload_raw),
            "sha256": _sha256(workload_raw),
            "work_item_count": 45,
        },
        "routes": routes,
        "route_count": 3,
        "distinct_matched_work_item_count": 3,
        "general_work_items_removed_now": 0,
        "work_items_not_routed_by_this_result": 42,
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
        raise Rank8GroupRepRoutesRejected(
            "group representation routes fail their strict schema") from exc
    if document.get("routes_id") != ID_PREFIX + _sha256(
            CI.canonical_bytes(document.get("body"))):
        _reject("group representation routes content address changed")
    expected_body = _body()
    expected = {
        "schema": SCHEMA,
        "routes_id": ID_PREFIX + _sha256(CI.canonical_bytes(expected_body)),
        "body": expected_body,
    }
    if CI.canonical_bytes(document) != CI.canonical_bytes(expected):
        _reject("group representation routes differ from exact source inputs")
    return document
