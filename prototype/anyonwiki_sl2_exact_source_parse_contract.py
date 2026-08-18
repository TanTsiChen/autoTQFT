#!/usr/bin/env python3
"""Fail-closed contract for one exact AnyonWiki ``S+h`` source parse.

This module validates the content and accounting of a candidate parser receipt.
It does not parse a source token, validate the resulting modular datum, compare
a product category, or grant source/error/disposition authority.  The primary
Python and independent Julia/Nemo implementations must both satisfy this
contract while reconstructing the mathematical projection independently.
"""

from __future__ import annotations

import functools
import hashlib
import json
import math
import re
from pathlib import Path
from typing import Any

import jsonschema
import sympy

import canonical_identity as CI
import db_schema as DBS
import external_record_native_claim_profile as NATIVE


HERE = Path(__file__).resolve().parent
SCHEMA_PATH = (
    HERE / "schemas" /
    "anyonwiki_sl2_exact_source_parse_v1_candidate.schema.json"
)

SCHEMA = "anyonwiki-sl2-exact-source-parse@v1-candidate"
RECEIPT_PREFIX = "anyonwiki-sl2-exact-source-parse-sha256:"
AUTHORITY = (
    "exact_source_parse_candidate_only_no_source_truth_no_source_validity_no_"
    "reproduction_no_mapping_no_equivalence_no_error_no_disposition_no_"
    "admission_no_release_no_writer_no_product_no_union"
)

_FALSE_BOUNDARIES = {
    "source_value_truth_authority": False,
    "source_correctness_authority": False,
    "source_datum_validity_result_authority": False,
    "blind_product_reproduction_authority": False,
    "category_mapping_authority": False,
    "category_equivalence_authority": False,
    "compatible_mapping_fibre_authority": False,
    "external_error_authority": False,
    "record_disposition_authority": False,
    "admission_authority": False,
    "release_authority": False,
    "writer_authority": False,
    "product_authority": False,
    "novelty_authority": False,
    "census_authority": False,
    "genesis_authority": False,
    "union_authority": False,
}
_ARTIFACT_ID = re.compile(
    r"^external-native-artifact-sha256-[0-9a-f]{64}$")
_SHA256 = re.compile(r"^[0-9a-f]{64}$")

_PUSH_OPS = {
    "INTEGER",
    "CONSTANT_I",
    "CONSTANT_PHI",
    "SIN_PI_RATIONAL",
    "COS_PI_RATIONAL",
    "EXP_I_PI_RATIONAL",
    "SOURCE_ROOT",
    "FP_DIMENSION_ALIAS",
}
_UNARY_OPS = {
    "NEGATE",
    "INTEGER_POWER",
    "NONNEGATIVE_SQUARE_ROOT",
    "NONNEGATIVE_POWER_2_OVER_3",
}
_BINARY_OPS = {"DIVIDE"}
_VARIADIC_OPS = {"ADD", "MULTIPLY"}

_INSTRUCTION_FIELDS = {
    "INTEGER": {"opcode", "integer"},
    "CONSTANT_I": {"opcode"},
    "CONSTANT_PHI": {"opcode"},
    "ADD": {"opcode", "arity"},
    "MULTIPLY": {"opcode", "arity"},
    "NEGATE": {"opcode"},
    "DIVIDE": {"opcode"},
    "INTEGER_POWER": {"opcode", "exponent"},
    "NONNEGATIVE_SQUARE_ROOT": {
        "opcode", "proof_route", "proof_artifact"},
    "NONNEGATIVE_POWER_2_OVER_3": {
        "opcode", "proof_route", "proof_artifact"},
    "SIN_PI_RATIONAL": {"opcode", "numerator", "denominator"},
    "COS_PI_RATIONAL": {"opcode", "numerator", "denominator"},
    "EXP_I_PI_RATIONAL": {"opcode", "numerator", "denominator"},
    "SOURCE_ROOT": {
        "opcode", "polynomial_coefficients", "source_index",
        "source_order_state", "source_to_canonical_root_index",
        "canonical_value"},
    "FP_DIMENSION_ALIAS": {
        "opcode", "alias", "object_ordinal", "definition_reference",
        "canonical_value"},
}


