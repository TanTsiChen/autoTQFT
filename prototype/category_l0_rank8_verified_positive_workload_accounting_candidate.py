#!/usr/bin/env python3
"""Account for six proved-positive rows without activating solver skips.

The candidate joins the public reopen summaries of the three pointed rank-eight
objects and the three group-representation objects against the fixed 45-row
multiplicity-free realization workload.  It establishes only an exact 6+39
partition candidate.  A separate reviewed activation must decide whether a
runner may omit any of the six known-positive rows.
"""

from __future__ import annotations

import argparse
import functools
import hashlib
from pathlib import Path

import jsonschema

import canonical_identity as CI
import category_l0_rank8_group_rep_independent_c7_candidate as GROUP_C7
import category_l0_rank8_pointed_construction_candidate as WORKLOAD_LOADER
import category_l0_rank8_pointed_selected_scope_candidate as POINTED
import category_l0_rank8_realization_workload_candidate as WORKLOAD


SCHEMA = "category-l0-rank8-verified-positive-workload-accounting@v1-candidate"
ID_PREFIX = (
    "category-l0-rank8-verified-positive-workload-accounting-sha256-")
IMPLEMENTATION_PREFIX = (
    "category-l0-rank8-verified-positive-workload-accounting-"
    "implementation-sha256-")
_DOMAIN = b"autoTQFT\0rank8-verified-positive-workload-accounting@v1\0"
_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parent
_SCHEMA_PATH = (
    _HERE / "schemas" /
    "category_l0_rank8_verified_positive_workload_accounting_v1_candidate.schema.json")
_WORKLOAD_PATH = (
    _HERE / "category_l0_rank8_realization_workload_v1_candidate.json")
_SOURCE_PATHS = (
    "prototype/category_l0_rank8_verified_positive_workload_accounting_candidate.py",
    "prototype/schemas/category_l0_rank8_verified_positive_workload_accounting_v1_candidate.schema.json",
    "prototype/category_l0_rank8_realization_workload_candidate.py",
    "prototype/schemas/category_l0_rank8_realization_workload_v1_candidate.schema.json",
    "prototype/category_l0_rank8_realization_workload_v1_candidate.json",
    "prototype/category_l0_rank8_pointed_construction_candidate.py",
    "prototype/category_l0_rank8_pointed_selected_scope_candidate.py",
    "prototype/schemas/category_l0_rank8_pointed_selected_scope_v1_candidate.schema.json",
    "prototype/category_l0_rank8_group_rep_independent_c7_candidate.py",
    "prototype/schemas/category_l0_rank8_group_rep_independent_c7_v1_candidate.schema.json",
    "prototype/category_l0_rank8_group_rep_constructions_candidate.py",
)
_POINTED_ROWS = ((7, "C2xC2xC2"), (71, "C4xC2"), (89, "C8"))
_GROUP_ROWS = (
    ("Rep(D20)", 11, 1),
    ("Rep(D26)", 17, 34),
    ("Rep(Dic5)", 12, 56),
)
_GROUP_ORDER = tuple(row[0] for row in _GROUP_ROWS)
_POINTED_AUTHORITY_FIELDS = tuple(POINTED._FALSE_AUTHORITIES)
_GROUP_AUTHORITY_FIELDS = tuple(GROUP_C7._FALSE_AUTHORITIES)
_FALSE_AUTHORITIES = {
    "scientific_authority": False,
    "category_validity_authority": False,
    "category_identity_authority": False,
    "general_solver_skip_authority": False,
    "workload_schedule_activation_authority": False,
    "categorification_exhaustion_authority": False,
    "external_comparison_authority": False,
    "novelty_authority": False,
    "admission_authority": False,
    "release_authority": False,
    "writer_authority": False,
    "product_authority": False,
    "resume_authority": False,
    "standalone_authority": False,
}


class Rank8VerifiedPositiveWorkloadAccountingRejected(ValueError):
    """One upstream closure, workload row, or exact partition changed."""


def _reject(message):
    raise Rank8VerifiedPositiveWorkloadAccountingRejected(message)


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _binding(relative):
    raw = (_ROOT / relative).read_bytes()
    return {"path": relative, "byte_count": len(raw), "sha256": _sha256(raw)}


