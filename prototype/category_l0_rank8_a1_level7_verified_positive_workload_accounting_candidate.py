#!/usr/bin/env python3
"""Extend the rank-eight positive accounting from 6+39 to 7+38.

This successor retains the exact six-row accounting unchanged and adds the
publicly reopened A1 level-7 C7 assurance at workload ordinal 31.  It records
an eligible future schedule decision but never activates a solver skip.
"""

from __future__ import annotations

import argparse
import functools
import hashlib
from pathlib import Path

import jsonschema

import canonical_identity as CI
import category_l0_rank8_a1_level7_independent_c7_candidate as A1_C7
import category_l0_rank8_verified_positive_workload_accounting_candidate as BASE


SCHEMA = (
    "category-l0-rank8-a1-level7-verified-positive-workload-accounting@v1-"
    "candidate")
ID_PREFIX = (
    "category-l0-rank8-a1-level7-verified-positive-workload-accounting-"
    "sha256-")
IMPLEMENTATION_PREFIX = (
    "category-l0-rank8-a1-level7-verified-positive-workload-accounting-"
    "implementation-sha256-")
_DOMAIN = b"autoTQFT\0rank8-a1-level7-positive-workload-accounting@v1\0"
_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parent
_SCHEMA_PATH = (
    _HERE / "schemas" /
    "category_l0_rank8_a1_level7_verified_positive_workload_accounting_v1_candidate.schema.json")
_SOURCE_PATHS = (
    "prototype/category_l0_rank8_a1_level7_verified_positive_workload_accounting_candidate.py",
    "prototype/schemas/category_l0_rank8_a1_level7_verified_positive_workload_accounting_v1_candidate.schema.json",
    "prototype/category_l0_rank8_verified_positive_workload_accounting_candidate.py",
    "prototype/schemas/category_l0_rank8_verified_positive_workload_accounting_v1_candidate.schema.json",
    "prototype/category_l0_rank8_a1_level7_independent_c7_candidate.py",
    "prototype/schemas/category_l0_rank8_a1_level7_independent_c7_v1_candidate.schema.json",
    "prototype/category_l0_rank8_realization_workload_candidate.py",
    "prototype/schemas/category_l0_rank8_realization_workload_v1_candidate.schema.json",
    "prototype/category_l0_rank8_realization_workload_v1_candidate.json",
    "prototype/category_l0_rank8_pointed_selected_scope_candidate.py",
    "prototype/category_l0_rank8_group_rep_independent_c7_candidate.py",
    "prototype/canonical_identity.py",
    "requirements.txt",
)
_A1_AUTHORITY_FIELDS = tuple(A1_C7._FALSE_AUTHORITIES)
_FALSE_AUTHORITIES = dict(BASE._FALSE_AUTHORITIES)


class Rank8A1Level7WorkloadAccountingRejected(ValueError):
    """A predecessor, A1 assurance, or exact 7+38 partition changed."""


def _reject(message):
    raise Rank8A1Level7WorkloadAccountingRejected(message)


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
        raise Rank8A1Level7WorkloadAccountingRejected(
            "rank-eight 7+38 accounting schema is unavailable") from exc
    return jsonschema.Draft202012Validator(schema)


def _require_a1(a1):
    if (
            a1.get("member_count") != 1 or
            a1.get("source") != "A1_LEVEL_7" or
            a1.get("workload_ordinal") != 31 or
            a1.get("ring_ordinal") != 14 or
            a1.get("joint_replay_count") != 1 or
            a1.get("all_independent_sp2_envelopes_agreed") is not True or
            a1.get("public_durable_reopen_passed") is not True):
        _reject("rank-eight A1 level-7 assurance summary changed")
    if any(a1.get(field) is not False for field in _A1_AUTHORITY_FIELDS):
        _reject("rank-eight A1 level-7 assurance acquired authority")


def _predecessor_reference(predecessor):
    raw = CI.canonical_bytes(predecessor)
    return {
        "schema": predecessor["schema"],
        "accounting_id": predecessor["accounting_id"],
        "byte_count": len(raw),
        "sha256": _sha256(raw),
        "resolved_work_item_count": 6,
        "remaining_work_item_count": 39,
    }


