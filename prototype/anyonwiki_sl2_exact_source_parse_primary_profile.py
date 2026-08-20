#!/usr/bin/env python3
"""Authenticated primary exact ``S+h`` parse receipts for AnyonWiki.

This layer consumes the already source-authenticated lossless occurrence
inventory.  It parses exact page tokens, binds same-page FP aliases to values
freshly derived from the complete exact source fusion tensor, and emits only a
candidate source-value receipt.  It does not validate the source datum, compare
against a product category, judge the source, or assign a record disposition.
"""

from __future__ import annotations

import copy
import hashlib
from pathlib import Path
import platform
import re
import sys
from typing import Any

import sympy

import anyonwiki_exact_based_ring_fp_derivation as FP_DERIVATION
import anyonwiki_sl2_exact_source_parse_contract as CONTRACT
import anyonwiki_sl2_exact_source_parse_primary as PARSER
import anyonwiki_sl2_source_occurrence_inventory as INVENTORY
import anyonwiki_sl2_source_semantics as SEMANTICS
import canonical_identity as CI
import external_record_native_claim_profile as NATIVE


HERE = Path(__file__).resolve().parent
REPOSITORY_ROOT = HERE.parent
RUNTIME_SCHEMA = (
    "anyonwiki-sl2-exact-source-parse-primary-runtime@v1-candidate")
INVENTORY_MANIFEST_SCHEMA = (
    "anyonwiki-sl2-source-inventory-closure-manifest@v1-candidate")
_ARRAY = re.compile(
    rb"\\begin\{array\}\{([^}]*)\}(.*?)\\end\{array\}", re.S)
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
_CANDIDATE_FACTORY_TOKEN = object()


class AnyonWikiSL2PrimaryProfileRejected(ValueError):
    """The supplied predecessor or primary receipt is malformed."""


class AnyonWikiSL2PrimaryProfileOperationalUnavailable(RuntimeError):
    """Required source/component/runtime bytes are unavailable."""


def _reject(message: str) -> None:
    raise AnyonWikiSL2PrimaryProfileRejected(message)


def _read(path: Path) -> bytes:
    try:
        return path.read_bytes()
    except OSError as exc:
        raise AnyonWikiSL2PrimaryProfileOperationalUnavailable(
            "required exact-parse input is unavailable: " + path.name) from exc


def _reference(schema: str, raw: bytes, *, media_type: str = "application/json") -> dict:
    try:
        return NATIVE.artifact_reference(schema, raw, media_type=media_type)
    except NATIVE.NativeClaimProfileRejected as exc:
        raise AnyonWikiSL2PrimaryProfileRejected(
            "artifact reference is malformed") from exc


def _insert(artifacts: dict[str, bytes], reference: dict, raw: bytes) -> None:
    prior = artifacts.get(reference["artifact_id"])
    if prior is not None and prior != raw:
        _reject("one content artifact identity binds unequal bytes")
    artifacts[reference["artifact_id"]] = bytes(raw)


def _exact_json(raw: bytes, label: str) -> dict:
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        _reject(label + " is not exact JSON")
    if not isinstance(document, dict):
        _reject(label + " is not an object")
    return document


def _artifact_references(document: Any):
    """Yield exact artifact-reference objects from an arbitrary JSON tree."""
    if isinstance(document, dict):
        if set(document) == {
                "artifact_id", "artifact_schema", "media_type",
                "byte_count", "sha256"}:
            try:
                NATIVE._validate_artifact_reference(document)
            except NATIVE.NativeClaimProfileRejected as exc:
                raise AnyonWikiSL2PrimaryProfileRejected(
                    "nested artifact reference is malformed") from exc
            yield document
            return
        for value in document.values():
            yield from _artifact_references(value)
    elif isinstance(document, list):
        for value in document:
            yield from _artifact_references(value)


def _physical_span(
        page_reference: dict, page_raw: bytes, start: int, end: int) -> dict:
    if (
            type(start) is not int or type(end) is not int or
            not 0 <= start < end <= len(page_raw)
    ):
        _reject("source-expression span escapes the exact page bytes")
    raw = page_raw[start:end]
    return {
        "source_artifact_id": page_reference["artifact_id"],
        "byte_start": start,
        "byte_end_exclusive": end,
        "byte_count": len(raw),
        "sha256": hashlib.sha256(raw).hexdigest(),
    }


