"""Source-blind exact structural derivations from a complete fusion tensor.

The input is a complete labelled nonnegative-integer tensor.  This module
first proves the based-ring axioms, then exhausts every basis subset when it
claims a fusion-subring census.  Adjoint closure, the upper central series,
and universal grading are finite exact consequences of that same tensor.

No external record, display name, category answer, rank window, timeout, or
resource budget is an input.  The result is a process-local candidate and
does not itself grant database-reproduction, release, writer, or product
authority.
"""
from itertools import product
from math import factorial
import unicodedata

import verify_based_ring as VBR


PROFILE = "exact-based-ring-structure@candidate-v1"
REFERENCE_ID = (
    "EGNO_based_ring_adjoint_universal_grading@"
    "tensor_categories_2015_section_3_6")
UPPER_PRESENTATION_PROFILE = (
    "exact-upper-central-presentation-fibre@candidate-v1")


class BasedRingExactStructureRejected(ValueError):
    """Raised when an input or claimed exact derivation fails closed."""


def _is_int(value):
    return isinstance(value, int) and not isinstance(value, bool)


def _parse_tensor(fusion_tensor):
    required = {
        "rank", "labels", "unit_label", "coefficients",
        "zero_coefficients_implicit",
    }
    if not isinstance(fusion_tensor, dict) or set(fusion_tensor) != required:
        raise BasedRingExactStructureRejected(
            "fusion tensor does not have the exact candidate shape")
    rank = fusion_tensor["rank"]
    labels = fusion_tensor["labels"]
    unit = fusion_tensor["unit_label"]
    rows = fusion_tensor["coefficients"]
    if (
            not _is_int(rank) or rank < 1 or
            not isinstance(labels, list) or len(labels) != rank or
            any(not isinstance(label, str) or not label for label in labels) or
            len(set(labels)) != rank or unit not in labels or
            fusion_tensor["zero_coefficients_implicit"] is not True or
            not isinstance(rows, list)):
        raise BasedRingExactStructureRejected(
            "fusion tensor rank, labels, unit, or zero convention is invalid")
    coefficients = {}
    normalized_rows = []
    for row in rows:
        if (
                not isinstance(row, list) or len(row) != 4 or
                row[0] not in labels or row[1] not in labels or
                row[2] not in labels or not _is_int(row[3]) or row[3] < 1):
            raise BasedRingExactStructureRejected(
                "fusion coefficient is not a labelled positive integer")
        key = tuple(row[:3])
        if key in coefficients:
            raise BasedRingExactStructureRejected(
                "fusion tensor repeats a coordinate")
        coefficients[key] = row[3]
        normalized_rows.append([*key, row[3]])
    position = {label: index for index, label in enumerate(labels)}
    normalized_rows.sort(
        key=lambda row: (
            position[row[0]], position[row[1]], position[row[2]]))
    normalized = {
        "rank": rank,
        "labels": list(labels),
        "unit_label": unit,
        "coefficients": normalized_rows,
        "zero_coefficients_implicit": True,
    }
    supports = {
        (a, b): {
            c for c in labels if coefficients.get((a, b, c), 0) > 0}
        for a in labels for b in labels
    }
    return normalized, tuple(labels), unit, coefficients, supports, position


def _dual_map(labels, unit, coefficients):
    dual = {}
    for a in labels:
        partners = [
            b for b in labels if coefficients.get((a, b, unit), 0) == 1]
        if len(partners) != 1:
            raise BasedRingExactStructureRejected(
                "fusion-unit pairing does not define one simple dual")
        dual[a] = partners[0]
    return dual


def _based_ring_spec(normalized, dual):
    return {
        "schema_version": "BasedRingPresentationSpec@v1",
        "convention_version": "autotqft-basedring-conventions@v0-draft",
        "basis_labels": normalized["labels"],
        "unit_label": normalized["unit_label"],
        "dual": dict(dual),
        "fusion_coefficients": [
            {"a": a, "b": b, "c": c, "n": value}
            for a, b, c, value in normalized["coefficients"]
        ],
    }


def _ordered_subset(subset, labels):
    return [label for label in labels if label in subset]


def _is_fusion_subring(subset, unit, dual, supports):
    if unit not in subset or any(dual[a] not in subset for a in subset):
        return False
    return all(
        supports[a, b] <= subset for a in subset for b in subset)