class AnyonWikiSL2ExactParseRejected(ValueError):
    """The parser receipt, envelope, or exact accounting is malformed."""


class AnyonWikiSL2ExactParseOperationalUnavailable(RuntimeError):
    """Required contract bytes are unavailable; no scientific verdict follows."""


class AnyonWikiSL2ExactParseDisagreement(RuntimeError):
    """Primary and independent parses differ; neither result gains authority."""


def _reject(message: str) -> None:
    raise AnyonWikiSL2ExactParseRejected(message)


def _is_int(value: Any) -> bool:
    return type(value) is int


def _copy_exact(value: Any) -> Any:
    return CI.loads_exact_json(CI.canonical_json(value))


@functools.lru_cache(maxsize=1)
def _schema() -> dict[str, Any]:
    try:
        raw = SCHEMA_PATH.read_bytes()
    except OSError as exc:
        raise AnyonWikiSL2ExactParseOperationalUnavailable(
            "exact source-parse schema is unavailable") from exc
    try:
        value = json.loads(raw)
        jsonschema.Draft202012Validator.check_schema(value)
    except (UnicodeDecodeError, json.JSONDecodeError,
            jsonschema.exceptions.SchemaError) as exc:
        _reject("exact source-parse schema is malformed")
    return value


def _validate_artifact_reference(reference: dict[str, Any]) -> None:
    try:
        NATIVE._validate_artifact_reference(reference)
    except NATIVE.NativeClaimProfileRejected as exc:
        raise AnyonWikiSL2ExactParseRejected(
            "parse receipt contains an invalid artifact reference") from exc


def _validate_rational(value: dict[str, Any]) -> None:
    if not isinstance(value, dict) or set(value) != {"rat"}:
        _reject("exact rational has an unknown field set")
    pair = value["rat"]
    if (
        not isinstance(pair, list) or len(pair) != 2 or
        not all(_is_int(entry) for entry in pair) or pair[1] <= 0 or
        math.gcd(abs(pair[0]), pair[1]) != 1
    ):
        _reject("exact rational is not reduced with positive denominator")


def _validate_algnum(value: dict[str, Any]) -> None:
    if not isinstance(value, dict):
        _reject("exact algebraic value is not an object")
    if set(value) == {"rat"}:
        _validate_rational(value)
        return
    if set(value) != {"coeffs", "root_order", "root_index"}:
        _reject("exact algebraic value has an unknown field set")
    coefficients = value["coeffs"]
    if (
        not isinstance(coefficients, list) or len(coefficients) < 3 or
        not all(_is_int(entry) for entry in coefficients) or
        coefficients[-1] <= 0 or
        functools.reduce(
            math.gcd, (abs(entry) for entry in coefficients), 0) != 1 or
        value["root_order"] != "real_imag_lex_exact@v1" or
        not _is_int(value["root_index"]) or
        not 1 <= value["root_index"] <= len(coefficients) - 1 or
        not DBS._is_irreducible_integer_polynomial(tuple(coefficients))
    ):
        _reject("exact algebraic value is not one canonical irreducible root")


def _validate_h_value(value: dict[str, Any]) -> None:
    if not isinstance(value, dict) or set(value) != {
        "numerator", "denominator", "normalization"}:
        _reject("h value has an unknown exact field set")
    numerator = value["numerator"]
    denominator = value["denominator"]
    if (
        not _is_int(numerator) or not _is_int(denominator) or
        denominator <= 0 or not 0 <= numerator < denominator or
        math.gcd(numerator, denominator) != 1 or
        value["normalization"] != "unique_representative_in_[0,1)@v1"
    ):
        _reject("h value is not the reduced canonical representative in Q/Z")


