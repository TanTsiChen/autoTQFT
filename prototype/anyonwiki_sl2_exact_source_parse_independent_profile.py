#!/usr/bin/env python3
"""Independent whole-record AnyonWiki exact S+h receipt reconstruction.

This path begins with the independently reconstructed source-occurrence
inventory, derives complete N/FP data in Julia/Nemo, reparses every physical
source expression with the independent exact kernel, and mints an independent
receipt.  It never imports the primary parser or primary receipt builder.
"""

from __future__ import annotations

import copy
from contextlib import contextmanager
import hashlib
import os
from pathlib import Path
import platform
import subprocess
from typing import Any

import anyonwiki_exact_based_ring_fp_derivation_independent as FP
import anyonwiki_sl2_exact_source_parse_contract as CONTRACT
import anyonwiki_sl2_exact_source_parse_independent as EXPRESSION
import anyonwiki_sl2_source_occurrence_inventory_independent as INVENTORY
import anyonwiki_sl2_source_semantics as SEMANTICS
import canonical_identity as CI
import external_record_native_claim_profile as NATIVE


HERE = Path(__file__).resolve().parent
REPOSITORY_ROOT = HERE.parent
RUNTIME_SCHEMA = (
    "anyonwiki-sl2-exact-source-parse-independent-runtime@v1-candidate")
INVENTORY_MANIFEST_SCHEMA = (
    "anyonwiki-sl2-source-inventory-closure-manifest@v1-candidate")
PARSER_COMPONENT_SCHEMA = (
    "anyonwiki-sl2-exact-source-parse-component@v1-candidate")
_FACTORY_TOKEN = object()
_ARRAY_OPEN = b"\\begin{array}{"
_ARRAY_CLOSE = b"\\end{array}"
_WRAPPER_OPEN = b"\\left("
_WRAPPER_CLOSE = b"\\right)"
_INDEXED_FP_DEFINITION_LINES = {
    b"where $D_i$ are the $i$'th Frobenius-Perron dimensions.\n",
    b" where $D_i$ stands for the $i$'th Frobenius-Perron dimension.\n",
    b"where $D_i$ is the $i'$th Frobenius-Perron dimension.\n",
    b"Where $D_i$ is $i'$th Frobenius-Perron dimension.\n",
    b"where $D_i$ is the Frobenius-Perron dimension of the $i$'th particle.\n",
}
_EXPLICIT_LOWERCASE_FP_DEFINITION = (
    b"where $d_3$ and $d_5$ are the Frobenius-Perron dimensions of resp the "
    b"$3'$rd and $5'th$ elements.\n")


class AnyonWikiSL2IndependentProfileRejected(ValueError):
    """The independent predecessor or reconstructed receipt is malformed."""


class AnyonWikiSL2IndependentProfileOperationalUnavailable(RuntimeError):
    """Required source, component, or exact runtime bytes are unavailable."""


def _reject(message: str) -> None:
    raise AnyonWikiSL2IndependentProfileRejected(message)


def _read(path: Path) -> bytes:
    try:
        return path.read_bytes()
    except OSError as exc:
        raise AnyonWikiSL2IndependentProfileOperationalUnavailable(
            "independent exact-parse input is unavailable") from exc


def _reference(
        schema: str, raw: bytes, media_type: str = "application/json") -> dict:
    try:
        return NATIVE.artifact_reference(schema, raw, media_type=media_type)
    except NATIVE.NativeClaimProfileRejected as exc:
        raise AnyonWikiSL2IndependentProfileRejected(
            "independent exact-parse artifact reference is malformed") from exc


def _insert(artifacts: dict[str, bytes], reference: dict, raw: bytes) -> None:
    prior = artifacts.get(reference["artifact_id"])
    if prior is not None and prior != raw:
        _reject("one independent content identity aliases unequal bytes")
    artifacts[reference["artifact_id"]] = bytes(raw)


def _exact_json(raw: bytes, label: str) -> dict:
    try:
        value = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        _reject(label + " is not exact JSON")
    if not isinstance(value, dict):
        _reject(label + " is not an object")
    return value


def _artifact_references(document: Any):
    if isinstance(document, dict):
        if set(document) == {
                "artifact_id", "artifact_schema", "media_type",
                "byte_count", "sha256"}:
            try:
                NATIVE._validate_artifact_reference(document)
            except NATIVE.NativeClaimProfileRejected as exc:
                raise AnyonWikiSL2IndependentProfileRejected(
                    "nested independent artifact reference is malformed") from exc
            yield document
            return
        for value in document.values():
            yield from _artifact_references(value)
    elif isinstance(document, list):
        for value in document:
            yield from _artifact_references(value)