def _implementation():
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
    except (OSError, TypeError, UnicodeError, ValueError,
            jsonschema.SchemaError) as exc:
        raise Rank8VerifiedPositiveWorkloadAccountingRejected(
            "rank-eight workload accounting schema is unavailable") from exc
    return jsonschema.Draft202012Validator(schema)


def _workload():
    try:
        document, raw = WORKLOAD_LOADER._load_workload(_WORKLOAD_PATH)
    except (WORKLOAD_LOADER.Rank8PointedConstructionRejected,
            OSError, TypeError, ValueError) as exc:
        raise Rank8VerifiedPositiveWorkloadAccountingRejected(
            "rank-eight realization workload is unavailable") from exc
    rows = document["body"]["rows"]
    if (document["body"]["totals"]["realization_work_item_count"] != 45 or
            len(rows) != 45 or
            [row["workload_ordinal"] for row in rows] != list(range(1, 46))):
        _reject("rank-eight realization workload denominator changed")
    return document, raw


def _row_projection(row):
    return {
        "workload_ordinal": row["workload_ordinal"],
        "ring_ordinal": row["ring_ordinal"],
        "ring_sha256": row["ring_sha256"],
        "solver_spec_sha256": row["solver_spec_sha256"],
    }


def _require_summaries(pointed, group):
    if (
            pointed.get("ring_ordinals") != [7, 71, 89] or
            pointed.get("group_isomorphism_types") !=
                ["C2xC2xC2", "C4xC2", "C8"] or
            pointed.get("selected_scope_class_count") != 3 or
            pointed.get("remaining_general_realization_work_item_count") != 42 or
            pointed.get("selected_scope_partition_established") is not True or
            pointed.get("public_durable_reopen_passed") is not True or
            group.get("category_families") != list(_GROUP_ORDER) or
            group.get("member_count") != 3 or
            group.get("joint_replay_count") != 3 or
            group.get("all_independent_sp2_envelopes_agreed") is not True or
            group.get("public_durable_reopen_passed") is not True):
        _reject("one verified-positive upstream summary changed")
    if any(pointed.get(field) is not False
           for field in _POINTED_AUTHORITY_FIELDS):
        _reject("pointed selected scope acquired unexpected authority")
    if any(group.get(field) is not False
           for field in _GROUP_AUTHORITY_FIELDS):
        _reject("group C7 assurance acquired unexpected authority")


