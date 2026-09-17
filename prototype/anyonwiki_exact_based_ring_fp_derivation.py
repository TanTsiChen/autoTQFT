#!/usr/bin/env python3
"""Exact source-derived based-ring/FP projection for AnyonWiki S aliases.

This artifact is validation-derived from the exact page fusion table and
``multtab.csv``.  It interprets an explicitly defined ``D_i``/``d_i`` alias;
it is not an external-source truth claim and is never a blind-product input.
An independent parser must reconstruct the same artifact from the same raw
inputs rather than importing this implementation.
"""

from __future__ import annotations

import functools
import hashlib
import json
from pathlib import Path
from typing import Any

import jsonschema
import sympy

import anyonwiki_based_ring_scientific_inventory as SOURCE_N
import anyonwiki_fp_dimensions as FP
from autotqft.evidence import exact_json as CI
import external_record_native_claim_profile as NATIVE


HERE = Path(__file__).resolve().parent
SCHEMA_PATH = (
    HERE / "schemas" /
    "anyonwiki_exact_based_ring_fp_derivation_v1_candidate.schema.json"
)
SCHEMA = "anyonwiki-exact-based-ring-fp-derivation@v1-candidate"
DERIVATION_PREFIX = "anyonwiki-exact-based-ring-fp-derivation-sha256:"
AUTHORITY = (
    "validation_derived_exact_N_and_FP_interpretation_only_no_source_truth_"
    "no_reproduction_no_mapping_no_error_no_disposition_no_release"
)
_FALSE_BOUNDARIES = {
    "source_value_truth_authority": False,
    "source_correctness_authority": False,
    "blind_product_reproduction_authority": False,
    "category_mapping_authority": False,
    "external_error_authority": False,
    "record_disposition_authority": False,
    "admission_authority": False,
    "release_authority": False,
    "writer_authority": False,
    "product_authority": False,
    "union_authority": False,
}


class AnyonWikiExactFPDerivationRejected(ValueError):
    """The exact derivation or its source/input binding is malformed."""


class AnyonWikiExactFPDerivationOperationalUnavailable(RuntimeError):
    """Required schema or source bytes are unavailable; no verdict follows."""


def _reject(message: str) -> None:
    raise AnyonWikiExactFPDerivationRejected(message)


def _is_int(value: Any) -> bool:
    return type(value) is int


@functools.lru_cache(maxsize=1)
def _schema() -> dict[str, Any]:
    try:
        value = json.loads(SCHEMA_PATH.read_bytes())
        jsonschema.Draft202012Validator.check_schema(value)
    except OSError as exc:
        raise AnyonWikiExactFPDerivationOperationalUnavailable(
            "exact based-ring/FP schema is unavailable") from exc
    except (UnicodeDecodeError, json.JSONDecodeError,
            jsonschema.SchemaError) as exc:
        raise AnyonWikiExactFPDerivationRejected(
            "exact based-ring/FP schema is malformed") from exc
    return value


def _validate_reference(reference: dict[str, Any]) -> None:
    try:
        NATIVE._validate_artifact_reference(reference)
    except NATIVE.NativeClaimProfileRejected as exc:
        raise AnyonWikiExactFPDerivationRejected(
            "exact based-ring/FP input reference is malformed") from exc


def derivation_id(body: dict[str, Any]) -> str:
    return DERIVATION_PREFIX + hashlib.sha256(
        b"autoTQFT\0anyonwiki-exact-based-ring-fp-derivation@v1\0" +
        CI.canonical_bytes(body)).hexdigest()


def _fusion_tensor(body: dict[str, Any]) -> dict[str, Any]:
    return {
        "rank": body["rank"],
        "labels": body["labels"],
        "unit_label": body["unit_label"],
        "coefficients": body["fusion_coefficients"],
        "zero_coefficients_implicit": body["zero_coefficients_implicit"],
    }


