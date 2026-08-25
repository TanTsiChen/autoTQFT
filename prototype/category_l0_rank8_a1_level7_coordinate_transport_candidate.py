#!/usr/bin/env python3
"""Exact coordinate transport from A1 level 7 to rank-eight ring 14.

This module owns only the presentation change.  It accepts one canonical
``symmetry-a1-s1-primary-output@v1`` byte string, proves that its based ring
has exactly one label isomorphism to the routed rank-eight workload item, and
transports every scalar F and R coordinate through that isomorphism.

It deliberately does not establish that the input came from a completed
family campaign, rerun a category verifier, mint a category identity, skip a
general search item, or grant any scientific lifecycle authority.  Those are
separate downstream joins.
"""

from __future__ import annotations

import functools
import hashlib
import itertools
import os
from pathlib import Path

import jsonschema
from referencing import Registry, Resource

import canonical_identity as CI
import category_l0_rank8_a1_level7_route_candidate as ROUTE
import category_l0_rank8_pointed_construction_candidate as CONSTRUCTION
import db_schema as DBS
import kb_identity_v2 as K2
import symmetry_a1_s1 as A1


SCHEMA = "category-l0-rank8-a1-level7-coordinate-transport@v1-candidate"
ID_PREFIX = "category-l0-rank8-a1-level7-coordinate-transport-sha256-"
IMPLEMENTATION_PREFIX = (
    "category-l0-rank8-a1-level7-coordinate-transport-implementation-"
    "sha256-")
SOURCE_PRIMARY_PREFIX = "symmetry-a1-level7-primary-bytes-sha256-"
LEVEL = 7
RANK = 8
WORKLOAD_ORDINAL = 31
RING_ORDINAL = 14
EXPECTED_SOURCE_TO_TARGET = {
    "0": "1", "1": "3", "2": "7", "3": "5",
    "4": "6", "5": "4", "6": "8", "7": "2",
}

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parent
_SCHEMA_PATH = (
    _HERE / "schemas" /
    "category_l0_rank8_a1_level7_coordinate_transport_v1_candidate.schema.json")
_SPEC_SCHEMA_PATH = _HERE / "schemas" / "spec_v3.schema.json"
_WORKLOAD_PATH = (
    _HERE / "category_l0_rank8_realization_workload_v1_candidate.json")
