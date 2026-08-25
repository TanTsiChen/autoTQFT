#!/usr/bin/env python3
"""Source-blind A1 level-7 route inside the rank-eight workload.

The exact A1 fusion rule is canonicalized under based-ring relabeling and
compared with all 45 rank-eight realization work items.  The unique match is
an operational/theoretical route for importing a future exact A1 level-7
construction.  It is not itself an F/R proposal, a solver skip, a category
verdict, or a claim that the matched ring has only one categorification.
"""

from __future__ import annotations

import argparse
import functools
import hashlib
import os
from pathlib import Path

import jsonschema

import canonical_identity as CI
import category_l0_rank8_pointed_construction_candidate as CONSTRUCTION
import kb_identity_v2 as K2
import symmetry_a1_s0 as A1


SCHEMA = "category-l0-rank8-a1-level7-route@v1-candidate"
ID_PREFIX = "category-l0-rank8-a1-level7-route-sha256-"
IMPLEMENTATION_PREFIX = (
    "category-l0-rank8-a1-level7-route-implementation-sha256-")
LEVEL = 7
RANK = 8
EXPECTED_WORKLOAD_ORDINAL = 31
EXPECTED_RING_ORDINAL = 14

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parent
_SCHEMA_PATH = (
    _HERE / "schemas" /
    "category_l0_rank8_a1_level7_route_v1_candidate.schema.json")
_WORKLOAD_PATH = (
    _HERE / "category_l0_rank8_realization_workload_v1_candidate.json")