def _recursive_closure(document: dict, artifacts: dict[str, bytes]) -> None:
    references: dict[str, dict] = {}
    pending = list(_artifact_references(document))
    while pending:
        reference = pending.pop()
        artifact_id = reference["artifact_id"]
        prior = references.get(artifact_id)
        if prior is not None:
            if prior != reference:
                _reject("one independent closure ID aliases unequal metadata")
            continue
        references[artifact_id] = copy.deepcopy(reference)
        try:
            raw = artifacts[artifact_id]
        except KeyError as exc:
            raise AnyonWikiSL2IndependentProfileOperationalUnavailable(
                "independent exact-parse closure is incomplete") from exc
        if _reference(
                reference["artifact_schema"], raw,
                reference["media_type"]) != reference:
            _reject("independent closure bytes differ from their reference")
        if reference["media_type"] == "application/json":
            pending.extend(_artifact_references(
                _exact_json(raw, "independent closure artifact")))
    if set(references) != set(artifacts):
        _reject("independent closure contains an unreferenced artifact")


def _physical_span(
        page_reference: dict, page_raw: bytes, start: int, end: int) -> dict:
    if (
        type(start) is not int or type(end) is not int or
        start < 0 or end <= start or end > len(page_raw)
    ):
        _reject("independent physical span is invalid")
    raw = page_raw[start:end]
    return {
        "source_artifact_id": page_reference["artifact_id"],
        "byte_start": start,
        "byte_end_exclusive": end,
        "byte_count": len(raw),
        "sha256": hashlib.sha256(raw).hexdigest(),
    }


def _trim_range(raw: bytes, start: int, end: int) -> tuple[int, int]:
    while start < end and raw[start:start + 1].isspace():
        start += 1
    while end > start and raw[end - 1:end].isspace():
        end -= 1
    if start == end:
        _reject("independent physical source expression is empty")
    return start, end


def _split_ranges(
        raw: bytes, start: int, end: int, delimiter: bytes,
) -> list[tuple[int, int]]:
    ranges = []
    cursor = start
    while cursor <= end:
        index = raw.find(delimiter, cursor, end)
        terminal = end if index < 0 else index
        ranges.append(_trim_range(raw, cursor, terminal))
        if index < 0:
            return ranges
        cursor = index + len(delimiter)
    _reject("independent delimiter partition did not terminate")


def _residual(code: str, detail: str) -> dict:
    return {
        "code": code,
        "detail": detail,
        "verdict_consequence": (
            "TYPED_UNRESOLVED_NO_SOURCE_FALSE_NO_ERROR_NO_DISPOSITION"),
    }


def _residuals(*collections: list[dict]) -> list[dict]:
    rows = {
        CI.canonical_json(row): copy.deepcopy(row)
        for collection in collections for row in collection}
    return [rows[key] for key in sorted(rows)]


def _page_reference(
        inventory: dict, artifacts: dict[str, bytes]) -> tuple[dict, bytes]:
    page = inventory["page_inventory"]["page"]
    try:
        raw = artifacts[page["artifact_id"]]
    except KeyError as exc:
        raise AnyonWikiSL2IndependentProfileOperationalUnavailable(
            "independent inventory page artifact is unavailable") from exc
    reference = _reference(
        "anyonwiki-based-ring-page-occurrence@v1-candidate",
        raw, "text/plain")
    if (
        reference["artifact_id"] != page["artifact_id"] or
        (len(raw), hashlib.sha256(raw).hexdigest()) !=
            (page["byte_count"], page["sha256"])
    ):
        _reject("independent inventory page differs from exact bytes")
    return reference, raw


