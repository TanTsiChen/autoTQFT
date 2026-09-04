"""Current pinned AnyonWiki exact-N structural comparison audit.

This is not an external-error verdict and not a reproduction gate.  It proves
the source-blind structural calculation twice, parses the source assertions
separately, closes every exact match, and retains every mismatch as a named
candidate residual for the stricter external-error review ladder.
"""
from itertools import permutations, product
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import unicodedata

sys.path.insert(0, os.path.dirname(__file__))

import anyonwiki_based_ring_scientific_inventory as SOURCE
import based_ring_exact_structure as PRIMARY
import based_ring_exact_structure_independent as INDEPENDENT


# Snapshot regression facts, never rank, capability, or search bounds.
EXPECTED_GRADING_TABLE_RESIDUAL_RECORDS = {
    "FR_9_1_4_3", "FR_9_1_4_4", "FR_9_1_6_5",
}


def _require_pinned_source(root):
    registry_path = Path(__file__).resolve().parent.parent / "sources" / (
        "manifest.json")
    registry = json.loads(registry_path.read_text(encoding="utf-8"))
    source = registry["sources"]["anyonwiki"]
    registered_heads = {
        source["git_head"],
        source["public_membership_snapshot"]["components"]["git_head"],
    }
    if registry.get("schema") != "sources-manifest@v3" or len(
            registered_heads) != 1:
        raise AssertionError("registered AnyonWiki snapshot is inconsistent")
    expected_head = registered_heads.pop()
    head = subprocess.run(
        ["git", "-C", os.fspath(root), "rev-parse", "HEAD"],
        check=True, capture_output=True, text=True, timeout=30,
    ).stdout.strip().lower()
    if head != expected_head:
        raise AssertionError("configured AnyonWiki checkout is not pinned")
    status = subprocess.run(
        [
            "git", "-C", os.fspath(root), "status", "--porcelain=v1",
            "--untracked-files=all", "--", "pages/FRPages",
            "data/FusionRings",
        ],
        check=True, capture_output=True, timeout=30,
    ).stdout
    if status:
        raise AssertionError("configured AnyonWiki scientific inputs are dirty")


def _independent_universal_grading(raw, ring):
    """Parse only the grading display without using the inventory parser."""
    match = re.search(
        rb"(?ms)^# Universal grading\s*\n(.*?)(?=^# |\Z)", raw)
    if match is None:
        raise AssertionError("independent universal-grading section is absent")
    body = match.group(1)
    rank = int(ring.split("_")[1])
    basis = [str(index) for index in range(1, rank + 1)]
    if b"This fusion ring allows only the trivial grading." in body:
        return {
            "source_group_name_token": "trivial",
            "degree_by_basis_label": [[label, "1"] for label in basis],
            "multiplication_table": [["1"]],
        }
    pairs = re.findall(
        rb"\\text\{deg\}\(\\mathbf\{([0-9]+)\}\)\s*=\s*"
        rb"\\mathbf\{([0-9]+)\}'", body)
    if (
            len(pairs) != rank or
            [left.decode("ascii") for left, _right in pairs] != basis):
        raise AssertionError("independent grading degree map is incomplete")
    degree_by_basis = [
        [left.decode("ascii"), right.decode("ascii")]
        for left, right in pairs]
    degrees = sorted(
        {right for _left, right in degree_by_basis}, key=int)
    if degrees != [str(index) for index in range(1, len(degrees) + 1)]:
        raise AssertionError(
            "independent grading degree labels are not contiguous")
    name = re.search(
        rb"where the degrees form the group\s*\$\$\s*(.*?)\s*\$\$\s*"
        rb"with multiplication table:", body, re.S)
    if name is None:
        raise AssertionError("independent grading group name is absent")
    table = re.search(
        rb"\\begin\{array\}\{\|([l]+)\|\}\s*\\hline\s*"
        rb"(.*?)\\hline\s*\\end\{array\}", body, re.S)
    if table is None or len(table.group(1)) != len(degrees):
        raise AssertionError("independent grading table has the wrong rank")
    rows = [
        row.strip()
        for row in re.split(rb"\\\\\s*(?:\n|$)", table.group(2))
        if row.strip()]
    if len(rows) != len(degrees):
        raise AssertionError("independent grading table row count changed")
    decoded_table = []
    for row in rows:
        decoded = []
        for cell in row.split(b"&"):
            token = re.fullmatch(
                rb"\\mathbf\{([0-9]+)\}'", cell.strip())
            if token is None:
                raise AssertionError(
                    "independent grading table cell is malformed")
            decoded.append(token.group(1).decode("ascii"))
        if len(decoded) != len(degrees) or any(
                value not in degrees for value in decoded):
            raise AssertionError(
                "independent grading table leaves its degree set")
        decoded_table.append(decoded)
    group_name = name.group(1).decode("utf-8")
    if unicodedata.normalize("NFC", group_name) != group_name:
        raise AssertionError("independent grading group name is not NFC")
    return {
        "source_group_name_token": group_name,
        "degree_by_basis_label": degree_by_basis,
        "multiplication_table": decoded_table,
    }


