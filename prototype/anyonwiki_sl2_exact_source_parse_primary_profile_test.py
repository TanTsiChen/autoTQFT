#!/usr/bin/env python3
"""Focused real-source controls for authenticated primary exact S+h receipts."""

from __future__ import annotations

import copy
from collections import Counter
import os
from pathlib import Path
import tempfile

import anyonwiki_sl2_exact_source_parse_contract as CONTRACT
import anyonwiki_sl2_exact_source_parse_primary_profile as PRIMARY
import canonical_identity as CI
import source_universe_anyonwiki as UNIVERSE


REPOSITORY_ROOT = Path(__file__).resolve().parent.parent


def _must_reject(action) -> None:
    try:
        action()
    except (PRIMARY.AnyonWikiSL2PrimaryProfileRejected,
            CONTRACT.AnyonWikiSL2ExactParseRejected):
        return
    raise AssertionError("malformed authenticated primary parse was accepted")


def _must_operational_not_rejected(action) -> None:
    try:
        action()
    except PRIMARY.AnyonWikiSL2PrimaryProfileOperationalUnavailable as exc:
        assert isinstance(exc, RuntimeError)
        assert not isinstance(exc, ValueError)
        return
    except (PRIMARY.AnyonWikiSL2PrimaryProfileRejected,
            CONTRACT.AnyonWikiSL2ExactParseRejected) as exc:
        raise AssertionError(
            "missing closure bytes collapsed into scientific rejection") from exc
    raise AssertionError("missing primary closure bytes were accepted")


def _residual_census(receipt: dict) -> Counter:
    result = Counter()
    for block in receipt["body"]["blocks"]:
        result.update(row["code"] for row in block["residuals"])
        for coordinate in block["s_coordinates"]:
            result.update(
                row["code"] for row in coordinate.get("s_residuals", []))
    return result


def _alias_instructions(receipt: dict) -> list[dict]:
    return [
        instruction
        for block in receipt["body"]["blocks"]
        for coordinate in block["s_coordinates"]
        for instruction in coordinate["cell_expression"].get(
            "postfix_instructions", [])
        if instruction["opcode"] == "FP_DIMENSION_ALIAS"]