def _all_fusion_subrings(labels, unit, dual, supports, position):
    nonunit = [label for label in labels if label != unit]
    subrings = []
    for mask in range(1 << len(nonunit)):
        subset = frozenset(
            [unit] + [
                label for index, label in enumerate(nonunit)
                if (mask >> index) & 1])
        if _is_fusion_subring(subset, unit, dual, supports):
            subrings.append(subset)
    subrings.sort(key=lambda subset: (
        len(subset), tuple(position[label] for label in labels
                           if label in subset)))
    return subrings


def _generated_subring(seed, labels, unit, dual, supports):
    current = set(seed) | {unit}
    while True:
        expanded = current | {dual[label] for label in current}
        for a in current:
            for b in current:
                expanded.update(supports[a, b])
        if expanded == current:
            result = frozenset(current)
            if not _is_fusion_subring(result, unit, dual, supports):
                raise AssertionError("generated closure is not a fusion subring")
            return result
        current = expanded


def _adjoint_subring(subring, labels, unit, dual, supports):
    seed = {unit}
    for label in subring:
        seed.update(supports[label, dual[label]])
    result = _generated_subring(seed, labels, unit, dual, supports)
    if not result <= subring:
        raise AssertionError("adjoint closure escaped its parent subring")
    return result


def _upper_central_series(labels, unit, dual, supports):
    series = [frozenset(labels)]
    while True:
        successor = _adjoint_subring(
            series[-1], labels, unit, dual, supports)
        if successor == series[-1]:
            return series
        if not successor < series[-1]:
            raise AssertionError("upper central series did not strictly descend")
        series.append(successor)


def _left_adjoint_components(labels, unit, adjoint, supports, position):
    neighbours = {label: {label} for label in labels}
    for a in adjoint:
        for b in labels:
            for c in supports[a, b]:
                neighbours[b].add(c)
                neighbours[c].add(b)
    components = []
    remaining = set(labels)
    while remaining:
        start = min(remaining, key=position.__getitem__)
        pending = [start]
        component = set()
        while pending:
            label = pending.pop()
            if label in component:
                continue
            component.add(label)
            pending.extend(neighbours[label] - component)
        remaining.difference_update(component)
        components.append(frozenset(component))
    components.sort(key=lambda component: (
        0 if unit in component else 1,
        min(position[label] for label in component)))
    return components


def _universal_grading(labels, unit, dual, supports, adjoint, position):
    # scientific-ref: EGNO_based_ring_adjoint_universal_grading@tensor_categories_2015_section_3_6
    components = _left_adjoint_components(
        labels, unit, adjoint, supports, position)
    component_of = {
        label: index for index, component in enumerate(components)
        for label in component
    }
    if components[component_of[unit]] != adjoint:
        raise BasedRingExactStructureRejected(
            "adjoint subring is not the neutral indecomposable component")
    if component_of[unit] != 0:
        raise AssertionError("neutral component is not first")
    table = []
    for left in components:
        row = []
        for right in components:
            targets = {
                component_of[c]
                for a in left for b in right for c in supports[a, b]
            }
            if len(targets) != 1:
                raise BasedRingExactStructureRejected(
                    "adjoint components do not define one exact product")
            row.append(targets.pop())
        table.append(row)
    order = len(components)
    if table[0] != list(range(order)) or any(
            table[index][0] != index for index in range(order)):
        raise BasedRingExactStructureRejected(
            "universal grading table has no two-sided identity")
    for a, b, c in product(range(order), repeat=3):
        if table[table[a][b]][c] != table[a][table[b][c]]:
            raise BasedRingExactStructureRejected(
                "universal grading table is not associative")
    inverses = []
    for index, component in enumerate(components):
        candidates = [
            other for other in range(order)
            if table[index][other] == 0 and table[other][index] == 0]
        if len(candidates) != 1:
            raise BasedRingExactStructureRejected(
                "universal grading component has no unique inverse")
        inverse = candidates[0]
        if {
                component_of[dual[label]] for label in component
        } != {inverse}:
            raise BasedRingExactStructureRejected(
                "component inverse disagrees with based-ring duality")
        inverses.append(inverse)
    degree_names = [str(index + 1) for index in range(order)]
    return {
        "components": [
            {
                "degree": degree_names[index],
                "basis_labels": _ordered_subset(component, labels),
            }
            for index, component in enumerate(components)
        ],
        "degree_by_basis_label": [
            [label, degree_names[component_of[label]]] for label in labels
        ],
        "multiplication_table": [
            [degree_names[target] for target in row] for row in table
        ],
        "inverse_by_degree": [
            [degree_names[index], degree_names[inverse]]
            for index, inverse in enumerate(inverses)
        ],
        "faithful": True,
        "neutral_component_equals_adjoint_subring": True,
    }


