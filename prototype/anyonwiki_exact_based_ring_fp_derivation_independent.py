#!/usr/bin/env python3
"""Independent Julia/Nemo remint of one exact AnyonWiki N/FP artifact."""

from __future__ import annotations

import hashlib
import os
from pathlib import Path
import re
import subprocess
from typing import Any

from autotqft.evidence import exact_json as CI
import external_record_native_claim_profile as NATIVE


HERE = Path(__file__).resolve().parent
REPOSITORY_ROOT = HERE.parent
JULIA_KERNEL = (
    HERE / "jl" /
    "anyonwiki_exact_based_ring_fp_derivation_independent.jl")
REQUEST_SCHEMA = (
    "anyonwiki-exact-based-ring-fp-independent-request@v1-candidate")
RESULT_SCHEMA = (
    "anyonwiki-exact-based-ring-fp-independent-result@v1-candidate")
SCHEMA = "anyonwiki-exact-based-ring-fp-derivation@v1-candidate"
DERIVATION_PREFIX = "anyonwiki-exact-based-ring-fp-derivation-sha256:"
AUTHORITY = (
    "validation_derived_exact_N_and_FP_interpretation_only_no_source_truth_"
    "no_reproduction_no_mapping_no_error_no_disposition_no_release")
_RING = re.compile(r"^FR_([1-9][0-9]*)_[0-9]+_[0-9]+_[0-9]+$")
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
_RESULT_BOUNDARIES = {
    "source_truth_authority": False,
    "blind_product_reproduction_authority": False,
    "record_disposition_authority": False,
    "release_authority": False,
    "writer_authority": False,
    "product_authority": False,
    "union_authority": False,
}


class AnyonWikiExactFPIndependentRejected(ValueError):
    """The independent N/FP input or exact result is malformed."""


class AnyonWikiExactFPIndependentOperationalUnavailable(RuntimeError):
    """The independent Julia/Nemo derivation could not run."""


def _reject(message: str) -> None:
    raise AnyonWikiExactFPIndependentRejected(message)


def _reference(schema: str, raw: bytes, media_type: str) -> dict:
    try:
        return NATIVE.artifact_reference(
            schema, raw, media_type=media_type)
    except NATIVE.NativeClaimProfileRejected as exc:
        raise AnyonWikiExactFPIndependentRejected(
            "independent N/FP artifact reference is malformed") from exc


def _source_text(raw: Any, label: str) -> str:
    if not isinstance(raw, bytes):
        _reject(label + " is not bytes")
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise AnyonWikiExactFPIndependentRejected(
            label + " is not UTF-8") from exc
    if text.encode("utf-8") != raw:
        _reject(label + " is not one exact UTF-8 representation")
    return text


def _validate_source_reference(
        reference: Any, schema: str, raw: bytes, media_type: str) -> None:
    if reference != _reference(schema, raw, media_type):
        _reject("independent N/FP source reference differs from exact bytes")


def _run(request: dict, *, julia_bin: str | None,
         julia_project: str | None, request_transport=None) -> dict:
    if request_transport is None:
        executable = (
            os.environ.get("JULIA_BIN", "")
            if julia_bin is None else julia_bin)
        project = (
            os.environ.get("JULIA_VERIFY_PROJECT", "")
            if julia_project is None else julia_project)
        executable = executable.strip() if isinstance(executable, str) else ""
        project = project.strip() if isinstance(project, str) else ""
        if not executable or not project:
            raise AnyonWikiExactFPIndependentOperationalUnavailable(
                "independent N/FP Julia/Nemo runtime is unavailable")
        try:
            completed = subprocess.run(
                [executable, "--startup-file=no", "--history-file=no",
                 "--project=" + project, str(JULIA_KERNEL)],
                input=CI.canonical_json(request), text=True,
                stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                cwd=REPOSITORY_ROOT, check=False)
        except OSError as exc:
            raise AnyonWikiExactFPIndependentOperationalUnavailable(
                "independent N/FP Julia/Nemo runtime could not start") from exc
        if completed.returncode != 0:
            raise AnyonWikiExactFPIndependentOperationalUnavailable(
                "independent N/FP Julia/Nemo runtime did not complete")
        raw_result = completed.stdout
    else:
        try:
            raw_result = request_transport(request)
        except AnyonWikiExactFPIndependentOperationalUnavailable:
            raise
        except RuntimeError as exc:
            raise AnyonWikiExactFPIndependentOperationalUnavailable(
                "independent N/FP live transport did not complete") from exc
        if not isinstance(raw_result, str):
            raise AnyonWikiExactFPIndependentOperationalUnavailable(
                "independent N/FP live transport emitted non-text output")
    try:
        result = CI.loads_exact_json(raw_result)
    except (TypeError, ValueError) as exc:
        raise AnyonWikiExactFPIndependentOperationalUnavailable(
            "independent N/FP Julia/Nemo result is not exact JSON") from exc
    if not isinstance(result, dict) or result.get("schema") != RESULT_SCHEMA:
        _reject("independent N/FP result has the wrong schema")
    if result.get("status") == "REJECTED":
        if set(result) != {"schema", "status", "message"} or not isinstance(
                result["message"], str):
            _reject("independent N/FP rejection envelope is malformed")
        _reject("independent N/FP kernel rejected its source input")
    required = {"schema", "status", "results", *_RESULT_BOUNDARIES}
    if (
        set(result) != required or result["status"] != "PASS" or
        any(result[key] is not value
            for key, value in _RESULT_BOUNDARIES.items()) or
        not isinstance(result["results"], list)
    ):
        _reject("independent N/FP result changed its complete boundary")
    return result