def _trimmed_range(raw: bytes, start: int, end: int) -> tuple[int, int]:
    while start < end and raw[start:start + 1].isspace():
        start += 1
    while end > start and raw[end - 1:end].isspace():
        end -= 1
    if start == end:
        _reject("one physical source token is empty after exact trimming")
    return start, end


def _split_ranges(raw: bytes, start: int, end: int, delimiter: bytes) -> list[tuple[int, int]]:
    result = []
    cursor = start
    while True:
        index = raw.find(delimiter, cursor, end)
        terminal = end if index < 0 else index
        result.append(_trimmed_range(raw, cursor, terminal))
        if index < 0:
            return result
        cursor = index + len(delimiter)


def _page_reference(inventory: dict, inventory_artifacts: dict[str, bytes]) -> tuple[dict, bytes]:
    page = inventory["page_inventory"]["page"]
    try:
        raw = inventory_artifacts[page["artifact_id"]]
    except KeyError as exc:
        raise AnyonWikiSL2PrimaryProfileOperationalUnavailable(
            "inventory page artifact is unavailable") from exc
    reference = _reference(
        "anyonwiki-based-ring-page-occurrence@v1-candidate", raw,
        media_type="text/plain")
    if (
            reference["artifact_id"] != page["artifact_id"] or
            (len(raw), hashlib.sha256(raw).hexdigest()) !=
                (page["byte_count"], page["sha256"])
    ):
        _reject("inventory page occurrence differs from its exact artifact")
    return reference, raw


def _inventory_inputs(candidate: INVENTORY.AnyonWikiSL2InventoryCandidate) -> tuple[
        dict, bytes, dict[str, bytes], dict, bytes]:
    profile = candidate.profile
    profile_raw = candidate.profile_raw
    artifacts = candidate.artifact_closure()
    try:
        NATIVE.validate_artifact_closure(profile, artifacts)
    except NATIVE.NativeClaimProfileRejected as exc:
        raise AnyonWikiSL2PrimaryProfileRejected(
            "source inventory artifact closure is malformed") from exc
    profile_reference = _reference(profile["schema"], profile_raw)
    parse_reference = profile["body"]["bindings"]["parse_envelope"]
    try:
        inventory_raw = artifacts[parse_reference["artifact_id"]]
    except KeyError as exc:
        raise AnyonWikiSL2PrimaryProfileOperationalUnavailable(
            "inventory parse envelope is unavailable") from exc
    inventory = _exact_json(inventory_raw, "SL2 occurrence inventory")
    INVENTORY.validate_inventory(inventory)
    if (
            inventory["source_record_id"] != profile["body"][
                "source_occurrence"]["source_local_occurrence_id"] or
            inventory["source_id"] != "anyonwiki"
    ):
        _reject("inventory profile and parse envelope name different records")
    return inventory, profile_raw, artifacts, profile_reference, inventory_raw