def derive(fusion_tensor):
    """Derive the complete finite exact structural profile."""
    (normalized, labels, unit, coefficients, supports,
     position) = _parse_tensor(fusion_tensor)
    dual = _dual_map(labels, unit, coefficients)
    based_ring = VBR.check(_based_ring_spec(normalized, dual))
    if based_ring["outcome"] != VBR.PROVED:
        raise BasedRingExactStructureRejected(
            "input is not an exact proved based ring: " + based_ring["detail"])
    subrings = _all_fusion_subrings(
        labels, unit, dual, supports, position)
    trivial = frozenset({unit})
    whole = frozenset(labels)
    adjoint = _adjoint_subring(
        whole, labels, unit, dual, supports)
    upper = _upper_central_series(labels, unit, dual, supports)
    return {
        "profile": PROFILE,
        "fusion_tensor": normalized,
        "based_ring_axioms": {
            "checker_profile": VBR.PROFILE,
            "outcome": VBR.PROVED,
        },
        "dual_by_basis_label": [[label, dual[label]] for label in labels],
        "fusion_subrings": [
            _ordered_subset(subring, labels) for subring in subrings],
        "proper_nontrivial_fusion_subrings": [
            _ordered_subset(subring, labels) for subring in subrings
            if subring not in (trivial, whole)],
        "adjoint_subring": _ordered_subset(adjoint, labels),
        "upper_central_series": [
            _ordered_subset(subring, labels) for subring in upper],
        "universal_grading": _universal_grading(
            labels, unit, dual, supports, adjoint, position),
        "scientific_reference_id": REFERENCE_ID,
        "source_blind": True,
        "external_source_bytes_consumed": False,
        "pinned_snapshot_counts_are_capability_limits": False,
        "external_reproduction_authority_granted": False,
        "release_authority_granted": False,
        "writer_authority_granted": False,
        "product_authority_granted": False,
    }


def validate(result):
    if not isinstance(result, dict) or "fusion_tensor" not in result:
        raise BasedRingExactStructureRejected(
            "exact structure result is not an object")
    expected = derive(result["fusion_tensor"])
    if result != expected:
        raise BasedRingExactStructureRejected(
            "exact structure result differs from a fresh derivation")
    return result


def validate_listed_automorphisms(fusion_tensor, permutations):
    """Check every source-listed permutation; make no completeness claim."""
    result = derive(fusion_tensor)
    normalized, labels, unit, coefficients, _supports, _position = _parse_tensor(
        result["fusion_tensor"])
    del normalized
    if not isinstance(permutations, list):
        raise BasedRingExactStructureRejected(
            "listed automorphisms are not an array")
    checked = []
    for mapping in permutations:
        if (
                not isinstance(mapping, dict) or set(mapping) != set(labels) or
                set(mapping.values()) != set(labels) or mapping[unit] != unit):
            raise BasedRingExactStructureRejected(
                "listed permutation is not a unit-preserving basis bijection")
        for a, b, c in product(labels, repeat=3):
            if coefficients.get((a, b, c), 0) != coefficients.get(
                    (mapping[a], mapping[b], mapping[c]), 0):
                raise BasedRingExactStructureRejected(
                    "listed permutation does not preserve exact N")
        checked.append([[label, mapping[label]] for label in labels])
    return {
        "checked_permutations": checked,
        "every_listed_permutation_preserves_exact_N": True,
        "complete_automorphism_group_claimed": False,
    }