_SOURCE_PATHS = (
    "prototype/category_l0_rank8_a1_level7_route_candidate.py",
    "prototype/schemas/category_l0_rank8_a1_level7_route_v1_candidate.schema.json",
    "prototype/category_l0_rank8_pointed_construction_candidate.py",
    "prototype/category_l0_rank8_realization_workload_candidate.py",
    "prototype/schemas/category_l0_rank8_realization_workload_v1_candidate.schema.json",
    "prototype/category_l0_rank8_realization_workload_v1_candidate.json",
    "prototype/symmetry_a1_s0.py",
    "prototype/kb_identity_v2.py",
    "prototype/canonical_identity.py",
    "requirements.txt",
)
_FALSE_AUTHORITIES = {
    "scientific_authority": False,
    "construction_authority": False,
    "category_validity_authority": False,
    "category_identity_authority": False,
    "categorification_exhaustion_authority": False,
    "general_solver_skip_authority": False,
    "symmetry_member_import_authority": False,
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


class Rank8A1Level7RouteRejected(ValueError):
    """The workload, A1 fusion rule, or unique exact route changed."""


def _reject(message):
    raise Rank8A1Level7RouteRejected(message)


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
    except (OSError, TypeError, UnicodeDecodeError, ValueError) as exc:
        raise Rank8A1Level7RouteRejected(
            "rank-eight A1 route schema is unavailable") from exc
    jsonschema.Draft202012Validator.check_schema(schema)
    return jsonschema.Draft202012Validator(schema)


def _canonical_key(labels, unit, rows):
    try:
        key = K2.canonical_based_ring(labels, unit, rows)
    except ValueError as exc:
        raise Rank8A1Level7RouteRejected(
            "rank-eight A1 route input is not a based ring") from exc
    raw = CI.canonical_bytes(key)
    return key, {
        "schema": key["schema"],
        "rank": key["rank"],
        "dual_pair_count": key["dual_pair_count"],
        "automorphism_order": key["automorphism_order"],
        "byte_count": len(raw),
        "sha256": _sha256(raw),
    }


def _body():
    workload, workload_raw = CONSTRUCTION._load_workload(_WORKLOAD_PATH)
    target_rows = A1._fusion_rows(LEVEL)
    try:
        A1._verify_fusion(LEVEL, target_rows)
    except ValueError as exc:
        raise Rank8A1Level7RouteRejected(
            "A1 level-7 fusion rule failed exact replay") from exc
    target_key, target_summary = _canonical_key(
        [str(label) for label in range(RANK)], "0", target_rows)
    matches = []
    compared = []
    for row in workload["body"]["rows"]:
        spec = row["solver_spec"]
        key, summary = _canonical_key(spec["labels"], spec["unit"], spec["N"])
        equal = key == target_key
        compared.append({
            "workload_ordinal": row["workload_ordinal"],
            "ring_ordinal": row["ring_ordinal"],
            "based_ring_key_sha256": summary["sha256"],
            "matches_a1_level7": equal,
        })
        if equal:
            matches.append((row, summary))
    if len(matches) != 1:
        _reject("A1 level-7 route is not unique in the rank-eight workload")
    matched, matched_summary = matches[0]
    if (
            matched["workload_ordinal"] != EXPECTED_WORKLOAD_ORDINAL or
            matched["ring_ordinal"] != EXPECTED_RING_ORDINAL or
            matched_summary != target_summary or
            len(target_rows) != 120 or
            matched["routing_profile"] != {
                "fusion_coordinate_count": 2975,
                "nonzero_n_coordinate_count": 120,
                "pentagon_raw_row_count": 540352,
            }):
        _reject("A1 level-7 route target changed")
    return {
        "implementation": _implementation_reference(),
        "input_workload": {
            "schema": workload["schema"],
            "workload_id": workload["workload_id"],
            "byte_count": len(workload_raw),
            "sha256": _sha256(workload_raw),
            "realization_work_item_count": 45,
        },
        "symmetry_source": {
            "family": "A1",
            "level": LEVEL,
            "rank": RANK,
            "fusion_nonzero_row_count": len(target_rows),
            "based_ring_key": target_summary,
            "fusion_rule_independently_checked": True,
        },
        "comparison": {
            "profile": "exact_based_ring_isomorphism_canonical_key@v1",
            "workload_row_count": 45,
            "compared_row_count": len(compared),
            "match_count": 1,
            "unmatched_row_count": 44,
            "all_workload_rows_compared": True,
            "rows": compared,
        },
        "route": {
            "workload_ordinal": matched["workload_ordinal"],
            "ring_ordinal": matched["ring_ordinal"],
            "ring_sha256": matched["ring_sha256"],
            "solver_spec_sha256": matched["solver_spec_sha256"],
            "routing_profile": _copy_exact(matched["routing_profile"]),
            "based_ring_key": matched_summary,
            "future_source": "exact_A1_level7_symmetry_member_artifact",
            "symmetry_member_materialized": False,
            "F_R_coordinates_imported": False,
            "local_verifier_executed": False,
            "matched_work_item_removed_from_search_denominator": False,
        },
        "boundary": {
            "structural_route_established": True,
            "one_general_GB_target_avoidable_if_future_import_verifies": True,
            "other_categorifications_of_same_ring_not_excluded": True,
            "remaining_work_items_not_routed_by_this_result": 44,
            "external_database_consumed": False,
        },
        "authorities": dict(_FALSE_AUTHORITIES),
    }


def build_route():
    body = _body()
    document = {
        "schema": SCHEMA,
        "route_id": ID_PREFIX + _sha256(CI.canonical_bytes(body)),
        "body": body,
    }
    return _validate_outer(document)


def _validate_outer(document):
    try:
        _validator().validate(document)
    except jsonschema.ValidationError as exc:
        raise Rank8A1Level7RouteRejected(
            "rank-eight A1 route fails its strict schema") from exc
    if document["route_id"] != ID_PREFIX + _sha256(
            CI.canonical_bytes(document["body"])):
        _reject("rank-eight A1 route content address changed")
    return document


def validate_route(document):
    _validate_outer(document)
    expected_body = _body()
    expected = {
        "schema": SCHEMA,
        "route_id": ID_PREFIX + _sha256(CI.canonical_bytes(expected_body)),
        "body": expected_body,
    }
    if CI.canonical_bytes(document) != CI.canonical_bytes(expected):
        _reject("rank-eight A1 route differs from exact source inputs")
    return document


def write_route(path, document):
    validate_route(document)
    selected = Path(path).absolute()
    if selected.exists() or selected.is_symlink() or not selected.parent.is_dir():
        _reject("rank-eight A1 route output must be one fresh file")
    raw = CI.canonical_bytes(document)
    descriptor = os.open(
        selected,
        os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0),
        0o600)
    try:
        offset = 0
        while offset < len(raw):
            written = os.write(descriptor, raw[offset:])
            if written <= 0:
                _reject("rank-eight A1 route write made no progress")
            offset += written
        os.fsync(descriptor)
    finally:
        os.close(descriptor)
    directory = os.open(selected.parent, os.O_RDONLY)
    try:
        os.fsync(directory)
    finally:
        os.close(directory)


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--output")
    args = parser.parse_args(argv)
    if not args.check and args.output is None:
        print("rank8 A1 level7 route: UNRUN (use --check or --output)")
        return 0
    document = build_route()
    if args.output is not None:
        write_route(args.output, document)
    print(
        "rank8 A1 level7 route: MATCH workload=31 ring=14 "
        "F=2975 pentagon_rows=540352 import=UNRUN")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