def _validate_span(span: dict[str, Any]) -> None:
    if not isinstance(span, dict):
        _reject("source span reference is not an object")
    start = span.get("byte_start")
    end = span.get("byte_end_exclusive")
    count = span.get("byte_count")
    if (
        not _is_int(start) or not _is_int(end) or not _is_int(count) or
        start < 0 or end <= start or count != end - start or
        not isinstance(span.get("source_artifact_id"), str) or
        _ARTIFACT_ID.fullmatch(span["source_artifact_id"]) is None or
        not isinstance(span.get("sha256"), str) or
        _SHA256.fullmatch(span["sha256"]) is None
    ):
        _reject("source span arithmetic is stale")


def _primitive_integral_polynomial(coefficients: Any) -> tuple[int, ...]:
    if (
        not isinstance(coefficients, list) or len(coefficients) < 2 or
        not all(_is_int(entry) for entry in coefficients) or
        coefficients[-1] <= 0 or
        functools.reduce(
            math.gcd, (abs(entry) for entry in coefficients), 0) != 1
    ):
        _reject("source Root polynomial is not primitive integral with positive lead")
    polynomial = tuple(coefficients)
    if not DBS._is_irreducible_integer_polynomial(polynomial):
        _reject("source Root polynomial is not irreducible")
    return polynomial


@functools.lru_cache(maxsize=None)
def _root_shape(coefficients: tuple[int, ...]) -> tuple[int, int]:
    variable = sympy.Symbol("x")
    polynomial = sympy.Poly(
        list(reversed(coefficients)), variable, domain=sympy.ZZ)
    if polynomial.sqf_part() != polynomial:
        _reject("source Root polynomial is not square-free")
    try:
        real_count = int(polynomial.count_roots(-sympy.oo, sympy.oo))
    except (NotImplementedError, sympy.PolynomialError, ValueError) as exc:
        _reject("exact real-root count is unavailable")
    nonreal_count = polynomial.degree() - real_count
    if nonreal_count < 0 or nonreal_count % 2:
        _reject("source Root polynomial has invalid exact root accounting")
    return real_count, nonreal_count // 2


def _validate_instruction(instruction: dict[str, Any]) -> tuple[str, int]:
    if not isinstance(instruction, dict):
        _reject("postfix instruction is not an object")
    opcode = instruction.get("opcode")
    if opcode not in _INSTRUCTION_FIELDS or set(instruction) != (
            _INSTRUCTION_FIELDS[opcode]):
        _reject("postfix instruction has the wrong exact field set")

    if opcode in {"SIN_PI_RATIONAL", "COS_PI_RATIONAL",
                  "EXP_I_PI_RATIONAL"}:
        if (
            not _is_int(instruction["numerator"]) or
            not _is_int(instruction["denominator"]) or
            instruction["denominator"] <= 0 or
            math.gcd(abs(instruction["numerator"]),
                     instruction["denominator"]) != 1
        ):
            _reject("rational-angle instruction is not reduced")
    elif opcode == "INTEGER" and not _is_int(instruction["integer"]):
        _reject("integer instruction contains a Boolean or noninteger")
    elif opcode in _VARIADIC_OPS and (
            not _is_int(instruction["arity"]) or instruction["arity"] < 2):
        _reject("variadic arithmetic instruction has invalid arity")
    elif opcode == "INTEGER_POWER" and not _is_int(instruction["exponent"]):
        _reject("integer-power instruction has a noninteger exponent")
    elif opcode in {
            "NONNEGATIVE_SQUARE_ROOT", "NONNEGATIVE_POWER_2_OVER_3"}:
        _validate_artifact_reference(instruction["proof_artifact"])
    elif opcode == "FP_DIMENSION_ALIAS":
        _validate_algnum(instruction["canonical_value"])
        _validate_span(instruction["definition_reference"])
        ordinal = instruction["object_ordinal"]
        if (
            not _is_int(ordinal) or ordinal < 1 or
            instruction["alias"] not in {"D_" + str(ordinal), "d_" + str(ordinal)}
        ):
            _reject("FP alias has an invalid object ordinal")
    elif opcode == "SOURCE_ROOT":
        polynomial = _primitive_integral_polynomial(
            instruction["polynomial_coefficients"])
        degree = len(polynomial) - 1
        if (
            not _is_int(instruction["source_index"]) or
            not 1 <= instruction["source_index"] <= degree or
            not _is_int(instruction["source_to_canonical_root_index"]) or
            not 1 <= instruction["source_to_canonical_root_index"] <= degree
        ):
            _reject("source Root index is out of range")
        _validate_algnum(instruction["canonical_value"])
        canonical = instruction["canonical_value"]
        if set(canonical) != {"coeffs", "root_order", "root_index"} or tuple(
                canonical["coeffs"]) != polynomial or canonical[
                    "root_index"] != instruction[
                        "source_to_canonical_root_index"]:
            _reject("source Root translation is detached from its exact polynomial")
        real_count, complex_pair_count = _root_shape(polynomial)
        expected_state = (
            "EXACT_ALL_REAL" if real_count == degree else
            "EXACT_SINGLE_COMPLEX_CONJUGATE_PAIR"
            if complex_pair_count == 1 else
            "UNRESOLVED_MULTIPLE_COMPLEX_CONJUGATE_PAIRS")
        if instruction["source_order_state"] != expected_state:
            _reject("source Root order state differs from exact root accounting")
        if expected_state == "UNRESOLVED_MULTIPLE_COMPLEX_CONJUGATE_PAIRS":
            _reject("an exact coordinate used an underdetermined source Root order")

    if opcode in _PUSH_OPS:
        return opcode, 1
    if opcode in _UNARY_OPS:
        return opcode, 0
    if opcode in _BINARY_OPS:
        return opcode, -1
    return opcode, 1 - instruction["arity"]


