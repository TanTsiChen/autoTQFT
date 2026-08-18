"""Independent reconstruction of the exact based-ring structural profile.

This implementation does not import the primary derivation or the repository
based-ring checker.  It reparses the complete integer tensor, rechecks every
axiom, enumerates every candidate basis subset, and reconstructs the adjoint
series and universal grading by a different component relation.
"""
from itertools import combinations, product
import unicodedata


PROFILE = "exact-based-ring-structure@candidate-v1"
REFERENCE_ID = (
    "EGNO_based_ring_adjoint_universal_grading@"
    "tensor_categories_2015_section_3_6")
UPPER_PRESENTATION_PROFILE = (
    "exact-upper-central-presentation-fibre@candidate-v1")


class BasedRingExactStructureIndependentRejected(ValueError):
    """Raised when independent exact reconstruction fails closed."""


def _int(value):
    return isinstance(value, int) and not isinstance(value, bool)


def _read(fusion):
    if not isinstance(fusion, dict) or set(fusion) != {
            "rank", "labels", "unit_label", "coefficients",
            "zero_coefficients_implicit"}:
        raise BasedRingExactStructureIndependentRejected(
            "independent tensor envelope changed")
    labels = fusion["labels"]
    rank = fusion["rank"]
    unit = fusion["unit_label"]
    if (
            not _int(rank) or rank < 1 or
            not isinstance(labels, list) or len(labels) != rank or
            len(set(labels)) != rank or
            any(not isinstance(x, str) or not x for x in labels) or
            unit not in labels or
            fusion["zero_coefficients_implicit"] is not True or
            not isinstance(fusion["coefficients"], list)):
        raise BasedRingExactStructureIndependentRejected(
            "independent tensor domain changed")
    order = {label: index for index, label in enumerate(labels)}
    coefficients = {}
    for row in fusion["coefficients"]:
        if (
                not isinstance(row, list) or len(row) != 4 or
                any(label not in order for label in row[:3]) or
                not _int(row[3]) or row[3] < 1 or
                tuple(row[:3]) in coefficients):
            raise BasedRingExactStructureIndependentRejected(
                "independent coefficient parse failed")
        coefficients[tuple(row[:3])] = row[3]
    normalized_rows = [
        [*key, coefficients[key]] for key in sorted(
            coefficients,
            key=lambda key: tuple(order[label] for label in key))]
    normalized = {
        "rank": rank,
        "labels": list(labels),
        "unit_label": unit,
        "coefficients": normalized_rows,
        "zero_coefficients_implicit": True,
    }
    support = {
        (a, b): frozenset(
            c for c in labels if coefficients.get((a, b, c), 0))
        for a in labels for b in labels
    }
    return normalized, tuple(labels), unit, coefficients, support, order


def _prove_axioms(labels, unit, coefficients):
    n = lambda a, b, c: coefficients.get((a, b, c), 0)
    dual = {}
    for a in labels:
        partners = [b for b in labels if n(a, b, unit) == 1]
        if len(partners) != 1:
            raise BasedRingExactStructureIndependentRejected(
                "independent dual is not unique")
        dual[a] = partners[0]
    for a, b in product(labels, repeat=2):
        wanted = int(a == b)
        if n(unit, a, b) != wanted or n(a, unit, b) != wanted:
            raise BasedRingExactStructureIndependentRejected(
                "independent unit equation failed")
        if n(a, b, unit) != int(b == dual[a]):
            raise BasedRingExactStructureIndependentRejected(
                "independent simple-unit pairing failed")
    if dual[unit] != unit or any(dual[dual[a]] != a for a in labels):
        raise BasedRingExactStructureIndependentRejected(
            "independent duality involution failed")
    for a, b, c, d in product(labels, repeat=4):
        if sum(n(a, b, e) * n(e, c, d) for e in labels) != sum(
                n(b, c, e) * n(a, e, d) for e in labels):
            raise BasedRingExactStructureIndependentRejected(
                "independent associativity equation failed")
    for a, b, c in product(labels, repeat=3):
        value = n(a, b, c)
        if (
                value != n(dual[b], dual[a], dual[c]) or
                value != n(dual[a], c, b) or
                value != n(c, dual[b], a)):
            raise BasedRingExactStructureIndependentRejected(
                "independent dual or Frobenius equation failed")
    return dual


def _ordered(subset, labels):
    return [label for label in labels if label in subset]


def _closed(subset, unit, dual, support):
    return (
        unit in subset and
        all(dual[x] in subset for x in subset) and
        all(support[a, b] <= subset for a in subset for b in subset))