def main() -> None:
    root = os.environ.get("ANYONWIKI_DIR")
    if not root:
        raise RuntimeError("ANYONWIKI_DIR is required")
    registry = CI.loads_exact_json(
        (REPOSITORY_ROOT / "sources" / "manifest.json").read_text())
    with tempfile.TemporaryDirectory() as artifact_root:
        universe = UNIVERSE.generate(root, artifact_root, registry)
        session = PRIMARY.AnyonWikiSL2PrimaryParseSession(
            universe, root=root, artifact_root=artifact_root,
            source_registry=registry)

        rank_one = session.build("anyonwiki:based-ring:FR_1_1_0_1")
        rank_one_body = rank_one.receipt["body"]
        assert rank_one_body["blocks"][0]["global_prefactor"]["origin"] == (
            "IMPLICIT_IDENTITY_ANCHORED_TO_OPENING_WRAPPER")
        assert rank_one_body["blocks"][0]["block_state"] == "PARSED_EXACT"
        assert rank_one_body["counts"] == {
            "block_count": 1,
            "h_coordinate_count": 1,
            "h_vector_count": 1,
            "parsed_exact_coordinate_count": 2,
            "parsed_exact_global_prefactor_count": 1,
            "parsed_exact_s_cell_count": 1,
            "s_coordinate_count": 1,
            "typed_unresolved_coordinate_count": 0,
            "typed_unresolved_global_prefactor_count": 0,
            "typed_unresolved_s_cell_count": 0,
        }
        cached_rank_one = session.build("anyonwiki:based-ring:FR_1_1_0_1")
        assert cached_rank_one.receipt_raw == rank_one.receipt_raw
        assert cached_rank_one.artifact_closure() == rank_one.artifact_closure()

        indexed_alias = session.build("anyonwiki:based-ring:FR_3_1_0_3")
        alias_rows = _alias_instructions(indexed_alias.receipt)
        assert alias_rows
        assert {row["alias"] for row in alias_rows} == {"D_2", "D_3"}
        assert {row["object_ordinal"] for row in alias_rows} == {2, 3}
        page_reference = indexed_alias.receipt["body"]["bindings"][
            "exact_based_ring_fp_derivation"]
        assert page_reference["artifact_schema"] == (
            "anyonwiki-exact-based-ring-fp-derivation@v1-candidate")
        assert all(
            row["definition_reference"]["source_artifact_id"] ==
                indexed_alias.receipt["body"]["blocks"][0]["s_coordinates"][0][
                    "cell_expression"]["source_span"]["source_artifact_id"]
            for row in alias_rows)
        assert _residual_census(indexed_alias.receipt) == {}

        undefined_alias = session.build("anyonwiki:based-ring:FR_5_1_0_10")
        assert _residual_census(undefined_alias.receipt) == {
            "UNDEFINED_FP_ALIAS": 1}
        assert undefined_alias.receipt["body"]["counts"][
            "typed_unresolved_s_cell_count"] == 1

        shape_residual = session.build("anyonwiki:based-ring:FR_6_1_0_6")
        assert _residual_census(shape_residual.receipt) == {
            "DECLARED_PHYSICAL_SHAPE_MISMATCH": 1}
        shape_block = shape_residual.receipt["body"]["blocks"][0]
        assert shape_block["declared_shape_matches_physical_shape"] is False
        assert shape_block["block_state"] == "TYPED_UNRESOLVED"
        assert shape_residual.receipt["body"]["counts"][
            "typed_unresolved_coordinate_count"] == 0

        root_order_residual = session.build(
            "anyonwiki:based-ring:FR_7_1_6_1")
        assert _residual_census(root_order_residual.receipt) == {
            "UNRESOLVED_SOURCE_ROOT_ORDER": 72}
        assert root_order_residual.receipt["body"]["counts"][
            "typed_unresolved_s_cell_count"] == 72

        closing_layout_residual = session.build(
            "anyonwiki:based-ring:FR_6_1_4_5")
        assert _residual_census(closing_layout_residual.receipt) == {
            "UNSUPPORTED_SOURCE_TOKEN": 1}
        assert closing_layout_residual.receipt["body"]["blocks"][0][
            "block_state"] == "TYPED_UNRESOLVED"
        assert closing_layout_residual.receipt["body"]["counts"][
            "typed_unresolved_coordinate_count"] == 0

        assert all(
            value is False for candidate in (
                rank_one, indexed_alias, undefined_alias,
                shape_residual, root_order_residual,
                closing_layout_residual)
            for value in candidate.receipt["body"][
                "authority_boundaries"].values())

        escalated = copy.deepcopy(rank_one.receipt["body"])
        escalated["authority_boundaries"]["source_value_truth_authority"] = True
        _must_reject(lambda: CONTRACT.mint_receipt(escalated))

        incomplete = rank_one.artifact_closure()
        incomplete.pop(rank_one.receipt["body"]["bindings"][
            "runtime_manifest"]["artifact_id"])
        _must_operational_not_rejected(lambda:
            PRIMARY._recursive_closure(rank_one.receipt, incomplete))

        changed = rank_one.artifact_closure()
        parser_id = rank_one.receipt["body"]["bindings"][
            "parser_component"]["artifact_id"]
        changed[parser_id] += b"\n"
        _must_reject(lambda: PRIMARY._recursive_closure(
            rank_one.receipt, changed))

        _must_reject(lambda: PRIMARY.AnyonWikiSL2PrimaryParseCandidate(
            rank_one.receipt, rank_one.artifact_closure()))

    print(
        "anyonwiki_sl2_exact_source_parse_primary_profile_test=PASS "
        "authenticated_inventory_exact_N_derived_same_page_aliases_explicit_"
        "and_implicit_prefactors_typed_source_residuals_recursive_closure_"
        "and_all_false_authority")


if __name__ == "__main__":
    main()
