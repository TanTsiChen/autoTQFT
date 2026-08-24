#!/usr/bin/env python3
"""Cheap and explicit-fixed-input tests for the rank-eight workload plan."""

from __future__ import annotations

import argparse
import copy
import json
from pathlib import Path
import tempfile

import jsonschema

import canonical_identity as CI
import causal_discovery_scalar_fusion_structural_profile as FULL_PROFILE
import category_l0_rank8_realization_workload_candidate as WORKLOAD


REPO = Path(__file__).resolve().parents[1]
SCHEMA_PATH = REPO / "prototype" / "schemas" / (
    "category_l0_rank8_realization_workload_v1_candidate.schema.json")
CANDIDATE_PATH = REPO / "prototype" / (
    "category_l0_rank8_realization_workload_v1_candidate.json")


def _validator():
    schema = CI.loads_exact_json(SCHEMA_PATH.read_text(encoding="utf-8"))
    jsonschema.Draft202012Validator.check_schema(schema)
    return jsonschema.Draft202012Validator(schema)


def _spec(rank: int, row: dict[str, object]) -> dict[str, object]:
    labels = [str(index) for index in range(1, rank + 1)]
    return {
        "schema": "spec@v3", "indexing": "scalar@v1",
        "ring": "focused-rank-%d" % rank, "cat": "",
        "labels": labels, "unit": "1", "N": row["N"],
        "F": {}, "R": {}, "unrecognised": [],
        "multiplicity_free": True,
    }


def _released_first(rank: int) -> dict[str, object]:
    document = json.loads(
        (REPO / "rings" / ("rings_rank%d.json" % rank)).read_text(
            encoding="utf-8"))
    return document["replay"]["rings"][0]


def _cheap_profile_differential() -> None:
    for rank in (2, 3, 4, 5):
        spec = _spec(rank, _released_first(rank))
        cheap = WORKLOAD.routing_profile(spec)
        full = FULL_PROFILE.profile_spec(spec)
        assert cheap == {
            "nonzero_n_coordinate_count":
                full["nonzero_n_coordinate_count"],
            "fusion_coordinate_count": full["fusion_coordinate_count"],
            "pentagon_raw_row_count": full["pentagon_raw_row_count"],
        }
    malformed = _spec(2, _released_first(2))
    malformed["N"][0][3] = True
    try:
        WORKLOAD.routing_profile(malformed)
    except WORKLOAD.Rank8RealizationWorkloadRejected:
        pass
    else:
        raise AssertionError("bool-as-int N row was accepted")


def _fixed_input_test(arguments) -> None:
    first = WORKLOAD.build_workload(
        arguments.replay, arguments.partition, arguments.assurance)
    _validator().validate(first)
    body = first["body"]
    rows = body["rows"]
    assert len(rows) == 45
    assert [row["workload_ordinal"] for row in rows] == list(range(1, 46))
    assert len({row["ring_ordinal"] for row in rows}) == 45
    assert len({row["ring_sha256"] for row in rows}) == 45
    assert rows == sorted(rows, key=lambda row: (
        row["routing_profile"]["fusion_coordinate_count"],
        row["routing_profile"]["pentagon_raw_row_count"],
        row["routing_profile"]["nonzero_n_coordinate_count"],
        row["ring_ordinal"],
    ))
    assert all(value is False for value in body["authorities"].values())
    assert body["policy"]["all_undecided_rings_retained"] is True
    assert body["policy"]["subset_applied"] is False

    for path, value in (
        (("body", "totals", "realization_work_item_count"), 44),
        (("body", "policy", "subset_applied"), True),
        (("body", "authorities", "solver_skip_authority"), True),
        (("body", "rows", 0, "workload_ordinal"), True),
    ):
        changed = copy.deepcopy(first)
        target = changed
        for key in path[:-1]:
            target = target[key]
        target[path[-1]] = value
        assert not _validator().is_valid(changed)

    with tempfile.TemporaryDirectory() as parent:
        output = Path(parent) / "workload.json"
        WORKLOAD.write_workload(output, first)
        reopened = CI.loads_exact_json(output.read_text(encoding="utf-8"))
        _validator().validate(reopened)
        assert CI.canonical_bytes(first) == output.read_bytes()

    if arguments.output:
        output = Path(arguments.output)
        WORKLOAD.write_workload(output, first)
        assert output.read_bytes() == CI.canonical_bytes(first)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--run-fixed-inputs", action="store_true")
    parser.add_argument("--replay")
    parser.add_argument("--partition")
    parser.add_argument("--assurance")
    parser.add_argument("--output")
    arguments = parser.parse_args()

    validator = _validator()
    _cheap_profile_differential()
    if CANDIDATE_PATH.exists():
        raw = CANDIDATE_PATH.read_bytes()
        candidate = CI.loads_exact_json(raw.decode("utf-8"))
        assert CI.canonical_bytes(candidate) == raw
        validator.validate(candidate)
        assert candidate["body"]["implementation"] == (
            WORKLOAD._implementation_reference())
    if arguments.run_fixed_inputs:
        if not all((arguments.replay, arguments.partition, arguments.assurance)):
            parser.error(
                "--run-fixed-inputs requires --replay, --partition, --assurance")
        _fixed_input_test(arguments)
    print(
        "category_l0_rank8_realization_workload_candidate_test: PASS "
        "cheap_profile_exact=true retained=45 subset=false authorities=false")


if __name__ == "__main__":
    main()
