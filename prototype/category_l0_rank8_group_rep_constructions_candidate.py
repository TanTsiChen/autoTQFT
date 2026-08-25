#!/usr/bin/env python3
"""Exact rank-eight finite-group scalar construction fixtures.

The three committed `spec@v3` files are deterministic outputs of the explicit
irreducible/CG/change-of-basis constructor.  This module validates their exact
bytes, complete scalar N/F/R key universes, and unique joins to the rank-eight
workload routes.  It does not persist a verifier receipt, mint an identity, or
remove an item from the general search denominator; those remain downstream
joins through the ordinary category pipeline.
"""

from __future__ import annotations

import functools
import hashlib
from pathlib import Path

import jsonschema

import canonical_identity as CI
import category_l0_rank8_group_rep_routes_candidate as ROUTES
import db_schema as DBS
import kb_identity_v2 as K2


SCHEMA = "category-l0-rank8-group-rep-constructions@v1-candidate"
ID_PREFIX = "category-l0-rank8-group-rep-constructions-sha256-"
IMPLEMENTATION_PREFIX = (
    "category-l0-rank8-group-rep-constructions-implementation-sha256-")

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parent
_SCHEMA_PATH = (
    _HERE / "schemas" /
    "category_l0_rank8_group_rep_constructions_v1_candidate.schema.json")
