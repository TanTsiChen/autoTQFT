#!/usr/bin/env python3
"""Complete source-blind realization queue for the rank-eight L0 survivors.

The queue consumes the exact 96-ring replay, its 51/45/0 cheap-obstruction
partition, and the independent Julia/Nemo assurance.  Every one of the 45
undecided rings is retained exactly once.  Ordering uses only cheap structural
integers derived from N: scalar F-coordinate count, pentagon row count,
nonzero N-coordinate count, and finally the original replay ordinal.

The order is operational scheduling evidence, not a categorifiability score.
It applies no subset, timeout, cap, external-database lookup, or solver result,
and grants no authority to skip or accept a ring.
"""

from __future__ import annotations

import argparse
import functools
import hashlib
import importlib.metadata
import os
from pathlib import Path
import platform
import re
import stat
import sys
from typing import Any

import jsonschema

import canonical_identity as CI
import category_l0_obstruction_partition_candidate as PARTITION
import db_schema as DBS
import spine_origin as ORIGIN


SCHEMA = "category-l0-rank8-realization-workload@v1-candidate"
ID_PREFIX = "category-l0-rank8-realization-workload-sha256-"
IMPLEMENTATION_PREFIX = (
    "category-l0-rank8-realization-workload-implementation-sha256-")
UNDECIDED = PARTITION.UNDECIDED

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parent
_SCHEMA_PATH = (
    _HERE / "schemas" /
    "category_l0_rank8_realization_workload_v1_candidate.schema.json")
_SHA256 = re.compile(r"^[0-9a-f]{64}$")

_REPLAY_SHA256 = (
    "f176610847b2ac11161a3d1a2f187df701a5e56b8e02ed981b8938d207a06bdd")
_PARTITION_SHA256 = (
    "9a5444f6e42b8ad043b373dc6d2d9c7b84c82a45bfe9173b87ab122b99310733")
_PARTITION_ID = (
    "category-l0-obstruction-partition-sha256-"
    "70da20d0ef7ce347cc19e5c9ab003f8d946db3ed7280845c41acd463938ad5b5")
_ASSURANCE_SHA256 = (
    "fcb91b086069320e795da290c728010db1c9356b83d2e89e68cdf2e26744571c")
_ASSURANCE_ID = (
    "category-l0-obstruction-independent-assurance-sha256-"
    "d5ae89266a4fd5551fe18a2df1680422415d1f36c19e1ea37fad923f79d57daf")

_SOURCE_PATHS = (
    "prototype/category_l0_rank8_realization_workload_candidate.py",
    "prototype/schemas/category_l0_rank8_realization_workload_v1_candidate.schema.json",
    "prototype/category_l0_obstruction_partition_candidate.py",
    "prototype/schemas/category_l0_obstruction_partition_v1_candidate.schema.json",
    "prototype/schemas/category_l0_obstruction_independent_assurance_v1_candidate.schema.json",
    "prototype/canonical_identity.py",
    "prototype/db_schema.py",
    "prototype/spine_origin.py",
    "prototype/schemas/spec_v3.schema.json",
    "requirements.txt",
)

_REQUIREMENT_DISTRIBUTIONS = (
    "attrs", "jsonschema", "jsonschema-specifications", "mpmath", "numpy",
    "referencing", "rpds-py", "sympy", "typing_extensions",
)

_FALSE_AUTHORITIES = {
    "scientific_authority": False,
    "categorifiability_authority": False,
    "category_validity_authority": False,
    "solver_skip_authority": False,
    "activation_authority": False,
    "admission_authority": False,
    "release_authority": False,
    "writer_authority": False,
    "product_authority": False,
    "resume_authority": False,
    "standalone_authority": False,
}


class Rank8RealizationWorkloadRejected(ValueError):
    """The fixed replay/partition/assurance join is not exact."""


def _reject(message: str) -> None:
    raise Rank8RealizationWorkloadRejected(message)


