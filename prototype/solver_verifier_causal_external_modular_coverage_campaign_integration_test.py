#!/usr/bin/env python3
"""Cross the complete current product denominator with all 410 source rows.

The AnyonWiki answer key is opened only inside the callback invoked after the
source-blind package and its complete modular-product routing denominator have
been frozen.  Numerical counts are current pinned-snapshot regression facts,
never rank, source, search, time, RAM, or future capability limits.
"""

from __future__ import annotations

import os
from pathlib import Path
import resource
import tempfile
import time

import anyonwiki_sl2_exact_source_parse_independent_profile as SOURCE_I
import anyonwiki_sl2_exact_source_parse_primary_profile as SOURCE_P
import anyonwiki_sl2_source_semantics as SOURCE_SEMANTICS
import canonical_identity as CI
import source_universe_anyonwiki as UNIVERSE
import solver_verifier_causal_external_modular_coverage_campaign as CAMPAIGN
import solver_verifier_causal_full_atlas_test as FULL


REPOSITORY_ROOT = Path(__file__).resolve().parent.parent


def main() -> None:
    source_root = os.environ.get("ANYONWIKI_DIR")
    if not source_root:
        raise RuntimeError("ANYONWIKI_DIR is required")
    registry = CI.loads_exact_json(
        (REPOSITORY_ROOT / "sources" / "manifest.json").read_text())
    # Repository-local scientific-contract drift must fail before the long
    # source-blind construction.  The external answer key itself remains
    # unopened until the post-freeze callback below.
    semantic_profile = SOURCE_SEMANTICS.load_profile()
    SOURCE_SEMANTICS.validate_repository_binding(semantic_profile)
    observed = []
    started = time.monotonic()

    def compare_complete_denominators(
            _archive_directory, release_package,
            product_domain, product_projections):
        # No source session exists before this post-freeze callback.
        with tempfile.TemporaryDirectory(
                prefix="autotqft-external-modular-coverage-") as artifact_root:
            universe = UNIVERSE.generate(
                source_root, artifact_root, registry)
            primary = SOURCE_P.AnyonWikiSL2PrimaryParseSession(
                universe, root=source_root, artifact_root=artifact_root,
                source_registry=registry)
            independent = SOURCE_I.AnyonWikiSL2IndependentParseSession(
                universe, root=source_root, artifact_root=artifact_root,
                source_registry=registry)
            result = CAMPAIGN.run_campaign(
                release_package, product_domain, product_projections,
                primary, independent)
            if result["product_denominator"] != {
                    "release_package_id": release_package.document["package_id"],
                    "eligible_r_assurance_count": 4,
                    "exact_modular_projection_count": 2,
                    "typed_inapplicable_count": 2,
                    "rows": list(product_domain),
                    }:
                raise AssertionError(
                    "current product routing denominator changed")
            if (
                    result["source_denominator"]["record_count"] != 46 or
                    result["source_denominator"]["assertion_count"] != 410):
                raise AssertionError(
                    "current pinned source denominator changed")
            expected_outcomes = {
                "COVERED_BY_CURRENT_PRODUCT_DENOMINATOR": 2,
                "NO_ISOMORPHIC_BASED_RING_IN_CURRENT_PRODUCT_DENOMINATOR": 388,
                "SOURCE_EXACT_DATUM_UNAVAILABLE": 20,
            }
            if result["outcome_counts"] != expected_outcomes:
                raise AssertionError(
                    "current exact coverage partition changed: " +
                    str(result["outcome_counts"]))
            if result["exact_comparison_count"] != 780:
                raise AssertionError(
                    "current exact source/product comparison count changed")
            if not 0 < result["complete_fibre_preparation_count"] <= 46:
                raise AssertionError(
                    "exact-subject fibre cache has an invalid cardinality")
            covered = [
                row for row in result["assertion_results"]
                if row["coverage_state"] ==
                "COVERED_BY_CURRENT_PRODUCT_DENOMINATOR"]
            if (
                    [(row["source_record_id"], row["source_block_ordinal"],
                      row["source_pair_ordinal"]) for row in covered] != [
                        ("anyonwiki:based-ring:FR_2_1_0_1", 1, 1),
                        ("anyonwiki:based-ring:FR_2_1_0_1", 1, 2),
                    ] or
                    any(
                        sorted(item["outcome"] for item in row["comparisons"]) !=
                        ["COMPATIBLE_FIBRE", "EXACT_ASSERTION_NONMATCH"]
                        for row in covered)):
                raise AssertionError(
                    "semion/anti-semion exact coverage witnesses changed")
            if any(result[field] is not True for field in CAMPAIGN._TRUE_FIELDS):
                raise AssertionError("campaign lost complete accounting")
            if any(result[field] is not False for field in CAMPAIGN._FALSE_FIELDS):
                raise AssertionError("campaign escalated scientific authority")
            observed.append({
                "product_denominator": result["product_denominator"],
                "source_denominator": result["source_denominator"],
                "outcome_counts": result["outcome_counts"],
                "exact_comparison_count": result["exact_comparison_count"],
                "complete_fibre_preparation_count": result[
                    "complete_fibre_preparation_count"],
            })

    FULL.main(post_modular_denominator=compare_complete_denominators)
    if len(observed) != 1:
        raise AssertionError("complete denominator callback was not run exactly once")
    elapsed = time.monotonic() - started
    maximum_rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    print(CI.canonical_json({
        "test": (
            "solver_verifier_causal_external_modular_coverage_campaign_"
            "integration"),
        "state": "PASS",
        **observed[0],
        "source_opened_only_after_blind_product_freeze": True,
        "persistent_campaign_artifact_written": False,
        "timeout_or_ram_cap_applied": False,
        "wall_milliseconds_observed": int(round(elapsed * 1000)),
        "max_rss_platform_units_observed": maximum_rss,
        **{field: False for field in CAMPAIGN._FALSE_FIELDS},
    }))


if __name__ == "__main__":
    main()
