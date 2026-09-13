"""Complete exact ``spec@v3`` contract for the live scalar braided lane."""

from __future__ import annotations

import functools
import math
from pathlib import Path

import jsonschema

from autotqft.evidence import exact_json as CI
from autotqft.evidence import reference as REFERENCE


SCHEMA = "spec@v3"
_PROTOTYPE = Path(__file__).resolve().parents[2]
_SCHEMA_PATH = _PROTOTYPE / "schemas" / "spec_v3.schema.json"


class CompleteScalarSpecRejected(ValueError):
    """The document is not one complete canonical scalar N/F/R presentation."""


@functools.lru_cache(maxsize=1)
def _validator():
    schema = CI.loads_exact_json(_SCHEMA_PATH.read_text(encoding="utf-8"))
    return jsonschema.Draft202012Validator(schema)


@functools.lru_cache(maxsize=128)
def _irreducible(coefficients):
    from sympy import Poly, symbols
    variable = symbols("x")
    return bool(Poly(
        list(reversed(coefficients)), variable,
        domain="ZZ").is_irreducible)


def _validate_exact_value(value, coordinate):
    if "rat" in value:
        numerator, denominator = value["rat"]
        if (
                denominator <= 0 or
                math.gcd(abs(numerator), denominator) != 1):
            raise CompleteScalarSpecRejected(
                coordinate + " is not a reduced exact rational")
        return
    coefficients = value["coeffs"]
    if (
            coefficients[-1] <= 0 or
            functools.reduce(
                math.gcd, (abs(item) for item in coefficients), 0) != 1 or
            value["root_index"] > len(coefficients) - 1 or
            not _irreducible(tuple(coefficients))):
        raise CompleteScalarSpecRejected(
            coordinate + " is not a canonical indexed algebraic root")


def _coordinate_universe(document):
    labels = document["labels"]
    unit = document["unit"]
    # Join the four nonzero fusion supports, rather than enumerate labels^6.
    # This is the same coordinate universe even for a nonassociative proposal;
    # neither associativity nor pointedness is assumed here.
    fusion = {}
    for a, b, c, value in document["N"]:
        if value > 0:
            fusion.setdefault((a, b), set()).add(c)
    nonunit = [label for label in labels if label != unit]
    f_keys = {
        "|".join((a, b, c, d, e, f))
        for a in nonunit for b in nonunit for c in nonunit
        for e in fusion.get((a, b), ()) for f in fusion.get((b, c), ())
        for d in fusion.get((e, c), set()) & fusion.get((a, f), set())
    }
    r_keys = {
        "|".join((a, b, c))
        for a in nonunit for b in nonunit for c in fusion.get((a, b), ())
    }
    return f_keys, r_keys


def _validate_common(document):
    try:
        CI.canonical_bytes(document)
        _validator().validate(document)
    except (TypeError, ValueError, jsonschema.ValidationError) as exc:
        raise CompleteScalarSpecRejected(
            "complete scalar presentation fails spec@v3") from exc
    if (
            document["schema"] != SCHEMA or
            document["indexing"] != "scalar@v1" or
            document["multiplicity_free"] is not True or
            document["unrecognised"] != []):
        raise CompleteScalarSpecRejected(
            "presentation is not resolved multiplicity-free scalar data")
    labels = document["labels"]
    if len(set(labels)) != len(labels) or document["unit"] not in labels:
        raise CompleteScalarSpecRejected("basis labels or unit are invalid")
    seen = set()
    for a, b, c, value in document["N"]:
        key = (a, b, c)
        if key in seen or any(label not in labels for label in key) or value > 1:
            raise CompleteScalarSpecRejected(
                "fusion tensor is not aggregated multiplicity-free data")
        seen.add(key)
    for name in ("F", "R"):
        for coordinate, value in document[name].items():
            _validate_exact_value(value, name + "[" + coordinate + "]")
    return _coordinate_universe(document)


