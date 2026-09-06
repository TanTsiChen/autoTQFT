"""Deterministic Deligne-product constructor for two scalar braided presentations.

A parameter names two retained verified scalar presentations (their exact
``spec@v3`` bytes are embedded).  The constructor materializes the complete
exact N/F/R of their Deligne product: objects are label pairs, fusion
multiplicities multiply, and every associator and braiding coordinate is the
product of the factor coordinates (a factor coordinate with a unit input is 1).
Only rational coordinates are supported; anything else is a typed refusal.
Construction is complete coordinate materialization, never validity.
"""

from __future__ import annotations

from fractions import Fraction
import functools
import hashlib
from pathlib import Path
from types import MappingProxyType
from typing import Any

import jsonschema

from autotqft.evidence import exact_json as CI
from autotqft.evidence import reference as REFERENCE
from autotqft.verification import scalar_spec as SPEC

PARAMETER_SCHEMA = "symmetry-stacked-scalar-parameter@v1-candidate"
STRATUM_SCHEMA = "symmetry-stacked-scalar-stratum@v1-candidate"
RULESET_SCHEMA = "symmetry-stacked-scalar-ruleset@v1-candidate"
CONSTRUCTION_SCHEMA = "symmetry-stacked-scalar-construction@v1-candidate"
FAMILY = "deligne-product-of-two-scalar-braided-presentations@v1"
CONSTRUCTOR_ROUTE = "stacked-scalar-deligne-product-constructor@v1"

_PARAMETER_PREFIX = "symmetry-stacked-scalar-parameter-sha256-"
_STRATUM_PREFIX = "symmetry-stacked-scalar-stratum-sha256-"
_RULESET_PREFIX = "symmetry-stacked-scalar-ruleset-sha256-"
_CONSTRUCTION_PREFIX = "symmetry-stacked-scalar-construction-sha256-"
_DOMAIN = b"autoTQFT\0symmetry-stacked-scalar@v1\0"
_HERE = Path(__file__).resolve().parent
_PROTOTYPE = Path(__file__).resolve().parents[2]
_ROOT = _PROTOTYPE.parent
_SCHEMA_PATH = _PROTOTYPE / "schemas" / "symmetry_stacked_scalar_parameter_v1_candidate.schema.json"
_IMPLEMENTATION_FILES = (
    "prototype/autotqft/search/stacked_scalar.py",
    "prototype/schemas/symmetry_stacked_scalar_parameter_v1_candidate.schema.json",
    "prototype/schemas/spec_v3.schema.json",
)
_FALSE_AUTHORITIES = MappingProxyType({
    "scientific_authority": False, "constructor_validity_authority": False,
    "family_exhaustion_authority": False, "category_validity_authority": False,
    "category_identity_authority": False, "equivalence_authority": False,
    "novelty_authority": False, "admission_authority": False,
    "release_authority": False, "writer_authority": False,
    "product_authority": False,
})


class StackedScalarRejected(ValueError):
    """The parameter, a factor, or the construction crossed its boundary."""


def _reject(message):
    raise StackedScalarRejected(message)


def _copy_exact(value):
    try:
        return CI.loads_exact_json(CI.canonical_bytes(value).decode("utf-8"))
    except (TypeError, UnicodeError, ValueError) as exc:
        raise StackedScalarRejected("stacked scalar value is not exact JSON") from exc


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _content_id(prefix, kind, body):
    return prefix + _sha256(_DOMAIN + kind.encode("ascii") + b"\0" + CI.canonical_bytes(body))


def _reference(document, id_field, schema):
    raw = CI.canonical_bytes(document)
    return REFERENCE.build(document[id_field], schema, raw), raw


def _component_reference(relative):
    try:
        raw = (_ROOT / relative).read_bytes()
    except OSError as exc:
        raise StackedScalarRejected("stacked scalar implementation component is unavailable") from exc
    suffix = relative.rsplit(".", 1)[-1]
    schema = "json-schema-source@v1" if suffix == "json" else "python-source@v1"
    media_type = "application/json" if suffix == "json" else "text/plain"
    digest = _sha256(CI.canonical_bytes(["autotqft-stacked-scalar-component@v1", relative, len(raw), _sha256(raw)]))
    return REFERENCE.build("stacked-scalar-component-sha256-" + digest, schema, raw, media_type=media_type), raw


@functools.lru_cache(maxsize=1)
def _parameter_validator():
    return jsonschema.Draft202012Validator(CI.loads_exact_json(_SCHEMA_PATH.read_text(encoding="utf-8")))


def stratum_document():
    body = {
        "authority": "frozen_stratum_description_no_verdict",
        "family": FAMILY,
        "constructor_route": CONSTRUCTOR_ROUTE,
        "parameter_rule": "unordered pairs of retained verified scalar braided presentations with rational coordinates, enumerated in retained-root identity order",
        "value_domain": "rational",
        "finite": False,
        "scientific_verdict": "NONE",
        "authorities": dict(_FALSE_AUTHORITIES),
    }
    return {"schema": STRATUM_SCHEMA, "stratum_id": _content_id(_STRATUM_PREFIX, "STRATUM", body), "body": body}