def _body(pointed, group):
    _require_summaries(pointed, group)
    workload, workload_raw = _workload()
    rows = workload["body"]["rows"]
    by_ring = {row["ring_ordinal"]: row for row in rows}
    by_ordinal = {row["workload_ordinal"]: row for row in rows}
    if len(by_ring) != 45 or len(by_ordinal) != 45:
        _reject("rank-eight workload rows are not unique")
    resolved = []
    for ring, realization_label in _POINTED_ROWS:
        row = by_ring.get(ring)
        if row is None:
            _reject("pointed scope row is absent from the workload")
        resolved.append({
            **_row_projection(row),
            "resolution_route": "POINTED_SELECTED_SCOPE",
            "realization_label": realization_label,
            "upstream_root_id": pointed["scope_id"],
            "upstream_manifest_id": pointed["manifest_id"],
            "complete_category_realization_verified": True,
            "eligible_for_separate_solver_skip_activation": True,
            "solver_skip_activated": False,
        })
    for family, workload_ordinal, ring_ordinal in _GROUP_ROWS:
        row = by_ordinal.get(workload_ordinal)
        if row is None or row["ring_ordinal"] != ring_ordinal:
            _reject("group-representation row is absent from the workload")
        resolved.append({
            **_row_projection(row),
            "resolution_route": "GROUP_REPRESENTATION_C7",
            "realization_label": family,
            "upstream_root_id": group["assurance_id"],
            "upstream_manifest_id": group["manifest_id"],
            "complete_category_realization_verified": True,
            "eligible_for_separate_solver_skip_activation": True,
            "solver_skip_activated": False,
        })
    resolved.sort(key=lambda row: row["workload_ordinal"])
    resolved_ordinals = [row["workload_ordinal"] for row in resolved]
    if resolved_ordinals != [1, 2, 3, 11, 12, 17]:
        _reject("verified-positive workload rows overlap or changed")
    remaining = [
        _row_projection(row) for row in rows
        if row["workload_ordinal"] not in set(resolved_ordinals)]
    if (len(remaining) != 39 or
            [row["workload_ordinal"] for row in remaining] !=
                [ordinal for ordinal in range(1, 46)
                 if ordinal not in set(resolved_ordinals)]):
        _reject("verified-positive workload partition is incomplete")
    return {
        "authority": (
            "bounded_verified_positive_accounting_candidate_"
            "no_solver_skip_or_census_authority"),
        "implementation": _implementation(),
        "input_workload": {
            "workload_id": workload["workload_id"],
            "byte_count": len(workload_raw),
            "sha256": _sha256(workload_raw),
            "work_item_count": 45,
        },
        "pointed_scope": {
            "scope_id": pointed["scope_id"],
            "manifest_id": pointed["manifest_id"],
            "selected_scope_class_count": 3,
            "public_durable_reopen_passed": True,
        },
        "group_rep_assurance": {
            "assurance_id": group["assurance_id"],
            "manifest_id": group["manifest_id"],
            "source_identity_id": group["source_identity_id"],
            "member_count": 3,
            "joint_replay_count": 3,
            "all_independent_sp2_envelopes_agreed": True,
            "public_durable_reopen_passed": True,
        },
        "resolved_rows": resolved,
        "remaining_rows": remaining,
        "input_work_item_count": 45,
        "resolved_work_item_count": 6,
        "remaining_work_item_count": 39,
        "exact_partition_established": True,
        "all_upstream_roots_publicly_reopened": True,
        "category_algebra_recomputed": False,
        "solver_skip_activation_performed": False,
        "search_schedule_mutated": False,
        "authorities": dict(_FALSE_AUTHORITIES),
    }


def validate(document, pointed, group):
    try:
        _validator().validate(document)
    except jsonschema.ValidationError as exc:
        raise Rank8VerifiedPositiveWorkloadAccountingRejected(
            "rank-eight workload accounting fails its strict schema") from exc
    body = document["body"]
    if (document["accounting_id"] != ID_PREFIX + _sha256(
            _DOMAIN + CI.canonical_bytes(body)) or
            any(body["authorities"].get(field) is not value
                for field, value in _FALSE_AUTHORITIES.items())):
        _reject("rank-eight workload accounting identity or authority changed")
    if body != _body(pointed, group):
        _reject("rank-eight workload accounting differs from exact inputs")
    return document


def build(pointed_summary, group_summary):
    """Build an authority-free 6+39 accounting candidate."""
    pointed = _copy_exact(pointed_summary)
    group = _copy_exact(group_summary)
    body = _body(pointed, group)
    document = {
        "schema": SCHEMA,
        "accounting_id": ID_PREFIX + _sha256(
            _DOMAIN + CI.canonical_bytes(body)),
        "body": body,
    }
    return validate(document, pointed, group)


def _bind_archived_builder(pointed_reopen, group_reopen):
    def build_from_archives(pointed_arguments, group_arguments):
        if (not isinstance(pointed_arguments, tuple) or
                len(pointed_arguments) != 10 or
                not isinstance(group_arguments, tuple) or
                len(group_arguments) != 8):
            _reject("rank-eight workload accounting archive arguments changed")
        try:
            pointed = pointed_reopen(*pointed_arguments)
            group = group_reopen(*group_arguments)
        except (POINTED.Rank8PointedSelectedScopeRejected,
                GROUP_C7.Rank8GroupRepIndependentC7Rejected,
                OSError, TypeError, ValueError) as exc:
            raise Rank8VerifiedPositiveWorkloadAccountingRejected(
                "one verified-positive archive did not publicly reopen") from exc
        return build(pointed, group)
    return build_from_archives


build_from_archives = _bind_archived_builder(POINTED.reopen, GROUP_C7.reopen)


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.parse_args(argv)
    print("rank8 verified-positive workload accounting: UNRUN (Python API only)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