def _subrings(labels, unit, dual, support, order):
    nonunit = tuple(label for label in labels if label != unit)
    found = []
    for size in range(len(nonunit) + 1):
        for chosen in combinations(nonunit, size):
            subset = frozenset((unit, *chosen))
            if _closed(subset, unit, dual, support):
                found.append(subset)
    found.sort(key=lambda subset: (
        len(subset), tuple(order[x] for x in labels if x in subset)))
    return found


def _close(seed, labels, unit, dual, support):
    active = set(seed)
    active.add(unit)
    changed = True
    while changed:
        changed = False
        for a in tuple(active):
            if dual[a] not in active:
                active.add(dual[a])
                changed = True
        for a in tuple(active):
            for b in tuple(active):
                missing = support[a, b] - active
                if missing:
                    active.update(missing)
                    changed = True
    return frozenset(active)


def _adjoint(parent, labels, unit, dual, support):
    generators = {unit}
    for label in parent:
        generators.update(support[label, dual[label]])
    result = _close(generators, labels, unit, dual, support)
    if not result <= parent:
        raise BasedRingExactStructureIndependentRejected(
            "independent adjoint escaped parent")
    return result


def _series(labels, unit, dual, support):
    rows = [frozenset(labels)]
    while True:
        next_row = _adjoint(rows[-1], labels, unit, dual, support)
        if next_row == rows[-1]:
            break
        if not next_row < rows[-1]:
            raise BasedRingExactStructureIndependentRejected(
                "independent upper series is not descending")
        rows.append(next_row)
    return rows


def _components_by_xy_star(labels, unit, dual, support, adjoint, order):
    # Lemma 3.6.3 plus Frobenius reciprocity: x and y lie in the same
    # indecomposable adjoint component exactly along the transitive closure of
    # pairs for which x*y^* has an adjoint summand.
    graph = {label: {label} for label in labels}
    for x, y in product(labels, repeat=2):
        if support[x, dual[y]] & adjoint:
            graph[x].add(y)
            graph[y].add(x)
    components = []
    unseen = set(labels)
    while unseen:
        seed = min(unseen, key=order.__getitem__)
        stack = [seed]
        component = set()
        while stack:
            label = stack.pop()
            if label not in component:
                component.add(label)
                stack.extend(graph[label] - component)
        unseen.difference_update(component)
        components.append(frozenset(component))
    components.sort(key=lambda row: (
        0 if unit in row else 1,
        min(order[label] for label in row)))
    return components


def _grading(labels, unit, dual, support, adjoint, order):
    # scientific-ref: EGNO_based_ring_adjoint_universal_grading@tensor_categories_2015_section_3_6
    components = _components_by_xy_star(
        labels, unit, dual, support, adjoint, order)
    component = {
        label: index for index, row in enumerate(components) for label in row}
    if component[unit] != 0 or components[0] != adjoint:
        raise BasedRingExactStructureIndependentRejected(
            "independent neutral component differs from the adjoint subring")
    table = []
    for left in components:
        table_row = []
        for right in components:
            targets = {
                component[z]
                for x in left for y in right for z in support[x, y]}
            if len(targets) != 1:
                raise BasedRingExactStructureIndependentRejected(
                    "independent grading multiplication is not well-defined")
            table_row.append(next(iter(targets)))
        table.append(table_row)
    size = len(components)
    if table[0] != list(range(size)) or any(
            table[i][0] != i for i in range(size)):
        raise BasedRingExactStructureIndependentRejected(
            "independent grading identity failed")
    for a, b, c in product(range(size), repeat=3):
        if table[table[a][b]][c] != table[a][table[b][c]]:
            raise BasedRingExactStructureIndependentRejected(
                "independent grading associativity failed")
    inverse = []
    for i in range(size):
        options = [
            j for j in range(size)
            if table[i][j] == 0 and table[j][i] == 0]
        if len(options) != 1:
            raise BasedRingExactStructureIndependentRejected(
                "independent grading inverse failed")
        inverse.append(options[0])
    names = [str(i + 1) for i in range(size)]
    return {
        "components": [
            {"degree": names[i], "basis_labels": _ordered(row, labels)}
            for i, row in enumerate(components)],
        "degree_by_basis_label": [
            [label, names[component[label]]] for label in labels],
        "multiplication_table": [
            [names[target] for target in row] for row in table],
        "inverse_by_degree": [
            [names[i], names[inverse[i]]] for i in range(size)],
        "faithful": True,
        "neutral_component_equals_adjoint_subring": True,
    }


