#!/usr/bin/env python3
"""Exact proposal-only V4 bicharacter constructor for a frozen small stratum.

The bounded stratum contains every two-by-two binary matrix whose symmetrized
form is nonsingular.  A parameter supplies only that matrix.  The deterministic
constructor materializes the complete strict pointed ``N/F/R`` presentation
with trivial associator and sign bicharacter

``R(a,b) = (-1)^(a^T M b)``.

This is deliberately a fast symmetry-facing calibration surface.  Exhausting
its eight matrix points is not a category census, and neither the finite
structural checks nor the constructor grant category validity, equivalence,
novelty, admission, release, writer, or product authority.  Those propositions
remain downstream verifier and identity work.
"""

from __future__ import annotations

import functools
import hashlib
from pathlib import Path
from types import MappingProxyType
from typing import Any

import jsonschema

from autotqft.evidence import exact_json as CI
from autotqft.evidence import reference as REFERENCE
from autotqft.verification import scalar_spec as SPEC


PARAMETER_SCHEMA = "symmetry-pointed-bicharacter-parameter@v1-candidate"
STRATUM_SCHEMA = "symmetry-pointed-bicharacter-stratum@v1-candidate"
RULESET_SCHEMA = "symmetry-pointed-bicharacter-ruleset@v1-candidate"
CONSTRUCTION_SCHEMA = (
    "symmetry-pointed-bicharacter-construction@v1-candidate")
FAMILY = "strict-pointed-v4-trivial-associator-sign-bicharacter@v1"
CONSTRUCTOR_ROUTE = "pointed-v4-sign-bicharacter-constructor@v1"

_PARAMETER_PREFIX = "symmetry-pointed-bicharacter-parameter-sha256-"
_STRATUM_PREFIX = "symmetry-pointed-bicharacter-stratum-sha256-"
_RULESET_PREFIX = "symmetry-pointed-bicharacter-ruleset-sha256-"
_CONSTRUCTION_PREFIX = "symmetry-pointed-bicharacter-construction-sha256-"
_DOMAIN = b"autoTQFT\0symmetry-pointed-bicharacter@v1\0"
_HERE = Path(__file__).resolve().parent
_PROTOTYPE = Path(__file__).resolve().parents[2]
_ROOT = _PROTOTYPE.parent
_SCHEMA_PATH = (
    _PROTOTYPE / "schemas" /
    "symmetry_pointed_bicharacter_parameter_v1_candidate.schema.json")
_IMPLEMENTATION_FILES = (
    "prototype/autotqft/search/pointed_bicharacter.py",
    "prototype/schemas/"
    "symmetry_pointed_bicharacter_parameter_v1_candidate.schema.json",
    "prototype/autotqft/verification/scalar_spec.py",
    "prototype/schemas/spec_v3.schema.json",
    "prototype/autotqft/evidence/exact_json.py",
    "prototype/autotqft/evidence/reference.py",
)
_MATRIX_ENTRY_ORDER = ("m00", "m01", "m10", "m11")
_LABELS = ("0", "e1", "e2", "e12")
_BITS = {
    "0": (0, 0),
    "e1": (1, 0),
    "e2": (0, 1),
    "e12": (1, 1),
}
_LABEL_BY_BITS = {bits: label for label, bits in _BITS.items()}
_ONE = {"rat": [1, 1]}
_MINUS_ONE = {"rat": [-1, 1]}
_FALSE_AUTHORITIES = MappingProxyType({
    "scientific_authority": False,
    "constructor_validity_authority": False,
    "family_exhaustion_authority": False,
    "category_validity_authority": False,
    "category_identity_authority": False,
    "equivalence_authority": False,
    "novelty_authority": False,
    "admission_authority": False,
    "release_authority": False,
    "writer_authority": False,
    "product_authority": False,
})


class PointedBicharacterRejected(ValueError):
    """A parameter, stratum, construction, or exact presentation changed."""


def _reject(message: str) -> None:
    raise PointedBicharacterRejected(message)


def _copy_exact(value: object):
    try:
        return CI.loads_exact_json(CI.canonical_bytes(value).decode("utf-8"))
    except (TypeError, UnicodeError, ValueError) as exc:
        raise PointedBicharacterRejected(
            "pointed bicharacter value is not exact JSON") from exc


