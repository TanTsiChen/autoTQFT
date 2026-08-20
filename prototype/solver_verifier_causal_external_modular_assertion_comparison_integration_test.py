#!/usr/bin/env python3
"""Real package-bound semion/anti-semion versus AnyonWiki comparison.

The complete causal Vec(Z2) package is built with poisoned external-source
variables.  Only after its exact modular projections are frozen does the hook
open the pinned AnyonWiki answer key, independently parse the two physical
``FR_2_1_0_1`` rows, and join them through the package-bound comparator.  The
source rows are ordered ``h=-1/4`` then ``h=1/4``; modulo one these match the
central-charge-seven anti-semion then central-charge-one semion.
"""

from __future__ import annotations

import os
from pathlib import Path
import tempfile

import anyonwiki_sl2_exact_source_parse_independent_profile as SOURCE_I
import anyonwiki_sl2_exact_source_parse_primary_profile as SOURCE_P
import canonical_identity as CI
import source_universe_anyonwiki as UNIVERSE
import solver_verifier_causal_external_modular_assertion_comparison as JOIN
import solver_verifier_causal_full_atlas_test as FULL


REPOSITORY_ROOT = Path(__file__).resolve().parent.parent
SOURCE_RECORD_ID = "anyonwiki:based-ring:FR_2_1_0_1"


def main():
    source_root = os.environ.get("ANYONWIKI_DIR")
    if not source_root:
        raise RuntimeError("ANYONWIKI_DIR is required")
    registry = CI.loads_exact_json(
        (REPOSITORY_ROOT / "sources" / "manifest.json").read_text())
    observed = []

    def compare_after_product_freeze(
            _archive_directory, release_package, product_projections):
        # This callback is invoked only after the source-blind package and its
        # two exact modular projections have been frozen in the causal test.
        with tempfile.TemporaryDirectory(
                prefix="autotqft-external-modular-source-") as artifact_root:
            universe = UNIVERSE.generate(
                source_root, artifact_root, registry)
            primary = SOURCE_P.AnyonWikiSL2PrimaryParseSession(
                universe, root=source_root, artifact_root=artifact_root,
                source_registry=registry).build(SOURCE_RECORD_ID)
            independent = SOURCE_I.AnyonWikiSL2IndependentParseSession(
                universe, root=source_root, artifact_root=artifact_root,
                source_registry=registry).build(SOURCE_RECORD_ID)
            if len(product_projections) != 2:
                raise AssertionError("expected two modular product projections")
            source_vectors = primary.receipt["body"]["blocks"][0]["h_vectors"]
            if len(source_vectors) != 2:
                raise AssertionError("expected two physical source h vectors")
            for projection in product_projections:
                product_result = projection.result
                if product_result["body"]["release_package"] != (
                        JOIN._copy_exact(
                            product_result["body"]["release_package"])):
                    raise AssertionError("product package binding is not exact")
                product_datum = CI.loads_exact_json(
                    projection.artifact_bytes(product_result["body"][
                        "primary_projection"]["artifact_id"]).decode("utf-8"))
                central_charge = tuple(product_datum["central_charge_mod_8"])
                for pair_ordinal in (1, 2):
                    execution = JOIN.execute_comparison(
                        projection, primary, independent,
                        source_block_ordinal=1,
                        source_pair_ordinal=pair_ordinal)
                    result = execution.result
                    body = result["body"]
                    binding = body["binding"]
                    comparison = body["comparison"]
                    if binding["product_release_package_id"] != product_result[
                            "body"]["release_package"]["artifact_id"]:
                        raise AssertionError(
                            "comparison detached the release package")
                    if binding["source_record_id"] != SOURCE_RECORD_ID:
                        raise AssertionError(
                            "comparison detached the source record")
                    if any(body[field] is not False for field in (
                            JOIN._FALSE_FIELDS)):
                        raise AssertionError(
                            "comparison escalated candidate authority")
                    observed.append({
                        "central_charge_mod_8": list(central_charge),
                        "source_pair_ordinal": pair_ordinal,
                        "source_nontrivial_h": source_vectors[
                            pair_ordinal - 1]["coordinates"][1]["exact_value"],
                        "outcome": comparison["outcome"],
                        "based_ring_mapping_count": comparison[
                            "based_ring_mapping_count"],
                        "compatible_mapping_count": comparison[
                            "compatible_mapping_count"],
                    })

    FULL.main(post_modular_projection=compare_after_product_freeze)
    observed.sort(key=lambda row: (
        row["central_charge_mod_8"], row["source_pair_ordinal"]))
    expected = [
        {
            "central_charge_mod_8": [1, 1],
            "source_pair_ordinal": 1,
            "source_nontrivial_h": {
                "numerator": 3, "denominator": 4,
                "normalization": "unique_representative_in_[0,1)@v1"},
            "outcome": "EXACT_ASSERTION_NONMATCH",
            "based_ring_mapping_count": 1,
            "compatible_mapping_count": 0,
        },
        {
            "central_charge_mod_8": [1, 1],
            "source_pair_ordinal": 2,
            "source_nontrivial_h": {
                "numerator": 1, "denominator": 4,
                "normalization": "unique_representative_in_[0,1)@v1"},
            "outcome": "COMPATIBLE_FIBRE",
            "based_ring_mapping_count": 1,
            "compatible_mapping_count": 1,
        },
        {
            "central_charge_mod_8": [7, 1],
            "source_pair_ordinal": 1,
            "source_nontrivial_h": {
                "numerator": 3, "denominator": 4,
                "normalization": "unique_representative_in_[0,1)@v1"},
            "outcome": "COMPATIBLE_FIBRE",
            "based_ring_mapping_count": 1,
            "compatible_mapping_count": 1,
        },
        {
            "central_charge_mod_8": [7, 1],
            "source_pair_ordinal": 2,
            "source_nontrivial_h": {
                "numerator": 1, "denominator": 4,
                "normalization": "unique_representative_in_[0,1)@v1"},
            "outcome": "EXACT_ASSERTION_NONMATCH",
            "based_ring_mapping_count": 1,
            "compatible_mapping_count": 0,
        },
    ]
    if observed != expected:
        raise AssertionError(
            "real package/source comparison changed: " + str(observed))
    print(
        "solver_verifier_causal_external_modular_assertion_comparison_"
        "integration_test=PASS exact package and source executions joined; "
        "two matches; two exact nonmatches; no disposition")


if __name__ == "__main__":
    main()