def _group_operation(table):
    if not isinstance(table, list) or not table:
        raise AssertionError("grading group table is empty")
    labels = [str(index) for index in range(1, len(table) + 1)]
    if any(
            not isinstance(row, list) or len(row) != len(labels) or
            any(value not in labels for value in row)
            for row in table):
        raise AssertionError("grading group table is not square")
    operation = {
        (labels[left], labels[right]): table[left][right]
        for left in range(len(labels)) for right in range(len(labels))}
    unit = labels[0]
    if any(
            operation[unit, value] != value or
            operation[value, unit] != value
            for value in labels):
        raise AssertionError("grading group identity failed")
    if any(
            operation[operation[a, b], c] != operation[a, operation[b, c]]
            for a, b, c in product(labels, repeat=3)):
        raise AssertionError("grading group associativity failed")
    for value in labels:
        inverses = [
            other for other in labels
            if operation[value, other] == unit and
            operation[other, value] == unit]
        if len(inverses) != 1:
            raise AssertionError("grading group inverse failed")
    return labels, operation


def _group_isomorphism_counts(left_table, right_table,
                              left_degrees=None, right_degrees=None):
    left, left_operation = _group_operation(left_table)
    right, right_operation = _group_operation(right_table)
    if len(left) != len(right):
        return 0, 0
    left_degrees = left_degrees or {}
    right_degrees = right_degrees or {}
    total = 0
    degree_compatible = 0
    for tail in permutations(right[1:]):
        mapping = {left[0]: right[0], **dict(zip(left[1:], tail))}
        if any(
                mapping[left_operation[a, b]] !=
                right_operation[mapping[a], mapping[b]]
                for a, b in product(left, repeat=2)):
            continue
        total += 1
        if all(
                mapping[left_degrees[label]] == right_degrees[label]
                for label in left_degrees):
            degree_compatible += 1
    return total, degree_compatible


def _operation_table(elements, multiply):
    position = {value: index for index, value in enumerate(elements)}
    if not elements or len(position) != len(elements):
        raise AssertionError("named grading group has repeated elements")
    labels = [str(index + 1) for index in range(len(elements))]
    table = []
    for left in elements:
        row = []
        for right in elements:
            value = multiply(left, right)
            if value not in position:
                raise AssertionError("named grading group is not closed")
            row.append(labels[position[value]])
        table.append(row)
    _group_operation(table)
    return table


