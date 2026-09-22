"""Complete scalar/matrix Deligne products in an explicit tensor-product basis.

A parameter names two retained verified scalar presentations (their exact
``spec@v3`` bytes are embedded). The shared constructor materializes complete
exact N/F or N/F/R of a Deligne product: objects are label pairs, fusion
multiplicities multiply, and every associator and braiding coordinate is the
product of the factor coordinates (unit-input blocks use the strict identity).
Rational and canonically indexed algebraic coordinates use exact products.
Construction is complete coordinate materialization, never validity. Matrix
fusion bases use (left_index - 1) * right_multiplicity + right_index.
The legacy parameter contract below remains scalar braided; general complete
outputs use the existing presented-data proposal/proof consumer.
An explicit tensor-closed set of simple pairs selects a complete full
subcategory directly. Omitting that selection continues to mean the whole
product, including for all historical parameters.
# scientific-ref: EGNO_reverse_braiding_deligne_product@tensor_categories_2015
"""

from __future__ import annotations

import functools
import hashlib
from itertools import product
from pathlib import Path
from types import MappingProxyType
from typing import Any

import jsonschema

from autotqft.evidence import exact_json as CI
from autotqft.evidence import reference as REFERENCE
from autotqft.evidence import category_contract as CONTRACT
from autotqft.backends import algebraic_products as PRODUCTS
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
    "prototype/autotqft/search/deligne.py",
    "prototype/schemas/symmetry_stacked_scalar_parameter_v1_candidate.schema.json",
    "prototype/schemas/spec_v3.schema.json",
) + PRODUCTS.SOURCE_FILES
_FALSE_AUTHORITIES = MappingProxyType({
    "scientific_authority": False, "constructor_validity_authority": False,
    "family_exhaustion_authority": False, "category_validity_authority": False,
    "category_identity_authority": False, "equivalence_authority": False,
    "novelty_authority": False, "admission_authority": False,
    "release_authority": False, "writer_authority": False,
    "product_authority": False,
})


class DeligneProductRejected(ValueError):
    """The parameter, a factor, or the construction crossed its boundary."""


class DeligneProductUnavailable(RuntimeError):
    """Exact coefficient arithmetic did not finish; no category verdict."""


def _reject(message):
    raise DeligneProductRejected(message)


def _copy_exact(value):
    try:
        return CI.copy_exact(value)
    except (TypeError, UnicodeError, ValueError) as exc:
        raise DeligneProductRejected("Deligne value is not exact JSON") from exc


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
        raise DeligneProductRejected("Deligne implementation component is unavailable") from exc
    suffix = relative.rsplit(".", 1)[-1]
    schema = {"json": "json-schema-source@v1", "jl": "julia-source@v1",
              "py": "python-source@v1"}[suffix]
    media_type = "application/json" if suffix == "json" else "text/plain"
    digest = _sha256(CI.canonical_bytes(["autotqft-stacked-scalar-component@v1", relative, len(raw), _sha256(raw)]))
    return REFERENCE.build("stacked-scalar-component-sha256-" + digest, schema, raw, media_type=media_type), raw


@functools.lru_cache(maxsize=1)
def _parameter_validator():
    return jsonschema.Draft202012Validator(CI.loads_exact_json(_SCHEMA_PATH.read_text(encoding="utf-8")))


def stratum_document(*, rational_only=False, tensor_closed=False):
    body = {
        "authority": "frozen_stratum_description_no_verdict",
        "family": FAMILY,
        "constructor_route": CONSTRUCTOR_ROUTE,
        "parameter_rule": (
            "unordered pairs of retained verified scalar braided presentations with rational coordinates, enumerated in retained-root identity order"
            if rational_only else
            "unordered pairs of complete scalar braided presentations with exact algebraic coordinates; factor references describe proposal provenance, not validity"),
        "value_domain": "rational" if rational_only else "exact_algebraic",
        "finite": False,
        "scientific_verdict": "NONE",
        "authorities": dict(_FALSE_AUTHORITIES),
    }
    if tensor_closed:
        body["parameter_rule"] = (
            "two complete scalar braided presentations and an explicit unit-, dual- and tensor-closed set of simple pairs; construct the complete full subcategory, not the ambient product")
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
        "object_rule": "labels injectively encode ordered left/right pairs; unit is the pair of units; an explicit simple_pairs selection must be unit-, dual- and tensor-closed and selects the complete full subcategory",
        "fusion_rule": "N((a1,a2),(b1,b2),(c1,c2)) = N1(a1,b1,c1) * N2(a2,b2,c2)",
        "associator_formula": "F = F1 * F2 with unit-input factor coordinates equal to 1",
        "braiding_formula": "R = R1 * R2 with unit-input factor coordinates equal to 1",
        "components": components,
        "scientific_verdict": "NONE",
        "authorities": dict(_FALSE_AUTHORITIES),
    }
    return {"schema": RULESET_SCHEMA, "ruleset_id": _content_id(_RULESET_PREFIX, "RULESET", body), "body": body}


