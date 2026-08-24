#!/usr/bin/env python3
"""Focused review-boundary test; real Lean execution is explicit."""

from __future__ import annotations

import argparse
import copy
import json
import os
from pathlib import Path
import subprocess
import sys

import jsonschema


REPO = Path(__file__).resolve().parents[1]
SCHEMA_PATH = REPO / "prototype" / "schemas" / (
    "l0_partial_canonical_pruning_activation_review_v1_candidate.schema.json"
)
DRIVER = REPO / "prototype" / "jl" / (
    "l0_partial_canonical_pruning_activation_review.jl"
)


def _strict_loads(raw: str) -> object:
    def pairs(items: list[tuple[str, object]]) -> dict[str, object]:
        result: dict[str, object] = {}
        for key, value in items:
            if key in result:
                raise ValueError(f"duplicate JSON key: {key}")
            result[key] = value
        return result

    return json.loads(
        raw,
        object_pairs_hook=pairs,
        parse_constant=lambda value: (_ for _ in ()).throw(
            ValueError(f"invalid JSON constant: {value}")
        ),
    )


def _canonical(value: object) -> str:
    return json.dumps(
        value,
        ensure_ascii=False,
        allow_nan=False,
        sort_keys=True,
        separators=(",", ":"),
    )


def _validator() -> jsonschema.Draft202012Validator:
    schema = _strict_loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    jsonschema.Draft202012Validator.check_schema(schema)
    return jsonschema.Draft202012Validator(schema)


def _rejects(validator: jsonschema.Draft202012Validator, document: object) -> bool:
    return not validator.is_valid(document)


def _run(julia: Path, lean: Path, snapshot: str) -> dict[str, object]:
    environment = {
        "PATH": "/usr/bin:/bin",
        "LANG": "C",
        "LC_ALL": "C",
        "JULIA_NUM_THREADS": "1",
        "JULIA_LOAD_PATH": "@:@stdlib",
    }
    for key in ("JULIA_PROJECT", "JULIA_DEPOT_PATH"):
        if value := os.environ.get(key):
            environment[key] = value
    completed = subprocess.run(
        [
            str(julia),
            "--startup-file=no",
            "--history-file=no",
            f"--project={REPO / 'prototype' / 'jl'}",
            str(DRIVER),
            snapshot,
            str(lean),
        ],
        cwd=REPO,
        env=environment,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=True,
        text=True,
    )
    if completed.stderr:
        raise AssertionError(f"review driver wrote stderr: {completed.stderr!r}")
    document = _strict_loads(completed.stdout)
    if _canonical(document) != completed.stdout:
        raise AssertionError("review output is not exact canonical JSON")
    if not isinstance(document, dict):
        raise AssertionError("review output is not an object")
    return document


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--run-real", action="store_true")
    parser.add_argument("--julia", type=Path)
    parser.add_argument("--lean", type=Path)
    parser.add_argument("--snapshot", default="0" * 40)
    args = parser.parse_args()

    validator = _validator()
    if not args.run_real:
        print("l0_partial_canonical_pruning_activation_review_test: DEFAULT_UNRUN")
        return
    if args.julia is None or args.lean is None:
        parser.error("--run-real requires --julia and --lean")

    first = _run(args.julia.resolve(), args.lean.resolve(), args.snapshot)
    second = _run(args.julia.resolve(), args.lean.resolve(), args.snapshot)
    if first != second:
        raise AssertionError("two exact review runs differ")
    validator.validate(first)

    body = first["body"]
    assert body["review_state"] == {
        "candidate_activated": False,
        "complete_finite_differential_reopened": True,
        "human_scientific_review_recorded": False,
        "implementation_mapping_declared": True,
        "rank_independent_formal_kernel_typechecked": True,
        "ready_for_human_review": True,
    }
    assert set(body["authorities"].values()) == {False}
    assert body["qualification"]["accepted_ring_count"] == 114
    assert body["qualification"]["qualified_ranks"] == [2, 3, 4, 5, 6, 7]

    mutations: list[dict[str, object]] = []
    for path, value in (
        (("body", "review_state", "candidate_activated"), True),
        (("body", "review_state", "human_scientific_review_recorded"), True),
        (("body", "authorities", "activation_authority"), True),
        (("body", "qualification", "accepted_ring_count"), True),
        (("body", "implementation_mapping", "unknown_value"), False),
    ):
        mutation = copy.deepcopy(first)
        target = mutation
        for key in path[:-1]:
            target = target[key]  # type: ignore[index,assignment]
        target[path[-1]] = value  # type: ignore[index]
        mutations.append(mutation)
    extra = copy.deepcopy(first)
    extra["body"]["unexpected"] = False
    mutations.append(extra)
    assert all(_rejects(validator, mutation) for mutation in mutations)

    wrong = subprocess.run(
        [
            str(args.julia.resolve()),
            "--startup-file=no",
            "--history-file=no",
            f"--project={REPO / 'prototype' / 'jl'}",
            str(DRIVER),
            args.snapshot,
            "/usr/bin/true",
        ],
        cwd=REPO,
        env={"PATH": "/usr/bin:/bin", "LANG": "C", "LC_ALL": "C"},
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    assert wrong.returncode != 0
    assert wrong.stdout == ""

    print(
        "l0_partial_canonical_pruning_activation_review_test: PASS "
        f"review_id={first['review_id']} ready=true activated=false authorities=false"
    )


if __name__ == "__main__":
    main()