def validate_complete(document):
    """Validate one complete exact scalar braided ``N/F/R`` presentation."""
    expected_f, expected_r = _validate_common(document)
    if set(document["F"]) != expected_f or set(document["R"]) != expected_r:
        raise CompleteScalarSpecRejected(
            "presentation does not materialize its complete scalar F/R universe")
    return document


def validate_complete_fusion(document):
    """Validate one complete exact scalar fusion ``N/F`` presentation."""
    expected_f, _expected_r = _validate_common(document)
    if set(document["F"]) != expected_f or document["R"] != {}:
        raise CompleteScalarSpecRejected(
            "presentation does not materialize its complete scalar F universe")
    return document


def check_finite_abelian_fusion_labels(spec_raw, subject, data):
    """Check only complete N against an all-label abelian group coordinate map.

    The returned development check binds both exact inputs. It is not a category
    validity, F/R, construction-parameter or physical symmetry certificate.
    No coefficient algebra or category verifier runs here. Sparse accounting
    checks every product and excludes every additional nonzero coefficient.
    """
    try:
        REFERENCE.validate(subject)
        profile = subject["artifact_schema"]
        if (profile not in {SCHEMA, "complete-exact-nfr-presentation@v1"} or
                REFERENCE.build(subject["artifact_id"], profile, spec_raw) != subject):
            raise ValueError("group map has the wrong presentation subject")
        spec = CI.loads_canonical_document(spec_raw)
        labels, unit, rows = spec["labels"], spec["unit"], spec["N"]
        if (spec["schema"] != SCHEMA or spec["indexing"] != "scalar@v1" or
                type(labels) is not list or not labels or
                any(type(a) is not str or not a for a in labels) or
                len(set(labels)) != len(labels) or unit not in labels or
                type(data) is not dict or set(data) != {"cyclic_orders", "label_coordinates"}):
            raise ValueError("group map needs exact scalar labels and explicit group coordinates")
        orders, coordinates = data["cyclic_orders"], data["label_coordinates"]
        if (type(orders) is not list or not orders or
                any(type(n) is not int or n < 1 for n in orders) or
                math.prod(orders) != len(labels) or type(coordinates) is not dict or
                set(coordinates) != set(labels)):
            raise ValueError("group order or label domain differs")
        for coordinate in coordinates.values():
            if (type(coordinate) is not list or len(coordinate) != len(orders) or
                    any(type(x) is not int or not 0 <= x < n
                        for x, n in zip(coordinate, orders))):
                raise ValueError("group coordinate is outside its exact finite range")
        if (len({tuple(x) for x in coordinates.values()}) != len(labels) or
                coordinates[unit] != [0] * len(orders)):
            raise ValueError("group map is not a unit-preserving bijection")
        if type(rows) is not list or len(rows) != len(labels) ** 2:
            raise ValueError("N does not have exactly one nonzero row per product")
        pairs = set()
        for row in rows:
            if type(row) is not list or len(row) != 4:
                raise ValueError("malformed N row")
            a, b, c, n = row
            if (any(x not in coordinates for x in (a, b, c)) or
                    type(n) is not int or n != 1 or (a, b) in pairs or
                    coordinates[c] != [(x + y) % modulus for x, y, modulus in
                                       zip(coordinates[a], coordinates[b], orders)]):
                raise ValueError("N differs from the supplied group law")
            pairs.add((a, b))
        return {"predicate": "complete_N_equals_coordinate_group_law",
                "status": "passed", "subject": REFERENCE.copy_exact(subject),
                "data": REFERENCE.copy_exact(data), "checked_products": len(pairs),
                "scope": "All fusion labels and coefficients only; no F/R, action or physical claim."}
    except (AttributeError, KeyError, TypeError, ValueError) as exc:
        raise CompleteScalarSpecRejected("finite abelian fusion-label check failed: " + str(exc)) from exc