def _validate_projection(result: Any, ring: str, rank: int) -> None:
    fields = {
        "ring_source_key", "rank", "labels", "unit_label",
        "fusion_coefficients", "zero_coefficients_implicit",
        "page_fusion_tensor_equals_multtab", "based_ring_axioms_proved",
        "fp_dimensions", "total_fp_dimension_squared", "derivation_state",
    }
    labels = [str(index) for index in range(1, rank + 1)]
    if (
        not isinstance(result, dict) or set(result) != fields or
        result["ring_source_key"] != ring or type(result["rank"]) is not int or
        result["rank"] != rank or result["labels"] != labels or
        result["unit_label"] != "1" or
        result["zero_coefficients_implicit"] is not True or
        result["page_fusion_tensor_equals_multtab"] is not True or
        result["based_ring_axioms_proved"] is not True or
        result["derivation_state"] != "EXACT_FROM_COMPLETE_N"
    ):
        _reject("independent N/FP mathematical projection is malformed")
    coefficients = result["fusion_coefficients"]
    if not isinstance(coefficients, list) or not coefficients:
        _reject("independent N/FP fusion tensor is malformed")
    keys = []
    for row in coefficients:
        if (
            not isinstance(row, list) or len(row) != 4 or
            any(not isinstance(value, str) or value not in labels
                for value in row[:3]) or
            type(row[3]) is not int or row[3] < 1
        ):
            _reject("independent N/FP fusion tensor is malformed")
        keys.append(tuple(int(value) for value in row[:3]))
    if keys != sorted(set(keys)):
        _reject("independent N/FP fusion tensor is not canonical and unique")
    rows = result["fp_dimensions"]
    if (
        not isinstance(rows, list) or
        [row.get("object_ordinal") for row in rows] != list(
            range(1, rank + 1)) or
        [row.get("basis_label") for row in rows] != labels
    ):
        _reject("independent N/FP dimension rows are incomplete")
    for row in rows:
        if set(row) != {"object_ordinal", "basis_label", "exact_value"}:
            _reject("independent N/FP dimension row has unknown fields")
        _validate_real_root(row["exact_value"])
    _validate_real_root(result["total_fp_dimension_squared"])


def _validate_real_root(value: Any) -> None:
    if not isinstance(value, dict) or set(value) != {
            "minimal_polynomial_coefficients", "root_index", "root_order"}:
        _reject("independent FP root identity has the wrong field set")
    coefficients = value["minimal_polynomial_coefficients"]
    if (
        not isinstance(coefficients, list) or len(coefficients) < 2 or
        not all(type(entry) is int for entry in coefficients) or
        coefficients[0] <= 0 or type(value["root_index"]) is not int or
        not 1 <= value["root_index"] < len(coefficients) or
        value["root_order"] != "ascending_real_roots_exact@v1"
    ):
        _reject("independent FP root identity is malformed")


def derivation_id(body: dict) -> str:
    return DERIVATION_PREFIX + hashlib.sha256(
        b"autoTQFT\0anyonwiki-exact-based-ring-fp-derivation@v1\0" +
        CI.canonical_bytes(body)).hexdigest()