def _factor_spec(spec, where, *, braided=True, scalar_only=False):
    exact = _copy_exact(spec)
    if not braided:
        # Forget a supplied braiding explicitly when selecting the NF profile.
        exact["R"] = {}
    try:
        if exact.get("indexing") == "scalar@v1":
            (SPEC.validate_complete if braided else SPEC.validate_complete_fusion)(exact)
        else:
            CONTRACT.validate_complete_spec_v3(exact, braided=braided)
    except (TypeError, ValueError, jsonschema.ValidationError) as exc:
        raise DeligneProductRejected("Deligne factor spec is not complete (%s)" % where) from exc
    if scalar_only and (exact["indexing"] != "scalar@v1" or exact["multiplicity_free"] is not True):
        _reject("stacked scalar factor must be a scalar multiplicity-free spec (%s)" % where)
    return exact


def build_parameter(left_id, left_spec, right_id, right_spec, *, simple_pairs=None):
    left, right = _copy_exact(left_spec), _copy_exact(right_spec)
    body = {
        "authority": "untrusted_symmetry_parameter_only_no_verdict_no_writer",
        "stratum_id": stratum_document(tensor_closed=simple_pairs is not None)["stratum_id"],
        "family": FAMILY,
        "pair_code": _sha256(CI.canonical_bytes([left_id, right_id])),
        "left": {"retained_root_id": left_id, "spec": left},
        "right": {"retained_root_id": right_id, "spec": right},
        "requested_output": "complete-exact-nfr-presentation@v1",
        "scientific_verdict": "NONE",
        "authorities": dict(_FALSE_AUTHORITIES),
    }
    if simple_pairs is not None:
        body["simple_pairs"] = _copy_exact(simple_pairs)
    document = {"schema": PARAMETER_SCHEMA, "parameter_id": _content_id(_PARAMETER_PREFIX, "PARAMETER", body), "body": body}
    return validate_parameter(document)


def validate_parameter(document):
    exact = _copy_exact(document)
    try:
        _parameter_validator().validate(exact)
    except jsonschema.ValidationError as exc:
        raise DeligneProductRejected("stacked scalar parameter is invalid") from exc
    body = exact["body"]
    if exact["parameter_id"] != _content_id(_PARAMETER_PREFIX, "PARAMETER", body):
        _reject("stacked scalar parameter identity changed")
    legacy = body["stratum_id"] == stratum_document(rational_only=True)["stratum_id"]
    restricted = "simple_pairs" in body
    if ((legacy and restricted) or
            (not legacy and body["stratum_id"] != stratum_document(tensor_closed=restricted)["stratum_id"])):
        _reject("stacked scalar parameter stratum changed")
    if body["pair_code"] != _sha256(CI.canonical_bytes([body["left"]["retained_root_id"], body["right"]["retained_root_id"]])):
        _reject("stacked scalar pair code changed")
    for side in ("left", "right"):
        spec = _factor_spec(body[side]["spec"], side, scalar_only=True)
        if legacy and any(set(v) != {"rat"} for table in (spec["F"], spec["R"]) for v in table.values()):
            _reject("historical rational-only parameter has nonrational coordinates")
    if restricted:
        _product_structure(body["left"]["spec"], body["right"]["spec"], body["simple_pairs"])
    return exact


