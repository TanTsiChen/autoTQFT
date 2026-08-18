#!/usr/bin/env python3
"""Focused adversarial controls for the exact S+h parser receipt contract."""

from __future__ import annotations

import copy
import hashlib

import anyonwiki_sl2_exact_source_parse_contract as CONTRACT
import external_record_native_claim_profile as NATIVE


def _reference(schema: str, raw: bytes, media_type: str = "application/json") -> dict:
    return NATIVE.artifact_reference(schema, raw, media_type=media_type)


def _span(token: str) -> dict:
    raw = token.encode("utf-8")
    source = _reference("focused-source-page@v1", b"prefix" + raw + b"suffix")
    return {
        "source_artifact_id": source["artifact_id"],
        "byte_start": 6,
        "byte_end_exclusive": 6 + len(raw),
        "byte_count": len(raw),
        "sha256": hashlib.sha256(raw).hexdigest(),
    }


def _s_coordinate(token: str = "1") -> dict:
    return {
        "coordinate_kind": "S",
        "row_ordinal": 1,
        "column_ordinal": 1,
        "predecessor_occurrence_key": "focused/block-1/S/row-1/column-1",
        "source_token": token,
        "source_span": _span(token),
        "parse_state": "PARSED_EXACT",
        "postfix_instructions": [{"opcode": "INTEGER", "integer": 1}],
        "exact_value": {"rat": [1, 1]},
    }


def _h_coordinate(token: str = "0") -> dict:
    return {
        "coordinate_kind": "H",
        "pair_ordinal_within_block": 1,
        "coordinate_ordinal": 1,
        "predecessor_occurrence_key": "focused/block-1/h-pair-1/coordinate-1",
        "source_token": token,
        "source_span": _span(token),
        "parse_state": "PARSED_EXACT",
        "exact_value": {
            "numerator": 0,
            "denominator": 1,
            "normalization": "unique_representative_in_[0,1)@v1",
        },
    }


def _body(role: str) -> dict:
    component_type = "text/x-python" if role == "PRIMARY_PYTHON" else "text/x-julia"
    return {
        "authority": CONTRACT.AUTHORITY,
        "parser_role": role,
        "source_id": "anyonwiki",
        "source_record_id": "anyonwiki:based-ring:FR_1_1_0_1",
        "ring_source_key": "FR_1_1_0_1",
        "rank": 1,
        "bindings": {
            "source_inventory_profile": _reference(
                "anyonwiki-sl2-source-occurrence-inventory@v1-candidate",
                b"focused inventory profile"),
            "source_inventory_closure_manifest": _reference(
                "external-native-artifact-closure-manifest@v1",
                b"focused inventory closure"),
            "semantic_profile": _reference(
                "anyonwiki-sl2-source-semantics@v1-candidate",
                b"focused semantic profile"),
            "exact_based_ring_fp_derivation": _reference(
                "anyonwiki-exact-based-ring-fp-derivation@v1-candidate",
                b"focused exact N and FP derivation"),
            "parser_component": _reference(
                "focused-parser-component@v1",
                role.encode("ascii"), media_type=component_type),
            "runtime_manifest": _reference(
                "focused-runtime-manifest@v1",
                (role + " runtime").encode("ascii")),
        },
        "blocks": [{
            "block_ordinal": 1,
            "source_block_id": 1,
            "block_state": "PARSED_EXACT",
            "declared_shape_matches_physical_shape": True,
            "s_coordinates": [_s_coordinate()],
            "h_vectors": [{
                "pair_ordinal_within_block": 1,
                "coordinates": [_h_coordinate()],
            }],
            "residuals": [],
        }],
        "counts": {
            "block_count": 1,
            "s_coordinate_count": 1,
            "h_vector_count": 1,
            "h_coordinate_count": 1,
            "parsed_exact_coordinate_count": 2,
            "typed_unresolved_coordinate_count": 0,
        },
        "authority_boundaries": copy.deepcopy(CONTRACT._FALSE_BOUNDARIES),
    }


def _must_reject(callable_) -> None:
    try:
        callable_()
    except CONTRACT.AnyonWikiSL2ExactParseRejected:
        return
    raise AssertionError("malformed exact source-parse receipt was accepted")


def _must_disagree(callable_) -> None:
    try:
        callable_()
    except CONTRACT.AnyonWikiSL2ExactParseDisagreement:
        return
    raise AssertionError("different exact mathematical projections were joined")


