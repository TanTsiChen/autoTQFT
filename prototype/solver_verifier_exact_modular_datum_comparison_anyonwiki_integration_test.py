#!/usr/bin/env python3
"""Real source-blind semion/anti-semion versus AnyonWiki S+h sentinel.

The product projections are derived only from the current exact N/F/R product
specifications.  AnyonWiki is opened afterwards as an answer-key lane through
separate primary and independent parsers.  The two physical source assertions
are compared under the complete exact based-ring fibre.  Counts and filenames
below are pinned-snapshot regression facts, never scientific capability caps.
"""

from __future__ import annotations

import os
from pathlib import Path
import resource
import tempfile
import time

import anyonwiki_sl2_exact_source_parse_contract as SOURCE_CONTRACT
import anyonwiki_sl2_exact_source_parse_independent_profile as SOURCE_INDEPENDENT
import anyonwiki_sl2_exact_source_parse_primary_profile as SOURCE_PRIMARY
import canonical_identity as CI
import source_universe_anyonwiki as UNIVERSE
import solver_verifier_causal_product_modular_projection_independent as PRODUCT
import solver_verifier_exact_modular_datum_comparison as COMPARISON


REPOSITORY_ROOT = Path(__file__).resolve().parent.parent
RELEASE_ROOT = (
    REPOSITORY_ROOT / "symmetry" /
    "a1_s1_category_crosspath_level_1_release_v1" /
    "evidence" / "category" / "R2_001")
SOURCE_RECORD_ID = "anyonwiki:based-ring:FR_2_1_0_1"
PRODUCT_FILES = (
    "solved_R2_001_2_R1.json",
    "solved_R2_001_2_R2.json",
)


def _product_subject(specification: dict) -> dict:
    return {
        "labels": specification["labels"],
        "unit": specification["unit"],
        "N": specification["N"],
        "zero_coefficients_implicit": True,
    }


def _source_datum(labels: list[str], unit: str, block: dict, vector: dict):
    if block["block_state"] != "PARSED_EXACT":
        raise AssertionError("selected source comparison row is not exact")
    return {
        "schema": "exact-labelled-source-modular-datum@v1-candidate",
        "labels": labels,
        "unit_label": unit,
        "anyonwiki_convention_s": [
            {
                "row_label": labels[row["row_ordinal"] - 1],
                "column_label": labels[row["column_ordinal"] - 1],
                "exact_value": row["s_exact_value"],
            }
            for row in block["s_coordinates"]],
        "twist_phases_mod_1": {
            labels[row["coordinate_ordinal"] - 1]: [
                row["exact_value"]["numerator"],
                row["exact_value"]["denominator"],
            ]
            for row in vector["coordinates"]},
    }