def _sha256(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _strict_keys(value: object, keys: set[str], label: str) -> dict[str, Any]:
    if type(value) is not dict or set(value) != keys:
        _reject(label + " has an invalid field set")
    return value


def _read_canonical_file(path: str | os.PathLike[str], label: str):
    selected = Path(path).absolute()
    if selected.is_symlink():
        _reject(label + " is a symbolic link")
    try:
        info = selected.stat(follow_symlinks=False)
        raw = selected.read_bytes()
    except OSError as exc:
        raise Rank8RealizationWorkloadRejected(
            label + " is unavailable") from exc
    if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
        _reject(label + " is not one regular single-link file")
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise Rank8RealizationWorkloadRejected(
            label + " is not strict JSON") from exc
    if CI.canonical_bytes(document) != raw:
        _reject(label + " is not canonical exact JSON")
    return document, raw


def _binding(relative: str) -> dict[str, Any]:
    raw = (_ROOT / relative).read_bytes()
    return {"path": relative, "byte_count": len(raw), "sha256": _sha256(raw)}


def _source_bindings() -> list[dict[str, Any]]:
    return [_binding(relative) for relative in _SOURCE_PATHS]


def _implementation_reference() -> dict[str, Any]:
    bindings = _source_bindings()
    return {
        "implementation_id": IMPLEMENTATION_PREFIX + _sha256(
            CI.canonical_bytes(bindings)),
        "source_bindings": bindings,
    }


def _runtime_profile() -> dict[str, Any]:
    return {
        "implementation": platform.python_implementation(),
        "python_version": platform.python_version(),
        "optimize": sys.flags.optimize,
        "dependency_versions": {
            name: importlib.metadata.version(name)
            for name in _REQUIREMENT_DISTRIBUTIONS
        },
    }


def _fusion_coordinate_count(spec: dict[str, Any]) -> int:
    labels = spec["labels"]
    unit = spec["unit"]
    support = {(row[0], row[1], row[2]) for row in spec["N"]}
    right_by_input: dict[str, list[tuple[str, str]]] = {}
    outputs: dict[tuple[str, str], list[str]] = {}
    for left, right, output in support:
        if right != unit:
            right_by_input.setdefault(left, []).append((right, output))
        outputs.setdefault((left, right), []).append(output)
    total = 0
    for a, b, e in support:
        if a == unit or b == unit:
            continue
        for c, d in right_by_input.get(e, ()):
            for f in outputs.get((b, c), ()):
                total += (a, f, d) in support
    return total


def _pentagon_raw_row_count(spec: dict[str, Any]) -> int:
    labels = spec["labels"]
    support = {(row[0], row[1], row[2]) for row in spec["N"]}
    total = 0
    for a in labels:
        for b in labels:
            fusion_count = sum((a, b, f) in support for f in labels)
            for c in labels:
                for d in labels:
                    right_count = sum((c, d, l) in support for l in labels)
                    for e in labels:
                        left_count = sum(
                            (g, d, e) in support for g in labels)
                        middle_count = sum(
                            (a, k, e) in support for k in labels)
                        total += (
                            fusion_count * left_count * middle_count *
                            right_count)
    return total


def routing_profile(spec: dict[str, Any]) -> dict[str, int]:
    """Return the exact cheap integers used only to order the full queue."""
    try:
        DBS.validate_spec_v3(spec)
    except (TypeError, ValueError, jsonschema.ValidationError) as exc:
        raise Rank8RealizationWorkloadRejected(
            "realization workload spec is not exact spec@v3") from exc
    if (
            spec.get("indexing") != "scalar@v1" or
            spec.get("multiplicity_free") is not True or
            spec.get("F") != {} or spec.get("R") != {} or
            spec.get("unrecognised") != []):
        _reject("realization workload requires scalar multiplicity-free N only")
    rows = spec["N"]
    support = {(row[0], row[1], row[2]) for row in rows}
    if len(support) != len(rows) or any(
            type(row[3]) is not int or row[3] != 1 for row in rows):
        _reject("realization workload N support is not exact multiplicity one")
    return {
        "nonzero_n_coordinate_count": len(rows),
        "fusion_coordinate_count": _fusion_coordinate_count(spec),
        "pentagon_raw_row_count": _pentagon_raw_row_count(spec),
    }


def _solver_spec(presentation: dict[str, Any], ordinal: int) -> dict[str, Any]:
    """Compile one validated based-ring presentation to exact N-only spec@v3."""
    try:
        labels = presentation["basis_labels"]
        unit = presentation["unit_label"]
        coefficients = presentation["fusion_coefficients"]
        rows = [[row["a"], row["b"], row["c"], row["n"]]
                for row in coefficients]
    except (KeyError, TypeError) as exc:
        raise Rank8RealizationWorkloadRejected(
            "rank-eight presentation cannot compile to solver input") from exc
    spec = {
        "schema": "spec@v3",
        "indexing": "scalar@v1",
        "ring": "L0_R8_%03d" % ordinal,
        "cat": "",
        "labels": labels,
        "unit": unit,
        "N": rows,
        "F": {},
        "R": {},
        "unrecognised": [],
        "multiplicity_free": True,
    }
    routing_profile(spec)
    return spec


def _validate_assurance(document: object, raw: bytes) -> dict[str, Any]:
    if _sha256(raw) != _ASSURANCE_SHA256:
        _reject("rank-eight independent assurance bytes changed")
    try:
        _assurance_validator().validate(document)
    except jsonschema.ValidationError as exc:
        raise Rank8RealizationWorkloadRejected(
            "rank-eight assurance fails its strict schema") from exc
    assurance = _strict_keys(
        document, {"schema", "assurance_id", "body"},
        "rank-eight assurance")
    if assurance["assurance_id"] != _ASSURANCE_ID:
        _reject("rank-eight assurance identity changed")
    body = assurance["body"]
    if (
            body["input_partition_id"] != _PARTITION_ID or
            body["input_partition_sha256"] != _PARTITION_SHA256 or
            body["input_replay_sha256"] != _REPLAY_SHA256 or
            body["rank"] != 8 or body["ring_count"] != 96 or
            body["totals"] != {
                "d_number_decision_count": 96,
                "exact_negative_candidate_count": 51,
                "undecided_by_cheap_obstructions_count": 45,
                "unresolved_count": 0,
            } or
            not all(value is True for value in body["checks"].values()) or
            not all(value is False for value in body["authorities"].values())):
        _reject("rank-eight assurance state changed")
    return assurance


@functools.lru_cache(maxsize=1)
def _assurance_validator():
    schema = CI.loads_exact_json((_HERE / "schemas" / (
        "category_l0_obstruction_independent_assurance_v1_candidate.schema.json"
    )).read_text(encoding="utf-8"))
    jsonschema.Draft202012Validator.check_schema(schema)
    return jsonschema.Draft202012Validator(schema)


@functools.lru_cache(maxsize=1)
def _validator():
    schema = CI.loads_exact_json(_SCHEMA_PATH.read_text(encoding="utf-8"))
    jsonschema.Draft202012Validator.check_schema(schema)
    return jsonschema.Draft202012Validator(schema)


def _body(replay, replay_raw, partition, partition_raw, assurance, assurance_raw):
    if _sha256(replay_raw) != _REPLAY_SHA256:
        _reject("rank-eight replay bytes changed")
    if _sha256(partition_raw) != _PARTITION_SHA256:
        _reject("rank-eight partition bytes changed")
    if partition["partition_id"] != _PARTITION_ID:
        _reject("rank-eight partition identity changed")
    _validate_assurance(assurance, assurance_raw)

    presentations = [
        ORIGIN.based_ring_spec_from_l0_leaf(leaf) for leaf in replay["rings"]]
    partition_rows = partition["body"]["rows"]
    assurance_rows = assurance["body"]["rows"]
    if (
            len(presentations) != 96 or len(partition_rows) != 96 or
            len(assurance_rows) != 96):
        _reject("rank-eight input denominator changed")
    candidates = []
    for ordinal, (leaf, presentation, row, independent) in enumerate(
            zip(replay["rings"], presentations, partition_rows, assurance_rows),
            1):
        ring_raw = CI.canonical_bytes(leaf)
        presentation_raw = CI.canonical_bytes(presentation)
        if (
                row["ring_ordinal"] != ordinal or
                independent["ring_ordinal"] != ordinal or
                row["ring_sha256"] != _sha256(ring_raw) or
                independent["ring_sha256"] != row["ring_sha256"] or
                row["spec_sha256"] != _sha256(presentation_raw) or
                independent["primary_partition_class"] !=
                    row["partition_class"] or
                independent["independent_partition_class"] !=
                    row["partition_class"] or
                independent["primary_independent_class_equal"] is not True or
                independent["primary_independent_conditions_equal"] is not True):
            _reject("rank-eight partition/assurance row join changed")
        if row["partition_class"] == UNDECIDED:
            solver_spec = _solver_spec(presentation, ordinal)
            candidates.append({
                "ring_ordinal": ordinal,
                "ring_sha256": row["ring_sha256"],
                "presentation_sha256": row["spec_sha256"],
                "solver_spec_sha256": _sha256(
                    CI.canonical_bytes(solver_spec)),
                "solver_spec": solver_spec,
                "routing_profile": routing_profile(solver_spec),
                "partition_class": UNDECIDED,
                "independent_assurance_equal": True,
            })
    if len(candidates) != 45:
        _reject("rank-eight undecided denominator changed")
    ordered = sorted(candidates, key=lambda row: (
        row["routing_profile"]["fusion_coordinate_count"],
        row["routing_profile"]["pentagon_raw_row_count"],
        row["routing_profile"]["nonzero_n_coordinate_count"],
        row["ring_ordinal"],
    ))
    rows = [dict(row, workload_ordinal=index) for index, row in enumerate(
        ordered, 1)]
    return {
        "implementation": _implementation_reference(),
        "runtime_profile": _runtime_profile(),
        "inputs": {
            "replay": {
                "schema": replay["schema"], "sha256": _REPLAY_SHA256,
                "byte_count": len(replay_raw), "rank": 8,
                "accepted_ring_count": 96,
                "accepted_ring_list_sha256": replay[
                    "accepted_ring_list_sha256"],
            },
            "partition": {
                "schema": partition["schema"],
                "partition_id": _PARTITION_ID,
                "sha256": _PARTITION_SHA256,
                "byte_count": len(partition_raw),
            },
            "independent_assurance": {
                "schema": assurance["schema"],
                "assurance_id": _ASSURANCE_ID,
                "sha256": _ASSURANCE_SHA256,
                "byte_count": len(assurance_raw),
            },
        },
        "policy": {
            "ordering": (
                "ASCENDING_F_COORDINATES_THEN_PENTAGON_ROWS_THEN_N_ROWS_"
                "THEN_REPLAY_ORDINAL"),
            "source_blind_structural_order_only": True,
            "all_undecided_rings_retained": True,
            "subset_applied": False,
            "resource_cap_applied": False,
            "timeout_applied": False,
            "external_database_consumed": False,
            "prior_solver_outcome_consumed": False,
        },
        "totals": {
            "input_ring_count": 96,
            "exact_negative_candidate_count": 51,
            "realization_work_item_count": 45,
            "unresolved_count": 0,
        },
        "rows": rows,
        "checks": {
            "partition_and_independent_assurance_exactly_joined": True,
            "every_undecided_ring_retained_once": True,
            "every_exact_negative_ring_excluded_once": True,
            "complete_96_ring_accounting": True,
            "every_routing_profile_source_blind": True,
            "ordering_key_total_and_deterministic": True,
        },
        "boundary": {
            "obstruction_survival_is_positive_evidence": False,
            "routing_order_is_categorifiability_score": False,
            "workload_is_category_census": False,
            "workload_may_skip_a_retained_ring": False,
            "solver_or_verifier_executed": False,
        },
        "authorities": dict(_FALSE_AUTHORITIES),
    }


def build_workload(replay_path, partition_path, assurance_path):
    replay, replay_raw = _read_canonical_file(replay_path, "rank-eight replay")
    partition = PARTITION.load_partition(partition_path, replay_path)
    partition_again, partition_raw = _read_canonical_file(
        partition_path, "rank-eight partition")
    if partition_again != partition:
        _reject("rank-eight partition changed during reopen")
    assurance, assurance_raw = _read_canonical_file(
        assurance_path, "rank-eight assurance")
    body = _body(
        replay, replay_raw, partition, partition_raw, assurance, assurance_raw)
    document = {
        "schema": SCHEMA,
        "workload_id": ID_PREFIX + _sha256(CI.canonical_bytes(body)),
        "body": body,
    }
    return validate_workload(
        document, replay_path, partition_path, assurance_path)


def validate_workload(document, replay_path, partition_path, assurance_path):
    try:
        _validator().validate(document)
    except jsonschema.ValidationError as exc:
        raise Rank8RealizationWorkloadRejected(
            "rank-eight workload fails its strict schema") from exc
    replay, replay_raw = _read_canonical_file(replay_path, "rank-eight replay")
    partition = PARTITION.load_partition(partition_path, replay_path)
    partition_again, partition_raw = _read_canonical_file(
        partition_path, "rank-eight partition")
    assurance, assurance_raw = _read_canonical_file(
        assurance_path, "rank-eight assurance")
    if partition_again != partition:
        _reject("rank-eight partition changed during validation")
    rebuilt_body = _body(
        replay, replay_raw, partition, partition_raw, assurance, assurance_raw)
    rebuilt = {
        "schema": SCHEMA,
        "workload_id": ID_PREFIX + _sha256(CI.canonical_bytes(rebuilt_body)),
        "body": rebuilt_body,
    }
    if CI.canonical_bytes(rebuilt) != CI.canonical_bytes(document):
        _reject("rank-eight workload differs from exact current inputs")
    return document


def write_workload(path, document):
    _validator().validate(document)
    selected = Path(path).absolute()
    parent = selected.parent
    if parent.is_symlink() or not parent.is_dir() or selected.exists():
        _reject("rank-eight workload output must be fresh in a real directory")
    raw = CI.canonical_bytes(document)
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0)
    descriptor = os.open(selected, flags, 0o600)
    try:
        offset = 0
        while offset < len(raw):
            written = os.write(descriptor, raw[offset:])
            if written <= 0:
                _reject("rank-eight workload write made no progress")
            offset += written
        os.fsync(descriptor)
    finally:
        os.close(descriptor)
    directory = os.open(parent, os.O_RDONLY)
    try:
        os.fsync(directory)
    finally:
        os.close(directory)


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--replay", required=True)
    parser.add_argument("--partition", required=True)
    parser.add_argument("--assurance", required=True)
    parser.add_argument("--output", required=True)
    arguments = parser.parse_args(argv)
    document = build_workload(
        arguments.replay, arguments.partition, arguments.assurance)
    write_workload(arguments.output, document)
    validate_workload(
        document, arguments.replay, arguments.partition, arguments.assurance)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
