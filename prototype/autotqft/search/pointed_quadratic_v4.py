#!/usr/bin/env python3
"""Complete exact pointed-braided ``V4`` quadratic-form constructor.

The bounded stratum is the 32 labelled parameter points obtained by
specializing the finite-abelian exponential cocycle formula to
``V4 = (Z/2)^2``.  A parameter is

``p = (p0, p1) in (Z/4)^2`` and ``q01 in Z/2``.

The deterministic constructor emits the complete normalized pointed scalar
``N/F/R`` presentation.  Unlike the earlier strict bicharacter calibration,
24 of these points have a nontrivial associator.  Exact fourth roots use the
canonical irreducible-polynomial/root-index contract; no floating selector is
accepted or emitted.

The finite parameter cover is a known formula stratum, not a category census,
an automorphism quotient, external novelty, or a validity verdict.  The
ordinary verifier and SP2 identity/equivalence remain separate downstream
owners.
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


PARAMETER_SCHEMA = (
    "symmetry-pointed-quadratic-form-v4-parameter@v1-candidate")
STRATUM_SCHEMA = "symmetry-pointed-quadratic-form-v4-stratum@v1-candidate"
RULESET_SCHEMA = "symmetry-pointed-quadratic-form-v4-ruleset@v1-candidate"
CONSTRUCTION_SCHEMA = (
    "symmetry-pointed-quadratic-form-v4-construction@v1-candidate")
FAMILY = "pointed-braided-v4-abelian-quadratic-form@v1"
CONSTRUCTOR_ROUTE = "pointed-v4-quadratic-form-constructor@v1"
SCIENTIFIC_REFERENCE_ID = (
    "Braunling_pointed_braided_quadratic_cocycle@arxiv_2005_05243v1")

_PARAMETER_PREFIX = (
    "symmetry-pointed-quadratic-form-v4-parameter-sha256-")
_STRATUM_PREFIX = "symmetry-pointed-quadratic-form-v4-stratum-sha256-"
_RULESET_PREFIX = "symmetry-pointed-quadratic-form-v4-ruleset-sha256-"
_CONSTRUCTION_PREFIX = (
    "symmetry-pointed-quadratic-form-v4-construction-sha256-")
_DOMAIN = b"autoTQFT\0symmetry-pointed-quadratic-form-v4@v1\0"
_PROTOTYPE = Path(__file__).resolve().parents[2]
_ROOT = _PROTOTYPE.parent
_SCHEMA_PATH = (
    _PROTOTYPE / "schemas" /
    "symmetry_pointed_quadratic_form_v4_parameter_v1_candidate.schema.json")
_IMPLEMENTATION_FILES = (
    "prototype/autotqft/search/pointed_quadratic_v4.py",
    "prototype/schemas/"
    "symmetry_pointed_quadratic_form_v4_parameter_v1_candidate.schema.json",
    "prototype/autotqft/verification/scalar_spec.py",
    "prototype/schemas/spec_v3.schema.json",
    "prototype/autotqft/evidence/exact_json.py",
    "prototype/autotqft/evidence/reference.py",
)
_GROUP = ("0", "e1", "e2", "e12")
_NONUNIT = _GROUP[1:]
_BITS = {
    "0": (0, 0),
    "e1": (1, 0),
    "e2": (0, 1),
    "e12": (1, 1),
}
_LABEL_BY_BITS = {bits: label for label, bits in _BITS.items()}
_ONE = {"rat": [1, 1]}
_MINUS_ONE = {"rat": [-1, 1]}
_I = {
    "coeffs": [1, 0, 1],
    "root_order": "real_imag_lex_exact@v1",
    "root_index": 2,
}
_MINUS_I = {**_I, "root_index": 1}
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


class PointedQuadraticV4Rejected(ValueError):
    """A parameter, source formula, construction, or exact output changed."""


def _reject(message: str) -> None:
    raise PointedQuadraticV4Rejected(message)


def _copy_exact(value: object):
    try:
        return CI.loads_exact_json(CI.canonical_bytes(value).decode("utf-8"))
    except (TypeError, UnicodeError, ValueError) as exc:
        raise PointedQuadraticV4Rejected(
            "pointed quadratic V4 value is not exact JSON") from exc


def _sha256(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _content_id(prefix: str, kind: str, body: object) -> str:
    return prefix + _sha256(
        _DOMAIN + kind.encode("ascii") + b"\0" + CI.canonical_bytes(body))


def _reference(document: dict[str, Any], id_field: str, schema: str):
    raw = CI.canonical_bytes(document)
    return REFERENCE.build(
        document[id_field], schema, raw), raw


def _parameter_code(p_parameters: object, q01_parameter: object) -> str:
    if (
            type(p_parameters) is not list or len(p_parameters) != 2 or
            any(type(value) is not int or not 0 <= value <= 3
                for value in p_parameters) or
            type(q01_parameter) is not int or q01_parameter not in (0, 1)):
        _reject("pointed quadratic V4 parameters are outside their ranges")
    return "p%d%d-q%d" % (
        p_parameters[0], p_parameters[1], q01_parameter)


def _stratum_body() -> dict[str, Any]:
    points = []
    for p0 in range(4):
        for p1 in range(4):
            for q01 in range(2):
                parameters = [p0, p1]
                points.append({
                    "ordinal": len(points) + 1,
                    "parameter_code": _parameter_code(parameters, q01),
                    "p_parameters": parameters,
                    "q01_parameter": q01,
                    "nontrivial_associator": bool(p0 % 2 or p1 % 2),
                })
    if len(points) != 32 or sum(
            row["nontrivial_associator"] for row in points) != 24:
        _reject("pointed quadratic V4 stratum denominator changed")
    return {
        "authority": (
            "finite_source_parameter_cover_only_no_category_or_family_verdict"),
        "stratum_key": "v4-abelian-quadratic-form-32-point-calibration@v1",
        "family": FAMILY,
        "group_decomposition": ["Z/2", "Z/2"],
        "coordinate_order": ["e1", "e2"],
        "parameter_ranges": {
            "p_parameters": [0, 1, 2, 3],
            "q01_parameter": [0, 1],
        },
        "parameter_points": points,
        "parameter_count": 32,
        "nontrivial_associator_parameter_count": 24,
        "source_parameter_domain_exactly_enumerated": True,
        "automorphism_quotient_computed": False,
        "sp2_identity_partition_computed": False,
        "external_novelty_computed": False,
        "intended_use": (
            "bounded-complete-category-compiler-and-dedup-calibration"),
        "scientific_verdict": "NONE",
        "authorities": dict(_FALSE_AUTHORITIES),
    }


def stratum_document() -> dict[str, Any]:
    body = _stratum_body()
    return validate_stratum({
        "schema": STRATUM_SCHEMA,
        "stratum_id": _content_id(_STRATUM_PREFIX, "STRATUM", body),
        "body": body,
    })


def validate_stratum(document: object) -> dict[str, Any]:
    exact = _copy_exact(document)
    if (
            type(exact) is not dict or
            set(exact) != {"schema", "stratum_id", "body"} or
            exact.get("schema") != STRATUM_SCHEMA or
            exact.get("body") != _stratum_body() or
            exact.get("stratum_id") != _content_id(
                _STRATUM_PREFIX, "STRATUM", exact.get("body"))):
        _reject("pointed quadratic V4 stratum changed")
    return exact


def _scientific_sources() -> list[dict[str, Any]]:
    return [{
        "reference_id": SCIENTIFIC_REFERENCE_ID,
        "source": (
            "O. Braunling, Quinn's formula and abelian 3-cocycles for "
            "quadratic forms"),
        "pin": "arXiv:2005.05243v1",
        "locator": (
            "Theorem 2.4; Theorem 8.1 and equations (8.1)--(8.2)"),
        "role": (
            "finite-abelian quadratic-form parameters and explicit complete "
            "pointed braided associator/braiding representatives"),
        "applicability": (
            "G=(Z/2)^2, p0 and p1 range over Z/4, q01 ranges over Z/2, "
            "and group coordinates use representatives 0 and 1"),
        "convention_translation": (
            "the source multiplicative h is repository scalar F and the "
            "source c is repository scalar R; exact fourth roots use the "
            "real-imaginary lexicographic polynomial-root contract"),
        "independent_checks": (
            "the constructor enumerates the normalized cocycle and both "
            "abelian hexagon identities exactly; the ordinary verifier still "
            "checks every complete pentagon and both complete hexagons, and "
            "SP2 separately owns category identity/equivalence"),
    }]


def _component_reference(relative: str):
    try:
        raw = (_ROOT / relative).read_bytes()
    except OSError as exc:
        raise PointedQuadraticV4Rejected(
            "pointed quadratic V4 implementation component is unavailable") \
            from exc
    suffix = relative.rsplit(".", 1)[-1]
    schema = "json-schema-source@v1" if suffix == "json" else "python-source@v1"
    media_type = "application/json" if suffix == "json" else "text/plain"
    digest = _sha256(CI.canonical_bytes([
        "autotqft-pointed-quadratic-v4-component@v1", relative,
        len(raw), _sha256(raw),
    ]))
    return REFERENCE.build(
        "pointed-quadratic-v4-component-sha256-" + digest,
        schema, raw, media_type=media_type), raw


def _ruleset_body() -> dict[str, Any]:
    components = []
    for relative in _IMPLEMENTATION_FILES:
        reference, _raw = _component_reference(relative)
        components.append({"logical_name": relative, "artifact": reference})
    components.sort(key=lambda row: row["logical_name"])
    return {
        "authority": "deterministic_coordinate_constructor_no_validity_or_writer",
        "constructor_route": CONSTRUCTOR_ROUTE,
        "family": FAMILY,
        "parameter_schema": PARAMETER_SCHEMA,
        "output_profile": "complete-exact-nfr-presentation@v1",
        "group_law": "componentwise-addition-over-f2",
        "parameter_point_count": 32,
        "associator_formula": (
            "F(x,y,z)=product_i exp(2*pi*i*p_i*x_i*"
            "(y_i+z_i-[y_i+z_i]_2)/4)"),
        "braiding_formula": (
            "R(x,y)=exp(2*pi*i*(sum_i p_i*x_i*y_i/4+"
            "q01*x_0*y_1/2))"),
        "scientific_sources": _scientific_sources(),
        "components": components,
        "scientific_verdict": "NONE",
        "authorities": dict(_FALSE_AUTHORITIES),
    }


def ruleset_document() -> dict[str, Any]:
    body = _ruleset_body()
    return validate_ruleset({
        "schema": RULESET_SCHEMA,
        "ruleset_id": _content_id(_RULESET_PREFIX, "RULESET", body),
        "body": body,
    })


def validate_ruleset(document: object) -> dict[str, Any]:
    exact = _copy_exact(document)
    if (
            type(exact) is not dict or
            set(exact) != {"schema", "ruleset_id", "body"} or
            exact.get("schema") != RULESET_SCHEMA or
            exact.get("body") != _ruleset_body() or
            exact.get("ruleset_id") != _content_id(
                _RULESET_PREFIX, "RULESET", exact.get("body"))):
        _reject("pointed quadratic V4 ruleset changed")
    return exact


@functools.lru_cache(maxsize=1)
def _parameter_validator():
    try:
        schema = CI.loads_exact_json(_SCHEMA_PATH.read_text(encoding="utf-8"))
        jsonschema.Draft202012Validator.check_schema(schema)
    except (OSError, TypeError, UnicodeError, ValueError,
            jsonschema.SchemaError) as exc:
        raise PointedQuadraticV4Rejected(
            "pointed quadratic V4 parameter schema is unavailable") from exc
    return jsonschema.Draft202012Validator(schema)


def build_parameter(
        p_parameters: object, q01_parameter: object) -> dict[str, Any]:
    exact_p = _copy_exact(p_parameters)
    exact_q = _copy_exact(q01_parameter)
    code = _parameter_code(exact_p, exact_q)
    stratum = stratum_document()
    row = next(
        (point for point in stratum["body"]["parameter_points"]
         if point["parameter_code"] == code), None)
    if row is None:
        _reject("pointed quadratic V4 parameter is outside the stratum")
    body = {
        "authority": "untrusted_symmetry_parameter_only_no_verdict_no_writer",
        "stratum_id": stratum["stratum_id"],
        "family": FAMILY,
        "group_decomposition": ["Z/2", "Z/2"],
        "coordinate_order": ["e1", "e2"],
        "point_ordinal": row["ordinal"],
        "parameter_code": code,
        "p_parameters": exact_p,
        "q01_parameter": exact_q,
        "requested_output": "complete-exact-nfr-presentation@v1",
        "scientific_verdict": "NONE",
        "authorities": dict(_FALSE_AUTHORITIES),
    }
    return validate_parameter({
        "schema": PARAMETER_SCHEMA,
        "parameter_id": _content_id(_PARAMETER_PREFIX, "PARAMETER", body),
        "body": body,
    })


def validate_parameter(document: object) -> dict[str, Any]:
    exact = _copy_exact(document)
    try:
        _parameter_validator().validate(exact)
    except jsonschema.ValidationError as exc:
        raise PointedQuadraticV4Rejected(
            "pointed quadratic V4 parameter fails its strict schema") from exc
    body = exact["body"]
    code = _parameter_code(
        body["p_parameters"], body["q01_parameter"])
    stratum = stratum_document()
    allowed = {
        row["parameter_code"]: row
        for row in stratum["body"]["parameter_points"]
    }
    row = allowed.get(code)
    if (
            exact["parameter_id"] != _content_id(
                _PARAMETER_PREFIX, "PARAMETER", body) or
            body["stratum_id"] != stratum["stratum_id"] or
            body["family"] != FAMILY or
            body["parameter_code"] != code or
            row is None or body["point_ordinal"] != row["ordinal"] or
            body["p_parameters"] != row["p_parameters"] or
            body["q01_parameter"] != row["q01_parameter"] or
            body["authorities"] != dict(_FALSE_AUTHORITIES)):
        _reject("pointed quadratic V4 parameter is outside the frozen stratum")
    return exact


def _add(left: str, right: str) -> str:
    left_bits = _BITS[left]
    right_bits = _BITS[right]
    return _LABEL_BY_BITS[
        (left_bits[0] ^ right_bits[0], left_bits[1] ^ right_bits[1])]


def _zeta4(exponent: int) -> dict[str, Any]:
    value = exponent % 4
    return _copy_exact((_ONE, _I, _MINUS_ONE, _MINUS_I)[value])


# scientific-ref:Braunling_pointed_braided_quadratic_cocycle@arxiv_2005_05243v1
def _f_exponent(
        p_parameters: list[int], x: str, y: str, z: str) -> int:
    x_bits = _BITS[x]
    y_bits = _BITS[y]
    z_bits = _BITS[z]
    exponent = 0
    for index in range(2):
        unreduced = y_bits[index] + z_bits[index]
        carry = unreduced - (unreduced % 2)
        exponent += p_parameters[index] * x_bits[index] * carry
    return exponent % 4


def _r_exponent(
        p_parameters: list[int], q01_parameter: int,
        x: str, y: str) -> int:
    x_bits = _BITS[x]
    y_bits = _BITS[y]
    return (
        p_parameters[0] * x_bits[0] * y_bits[0] +
        p_parameters[1] * x_bits[1] * y_bits[1] +
        2 * q01_parameter * x_bits[0] * y_bits[1]
    ) % 4


def _constructed_spec(parameter: dict[str, Any]) -> dict[str, Any]:
    body = parameter["body"]
    p_parameters = body["p_parameters"]
    q01_parameter = body["q01_parameter"]
    fusion = [
        [left, right, _add(left, right), 1]
        for left in _GROUP for right in _GROUP
    ]
    f_table = {}
    for a in _NONUNIT:
        for b in _NONUNIT:
            for c in _NONUNIT:
                e = _add(a, b)
                f = _add(b, c)
                d = _add(e, c)
                if d != _add(a, f):
                    _reject("pointed quadratic V4 group law lost associativity")
                f_table["|".join((a, b, c, d, e, f))] = _zeta4(
                    _f_exponent(p_parameters, a, b, c))
    r_table = {
        "|".join((a, b, _add(a, b))): _zeta4(
            _r_exponent(p_parameters, q01_parameter, a, b))
        for a in _NONUNIT for b in _NONUNIT
    }
    spec = {
        "schema": "spec@v3",
        "indexing": "scalar@v1",
        "ring": "pointed-v4-group-law",
        "cat": "pointed-v4-quadratic-form-" + body["parameter_code"],
        "labels": list(_GROUP),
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
        raise PointedQuadraticV4Rejected(
            "pointed quadratic V4 constructor emitted invalid spec@v3") from exc
    if len(spec["N"]) != 16 or len(spec["F"]) != 27 or len(spec["R"]) != 9:
        _reject("pointed quadratic V4 coordinate denominator changed")
    return spec


def _structural_checks(
        parameter: dict[str, Any], spec: dict[str, Any]) -> dict[str, Any]:
    body = parameter["body"]
    p_parameters = body["p_parameters"]
    q01_parameter = body["q01_parameter"]
    group_product_checks = 0
    associativity_checks = 0
    normalized_cocycle_checks = 0
    normalized_braiding_checks = 0
    pentagon_cocycle_checks = 0
    left_hexagon_checks = 0
    right_hexagon_checks = 0

    for a in _GROUP:
        for b in _GROUP:
            product = _add(a, b)
            if [a, b, product, 1] not in spec["N"]:
                _reject("pointed quadratic V4 fusion table changed")
            group_product_checks += 1
            if (
                    _r_exponent(p_parameters, q01_parameter, "0", a) or
                    _r_exponent(p_parameters, q01_parameter, a, "0")):
                _reject("pointed quadratic V4 braiding lost normalization")
            normalized_braiding_checks += 2
            for c in _GROUP:
                if _add(product, c) != _add(a, _add(b, c)):
                    _reject("pointed quadratic V4 group law lost associativity")
                associativity_checks += 1
                if any((
                        _f_exponent(p_parameters, "0", b, c),
                        _f_exponent(p_parameters, a, "0", c),
                        _f_exponent(p_parameters, a, b, "0"))):
                    _reject("pointed quadratic V4 cocycle lost normalization")
                normalized_cocycle_checks += 3

                left = (
                    _r_exponent(
                        p_parameters, q01_parameter, _add(a, b), c) -
                    _r_exponent(p_parameters, q01_parameter, a, c) -
                    _r_exponent(p_parameters, q01_parameter, b, c) +
                    _f_exponent(p_parameters, a, c, b) -
                    _f_exponent(p_parameters, a, b, c) -
                    _f_exponent(p_parameters, c, a, b)) % 4
                if left:
                    _reject("pointed quadratic V4 left hexagon formula changed")
                left_hexagon_checks += 1

                right = (
                    _r_exponent(
                        p_parameters, q01_parameter, a, _add(b, c)) -
                    _r_exponent(p_parameters, q01_parameter, a, b) -
                    _r_exponent(p_parameters, q01_parameter, a, c) +
                    _f_exponent(p_parameters, a, b, c) +
                    _f_exponent(p_parameters, b, c, a) -
                    _f_exponent(p_parameters, b, a, c)) % 4
                if right:
                    _reject("pointed quadratic V4 right hexagon formula changed")
                right_hexagon_checks += 1

                for d in _GROUP:
                    cocycle = (
                        _f_exponent(p_parameters, b, c, d) +
                        _f_exponent(p_parameters, a, _add(b, c), d) +
                        _f_exponent(p_parameters, a, b, c) -
                        _f_exponent(p_parameters, _add(a, b), c, d) -
                        _f_exponent(p_parameters, a, b, _add(c, d))) % 4
                    if cocycle:
                        _reject("pointed quadratic V4 cocycle pentagon changed")
                    pentagon_cocycle_checks += 1

    for a in _NONUNIT:
        for b in _NONUNIT:
            for c in _NONUNIT:
                key = "|".join((
                    a, b, c, _add(_add(a, b), c),
                    _add(a, b), _add(b, c)))
                if spec["F"][key] != _zeta4(
                        _f_exponent(p_parameters, a, b, c)):
                    _reject("pointed quadratic V4 F materialization changed")
            r_key = "|".join((a, b, _add(a, b)))
            if spec["R"][r_key] != _zeta4(
                    _r_exponent(p_parameters, q01_parameter, a, b)):
                _reject("pointed quadratic V4 R materialization changed")

    nontrivial_f_coordinates = sum(
        value != _ONE for value in spec["F"].values())
    nonrational_r_coordinates = sum(
        set(value) == {"coeffs", "root_order", "root_index"}
        for value in spec["R"].values())
    expected_nontrivial = bool(
        p_parameters[0] % 2 or p_parameters[1] % 2)
    if (nontrivial_f_coordinates > 0) != expected_nontrivial:
        _reject("pointed quadratic V4 associator profile changed")
    return {
        "group_order": 4,
        "group_product_checks": group_product_checks,
        "associativity_checks": associativity_checks,
        "normalized_cocycle_checks": normalized_cocycle_checks,
        "normalized_braiding_checks": normalized_braiding_checks,
        "pentagon_cocycle_checks": pentagon_cocycle_checks,
        "left_hexagon_checks": left_hexagon_checks,
        "right_hexagon_checks": right_hexagon_checks,
        "quadratic_trace_zeta4_exponents": [
            _r_exponent(p_parameters, q01_parameter, label, label)
            for label in _GROUP
        ],
        "nontrivial_associator": expected_nontrivial,
        "nontrivial_f_coordinate_count": nontrivial_f_coordinates,
        "nonrational_r_coordinate_count": nonrational_r_coordinates,
        "n_coordinate_count": len(spec["N"]),
        "f_nonunit_coordinate_count": len(spec["F"]),
        "r_nonunit_coordinate_count": len(spec["R"]),
        "all_coordinates_exact": True,
        "solver_invoked": False,
        "ordinary_category_verifier_invoked": False,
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
        "authority": "deterministic_complete_coordinate_materialization_no_verdict",
        "parameter": parameter_reference,
        "stratum": stratum_reference,
        "ruleset": ruleset_reference,
        "constructor_route": CONSTRUCTOR_ROUTE,
        "scientific_sources": _scientific_sources(),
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
    return validate_construction(_construction_document(exact), parameter=exact)


def validate_construction(
        document: object, *, parameter: object | None = None) -> dict[str, Any]:
    exact = _copy_exact(document)
    if (
            type(exact) is not dict or
            set(exact) != {"schema", "construction_id", "body"} or
            exact.get("schema") != CONSTRUCTION_SCHEMA or
            exact.get("construction_id") != _content_id(
                _CONSTRUCTION_PREFIX, "CONSTRUCTION", exact.get("body"))):
        _reject("pointed quadratic V4 construction identity changed")
    if parameter is None:
        _reject("construction validation requires its exact parameter")
    exact_parameter = validate_parameter(parameter)
    if exact != _construction_document(exact_parameter):
        _reject("pointed quadratic V4 construction changed")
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
        build_parameter(row["p_parameters"], row["q01_parameter"])
        for row in stratum_document()["body"]["parameter_points"])


if __name__ == "__main__":
    print(CI.canonical_json(stratum_document()))