def main() -> None:
    root = os.environ.get("ANYONWIKI_DIR")
    if not root:
        raise RuntimeError("ANYONWIKI_DIR is required")
    started = time.monotonic()
    registry = CI.loads_exact_json(
        (REPOSITORY_ROOT / "sources" / "manifest.json").read_text())

    # Freeze the source-blind products before opening the external answer key.
    products = []
    for filename in PRODUCT_FILES:
        raw = (RELEASE_ROOT / filename).read_bytes()
        specification = CI.loads_exact_json(raw.decode("utf-8"))
        if CI.canonical_bytes(specification) != raw:
            raise AssertionError("product specification is not canonical")
        products.append((
            filename, _product_subject(specification),
            PRODUCT.project(specification)))

    with tempfile.TemporaryDirectory() as artifact_root:
        universe = UNIVERSE.generate(root, artifact_root, registry)
        primary = SOURCE_PRIMARY.AnyonWikiSL2PrimaryParseSession(
            universe, root=root, artifact_root=artifact_root,
            source_registry=registry).build(SOURCE_RECORD_ID)
        independent = SOURCE_INDEPENDENT.AnyonWikiSL2IndependentParseSession(
            universe, root=root, artifact_root=artifact_root,
            source_registry=registry).build(SOURCE_RECORD_ID)
        parse_join = SOURCE_CONTRACT.validate_primary_independent_pair(
            primary.receipt, independent.receipt)
        if parse_join["primary_independent_exact_projection_agreement"] is not True:
            raise AssertionError("source primary/independent projection differs")
        if any(value is not False for key, value in parse_join.items()
               if key.endswith("_authority")):
            raise AssertionError("source parse join escalated authority")

        body = primary.receipt["body"]
        closure = primary.artifact_closure()
        fp_reference = body["bindings"]["exact_based_ring_fp_derivation"]
        fp_document = CI.loads_exact_json(
            closure[fp_reference["artifact_id"]].decode("utf-8"))
        fp_body = fp_document["body"]
        labels = fp_body["labels"]
        source_subject = {
            "labels": labels,
            "unit": fp_body["unit_label"],
            "N": fp_body["fusion_coefficients"],
            "zero_coefficients_implicit": True,
        }
        physical_rows = [
            (block, vector)
            for block in body["blocks"] for vector in block["h_vectors"]]
        if len(physical_rows) != 2:
            raise AssertionError(
                "current source physical-row sentinel changed")

        observed = []
        for block, vector in physical_rows:
            source_datum = _source_datum(
                labels, fp_body["unit_label"], block, vector)
            row = []
            for filename, product_subject, product_datum in products:
                comparison = COMPARISON.compare(
                    source_subject, source_datum,
                    product_subject, product_datum)
                if any(comparison[key] is not False for key in comparison
                       if key.endswith("_authority")):
                    raise AssertionError("source/product comparison escalated authority")
                row.append({
                    "product": filename,
                    "based_ring_mapping_count": comparison[
                        "based_ring_mapping_count"],
                    "compatible_mapping_count": comparison[
                        "compatible_mapping_count"],
                    "outcome": comparison["outcome"],
                })
            observed.append(row)

    expected = [
        [
            {
                "product": PRODUCT_FILES[0],
                "based_ring_mapping_count": 1,
                "compatible_mapping_count": 1,
                "outcome": "COMPATIBLE_FIBRE",
            },
            {
                "product": PRODUCT_FILES[1],
                "based_ring_mapping_count": 1,
                "compatible_mapping_count": 0,
                "outcome": "EXACT_ASSERTION_NONMATCH",
            },
        ],
        [
            {
                "product": PRODUCT_FILES[0],
                "based_ring_mapping_count": 1,
                "compatible_mapping_count": 0,
                "outcome": "EXACT_ASSERTION_NONMATCH",
            },
            {
                "product": PRODUCT_FILES[1],
                "based_ring_mapping_count": 1,
                "compatible_mapping_count": 1,
                "outcome": "COMPATIBLE_FIBRE",
            },
        ],
    ]
    if observed != expected:
        raise AssertionError(
            "current exact semion/source comparison changed: " + str(observed))
    elapsed = time.monotonic() - started
    print(CI.canonical_json({
        "test": "solver_verifier_exact_modular_datum_comparison_anyonwiki",
        "state": "PASS",
        "source_record_id": SOURCE_RECORD_ID,
        "physical_source_row_count": len(observed),
        "source_blind_product_count": len(products),
        "compatible_pair_count": 2,
        "exact_nonmatch_pair_count": 2,
        "source_parser_two_path_agreement": True,
        "product_projection_source_input_used": False,
        "complete_based_ring_fibre_used": True,
        "wall_milliseconds_observed": int(round(elapsed * 1000)),
        "max_rss_platform_units_observed": resource.getrusage(
            resource.RUSAGE_SELF).ru_maxrss,
        "timeout_or_ram_cap_applied": False,
        "source_value_truth_authority": False,
        "category_equivalence_authority": False,
        "external_mapping_authority": False,
        "external_error_authority": False,
        "record_disposition_authority": False,
        "admission_authority": False,
        "release_authority": False,
        "writer_authority": False,
        "product_authority": False,
        "external_union_authority": False,
    }))


if __name__ == "__main__":
    main()