def _unresolved_body(role: str) -> dict:
    body = _body(role)
    coordinate = body["blocks"][0]["s_coordinates"][0]
    coordinate.pop("postfix_instructions")
    coordinate.pop("exact_value")
    coordinate["parse_state"] = "TYPED_UNRESOLVED"
    coordinate["residuals"] = [{
        "code": "UNRESOLVED_SOURCE_ROOT_ORDER",
        "detail": "source does not order multiple complex-conjugate pairs",
        "verdict_consequence": (
            "TYPED_UNRESOLVED_NO_SOURCE_FALSE_NO_ERROR_NO_DISPOSITION"),
    }]
    block = body["blocks"][0]
    block["block_state"] = "TYPED_UNRESOLVED"
    body["counts"]["parsed_exact_coordinate_count"] = 1
    body["counts"]["typed_unresolved_coordinate_count"] = 1
    return body


def main() -> None:
    primary = CONTRACT.mint_receipt(_body("PRIMARY_PYTHON"))
    independent = CONTRACT.mint_receipt(_body("INDEPENDENT_JULIA_NEMO"))
    CONTRACT.validate_receipt(primary)
    CONTRACT.validate_receipt(independent)
    joined = CONTRACT.validate_primary_independent_pair(primary, independent)
    assert joined["primary_independent_exact_projection_agreement"] is True
    assert all(
        value is False for key, value in joined.items()
        if key.endswith("authority"))

    unresolved_primary = CONTRACT.mint_receipt(
        _unresolved_body("PRIMARY_PYTHON"))
    unresolved_independent = CONTRACT.mint_receipt(
        _unresolved_body("INDEPENDENT_JULIA_NEMO"))
    assert CONTRACT.validate_primary_independent_pair(
        unresolved_primary, unresolved_independent)[
            "primary_independent_exact_projection_agreement"] is True

    stale_id = copy.deepcopy(primary)
    stale_id["receipt_id"] = CONTRACT.RECEIPT_PREFIX + "0" * 64
    _must_reject(lambda: CONTRACT.validate_receipt(stale_id))

    wrong_count = copy.deepcopy(primary["body"])
    wrong_count["counts"]["s_coordinate_count"] = 2
    _must_reject(lambda: CONTRACT.mint_receipt(wrong_count))

    bool_count = copy.deepcopy(primary["body"])
    bool_count["counts"]["s_coordinate_count"] = True
    _must_reject(lambda: CONTRACT.mint_receipt(bool_count))

    repeated_occurrence = copy.deepcopy(primary["body"])
    repeated_occurrence["blocks"][0]["h_vectors"][0]["coordinates"][0][
        "predecessor_occurrence_key"] = repeated_occurrence["blocks"][0][
            "s_coordinates"][0]["predecessor_occurrence_key"]
    _must_reject(lambda: CONTRACT.mint_receipt(repeated_occurrence))

    stale_block = copy.deepcopy(primary["body"])
    stale_block["blocks"][0]["block_state"] = "TYPED_UNRESOLVED"
    _must_reject(lambda: CONTRACT.mint_receipt(stale_block))

    escalated = copy.deepcopy(primary["body"])
    escalated["authority_boundaries"]["source_value_truth_authority"] = True
    _must_reject(lambda: CONTRACT.mint_receipt(escalated))

    noncanonical_h = copy.deepcopy(primary["body"])
    noncanonical_h["blocks"][0]["h_vectors"][0]["coordinates"][0][
        "exact_value"] = {
            "numerator": 1,
            "denominator": 1,
            "normalization": "unique_representative_in_[0,1)@v1",
        }
    _must_reject(lambda: CONTRACT.mint_receipt(noncanonical_h))

    malformed_stack = copy.deepcopy(primary["body"])
    malformed_stack["blocks"][0]["s_coordinates"][0][
        "postfix_instructions"] = [{"opcode": "ADD", "arity": 2}]
    _must_reject(lambda: CONTRACT.mint_receipt(malformed_stack))

    all_real = copy.deepcopy(primary["body"])
    all_real["blocks"][0]["s_coordinates"][0]["postfix_instructions"] = [{
        "opcode": "SOURCE_ROOT",
        "polynomial_coefficients": [-2, 0, 1],
        "source_index": 2,
        "source_order_state": "EXACT_ALL_REAL",
        "source_to_canonical_root_index": 2,
        "canonical_value": {
            "coeffs": [-2, 0, 1],
            "root_order": "real_imag_lex_exact@v1",
            "root_index": 2,
        },
    }]
    all_real["blocks"][0]["s_coordinates"][0]["exact_value"] = {
        "coeffs": [-2, 0, 1],
        "root_order": "real_imag_lex_exact@v1",
        "root_index": 2,
    }
    CONTRACT.mint_receipt(all_real)

    one_pair = copy.deepcopy(primary["body"])
    one_pair["blocks"][0]["s_coordinates"][0]["postfix_instructions"] = [{
        "opcode": "SOURCE_ROOT",
        "polynomial_coefficients": [1, 0, 1],
        "source_index": 1,
        "source_order_state": "EXACT_SINGLE_COMPLEX_CONJUGATE_PAIR",
        "source_to_canonical_root_index": 1,
        "canonical_value": {
            "coeffs": [1, 0, 1],
            "root_order": "real_imag_lex_exact@v1",
            "root_index": 1,
        },
    }]
    one_pair["blocks"][0]["s_coordinates"][0]["exact_value"] = {
        "coeffs": [1, 0, 1],
        "root_order": "real_imag_lex_exact@v1",
        "root_index": 1,
    }
    CONTRACT.mint_receipt(one_pair)

    multiple_pairs = copy.deepcopy(primary["body"])
    polynomial = [1, 0, 0, 27, 0, 0, 729]
    multiple_pairs["blocks"][0]["s_coordinates"][0][
        "postfix_instructions"] = [{
            "opcode": "SOURCE_ROOT",
            "polynomial_coefficients": polynomial,
            "source_index": 1,
            "source_order_state": (
                "UNRESOLVED_MULTIPLE_COMPLEX_CONJUGATE_PAIRS"),
            "source_to_canonical_root_index": 1,
            "canonical_value": {
                "coeffs": polynomial,
                "root_order": "real_imag_lex_exact@v1",
                "root_index": 1,
            },
        }]
    multiple_pairs["blocks"][0]["s_coordinates"][0]["exact_value"] = {
        "coeffs": polynomial,
        "root_order": "real_imag_lex_exact@v1",
        "root_index": 1,
    }
    _must_reject(lambda: CONTRACT.mint_receipt(multiple_pairs))

    wrong_root_state = copy.deepcopy(all_real)
    wrong_root_state["blocks"][0]["s_coordinates"][0][
        "postfix_instructions"][0]["source_order_state"] = (
            "EXACT_SINGLE_COMPLEX_CONJUGATE_PAIR")
    _must_reject(lambda: CONTRACT.mint_receipt(wrong_root_state))

    changed_independent = copy.deepcopy(independent["body"])
    changed_independent["blocks"][0]["s_coordinates"][0][
        "postfix_instructions"] = [{"opcode": "INTEGER", "integer": 2}]
    changed_independent["blocks"][0]["s_coordinates"][0]["exact_value"] = {
        "rat": [2, 1]}
    changed = CONTRACT.mint_receipt(changed_independent)
    _must_disagree(lambda: CONTRACT.validate_primary_independent_pair(
        primary, changed))

    different_input = copy.deepcopy(independent["body"])
    different_input["bindings"]["semantic_profile"] = _reference(
        "anyonwiki-sl2-source-semantics@v1-candidate", b"different profile")
    different_input_receipt = CONTRACT.mint_receipt(different_input)
    _must_disagree(lambda: CONTRACT.validate_primary_independent_pair(
        primary, different_input_receipt))

    different_derivation = copy.deepcopy(independent["body"])
    different_derivation["bindings"]["exact_based_ring_fp_derivation"] = (
        _reference(
            "anyonwiki-exact-based-ring-fp-derivation@v1-candidate",
            b"different exact N and FP derivation"))
    _must_disagree(lambda: CONTRACT.validate_primary_independent_pair(
        primary, CONTRACT.mint_receipt(different_derivation)))

    invalid_alias = copy.deepcopy(primary["body"])
    invalid_alias["blocks"][0]["s_coordinates"][0][
        "postfix_instructions"] = [{
            "opcode": "FP_DIMENSION_ALIAS",
            "alias": "D_2",
            "object_ordinal": 1,
            "definition_reference": _span("D_2"),
            "canonical_value": {"rat": [1, 1]},
        }]
    _must_reject(lambda: CONTRACT.mint_receipt(invalid_alias))

    print(
        "anyonwiki_sl2_exact_source_parse_contract_test=PASS "
        "strict_schema_postfix_root_order_states_exact_counts_disjoint_"
        "unresolved_and_primary_independent_projection_join"
    )


if __name__ == "__main__":
    main()