_SOURCE_PATHS = (
    "prototype/category_l0_rank8_a1_level7_coordinate_transport_candidate.py",
    "prototype/schemas/category_l0_rank8_a1_level7_coordinate_transport_v1_candidate.schema.json",
    "prototype/schemas/spec_v3.schema.json",
    "prototype/category_l0_rank8_a1_level7_route_candidate.py",
    "prototype/category_l0_rank8_pointed_construction_candidate.py",
    "prototype/category_l0_rank8_realization_workload_candidate.py",
    "prototype/category_l0_rank8_realization_workload_v1_candidate.json",
    "prototype/symmetry_a1_s1.py",
    "prototype/db_schema.py",
    "prototype/kb_identity_v2.py",
    "prototype/canonical_identity.py",
    "requirements.txt",
)
_FALSE_AUTHORITIES = {
    "scientific_authority": False,
    "upstream_family_complete_authority": False,
    "category_validity_authority": False,
    "category_identity_authority": False,
    "general_solver_skip_authority": False,
    "symmetry_member_import_authority": False,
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


class Rank8A1Level7CoordinateTransportRejected(ValueError):
    """The source bytes, routed ring, or exact relabeling changed."""


def _reject(message):
    raise Rank8A1Level7CoordinateTransportRejected(message)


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
        raise Rank8A1Level7CoordinateTransportRejected(
            "coordinate transport schemas are unavailable") from exc


def _parse_primary(raw):
    if not isinstance(raw, bytes):
        _reject("A1 level-7 primary input is not exact bytes")
    canonical = raw[:-1] if raw.endswith(b"\n") else raw
    if not canonical or b"\n" in canonical:
        _reject("A1 level-7 primary input has a noncanonical envelope")
    try:
        document = CI.loads_exact_json(canonical.decode("utf-8"))
    except (TypeError, UnicodeDecodeError, ValueError) as exc:
        raise Rank8A1Level7CoordinateTransportRejected(
            "A1 level-7 primary input is not exact JSON") from exc
    if CI.canonical_bytes(document) != canonical:
        _reject("A1 level-7 primary input is not canonical exact JSON")
    try:
        A1.validate_primary_output(document, expected_level=LEVEL)
    except (ValueError, jsonschema.ValidationError) as exc:
        raise Rank8A1Level7CoordinateTransportRejected(
            "A1 level-7 primary input failed its source validator") from exc
    return document


def _row_map(spec):
    rows = {}
    for row in spec["N"]:
        key = tuple(row[:3])
        if key in rows:
            _reject("fusion tensor contains a duplicate positive row")
        rows[key] = row[3]
    return rows


def _relabel_rows(rows, mapping):
    return {
        (mapping[a], mapping[b], mapping[c]): value
        for (a, b, c), value in rows.items()
    }


def _unique_isomorphism(source, target):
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
    if len(matches) != 1:
        _reject("A1 level-7 to rank-eight ring-14 isomorphism is not unique")
    if matches[0] != EXPECTED_SOURCE_TO_TARGET:
        _reject("A1 level-7 unique label isomorphism changed")
    return matches[0]


def _transport_coordinates(coordinates, mapping, arity, label):
    transported = {}
    for key, value in coordinates.items():
        parts = key.split("|")
        if len(parts) != arity or any(part not in mapping for part in parts):
            _reject(label + " coordinate key is outside the source labels")
        target = "|".join(mapping[part] for part in parts)
        if target in transported:
            _reject(label + " coordinate relabeling collided")
        transported[target] = _copy_exact(value)
    if len(transported) != len(coordinates):
        _reject(label + " coordinate denominator changed")
    return transported


def _target_row():
    workload, workload_raw = CONSTRUCTION._load_workload(_WORKLOAD_PATH)
    matches = [
        row for row in workload["body"]["rows"]
        if row["workload_ordinal"] == WORKLOAD_ORDINAL]
    if len(matches) != 1 or matches[0]["ring_ordinal"] != RING_ORDINAL:
        _reject("rank-eight routed workload row changed")
    return workload, workload_raw, matches[0]


def _transported_spec(source, target, mapping):
    transported = _copy_exact(target)
    transported["F"] = _transport_coordinates(source["F"], mapping, 6, "F")
    transported["R"] = _transport_coordinates(source["R"], mapping, 3, "R")
    try:
        DBS.validate_spec_v3(transported)
    except (ValueError, jsonschema.ValidationError) as exc:
        raise Rank8A1Level7CoordinateTransportRejected(
            "transported rank-eight spec failed exact validation") from exc
    if (
            transported["N"] != target["N"] or
            len(transported["N"]) != 120 or
            len(transported["F"]) != 2975 or
            len(transported["R"]) != 105 or
            transported["labels"] != [str(index) for index in range(1, 9)] or
            transported["unit"] != "1" or
            transported["ring"] != "L0_R8_014"):
        _reject("transported rank-eight coordinate denominator changed")
    return transported


def _body(primary_raw):
    primary = _parse_primary(primary_raw)
    route = ROUTE.build_route()
    ROUTE.validate_route(route)
    workload, workload_raw, target_row = _target_row()
    source = primary["spec"]
    target = target_row["solver_spec"]
    source_key = K2.canonical_based_ring(
        source["labels"], source["unit"], source["N"])
    target_key = K2.canonical_based_ring(
        target["labels"], target["unit"], target["N"])
    if source_key != target_key:
        _reject("A1 level-7 primary no longer matches routed rank-eight ring")
    mapping = _unique_isomorphism(source, target)
    transported = _transported_spec(source, target, mapping)
    source_canonical = CI.canonical_bytes(primary)
    transported_raw = CI.canonical_bytes(transported)
    body = {
        "implementation": _implementation_reference(),
        "source_primary": {
            "artifact_id": SOURCE_PRIMARY_PREFIX + _sha256(primary_raw),
            "artifact_schema": A1.PRIMARY_SCHEMA,
            "byte_count": len(primary_raw),
            "sha256": _sha256(primary_raw),
            "canonical_document_byte_count": len(source_canonical),
            "canonical_document_sha256": _sha256(source_canonical),
            "level": LEVEL,
        },
        "route": {
            "route_id": route["route_id"],
            "workload_id": workload["workload_id"],
            "workload_byte_count": len(workload_raw),
            "workload_sha256": _sha256(workload_raw),
            "workload_ordinal": WORKLOAD_ORDINAL,
            "ring_ordinal": RING_ORDINAL,
            "ring_sha256": target_row["ring_sha256"],
            "solver_spec_sha256": target_row["solver_spec_sha256"],
        },
        "relabeling": {
            "profile": "unique_exact_based_ring_isomorphism@v1",
            "source_labels": list(source["labels"]),
            "target_labels": list(target["labels"]),
            "source_unit": source["unit"],
            "target_unit": target["unit"],
            "source_to_target": [
                {"source": label, "target": mapping[label]}
                for label in source["labels"]],
            "isomorphism_count": 1,
            "full_positive_N_tensor_compared": True,
            "canonical_based_ring_key_sha256": _sha256(
                CI.canonical_bytes(source_key)),
        },
        "transport": {
            "transported_spec": transported,
            "transported_spec_byte_count": len(transported_raw),
            "transported_spec_sha256": _sha256(transported_raw),
            "fusion_nonzero_row_count": 120,
            "F_coordinate_count": 2975,
            "R_coordinate_count": 105,
            "every_scalar_coordinate_relabelled": True,
            "coordinate_values_changed": False,
            "source_generation_called": False,
            "category_verifier_called": False,
            "category_identity_minted": False,
        },
        "boundary": {
            "coordinate_transport_complete": True,
            "upstream_family_complete_root_bound": False,
            "upstream_member_receipt_bound": False,
            "general_search_item_removed": False,
            "downstream_family_join_required": True,
            "downstream_category_verification_required": True,
            "downstream_category_identity_required": True,
        },
        "authorities": dict(_FALSE_AUTHORITIES),
    }
    return body


def build_transport(primary_raw):
    body = _body(primary_raw)
    document = {
        "schema": SCHEMA,
        "transport_id": ID_PREFIX + _sha256(CI.canonical_bytes(body)),
        "body": body,
    }
    return _validate_envelope(document)


def _validate_envelope(document):
    try:
        _validator().validate(document)
    except jsonschema.ValidationError as exc:
        raise Rank8A1Level7CoordinateTransportRejected(
            "coordinate transport fails its strict schema") from exc
    if document.get("transport_id") != ID_PREFIX + _sha256(
            CI.canonical_bytes(document.get("body"))):
        _reject("coordinate transport content address changed")
    if any(document["body"]["authorities"].values()):
        _reject("coordinate transport acquired authority")
    body = document["body"]
    expected_mapping = [
        {"source": label, "target": EXPECTED_SOURCE_TO_TARGET[label]}
        for label in [str(index) for index in range(RANK)]]
    transported = body["transport"]["transported_spec"]
    transported_raw = CI.canonical_bytes(transported)
    try:
        DBS.validate_spec_v3(transported)
    except (ValueError, jsonschema.ValidationError) as exc:
        raise Rank8A1Level7CoordinateTransportRejected(
            "coordinate transport contains an invalid exact spec") from exc
    if (
            body["relabeling"]["source_to_target"] != expected_mapping or
            body["transport"]["transported_spec_byte_count"] !=
                len(transported_raw) or
            body["transport"]["transported_spec_sha256"] !=
                _sha256(transported_raw)):
        _reject("coordinate transport internal exact joins changed")
    return document


def validate_transport(document, *, primary_raw):
    _validate_envelope(document)
    expected_body = _body(primary_raw)
    expected = {
        "schema": SCHEMA,
        "transport_id": ID_PREFIX + _sha256(
            CI.canonical_bytes(expected_body)),
        "body": expected_body,
    }
    if CI.canonical_bytes(document) != CI.canonical_bytes(expected):
        _reject("coordinate transport differs from exact source bytes")
    return document


def write_transport(path, document, *, primary_raw):
    validate_transport(document, primary_raw=primary_raw)
    selected = Path(path).absolute()
    if selected.exists() or selected.is_symlink() or not selected.parent.is_dir():
        _reject("coordinate transport output must be one fresh file")
    raw = CI.canonical_bytes(document) + b"\n"
    try:
        with selected.open("xb") as handle:
            handle.write(raw)
            handle.flush()
            os.fsync(handle.fileno())
        descriptor = os.open(selected.parent, os.O_RDONLY)
        try:
            os.fsync(descriptor)
        finally:
            os.close(descriptor)
    except OSError as exc:
        raise Rank8A1Level7CoordinateTransportRejected(
            "coordinate transport output could not be written") from exc
    return document
