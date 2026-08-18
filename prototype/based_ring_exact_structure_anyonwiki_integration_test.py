"""Current pinned AnyonWiki exact-N structural comparison audit.

This is not an external-error verdict and not a reproduction gate.  It proves
the source-blind structural calculation twice, parses the source assertions
separately, closes every exact match, and retains every mismatch as a named
candidate residual for the stricter external-error review ladder.
"""
from itertools import permutations, product
import os
from pathlib import Path
import sys

sys.path.insert(0, os.path.dirname(__file__))

import anyonwiki_based_ring_scientific_inventory as SOURCE
import based_ring_exact_structure as PRIMARY
import based_ring_exact_structure_independent as INDEPENDENT


# Snapshot regression facts, never rank, capability, or search bounds.
EXPECTED_UPPER_SERIES_RESIDUAL_RECORDS = {
    "FR_6_1_0_4", "FR_7_1_2_3", "FR_7_1_4_3", "FR_8_1_4_9",
    "FR_9_1_0_14", "FR_9_1_0_4", "FR_9_1_0_5", "FR_9_1_2_5",
    "FR_9_1_2_6", "FR_9_1_2_8", "FR_9_1_4_10",
}
EXPECTED_GRADING_TABLE_RESIDUAL_RECORDS = {
    "FR_9_1_4_3", "FR_9_1_4_4", "FR_9_1_6_5",
}


def _parts(fusion):
    labels = fusion["labels"]
    return (
        labels,
        fusion["unit_label"],
        {(a, b, c): value
         for a, b, c, value in fusion["coefficients"]},
    )


def _one_exact_isomorphism(left, right):
    """Exhibit one complete N-preserving bijection, or return None."""
    left_labels, left_unit, left_n = _parts(left)
    right_labels, right_unit, right_n = _parts(right)
    if len(left_labels) != len(right_labels):
        return None
    left_nonunit = [label for label in left_labels if label != left_unit]
    right_nonunit = [label for label in right_labels if label != right_unit]
    for image in permutations(right_nonunit):
        mapping = {left_unit: right_unit, **dict(zip(left_nonunit, image))}
        if all(
                left_n.get((a, b, c), 0) == right_n.get(
                    (mapping[a], mapping[b], mapping[c]), 0)
                for a, b, c in product(left_labels, repeat=3)):
            return [[label, mapping[label]] for label in left_labels]
    return None


def _first_grading_witness(fusion, source_grading, derived_grading):
    labels, _unit, coefficients = _parts(fusion)
    source_degree = dict(source_grading["degree_by_basis_label"])
    derived_degree = dict(derived_grading["degree_by_basis_label"])
    source_table = source_grading["multiplication_table"]
    derived_table = derived_grading["multiplication_table"]
    for left in range(len(source_table)):
        for right in range(len(source_table)):
            if source_table[left][right] == derived_table[left][right]:
                continue
            left_degree = str(left + 1)
            right_degree = str(right + 1)
            for a in labels:
                if source_degree[a] != left_degree:
                    continue
                for b in labels:
                    if source_degree[b] != right_degree:
                        continue
                    for c in labels:
                        if coefficients.get((a, b, c), 0):
                            if derived_degree[c] != derived_table[left][right]:
                                raise AssertionError(
                                    "derived grading table disagrees with exact N")
                            return {
                                "left_degree": left_degree,
                                "right_degree": right_degree,
                                "source_product_degree": source_table[left][right],
                                "derived_product_degree": derived_table[left][right],
                                "exact_N_witness": [
                                    a, b, c, coefficients[a, b, c]],
                            }
    raise AssertionError("grading mismatch has no exact-N witness")