def _product_structure(left, right, simple_pairs):
    """Exact shared selection boundary; no associator/braiding construction."""
    l_unit, r_unit = left["unit"], right["unit"]
    # Preserve the old simple labels, but never parse them to recover a pair.
    # Delimiters in an input (in particular nested products) need an injective
    # encoding; the reverse map below retains the exact original labels.
    nested = any("*" in a for spec in (left, right) for a in spec["labels"])
    pairs = {(a, b): CI.canonical_json([a, b]) if nested else a + "*" + b
             for a in left["labels"] for b in right["labels"]}
    components = {label: pair for pair, label in pairs.items()}
    if len(components) != len(pairs):
        _reject("product label encoding is not injective")
    labels = list(components)
    n1 = [row for row in left["N"] if row[3] > 0]
    n2 = [row for row in right["N"] if row[3] > 0]
    n = sorted(
        [[pairs[a1, a2], pairs[b1, b2], pairs[c1, c2], m1 * m2] for a1, b1, c1, m1 in n1 for a2, b2, c2, m2 in n2])
    unit = pairs[l_unit, r_unit]
    restricted = False
    if simple_pairs is not None:
        if (not isinstance(simple_pairs, (list, tuple)) or not simple_pairs or
                any(not isinstance(pair, (list, tuple)) or len(pair) != 2 or
                    any(type(a) is not str for a in pair) for pair in simple_pairs)):
            _reject("selected simples must be a nonempty list of label pairs")
        selected_pairs = {tuple(pair) for pair in simple_pairs}
        if len(selected_pairs) != len(simple_pairs) or not selected_pairs.issubset(pairs):
            _reject("selected simple pairs repeat or name an unknown factor label")
        selected = {pairs[pair] for pair in selected_pairs}
        if unit not in selected:
            _reject("selected simple pairs omit the unit")
        n = [row for row in n if row[0] in selected and row[1] in selected]
        if any(c not in selected for a, b, c, m in n):
            _reject("selected simple pairs are not tensor closed")
        if any(sum(m for a, b, c, m in n if a == x and c == unit) != 1
               for x in selected):
            _reject("selected simple pairs are not dual closed")
        restricted = len(selected) != len(labels)
        labels = [label for label in labels if label in selected]
    return labels, unit, n, components, restricted


def product_spec(left, right, *, simple_pairs=None, braided=True):
    """Materialize the complete product or selected full tensor subcategory.

    Only the selected category's complete F/R universe is constructed. This
    is not a clipped ambient verification; every child equation is still owed.
    """
    if type(braided) is not bool:
        _reject("Deligne product needs an explicit braided boolean")
    left = _factor_spec(left, "left", braided=braided)
    right = _factor_spec(right, "right", braided=braided)
    return _product_complete_specs(left, right, simple_pairs, braided=braided)