def _sha256(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _content_id(prefix: str, kind: str, body: object) -> str:
    return prefix + _sha256(
        _DOMAIN + kind.encode("ascii") + b"\0" + CI.canonical_bytes(body))


def _reference(document: dict[str, Any], id_field: str, schema: str):
    raw = CI.canonical_bytes(document)
    return REFERENCE.build(
        document[id_field], schema, raw), raw


def _matrix_from_code(code: str) -> list[list[int]]:
    if type(code) is not str or len(code) != 4 or any(
            bit not in "01" for bit in code):
        _reject("binary bicharacter matrix code is invalid")
    values = [int(bit) for bit in code]
    return [values[:2], values[2:]]


def _matrix_code(matrix: object) -> str:
    if (
            type(matrix) is not list or len(matrix) != 2 or
            any(type(row) is not list or len(row) != 2 for row in matrix) or
            any(type(value) is not int or value not in (0, 1)
                for row in matrix for value in row)):
        _reject("binary bicharacter matrix must be an exact two-by-two bit array")
    return "".join(str(value) for row in matrix for value in row)


def _nonsingular_symmetrization(matrix: list[list[int]]) -> bool:
    # In dimension two the symmetrization has zero diagonal and equal
    # off-diagonal entries.  Its determinant over F2 is one exactly when the
    # two off-diagonal entries of M differ.
    return (matrix[0][1] ^ matrix[1][0]) == 1


def _stratum_body() -> dict[str, Any]:
    points = []
    for value in range(16):
        code = format(value, "04b")
        matrix = _matrix_from_code(code)
        if not _nonsingular_symmetrization(matrix):
            continue
        points.append({
            "ordinal": len(points) + 1,
            "matrix_code": code,
            "matrix": matrix,
        })
    if len(points) != 8:
        _reject("bounded bicharacter matrix denominator changed")
    return {
        "authority": (
            "finite_binary_matrix_stratum_only_no_category_or_family_verdict"),
        "stratum_key": "v4-nondegenerate-sign-bicharacter-calibration@v1",
        "family": FAMILY,
        "vector_space_dimension": 2,
        "matrix_entry_order": list(_MATRIX_ENTRY_ORDER),
        "parameter_points": points,
        "parameter_count": 8,
        "finite_matrix_domain_exactly_enumerated": True,
        "selection_scope": (
            "all-two-by-two-binary-matrices-with-nonsingular-"
            "symmetrization"),
        "intended_use": (
            "fast-matched-proposal-method-calibration-not-discovery-claim"),
        "scientific_verdict": "NONE",
        "authorities": dict(_FALSE_AUTHORITIES),
    }


def stratum_document() -> dict[str, Any]:
    body = _stratum_body()
    document = {
        "schema": STRATUM_SCHEMA,
        "stratum_id": _content_id(_STRATUM_PREFIX, "STRATUM", body),
        "body": body,
    }
    return document


def validate_stratum(document: object) -> dict[str, Any]:
    exact = _copy_exact(document)
    if (
            type(exact) is not dict or
            set(exact) != {"schema", "stratum_id", "body"} or
            exact.get("schema") != STRATUM_SCHEMA or
            exact["stratum_id"] != _content_id(
                _STRATUM_PREFIX, "STRATUM", exact["body"]) or
            exact["body"] != _stratum_body()):
        _reject("pointed bicharacter stratum changed")
    return exact


def _component_reference(relative: str):
    try:
        raw = (_ROOT / relative).read_bytes()
    except OSError as exc:
        raise PointedBicharacterRejected(
            "pointed bicharacter implementation component is unavailable") \
            from exc
    suffix = relative.rsplit(".", 1)[-1]
    schema = (
        "json-schema-source@v1" if suffix == "json" else
        "python-source@v1")
    media_type = "application/json" if suffix == "json" else "text/plain"
    digest = _sha256(CI.canonical_bytes([
        "autotqft-pointed-bicharacter-component@v1", relative,
        len(raw), _sha256(raw),
    ]))
    return REFERENCE.build(
        "pointed-bicharacter-component-sha256-" + digest,
        schema, raw, media_type=media_type), raw


def ruleset_document() -> dict[str, Any]:
    components = []
    for relative in _IMPLEMENTATION_FILES:
        reference, _raw = _component_reference(relative)
        components.append({"logical_name": relative, "artifact": reference})
    components.sort(key=lambda row: row["logical_name"])
    body = {
        "authority": (
            "deterministic_coordinate_constructor_no_validity_or_writer"),
        "constructor_route": CONSTRUCTOR_ROUTE,
        "family": FAMILY,
        "parameter_schema": PARAMETER_SCHEMA,
        "output_profile": "complete-exact-nfr-presentation@v1",
        "group_law": "componentwise-addition-over-f2",
        "associator_formula": "F(a,b,c)=1",
        "braiding_formula": "R(a,b)=(-1)^(a-transpose-M-b)",
        "components": components,
        "scientific_verdict": "NONE",
        "authorities": dict(_FALSE_AUTHORITIES),
    }
    document = {
        "schema": RULESET_SCHEMA,
        "ruleset_id": _content_id(_RULESET_PREFIX, "RULESET", body),
        "body": body,
    }
    return document


def validate_ruleset(document: object) -> dict[str, Any]:
    exact = _copy_exact(document)
    if (
            type(exact) is not dict or
            set(exact) != {"schema", "ruleset_id", "body"} or
            exact.get("schema") != RULESET_SCHEMA or
            exact["ruleset_id"] != _content_id(
                _RULESET_PREFIX, "RULESET", exact["body"])):
        _reject("pointed bicharacter ruleset identity changed")
    body = exact["body"]
    if (
            type(body) is not dict or
            body.get("authority") !=
                "deterministic_coordinate_constructor_no_validity_or_writer" or
            body.get("constructor_route") != CONSTRUCTOR_ROUTE or
            body.get("family") != FAMILY or
            body.get("parameter_schema") != PARAMETER_SCHEMA or
            body.get("output_profile") !=
                "complete-exact-nfr-presentation@v1" or
            body.get("group_law") != "componentwise-addition-over-f2" or
            body.get("associator_formula") != "F(a,b,c)=1" or
            body.get("braiding_formula") !=
                "R(a,b)=(-1)^(a-transpose-M-b)" or
            body.get("scientific_verdict") != "NONE" or
            body.get("authorities") != dict(_FALSE_AUTHORITIES) or
            type(body.get("components")) is not list or
            len(body["components"]) != len(_IMPLEMENTATION_FILES)):
        _reject("pointed bicharacter ruleset semantics changed")
    observed = []
    for relative in _IMPLEMENTATION_FILES:
        reference, _raw = _component_reference(relative)
        observed.append({"logical_name": relative, "artifact": reference})
    observed.sort(key=lambda row: row["logical_name"])
    if body["components"] != observed:
        _reject("pointed bicharacter ruleset component closure changed")
    return exact


@functools.lru_cache(maxsize=1)
def _parameter_validator():
    try:
        schema = CI.loads_exact_json(_SCHEMA_PATH.read_text(encoding="utf-8"))
        jsonschema.Draft202012Validator.check_schema(schema)
    except (OSError, TypeError, UnicodeError, ValueError,
            jsonschema.SchemaError) as exc:
        raise PointedBicharacterRejected(
            "pointed bicharacter parameter schema is unavailable") from exc
    return jsonschema.Draft202012Validator(schema)


def build_parameter(matrix: object) -> dict[str, Any]:
    exact_matrix = _copy_exact(matrix)
    code = _matrix_code(exact_matrix)
    if not _nonsingular_symmetrization(exact_matrix):
        _reject("pointed bicharacter parameter is outside the frozen stratum")
    stratum = stratum_document()
    body = {
        "authority": "untrusted_symmetry_parameter_only_no_verdict_no_writer",
        "stratum_id": stratum["stratum_id"],
        "family": FAMILY,
        "vector_space_dimension": 2,
        "matrix_entry_order": list(_MATRIX_ENTRY_ORDER),
        "matrix_code": code,
        "matrix": exact_matrix,
        "requested_output": "complete-exact-nfr-presentation@v1",
        "scientific_verdict": "NONE",
        "authorities": dict(_FALSE_AUTHORITIES),
    }
    document = {
        "schema": PARAMETER_SCHEMA,
        "parameter_id": _content_id(_PARAMETER_PREFIX, "PARAMETER", body),
        "body": body,
    }
    return document


def validate_parameter(document: object) -> dict[str, Any]:
    exact = _copy_exact(document)
    try:
        _parameter_validator().validate(exact)
    except jsonschema.ValidationError as exc:
        raise PointedBicharacterRejected(
            "pointed bicharacter parameter fails its strict schema") from exc
    body = exact["body"]
    code = _matrix_code(body["matrix"])
    stratum = stratum_document()
    allowed = {
        row["matrix_code"]: row["matrix"]
        for row in stratum["body"]["parameter_points"]}
    if (
            exact["parameter_id"] != _content_id(
                _PARAMETER_PREFIX, "PARAMETER", body) or
            body["stratum_id"] != stratum["stratum_id"] or
            body["matrix_code"] != code or
            allowed.get(code) != body["matrix"] or
            not _nonsingular_symmetrization(body["matrix"]) or
            body["authorities"] != dict(_FALSE_AUTHORITIES)):
        _reject("pointed bicharacter parameter is outside the frozen stratum")
    return exact


def _add(left: str, right: str) -> str:
    a = _BITS[left]
    b = _BITS[right]
    return _LABEL_BY_BITS[(a[0] ^ b[0], a[1] ^ b[1])]


def _sign(matrix: list[list[int]], left: str, right: str) -> int:
    a = _BITS[left]
    b = _BITS[right]
    exponent = sum(
        a[row] * matrix[row][column] * b[column]
        for row in range(2) for column in range(2)) % 2
    return -1 if exponent else 1


def _rank_over_f2(matrix: list[list[int]]) -> int:
    rows = [list(row) for row in matrix]
    rank = 0
    for column in range(len(rows[0]) if rows else 0):
        pivot = next(
            (index for index in range(rank, len(rows))
             if rows[index][column]), None)
        if pivot is None:
            continue
        rows[rank], rows[pivot] = rows[pivot], rows[rank]
        for index in range(len(rows)):
            if index != rank and rows[index][column]:
                rows[index] = [
                    left ^ right
                    for left, right in zip(rows[index], rows[rank])]
        rank += 1
    return rank


def _constructed_spec(parameter: dict[str, Any]) -> dict[str, Any]:
    matrix = parameter["body"]["matrix"]
    fusion = [
        [left, right, _add(left, right), 1]
        for left in _LABELS for right in _LABELS
    ]
    nonunit = _LABELS[1:]
    f_table = {}
    for a in nonunit:
        for b in nonunit:
            for c in nonunit:
                e = _add(a, b)
                f = _add(b, c)
                d_left = _add(e, c)
                d_right = _add(a, f)
                if d_left != d_right:
                    _reject("V4 construction group law lost associativity")
                f_table["|".join((a, b, c, d_left, e, f))] = (
                    _copy_exact(_ONE))
    r_table = {
        "|".join((a, b, _add(a, b))): _copy_exact(
            _MINUS_ONE if _sign(matrix, a, b) == -1 else _ONE)
        for a in nonunit for b in nonunit
    }
    spec = {
        "schema": "spec@v3",
        "indexing": "scalar@v1",
        "ring": "pointed-v4-group-law",
        "cat": "pointed-v4-sign-bicharacter-" + parameter["body"][
            "matrix_code"],
        "labels": list(_LABELS),
        "unit": "0",
        "N": fusion,
        "F": f_table,
        "R": r_table,
        "unrecognised": [],
        "multiplicity_free": True,
    }
    try:
        SPEC.validate_complete(spec)
    except (TypeError, ValueError, jsonschema.ValidationError) as exc:
        raise PointedBicharacterRejected(
            "pointed bicharacter constructor emitted invalid spec@v3") from exc
    if len(spec["N"]) != 16 or len(spec["F"]) != 27 or len(spec["R"]) != 9:
        _reject("pointed bicharacter coordinate denominator changed")
    return spec


def _structural_checks(parameter: dict[str, Any], spec: dict[str, Any]):
    matrix = parameter["body"]["matrix"]
    group_product_checks = 0
    associativity_checks = 0
    left_checks = 0
    right_checks = 0
    for a in _LABELS:
        for b in _LABELS:
            product = _add(a, b)
            if [a, b, product, 1] not in spec["N"]:
                _reject("constructed fusion table changed its V4 group law")
            group_product_checks += 1
            for c in _LABELS:
                if _add(product, c) != _add(a, _add(b, c)):
                    _reject("V4 construction group law lost associativity")
                associativity_checks += 1
                if _sign(matrix, _add(a, b), c) != (
                        _sign(matrix, a, c) * _sign(matrix, b, c)):
                    _reject("sign table is not multiplicative in its first input")
                left_checks += 1
                if _sign(matrix, a, _add(b, c)) != (
                        _sign(matrix, a, b) * _sign(matrix, a, c)):
                    _reject("sign table is not multiplicative in its second input")
                right_checks += 1
    symmetrized = [
        [matrix[row][column] ^ matrix[column][row] for column in range(2)]
        for row in range(2)
    ]
    rank = _rank_over_f2(symmetrized)
    if rank != 2:
        _reject("frozen nondegenerate stratum acquired a singular monodromy form")
    return {
        "group_order": 4,
        "group_product_checks": group_product_checks,
        "associativity_checks": associativity_checks,
        "left_bicharacter_checks": left_checks,
        "right_bicharacter_checks": right_checks,
        "symmetrized_matrix": symmetrized,
        "symmetrized_rank_over_f2": rank,
        "n_coordinate_count": len(spec["N"]),
        "f_nonunit_coordinate_count": len(spec["F"]),
        "r_nonunit_coordinate_count": len(spec["R"]),
        "all_coordinates_exact_rational": True,
        "solver_invoked": False,
        "verifier_invoked": False,
    }


def _construction_document(parameter: dict[str, Any]) -> dict[str, Any]:
    spec = _constructed_spec(parameter)
    stratum = stratum_document()
    ruleset = ruleset_document()
    parameter_reference, _parameter_raw = _reference(
        parameter, "parameter_id", PARAMETER_SCHEMA)
    stratum_reference, _stratum_raw = _reference(
        stratum, "stratum_id", STRATUM_SCHEMA)
    ruleset_reference, _ruleset_raw = _reference(
        ruleset, "ruleset_id", RULESET_SCHEMA)
    body = {
        "authority": (
            "deterministic_complete_coordinate_materialization_no_verdict"),
        "parameter": parameter_reference,
        "stratum": stratum_reference,
        "ruleset": ruleset_reference,
        "constructor_route": CONSTRUCTOR_ROUTE,
        "structural_checks": _structural_checks(parameter, spec),
        "spec": spec,
        "coordinate_closure": "complete-exact-nfr-materialized-unverified",
        "scientific_verdict": "NONE",
        "authorities": dict(_FALSE_AUTHORITIES),
    }
    return {
        "schema": CONSTRUCTION_SCHEMA,
        "construction_id": _content_id(
            _CONSTRUCTION_PREFIX, "CONSTRUCTION", body),
        "body": body,
    }


def construct(parameter: object) -> dict[str, Any]:
    exact = validate_parameter(parameter)
    # Fresh construction already checks its complete spec and structural data.
    # Supplied documents still cross validate_construction at their read boundary.
    return _construction_document(exact)


def validate_construction(
        document: object, *, parameter: object | None = None) -> dict[str, Any]:
    exact = _copy_exact(document)
    if (
            type(exact) is not dict or
            set(exact) != {"schema", "construction_id", "body"} or
            exact.get("schema") != CONSTRUCTION_SCHEMA or
            exact["construction_id"] != _content_id(
                _CONSTRUCTION_PREFIX, "CONSTRUCTION", exact["body"])):
        _reject("pointed bicharacter construction identity changed")
    body = exact["body"]
    if parameter is None:
        _reject("construction validation requires its exact parameter")
    exact_parameter = validate_parameter(parameter)
    expected = _construction_document(exact_parameter)
    if exact != expected:
        _reject("pointed bicharacter construction changed")
    return exact


def parameter_reference(parameter: object):
    exact = validate_parameter(parameter)
    return _reference(exact, "parameter_id", PARAMETER_SCHEMA)


def stratum_reference():
    return _reference(stratum_document(), "stratum_id", STRATUM_SCHEMA)


def ruleset_reference():
    return _reference(ruleset_document(), "ruleset_id", RULESET_SCHEMA)


def construction_reference(construction: object, *, parameter: object):
    exact = validate_construction(construction, parameter=parameter)
    return _reference(exact, "construction_id", CONSTRUCTION_SCHEMA)


def all_parameters() -> tuple[dict[str, Any], ...]:
    return tuple(
        build_parameter(row["matrix"])
        for row in stratum_document()["body"]["parameter_points"])


if __name__ == "__main__":
    print(CI.canonical_json(stratum_document()))
