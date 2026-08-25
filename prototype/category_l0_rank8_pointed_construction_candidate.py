#!/usr/bin/env python3
"""Exact trivial pointed constructions inside the rank-eight L0 workload.

This module exhaustively inspects all 45 source-blind realization work items.
It selects exactly those whose complete ``N`` table is a finite abelian group
law, then writes the strict skeletal pointed presentation with normalized
trivial associator and braiding (all independent ``F`` and ``R`` coordinates
equal to one).  No polynomial solver, verifier, external database, category
identity, equivalence, novelty, or admission route is invoked here.

The output is a construction candidate.  Exact local validity is a separate
existing-verifier step and is deliberately not preclaimed by this artifact.
"""

from __future__ import annotations

import argparse
import copy
import functools
import hashlib
import os
from pathlib import Path
import stat
from typing import Any

import jsonschema

import canonical_identity as CI
import category_l0_rank8_realization_workload_candidate as WORKLOAD
import db_schema as DBS


SCHEMA = "category-l0-rank8-pointed-construction@v1-candidate"
ID_PREFIX = "category-l0-rank8-pointed-construction-sha256-"
IMPLEMENTATION_PREFIX = (
    "category-l0-rank8-pointed-construction-implementation-sha256-")
WORKLOAD_ID = (
    "category-l0-rank8-realization-workload-sha256-"
    "a0b0e3495d43999164bb9c7fffadf209ba9df0123d309dae5b7270fc056fc5bb")
WORKLOAD_SHA256 = (
    "49d01450edcd30e5fcdc9a6af541475a50ca84d378b87a2963ea088d3f51d782")

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parent
_WORKLOAD_PATH = (
    _HERE / "category_l0_rank8_realization_workload_v1_candidate.json")
_SCHEMA_PATH = (
    _HERE / "schemas" /
    "category_l0_rank8_pointed_construction_v1_candidate.schema.json")
_SOURCE_PATHS = (
    "prototype/category_l0_rank8_pointed_construction_candidate.py",
    "prototype/schemas/category_l0_rank8_pointed_construction_v1_candidate.schema.json",
    "prototype/category_l0_rank8_realization_workload_candidate.py",
    "prototype/schemas/category_l0_rank8_realization_workload_v1_candidate.schema.json",
    "prototype/category_l0_rank8_realization_workload_v1_candidate.json",
    "prototype/canonical_identity.py",
    "prototype/db_schema.py",
    "prototype/schemas/spec_v3.schema.json",
    "requirements.txt",
)
_ONE = {"rat": [1, 1]}
_EXPECTED_SELECTION = ((1, 7), (2, 71), (3, 89))
_FALSE_AUTHORITIES = {
    "scientific_authority": False,
    "construction_authority": False,
    "categorifiability_authority": False,
    "category_validity_authority": False,
    "category_identity_authority": False,
    "equivalence_authority": False,
    "novelty_authority": False,
    "solver_skip_authority": False,
    "activation_authority": False,
    "admission_authority": False,
    "release_authority": False,
    "writer_authority": False,
    "product_authority": False,
    "resume_authority": False,
    "standalone_authority": False,
}


class Rank8PointedConstructionRejected(ValueError):
    """The fixed workload or an alleged pointed construction is not exact."""


def _reject(message: str) -> None:
    raise Rank8PointedConstructionRejected(message)