def _validate_postfix(instructions: list[dict[str, Any]]) -> None:
    if not isinstance(instructions, list) or not instructions:
        _reject("exact coordinate lacks a postfix expression")
    depth = 0
    for instruction in instructions:
        opcode, delta = _validate_instruction(instruction)
        required = (
            1 if opcode in _UNARY_OPS else
            2 if opcode in _BINARY_OPS else
            instruction["arity"] if opcode in _VARIADIC_OPS else 0)
        if depth < required:
            _reject("postfix expression consumes an absent operand")
        depth += delta
    if depth != 1:
        _reject("postfix expression does not leave exactly one value")


def _validate_residuals(residuals: Any) -> None:
    if not isinstance(residuals, list) or not residuals:
        _reject("typed unresolved coordinate lacks one explicit residual")
    keys = []
    for residual in residuals:
        if (
            not isinstance(residual, dict) or
            residual.get("verdict_consequence") !=
                "TYPED_UNRESOLVED_NO_SOURCE_FALSE_NO_ERROR_NO_DISPOSITION"
        ):
            _reject("parse residual collapses or omits its nonverdict boundary")
        keys.append(CI.canonical_json(residual))
    if keys != sorted(set(keys)):
        _reject("parse residuals are repeated or not canonical-order unique")


def _validate_source_expression(expression: dict[str, Any]) -> str:
    _validate_span(expression["source_span"])
    token = expression["source_token"]
    if not isinstance(token, str) or not token:
        _reject("source expression token is empty")
    if expression["source_span"]["sha256"] != hashlib.sha256(
            token.encode("utf-8")).hexdigest():
        _reject("source expression token differs from its exact span digest")
    if expression["parse_state"] == "PARSED_EXACT":
        _validate_postfix(expression["postfix_instructions"])
        _validate_algnum(expression["exact_value"])
    else:
        _validate_residuals(expression["residuals"])
    return expression["parse_state"]