def validate(document: dict[str, Any]) -> dict[str, Any]:
    try:
        jsonschema.Draft202012Validator(_schema()).validate(document)
    except jsonschema.ValidationError as exc:
        _reject("exact based-ring/FP derivation violates schema: " + exc.message)
    body = document["body"]
    if document["derivation_id"] != derivation_id(body):
        _reject("exact based-ring/FP derivation ID is stale")
    if body["authority"] != AUTHORITY or body["authority_boundaries"] != (
            _FALSE_BOUNDARIES):
        _reject("exact based-ring/FP derivation changed its authority ceiling")
    for reference in body["bindings"].values():
        _validate_reference(reference)
    page_reference = body["bindings"]["page_source_artifact"]
    multtab_reference = body["bindings"]["multtab_source_artifact"]
    if (
        (page_reference["artifact_schema"], page_reference["media_type"]) !=
            ("anyonwiki-based-ring-page-occurrence@v1-candidate",
             "text/plain") or
        (multtab_reference["artifact_schema"],
         multtab_reference["media_type"]) !=
            ("anyonwiki-multtab-source-occurrence@v1-candidate",
             "text/csv") or
        page_reference["artifact_id"] == multtab_reference["artifact_id"]
    ):
        _reject("exact based-ring/FP source artifact roles are stale")
    ring = body["ring_source_key"]
    rank = body["rank"]
    labels = [str(index) for index in range(1, rank + 1)]
    if (
        body["source_record_id"] != "anyonwiki:based-ring:" + ring or
        int(ring.split("_")[1]) != rank or body["labels"] != labels or
        body["unit_label"] != "1"
    ):
        _reject("exact based-ring/FP subject identity is stale")
    expected_keys = []
    for row in body["fusion_coefficients"]:
        if (
            not isinstance(row, list) or len(row) != 4 or
            row[:3] != [str(int(value)) for value in row[:3]] or
            any(value not in labels for value in row[:3]) or
            not _is_int(row[3]) or row[3] < 1
        ):
            _reject("exact fusion coefficient is malformed")
        expected_keys.append(tuple(int(value) for value in row[:3]))
    if expected_keys != sorted(set(expected_keys)):
        _reject("exact fusion coefficients are repeated or not canonical")

    rows = body["fp_dimensions"]
    if [row["object_ordinal"] for row in rows] != list(
            range(1, rank + 1)) or [row["basis_label"] for row in rows] != labels:
        _reject("exact FP dimension rows are incomplete or reordered")
    try:
        dimensions, _polynomials = FP.derive_exact_dimensions(_fusion_tensor(body))
        expected_values = [FP._real_root_identity(dimensions[label]) for label in labels]
        total = FP._real_root_identity(
            sum((value ** 2 for value in dimensions.values()), sympy.Integer(0)))
    except (FP.AnyonWikiFPDimensionRejected, ValueError) as exc:
        raise AnyonWikiExactFPDerivationRejected(
            "exact N and the supplied FP dimensions fail exact verification") from exc
    # Primitive irreducible polynomials with positive leading coefficient and
    # the exact root index uniquely represent these real algebraic values.
    # Full canonical-byte equality also rejects bool/float integer aliases;
    # no decoding of the untrusted roots or second equality solver is needed.
    if CI.canonical_bytes([row["exact_value"] for row in rows]) != CI.canonical_bytes(expected_values):
        _reject("exact FP dimension differs from complete N")
    if CI.canonical_bytes(body["total_fp_dimension_squared"]) != CI.canonical_bytes(total):
        _reject("total exact FP dimension differs from complete N")
    return document


def _artifact_bytes(
        reference: dict[str, Any], artifacts: dict[str, bytes]) -> bytes:
    try:
        raw = artifacts[reference["artifact_id"]]
    except KeyError as exc:
        raise AnyonWikiExactFPDerivationOperationalUnavailable(
            "exact based-ring/FP source artifact is unavailable") from exc
    if not isinstance(raw, bytes):
        _reject("exact based-ring/FP source artifact is not bytes")
    expected = NATIVE.artifact_reference(
        reference["artifact_schema"], raw,
        media_type=reference["media_type"])
    if expected != reference:
        _reject("exact based-ring/FP source artifact reference is stale")
    return raw