def _sha256(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _copy_exact(value: object):
    return CI.loads_exact_json(CI.canonical_json(value))


def _binding(relative: str) -> dict[str, Any]:
    raw = (_ROOT / relative).read_bytes()
    return {"path": relative, "byte_count": len(raw), "sha256": _sha256(raw)}


def _implementation_reference() -> dict[str, Any]:
    bindings = [_binding(relative) for relative in _SOURCE_PATHS]
    return {
        "implementation_id": IMPLEMENTATION_PREFIX + _sha256(
            CI.canonical_bytes(bindings)),
        "source_bindings": bindings,
    }


@functools.lru_cache(maxsize=1)
def _validator():
    schema = CI.loads_exact_json(_SCHEMA_PATH.read_text(encoding="utf-8"))
    jsonschema.Draft202012Validator.check_schema(schema)
    return jsonschema.Draft202012Validator(schema)


def _read_canonical(path: Path, label: str) -> tuple[dict[str, Any], bytes]:
    selected = path.absolute()
    if selected.is_symlink():
        _reject(label + " is a symbolic link")
    try:
        info = selected.stat(follow_symlinks=False)
        raw = selected.read_bytes()
    except OSError as exc:
        raise Rank8PointedConstructionRejected(label + " is unavailable") from exc
    if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
        _reject(label + " is not one regular single-link file")
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise Rank8PointedConstructionRejected(
            label + " is not strict canonical JSON") from exc
    if CI.canonical_bytes(document) != raw:
        _reject(label + " is not canonical exact JSON")
    return document, raw


def _load_workload(path: Path) -> tuple[dict[str, Any], bytes]:
    document, raw = _read_canonical(path, "rank-eight realization workload")
    if _sha256(raw) != WORKLOAD_SHA256 or document.get("workload_id") != WORKLOAD_ID:
        _reject("rank-eight realization workload identity changed")
    try:
        WORKLOAD._validator().validate(document)
    except jsonschema.ValidationError as exc:
        raise Rank8PointedConstructionRejected(
            "rank-eight realization workload fails its strict schema") from exc
    if document["body"]["implementation"] != WORKLOAD._implementation_reference():
        _reject("rank-eight realization workload implementation changed")
    if (
            document["body"]["totals"]["realization_work_item_count"] != 45 or
            len(document["body"]["rows"]) != 45):
        _reject("rank-eight realization workload denominator changed")
    return document, raw


def _multiplication_table(spec: dict[str, Any]):
    """Return the exhaustive abelian-group proof data, or ``None``."""
    try:
        DBS.validate_spec_v3(spec)
    except (TypeError, ValueError, jsonschema.ValidationError) as exc:
        raise Rank8PointedConstructionRejected(
            "rank-eight construction input is not exact spec@v3") from exc
    if (
            spec.get("indexing") != "scalar@v1" or
            spec.get("multiplicity_free") is not True or
            spec.get("F") != {} or spec.get("R") != {} or
            spec.get("unrecognised") != []):
        _reject("rank-eight construction requires scalar N-only input")
    labels = tuple(spec["labels"])
    unit = spec["unit"]
    outputs: dict[tuple[str, str], list[str]] = {
        (left, right): [] for left in labels for right in labels}
    for left, right, output, multiplicity in spec["N"]:
        if multiplicity:
            outputs[(left, right)].extend([output] * multiplicity)
    if any(len(outputs[pair]) != 1 for pair in outputs):
        return None
    table = {pair: values[0] for pair, values in outputs.items()}
    if any(
            table[(unit, value)] != value or table[(value, unit)] != value
            for value in labels):
        return None
    if any(
            table[(table[(a, b)], c)] != table[(a, table[(b, c)])]
            for a in labels for b in labels for c in labels):
        return None
    inverses = {}
    for value in labels:
        candidates = [
            other for other in labels
            if table[(value, other)] == unit and table[(other, value)] == unit]
        if len(candidates) != 1:
            return None
        inverses[value] = candidates[0]
    if any(
            table[(left, right)] != table[(right, left)]
            for left in labels for right in labels):
        return None
    orders = []
    for value in labels:
        product = unit
        for order in range(1, len(labels) + 1):
            product = table[(product, value)]
            if product == unit:
                orders.append(order)
                break
        else:
            _reject("finite group order failed Lagrange-bounded replay")
    return table, inverses, tuple(orders)


def _constructed_spec(source: dict[str, Any], table) -> dict[str, Any]:
    labels = tuple(source["labels"])
    unit = source["unit"]
    nonunit = tuple(label for label in labels if label != unit)
    f_table = {}
    for a in nonunit:
        for b in nonunit:
            for c in nonunit:
                e = table[(a, b)]
                f = table[(b, c)]
                d_left = table[(e, c)]
                d_right = table[(a, f)]
                if d_left != d_right:
                    _reject("pointed construction associativity changed")
                key = "|".join((a, b, c, d_left, e, f))
                if key in f_table:
                    _reject("pointed construction repeated an F coordinate")
                f_table[key] = _copy_exact(_ONE)
    r_table = {}
    for a in nonunit:
        for b in nonunit:
            c = table[(a, b)]
            key = "|".join((a, b, c))
            if key in r_table:
                _reject("pointed construction repeated an R coordinate")
            r_table[key] = _copy_exact(_ONE)
    constructed = {
        "schema": "spec@v3",
        "indexing": "scalar@v1",
        "ring": source["ring"],
        "cat": "trivial-pointed-braided-construction-candidate",
        "labels": list(labels),
        "unit": unit,
        "N": _copy_exact(source["N"]),
        "F": f_table,
        "R": r_table,
        "unrecognised": [],
        "multiplicity_free": True,
    }
    try:
        DBS.validate_spec_v3(constructed)
    except (TypeError, ValueError, jsonschema.ValidationError) as exc:
        raise Rank8PointedConstructionRejected(
            "constructed pointed presentation is not exact spec@v3") from exc
    if len(f_table) != 343 or len(r_table) != 49:
        _reject("rank-eight pointed coordinate denominator changed")
    return constructed


def _body(workload: dict[str, Any], workload_raw: bytes) -> dict[str, Any]:
    selected = []
    rejected = 0
    for row in workload["body"]["rows"]:
        proof = _multiplication_table(row["solver_spec"])
        if proof is None:
            rejected += 1
            continue
        table, inverses, orders = proof
        constructed = _constructed_spec(row["solver_spec"], table)
        constructed_raw = CI.canonical_bytes(constructed)
        order_histogram = {
            str(order): orders.count(order) for order in sorted(set(orders))}
        selected.append({
            "workload_ordinal": row["workload_ordinal"],
            "ring_ordinal": row["ring_ordinal"],
            "ring_sha256": row["ring_sha256"],
            "source_spec_sha256": row["solver_spec_sha256"],
            "structural_proof": {
                "rank": len(row["solver_spec"]["labels"]),
                "n_coordinate_count": len(row["solver_spec"]["N"]),
                "every_ordered_pair_has_exactly_one_product": True,
                "unit_laws_exhaustively_checked": True,
                "associativity_exhaustively_checked": True,
                "unique_two_sided_inverse_exhaustively_checked": True,
                "commutativity_exhaustively_checked": True,
                "inverse_table": [
                    [label, inverses[label]]
                    for label in row["solver_spec"]["labels"]],
                "element_order_histogram": order_histogram,
                "group_exponent": max(orders),
            },
            "construction": {
                "profile": (
                    "strict-skeletal-pointed-abelian-trivial-associator-"
                    "and-braiding@v1"),
                "fusion_coordinate_count": len(constructed["F"]),
                "braiding_coordinate_count": len(constructed["R"]),
                "every_constructed_coordinate_is_exact_one": True,
                "solver_invoked": False,
                "verifier_invoked": False,
                "spec_sha256": _sha256(constructed_raw),
                "spec": constructed,
            },
        })
    observed = tuple(
        (row["workload_ordinal"], row["ring_ordinal"]) for row in selected)
    if observed != _EXPECTED_SELECTION or rejected != 42:
        _reject("rank-eight pointed constructive partition changed")
    return {
        "implementation": _implementation_reference(),
        "input_workload": {
            "schema": workload["schema"],
            "workload_id": workload["workload_id"],
            "byte_count": len(workload_raw),
            "sha256": _sha256(workload_raw),
            "realization_work_item_count": 45,
        },
        "selection": {
            "profile": "exhaustive-finite-abelian-group-law-from-exact-N@v1",
            "input_count": 45,
            "selected_count": len(selected),
            "nonpointed_or_nonabelian_count": rejected,
            "selected_workload_ordinals": [
                row["workload_ordinal"] for row in selected],
            "selected_ring_ordinals": [row["ring_ordinal"] for row in selected],
            "all_input_rows_inspected": True,
            "external_database_consumed": False,
            "prior_solver_outcome_consumed": False,
            "resource_cap_applied": False,
            "timeout_applied": False,
        },
        "rows": selected,
        "checks": {
            "complete_45_item_accounting": True,
            "selected_plus_rejected_equals_input": len(selected) + rejected == 45,
            "every_selected_group_axiom_checked_on_complete_table": True,
            "every_selected_spec_has_complete_strict_unit_F_and_R": True,
            "all_constructed_values_are_exact_rational_one": True,
            "solver_invocation_count": 0,
            "verifier_invocation_count": 0,
        },
        "boundary": {
            "construction_candidate_materialized": True,
            "local_verifier_executed": False,
            "local_validity_established": False,
            "pointed_constructor_exhausts_nonpointed_realizations": False,
            "remaining_general_realization_work_item_count": 42,
            "category_identity_computed": False,
            "novelty_computed": False,
        },
        "authorities": dict(_FALSE_AUTHORITIES),
    }


def build_construction(workload_path: Path | str = _WORKLOAD_PATH):
    workload, workload_raw = _load_workload(Path(workload_path))
    body = _body(workload, workload_raw)
    document = {
        "schema": SCHEMA,
        "construction_id": ID_PREFIX + _sha256(CI.canonical_bytes(body)),
        "body": body,
    }
    return validate_construction(document, workload_path)


def validate_construction(document, workload_path: Path | str = _WORKLOAD_PATH):
    try:
        _validator().validate(document)
    except jsonschema.ValidationError as exc:
        raise Rank8PointedConstructionRejected(
            "rank-eight pointed construction fails its strict schema") from exc
    workload, workload_raw = _load_workload(Path(workload_path))
    rebuilt_body = _body(workload, workload_raw)
    rebuilt = {
        "schema": SCHEMA,
        "construction_id": ID_PREFIX + _sha256(
            CI.canonical_bytes(rebuilt_body)),
        "body": rebuilt_body,
    }
    if CI.canonical_bytes(document) != CI.canonical_bytes(rebuilt):
        _reject("rank-eight pointed construction differs from exact inputs")
    return document


def write_construction(path: Path | str, document) -> None:
    _validator().validate(document)
    selected = Path(path).absolute()
    parent = selected.parent
    if parent.is_symlink() or not parent.is_dir() or selected.exists():
        _reject("rank-eight pointed construction output must be fresh")
    raw = CI.canonical_bytes(document)
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0)
    descriptor = os.open(selected, flags, 0o600)
    try:
        offset = 0
        while offset < len(raw):
            written = os.write(descriptor, raw[offset:])
            if written <= 0:
                _reject("rank-eight pointed construction write made no progress")
            offset += written
        os.fsync(descriptor)
    finally:
        os.close(descriptor)
    directory = os.open(parent, os.O_RDONLY)
    try:
        os.fsync(directory)
    finally:
        os.close(directory)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--workload", default=str(_WORKLOAD_PATH))
    parser.add_argument("--output", required=True)
    arguments = parser.parse_args(argv)
    document = build_construction(arguments.workload)
    write_construction(arguments.output, document)
    validate_construction(document, arguments.workload)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