def _validate_global_prefactor(
        prefactor: dict[str, Any]) -> tuple[dict[str, Any], str]:
    expression = prefactor["expression"]
    state = _validate_source_expression(expression)
    if prefactor["origin"] == (
            "IMPLICIT_IDENTITY_ANCHORED_TO_OPENING_WRAPPER"):
        if (
                state != "PARSED_EXACT" or
                expression["source_token"] != r"\left(" or
                expression["postfix_instructions"] != [
                    {"opcode": "INTEGER", "integer": 1}] or
                expression["exact_value"] != {"rat": [1, 1]}
        ):
            _reject("implicit global prefactor is not the wrapper-anchored identity")
    elif expression["source_token"] == r"\left(":
        _reject("bare matrix wrapper was mislabeled as an explicit prefactor")
    return expression, state


def _validate_s_coordinate(
        coordinate: dict[str, Any], prefactor_expression: dict[str, Any]) -> str:
    if coordinate["coordinate_kind"] != "S":
        _reject("S coordinate kind differs from its containing field")
    cell = coordinate["cell_expression"]
    cell_state = _validate_source_expression(cell)
    s_state = coordinate["s_parse_state"]
    inputs_exact = (
        prefactor_expression["parse_state"] == "PARSED_EXACT" and
        cell_state == "PARSED_EXACT")
    if s_state == "PARSED_EXACT":
        if not inputs_exact:
            _reject("full S value is exact while prefactor or cell is unresolved")
        _validate_postfix(coordinate["s_postfix_instructions"])
        _validate_algnum(coordinate["s_exact_value"])
        expected_postfix = (
            prefactor_expression["postfix_instructions"] +
            cell["postfix_instructions"] +
            [{"opcode": "MULTIPLY", "arity": 2}])
        if coordinate["s_postfix_instructions"] != expected_postfix:
            _reject("full S postfix is not prefactor times the physical cell")
    else:
        _validate_residuals(coordinate["s_residuals"])
        if inputs_exact:
            _reject("full S value is unresolved despite two exact factors")
    return cell_state


def _validate_h_coordinate(coordinate: dict[str, Any]) -> None:
    if coordinate["coordinate_kind"] != "H":
        _reject("h coordinate kind differs from its containing field")
    _validate_span(coordinate["source_span"])
    token = coordinate["source_token"]
    if not isinstance(token, str) or not token:
        _reject("source h token is empty")
    if coordinate["source_span"]["sha256"] != hashlib.sha256(
            token.encode("utf-8")).hexdigest():
        _reject("source h token differs from its exact span digest")
    if coordinate["parse_state"] == "PARSED_EXACT":
        _validate_h_value(coordinate["exact_value"])
    else:
        _validate_residuals(coordinate["residuals"])


def _register_physical_occurrence(
        key: str, span: dict[str, Any], occurrence_keys: set[str],
        intervals: dict[str, list[tuple[int, int]]]) -> None:
    if key in occurrence_keys:
        _reject("source expression occurrence key is reused")
    occurrence_keys.add(key)
    artifact_id = span["source_artifact_id"]
    start = span["byte_start"]
    end = span["byte_end_exclusive"]
    for other_start, other_end in intervals.setdefault(artifact_id, []):
        if max(start, other_start) < min(end, other_end):
            _reject("physical source-expression spans overlap")
    intervals[artifact_id].append((start, end))


def mathematical_projection(body: dict[str, Any]) -> dict[str, Any]:
    """Projection that primary and independent implementations must match."""
    return _copy_exact({
        "source_id": body["source_id"],
        "source_record_id": body["source_record_id"],
        "ring_source_key": body["ring_source_key"],
        "rank": body["rank"],
        "source_inventory_profile": body["bindings"][
            "source_inventory_profile"],
        "source_inventory_closure_manifest": body["bindings"][
            "source_inventory_closure_manifest"],
        "semantic_profile": body["bindings"]["semantic_profile"],
        "exact_based_ring_fp_derivation": body["bindings"][
            "exact_based_ring_fp_derivation"],
        "blocks": body["blocks"],
        "counts": body["counts"],
        "authority_boundaries": body["authority_boundaries"],
    })


