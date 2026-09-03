"""Complete exact ``spec@v3`` contract for the live scalar braided lane."""

from __future__ import annotations

import functools
import math
from pathlib import Path

import jsonschema

from autotqft.evidence import exact_json as CI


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
    multiplicities = {
        (a, b, c): value for a, b, c, value in document["N"]
    }

    def admitted(a, b, c):
        return multiplicities.get((a, b, c), 0) > 0

    nonunit = [label for label in labels if label != unit]
    f_keys = {
        "|".join((a, b, c, d, e, f))
        for a in nonunit for b in nonunit for c in nonunit
        for d in labels for e in labels for f in labels
        if admitted(a, b, e) and admitted(e, c, d) and
        admitted(b, c, f) and admitted(a, f, d)
    }
    r_keys = {
        "|".join((a, b, c))
        for a in nonunit for b in nonunit for c in labels
        if admitted(a, b, c)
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
