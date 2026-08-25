#!/usr/bin/env python3
"""Source-blind rank-eight proposals from exact group-representation fixtures.

The caller supplies one canonical N-only ``spec@v3`` from the frozen rank-eight
workload.  If, and only if, its complete positive fusion tensor matches one of
the three routed representation rings, this module transports the corresponding
committed scalar F/R fixture through a deterministic based-ring isomorphism.

The returned document is an untrusted proposal.  It neither reuses a verifier
receipt nor grants validity, identity, solver-skip, admission, or release
authority.  A downstream attempt must archive the proposal and run the ordinary
general verifier before any such claim can be considered.
"""

from __future__ import annotations

import functools
import hashlib
import itertools
from pathlib import Path

import jsonschema
from referencing import Registry, Resource

import canonical_identity as CI
import category_l0_rank8_group_rep_constructions_candidate as CONSTRUCTIONS
import category_l0_rank8_group_rep_routes_candidate as ROUTES
import category_l0_rank8_pointed_construction_candidate as WORKLOAD
import db_schema as DBS
import kb_identity_v2 as K2


SCHEMA = "category-l0-rank8-group-rep-proposal@v1-candidate"
ID_PREFIX = "category-l0-rank8-group-rep-proposal-sha256-"
IMPLEMENTATION_PREFIX = (
    "category-l0-rank8-group-rep-proposal-implementation-sha256-")
INPUT_PREFIX = "category-l0-rank8-group-rep-input-sha256-"
PROFILE = "deterministic-minimum-exact-based-ring-isomorphism@v1"

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parent
_SCHEMA_PATH = (
    _HERE / "schemas" /
    "category_l0_rank8_group_rep_proposal_v1_candidate.schema.json")
_SPEC_SCHEMA_PATH = _HERE / "schemas" / "spec_v3.schema.json"
_WORKLOAD_PATH = (
    _HERE / "category_l0_rank8_realization_workload_v1_candidate.json")