def _named_group_table(token):
    if token == "trivial":
        return [["1"]]
    factors = []
    for part in token.split(r"\times "):
        match = re.fullmatch(r"\\mathbb\{Z\}_([0-9]+)", part)
        if match is None:
            factors = []
            break
        factors.append(int(match.group(1)))
    if factors and all(factor >= 2 for factor in factors):
        elements = list(product(*[range(factor) for factor in factors]))
        return _operation_table(
            elements,
            lambda left, right: tuple(
                (left[index] + right[index]) % factors[index]
                for index in range(len(factors))))
    dihedral = re.fullmatch(r"D_([0-9]+)", token)
    if dihedral is not None:
        order = int(dihedral.group(1))
        if order < 3:
            raise AssertionError("named dihedral parameter is below three")
        elements = [
            (rotation, reflection)
            for reflection in (0, 1) for rotation in range(order)]
        return _operation_table(
            elements,
            lambda left, right: (
                (left[0] + (-1 if left[1] else 1) * right[0]) % order,
                (left[1] + right[1]) % 2))
    if token == r"\text{Q}":
        elements = [
            (sign, basis) for basis in range(4) for sign in (1, -1)]
        positive = {
            (0, 0): (1, 0), (0, 1): (1, 1),
            (0, 2): (1, 2), (0, 3): (1, 3),
            (1, 0): (1, 1), (2, 0): (1, 2), (3, 0): (1, 3),
            (1, 1): (-1, 0), (2, 2): (-1, 0), (3, 3): (-1, 0),
            (1, 2): (1, 3), (2, 3): (1, 1), (3, 1): (1, 2),
            (2, 1): (-1, 3), (3, 2): (-1, 1), (1, 3): (-1, 2),
        }

        def multiply(left, right):
            sign, basis = positive[left[1], right[1]]
            return left[0] * right[0] * sign, basis

        return _operation_table(elements, multiply)
    raise AssertionError("grading group name escaped the registered grammar")