def _inventory_manifest(
        profile_reference: dict, profile: dict,
        artifacts: dict[str, bytes]) -> tuple[dict, bytes]:
    references: dict[str, dict] = {}
    for reference in _artifact_references(profile):
        prior = references.get(reference["artifact_id"])
        if prior is not None and prior != reference:
            _reject("inventory profile aliases unequal artifact references")
        references[reference["artifact_id"]] = copy.deepcopy(reference)
    if set(references) != set(artifacts):
        _reject("inventory artifact closure is not exact")
    document = {
        "schema": INVENTORY_MANIFEST_SCHEMA,
        "source_inventory_profile": copy.deepcopy(profile_reference),
        "artifact_references": [
            references[key] for key in sorted(references)],
        "artifact_count": len(references),
        "profile_and_closure_exact": True,
        "scientific_authority": False,
        "release_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
    raw = CI.canonical_bytes(document)
    return _reference(INVENTORY_MANIFEST_SCHEMA, raw), raw


def _runtime_document() -> tuple[dict, dict[str, bytes]]:
    components = []
    artifacts: dict[str, bytes] = {}
    for role, module_path in (
            ("primary_receipt_builder", Path(__file__).resolve()),
            ("exact_expression_parser", Path(PARSER.__file__).resolve()),
            ("receipt_contract", Path(CONTRACT.__file__).resolve()),
            ("source_inventory", Path(INVENTORY.__file__).resolve()),
            ("exact_fp_derivation", Path(FP_DERIVATION.__file__).resolve()),
            ("source_semantics", Path(SEMANTICS.__file__).resolve())):
        raw = _read(module_path)
        reference = _reference(
            "anyonwiki-sl2-exact-source-parse-component@v1-candidate", raw,
            media_type="text/x-python")
        _insert(artifacts, reference, raw)
        components.append({"role": role, "reference": reference})
    document = {
        "schema": RUNTIME_SCHEMA,
        "python_implementation": platform.python_implementation(),
        "python_version": ".".join(str(value) for value in sys.version_info[:3]),
        "sympy_version": sympy.__version__,
        "canonicalizer": "autotqft-exact-json@v1",
        "components": components,
        "floating_root_selection_used": False,
        "general_expression_evaluator_used": False,
        "source_truth_authority": False,
        "scientific_authority": False,
        "release_authority": False,
    }
    return document, artifacts


def _approved_alias_definition(
        page_raw: bytes, page_reference: dict,
        fp_document: dict) -> dict[str, dict[str, Any]]:
    rows = fp_document["body"]["fp_dimensions"]
    exact_values = {
        row["object_ordinal"]: FP_DERIVATION._validate_real_root(
            row["exact_value"])
        for row in rows}
    bindings: dict[str, dict[str, Any]] = {}
    offset = 0
    found_indexed = []
    found_lowercase = []
    for line in page_raw.splitlines(keepends=True):
        if line in _INDEXED_FP_DEFINITION_LINES:
            found_indexed.append((offset, offset + len(line)))
        if line == _EXPLICIT_LOWERCASE_FP_DEFINITION:
            found_lowercase.append((offset, offset + len(line)))
        offset += len(line)
    if offset != len(page_raw):
        _reject("page line partition does not recover every byte")
    if len(found_indexed) > 1 or len(found_lowercase) > 1:
        _reject("page repeats an accepted FP alias definition")
    if found_indexed and found_lowercase:
        _reject("page mixes generic and explicit FP alias definitions")
    if found_indexed:
        start, end = found_indexed[0]
        definition = _physical_span(page_reference, page_raw, start, end)
        for ordinal, value in sorted(exact_values.items()):
            bindings["D_" + str(ordinal)] = {
                "object_ordinal": ordinal,
                "value": value,
                "definition_reference": copy.deepcopy(definition),
            }
    elif found_lowercase:
        start, end = found_lowercase[0]
        definition = _physical_span(page_reference, page_raw, start, end)
        for ordinal in (3, 5):
            try:
                value = exact_values[ordinal]
            except KeyError as exc:
                _reject("explicit lowercase FP alias ordinal exceeds rank")
            bindings["d_" + str(ordinal)] = {
                "object_ordinal": ordinal,
                "value": value,
                "definition_reference": copy.deepcopy(definition),
            }
    return bindings


def _prefactor_and_cells(
        block: dict, page_reference: dict, page_raw: bytes,
) -> tuple[
        tuple[str, dict, str], list[list[tuple[str, dict]]], bool,
        list[dict]]:
    source = block["page_s"]
    whole_start = source["span"]["byte_start"]
    whole_end = source["span"]["byte_end_exclusive"]
    whole = page_raw[whole_start:whole_end]
    if (
            whole.decode("utf-8") != source["source_token"] or
            hashlib.sha256(whole).hexdigest() != source["span"]["sha256"]
    ):
        _reject("inventory S token differs from the exact page occurrence")
    arrays = list(_ARRAY.finditer(whole))
    if len(arrays) != 1:
        _reject("S source occurrence lacks one physical array")
    array = arrays[0]
    before = whole[:array.start()]
    stripped_before = before.rstrip()
    wrapper = rb"\left("
    if not stripped_before.endswith(wrapper):
        _reject("S source array lacks its exact opening wrapper")
    wrapper_start = len(stripped_before) - len(wrapper)
    if before[wrapper_start + len(wrapper):].strip():
        _reject("S source wrapper contains unaccounted nonspace bytes")
    factor_start, factor_end = 0, wrapper_start
    while factor_start < factor_end and whole[factor_start:factor_start + 1].isspace():
        factor_start += 1
    while factor_end > factor_start and whole[factor_end - 1:factor_end].isspace():
        factor_end -= 1
    if factor_start == factor_end:
        token = wrapper.decode("ascii")
        prefactor = (
            token,
            _physical_span(
                page_reference, page_raw,
                whole_start + wrapper_start,
                whole_start + wrapper_start + len(wrapper)),
            "IMPLICIT_IDENTITY_ANCHORED_TO_OPENING_WRAPPER")
    else:
        token = whole[factor_start:factor_end].decode("utf-8")
        prefactor = (
            token,
            _physical_span(
                page_reference, page_raw,
                whole_start + factor_start, whole_start + factor_end),
            "EXPLICIT_SOURCE_EXPRESSION")
    suffix = whole[array.end():].strip()
    layout_residuals = []
    if suffix != rb"\right)":
        layout_residuals.append(PARSER._residual(
            "UNSUPPORTED_SOURCE_TOKEN",
            "source S block has an unregistered token at its closing wrapper"))

    content_start = array.start(2)
    content_end = array.end(2)
    while content_start < content_end and whole[
            content_start:content_start + 1].isspace():
        content_start += 1
    while content_end > content_start and whole[
            content_end - 1:content_end].isspace():
        content_end -= 1
    row_delimiter = rb"\\"
    if whole[content_end - len(row_delimiter):content_end] == row_delimiter:
        content_end -= len(row_delimiter)
        while content_end > content_start and whole[
                content_end - 1:content_end].isspace():
            content_end -= 1
    row_ranges = _split_ranges(
        whole, content_start, content_end, row_delimiter)
    cells = [
        _split_ranges(whole, start, end, b"&")
        for start, end in row_ranges]
    observed = [[
        whole[start:end].decode("utf-8") for start, end in row]
        for row in cells]
    if observed != source["source_token_rows"]:
        _reject("physical S cell partition differs from the inventory")
    cell_rows = [[(
        whole[start:end].decode("utf-8"),
        _physical_span(
            page_reference, page_raw,
            whole_start + start, whole_start + end))
        for start, end in row] for row in cells]
    declared_shape_matches = (
        source["declared_array_column_spec"] == "c" * len(cell_rows) and
        all(len(row) == len(cell_rows) for row in cell_rows))
    return prefactor, cell_rows, declared_shape_matches, layout_residuals


def _h_cells(
        vector: dict, rank: int, page_reference: dict,
        page_raw: bytes) -> list[tuple[str, dict]]:
    start = vector["span"]["byte_start"]
    end = vector["span"]["byte_end_exclusive"]
    raw = page_raw[start:end]
    if (
            raw.decode("utf-8") != vector["source_token"] or
            hashlib.sha256(raw).hexdigest() != vector["span"]["sha256"]
    ):
        _reject("inventory h vector differs from its exact page occurrence")
    opening, closing = (rb"\left(", rb"\right)") if rank > 1 else (b"(", b")")
    if not raw.startswith(opening) or not raw.endswith(closing):
        _reject("h vector escaped its rank-dependent source wrapper")
    ranges = _split_ranges(raw, len(opening), len(raw) - len(closing), b",")
    tokens = [raw[a:b].decode("utf-8") for a, b in ranges]
    if tokens != vector["coordinate_tokens"] or len(tokens) != rank:
        _reject("physical h coordinate partition differs from the inventory")
    return [(token, _physical_span(
        page_reference, page_raw, start + a, start + b))
        for token, (a, b) in zip(tokens, ranges)]


def _residuals(*collections: list[dict]) -> list[dict]:
    keyed = {
        CI.canonical_json(row): copy.deepcopy(row)
        for collection in collections for row in collection}
    return [keyed[key] for key in sorted(keyed)]


def _alias_cache_key(
        token: str, aliases: dict[str, dict[str, Any]]) -> tuple:
    selected = sorted(set(re.findall(r"[Dd]_[1-9][0-9]*", token)))
    rows = []
    for alias in selected:
        binding = aliases.get(alias)
        if binding is None:
            rows.append((alias, "UNBOUND"))
            continue
        rows.append((
            alias,
            binding["object_ordinal"],
            CI.canonical_json(PARSER.serialize_exact_value(binding["value"])),
            CI.canonical_json(binding["definition_reference"]),
        ))
    return tuple(rows)


def _parse_cached(
        cache: dict, token: str, span: dict,
        aliases: dict[str, dict[str, Any]],
) -> tuple[dict, dict[str, bytes], Any | None]:
    """Reuse only mathematical parsing; remint every physical span exactly."""
    PARSER._validate_span_for_token(token, span)
    key = (token, _alias_cache_key(token, aliases))
    cached = cache.get(key)
    if cached is None:
        expression, artifacts, value = PARSER.parse_source_expression_evaluated(
            token, span, aliases=aliases)
        template = copy.deepcopy(expression)
        del template["source_span"]
        cache[key] = (template, dict(artifacts), value)
        return expression, artifacts, value
    template, artifacts, value = cached
    expression = copy.deepcopy(template)
    expression["source_span"] = copy.deepcopy(span)
    return expression, dict(artifacts), value


def _parse_h_cached(cache: dict, token: str, span: dict) -> dict:
    PARSER._validate_span_for_token(token, span)
    template = cache.get(token)
    if template is None:
        coordinate = PARSER.parse_h_coordinate(token, span)
        template = copy.deepcopy(coordinate)
        del template["source_span"]
        cache[token] = template
        return coordinate
    coordinate = copy.deepcopy(template)
    coordinate["source_span"] = copy.deepcopy(span)
    return coordinate


def _block_receipt(
        inventory_block: dict, rank: int, page_reference: dict,
        page_raw: bytes, aliases: dict[str, dict[str, Any]],
        artifacts: dict[str, bytes], record_id: str,
        parse_cache: dict, h_cache: dict) -> dict:
    (prefactor_input, cell_rows, declared_shape_matches,
     block_residuals) = _prefactor_and_cells(
         inventory_block, page_reference, page_raw)
    prefactor_token, prefactor_span, origin = prefactor_input
    if origin == "IMPLICIT_IDENTITY_ANCHORED_TO_OPENING_WRAPPER":
        prefactor_expression = {
            "source_token": prefactor_token,
            "source_span": prefactor_span,
            "parse_state": "PARSED_EXACT",
            "postfix_instructions": [{"opcode": "INTEGER", "integer": 1}],
            "exact_value": {"rat": [1, 1]},
        }
        prefactor_value = sympy.Integer(1)
    else:
        prefactor_expression, proof_artifacts, prefactor_value = _parse_cached(
            parse_cache, prefactor_token, prefactor_span, aliases)
        for artifact_id, raw in proof_artifacts.items():
            reference = _reference(PARSER.PROOF_SCHEMA, raw)
            if reference["artifact_id"] != artifact_id:
                _reject("prefactor proof artifact identity is stale")
            _insert(artifacts, reference, raw)
    block_ordinal = inventory_block["block_ordinal"]
    prefactor = {
        "origin": origin,
        "predecessor_occurrence_key": (
            record_id + "/block-%d/global-prefactor" % block_ordinal),
        "expression": prefactor_expression,
    }

    s_coordinates = []
    for row_ordinal, row in enumerate(cell_rows, 1):
        for column_ordinal, (token, span) in enumerate(row, 1):
            expression, proof_artifacts, value = _parse_cached(
                parse_cache, token, span, aliases)
            for artifact_id, raw in proof_artifacts.items():
                reference = _reference(PARSER.PROOF_SCHEMA, raw)
                if reference["artifact_id"] != artifact_id:
                    _reject("cell proof artifact identity is stale")
                _insert(artifacts, reference, raw)
            coordinate = {
                "coordinate_kind": "S",
                "row_ordinal": row_ordinal,
                "column_ordinal": column_ordinal,
                "predecessor_occurrence_key": (
                    record_id + "/block-%d/S/row-%d/column-%d" % (
                        block_ordinal, row_ordinal, column_ordinal)),
                "cell_expression": expression,
            }
            if prefactor_value is not None and value is not None:
                coordinate.update({
                    "s_parse_state": "PARSED_EXACT",
                    "s_postfix_instructions": (
                        copy.deepcopy(prefactor_expression[
                            "postfix_instructions"]) +
                        copy.deepcopy(expression["postfix_instructions"]) +
                        [{"opcode": "MULTIPLY", "arity": 2}]),
                    "s_exact_value": PARSER.serialize_exact_value(
                        prefactor_value * value),
                })
            else:
                coordinate.update({
                    "s_parse_state": "TYPED_UNRESOLVED",
                    "s_residuals": _residuals(
                        prefactor_expression.get("residuals", []),
                        expression.get("residuals", [])),
                })
            s_coordinates.append(coordinate)

    h_vectors = []
    for vector in inventory_block["page_h_vectors"]:
        pair_ordinal = vector["pair_ordinal_within_block"]
        coordinates = []
        for coordinate_ordinal, (token, span) in enumerate(
                _h_cells(vector, rank, page_reference, page_raw), 1):
            coordinate = _parse_h_cached(h_cache, token, span)
            coordinate.update({
                "coordinate_kind": "H",
                "pair_ordinal_within_block": pair_ordinal,
                "coordinate_ordinal": coordinate_ordinal,
                "predecessor_occurrence_key": (
                    record_id + "/block-%d/h-pair-%d/coordinate-%d" % (
                        block_ordinal, pair_ordinal, coordinate_ordinal)),
            })
            coordinates.append(coordinate)
        h_vectors.append({
            "pair_ordinal_within_block": pair_ordinal,
            "coordinates": coordinates,
        })

    if not declared_shape_matches:
        block_residuals.append(PARSER._residual(
            "DECLARED_PHYSICAL_SHAPE_MISMATCH",
            "declared S array columns differ from the physical rank square"))
    block_residuals = _residuals(block_residuals)
    exact = (
        declared_shape_matches and
        prefactor_expression["parse_state"] == "PARSED_EXACT" and
        all(row["s_parse_state"] == "PARSED_EXACT" for row in s_coordinates) and
        all(row["parse_state"] == "PARSED_EXACT"
            for vector in h_vectors for row in vector["coordinates"]) and
        not block_residuals)
    return {
        "block_ordinal": block_ordinal,
        "source_block_id": inventory_block["source_block_id"],
        "block_state": "PARSED_EXACT" if exact else "TYPED_UNRESOLVED",
        "declared_shape_matches_physical_shape": declared_shape_matches,
        "global_prefactor": prefactor,
        "s_coordinates": s_coordinates,
        "h_vectors": h_vectors,
        "residuals": block_residuals,
    }


def _counts(blocks: list[dict]) -> dict[str, int]:
    s_coordinates = [row for block in blocks for row in block["s_coordinates"]]
    h_vectors = [row for block in blocks for row in block["h_vectors"]]
    h_coordinates = [row for vector in h_vectors for row in vector["coordinates"]]
    prefactors = [block["global_prefactor"]["expression"] for block in blocks]
    all_coordinates = s_coordinates + h_coordinates
    return {
        "block_count": len(blocks),
        "s_coordinate_count": len(s_coordinates),
        "h_vector_count": len(h_vectors),
        "h_coordinate_count": len(h_coordinates),
        "parsed_exact_coordinate_count": sum(
            row.get("s_parse_state", row.get("parse_state")) == "PARSED_EXACT"
            for row in all_coordinates),
        "typed_unresolved_coordinate_count": sum(
            row.get("s_parse_state", row.get("parse_state")) == "TYPED_UNRESOLVED"
            for row in all_coordinates),
        "parsed_exact_s_cell_count": sum(
            row["cell_expression"]["parse_state"] == "PARSED_EXACT"
            for row in s_coordinates),
        "typed_unresolved_s_cell_count": sum(
            row["cell_expression"]["parse_state"] == "TYPED_UNRESOLVED"
            for row in s_coordinates),
        "parsed_exact_global_prefactor_count": sum(
            row["parse_state"] == "PARSED_EXACT" for row in prefactors),
        "typed_unresolved_global_prefactor_count": sum(
            row["parse_state"] == "TYPED_UNRESOLVED" for row in prefactors),
    }


def _recursive_closure(document: dict, artifacts: dict[str, bytes]) -> None:
    references: dict[str, dict] = {}
    pending = list(_artifact_references(document))
    while pending:
        reference = pending.pop()
        artifact_id = reference["artifact_id"]
        prior = references.get(artifact_id)
        if prior is not None:
            if prior != reference:
                _reject("one closure identity aliases unequal metadata")
            continue
        references[artifact_id] = copy.deepcopy(reference)
        try:
            raw = artifacts[artifact_id]
        except KeyError as exc:
            raise AnyonWikiSL2PrimaryProfileOperationalUnavailable(
                "primary exact-parse closure is incomplete") from exc
        if _reference(
                reference["artifact_schema"], raw,
                media_type=reference["media_type"]) != reference:
            _reject("primary exact-parse artifact bytes differ from their reference")
        if reference["media_type"] == "application/json":
            nested = _exact_json(raw, reference["artifact_schema"])
            pending.extend(_artifact_references(nested))
    if set(references) != set(artifacts):
        _reject("primary exact-parse closure contains an unreferenced artifact")


class AnyonWikiSL2PrimaryParseCandidate:
    """Immutable primary receipt plus its complete process-local byte closure."""

    __slots__ = ("_receipt_raw", "_artifacts")

    def __init__(
            self, receipt: dict, artifacts: dict[str, bytes], *,
            _factory_token: object | None = None):
        if _factory_token is not _CANDIDATE_FACTORY_TOKEN:
            _reject(
                "primary parse candidates can only be minted by the "
                "authenticated primary session")
        CONTRACT.validate_receipt(receipt)
        if receipt["body"]["parser_role"] != "PRIMARY_PYTHON":
            _reject("primary candidate carries a non-primary parser role")
        self._receipt_raw = CI.canonical_bytes(receipt)
        self._artifacts = {key: bytes(value) for key, value in artifacts.items()}
        _recursive_closure(receipt, self._artifacts)

    @property
    def receipt(self) -> dict:
        return _exact_json(self._receipt_raw, "primary exact-parse receipt")

    @property
    def receipt_raw(self) -> bytes:
        return bytes(self._receipt_raw)

    def artifact_closure(self) -> dict[str, bytes]:
        return {key: bytes(value) for key, value in self._artifacts.items()}


class AnyonWikiSL2PrimaryParseSession:
    """Build authenticated primary parse receipts from one pinned source lane."""

    __slots__ = (
        "_inventory", "_root", "_semantic", "_semantic_raw",
        "_parse_cache", "_h_cache")

    def __init__(
            self, universe: dict, *, root: str, artifact_root: str,
            source_registry: dict):
        self._inventory = INVENTORY.AnyonWikiSL2InventorySession(
            universe, root=root, artifact_root=artifact_root,
            source_registry=source_registry)
        try:
            self._root = Path(root).resolve(strict=True)
        except OSError as exc:
            raise AnyonWikiSL2PrimaryProfileOperationalUnavailable(
                "configured AnyonWiki root is unavailable") from exc
        self._semantic = SEMANTICS.load_profile()
        SEMANTICS.validate_repository_binding(self._semantic)
        SEMANTICS.validate_source_binding(self._semantic, self._root)
        self._semantic_raw = _read(SEMANTICS.PROFILE_PATH)
        self._parse_cache: dict = {}
        self._h_cache: dict = {}

    def supported_record_ids(self) -> tuple[str, ...]:
        return self._inventory.supported_record_ids()

    def _source_file(self, relative: str) -> bytes:
        path = self._root.joinpath(*relative.split("/"))
        try:
            resolved = path.resolve(strict=True)
        except FileNotFoundError as exc:
            raise AnyonWikiSL2PrimaryProfileOperationalUnavailable(
                "required source file is unavailable: " + relative) from exc
        except OSError as exc:
            raise AnyonWikiSL2PrimaryProfileOperationalUnavailable(
                "required source file cannot be resolved: " + relative) from exc
        if resolved != path or self._root not in resolved.parents:
            _reject("required source file is symlinked or escapes its root")
        return _read(resolved)

    def build(self, record_id: str) -> AnyonWikiSL2PrimaryParseCandidate:
        inventory_candidate = self._inventory.build(record_id)
        inventory, profile_raw, inventory_artifacts, inventory_reference, _raw = (
            _inventory_inputs(inventory_candidate))
        page_reference, page_raw = _page_reference(
            inventory, inventory_artifacts)
        ring = inventory["ring_source_key"]
        multtab_raw = self._source_file(
            "data/FusionRings/%s/multtab.csv" % ring)
        multtab_reference = _reference(
            "anyonwiki-multtab-source-occurrence@v1-candidate",
            multtab_raw, media_type="text/csv")
        fp_document = FP_DERIVATION.build(
            ring=ring, page_raw=page_raw, multtab_raw=multtab_raw,
            page_source_artifact=page_reference,
            multtab_source_artifact=multtab_reference)
        fp_reference, fp_raw = FP_DERIVATION.artifact(fp_document)

        artifacts = dict(inventory_artifacts)
        _insert(artifacts, inventory_reference, profile_raw)
        inventory_manifest_reference, inventory_manifest_raw = (
            _inventory_manifest(
                inventory_reference, inventory_candidate.profile,
                inventory_artifacts))
        _insert(artifacts, inventory_manifest_reference, inventory_manifest_raw)
        semantic_reference = _reference(
            self._semantic["schema"], self._semantic_raw)
        _insert(artifacts, semantic_reference, self._semantic_raw)
        _insert(artifacts, fp_reference, fp_raw)
        _insert(artifacts, page_reference, page_raw)
        _insert(artifacts, multtab_reference, multtab_raw)

        runtime, runtime_artifacts = _runtime_document()
        for artifact_id, raw in runtime_artifacts.items():
            prior = artifacts.get(artifact_id)
            if prior is not None and prior != raw:
                _reject("runtime component aliases unequal predecessor bytes")
            artifacts[artifact_id] = raw
        runtime_raw = CI.canonical_bytes(runtime)
        runtime_reference = _reference(RUNTIME_SCHEMA, runtime_raw)
        _insert(artifacts, runtime_reference, runtime_raw)
        parser_raw = _read(Path(__file__).resolve())
        parser_reference = _reference(
            "anyonwiki-sl2-exact-source-parse-component@v1-candidate",
            parser_raw, media_type="text/x-python")
        _insert(artifacts, parser_reference, parser_raw)

        aliases = _approved_alias_definition(
            page_raw, page_reference, fp_document)
        blocks = [
            _block_receipt(
                block, inventory["rank"], page_reference, page_raw,
                aliases, artifacts, record_id,
                self._parse_cache, self._h_cache)
            for block in inventory["blocks"]]
        body = {
            "authority": CONTRACT.AUTHORITY,
            "parser_role": "PRIMARY_PYTHON",
            "source_id": "anyonwiki",
            "source_record_id": record_id,
            "ring_source_key": ring,
            "rank": inventory["rank"],
            "bindings": {
                "source_inventory_profile": inventory_reference,
                "source_inventory_closure_manifest": (
                    inventory_manifest_reference),
                "semantic_profile": semantic_reference,
                "exact_based_ring_fp_derivation": fp_reference,
                "parser_component": parser_reference,
                "runtime_manifest": runtime_reference,
            },
            "blocks": blocks,
            "counts": _counts(blocks),
            "authority_boundaries": copy.deepcopy(CONTRACT._FALSE_BOUNDARIES),
        }
        receipt = CONTRACT.mint_receipt(body)
        return AnyonWikiSL2PrimaryParseCandidate(
            receipt, artifacts, _factory_token=_CANDIDATE_FACTORY_TOKEN)
