"""Focused fail-closed tests for based-ring scientific page inventory."""
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(__file__))

import anyonwiki_based_ring_scientific_inventory as INVENTORY


RING = "FR_1_1_0_1"


def _page(categorifications=b"", modular_absent=True, references=False):
    modular = (
        b"This fusion ring does not provide any representations of "
        b"$SL_2(\\mathbb{Z}).$\n" if modular_absent else b"S/T data\n")
    sections = [
        (b"Fusion Rules", (
            b"$$\n\\begin{array}{|l|}\n\\hline\n"
            b" \\mathbf{1} \\\\\n\\hline\n\\end{array}\n$$\n")),
        (b"Frobenius-Perron Dimensions", b"dimensions\n"),
        (b"Characters", b"characters\n"),
        (b"Representations of $SL_2(\\mathbb{Z})$", modular),
        (b"Adjoint Subring", (
            b"The [ adjoint subring ]({% link "
            b"pages/Concepts/AdjointBasedSubring.md %}) is the ring itself.\n\n"
            b"The [ upper central series ]({% link "
            b"pages/Concepts/AdjointBasedSubring.md %}) is trivial.\n")),
        (b"Universal grading", (
            b"This fusion ring allows only the trivial grading.\n")),
        (b"Categorifications", categorifications),
        (b"Data", b"links\n"),
    ]
    if references:
        sections.append((b"References", b"citation\n"))
    raw = (
        b"---\ntitle: fixture\nlayout: default\n---\n"
        b"# source title\n\n")
    return raw + b"".join(
        b"# " + name + b"\n\n" + body for name, body in sections)


def _must_fail(action):
    try:
        action()
    except INVENTORY.AnyonWikiBasedRingInventoryRejected:
        return
    raise AssertionError("invalid based-ring page inventory was accepted")