def validate_with_artifacts(
        document: dict[str, Any], artifacts: dict[str, bytes]) -> dict[str, Any]:
    """Replay the page/CSV projection from its exact content closure."""
    validate(document)
    if not isinstance(artifacts, dict):
        _reject("exact based-ring/FP artifact closure is not a mapping")
    bindings = document["body"]["bindings"]
    expected_ids = {
        bindings["page_source_artifact"]["artifact_id"],
        bindings["multtab_source_artifact"]["artifact_id"],
    }
    if set(artifacts) != expected_ids:
        _reject("exact based-ring/FP source artifact closure is not exact")
    page_raw = _artifact_bytes(bindings["page_source_artifact"], artifacts)
    multtab_raw = _artifact_bytes(
        bindings["multtab_source_artifact"], artifacts)
    ring = document["body"]["ring_source_key"]
    try:
        page = SOURCE_N.fusion_tensor_from_page(page_raw, ring)
        multtab = SOURCE_N.fusion_tensor_from_multtab(multtab_raw, ring)
    except SOURCE_N.AnyonWikiBasedRingInventoryRejected as exc:
        raise AnyonWikiExactFPDerivationRejected(
            "exact based-ring/FP source replay failed") from exc
    if page != multtab or multtab != _fusion_tensor(document["body"]):
        _reject("exact based-ring/FP source replay differs from the projection")
    return document


def build(
    *, ring: str, page_raw: bytes, multtab_raw: bytes,
    page_source_artifact: dict[str, Any],
    multtab_source_artifact: dict[str, Any],
) -> dict[str, Any]:
    """Build the primary exact projection; independent code must remint it."""
    expected_page_reference = NATIVE.artifact_reference(
        "anyonwiki-based-ring-page-occurrence@v1-candidate",
        page_raw, media_type="text/plain")
    expected_multtab_reference = NATIVE.artifact_reference(
        "anyonwiki-multtab-source-occurrence@v1-candidate",
        multtab_raw, media_type="text/csv")
    if page_source_artifact != expected_page_reference:
        _reject("page source reference does not bind the exact page bytes")
    if multtab_source_artifact != expected_multtab_reference:
        _reject("multtab source reference does not bind the exact CSV bytes")
    try:
        page = SOURCE_N.fusion_tensor_from_page(page_raw, ring)
        multtab = SOURCE_N.fusion_tensor_from_multtab(multtab_raw, ring)
    except SOURCE_N.AnyonWikiBasedRingInventoryRejected as exc:
        raise AnyonWikiExactFPDerivationRejected(
            "exact source N reconstruction failed") from exc
    if page != multtab:
        _reject("page fusion table and multtab.csv differ exactly")
    try:
        dimensions, _characteristic = FP.derive_exact_dimensions(multtab)
    except FP.AnyonWikiFPDimensionRejected as exc:
        raise AnyonWikiExactFPDerivationRejected(
            "exact FP derivation from complete N failed") from exc
    labels = multtab["labels"]
    total = sum(
        (dimensions[label] ** 2 for label in labels), sympy.Integer(0))
    body = {
        "authority": AUTHORITY,
        "source_id": "anyonwiki",
        "source_record_id": "anyonwiki:based-ring:" + ring,
        "ring_source_key": ring,
        "rank": multtab["rank"],
        "bindings": {
            "page_source_artifact": page_source_artifact,
            "multtab_source_artifact": multtab_source_artifact,
        },
        "labels": labels,
        "unit_label": multtab["unit_label"],
        "fusion_coefficients": multtab["coefficients"],
        "zero_coefficients_implicit": True,
        "page_fusion_tensor_equals_multtab": True,
        "based_ring_axioms_proved": True,
        "fp_dimensions": [{
            "object_ordinal": index,
            "basis_label": label,
            "exact_value": FP._real_root_identity(dimensions[label]),
        } for index, label in enumerate(labels, 1)],
        "total_fp_dimension_squared": FP._real_root_identity(total),
        "derivation_state": "EXACT_FROM_COMPLETE_N",
        "authority_boundaries": dict(_FALSE_BOUNDARIES),
    }
    document = {
        "schema": SCHEMA,
        "derivation_id": derivation_id(body),
        "body": body,
    }
    # Construction already checked both exact source bindings, both complete
    # N projections, every based-ring axiom and the derived FP values. Later
    # artifact ingestion/read is a fresh check; do not replay this operation.
    return document


def artifact(document: dict[str, Any]) -> tuple[dict[str, Any], bytes]:
    validate(document)
    raw = CI.canonical_bytes(document)
    return NATIVE.artifact_reference(SCHEMA, raw), raw
