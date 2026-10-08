"""Complete exact ``spec@v3`` contract for the live scalar braided lane."""

from __future__ import annotations

import math
from copy import deepcopy

import jsonschema

from autotqft.evidence import exact_json as CI
from autotqft.evidence import reference as REFERENCE
from autotqft.evidence import category_contract as CONTRACT


SCHEMA = "spec@v3"


class CompleteScalarSpecRejected(ValueError):
    """The document is not one complete canonical scalar N/F/R presentation."""


def _validate_common(document, *, braided):
    try:
        CONTRACT.validate_complete_spec_v3(document, braided=braided)
    except (TypeError, ValueError, jsonschema.ValidationError) as exc:
        raise CompleteScalarSpecRejected(
            "complete scalar presentation fails spec@v3") from exc
    if (
            document["schema"] != SCHEMA or
            document["indexing"] != "scalar@v1" or
            document.get("multiplicity_free", True) is not True or
            document.get("unrecognised", []) != []):
        raise CompleteScalarSpecRejected(
            "presentation is not resolved multiplicity-free scalar data")


def validate_complete(document):
    """Validate one complete exact scalar braided ``N/F/R`` presentation."""
    _validate_common(document, braided=True)
    return document


def validate_complete_fusion(document):
    """Validate one complete exact scalar fusion ``N/F`` presentation."""
    _validate_common(document, braided=False)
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
        spec = CI.loads_source_json(spec_raw, "complete fusion input")
        return dict(finite_abelian_fusion_labels(spec, data), subject=deepcopy(subject))
    except (AttributeError, KeyError, TypeError, ValueError) as exc:
        raise CompleteScalarSpecRejected("finite abelian fusion-label check failed: " + str(exc)) from exc


def finite_abelian_fusion_labels(spec, data):
    """Check the stated group law against all N, without an evidence envelope.

    A consumer binds this mathematical result to its already reopened subject.
    Serializing an equivalent view is not a substitute for original proof bytes.
    """
    try:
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
        fusion = CONTRACT.fusion_coefficients(labels, rows)
        if len(fusion) != len(labels) ** 2:
            raise ValueError("N does not have exactly one nonzero row per product")
        pairs = set()
        for (a, b, c), n in fusion.items():
            if (n != 1 or (a, b) in pairs or
                    coordinates[c] != [(x + y) % modulus for x, y, modulus in
                                       zip(coordinates[a], coordinates[b], orders)]):
                raise ValueError("N differs from the supplied group law")
            pairs.add((a, b))
        return {"predicate": "complete_N_equals_coordinate_group_law",
                "status": "passed",
                "data": deepcopy(data), "checked_products": len(pairs),
                "scope": "All fusion labels and coefficients only; no F/R, action or physical claim."}
    except (AttributeError, KeyError, TypeError, ValueError) as exc:
        raise CompleteScalarSpecRejected("finite abelian fusion-label check failed: " + str(exc)) from exc