def ruleset_document():
    components = []
    for relative in _IMPLEMENTATION_FILES:
        reference, _raw = _component_reference(relative)
        components.append({"logical_name": relative, "artifact": reference})
    components.sort(key=lambda row: row["logical_name"])
    body = {
        "authority": "deterministic_coordinate_constructor_no_validity_or_writer",
        "constructor_route": CONSTRUCTOR_ROUTE, "family": FAMILY,
        "parameter_schema": PARAMETER_SCHEMA,
        "output_profile": "complete-exact-nfr-presentation@v1",
        "object_rule": "labels are left*right pairs; unit is unit*unit",
        "fusion_rule": "N((a1,a2),(b1,b2),(c1,c2)) = N1(a1,b1,c1) * N2(a2,b2,c2)",
        "associator_formula": "F = F1 * F2 with unit-input factor coordinates equal to 1",
        "braiding_formula": "R = R1 * R2 with unit-input factor coordinates equal to 1",
        "components": components,
        "scientific_verdict": "NONE",
        "authorities": dict(_FALSE_AUTHORITIES),
    }
    return {"schema": RULESET_SCHEMA, "ruleset_id": _content_id(_RULESET_PREFIX, "RULESET", body), "body": body}


def _rational(value, where):
    if type(value) is not dict or set(value) != {"rat"}:
        _reject("stacked scalar supports rational coordinates only (%s)" % where)
    pair = value["rat"]
    if type(pair) is not list or len(pair) != 2 or any(type(x) is not int for x in pair) or pair[1] <= 0:
        _reject("stacked scalar rational coordinate is malformed (%s)" % where)
    return Fraction(pair[0], pair[1])


def _encode(fraction):
    return {"rat": [fraction.numerator, fraction.denominator]}


def _factor_spec(spec, where):
    exact = _copy_exact(spec)
    try:
        SPEC.validate_complete(exact)
    except (TypeError, ValueError, jsonschema.ValidationError) as exc:
        raise StackedScalarRejected("stacked scalar factor spec is not complete (%s)" % where) from exc
    if exact["indexing"] != "scalar@v1" or exact["multiplicity_free"] is not True:
        _reject("stacked scalar factor must be a scalar multiplicity-free spec (%s)" % where)
    for key, value in list(exact["F"].items()) + list(exact["R"].items()):
        _rational(value, where + ":" + key)
    return exact


def build_parameter(left_id, left_spec, right_id, right_spec):
    left = _factor_spec(left_spec, "left")
    right = _factor_spec(right_spec, "right")
    body = {
        "authority": "untrusted_symmetry_parameter_only_no_verdict_no_writer",
        "stratum_id": stratum_document()["stratum_id"],
        "family": FAMILY,
        "pair_code": _sha256(CI.canonical_bytes([left_id, right_id])),
        "left": {"retained_root_id": left_id, "spec": left},
        "right": {"retained_root_id": right_id, "spec": right},
        "requested_output": "complete-exact-nfr-presentation@v1",
        "scientific_verdict": "NONE",
        "authorities": dict(_FALSE_AUTHORITIES),
    }
    document = {"schema": PARAMETER_SCHEMA, "parameter_id": _content_id(_PARAMETER_PREFIX, "PARAMETER", body), "body": body}
    return validate_parameter(document)


def validate_parameter(document):
    exact = _copy_exact(document)
    try:
        _parameter_validator().validate(exact)
    except jsonschema.ValidationError as exc:
        raise StackedScalarRejected("stacked scalar parameter is invalid") from exc
    body = exact["body"]
    if exact["parameter_id"] != _content_id(_PARAMETER_PREFIX, "PARAMETER", body):
        _reject("stacked scalar parameter identity changed")
    if body["stratum_id"] != stratum_document()["stratum_id"]:
        _reject("stacked scalar parameter stratum changed")
    if body["pair_code"] != _sha256(CI.canonical_bytes([body["left"]["retained_root_id"], body["right"]["retained_root_id"]])):
        _reject("stacked scalar pair code changed")
    _factor_spec(body["left"]["spec"], "left")
    _factor_spec(body["right"]["spec"], "right")
    return exact


def _pair(a, b):
    return a + "*" + b