def _independent_upper_central_display(raw, ring):
    """Parse the source display without calling the inventory parser."""
    match = re.search(
        rb"(?ms)^# Adjoint Subring\s*\n(.*?)(?=^# Universal grading\s*$)",
        raw)
    if match is None:
        raise AssertionError("independent upper-central section is absent")
    body = match.group(1)
    divider = b"The [ upper central series ]"
    if divider not in body:
        raise AssertionError("independent upper-central divider is absent")
    tail = body.split(divider, 1)[1]
    rank = int(ring.split("_")[1])
    trivial_branch = b"is trivial." in tail
    displayed_branch_count = tail.count(b"is the following:")
    if trivial_branch == (displayed_branch_count > 0) or displayed_branch_count > 1:
        raise AssertionError("independent upper-central branch is ambiguous")
    if trivial_branch:
        transitions = []
        tokens = []
    elif displayed_branch_count == 1:
        branches = tail.split(b"is the following:", 1)
        if len(branches) != 2:
            raise AssertionError("independent formula marker is not unique")
        formula = re.fullmatch(
            rb"\s*\$\$\s*(.*?)\s*\$\$\s*", branches[1], re.S)
        if formula is None:
            raise AssertionError("independent displayed formula is malformed")
        formula = formula.group(1)
        matches = list(re.finditer(
            rb"\\underset\{(.*?)\}\{\\supset\}", formula, re.S))
        if not matches:
            raise AssertionError("independent formula has no transition")
        raw_tokens = []
        cursor = 0
        for step in matches:
            raw_tokens.append(formula[cursor:step.start()])
            cursor = step.end()
        raw_tokens.append(formula[cursor:])
        tokens = []
        for raw_token in raw_tokens:
            token = b" ".join(raw_token.split()).decode("utf-8")
            if (
                    not token or unicodedata.normalize("NFC", token) != token or
                    any(ord(character) < 32 for character in token)):
                raise AssertionError(
                    "independent ring display token is not portable")
            tokens.append(token)
        transitions = []
        parent_rank = rank
        for step in matches:
            compact = re.sub(rb"\s+", b"", step.group(1))
            labels = [
                value.decode("ascii") for value in re.findall(
                    rb"\\mathbf\{([0-9]+)\}", compact)]
            expected = b",".join(
                b"\\mathbf{" + value.encode("ascii") + b"}"
                for value in labels)
            local = [str(index) for index in range(1, parent_rank + 1)]
            if (
                    not labels or compact != expected or
                    labels != [value for value in local if value in labels] or
                    "1" not in labels or len(labels) >= parent_rank):
                raise AssertionError(
                    "independent upper-central local subset is invalid")
            transitions.append(labels)
            parent_rank = len(labels)
        if len(tokens) != len(transitions) + 1:
            raise AssertionError("independent lineage partition changed")
    else:  # pragma: no cover - the exclusive branch check above is exhaustive.
        raise AssertionError("independent upper-central branch partition failed")
    return {
        "transition_basis_labels": transitions,
        "source_ring_display_tokens": tokens,
        "rank_sequence": [rank] + [len(row) for row in transitions],
        "transition_labels_are_local_to_each_parent_presentation": True,
        "inter_presentation_maps_supplied_by_source": False,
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
    _require_pinned_source(root)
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
    upper_transition_count = 0
    upper_multistep_record_count = 0
    upper_nontrivial_record_count = 0
    upper_ring_display_token_count = 0
    upper_complete_coordinate_fibre_count = 0
    upper_nonunique_coordinate_fibre_count = 0
    upper_coordinate_fibre_cardinality_sum = 0
    upper_coordinate_fibre_cardinality_max = 0
    grading_residuals = {}
    independent_grading_parse_count = 0
    grading_group_name_match_count = 0
    grading_abstractly_isomorphic_residual_count = 0
    grading_degree_compatible_residual_count = 0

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
        independent_grading = _independent_universal_grading(page_raw, ring)
        if independent_grading != {
                key: source_grading[key] for key in (
                    "source_group_name_token",
                    "degree_by_basis_label",
                    "multiplication_table")}:
            raise AssertionError(
                "primary and independent universal-grading parses differ")
        independent_grading_parse_count += 1
        if (
                source_grading["components"] != exact_grading["components"] or
                source_grading["degree_by_basis_label"] !=
                    exact_grading["degree_by_basis_label"]):
            raise AssertionError(
                "source universal-grading partition differs from exact N")
        source_degrees = dict(source_grading["degree_by_basis_label"])
        exact_degrees = dict(exact_grading["degree_by_basis_label"])
        source_labels, _source_operation = _group_operation(
            source_grading["multiplication_table"])
        exact_labels, _exact_operation = _group_operation(
            exact_grading["multiplication_table"])
        if (
                set(source_degrees.values()) != set(source_labels) or
                set(exact_degrees.values()) != set(exact_labels)):
            raise AssertionError("universal-grading degree map is not onto")
        group_name_matches, _unused = _group_isomorphism_counts(
            source_grading["multiplication_table"],
            _named_group_table(source_grading["source_group_name_token"]))
        if group_name_matches < 1:
            raise AssertionError(
                "source grading group name differs from its displayed table")
        grading_group_name_match_count += 1
        abstract_count, compatible_count = _group_isomorphism_counts(
            source_grading["multiplication_table"],
            exact_grading["multiplication_table"],
            source_degrees, exact_degrees)
        if abstract_count < 1:
            raise AssertionError(
                "source and exact grading groups are not abstractly "
                "isomorphic")
        if source_grading["multiplication_table"] != exact_grading[
                "multiplication_table"]:
            grading_residuals[ring] = _first_grading_witness(
                tensor, source_grading, exact_grading)
            grading_abstractly_isomorphic_residual_count += 1
            grading_degree_compatible_residual_count += int(
                compatible_count > 0)
            if compatible_count != 0:
                raise AssertionError(
                    "grading residual is removed by a degree-compatible "
                    "relabelling")
        elif compatible_count < 1:
            raise AssertionError(
                "matching grading table has no degree-compatible identity")

        source_upper = assertions["upper_central_series_display"]
        if source_upper != _independent_upper_central_display(page_raw, ring):
            raise AssertionError(
                "primary and independent upper-central source parses differ")
        exact_rank_sequence = [
            len(subset) for subset in primary["upper_central_series"]]
        if source_upper["rank_sequence"] != exact_rank_sequence:
            raise AssertionError(
                "source upper-central rank sequence differs from exact N")
        transitions = source_upper["transition_basis_labels"]
        primary_fibre = PRIMARY.reconcile_upper_central_presentation_fibre(
            tensor, transitions, source_upper["source_ring_display_tokens"])
        independent_fibre = (
            INDEPENDENT.reconcile_upper_central_presentation_fibre(
                tensor, transitions,
                source_upper["source_ring_display_tokens"]))
        if independent_fibre != primary_fibre:
            raise AssertionError(
                "independent upper-central presentation fibre changed")
        if not primary_fibre["coordinate_fibres_complete"]:
            raise AssertionError("upper-central coordinate fibre is incomplete")
        for row in primary_fibre["transitions"]:
            cardinality = row["coordinate_fibre"]["cardinality"]
            if type(cardinality) is not int or cardinality < 1:
                raise AssertionError(
                    "upper-central coordinate fibre cardinality is invalid")
            upper_complete_coordinate_fibre_count += 1
            upper_nonunique_coordinate_fibre_count += int(cardinality > 1)
            upper_coordinate_fibre_cardinality_sum += cardinality
            upper_coordinate_fibre_cardinality_max = max(
                upper_coordinate_fibre_cardinality_max, cardinality)
        upper_transition_count += len(transitions)
        upper_multistep_record_count += int(len(transitions) > 1)
        upper_nontrivial_record_count += int(bool(transitions))
        upper_ring_display_token_count += len(
            source_upper["source_ring_display_tokens"])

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

    if set(grading_residuals) != EXPECTED_GRADING_TABLE_RESIDUAL_RECORDS:
        raise AssertionError("grading-table candidate residual census changed")

    assert listed_permutation_count == 723
    assert displayed_automorphism_record_count == 321
    assert displayed_subring_count == 1145
    assert adjoint_link_count == 97
    assert link_witness_count == 1242
    assert nonidentity_link_witness_count > 0
    assert upper_transition_count == 172
    assert upper_multistep_record_count == 47
    assert upper_ring_display_token_count == (
        upper_transition_count + upper_nontrivial_record_count)
    assert upper_complete_coordinate_fibre_count == upper_transition_count
    assert upper_nonunique_coordinate_fibre_count > 0
    assert upper_coordinate_fibre_cardinality_sum >= upper_transition_count
    assert upper_coordinate_fibre_cardinality_max > 1
    assert len(grading_residuals) == 3
    assert independent_grading_parse_count == 353
    assert grading_group_name_match_count == 353
    assert grading_abstractly_isomorphic_residual_count == 3
    assert grading_degree_compatible_residual_count == 0

    print(
        "based_ring_exact_structure_anyonwiki_integration_test=PASS "
        "pages=353 independent_source_blind_derivations=353 "
        "listed_N_automorphisms=723 exact_subfusion_inventory=1145 "
        "exact_subring_link_witnesses=1242 exact_adjoint=353 "
        "exact_grading_partitions=353 exact_upper_series_rank_sequences=353 "
        "independent_grading_source_parses=353 "
        "grading_group_name_matches=353 "
        "abstractly_isomorphic_grading_residuals=3 "
        "degree_compatible_grading_residuals=0 "
        f"upper_series_ring_display_tokens={upper_ring_display_token_count} "
        f"complete_coordinate_fibres={upper_complete_coordinate_fibre_count} "
        f"nonunique_coordinate_fibres={upper_nonunique_coordinate_fibre_count} "
        f"coordinate_fibre_cardinality_sum="
        f"{upper_coordinate_fibre_cardinality_sum} "
        f"coordinate_fibre_cardinality_max="
        f"{upper_coordinate_fibre_cardinality_max} "
        "upper_series_multistep_coordinate_fibres_reconciled=47 "
        "grading_table_candidate_residuals=3 external_error_verdicts=0 "
        "reproduction_authority=false")


if __name__ == "__main__":
    main()