def reconstruct(fusion):
    normalized, labels, unit, coefficients, support, order = _read(fusion)
    dual = _prove_axioms(labels, unit, coefficients)
    subrings = _subrings(labels, unit, dual, support, order)
    whole = frozenset(labels)
    trivial = frozenset({unit})
    adjoint = _adjoint(whole, labels, unit, dual, support)
    series = _series(labels, unit, dual, support)
    return {
        "profile": PROFILE,
        "fusion_tensor": normalized,
        "based_ring_axioms": {
            "checker_profile": "BasedRingProfile@v1",
            "outcome": "PROVED",
        },
        "dual_by_basis_label": [[label, dual[label]] for label in labels],
        "fusion_subrings": [_ordered(row, labels) for row in subrings],
        "proper_nontrivial_fusion_subrings": [
            _ordered(row, labels) for row in subrings
            if row not in (trivial, whole)],
        "adjoint_subring": _ordered(adjoint, labels),
        "upper_central_series": [_ordered(row, labels) for row in series],
        "universal_grading": _grading(
            labels, unit, dual, support, adjoint, order),
        "scientific_reference_id": REFERENCE_ID,
        "source_blind": True,
        "external_source_bytes_consumed": False,
        "pinned_snapshot_counts_are_capability_limits": False,
        "external_reproduction_authority_granted": False,
        "release_authority_granted": False,
        "writer_authority_granted": False,
        "product_authority_granted": False,
    }


def replay(fusion, expected):
    rebuilt = reconstruct(fusion)
    if rebuilt != expected:
        raise BasedRingExactStructureIndependentRejected(
            "independent exact structure differs from the primary result")
    return rebuilt


def validate_listed_automorphisms(fusion, permutations):
    normalized, labels, unit, coefficients, _support, _order = _read(fusion)
    del normalized
    _prove_axioms(labels, unit, coefficients)
    if not isinstance(permutations, list):
        raise BasedRingExactStructureIndependentRejected(
            "independent permutation list is malformed")
    checked = []
    for mapping in permutations:
        if (
                not isinstance(mapping, dict) or set(mapping) != set(labels) or
                set(mapping.values()) != set(labels) or mapping[unit] != unit):
            raise BasedRingExactStructureIndependentRejected(
                "independent permutation is not a unit-preserving bijection")
        if any(
                coefficients.get((a, b, c), 0) != coefficients.get(
                    (mapping[a], mapping[b], mapping[c]), 0)
                for a, b, c in product(labels, repeat=3)):
            raise BasedRingExactStructureIndependentRejected(
                "independent permutation check changed exact N")
        checked.append([[label, mapping[label]] for label in labels])
    return {
        "checked_permutations": checked,
        "every_listed_permutation_preserves_exact_N": True,
        "complete_automorphism_group_claimed": False,
    }


def _factorial(value):
    result = 1
    for factor in range(2, value + 1):
        result *= factor
    return result


def _independent_source_upper(transitions, tokens, rank):
    if not isinstance(transitions, list):
        raise BasedRingExactStructureIndependentRejected(
            "independent source transitions are not a list")
    checked = []
    parent_rank = rank
    for row in transitions:
        domain = [str(index) for index in range(1, parent_rank + 1)]
        if (
                not isinstance(row, list) or not row or
                len(set(row)) != len(row) or "1" not in row or
                row != [label for label in domain if label in row] or
                any(label not in domain for label in row) or
                len(row) >= parent_rank):
            raise BasedRingExactStructureIndependentRejected(
                "independent source transition is not a strict local subset")
        checked.append(list(row))
        parent_rank = len(row)
    if (
            not isinstance(tokens, list) or
            len(tokens) != (len(checked) + 1 if checked else 0)):
        raise BasedRingExactStructureIndependentRejected(
            "independent source ring-token lineage changed length")
    normalized_tokens = []
    for token in tokens:
        if (
                not isinstance(token, str) or not token or
                unicodedata.normalize("NFC", token) != token or
                any(ord(character) < 32 for character in token)):
            raise BasedRingExactStructureIndependentRejected(
                "independent source ring token is invalid")
        normalized_tokens.append(token)
    return checked, normalized_tokens