def _product_complete_specs(left, right, simple_pairs=None, *, braided=True):
    """Construct and check a whole output from already checked complete factors."""
    labels, unit, n, components, restricted = _product_structure(left, right, simple_pairs)
    matrix = any(factor["indexing"] != "scalar@v1" for factor in (left, right))
    multiplicities = {(a, b, c): m for a, b, c, m in n}
    right_multiplicities = {(a, b, c): m for a, b, c, m in right["N"]}
    fusion = {}
    for a, b, c, m in n:
        fusion.setdefault((a, b), []).append(c)

    def split(indices, channels):
        widths = [right_multiplicities[tuple(components[a][1] for a in channel)]
                  for channel in channels]
        return ([(i - 1) // width + 1 for i, width in zip(indices, widths)],
                [(i - 1) % width + 1 for i, width in zip(indices, widths)])

    def lookup(factor, kind, parts, indices):
        # Only unit *inputs* trivialize a factor coordinate; unit outputs do not.
        unit, scalar = factor["unit"], factor["indexing"] == "scalar@v1"
        if any(part == unit for part in parts[:3 if kind == "F" else 2]):
            if scalar:
                fixed = 1
            elif kind == "R":
                fixed = int(indices[0] == indices[1])
            else:
                a, b, c, d, e, f = parts
                alpha, beta, gamma, delta = indices
                fixed = int((e == b and f == d and beta == gamma) if a == unit else
                            (e == a and f == c and beta == delta) if b == unit else
                            (e == d and f == b and alpha == delta))
            return {"rat": [fixed, 1]}
        key = "|".join(parts + ([] if scalar else [str(i) for i in indices]))
        value = factor[kind].get(key)
        if value is None:
            _reject("Deligne factor coordinate is absent: " + key)
        return value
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
                            parts = [components[x] for x in (a, b, c, d, e, g)]
                            channels = ((a, b, e), (e, c, d), (b, c, g), (a, g, d))
                            for indices in (product(*(range(1, multiplicities[ch] + 1) for ch in channels))
                                            if matrix else [(1, 1, 1, 1)]):
                                li, ri = split(indices, channels) if matrix else (indices, indices)
                                key = "|".join((a, b, c, d, e, g) +
                                               (tuple(map(str, indices)) if matrix else ()))
                                f[key] = [lookup(left, "F", [p[0] for p in parts], li),
                                          lookup(right, "F", [p[1] for p in parts], ri)]
    r = {}
    for a in nonunit if braided else []:
        for b in nonunit:
            for c in fusion.get((a, b), []):
                parts = [components[x] for x in (a, b, c)]
                channels = ((a, b, c), (b, a, c))
                for indices in (product(*(range(1, multiplicities.get(ch, 0) + 1) for ch in channels))
                                if matrix else [(1, 1)]):
                    li, ri = split(indices, channels) if matrix else (indices, indices)
                    key = "|".join((a, b, c) + (tuple(map(str, indices)) if matrix else ()))
                    r[key] = [lookup(left, "R", [p[0] for p in parts], li),
                              lookup(right, "R", [p[1] for p in parts], ri)]
    try:
        values = iter(PRODUCTS.multiply(list(f.values()) + list(r.values())))
    except (OSError, RuntimeError, MemoryError, ValueError) as exc:
        raise DeligneProductUnavailable("Deligne coefficient arithmetic did not complete") from exc
    f = {key: next(values) for key in f}
    r = {key: next(values) for key in r}
    spec = {
        "schema": "spec@v3", "indexing": "multiplicity@v2" if matrix else "scalar@v1",
        "ring": "stacked(" + left["ring"] + "," + right["ring"] + ")",
        "cat": "stacked(" + left["cat"] + "," + right["cat"] + ")",
        "labels": labels, "unit": unit, "N": n, "F": f, "R": r,
        "unrecognised": [], "multiplicity_free": all(m <= 1 for a, b, c, m in n),
    }
    if restricted:
        for field in ("ring", "cat"):
            spec[field] = "tensor-closed(" + spec[field] + ")"
    try:
        if not matrix:
            (SPEC.validate_complete if braided else SPEC.validate_complete_fusion)(spec)
        else:
            CONTRACT.validate_complete_spec_v3(spec, braided=braided)
    except (TypeError, ValueError, jsonschema.ValidationError) as exc:
        raise DeligneProductRejected("Deligne product spec is not complete") from exc
    return spec


def _structural_checks(parameter, spec):
    return {
        "left_rank": len(parameter["body"]["left"]["spec"]["labels"]),
        "right_rank": len(parameter["body"]["right"]["spec"]["labels"]),
        "product_rank": len(spec["labels"]),
        "n_coordinate_count": len(spec["N"]),
        "f_nonunit_coordinate_count": len(spec["F"]),
        "r_nonunit_coordinate_count": len(spec["R"]),
        "all_coordinates_exact_rational": all(
            set(value) == {"rat"} for table in (spec["F"], spec["R"]) for value in table.values()),
        "complete_spec_validated": True,
    }


def _construction_document(parameter):
    body_p = parameter["body"]
    spec = _product_complete_specs(body_p["left"]["spec"], body_p["right"]["spec"],
                                   body_p.get("simple_pairs"))
    parameter_reference, _ = _reference(parameter, "parameter_id", PARAMETER_SCHEMA)
    stratum_reference, _ = _reference(stratum_document(tensor_closed="simple_pairs" in body_p), "stratum_id", STRATUM_SCHEMA)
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
    if "simple_pairs" in body_p:
        body["structural_checks"].update(
            ambient_product_rank=len(body_p["left"]["spec"]["labels"]) * len(body_p["right"]["spec"]["labels"]),
            output_scope="complete_full_tensor_subcategory_of_product",
            ambient_product_verified=False)
    return {"schema": CONSTRUCTION_SCHEMA, "construction_id": _content_id(_CONSTRUCTION_PREFIX, "CONSTRUCTION", body), "body": body}


def construct(parameter):
    exact = validate_parameter(parameter)
    return _construction_document(exact)


def parameter_reference(parameter):
    return _reference(validate_parameter(parameter), "parameter_id", PARAMETER_SCHEMA)


def stratum_reference(*, tensor_closed=False):
    return _reference(stratum_document(tensor_closed=tensor_closed), "stratum_id", STRATUM_SCHEMA)


def ruleset_reference():
    return _reference(ruleset_document(), "ruleset_id", RULESET_SCHEMA)