def _product_spec(left, right):
    l_unit, r_unit = left["unit"], right["unit"]
    labels = [_pair(a, b) for a in left["labels"] for b in right["labels"]]
    n1 = [row for row in left["N"] if row[3] > 0]
    n2 = [row for row in right["N"] if row[3] > 0]
    n = sorted(
        [[_pair(a1, a2), _pair(b1, b2), _pair(c1, c2), m1 * m2] for a1, b1, c1, m1 in n1 for a2, b2, c2, m2 in n2])
    fusion = {}
    for a, b, c, m in n:
        fusion.setdefault((a, b), []).append(c)
        if m != 1:
            _reject("stacked scalar product is not multiplicity-free")
    def lookup(table, key_parts, unit, inputs):
        # Only unit *inputs* trivialize a factor coordinate; unit outputs do not.
        if any(part == unit for part in key_parts[:inputs]):
            return Fraction(1)
        value = table.get("|".join(key_parts))
        if value is None:
            _reject("stacked scalar factor coordinate is absent: " + "|".join(key_parts))
        return _rational(value, "|".join(key_parts))
    unit = _pair(l_unit, r_unit)
    nonunit = [x for x in labels if x != unit]
    f = {}
    for a in nonunit:
        for b in nonunit:
            for c in nonunit:
                for e in fusion.get((a, b), []):
                    for g in fusion.get((b, c), []):
                        for d in fusion.get((e, c), []):
                            if d not in fusion.get((a, g), []):
                                continue
                            parts = [x.split("*") for x in (a, b, c, d, e, g)]
                            lv = lookup(left["F"], [p[0] for p in parts], l_unit, 3)
                            rv = lookup(right["F"], [p[1] for p in parts], r_unit, 3)
                            f["|".join((a, b, c, d, e, g))] = _encode(lv * rv)
    r = {}
    for a in nonunit:
        for b in nonunit:
            for c in fusion.get((a, b), []):
                parts = [x.split("*") for x in (a, b, c)]
                lv = lookup(left["R"], [p[0] for p in parts], l_unit, 2)
                rv = lookup(right["R"], [p[1] for p in parts], r_unit, 2)
                r["|".join((a, b, c))] = _encode(lv * rv)
    return {
        "schema": "spec@v3", "indexing": "scalar@v1",
        "ring": "stacked(" + left["ring"] + "," + right["ring"] + ")",
        "cat": "stacked(" + left["cat"] + "," + right["cat"] + ")",
        "labels": labels, "unit": unit, "N": n, "F": f, "R": r,
        "unrecognised": [], "multiplicity_free": True,
    }


def _structural_checks(parameter, spec):
    return {
        "left_rank": len(parameter["body"]["left"]["spec"]["labels"]),
        "right_rank": len(parameter["body"]["right"]["spec"]["labels"]),
        "product_rank": len(spec["labels"]),
        "n_coordinate_count": len(spec["N"]),
        "f_nonunit_coordinate_count": len(spec["F"]),
        "r_nonunit_coordinate_count": len(spec["R"]),
        "all_coordinates_exact_rational": True,
        "complete_spec_validated": True,
    }


def _construction_document(parameter):
    body_p = parameter["body"]
    spec = _product_spec(body_p["left"]["spec"], body_p["right"]["spec"])
    try:
        SPEC.validate_complete(spec)
    except (TypeError, ValueError, jsonschema.ValidationError) as exc:
        raise StackedScalarRejected("stacked scalar product spec is not complete") from exc
    parameter_reference, _ = _reference(parameter, "parameter_id", PARAMETER_SCHEMA)
    stratum_reference, _ = _reference(stratum_document(), "stratum_id", STRATUM_SCHEMA)
    ruleset_reference, _ = _reference(ruleset_document(), "ruleset_id", RULESET_SCHEMA)
    body = {
        "authority": "deterministic_complete_coordinate_materialization_no_verdict",
        "parameter": parameter_reference, "stratum": stratum_reference, "ruleset": ruleset_reference,
        "constructor_route": CONSTRUCTOR_ROUTE,
        "structural_checks": _structural_checks(parameter, spec),
        "spec": spec,
        "coordinate_closure": "complete-exact-nfr-materialized-unverified",
        "scientific_verdict": "NONE",
        "authorities": dict(_FALSE_AUTHORITIES),
    }
    return {"schema": CONSTRUCTION_SCHEMA, "construction_id": _content_id(_CONSTRUCTION_PREFIX, "CONSTRUCTION", body), "body": body}


def construct(parameter):
    exact = validate_parameter(parameter)
    return validate_construction(_construction_document(exact), parameter=exact)


def validate_construction(document, *, parameter=None):
    exact = _copy_exact(document)
    if (type(exact) is not dict or set(exact) != {"schema", "construction_id", "body"} or
            exact.get("schema") != CONSTRUCTION_SCHEMA or
            exact["construction_id"] != _content_id(_CONSTRUCTION_PREFIX, "CONSTRUCTION", exact["body"])):
        _reject("stacked scalar construction identity changed")
    if parameter is None:
        _reject("construction validation requires its exact parameter")
    if exact != _construction_document(validate_parameter(parameter)):
        _reject("stacked scalar construction changed")
    return exact


def parameter_reference(parameter):
    return _reference(validate_parameter(parameter), "parameter_id", PARAMETER_SCHEMA)


def stratum_reference():
    return _reference(stratum_document(), "stratum_id", STRATUM_SCHEMA)


def ruleset_reference():
    return _reference(ruleset_document(), "ruleset_id", RULESET_SCHEMA)


def construction_reference(construction, *, parameter):
    return _reference(validate_construction(construction, parameter=parameter), "construction_id", CONSTRUCTION_SCHEMA)