def main():
    configured = os.environ.get("ANYONWIKI_DIR")
    if not configured:
        raise RuntimeError("ANYONWIKI_DIR is required")
    root = Path(configured).resolve()
    page_dir = root / "pages" / "FRPages"
    rings = sorted(path.stem for path in page_dir.glob("FR_*.md"))
    if len(rings) != 353 or len(rings) != len(set(rings)):
        raise AssertionError("pinned based-ring page membership changed")

    tensors = {}
    derived = {}
    source = {}
    listed_permutation_count = 0
    displayed_automorphism_record_count = 0
    displayed_subring_count = 0
    adjoint_link_count = 0
    upper_residuals = {}
    grading_residuals = {}

    for ring in rings:
        page_raw = (page_dir / (ring + ".md")).read_bytes()
        multtab_raw = (
            root / "data" / "FusionRings" / ring / "multtab.csv").read_bytes()
        tensor = SOURCE.fusion_tensor_from_multtab(multtab_raw, ring)
        primary = PRIMARY.derive(tensor)
        INDEPENDENT.replay(tensor, primary)
        assertions = SOURCE.scientific_structure_assertions_from_page(
            page_raw, ring)

        primary_permutations = PRIMARY.validate_listed_automorphisms(
            tensor, assertions["listed_automorphism_permutations"])
        if INDEPENDENT.validate_listed_automorphisms(
                tensor, assertions[
                    "listed_automorphism_permutations"]) != primary_permutations:
            raise AssertionError("listed-automorphism independent replay changed")
        listed_permutation_count += len(
            assertions["listed_automorphism_permutations"])
        displayed_automorphism_record_count += int(
            assertions["automorphism_permutations_displayed"])

        displayed_subrings = [
            row["basis_labels"] for row in assertions[
                "proper_nontrivial_subfusion_inventory"]]
        if (
                {tuple(row) for row in displayed_subrings} !=
                {tuple(row) for row in primary[
                    "proper_nontrivial_fusion_subrings"]}):
            raise AssertionError(
                "source subfusion inventory differs from exhaustive subsets")
        displayed_subring_count += len(displayed_subrings)
        if assertions["adjoint_subring"] != primary["adjoint_subring"]:
            raise AssertionError("source adjoint subring differs from exact N")
        adjoint_link_count += int(assertions["adjoint_linked_ring"] is not None)

        source_grading = assertions["universal_grading"]
        exact_grading = primary["universal_grading"]
        if (
                source_grading["components"] != exact_grading["components"] or
                source_grading["degree_by_basis_label"] !=
                    exact_grading["degree_by_basis_label"]):
            raise AssertionError(
                "source universal-grading partition differs from exact N")
        if source_grading["multiplication_table"] != exact_grading[
                "multiplication_table"]:
            grading_residuals[ring] = _first_grading_witness(
                tensor, source_grading, exact_grading)

        if assertions["upper_central_series"] != primary[
                "upper_central_series"]:
            displayed = assertions["upper_central_series"]
            exact = primary["upper_central_series"]
            step = next(
                index for index, (left, right) in enumerate(zip(displayed, exact))
                if left != right)
            upper_residuals[ring] = {
                "first_mismatch_step": step,
                "source_basis_labels": displayed[step],
                "derived_basis_labels": exact[step],
                "source_step_is_subset_of_predecessor": (
                    set(displayed[step]) <= set(displayed[step - 1])),
                "source_step_is_a_fusion_subring": displayed[step] in primary[
                    "fusion_subrings"],
            }

        tensors[ring] = tensor
        derived[ring] = primary
        source[ring] = assertions

    # Every source link is a positive exact claim.  One full coefficient-wise
    # isomorphism witness is sufficient; no uniqueness or global quotient is
    # inferred from the source label.
    link_witness_count = 0
    nonidentity_link_witness_count = 0
    for ring in rings:
        assertions = source[ring]
        rows = list(assertions["proper_nontrivial_subfusion_inventory"])
        if assertions["adjoint_linked_ring"] is not None:
            rows.append({
                "basis_labels": assertions["adjoint_subring"],
                "linked_ring": assertions["adjoint_linked_ring"],
            })
        for row in rows:
            subset_tensor = PRIMARY.induced_fusion_tensor(
                tensors[ring], row["basis_labels"])
            target = row["linked_ring"]
            if target not in tensors:
                raise AssertionError("source subring link leaves pinned membership")
            witness = _one_exact_isomorphism(subset_tensor, tensors[target])
            if witness is None:
                raise AssertionError("source subring link has no exact-N witness")
            link_witness_count += 1
            if any(left != right for left, right in witness):
                nonidentity_link_witness_count += 1

    if set(upper_residuals) != EXPECTED_UPPER_SERIES_RESIDUAL_RECORDS:
        raise AssertionError("upper-series candidate residual census changed")
    if set(grading_residuals) != EXPECTED_GRADING_TABLE_RESIDUAL_RECORDS:
        raise AssertionError("grading-table candidate residual census changed")

    assert listed_permutation_count == 723
    assert displayed_automorphism_record_count == 321
    assert displayed_subring_count == 1145
    assert adjoint_link_count == 97
    assert link_witness_count == 1242
    assert nonidentity_link_witness_count > 0
    assert len(upper_residuals) == 11
    assert len(grading_residuals) == 3

    print(
        "based_ring_exact_structure_anyonwiki_integration_test=PASS "
        "pages=353 independent_source_blind_derivations=353 "
        "listed_N_automorphisms=723 exact_subfusion_inventory=1145 "
        "exact_subring_link_witnesses=1242 exact_adjoint=353 "
        "exact_grading_partitions=353 upper_series_candidate_residuals=11 "
        "grading_table_candidate_residuals=3 external_error_verdicts=0 "
        "reproduction_authority=false")


if __name__ == "__main__":
    main()
