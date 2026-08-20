"""Current pinned-corpus census; counts are regression facts, never caps."""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

import anyonwiki_based_ring_scientific_inventory as INVENTORY


def main():
    configured = os.environ.get("ANYONWIKI_DIR")
    if not configured:
        raise RuntimeError("ANYONWIKI_DIR is required")
    result = INVENTORY.census(configured)

    # These are exact facts of the currently pinned snapshot.  They do not
    # truncate future source snapshots, ranks, categories, or search domains.
    assert result["pinned_snapshot_page_count"] == 353
    counts = result["field_family_occurrence_counts"]
    assert counts == {
        "Adjoint Subring": 353,
        "Categorifications": 353,
        "Characters": 353,
        "Data": 353,
        "Frobenius-Perron Dimensions": 353,
        "Fusion Rules": 353,
        "References": 1,
        r"Representations of $SL_2(\mathbb{Z})$": 353,
        "Universal grading": 353,
        "source-preamble": 353,
        "source-title": 353,
    }
    branches = {
        (row["field_family"], row["source_branch"]): row["count"]
        for row in result["source_branch_counts"]}
    assert branches == {
        ("Categorifications", "POSITIVE_OR_MANUAL_SCIENTIFIC_ASSERTIONS"): 5,
        ("Categorifications", "SOURCE_FIELD_ABSENT"): 214,
        ("Categorifications", "SOURCE_NEGATIVE_FUSION_CRITERION_ASSERTION"): 131,
        ("Categorifications", "SOURCE_NEGATIVE_PIVOTAL_CRITERION_ASSERTION"): 1,
        ("Categorifications", "SOURCE_NEGATIVE_UNITARY_CRITERION_ASSERTION"): 2,
        (r"Representations of $SL_2(\mathbb{Z})$",
         "SOURCE_ASSOCIATED_MODULAR_DATA_PRESENT"): 46,
        (r"Representations of $SL_2(\mathbb{Z})$",
         "SOURCE_AVAILABILITY_ABSENT_NOT_NONEXISTENCE"): 307,
        ("Fusion Rules", "AUTOMORPHISM_DISPLAY_ABSENT"): 32,
        ("Fusion Rules", "AUTOMORPHISM_GENERATORS_PRESENT"): 321,
        ("Fusion Rules", "SUBFUSION_DISPLAY_ABSENT"): 19,
        ("Fusion Rules", "SUBFUSION_INVENTORY_PRESENT"): 334,
    }
    assert result["all_listed_pages_exactly_partitioned"] is True
    assert result["page_csv_exact_fusion_correlations_complete"] is True
    assert result["scientific_truth_validated"] is False
    assert result["external_reproduction_authority_granted"] is False
    assert result["pinned_counts_are_capability_limits"] is False
    print(
        "anyonwiki_based_ring_scientific_inventory_integration_test=PASS "
        "pages=353 exact_field_family_occurrences=%d "
        "page_csv_exact_N=353 categorification_branches=353 "
        "modular_source_branches=353 "
        "authority=false" % sum(counts.values()))


if __name__ == "__main__":
    main()