def _inventory_manifest(
        profile_reference: dict, profile: dict,
        artifacts: dict[str, bytes]) -> tuple[dict, bytes]:
    references: dict[str, dict] = {}
    for reference in _artifact_references(profile):
        prior = references.get(reference["artifact_id"])
        if prior is not None and prior != reference:
            _reject("independent inventory aliases unequal references")
        references[reference["artifact_id"]] = copy.deepcopy(reference)
    if set(references) != set(artifacts):
        _reject("independent inventory closure is not exact")
    document = {
        "schema": INVENTORY_MANIFEST_SCHEMA,
        "source_inventory_profile": copy.deepcopy(profile_reference),
        "artifact_references": [references[key] for key in sorted(references)],
        "artifact_count": len(references),
        "profile_and_closure_exact": True,
        "scientific_authority": False,
        "release_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
    raw = CI.canonical_bytes(document)
    return _reference(INVENTORY_MANIFEST_SCHEMA, raw), raw


def _source_file(root: Path, relative: str) -> bytes:
    path = root.joinpath(*relative.split("/"))
    try:
        resolved = path.resolve(strict=True)
    except FileNotFoundError as exc:
        raise AnyonWikiSL2IndependentProfileOperationalUnavailable(
            "independent source file is unavailable") from exc
    except OSError as exc:
        raise AnyonWikiSL2IndependentProfileOperationalUnavailable(
            "independent source file cannot be resolved") from exc
    if resolved != path or root not in resolved.parents:
        _reject("independent source file is symlinked or escapes its root")
    return _read(resolved)


def _source_layout(
        block: dict, page_reference: dict, page_raw: bytes,
) -> tuple[tuple[str, dict, str], list[list[tuple[str, dict]]], bool, list[dict]]:
    source = block["page_s"]
    start = source["span"]["byte_start"]
    end = source["span"]["byte_end_exclusive"]
    whole = page_raw[start:end]
    if (
        whole.decode("utf-8") != source["source_token"] or
        hashlib.sha256(whole).hexdigest() != source["span"]["sha256"]
    ):
        _reject("independent S occurrence differs from inventory bytes")
    array_start = whole.find(_ARRAY_OPEN)
    if array_start < 0 or whole.find(_ARRAY_OPEN, array_start + 1) >= 0:
        _reject("independent S occurrence lacks one array opening")
    spec_start = array_start + len(_ARRAY_OPEN)
    spec_end = whole.find(b"}", spec_start)
    if spec_end < 0:
        _reject("independent S array column declaration is unterminated")
    body_start = spec_end + 1
    body_end = whole.find(_ARRAY_CLOSE, body_start)
    if body_end < 0 or whole.find(_ARRAY_CLOSE, body_end + 1) >= 0:
        _reject("independent S occurrence lacks one array closing")
    array_end = body_end + len(_ARRAY_CLOSE)
    if whole[spec_start:spec_end].decode("utf-8") != source[
            "declared_array_column_spec"]:
        _reject("independent S column declaration differs from inventory")

    before = whole[:array_start]
    stripped = before.rstrip()
    if not stripped.endswith(_WRAPPER_OPEN):
        _reject("independent S array lacks its opening wrapper")
    wrapper_start = len(stripped) - len(_WRAPPER_OPEN)
    if before[wrapper_start + len(_WRAPPER_OPEN):].strip():
        _reject("independent S wrapper contains unaccounted bytes")
    factor_start, factor_end = 0, wrapper_start
    while factor_start < factor_end and whole[
            factor_start:factor_start + 1].isspace():
        factor_start += 1
    while factor_end > factor_start and whole[
            factor_end - 1:factor_end].isspace():
        factor_end -= 1
    if factor_start == factor_end:
        prefactor = (
            _WRAPPER_OPEN.decode("ascii"),
            _physical_span(
                page_reference, page_raw,
                start + wrapper_start, start + wrapper_start + len(_WRAPPER_OPEN)),
            "IMPLICIT_IDENTITY_ANCHORED_TO_OPENING_WRAPPER",
        )
    else:
        prefactor = (
            whole[factor_start:factor_end].decode("utf-8"),
            _physical_span(
                page_reference, page_raw,
                start + factor_start, start + factor_end),
            "EXPLICIT_SOURCE_EXPRESSION",
        )
    layout_residuals = []
    if whole[array_end:].strip() != _WRAPPER_CLOSE:
        layout_residuals.append(_residual(
            "UNSUPPORTED_SOURCE_TOKEN",
            "source S block has an unregistered token at its closing wrapper"))

    content_start, content_end = body_start, body_end
    while content_start < content_end and whole[
            content_start:content_start + 1].isspace():
        content_start += 1
    while content_end > content_start and whole[
            content_end - 1:content_end].isspace():
        content_end -= 1
    if whole[max(content_start, content_end - 2):content_end] == b"\\\\":
        content_end -= 2
        while content_end > content_start and whole[
                content_end - 1:content_end].isspace():
            content_end -= 1
    row_ranges = _split_ranges(whole, content_start, content_end, b"\\\\")
    cells = [_split_ranges(whole, a, b, b"&") for a, b in row_ranges]
    observed = [[whole[a:b].decode("utf-8") for a, b in row]
                for row in cells]
    if observed != source["source_token_rows"]:
        _reject("independent physical S partition differs from inventory")
    rows = [[(
        whole[a:b].decode("utf-8"),
        _physical_span(page_reference, page_raw, start + a, start + b),
    ) for a, b in row] for row in cells]
    shape = (
        source["declared_array_column_spec"] == "c" * len(rows) and
        all(len(row) == len(rows) for row in rows))
    return prefactor, rows, shape, layout_residuals


def _h_layout(
        vector: dict, rank: int, page_reference: dict,
        page_raw: bytes) -> list[tuple[str, dict]]:
    start = vector["span"]["byte_start"]
    end = vector["span"]["byte_end_exclusive"]
    raw = page_raw[start:end]
    if (
        raw.decode("utf-8") != vector["source_token"] or
        hashlib.sha256(raw).hexdigest() != vector["span"]["sha256"]
    ):
        _reject("independent h occurrence differs from inventory bytes")
    opening, closing = (
        (_WRAPPER_OPEN, _WRAPPER_CLOSE) if rank > 1 else (b"(", b")"))
    if not raw.startswith(opening) or not raw.endswith(closing):
        _reject("independent h occurrence escaped its rank wrapper")
    ranges = _split_ranges(
        raw, len(opening), len(raw) - len(closing), b",")
    tokens = [raw[a:b].decode("utf-8") for a, b in ranges]
    if tokens != vector["coordinate_tokens"] or len(tokens) != rank:
        _reject("independent h partition differs from inventory")
    return [(token, _physical_span(
        page_reference, page_raw, start + a, start + b))
        for token, (a, b) in zip(tokens, ranges)]


def _aliases(
        page_raw: bytes, page_reference: dict,
        fp_document: dict, alias_values: list[dict]) -> dict[str, dict]:
    expected_ordinals = [
        row["object_ordinal"]
        for row in fp_document["body"]["fp_dimensions"]]
    if [row["object_ordinal"] for row in alias_values] != expected_ordinals:
        _reject("independent alias translation differs from FP row order")
    exact_values = {
        row["object_ordinal"]: copy.deepcopy(row["exact_value"])
        for row in alias_values}
    indexed = []
    lowercase = []
    offset = 0
    for line in page_raw.splitlines(keepends=True):
        if line in _INDEXED_FP_DEFINITION_LINES:
            indexed.append((offset, offset + len(line)))
        if line == _EXPLICIT_LOWERCASE_FP_DEFINITION:
            lowercase.append((offset, offset + len(line)))
        offset += len(line)
    if offset != len(page_raw) or len(indexed) > 1 or len(lowercase) > 1 or (
            indexed and lowercase):
        _reject("independent FP alias definition partition is ambiguous")
    result = {}
    if indexed:
        span = _physical_span(page_reference, page_raw, *indexed[0])
        for ordinal, value in sorted(exact_values.items()):
            result["D_" + str(ordinal)] = {
                "object_ordinal": ordinal,
                "exact_value": value,
                "definition_reference": copy.deepcopy(span),
            }
    elif lowercase:
        span = _physical_span(page_reference, page_raw, *lowercase[0])
        for ordinal in (3, 5):
            try:
                value = exact_values[ordinal]
            except KeyError as exc:
                _reject("independent lowercase FP alias exceeds rank")
            result["d_" + str(ordinal)] = {
                "object_ordinal": ordinal,
                "exact_value": value,
                "definition_reference": copy.deepcopy(span),
            }
    return result


def _template(expression: dict) -> dict:
    result = copy.deepcopy(expression)
    del result["source_span"]
    return result


def _expression_from(template: dict, span: dict) -> dict:
    result = copy.deepcopy(template)
    result["source_span"] = copy.deepcopy(span)
    CONTRACT._validate_source_expression(result)
    return result


def _h_from(template: dict, span: dict) -> dict:
    result = copy.deepcopy(template)
    result["source_span"] = copy.deepcopy(span)
    candidate = copy.deepcopy(result)
    candidate["coordinate_kind"] = "H"
    CONTRACT._validate_h_coordinate(candidate)
    return result


def _synthetic_span(token: str) -> dict:
    raw = token.encode("utf-8")
    reference = _reference(
        "anyonwiki-independent-composite-expression@v1-candidate", raw,
        "text/plain")
    return {
        "source_artifact_id": reference["artifact_id"],
        "byte_start": 0,
        "byte_end_exclusive": len(raw),
        "byte_count": len(raw),
        "sha256": hashlib.sha256(raw).hexdigest(),
    }


def _parse_templates(
        layouts: list[dict], aliases: dict, *, request_transport=None):
    source_occurrences = []
    h_occurrences = []
    composite_tokens = set()
    for layout in layouts:
        token, span, origin = layout["prefactor"]
        if origin == "EXPLICIT_SOURCE_EXPRESSION":
            source_occurrences.append((token, span))
        for row in layout["cells"]:
            for cell_token, cell_span in row:
                source_occurrences.append((cell_token, cell_span))
                if origin == "EXPLICIT_SOURCE_EXPRESSION":
                    composite_tokens.add(
                        "(" + token + ")*(" + cell_token + ")")
        for vector in layout["h_vectors"]:
            h_occurrences.extend(vector)
    expression_representatives = {}
    for token, span in source_occurrences:
        expression_representatives.setdefault(token, span)
    for token in sorted(composite_tokens):
        expression_representatives[token] = _synthetic_span(token)
    h_representatives = {}
    for token, span in h_occurrences:
        h_representatives.setdefault(token, span)
    expression_tokens = sorted(expression_representatives)
    h_tokens = sorted(h_representatives)
    expression_tasks = [{
        "token": token,
        "source_span": expression_representatives[token],
        "aliases": aliases,
    } for token in expression_tokens]
    h_tasks = [{
        "token": token,
        "source_span": h_representatives[token],
    } for token in h_tokens]
    expressions, h_coordinates, artifacts = EXPRESSION.parse_batch(
        expression_tasks, h_tasks, request_transport=request_transport)
    expression_templates = {
        token: _template(value)
        for token, value in zip(expression_tokens, expressions)}
    h_templates = {
        token: _template(value)
        for token, value in zip(h_tokens, h_coordinates)}
    return expression_templates, h_templates, artifacts


def _blocks(
        inventory: dict, page_reference: dict, page_raw: bytes,
        aliases: dict, record_id: str, artifacts: dict[str, bytes], *,
        request_transport=None) -> list[dict]:
    layouts = []
    for block in inventory["blocks"]:
        prefactor, cells, shape, residuals = _source_layout(
            block, page_reference, page_raw)
        layouts.append({
            "source": block,
            "prefactor": prefactor,
            "cells": cells,
            "shape": shape,
            "residuals": residuals,
            "h_vectors": [
                _h_layout(vector, inventory["rank"], page_reference, page_raw)
                for vector in block["page_h_vectors"]],
        })
    expression_templates, h_templates, proof_artifacts = _parse_templates(
        layouts, aliases, request_transport=request_transport)
    for artifact_id, raw in proof_artifacts.items():
        prior = artifacts.get(artifact_id)
        if prior is not None and prior != raw:
            _reject("independent proof identity aliases unequal bytes")
        artifacts[artifact_id] = raw
    result = []
    rank = inventory["rank"]
    for layout in layouts:
        block = layout["source"]
        ordinal = block["block_ordinal"]
        prefactor_token, prefactor_span, origin = layout["prefactor"]
        if origin == "IMPLICIT_IDENTITY_ANCHORED_TO_OPENING_WRAPPER":
            prefactor_expression = {
                "source_token": prefactor_token,
                "source_span": copy.deepcopy(prefactor_span),
                "parse_state": "PARSED_EXACT",
                "postfix_instructions": [{"opcode": "INTEGER", "integer": 1}],
                "exact_value": {"rat": [1, 1]},
            }
        else:
            prefactor_expression = _expression_from(
                expression_templates[prefactor_token], prefactor_span)
        prefactor = {
            "origin": origin,
            "predecessor_occurrence_key": (
                record_id + "/block-%d/global-prefactor" % ordinal),
            "expression": prefactor_expression,
        }
        coordinates = []
        for row_ordinal, row in enumerate(layout["cells"], 1):
            for column_ordinal, (token, span) in enumerate(row, 1):
                expression = _expression_from(expression_templates[token], span)
                coordinate = {
                    "coordinate_kind": "S",
                    "row_ordinal": row_ordinal,
                    "column_ordinal": column_ordinal,
                    "predecessor_occurrence_key": (
                        record_id + "/block-%d/S/row-%d/column-%d" % (
                            ordinal, row_ordinal, column_ordinal)),
                    "cell_expression": expression,
                }
                if (
                    prefactor_expression["parse_state"] == "PARSED_EXACT" and
                    expression["parse_state"] == "PARSED_EXACT"
                ):
                    if origin == "IMPLICIT_IDENTITY_ANCHORED_TO_OPENING_WRAPPER":
                        exact_value = copy.deepcopy(expression["exact_value"])
                    else:
                        composite = _expression_from(
                            expression_templates[
                                "(" + prefactor_token + ")*(" + token + ")"],
                            _synthetic_span(
                                "(" + prefactor_token + ")*(" + token + ")"))
                        if composite["parse_state"] != "PARSED_EXACT":
                            _reject("independent exact factors gave unresolved product")
                        exact_value = composite["exact_value"]
                    coordinate.update({
                        "s_parse_state": "PARSED_EXACT",
                        "s_postfix_instructions": (
                            copy.deepcopy(prefactor_expression[
                                "postfix_instructions"]) +
                            copy.deepcopy(expression["postfix_instructions"]) +
                            [{"opcode": "MULTIPLY", "arity": 2}]),
                        "s_exact_value": exact_value,
                    })
                else:
                    coordinate.update({
                        "s_parse_state": "TYPED_UNRESOLVED",
                        "s_residuals": _residuals(
                            prefactor_expression.get("residuals", []),
                            expression.get("residuals", [])),
                    })
                coordinates.append(coordinate)
        h_vectors = []
        for source_vector, physical in zip(
                block["page_h_vectors"], layout["h_vectors"]):
            pair = source_vector["pair_ordinal_within_block"]
            values = []
            for coordinate_ordinal, (token, span) in enumerate(physical, 1):
                value = _h_from(h_templates[token], span)
                value.update({
                    "coordinate_kind": "H",
                    "pair_ordinal_within_block": pair,
                    "coordinate_ordinal": coordinate_ordinal,
                    "predecessor_occurrence_key": (
                        record_id + "/block-%d/h-pair-%d/coordinate-%d" % (
                            ordinal, pair, coordinate_ordinal)),
                })
                values.append(value)
            h_vectors.append({
                "pair_ordinal_within_block": pair,
                "coordinates": values,
            })
        block_residuals = list(layout["residuals"])
        if not layout["shape"]:
            block_residuals.append(_residual(
                "DECLARED_PHYSICAL_SHAPE_MISMATCH",
                "declared S array columns differ from the physical rank square"))
        block_residuals = _residuals(block_residuals)
        exact = (
            layout["shape"] and
            prefactor_expression["parse_state"] == "PARSED_EXACT" and
            all(row["s_parse_state"] == "PARSED_EXACT" for row in coordinates) and
            all(row["parse_state"] == "PARSED_EXACT"
                for vector in h_vectors for row in vector["coordinates"]) and
            not block_residuals)
        result.append({
            "block_ordinal": ordinal,
            "source_block_id": block["source_block_id"],
            "block_state": "PARSED_EXACT" if exact else "TYPED_UNRESOLVED",
            "declared_shape_matches_physical_shape": layout["shape"],
            "global_prefactor": prefactor,
            "s_coordinates": coordinates,
            "h_vectors": h_vectors,
            "residuals": block_residuals,
        })
    return result


def _counts(blocks: list[dict]) -> dict[str, int]:
    s_rows = [row for block in blocks for row in block["s_coordinates"]]
    vectors = [row for block in blocks for row in block["h_vectors"]]
    h_rows = [row for vector in vectors for row in vector["coordinates"]]
    prefactors = [block["global_prefactor"]["expression"] for block in blocks]
    coordinates = s_rows + h_rows
    return {
        "block_count": len(blocks),
        "s_coordinate_count": len(s_rows),
        "h_vector_count": len(vectors),
        "h_coordinate_count": len(h_rows),
        "parsed_exact_coordinate_count": sum(
            row.get("s_parse_state", row.get("parse_state")) == "PARSED_EXACT"
            for row in coordinates),
        "typed_unresolved_coordinate_count": sum(
            row.get("s_parse_state", row.get("parse_state")) ==
                "TYPED_UNRESOLVED" for row in coordinates),
        "parsed_exact_s_cell_count": sum(
            row["cell_expression"]["parse_state"] == "PARSED_EXACT"
            for row in s_rows),
        "typed_unresolved_s_cell_count": sum(
            row["cell_expression"]["parse_state"] == "TYPED_UNRESOLVED"
            for row in s_rows),
        "parsed_exact_global_prefactor_count": sum(
            row["parse_state"] == "PARSED_EXACT" for row in prefactors),
        "typed_unresolved_global_prefactor_count": sum(
            row["parse_state"] == "TYPED_UNRESOLVED" for row in prefactors),
    }


def _runtime_document() -> tuple[dict, dict[str, bytes]]:
    components = []
    artifacts: dict[str, bytes] = {}
    for role, path, media_type in (
        ("independent_receipt_builder", Path(__file__).resolve(), "text/x-python"),
        ("independent_expression_adapter", Path(EXPRESSION.__file__).resolve(),
         "text/x-python"),
        ("independent_expression_kernel", EXPRESSION.JULIA_KERNEL,
         "text/x-julia"),
        ("independent_inventory", Path(INVENTORY.__file__).resolve(),
         "text/x-python"),
        ("independent_fp_adapter", Path(FP.__file__).resolve(), "text/x-python"),
        ("independent_fp_kernel", FP.JULIA_KERNEL, "text/x-julia"),
        ("independent_fp_library",
         HERE / "jl" / "anyonwiki_fp_dimensions_independent.jl", "text/x-julia"),
        ("julia_based_ring_verifier", HERE / "jl" / "src" / "Verify.jl",
         "text/x-julia"),
        ("julia_exact_primitives", HERE / "jl" / "src" / "Exact.jl",
         "text/x-julia"),
        ("receipt_contract", Path(CONTRACT.__file__).resolve(), "text/x-python"),
        ("source_semantics", Path(SEMANTICS.__file__).resolve(), "text/x-python"),
    ):
        raw = _read(path)
        reference = _reference(PARSER_COMPONENT_SCHEMA, raw, media_type)
        _insert(artifacts, reference, raw)
        components.append({"role": role, "reference": reference})
    project = os.environ.get("JULIA_VERIFY_PROJECT", "").strip()
    julia = os.environ.get("JULIA_BIN", "").strip()
    if not project or not julia:
        raise AnyonWikiSL2IndependentProfileOperationalUnavailable(
            "independent exact runtime configuration is unavailable")
    project_path = Path(project).resolve()
    for role, name in (
            ("julia_project", "Project.toml"),
            ("julia_manifest", "Manifest.toml")):
        raw = _read(project_path / name)
        reference = _reference(PARSER_COMPONENT_SCHEMA, raw, "text/plain")
        _insert(artifacts, reference, raw)
        components.append({"role": role, "reference": reference})
    try:
        completed = subprocess.run(
            [julia, "--startup-file=no", "--history-file=no",
             "--project=" + project,
             "-e", "using Nemo; print(VERSION); print(\"|\"); print(pkgversion(Nemo))"],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            text=True, cwd=REPOSITORY_ROOT, check=False)
    except OSError as exc:
        raise AnyonWikiSL2IndependentProfileOperationalUnavailable(
            "independent exact runtime identity is unavailable") from exc
    if completed.returncode != 0 or not completed.stdout.strip():
        raise AnyonWikiSL2IndependentProfileOperationalUnavailable(
            "independent exact runtime identity did not complete")
    document = {
        "schema": RUNTIME_SCHEMA,
        "julia_nemo_version": completed.stdout.strip(),
        "python_implementation": platform.python_implementation(),
        "python_version": platform.python_version(),
        "canonicalizer": "autotqft-exact-json@v1",
        "components": components,
        "runtime_closure_scope": (
            "SELECTED_DIRECT_COMPONENTS_PROJECT_MANIFEST_AND_REPORTED_"
            "JULIA_NEMO_VERSION"),
        "complete_transitive_runtime_closure_claimed": False,
        "primary_parser_imported": False,
        "floating_root_selection_used": False,
        "general_expression_evaluator_used": False,
        "source_truth_authority": False,
        "scientific_authority": False,
        "release_authority": False,
    }
    return document, artifacts


class AnyonWikiSL2IndependentParseCandidate:
    __slots__ = ("_receipt_raw", "_artifacts")

    def __init__(self, receipt: dict, artifacts: dict[str, bytes], *,
                 _token: object | None = None):
        if _token is not _FACTORY_TOKEN:
            _reject("independent candidate can only be minted by its session")
        CONTRACT.validate_receipt(receipt)
        if receipt["body"]["parser_role"] != "INDEPENDENT_JULIA_NEMO":
            _reject("independent candidate carries another parser role")
        self._receipt_raw = CI.canonical_bytes(receipt)
        self._artifacts = {key: bytes(value) for key, value in artifacts.items()}
        _recursive_closure(receipt, self._artifacts)

    @property
    def receipt(self):
        return _exact_json(self._receipt_raw, "independent exact-parse receipt")

    @property
    def receipt_raw(self):
        return bytes(self._receipt_raw)

    def artifact_closure(self):
        return {key: bytes(value) for key, value in self._artifacts.items()}


class _LiveJuliaWorker:
    """One ephemeral Julia/Nemo process for an ordered qualification stream.

    Only process startup is amortized.  Every request carries one complete N/FP
    or exact-expression proposition through the unchanged independent Julia
    functions, and the corresponding Python adapter validates every complete
    result.  The worker never enters a persisted receipt or a production
    verifier authority boundary.
    """

    __slots__ = ("_process", "request_count", "_closed")

    def __init__(self):
        julia = os.environ.get("JULIA_BIN", "").strip()
        project = os.environ.get("JULIA_VERIFY_PROJECT", "").strip()
        if not julia or not project:
            raise AnyonWikiSL2IndependentProfileOperationalUnavailable(
                "independent live Julia/Nemo runtime is unavailable")
        try:
            self._process = subprocess.Popen(
                [julia, "--startup-file=no", "--history-file=no",
                 "--project=" + project, str(FP.JULIA_KERNEL), "--stream"],
                stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                stderr=subprocess.DEVNULL, text=True, encoding="utf-8",
                errors="strict", bufsize=1, cwd=REPOSITORY_ROOT)
        except OSError as exc:
            raise AnyonWikiSL2IndependentProfileOperationalUnavailable(
                "independent live Julia/Nemo runtime could not start") from exc
        self.request_count = 0
        self._closed = False

    def execute(self, request: dict[str, Any]) -> str:
        if self._closed:
            raise AnyonWikiSL2IndependentProfileOperationalUnavailable(
                "independent live Julia/Nemo runtime is closed")
        stdin = self._process.stdin
        stdout = self._process.stdout
        if stdin is None or stdout is None:
            raise AnyonWikiSL2IndependentProfileOperationalUnavailable(
                "independent live Julia/Nemo pipes are unavailable")
        try:
            stdin.write(CI.canonical_json(request) + "\n")
            stdin.flush()
            raw = stdout.readline()
        except (BrokenPipeError, OSError, UnicodeError) as exc:
            raise AnyonWikiSL2IndependentProfileOperationalUnavailable(
                "independent live Julia/Nemo transport failed") from exc
        if raw == "":
            raise AnyonWikiSL2IndependentProfileOperationalUnavailable(
                "independent live Julia/Nemo runtime terminated early")
        self.request_count += 1
        return raw

    def close(self) -> None:
        if self._closed:
            return
        self._closed = True
        close_error = None
        if self._process.stdin is not None:
            try:
                self._process.stdin.close()
            except OSError as exc:
                close_error = exc
        returncode = self._process.wait()
        if self._process.stdout is not None:
            self._process.stdout.close()
        if close_error is not None or returncode != 0:
            raise AnyonWikiSL2IndependentProfileOperationalUnavailable(
                "independent live Julia/Nemo runtime did not close cleanly"
            ) from close_error

    def abort(self) -> None:
        if self._closed:
            return
        self._closed = True
        try:
            self._process.terminate()
        except OSError:
            pass
        self._process.wait()
        if self._process.stdin is not None:
            try:
                self._process.stdin.close()
            except OSError:
                pass
        if self._process.stdout is not None:
            self._process.stdout.close()


class AnyonWikiSL2IndependentParseSession:
    __slots__ = (
        "_inventory", "_root", "_semantic", "_semantic_raw",
        "_runtime", "_runtime_artifacts", "_runtime_raw",
        "_runtime_reference", "_parser_raw", "_parser_reference",
        "_live_worker")

    def __init__(self, universe, *, root, artifact_root, source_registry):
        self._inventory = INVENTORY.AnyonWikiSL2InventoryReplaySession(
            universe, root=root, artifact_root=artifact_root,
            source_registry=source_registry)
        self._root = Path(INVENTORY._root(root))
        self._semantic = SEMANTICS.load_profile()
        SEMANTICS.validate_repository_binding(self._semantic)
        SEMANTICS.validate_source_binding(self._semantic, self._root)
        self._semantic_raw = _read(SEMANTICS.PROFILE_PATH)
        self._runtime, self._runtime_artifacts = _runtime_document()
        self._runtime_raw = CI.canonical_bytes(self._runtime)
        self._runtime_reference = _reference(
            RUNTIME_SCHEMA, self._runtime_raw)
        self._parser_raw = _read(Path(__file__).resolve())
        self._parser_reference = _reference(
            PARSER_COMPONENT_SCHEMA, self._parser_raw, "text/x-python")
        self._live_worker: _LiveJuliaWorker | None = None

    def supported_record_ids(self):
        return self._inventory.supported_record_ids()

    @contextmanager
    def live_record_stream(self):
        """Amortize startup without reusing any scientific result.

        A nested stream or any exception aborts the worker.  The caller can
        return a complete campaign result only after this context closes
        cleanly, so a failed prefix cannot become a smaller denominator.
        """
        if self._live_worker is not None:
            _reject("independent live exact-parse streams may not be nested")
        worker = _LiveJuliaWorker()
        self._live_worker = worker
        try:
            yield self
        except BaseException:
            self._live_worker = None
            worker.abort()
            raise
        else:
            self._live_worker = None
            worker.close()

    def build(self, record_id: str) -> AnyonWikiSL2IndependentParseCandidate:
        inventory_profile, inventory_artifacts, inventory = (
            self._inventory.reconstruct(record_id))
        NATIVE.validate_profile(inventory_profile)
        NATIVE.validate_artifact_closure(
            inventory_profile, inventory_artifacts)
        inventory_raw = CI.canonical_bytes(inventory_profile)
        inventory_reference = _reference(
            inventory_profile["schema"], inventory_raw)
        manifest_reference, manifest_raw = _inventory_manifest(
            inventory_reference, inventory_profile, inventory_artifacts)
        page_reference, page_raw = _page_reference(
            inventory, inventory_artifacts)
        ring = inventory["ring_source_key"]
        multtab_raw = _source_file(
            self._root, "data/FusionRings/%s/multtab.csv" % ring)
        multtab_reference = _reference(
            "anyonwiki-multtab-source-occurrence@v1-candidate",
            multtab_raw, "text/csv")
        try:
            fp_document, fp_alias_values = FP.build_with_alias_values(
                ring=ring, page_raw=page_raw, multtab_raw=multtab_raw,
                page_source_artifact=page_reference,
                multtab_source_artifact=multtab_reference,
                request_transport=(
                    None if self._live_worker is None
                    else self._live_worker.execute))
        except FP.AnyonWikiExactFPIndependentOperationalUnavailable as exc:
            raise AnyonWikiSL2IndependentProfileOperationalUnavailable(
                "independent exact N/FP reconstruction is unavailable") from exc
        fp_reference, fp_raw = FP.artifact(fp_document)

        artifacts = dict(inventory_artifacts)
        _insert(artifacts, inventory_reference, inventory_raw)
        _insert(artifacts, manifest_reference, manifest_raw)
        semantic_reference = _reference(
            self._semantic["schema"], self._semantic_raw)
        _insert(artifacts, semantic_reference, self._semantic_raw)
        _insert(artifacts, fp_reference, fp_raw)
        _insert(artifacts, page_reference, page_raw)
        _insert(artifacts, multtab_reference, multtab_raw)

        for artifact_id, raw in self._runtime_artifacts.items():
            prior = artifacts.get(artifact_id)
            if prior is not None and prior != raw:
                _reject("independent runtime aliases predecessor bytes")
            artifacts[artifact_id] = raw
        _insert(artifacts, self._runtime_reference, self._runtime_raw)
        _insert(artifacts, self._parser_reference, self._parser_raw)

        aliases = _aliases(
            page_raw, page_reference, fp_document, fp_alias_values)
        try:
            blocks = _blocks(
                inventory, page_reference, page_raw, aliases,
                record_id, artifacts,
                request_transport=(
                    None if self._live_worker is None
                    else self._live_worker.execute))
        except EXPRESSION.AnyonWikiSL2IndependentParseOperationalUnavailable as exc:
            raise AnyonWikiSL2IndependentProfileOperationalUnavailable(
                "independent exact source parsing is unavailable") from exc
        body = {
            "authority": CONTRACT.AUTHORITY,
            "parser_role": "INDEPENDENT_JULIA_NEMO",
            "source_id": "anyonwiki",
            "source_record_id": record_id,
            "ring_source_key": ring,
            "rank": inventory["rank"],
            "bindings": {
                "source_inventory_profile": inventory_reference,
                "source_inventory_closure_manifest": manifest_reference,
                "semantic_profile": semantic_reference,
                "exact_based_ring_fp_derivation": fp_reference,
                "parser_component": self._parser_reference,
                "runtime_manifest": self._runtime_reference,
            },
            "blocks": blocks,
            "counts": _counts(blocks),
            "authority_boundaries": copy.deepcopy(CONTRACT._FALSE_BOUNDARIES),
        }
        receipt = CONTRACT.mint_receipt(body)
        return AnyonWikiSL2IndependentParseCandidate(
            receipt, artifacts, _token=_FACTORY_TOKEN)