def _projection_digest(body: dict[str, Any]) -> str:
    return hashlib.sha256(CI.canonical_bytes(
        mathematical_projection(body))).hexdigest()


def receipt_id(body: dict[str, Any]) -> str:
    return RECEIPT_PREFIX + hashlib.sha256(
        CI.canonical_bytes(body)).hexdigest()


def validate_receipt(document: dict[str, Any]) -> None:
    try:
        jsonschema.Draft202012Validator(_schema()).validate(document)
    except jsonschema.exceptions.ValidationError as exc:
        _reject("exact source-parse receipt violates schema: " + exc.message)
    if document["receipt_id"] != receipt_id(document["body"]):
        _reject("exact source-parse receipt ID does not bind its body")

    body = document["body"]
    if body["authority"] != AUTHORITY or body["authority_boundaries"] != (
            _FALSE_BOUNDARIES):
        _reject("exact source-parse receipt changed its authority ceiling")
    for reference in body["bindings"].values():
        _validate_artifact_reference(reference)
    rank = body["rank"]
    if not _is_int(rank) or rank < 1 or body["source_record_id"] != (
            "anyonwiki:based-ring:" + body["ring_source_key"]):
        _reject("exact source parse is detached from its based-ring record")

    blocks = body["blocks"]
    if [row["block_ordinal"] for row in blocks] != list(
            range(1, len(blocks) + 1)):
        _reject("parse blocks are not in complete contiguous source order")
    source_block_ids = [row["source_block_id"] for row in blocks]
    if len(source_block_ids) != len(set(source_block_ids)):
        _reject("parse blocks repeat a source block identity")

    s_count = h_vector_count = h_count = exact_count = unresolved_count = 0
    exact_cells = unresolved_cells = exact_prefactors = unresolved_prefactors = 0
    occurrence_keys = set()
    physical_intervals: dict[str, list[tuple[int, int]]] = {}
    for block in blocks:
        prefactor = block["global_prefactor"]
        prefactor_expression, prefactor_state = _validate_global_prefactor(
            prefactor)
        exact_prefactors += prefactor_state == "PARSED_EXACT"
        unresolved_prefactors += prefactor_state == "TYPED_UNRESOLVED"
        _register_physical_occurrence(
            prefactor["predecessor_occurrence_key"],
            prefactor_expression["source_span"], occurrence_keys,
            physical_intervals)
        s_coordinates = block["s_coordinates"]
        expected_s = [
            (row, column) for row in range(1, rank + 1)
            for column in range(1, rank + 1)]
        actual_s = [
            (row["row_ordinal"], row["column_ordinal"])
            for row in s_coordinates]
        if actual_s != expected_s:
            _reject("S coordinate projection is not complete row-major rank square")
        s_count += len(s_coordinates)
        for coordinate in s_coordinates:
            cell_state = _validate_s_coordinate(
                coordinate, prefactor_expression)
            exact_cells += cell_state == "PARSED_EXACT"
            unresolved_cells += cell_state == "TYPED_UNRESOLVED"
            exact_count += coordinate["s_parse_state"] == "PARSED_EXACT"
            unresolved_count += coordinate[
                "s_parse_state"] == "TYPED_UNRESOLVED"
            _register_physical_occurrence(
                coordinate["predecessor_occurrence_key"],
                coordinate["cell_expression"]["source_span"], occurrence_keys,
                physical_intervals)

        vectors = block["h_vectors"]
        if [row["pair_ordinal_within_block"] for row in vectors] != list(
                range(1, len(vectors) + 1)):
            _reject("h vectors are not in complete contiguous source order")
        h_vector_count += len(vectors)
        for vector in vectors:
            coordinates = vector["coordinates"]
            if (
                [row["coordinate_ordinal"] for row in coordinates] !=
                    list(range(1, rank + 1)) or
                any(row["pair_ordinal_within_block"] !=
                    vector["pair_ordinal_within_block"]
                    for row in coordinates)
            ):
                _reject("h coordinate projection is not one complete rank vector")
            h_count += len(coordinates)
            for coordinate in coordinates:
                _validate_h_coordinate(coordinate)
                _register_physical_occurrence(
                    coordinate["predecessor_occurrence_key"],
                    coordinate["source_span"], occurrence_keys,
                    physical_intervals)
                exact_count += coordinate["parse_state"] == "PARSED_EXACT"
                unresolved_count += coordinate[
                    "parse_state"] == "TYPED_UNRESOLVED"

        exact_block = (
            block["declared_shape_matches_physical_shape"] and
            prefactor_state == "PARSED_EXACT" and
            all(row["s_parse_state"] == "PARSED_EXACT"
                for row in s_coordinates) and
            all(row["parse_state"] == "PARSED_EXACT"
                for vector in vectors for row in vector["coordinates"]) and
            not block["residuals"])
        if block["block_state"] != (
                "PARSED_EXACT" if exact_block else "TYPED_UNRESOLVED"):
            _reject("whole-block state does not follow every coordinate and shape")
        if block["residuals"]:
            _validate_residuals(block["residuals"])

    expected_counts = {
        "block_count": len(blocks),
        "s_coordinate_count": s_count,
        "h_vector_count": h_vector_count,
        "h_coordinate_count": h_count,
        "parsed_exact_coordinate_count": exact_count,
        "typed_unresolved_coordinate_count": unresolved_count,
        "parsed_exact_s_cell_count": exact_cells,
        "typed_unresolved_s_cell_count": unresolved_cells,
        "parsed_exact_global_prefactor_count": exact_prefactors,
        "typed_unresolved_global_prefactor_count": unresolved_prefactors,
    }
    if body["counts"] != expected_counts or any(
            not _is_int(value) for value in body["counts"].values()):
        _reject("exact source-parse count accounting is stale")
    if body["projection_sha256"] != _projection_digest(body):
        _reject("mathematical projection digest is stale")


