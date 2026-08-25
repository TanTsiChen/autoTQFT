#!/usr/bin/env python3
"""Cheap independent controls for the rank-eight pointed construction."""

from __future__ import annotations

import collections
import copy
from pathlib import Path
import tempfile

import jsonschema

import canonical_identity as CI
import category_l0_rank8_pointed_construction_candidate as POINTED
import db_schema as DBS


REPO = Path(__file__).resolve().parents[1]
CANDIDATE = REPO / "prototype" / (
    "category_l0_rank8_pointed_construction_v1_candidate.json")
SCHEMA = REPO / "prototype" / "schemas" / (
    "category_l0_rank8_pointed_construction_v1_candidate.schema.json")
ONE = {"rat": [1, 1]}


def _schema_validator():
    document = CI.loads_exact_json(SCHEMA.read_text(encoding="utf-8"))
    jsonschema.Draft202012Validator.check_schema(document)
    return jsonschema.Draft202012Validator(document)


def _independent_group_check(spec):
    labels = spec["labels"]
    unit = spec["unit"]
    outputs = collections.defaultdict(list)
    for left, right, output, multiplicity in spec["N"]:
        outputs[(left, right)].extend([output] * multiplicity)
    assert set(outputs) == {
        (left, right) for left in labels for right in labels}
    assert all(len(values) == 1 for values in outputs.values())
    multiply = {pair: values[0] for pair, values in outputs.items()}
    assert all(multiply[(unit, value)] == value for value in labels)
    assert all(multiply[(value, unit)] == value for value in labels)
    assert all(
        multiply[(multiply[(a, b)], c)] == multiply[(a, multiply[(b, c)])]
        for a in labels for b in labels for c in labels)
    assert all(
        multiply[(a, b)] == multiply[(b, a)]
        for a in labels for b in labels)
    assert all(
        sum(
            multiply[(value, inverse)] == unit and
            multiply[(inverse, value)] == unit
            for inverse in labels) == 1
        for value in labels)
    return multiply


def _independent_coordinate_check(source, constructed):
    multiply = _independent_group_check(source)
    labels = source["labels"]
    unit = source["unit"]
    nonunit = [label for label in labels if label != unit]
    expected_f = set()
    for a in nonunit:
        for b in nonunit:
            for c in nonunit:
                e = multiply[(a, b)]
                f = multiply[(b, c)]
                d = multiply[(e, c)]
                assert d == multiply[(a, f)]
                expected_f.add("|".join((a, b, c, d, e, f)))
    expected_r = {
        "|".join((a, b, multiply[(a, b)]))
        for a in nonunit for b in nonunit}
    assert set(constructed["F"]) == expected_f
    assert set(constructed["R"]) == expected_r
    assert all(value == ONE for value in constructed["F"].values())
    assert all(value == ONE for value in constructed["R"].values())
    assert constructed["N"] == source["N"]
    DBS.validate_spec_v3(constructed)


def _must_reject(action, label):
    try:
        action()
    except POINTED.Rank8PointedConstructionRejected:
        return
    raise AssertionError(label)


def main():
    validator = _schema_validator()
    document = POINTED.build_construction()
    validator.validate(document)
    body = document["body"]
    assert body["selection"] == {
        "profile": "exhaustive-finite-abelian-group-law-from-exact-N@v1",
        "input_count": 45,
        "selected_count": 3,
        "nonpointed_or_nonabelian_count": 42,
        "selected_workload_ordinals": [1, 2, 3],
        "selected_ring_ordinals": [7, 71, 89],
        "all_input_rows_inspected": True,
        "external_database_consumed": False,
        "prior_solver_outcome_consumed": False,
        "resource_cap_applied": False,
        "timeout_applied": False,
    }
    workload = CI.loads_exact_json(
        (REPO / "prototype" /
         "category_l0_rank8_realization_workload_v1_candidate.json").read_text(
             encoding="utf-8"))
    source_by_ordinal = {
        row["workload_ordinal"]: row["solver_spec"]
        for row in workload["body"]["rows"]}
    for row in body["rows"]:
        _independent_coordinate_check(
            source_by_ordinal[row["workload_ordinal"]],
            row["construction"]["spec"])
    assert [
        row["structural_proof"]["element_order_histogram"]
        for row in body["rows"]] == [
            {"1": 1, "2": 7},
            {"1": 1, "2": 3, "4": 4},
            {"1": 1, "2": 1, "4": 2, "8": 4},
        ]
    assert all(value is False for value in body["authorities"].values())
    assert body["boundary"]["remaining_general_realization_work_item_count"] == 42

    for path, value in (
            (("body", "selection", "selected_count"), 2),
            (("body", "checks", "verifier_invocation_count"), True),
            (("body", "authorities", "category_validity_authority"), True),
            (("body", "rows", 0, "construction", "fusion_coordinate_count"), 342),
            (("body", "rows", 0, "construction", "spec", "F"), {})):
        changed = copy.deepcopy(document)
        target = changed
        for key in path[:-1]:
            target = target[key]
        target[path[-1]] = value
        assert not validator.is_valid(changed)

    changed = copy.deepcopy(document)
    changed["body"]["rows"][0]["construction"]["spec"]["F"][
        next(iter(changed["body"]["rows"][0]["construction"]["spec"]["F"]))
    ] = {"rat": [0, 1]}
    _must_reject(
        lambda: POINTED.validate_construction(changed),
        "altered exact coordinate survived deterministic rebuild")

    with tempfile.TemporaryDirectory() as parent:
        output = Path(parent) / "pointed-construction.json"
        POINTED.write_construction(output, document)
        assert output.read_bytes() == CI.canonical_bytes(document)
        assert POINTED.validate_construction(
            CI.loads_exact_json(output.read_text(encoding="utf-8"))) == document

    if CANDIDATE.exists():
        raw = CANDIDATE.read_bytes()
        frozen = CI.loads_exact_json(raw.decode("utf-8"))
        assert CI.canonical_bytes(frozen) == raw
        assert frozen == document
    print(
        "category_l0_rank8_pointed_construction_candidate_test: PASS "
        "input=45 selected=3 remaining=42 F=343x3 R=49x3 solver=0 verifier=0")


if __name__ == "__main__":
    main()