def induced_fusion_tensor(fusion_tensor, subset):
    """Return the exact tensor induced on one proved fusion-subring subset."""
    result = derive(fusion_tensor)
    normalized, labels, unit, coefficients, supports, _position = _parse_tensor(
        result["fusion_tensor"])
    del normalized
    if (
            not isinstance(subset, list) or len(subset) != len(set(subset)) or
            any(label not in labels for label in subset)):
        raise BasedRingExactStructureRejected(
            "induced fusion-subring subset is malformed")
    selected = frozenset(subset)
    dual = dict(result["dual_by_basis_label"])
    if not _is_fusion_subring(selected, unit, dual, supports):
        raise BasedRingExactStructureRejected(
            "requested subset is not an exact fusion subring")
    ordered = _ordered_subset(selected, labels)
    return {
        "rank": len(ordered),
        "labels": ordered,
        "unit_label": unit,
        "coefficients": [
            [a, b, c, coefficients[a, b, c]]
            for a in ordered for b in ordered for c in ordered
            if coefficients.get((a, b, c), 0) > 0
        ],
        "zero_coefficients_implicit": True,
    }


def _source_upper_inputs(transitions, ring_tokens, rank):
    if not isinstance(transitions, list):
        raise BasedRingExactStructureRejected(
            "source upper-central transitions are not a list")
    normalized = []
    parent_rank = rank
    for row in transitions:
        parent_labels = [str(index) for index in range(1, parent_rank + 1)]
        if (
                not isinstance(row, list) or not row or
                len(row) != len(set(row)) or "1" not in row or
                any(label not in parent_labels for label in row) or
                row != [label for label in parent_labels if label in row] or
                len(row) >= parent_rank):
            raise BasedRingExactStructureRejected(
                "source upper-central row is not a strict ordered local subset")
        normalized.append(list(row))
        parent_rank = len(row)
    if (
            not isinstance(ring_tokens, list) or
            len(ring_tokens) != (len(normalized) + 1 if normalized else 0)):
        raise BasedRingExactStructureRejected(
            "source upper-central ring-token lineage has the wrong length")
    checked_tokens = []
    for token in ring_tokens:
        if (
                not isinstance(token, str) or not token or
                unicodedata.normalize("NFC", token) != token or
                any(ord(character) < 32 for character in token)):
            raise BasedRingExactStructureRejected(
                "source upper-central ring token is not portable NFC text")
        checked_tokens.append(token)
    return normalized, checked_tokens


def _canonical_induced_tensor(parent, subset):
    normalized, labels, unit, coefficients, supports, _position = _parse_tensor(
        parent)
    del normalized
    selected = frozenset(subset)
    dual = _dual_map(labels, unit, coefficients)
    if not _is_fusion_subring(selected, unit, dual, supports):
        raise BasedRingExactStructureRejected(
            "upper-central canonical child is not a fusion subring")
    ordered = _ordered_subset(selected, labels)
    names = [str(index) for index in range(1, len(ordered) + 1)]
    rename = dict(zip(ordered, names))
    if rename.get(unit) != "1":
        raise BasedRingExactStructureRejected(
            "upper-central canonical child did not retain the unit first")
    return {
        "rank": len(ordered),
        "labels": names,
        "unit_label": "1",
        "coefficients": [
            [rename[a], rename[b], rename[c], coefficients[a, b, c]]
            for a in ordered for b in ordered for c in ordered
            if coefficients.get((a, b, c), 0) > 0
        ],
        "zero_coefficients_implicit": True,
    }, ordered