def mint_receipt(body: dict[str, Any]) -> dict[str, Any]:
    candidate = _copy_exact(body)
    candidate["projection_sha256"] = _projection_digest(candidate)
    document = {
        "schema": SCHEMA,
        "receipt_id": receipt_id(candidate),
        "body": candidate,
    }
    validate_receipt(document)
    return document


def validate_primary_independent_pair(
        primary: dict[str, Any], independent: dict[str, Any]) -> dict[str, Any]:
    """Require exact mathematical agreement without granting source truth."""
    validate_receipt(primary)
    validate_receipt(independent)
    if (
        primary["body"]["parser_role"] != "PRIMARY_PYTHON" or
        independent["body"]["parser_role"] != "INDEPENDENT_JULIA_NEMO"
    ):
        _reject("parse pair does not contain one primary and one independent role")
    for key in (
            "source_inventory_profile", "source_inventory_closure_manifest",
            "semantic_profile", "exact_based_ring_fp_derivation"):
        if primary["body"]["bindings"][key] != independent["body"][
                "bindings"][key]:
            raise AnyonWikiSL2ExactParseDisagreement(
                "primary and independent parse use different scientific inputs")
    if (
        primary["body"]["projection_sha256"] !=
            independent["body"]["projection_sha256"] or
        mathematical_projection(primary["body"]) !=
            mathematical_projection(independent["body"])
    ):
        raise AnyonWikiSL2ExactParseDisagreement(
            "primary and independent mathematical source projections differ")
    return {
        "result_kind": "PROCESS_LOCAL_EXACT_SOURCE_PARSE_JOIN",
        "source_record_id": primary["body"]["source_record_id"],
        "primary_receipt_id": primary["receipt_id"],
        "independent_receipt_id": independent["receipt_id"],
        "projection_sha256": primary["body"]["projection_sha256"],
        "primary_independent_exact_projection_agreement": True,
        "source_value_truth_authority": False,
        "source_datum_validity_result_authority": False,
        "blind_product_reproduction_authority": False,
        "record_disposition_authority": False,
        "release_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