def main():
    raw = _page(references=True)
    result = INVENTORY.partition_page(raw, RING)
    assert result["exact_byte_partition"] is True
    assert result["scientific_truth_validated"] is False
    unicode_raw = raw.replace(b'# source title', '# cafe\u0301'.encode())
    assert INVENTORY.partition_page(unicode_raw, RING)['exact_byte_partition'] is True
    assert INVENTORY._decoded_heading('cafe\u0301'.encode()) == 'cafe\u0301'
    assert INVENTORY.fusion_tensor_from_page(raw, RING) == {
        "rank": 1,
        "labels": ["1"],
        "unit_label": "1",
        "coefficients": [["1", "1", "1", 1]],
        "zero_coefficients_implicit": True,
    }
    assert INVENTORY.fusion_tensor_from_multtab(
        b"1,1,1,1\n", RING) == INVENTORY.fusion_tensor_from_page(raw, RING)
    structure = INVENTORY.scientific_structure_assertions_from_page(raw, RING)
    assert structure["listed_automorphism_permutations"] == []
    assert structure["automorphism_permutations_displayed"] is False
    assert structure["proper_nontrivial_subfusion_inventory"] == []
    assert structure["subfusion_inventory_displayed"] is False
    assert structure["adjoint_subring"] == ["1"]
    assert structure["upper_central_series_display"] == {
        "transition_basis_labels": [],
        "source_ring_display_tokens": [],
        "rank_sequence": [1],
        "transition_labels_are_local_to_each_parent_presentation": True,
        "inter_presentation_maps_supplied_by_source": False,
    }
    assert structure["universal_grading"]["multiplication_table"] == [["1"]]
    assert structure["source_assertions_validated"] is False
    assert [row["field_family"] for row in result["field_families"]] == [
        "source-preamble", "source-title", *INVENTORY.EXPECTED_SECTIONS,
        "References"]
    branches = {
        row["field_family"]: row.get("source_branch")
        for row in result["field_families"]}
    assert branches["Categorifications"] == "SOURCE_FIELD_ABSENT"
    assert branches[r"Representations of $SL_2(\mathbb{Z})$"] == (
        "SOURCE_AVAILABILITY_ABSENT_NOT_NONEXISTENCE")

    negative = _page(categorifications=(
        b"This fusion ring has no categorifications because of a criterion.\n"))
    negative_result = INVENTORY.partition_page(negative, RING)
    assert next(
        row["source_branch"] for row in negative_result["field_families"]
        if row["field_family"] == "Categorifications") == (
            "SOURCE_NEGATIVE_FUSION_CRITERION_ASSERTION")

    _must_fail(lambda: INVENTORY.partition_page(
        raw.replace(b"# Characters\n", b"# Unknown Science\n"), RING))
    _must_fail(lambda: INVENTORY.partition_page(
        raw.replace(
            b"# Characters\n\ncharacters\n",
            b"# Characters\n\ncharacters\n# Characters\n\nduplicate\n"),
        RING))
    _must_fail(lambda: INVENTORY.partition_page(raw[:-1], "../private"))
    _must_fail(lambda: INVENTORY.partition_page(raw + b"\r", RING))
    _must_fail(lambda: INVENTORY.scientific_structure_assertions_from_page(
        raw.replace(b"The [ upper central series ]", b"The untyped series"),
        RING))
    _must_fail(lambda: INVENTORY.scientific_structure_assertions_from_page(
        raw.replace(
            b"is trivial.",
            b"is trivial. is the following: $$ invalid $$"),
        RING))

    adjoint, linked, upper = INVENTORY._source_adjoint_and_upper_series(
        b"Elements $$ \\mathbf{1}, \\mathbf{2} $$, form the "
        b"[ adjoint subring ]({% link concept %})"
        b"[ $$ \\mathbb{Z}_2 $$ ]({% link "
        b"pages/FRPages/FR_2_1_0_1.md %}).\n\n"
        b"The [ upper central series ]({% link concept %}) is the following:\n" +
        '$$\n\\text{e\u0301} \\underset{ \\mathbf{1}, \\mathbf{2} }'.encode() +
        b"{\\supset} \\mathbb{Z}_2 \\underset{ \\mathbf{1} }"
        b"{\\supset} \\text{Trivial}\n$$\n",
        ["1", "2"])
    assert adjoint == ["1", "2"]
    assert linked == "FR_2_1_0_1"
    assert upper["transition_basis_labels"] == [["1", "2"], ["1"]]
    assert upper["source_ring_display_tokens"] == [
        '\\text{e\u0301}', r"\mathbb{Z}_2", r"\text{Trivial}"]

    with tempfile.TemporaryDirectory() as root:
        os.makedirs(os.path.join(root, "pages", "Lists"))
        os.makedirs(os.path.join(root, "pages", "FRPages"))
        os.makedirs(os.path.join(
            root, "data", "FusionRings", RING))
        with open(os.path.join(root, "pages", "Lists", "losmffr.md"), "wb") as handle:
            handle.write(
                b"{% link pages/FRPages/FR_1_1_0_1.md %}\n")
        with open(os.path.join(root, "pages", "FRPages", RING + ".md"), "wb") as handle:
            handle.write(raw)
        with open(os.path.join(
                root, "data", "FusionRings", RING, "multtab.csv"), "wb") as handle:
            handle.write(b"1,1,1,1\n")
        census = INVENTORY.census(root)
        assert census["pinned_snapshot_page_count"] == 1
        assert census["all_listed_pages_exactly_partitioned"] is True
        assert census["page_csv_exact_fusion_correlations_complete"] is True
        assert census["pinned_counts_are_capability_limits"] is False
        with open(os.path.join(
                root, "pages", "FRPages", "FR_2_1_0_1.md"), "wb") as handle:
            handle.write(raw)
        _must_fail(lambda: INVENTORY.census(root))

    _must_fail(lambda: INVENTORY.fusion_tensor_from_page(
        raw.replace(b"\\mathbf{1}", b"2\\mathbf{1}"), RING))
    _must_fail(lambda: INVENTORY.fusion_tensor_from_multtab(
        b"1,1,1,1\n1,1,1,1\n", RING))

    print(
        "anyonwiki_based_ring_scientific_inventory_test=PASS lossless exact "
        "field-family partition, page/CSV exact-N correlation, scientific/"
        "metadata obligations, source branch polarity, and membership "
        "fail-closure")


if __name__ == "__main__":
    main()