def reconcile_upper_central_presentation_fibre(
        fusion_tensor, source_transitions, source_ring_display_tokens):
    """Reconcile unanchored source-local coordinates without choosing a map.

    The first source transition is expressed in the external record's own
    labelled presentation and must therefore agree literally.  Every later
    transition is expressed in a new child presentation for which the source
    supplies no inter-presentation map.  The exact complete fibre is retained
    in factorized form: all unit-preserving bijections from the displayed
    adjoint subset to the independently derived adjoint subset, independently
    crossed with all complement bijections.  This loses no maps and does not
    turn an arbitrary relabelling into scientific data.
    """
    result = derive(fusion_tensor)
    normalized, labels, unit, _coefficients, _supports, position = _parse_tensor(
        result["fusion_tensor"])
    if unit != "1" or list(labels) != [
            str(index) for index in range(1, len(labels) + 1)]:
        raise BasedRingExactStructureRejected(
            "AnyonWiki upper-central coordinates are not contiguous with unit 1")
    transitions, ring_tokens = _source_upper_inputs(
        source_transitions, source_ring_display_tokens, len(labels))
    exact_series = result["upper_central_series"]
    if len(transitions) != len(exact_series) - 1:
        raise BasedRingExactStructureRejected(
            "source upper-central transition count differs from exact N")

    parent = normalized
    parent_to_original = {label: label for label in labels}
    rows = []
    for ordinal, source_subset in enumerate(transitions, 1):
        parent_result = derive(parent)
        exact_subset = parent_result["adjoint_subring"]
        parent_labels = parent_result["fusion_tensor"]["labels"]
        if len(source_subset) != len(exact_subset):
            raise BasedRingExactStructureRejected(
                "source upper-central rank differs from exact N")
        if ordinal == 1:
            if source_subset != exact_subset:
                raise BasedRingExactStructureRejected(
                    "anchored first upper-central subset differs from exact N")
            witness = [[label, label] for label in parent_labels]
            fibre = {
                "representation": "exact-singleton-explicit-map@v1",
                "cardinality": 1,
                "source_to_canonical_witness": witness,
                "complete": True,
            }
        else:
            source_adjoint_nonunit = [
                label for label in source_subset if label != "1"]
            canonical_adjoint_nonunit = [
                label for label in exact_subset if label != "1"]
            source_complement = [
                label for label in parent_labels
                if label not in source_subset]
            canonical_complement = [
                label for label in parent_labels
                if label not in exact_subset]
            if (
                    len(source_adjoint_nonunit) !=
                    len(canonical_adjoint_nonunit) or
                    len(source_complement) != len(canonical_complement)):
                raise AssertionError("upper-central fibre blocks changed size")
            witness_map = {
                "1": "1",
                **dict(zip(
                    source_adjoint_nonunit, canonical_adjoint_nonunit)),
                **dict(zip(source_complement, canonical_complement)),
            }
            if (
                    set(witness_map) != set(parent_labels) or
                    set(witness_map.values()) != set(parent_labels) or
                    {witness_map[label] for label in source_subset} !=
                    set(exact_subset)):
                raise AssertionError("upper-central fibre witness is invalid")
            fibre = {
                "representation": (
                    "factorized-all-unit-preserving-bijections@v1"),
                "fixed_pairs": [["1", "1"]],
                "source_adjoint_nonunit_domain": source_adjoint_nonunit,
                "canonical_adjoint_nonunit_codomain":
                    canonical_adjoint_nonunit,
                "source_complement_domain": source_complement,
                "canonical_complement_codomain": canonical_complement,
                "cardinality": (
                    factorial(len(source_adjoint_nonunit)) *
                    factorial(len(source_complement))),
                "source_to_canonical_witness": [
                    [label, witness_map[label]] for label in parent_labels],
                "complete": True,
            }
        original_image = sorted(
            {parent_to_original[label] for label in exact_subset},
            key=position.__getitem__)
        if original_image != exact_series[ordinal]:
            raise BasedRingExactStructureRejected(
                "presentation fibre changed the exact original-basis series")
        child, ordered_subset = _canonical_induced_tensor(
            parent, exact_subset)
        child_to_original = {
            str(index): parent_to_original[label]
            for index, label in enumerate(ordered_subset, 1)}
        rows.append({
            "ordinal": ordinal,
            "source_parent_presentation_anchored": ordinal == 1,
            "source_transition_basis_labels": list(source_subset),
            "canonical_parent_adjoint_basis_labels": list(exact_subset),
            "image_in_original_presentation": original_image,
            "canonical_child_fusion_tensor": child,
            "coordinate_fibre": fibre,
            "all_coordinate_maps_have_same_original_image": True,
        })
        parent = child
        parent_to_original = child_to_original

    return {
        "profile": UPPER_PRESENTATION_PROFILE,
        "source_ring_display_tokens": ring_tokens,
        "transitions": rows,
        "exact_original_presentation_upper_central_series": exact_series,
        "presentation_independent_upper_central_science_reproduced": True,
        "source_supplied_inter_presentation_map": False,
        "unique_inter_presentation_map_claimed": False,
        "generator_internal_presentation_reconstructed": False,
        "source_ring_display_name_truth_validated": False,
        "coordinate_fibres_complete": True,
        "pinned_snapshot_counts_are_capability_limits": False,
        "external_reproduction_authority_granted": False,
        "release_authority_granted": False,
        "writer_authority_granted": False,
        "product_authority_granted": False,
    }
