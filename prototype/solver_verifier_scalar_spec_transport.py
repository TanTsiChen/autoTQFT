"""Lossless shared transport from exact scalar ``spec@v3`` to logical N/F/R.

This module performs representation transport only.  It mints no validity,
equivalence, identity, assurance, admission, or lifecycle proposition.  The
existing Atlas primary-artifact decoders remain the owners of all logical
coordinate semantics.
"""

from __future__ import annotations

import atlas_f_primary_artifact as F_ARTIFACT
import atlas_n_primary_artifact as N_ARTIFACT
import atlas_r_primary_artifact as R_ARTIFACT
import canonical_identity as CI
import db_schema as DBS
import jsonschema


class ScalarSpecTransportRejected(ValueError):
    """The source is not one complete exact scalar presentation."""


def _reject(message):
    raise ScalarSpecTransportRejected(message)


def _copy_exact(value):
    try:
        return CI.loads_exact_json(CI.canonical_bytes(value).decode("utf-8"))
    except (TypeError, UnicodeError, ValueError) as exc:
        raise ScalarSpecTransportRejected(
            "scalar transport input is not exact JSON") from exc


def _dual_labels(spec):
    coefficients = {
        tuple(row[:3]): row[3] for row in spec["N"] if row[3] > 0}
    duals = []
    unit = spec["unit"]
    for left in spec["labels"]:
        candidates = [
            right for right in spec["labels"]
            if coefficients.get((left, right, unit), 0) == 1 and
            coefficients.get((right, left, unit), 0) == 1]
        if len(candidates) != 1:
            _reject("scalar logical N transport lacks one unique simple dual")
        duals.append(candidates[0])
    return duals


def _n_blob(spec):
    positions = {label: index for index, label in enumerate(spec["labels"])}
    rows = [
        {"a": a, "b": b, "c": c, "n": value}
        for a, b, c, value in spec["N"] if value > 0]
    rows.sort(key=lambda row: (
        positions[row["a"]], positions[row["b"]], positions[row["c"]]))
    return {
        "schema": N_ARTIFACT.BLOB_SCHEMA,
        "encoding_profile": N_ARTIFACT.SPARSE_ENCODING,
        "basis_labels": list(spec["labels"]),
        "unit_label": spec["unit"],
        "dual_labels": _dual_labels(spec),
        "coordinate_order": N_ARTIFACT.COORDINATE_ORDER,
        "fusion_convention": N_ARTIFACT.FUSION_CONVENTION,
        "value_language": N_ARTIFACT.VALUE_LANGUAGE,
        "omitted_coordinate_semantics":
            N_ARTIFACT.SPARSE_OMISSION_SEMANTICS,
        "fusion_coefficients": rows,
    }


def complete_scalar_logical_coordinates(spec):
    """Return lossless blob and logical identities for complete scalar N/F/R."""
    exact = _copy_exact(spec)
    try:
        DBS.validate_spec_v3(exact)
    except (TypeError, ValueError, jsonschema.ValidationError) as exc:
        raise ScalarSpecTransportRejected(
            "scalar logical transport source is not exact spec@v3") from exc
    if (
            exact["indexing"] != "scalar@v1" or
            exact["multiplicity_free"] is not True or
            exact["unrecognised"] != []):
        _reject("logical transport requires exact multiplicity-free scalar data")
    n_blob = _n_blob(exact)
    try:
        logical_n = N_ARTIFACT.decode_n_blob(
            CI.canonical_bytes(n_blob))["logical_presentation"]
        f_blob = F_ARTIFACT.blob_document_from_spec_v3(exact, logical_n)
        logical_f = F_ARTIFACT.decode_f_blob(
            CI.canonical_bytes(f_blob))["logical_presentation"]
        r_blob = R_ARTIFACT.blob_document_from_spec_v3(exact, logical_f)
        logical_r = R_ARTIFACT.decode_r_blob(
            CI.canonical_bytes(r_blob))["logical_presentation"]
        N_ARTIFACT.validate_logical_presentation_identity(logical_n)
        F_ARTIFACT.validate_logical_presentation_identity(logical_f)
        R_ARTIFACT.validate_logical_presentation_identity(logical_r)
    except (KeyError, TypeError, ValueError, jsonschema.ValidationError) as exc:
        raise ScalarSpecTransportRejected(
            "complete scalar logical N/F/R transport failed") from exc
    if (
            logical_f["payload"]["n_logical_presentation"] != logical_n or
            logical_r["payload"]["f_logical_presentation"] != logical_f):
        _reject("scalar logical N/F/R parent lineage changed")
    return {
        "spec": exact,
        "n_blob": n_blob,
        "f_blob": f_blob,
        "r_blob": r_blob,
        "logical_n": logical_n,
        "logical_f": logical_f,
        "logical_r": logical_r,
    }