_SOURCE_PATHS = (
    "prototype/category_l0_rank8_group_rep_constructions_candidate.py",
    "prototype/schemas/category_l0_rank8_group_rep_constructions_v1_candidate.schema.json",
    "prototype/fixtures/rank8_rep_d20.spec.json",
    "prototype/fixtures/rank8_rep_d26.spec.json",
    "prototype/fixtures/rank8_rep_dic5.spec.json",
    "prototype/category_l0_rank8_group_rep_routes_candidate.py",
    "prototype/schemas/category_l0_rank8_group_rep_routes_v1_candidate.schema.json",
    "prototype/category_l0_rank8_pointed_construction_candidate.py",
    "prototype/category_l0_rank8_realization_workload_candidate.py",
    "prototype/schemas/category_l0_rank8_realization_workload_v1_candidate.schema.json",
    "prototype/category_l0_rank8_realization_workload_v1_candidate.json",
    "prototype/db_schema.py",
    "prototype/schemas/spec_v3.schema.json",
    "prototype/kb_identity_v2.py",
    "prototype/canonical_identity.py",
    "prototype/jl/src/FiniteGroupScalarRepCategory.jl",
    "prototype/jl/finite_group_scalar_rep_category_generate.jl",
    "prototype/jl/finite_group_scalar_rep_category_replay.jl",
    "prototype/jl/scientific_exact_verifier_progress.jl",
    "prototype/jl/src/Solve.jl",
    "prototype/jl/src/Verify.jl",
    "prototype/jl/src/Exact.jl",
    "prototype/jl/Project.toml",
    "prototype/jl/Manifest.toml",
    "requirements.txt",
)
_EXPECTED = {
    "Rep(D20)": {
        "path": "prototype/fixtures/rank8_rep_d20.spec.json",
        "byte_count": 39346,
        "sha256": (
            "a5336bc23f2743cb64bcf3f003a10669ac5b37edba6e9f65b90af5991d4c2fb0"),
        "N": 88, "F": 991, "R": 73,
        "workload_ordinal": 11, "ring_ordinal": 1,
        "based_ring_key_sha256": (
            "4a024adc25b83a68f79ba8530aec0966b7157626b957fc88293a940892dc9fda"),
    },
    "Rep(D26)": {
        "path": "prototype/fixtures/rank8_rep_d26.spec.json",
        "byte_count": 51468,
        "sha256": (
            "0fc65862677caae82b806b68e131c0993867123480ff1e64005ddcb4e683899f"),
        "N": 106, "F": 1399, "R": 91,
        "workload_ordinal": 17, "ring_ordinal": 34,
        "based_ring_key_sha256": (
            "2fd180dfeb085a1f790219c570f1bd1b0a3b08914aae89e81fa7ec667ac0b360"),
    },
    "Rep(Dic5)": {
        "path": "prototype/fixtures/rank8_rep_dic5.spec.json",
        "byte_count": 49756,
        "sha256": (
            "4fecc0aaacc2781e13811ce30448bedb692c16debc08cbdccf5943ef36a4b9c7"),
        "N": 88, "F": 991, "R": 73,
        "workload_ordinal": 12, "ring_ordinal": 56,
        "based_ring_key_sha256": (
            "e570d8f6974348e45233738e2e08f43a5e67a577c7d89be29a12833a08e90bd3"),
    },
}
_FALSE_AUTHORITIES = {
    "scientific_authority": False,
    "general_verifier_receipt_authority": False,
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


class Rank8GroupRepConstructionsRejected(ValueError):
    """A fixture, key universe, construction route, or exact join changed."""


def _reject(message):
    raise Rank8GroupRepConstructionsRejected(message)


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
        raise Rank8GroupRepConstructionsRejected(
            "group construction schema is unavailable") from exc


def _parse_fixture(expected):
    raw = (_ROOT / expected["path"]).read_bytes()
    if len(raw) != expected["byte_count"] or _sha256(raw) != expected["sha256"]:
        _reject("group construction fixture bytes changed")
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (TypeError, UnicodeDecodeError, ValueError) as exc:
        raise Rank8GroupRepConstructionsRejected(
            "group construction fixture is not exact JSON") from exc
    if CI.canonical_bytes(document) != raw:
        _reject("group construction fixture is not canonical exact JSON")
    try:
        DBS.validate_spec_v3(document)
    except (ValueError, jsonschema.ValidationError) as exc:
        raise Rank8GroupRepConstructionsRejected(
            "group construction fixture is not a valid spec@v3") from exc
    return document, raw


def _complete_key_universes(spec):
    fusion = {(a, b, c): multiplicity for a, b, c, multiplicity in spec["N"]}
    if len(fusion) != len(spec["N"]):
        _reject("group construction fusion rows are duplicated")
    nonunit = [label for label in spec["labels"] if label != spec["unit"]]
    f_keys = {
        "|".join((a, b, c, d, e, f))
        for a in nonunit for b in nonunit for c in nonunit
        for d in spec["labels"] for e in spec["labels"]
        for f in spec["labels"]
        if (
            (a, b, e) in fusion and (e, c, d) in fusion and
            (b, c, f) in fusion and (a, f, d) in fusion)
    }
    r_keys = {
        "|".join((a, b, c))
        for a in nonunit for b in nonunit for c in spec["labels"]
        if (a, b, c) in fusion
    }
    if set(spec["F"]) != f_keys or set(spec["R"]) != r_keys:
        _reject("group construction F/R key universe is incomplete")
    return fusion


def _member(family, route):
    expected = _EXPECTED[family]
    spec, raw = _parse_fixture(expected)
    fusion = _complete_key_universes(spec)
    key = K2.canonical_based_ring(
        spec["labels"], spec["unit"], spec["N"])
    key_sha = _sha256(CI.canonical_bytes(key))
    if (
            spec["schema"] != "spec@v3" or
            spec["indexing"] != "scalar@v1" or
            spec["multiplicity_free"] is not True or
            spec["ring"] != family + "-fusion-ring" or
            spec["cat"] != family + "-deterministic-CG-gauge" or
            spec["unrecognised"] != [] or
            len(fusion) != expected["N"] or
            len(spec["F"]) != expected["F"] or
            len(spec["R"]) != expected["R"] or
            key_sha != expected["based_ring_key_sha256"] or
            route["route"]["workload_ordinal"] !=
                expected["workload_ordinal"] or
            route["route"]["ring_ordinal"] != expected["ring_ordinal"] or
            route["based_ring_key_sha256"] != key_sha or
            route["fusion_nonzero_row_count"] != len(fusion)):
        _reject(family + " construction-to-route join changed")
    return {
        "category_family": family,
        "workload_ordinal": expected["workload_ordinal"],
        "ring_ordinal": expected["ring_ordinal"],
        "based_ring_key_sha256": key_sha,
        "spec_artifact": {
            "path": expected["path"],
            "byte_count": len(raw),
            "sha256": _sha256(raw),
        },
        "fusion_nonzero_row_count": len(fusion),
        "F_coordinate_count": len(spec["F"]),
        "R_coordinate_count": len(spec["R"]),
        "complete_scalar_F_key_universe": True,
        "complete_scalar_R_key_universe": True,
        "explicit_irreducible_matrix_construction": True,
        "deterministic_CG_change_of_basis_construction": True,
        "symmetric_tensor_flip_R_construction": True,
        "fresh_general_verifier_replay_required_before_identity": True,
        "general_verifier_receipt_persisted": False,
        "category_identity_minted": False,
        "matched_work_item_removed_from_search_denominator": False,
    }


def _body():
    routes = ROUTES.build_routes()
    by_family = {row["category_family"]: row
                 for row in routes["body"]["routes"]}
    if set(by_family) != set(_EXPECTED):
        _reject("group construction route family set changed")
    members = [_member(family, by_family[family])
               for family in ("Rep(D20)", "Rep(D26)", "Rep(Dic5)")]
    return {
        "implementation": _implementation_reference(),
        "route_input": {
            "routes_id": routes["routes_id"],
            "route_count": routes["body"]["route_count"],
        },
        "members": members,
        "member_count": 3,
        "materialized_spec_count": 3,
        "general_work_items_removed_now": 0,
        "work_items_remaining_in_declared_multiplicity_free_workload": 42,
        "external_database_consumed": False,
        "authorities": dict(_FALSE_AUTHORITIES),
    }


def build_constructions():
    body = _body()
    document = {
        "schema": SCHEMA,
        "constructions_id": ID_PREFIX + _sha256(CI.canonical_bytes(body)),
        "body": body,
    }
    return validate_constructions(document)


def validate_constructions(document):
    try:
        _validator().validate(document)
    except jsonschema.ValidationError as exc:
        raise Rank8GroupRepConstructionsRejected(
            "group constructions fail their strict schema") from exc
    if document.get("constructions_id") != ID_PREFIX + _sha256(
            CI.canonical_bytes(document.get("body"))):
        _reject("group constructions content address changed")
    expected_body = _body()
    expected = {
        "schema": SCHEMA,
        "constructions_id": ID_PREFIX + _sha256(
            CI.canonical_bytes(expected_body)),
        "body": expected_body,
    }
    if CI.canonical_bytes(document) != CI.canonical_bytes(expected):
        _reject("group constructions differ from exact source inputs")
    return document