def _body(pointed, group, a1):
    _require_a1(a1)
    try:
        predecessor = BASE.build(pointed, group)
        workload, _raw = BASE._workload()
    except (BASE.Rank8VerifiedPositiveWorkloadAccountingRejected,
            OSError, TypeError, ValueError) as exc:
        raise Rank8A1Level7WorkloadAccountingRejected(
            "rank-eight 6+39 predecessor accounting is invalid") from exc
    workload_rows = workload["body"]["rows"]
    by_ordinal = {row["workload_ordinal"]: row for row in workload_rows}
    source = by_ordinal.get(31)
    if source is None or source["ring_ordinal"] != 14:
        _reject("rank-eight workload ordinal 31 changed")
    a1_row = {
        **BASE._row_projection(source),
        "resolution_route": "A1_LEVEL7_SYMMETRY_C7",
        "realization_label": "A1_LEVEL_7",
        "upstream_root_id": a1["assurance_id"],
        "upstream_manifest_id": a1["manifest_id"],
        "complete_category_realization_verified": True,
        "eligible_for_separate_solver_skip_activation": True,
        "solver_skip_activated": False,
    }
    prior_body = predecessor["body"]
    if any(row["workload_ordinal"] == 31 for row in prior_body["resolved_rows"]):
        _reject("rank-eight A1 row was already resolved by the predecessor")
    resolved = _copy_exact(prior_body["resolved_rows"]) + [a1_row]
    resolved.sort(key=lambda row: row["workload_ordinal"])
    remaining = [
        _copy_exact(row) for row in prior_body["remaining_rows"]
        if row["workload_ordinal"] != 31]
    if (
            [row["workload_ordinal"] for row in resolved] !=
                [1, 2, 3, 11, 12, 17, 31] or
            len(remaining) != 38 or
            [row["workload_ordinal"] for row in remaining] != [
                ordinal for ordinal in range(1, 46)
                if ordinal not in {1, 2, 3, 11, 12, 17, 31}]):
        _reject("rank-eight 7+38 partition changed")
    return {
        "authority": (
            "bounded_verified_positive_accounting_candidate_"
            "no_solver_skip_or_census_authority"),
        "implementation": _implementation(),
        "predecessor_accounting": _predecessor_reference(predecessor),
        "input_workload": _copy_exact(prior_body["input_workload"]),
        "pointed_scope": _copy_exact(prior_body["pointed_scope"]),
        "group_rep_assurance": _copy_exact(prior_body["group_rep_assurance"]),
        "a1_level7_assurance": {
            "assurance_id": a1["assurance_id"],
            "manifest_id": a1["manifest_id"],
            "source_identity_id": a1["source_identity_id"],
            "member_count": 1,
            "joint_replay_count": 1,
            "all_independent_sp2_envelopes_agreed": True,
            "public_durable_reopen_passed": True,
        },
        "resolved_rows": resolved,
        "remaining_rows": remaining,
        "input_work_item_count": 45,
        "resolved_work_item_count": 7,
        "remaining_work_item_count": 38,
        "exact_partition_established": True,
        "all_upstream_roots_publicly_reopened": True,
        "category_algebra_recomputed": False,
        "solver_skip_activation_performed": False,
        "search_schedule_mutated": False,
        "authorities": dict(_FALSE_AUTHORITIES),
    }


def validate(document, pointed, group, a1):
    try:
        _validator().validate(document)
    except jsonschema.ValidationError as exc:
        raise Rank8A1Level7WorkloadAccountingRejected(
            "rank-eight 7+38 accounting fails its strict schema") from exc
    body = document["body"]
    if (
            document["accounting_id"] != ID_PREFIX + _sha256(
                _DOMAIN + CI.canonical_bytes(body)) or
            any(body["authorities"].get(field) is not value
                for field, value in _FALSE_AUTHORITIES.items()) or
            body != _body(pointed, group, a1)):
        _reject("rank-eight 7+38 accounting identity or inputs changed")
    return document


def build(pointed_summary, group_summary, a1_summary):
    pointed = _copy_exact(pointed_summary)
    group = _copy_exact(group_summary)
    a1 = _copy_exact(a1_summary)
    body = _body(pointed, group, a1)
    document = {
        "schema": SCHEMA,
        "accounting_id": ID_PREFIX + _sha256(
            _DOMAIN + CI.canonical_bytes(body)),
        "body": body,
    }
    return validate(document, pointed, group, a1)


def _bind_archived_builder(pointed_reopen, group_reopen, a1_reopen):
    def build_from_archives(pointed_arguments, group_arguments, a1_arguments):
        if (
                not isinstance(pointed_arguments, tuple) or
                len(pointed_arguments) != 10 or
                not isinstance(group_arguments, tuple) or
                len(group_arguments) != 8 or
                not isinstance(a1_arguments, tuple) or
                len(a1_arguments) != 8):
            _reject("rank-eight 7+38 archive arguments changed")
        try:
            pointed = pointed_reopen(*pointed_arguments)
            group = group_reopen(*group_arguments)
            a1 = a1_reopen(*a1_arguments)
        except (
                BASE.POINTED.Rank8PointedSelectedScopeRejected,
                BASE.GROUP_C7.Rank8GroupRepIndependentC7Rejected,
                A1_C7.Rank8A1Level7IndependentC7Rejected,
                OSError, TypeError, ValueError) as exc:
            raise Rank8A1Level7WorkloadAccountingRejected(
                "one rank-eight 7+38 archive did not publicly reopen") from exc
        return build(pointed, group, a1)
    return build_from_archives


build_from_archives = _bind_archived_builder(
    BASE.POINTED.reopen, BASE.GROUP_C7.reopen, A1_C7.reopen)


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.parse_args(argv)
    print("rank8 A1 level7 7+38 workload accounting: UNRUN (Python API only)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