def _independent_child(parent, subset):
    normalized, labels, unit, coefficients, support, _order = _read(parent)
    del normalized
    dual = _prove_axioms(labels, unit, coefficients)
    selected = frozenset(subset)
    if not _closed(selected, unit, dual, support):
        raise BasedRingExactStructureIndependentRejected(
            "independent canonical child is not closed")
    ordered = [label for label in labels if label in selected]
    names = [str(index) for index in range(1, len(ordered) + 1)]
    rename = dict(zip(ordered, names))
    if rename.get(unit) != "1":
        raise BasedRingExactStructureIndependentRejected(
            "independent canonical child did not keep unit first")
    rows = []
    for a, b, c in product(ordered, repeat=3):
        value = coefficients.get((a, b, c), 0)
        if value:
            rows.append([rename[a], rename[b], rename[c], value])
    return {
        "rank": len(ordered),
        "labels": names,
        "unit_label": "1",
        "coefficients": rows,
        "zero_coefficients_implicit": True,
    }, ordered


def reconcile_upper_central_presentation_fibre(
        fusion, source_transitions, source_ring_display_tokens):
    rebuilt = reconstruct(fusion)
    normalized, labels, unit, _coefficients, _support, order = _read(
        rebuilt["fusion_tensor"])
    if unit != "1" or list(labels) != [
            str(index) for index in range(1, len(labels) + 1)]:
        raise BasedRingExactStructureIndependentRejected(
            "independent AnyonWiki coordinates are not contiguous")
    transitions, tokens = _independent_source_upper(
        source_transitions, source_ring_display_tokens, len(labels))
    exact_series = rebuilt["upper_central_series"]
    if len(transitions) + 1 != len(exact_series):
        raise BasedRingExactStructureIndependentRejected(
            "independent transition count differs from exact N")
    parent = normalized
    parent_to_original = {label: label for label in labels}
    rows = []
    for ordinal, displayed in enumerate(transitions, 1):
        local = reconstruct(parent)
        exact = local["adjoint_subring"]
        parent_labels = local["fusion_tensor"]["labels"]
        if len(displayed) != len(exact):
            raise BasedRingExactStructureIndependentRejected(
                "independent source transition rank changed")
        if ordinal == 1:
            if displayed != exact:
                raise BasedRingExactStructureIndependentRejected(
                    "independent anchored transition differs from exact N")
            fibre = {
                "representation": "exact-singleton-explicit-map@v1",
                "cardinality": 1,
                "source_to_canonical_witness": [
                    [label, label] for label in parent_labels],
                "complete": True,
            }
        else:
            source_inside = [x for x in displayed if x != "1"]
            exact_inside = [x for x in exact if x != "1"]
            source_outside = [x for x in parent_labels if x not in displayed]
            exact_outside = [x for x in parent_labels if x not in exact]
            if (
                    len(source_inside) != len(exact_inside) or
                    len(source_outside) != len(exact_outside)):
                raise AssertionError("independent fibre blocks changed size")
            witness = {
                "1": "1",
                **dict(zip(source_inside, exact_inside)),
                **dict(zip(source_outside, exact_outside)),
            }
            if (
                    set(witness) != set(parent_labels) or
                    set(witness.values()) != set(parent_labels) or
                    {witness[label] for label in displayed} != set(exact)):
                raise AssertionError("independent fibre witness is invalid")
            fibre = {
                "representation": (
                    "factorized-all-unit-preserving-bijections@v1"),
                "fixed_pairs": [["1", "1"]],
                "source_adjoint_nonunit_domain": source_inside,
                "canonical_adjoint_nonunit_codomain": exact_inside,
                "source_complement_domain": source_outside,
                "canonical_complement_codomain": exact_outside,
                "cardinality": (
                    _factorial(len(source_inside)) *
                    _factorial(len(source_outside))),
                "source_to_canonical_witness": [
                    [label, witness[label]] for label in parent_labels],
                "complete": True,
            }
        original_image = sorted(
            {parent_to_original[label] for label in exact},
            key=order.__getitem__)
        if original_image != exact_series[ordinal]:
            raise BasedRingExactStructureIndependentRejected(
                "independent fibre changed original-basis series")
        child, ordered_subset = _independent_child(parent, exact)
        next_to_original = {
            str(index): parent_to_original[label]
            for index, label in enumerate(ordered_subset, 1)}
        rows.append({
            "ordinal": ordinal,
            "source_parent_presentation_anchored": ordinal == 1,
            "source_transition_basis_labels": list(displayed),
            "canonical_parent_adjoint_basis_labels": list(exact),
            "image_in_original_presentation": original_image,
            "canonical_child_fusion_tensor": child,
            "coordinate_fibre": fibre,
            "all_coordinate_maps_have_same_original_image": True,
        })
        parent = child
        parent_to_original = next_to_original
    return {
        "profile": UPPER_PRESENTATION_PROFILE,
        "source_ring_display_tokens": tokens,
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