_SOURCE_PATHS = (
    "prototype/category_l0_rank8_group_rep_proposals_candidate.py",
    "prototype/schemas/category_l0_rank8_group_rep_proposal_v1_candidate.schema.json",
    "prototype/schemas/spec_v3.schema.json",
    "prototype/category_l0_rank8_group_rep_constructions_candidate.py",
    "prototype/schemas/category_l0_rank8_group_rep_constructions_v1_candidate.schema.json",
    "prototype/category_l0_rank8_group_rep_routes_candidate.py",
    "prototype/schemas/category_l0_rank8_group_rep_routes_v1_candidate.schema.json",
    "prototype/category_l0_rank8_pointed_construction_candidate.py",
    "prototype/category_l0_rank8_realization_workload_candidate.py",
    "prototype/schemas/category_l0_rank8_realization_workload_v1_candidate.schema.json",
    "prototype/category_l0_rank8_realization_workload_v1_candidate.json",
    "prototype/fixtures/rank8_rep_d20.spec.json",
    "prototype/fixtures/rank8_rep_d26.spec.json",
    "prototype/fixtures/rank8_rep_dic5.spec.json",
    "prototype/db_schema.py",
    "prototype/kb_identity_v2.py",
    "prototype/canonical_identity.py",
    "requirements.txt",
)
_EXPECTED_ORDER = ("Rep(D20)", "Rep(D26)", "Rep(Dic5)")
_EXPECTED_ISOMORPHISM_COUNTS = {
    "Rep(D20)": 4,
    "Rep(D26)": 6,
    "Rep(Dic5)": 4,
}
_FALSE_AUTHORITIES = {
    "scientific_authority": False,
    "proposal_verdict_authority": False,
    "category_validity_authority": False,
    "category_identity_authority": False,
    "general_verifier_receipt_authority": False,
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


class Rank8GroupRepProposalRejected(ValueError):
    """The input, source fixture, relabeling, or exact proposal changed."""


def _reject(message):
    raise Rank8GroupRepProposalRejected(message)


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
        spec_schema = CI.loads_exact_json(
            _SPEC_SCHEMA_PATH.read_text(encoding="utf-8"))
        jsonschema.Draft202012Validator.check_schema(schema)
        jsonschema.Draft202012Validator.check_schema(spec_schema)
        registry = Registry().with_resource(
            "https://example.invalid/spec_v3.schema.json",
            Resource.from_contents(spec_schema))
        return jsonschema.Draft202012Validator(schema, registry=registry)
    except (OSError, TypeError, UnicodeDecodeError, ValueError,
            jsonschema.SchemaError) as exc:
        raise Rank8GroupRepProposalRejected(
            "rank-eight group proposal schemas are unavailable") from exc


def _parse_input(raw):
    if not isinstance(raw, bytes) or not raw or raw.endswith(b"\n"):
        _reject("rank-eight proposal input must be canonical bytes without framing")
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (TypeError, UnicodeDecodeError, ValueError) as exc:
        raise Rank8GroupRepProposalRejected(
            "rank-eight proposal input is not exact JSON") from exc
    if CI.canonical_bytes(document) != raw:
        _reject("rank-eight proposal input is not canonical exact JSON")
    try:
        DBS.validate_spec_v3(document)
    except (ValueError, jsonschema.ValidationError) as exc:
        raise Rank8GroupRepProposalRejected(
            "rank-eight proposal input is not an exact spec@v3") from exc
    if (
            document["indexing"] != "scalar@v1" or
            document["multiplicity_free"] is not True or
            document["F"] or document["R"] or
            len(document["labels"]) != 8 or
            len(set(document["labels"])) != 8 or
            document["unit"] not in document["labels"]):
        _reject("rank-eight group proposal requires one scalar N-only input")
    return document


def _row_map(spec):
    rows = {}
    for a, b, c, multiplicity in spec["N"]:
        key = (a, b, c)
        if key in rows:
            _reject("fusion tensor contains a duplicate positive row")
        rows[key] = multiplicity
    return rows


def _relabel_rows(rows, mapping):
    return {
        (mapping[a], mapping[b], mapping[c]): multiplicity
        for (a, b, c), multiplicity in rows.items()
    }


def _all_isomorphisms(source, target):
    source_rows = _row_map(source)
    target_rows = _row_map(target)
    source_nonunit = [
        label for label in source["labels"] if label != source["unit"]]
    target_nonunit = [
        label for label in target["labels"] if label != target["unit"]]
    matches = []
    for permutation in itertools.permutations(target_nonunit):
        mapping = {source["unit"]: target["unit"]}
        mapping.update(zip(source_nonunit, permutation))
        if _relabel_rows(source_rows, mapping) == target_rows:
            matches.append(mapping)
    matches.sort(key=lambda mapping: tuple(
        mapping[label] for label in source["labels"]))
    return matches


def _transport_coordinates(coordinates, mapping, arity, label):
    transported = {}
    for key, value in coordinates.items():
        parts = key.split("|")
        if len(parts) != arity or any(part not in mapping for part in parts):
            _reject(label + " coordinate key is outside the source labels")
        target_key = "|".join(mapping[part] for part in parts)
        if target_key in transported:
            _reject(label + " coordinate relabeling collided")
        transported[target_key] = _copy_exact(value)
    if len(transported) != len(coordinates):
        _reject(label + " coordinate denominator changed")
    return transported


@functools.lru_cache(maxsize=1)
def _inputs_by_family():
    workload, workload_raw = WORKLOAD._load_workload(_WORKLOAD_PATH)
    rows = {}
    for family in _EXPECTED_ORDER:
        expected = CONSTRUCTIONS._EXPECTED[family]
        matches = [
            row for row in workload["body"]["rows"]
            if row["workload_ordinal"] == expected["workload_ordinal"]]
        if len(matches) != 1 or matches[0]["ring_ordinal"] != expected["ring_ordinal"]:
            _reject(family + " routed workload input changed")
        row = matches[0]
        raw = CI.canonical_bytes(row["solver_spec"])
        rows[family] = (row, raw)
    if len({raw for _row, raw in rows.values()}) != len(rows):
        _reject("rank-eight group proposal inputs are not distinct")
    return workload, workload_raw, rows


def _selected_family(input_raw):
    _workload, _workload_raw, rows = _inputs_by_family()
    matches = [family for family in _EXPECTED_ORDER if rows[family][1] == input_raw]
    if len(matches) != 1:
        _reject("input is not one exact routed group-representation workload item")
    return matches[0]


def _proposal_body(input_raw):
    target = _parse_input(input_raw)
    family = _selected_family(input_raw)
    expected = CONSTRUCTIONS._EXPECTED[family]
    source, source_raw = CONSTRUCTIONS._parse_fixture(expected)
    CONSTRUCTIONS._complete_key_universes(source)
    workload, workload_raw, inputs = _inputs_by_family()
    target_row, _target_raw = inputs[family]
    route = ROUTES.EXPECTED[family]

    source_key = K2.canonical_based_ring(
        source["labels"], source["unit"], source["N"])
    target_key = K2.canonical_based_ring(
        target["labels"], target["unit"], target["N"])
    key_sha = _sha256(CI.canonical_bytes(source_key))
    if source_key != target_key or key_sha != expected["based_ring_key_sha256"]:
        _reject("group fixture and routed input based rings differ")
    mappings = _all_isomorphisms(source, target)
    if len(mappings) != _EXPECTED_ISOMORPHISM_COUNTS[family]:
        _reject(family + " based-ring isomorphism count changed")
    mapping = mappings[0]

    proposal = _copy_exact(target)
    proposal["F"] = _transport_coordinates(source["F"], mapping, 6, "F")
    proposal["R"] = _transport_coordinates(source["R"], mapping, 3, "R")
    try:
        DBS.validate_spec_v3(proposal)
    except (ValueError, jsonschema.ValidationError) as exc:
        raise Rank8GroupRepProposalRejected(
            "transported group proposal failed exact validation") from exc
    CONSTRUCTIONS._complete_key_universes(proposal)
    proposal_raw = CI.canonical_bytes(proposal)
    if (
            proposal["N"] != target["N"] or
            len(proposal["N"]) != expected["N"] or
            len(proposal["F"]) != expected["F"] or
            len(proposal["R"]) != expected["R"] or
            target_row["solver_spec_sha256"] != _sha256(input_raw) or
            route["workload_ordinal"] != expected["workload_ordinal"] or
            route["ring_ordinal"] != expected["ring_ordinal"] or
            route["based_ring_key_sha256"] != key_sha):
        _reject("transported group proposal denominator or route changed")

    return {
        "implementation": _implementation_reference(),
        "input": {
            "artifact_id": INPUT_PREFIX + _sha256(input_raw),
            "artifact_schema": "spec@v3",
            "byte_count": len(input_raw),
            "sha256": _sha256(input_raw),
            "workload_id": workload["workload_id"],
            "workload_byte_count": len(workload_raw),
            "workload_sha256": _sha256(workload_raw),
            "workload_ordinal": expected["workload_ordinal"],
            "ring_ordinal": expected["ring_ordinal"],
            "ring_sha256": target_row["ring_sha256"],
        },
        "source_fixture": {
            "category_family": family,
            "construction_candidate_schema": CONSTRUCTIONS.SCHEMA,
            "path": expected["path"],
            "byte_count": len(source_raw),
            "sha256": _sha256(source_raw),
            "general_verifier_receipt_persisted": False,
        },
        "relabeling": {
            "profile": PROFILE,
            "source_labels": list(source["labels"]),
            "target_labels": list(target["labels"]),
            "source_unit": source["unit"],
            "target_unit": target["unit"],
            "source_to_target": [
                {"source": label, "target": mapping[label]}
                for label in source["labels"]],
            "isomorphism_count": len(mappings),
            "deterministic_selection_ordinal": 1,
            "full_positive_N_tensor_compared": True,
            "canonical_based_ring_key_sha256": key_sha,
        },
        "proposal": {
            "spec": proposal,
            "byte_count": len(proposal_raw),
            "sha256": _sha256(proposal_raw),
            "fusion_nonzero_row_count": len(proposal["N"]),
            "F_coordinate_count": len(proposal["F"]),
            "R_coordinate_count": len(proposal["R"]),
            "complete_scalar_F_key_universe": True,
            "complete_scalar_R_key_universe": True,
            "every_scalar_coordinate_relabelled": True,
            "coordinate_values_changed": False,
            "source_generation_called": False,
            "category_verifier_called": False,
        },
        "boundary": {
            "source_blind_exact_N_route": True,
            "untrusted_complete_presentation": True,
            "fresh_attempt_archive_required": True,
            "fresh_general_verifier_required": True,
            "fresh_category_identity_required": True,
            "general_search_item_removed": False,
        },
        "authorities": dict(_FALSE_AUTHORITIES),
    }


def build_proposal(input_raw):
    body = _proposal_body(input_raw)
    document = {
        "schema": SCHEMA,
        "proposal_id": ID_PREFIX + _sha256(CI.canonical_bytes(body)),
        "body": body,
    }
    return _validate_envelope(document)


def _validate_envelope(document):
    try:
        _validator().validate(document)
    except jsonschema.ValidationError as exc:
        raise Rank8GroupRepProposalRejected(
            "rank-eight group proposal fails its strict schema") from exc
    if document.get("proposal_id") != ID_PREFIX + _sha256(
            CI.canonical_bytes(document.get("body"))):
        _reject("rank-eight group proposal content address changed")
    if any(document["body"]["authorities"].values()):
        _reject("rank-eight group proposal acquired authority")
    proposal = document["body"]["proposal"]["spec"]
    proposal_raw = CI.canonical_bytes(proposal)
    if (
            document["body"]["proposal"]["byte_count"] != len(proposal_raw) or
            document["body"]["proposal"]["sha256"] != _sha256(proposal_raw)):
        _reject("rank-eight group proposal bytes changed")
    return document


def validate_proposal(document, *, input_raw):
    _validate_envelope(document)
    expected_body = _proposal_body(input_raw)
    expected = {
        "schema": SCHEMA,
        "proposal_id": ID_PREFIX + _sha256(CI.canonical_bytes(expected_body)),
        "body": expected_body,
    }
    if CI.canonical_bytes(document) != CI.canonical_bytes(expected):
        _reject("rank-eight group proposal differs from exact source inputs")
    return document


def routed_inputs():
    """Return the three exact N-only inputs in stable scientific order."""
    _workload, _workload_raw, rows = _inputs_by_family()
    return tuple((family, rows[family][1]) for family in _EXPECTED_ORDER)