def validate(document: Any) -> dict:
    try:
        exact = CI.loads_exact_json(CI.canonical_json(document))
    except (TypeError, ValueError) as exc:
        raise AnyonWikiExactFPIndependentRejected(
            "independent N/FP artifact is not exact JSON") from exc
    if (
        not isinstance(exact, dict) or
        set(exact) != {"schema", "derivation_id", "body"} or
        exact["schema"] != SCHEMA or not isinstance(exact["body"], dict)
    ):
        _reject("independent N/FP artifact has the wrong envelope")
    body = exact["body"]
    projection_fields = {
        "ring_source_key", "rank", "labels", "unit_label",
        "fusion_coefficients", "zero_coefficients_implicit",
        "page_fusion_tensor_equals_multtab", "based_ring_axioms_proved",
        "fp_dimensions", "total_fp_dimension_squared", "derivation_state",
    }
    if set(body) != {
        "authority", "source_id", "source_record_id", "bindings",
        "authority_boundaries", *projection_fields,
    }:
        _reject("independent N/FP artifact body has unknown fields")
    ring = body.get("ring_source_key")
    matched = _RING.fullmatch(ring) if isinstance(ring, str) else None
    if (
        matched is None or body["authority"] != AUTHORITY or
        body["source_id"] != "anyonwiki" or
        body["source_record_id"] != "anyonwiki:based-ring:" + ring or
        body["authority_boundaries"] != _FALSE_BOUNDARIES or
        not isinstance(body["bindings"], dict) or
        set(body["bindings"]) != {
            "page_source_artifact", "multtab_source_artifact"}
    ):
        _reject("independent N/FP artifact changed its subject or authority")
    for key, schema, media_type in (
        ("page_source_artifact",
         "anyonwiki-based-ring-page-occurrence@v1-candidate", "text/plain"),
        ("multtab_source_artifact",
         "anyonwiki-multtab-source-occurrence@v1-candidate", "text/csv"),
    ):
        reference = body["bindings"][key]
        try:
            NATIVE._validate_artifact_reference(reference)
        except NATIVE.NativeClaimProfileRejected as exc:
            raise AnyonWikiExactFPIndependentRejected(
                "independent N/FP source reference is malformed") from exc
        if (reference["artifact_schema"], reference["media_type"]) != (
                schema, media_type):
            _reject("independent N/FP source reference role is stale")
    projection = {key: body[key] for key in projection_fields}
    _validate_projection(projection, ring, int(matched.group(1)))
    if exact["derivation_id"] != derivation_id(body):
        _reject("independent N/FP derivation identity is stale")
    return exact


def build_with_alias_values(
        *, ring: str, page_raw: bytes, multtab_raw: bytes,
        page_source_artifact: dict, multtab_source_artifact: dict,
        julia_bin: str | None = None, julia_project: str | None = None,
        request_transport=None,
) -> dict:
    matched = _RING.fullmatch(ring) if isinstance(ring, str) else None
    if matched is None:
        _reject("independent N/FP ring key is malformed")
    rank = int(matched.group(1))
    _validate_source_reference(
        page_source_artifact,
        "anyonwiki-based-ring-page-occurrence@v1-candidate",
        page_raw, "text/plain")
    _validate_source_reference(
        multtab_source_artifact,
        "anyonwiki-multtab-source-occurrence@v1-candidate",
        multtab_raw, "text/csv")
    request = {
        "schema": REQUEST_SCHEMA,
        "tasks": [{
            "ring_source_key": ring,
            "page_text": _source_text(page_raw, "independent N/FP page"),
            "multtab_text": _source_text(
                multtab_raw, "independent N/FP multtab"),
        }],
    }
    result = _run(
        request, julia_bin=julia_bin, julia_project=julia_project,
        request_transport=request_transport)
    if len(result["results"]) != 1:
        _reject("independent N/FP kernel changed task cardinality")
    kernel_result = result["results"][0]
    if not isinstance(kernel_result, dict) or (
            "alias_expression_exact_values" not in kernel_result):
        _reject("independent N/FP kernel omitted alias root translation")
    projection = dict(kernel_result)
    alias_values = projection.pop("alias_expression_exact_values")
    _validate_projection(projection, ring, rank)
    if (
        not isinstance(alias_values, list) or
        [row.get("object_ordinal") for row in alias_values] != list(
            range(1, rank + 1)) or
        [row.get("basis_label") for row in alias_values] !=
            [str(index) for index in range(1, rank + 1)] or
        any(not isinstance(row, dict) or set(row) != {
            "object_ordinal", "basis_label", "exact_value"}
            for row in alias_values)
    ):
        _reject("independent N/FP alias root translations are incomplete")
    body = {
        "authority": AUTHORITY,
        "source_id": "anyonwiki",
        "source_record_id": "anyonwiki:based-ring:" + ring,
        "ring_source_key": ring,
        "rank": rank,
        "bindings": {
            "page_source_artifact": page_source_artifact,
            "multtab_source_artifact": multtab_source_artifact,
        },
        **projection,
        "authority_boundaries": dict(_FALSE_BOUNDARIES),
    }
    document = {
        "schema": SCHEMA,
        "derivation_id": derivation_id(body),
        "body": body,
    }
    return validate(document), CI.loads_exact_json(CI.canonical_json(alias_values))


def build(
        *, ring: str, page_raw: bytes, multtab_raw: bytes,
        page_source_artifact: dict, multtab_source_artifact: dict,
        julia_bin: str | None = None, julia_project: str | None = None,
        request_transport=None,
) -> dict:
    document, _alias_values = build_with_alias_values(
        ring=ring, page_raw=page_raw, multtab_raw=multtab_raw,
        page_source_artifact=page_source_artifact,
        multtab_source_artifact=multtab_source_artifact,
        julia_bin=julia_bin, julia_project=julia_project,
        request_transport=request_transport)
    return document


def artifact(document: dict) -> tuple[dict, bytes]:
    exact = validate(document)
    raw = CI.canonical_bytes(exact)
    return NATIVE.artifact_reference(SCHEMA, raw), raw
