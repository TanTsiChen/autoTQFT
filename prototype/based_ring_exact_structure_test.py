"""Focused adversarial tests for source-blind exact based-ring structure."""
import copy
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

import based_ring_exact_structure as PRIMARY
import based_ring_exact_structure_independent as INDEPENDENT


def _tensor(labels, unit, multiplication):
    rows = []
    for a in labels:
        for b in labels:
            for c in multiplication[a, b]:
                rows.append([a, b, c, 1])
    return {
        "rank": len(labels),
        "labels": labels,
        "unit_label": unit,
        "coefficients": rows,
        "zero_coefficients_implicit": True,
    }


def _group_tensor(elements, multiply, unit):
    return _tensor(
        elements, unit,
        {(a, b): [multiply(a, b)] for a in elements for b in elements})


def _must_fail(action, errors):
    try:
        action()
    except errors:
        return
    raise AssertionError("invalid exact based-ring structure was accepted")


def _every_seed_closure(tensor, independently_checked):
    from collections import Counter
    from itertools import product
    labels = tensor["labels"]
    dual = dict(independently_checked["dual_by_basis_label"])
    subrings = [set(row) for row in independently_checked["fusion_subrings"]]
    calls = Counter()

    class Supports(dict):
        def __getitem__(self, key):
            calls[key] += 1
            return super().__getitem__(key)

    supports = Supports({(a, b): set() for a in labels for b in labels})
    for a, b, c, n in tensor["coefficients"]:
        if n:
            dict.__getitem__(supports, (a, b)).add(c)
    for mask in range(1 << len(labels)):
        seed = {a for i, a in enumerate(labels) if mask & (1 << i)}
        expected = set.intersection(*(row for row in subrings if seed <= row))
        calls.clear()
        actual = PRIMARY.FUSION.generated_subring(
            seed, tensor["unit_label"], dual, supports)
        assert actual == expected
        assert calls == Counter(product(expected, repeat=2))


def main():
    # Primary generated-closure enumeration and independent subset exhaustion
    # must agree on the whole profile, including label order and all subrings.
    for order in range(1, 10):
        labels = [str(i) for i in range(order)]
        cyclic = _group_tensor(labels, lambda a, b: str((int(a)+int(b)) % order), "0")
        original = copy.deepcopy(cyclic)
        result = PRIMARY.derive(cyclic)
        assert INDEPENDENT.replay(cyclic, result) == result
        _every_seed_closure(cyclic, result)
        assert cyclic == original
    labels = [str(i) for i in range(8)]
    elementary = _group_tensor(labels, lambda a, b: str(int(a)^int(b)), "0")
    result = PRIMARY.derive(elementary)
    assert INDEPENDENT.replay(elementary, result) == result
    _every_seed_closure(elementary, result)
    assert len(result["fusion_subrings"]) == 16

    z2 = _group_tensor(
        ["1", "x"],
        lambda a, b: "1" if a == b else "x",
        "1")
    z2_result = PRIMARY.derive(z2)
    assert INDEPENDENT.replay(z2, z2_result) == z2_result
    assert z2_result["proper_nontrivial_fusion_subrings"] == []
    assert z2_result["adjoint_subring"] == ["1"]
    assert z2_result["upper_central_series"] == [["1", "x"], ["1"]]
    assert z2_result["universal_grading"]["multiplication_table"] == [
        ["1", "2"], ["2", "1"]]

    ising = _tensor(
        ["1", "psi", "sigma"], "1", {
            ("1", "1"): ["1"],
            ("1", "psi"): ["psi"],
            ("1", "sigma"): ["sigma"],
            ("psi", "1"): ["psi"],
            ("psi", "psi"): ["1"],
            ("psi", "sigma"): ["sigma"],
            ("sigma", "1"): ["sigma"],
            ("sigma", "psi"): ["sigma"],
            ("sigma", "sigma"): ["1", "psi"],
        })
    ising_result = PRIMARY.derive(ising)
    assert INDEPENDENT.replay(ising, ising_result) == ising_result
    _every_seed_closure(ising, ising_result)
    assert ising_result["proper_nontrivial_fusion_subrings"] == [["1", "psi"]]
    assert ising_result["adjoint_subring"] == ["1", "psi"]
    assert ising_result["upper_central_series"] == [
        ["1", "psi", "sigma"], ["1", "psi"], ["1"]]

    # A Tambara--Yamagami C4 ring supplies a genuinely non-unique local
    # coordinate fibre at the second transition.  The factorized result is
    # the complete six-element set of complement bijections, not one chosen
    # relabelling and not a rank-only shortcut.
    group = ["1", "2", "3", "4"]
    ty_multiplication = {}
    for left in group:
        for right in group:
            ty_multiplication[left, right] = [
                str((int(left) + int(right) - 2) % 4 + 1)]
    for element in group:
        ty_multiplication[element, "5"] = ["5"]
        ty_multiplication["5", element] = ["5"]
    ty_multiplication["5", "5"] = list(group)
    ty_c4 = _tensor(
        ["1", "2", "3", "4", "5"], "1", ty_multiplication)
    transitions = [["1", "2", "3", "4"], ["1"]]
    tokens = [r"\mathrm{TY}(C_4)", r"C_4", r"1"]
    primary_fibre = PRIMARY.reconcile_upper_central_presentation_fibre(
        ty_c4, transitions, tokens)
    independent_fibre = (
        INDEPENDENT.reconcile_upper_central_presentation_fibre(
            ty_c4, transitions, tokens))
    assert independent_fibre == primary_fibre
    # Display tokens describe original external assertions. They do not
    # choose the mathematics or acquire a Unicode normalization convention.
    unicode_tokens = ['é', 'e\u0301', tokens[-1]]
    primary_unicode = PRIMARY.reconcile_upper_central_presentation_fibre(
        ty_c4, transitions, unicode_tokens)
    assert primary_unicode == INDEPENDENT.reconcile_upper_central_presentation_fibre(
        ty_c4, transitions, unicode_tokens)
    assert primary_unicode == {
        **primary_fibre, 'source_ring_display_tokens': unicode_tokens}
    assert primary_fibre["coordinate_fibres_complete"] is True
    assert primary_fibre["unique_inter_presentation_map_claimed"] is False
    assert primary_fibre["transitions"][1]["coordinate_fibre"] == {
        "representation": "factorized-all-unit-preserving-bijections@v1",
        "fixed_pairs": [["1", "1"]],
        "source_adjoint_nonunit_domain": [],
        "canonical_adjoint_nonunit_codomain": [],
        "source_complement_domain": ["2", "3", "4"],
        "canonical_complement_codomain": ["2", "3", "4"],
        "cardinality": 6,
        "source_to_canonical_witness": [
            ["1", "1"], ["2", "2"], ["3", "3"], ["4", "4"]],
        "complete": True,
    }
    _must_fail(
        lambda: PRIMARY.reconcile_upper_central_presentation_fibre(
            ty_c4, [["1", "2", "3", "5"], ["1"]], tokens),
        PRIMARY.BasedRingExactStructureRejected)
    _must_fail(
        lambda: INDEPENDENT.reconcile_upper_central_presentation_fibre(
            ty_c4, [["1", "2", "3", "5"], ["1"]], tokens),
        INDEPENDENT.BasedRingExactStructureIndependentRejected)
    _must_fail(
        lambda: PRIMARY.reconcile_upper_central_presentation_fibre(
            ty_c4, transitions, tokens[:-1]),
        PRIMARY.BasedRingExactStructureRejected)

    # A noncommutative group ring checks that the universal grading is not
    # silently abelianized.  Elements are permutations of three points.
    permutations = [
        (0, 1, 2), (1, 0, 2), (2, 1, 0),
        (0, 2, 1), (1, 2, 0), (2, 0, 1),
    ]
    names = ["e", "a", "b", "c", "r", "s"]
    by_permutation = dict(zip(permutations, names))

    def compose_permutations(left, right):
        return tuple(left[right[i]] for i in range(3))

    def compose(left, right):
        return by_permutation[compose_permutations(left, right)]

    named = dict(zip(names, permutations))
    s3 = _group_tensor(
        names, lambda a, b: compose(named[a], named[b]), "e")
    s3_result = PRIMARY.derive(s3)
    assert INDEPENDENT.replay(s3, s3_result) == s3_result
    _every_seed_closure(s3, s3_result)
    assert len(s3_result["universal_grading"]["components"]) == 6
    table = s3_result["universal_grading"]["multiplication_table"]
    assert table[1][2] != table[2][1]
    conjugation = {
        name: by_permutation[compose_permutations(
            compose_permutations(named["r"], permutation), named["s"])]
        for name, permutation in named.items()
    }
    primary_permutation = PRIMARY.validate_listed_automorphisms(
        s3, [conjugation])
    assert INDEPENDENT.validate_listed_automorphisms(
        s3, [conjugation]) == primary_permutation
    bad_permutation = dict(conjugation)
    bad_permutation["a"], bad_permutation["b"] = (
        bad_permutation["b"], bad_permutation["a"])
    _must_fail(
        lambda: PRIMARY.validate_listed_automorphisms(
            s3, [bad_permutation]),
        PRIMARY.BasedRingExactStructureRejected)
    _must_fail(
        lambda: INDEPENDENT.validate_listed_automorphisms(
            s3, [bad_permutation]),
        INDEPENDENT.BasedRingExactStructureIndependentRejected)

    # Unit position is presentation data, not an assumed first-label shortcut.
    reordered = copy.deepcopy(z2)
    reordered["labels"] = ["x", "1"]
    reordered_result = PRIMARY.derive(reordered)
    assert INDEPENDENT.replay(reordered, reordered_result) == reordered_result
    assert reordered_result["universal_grading"]["components"][0][
        "basis_labels"] == ["1"]

    invalid = copy.deepcopy(ising)
    invalid["coefficients"] = [
        row for row in invalid["coefficients"]
        if row[:3] != ["sigma", "sigma", "psi"]]
    _must_fail(
        lambda: PRIMARY.derive(invalid),
        PRIMARY.BasedRingExactStructureRejected)
    _must_fail(
        lambda: INDEPENDENT.reconstruct(invalid),
        INDEPENDENT.BasedRingExactStructureIndependentRejected)

    forged = copy.deepcopy(ising_result)
    forged["external_reproduction_authority_granted"] = True
    _must_fail(
        lambda: PRIMARY.validate(forged),
        PRIMARY.BasedRingExactStructureRejected)
    _must_fail(
        lambda: INDEPENDENT.replay(ising, forged),
        INDEPENDENT.BasedRingExactStructureIndependentRejected)

    assert PRIMARY.induced_fusion_tensor(
        ising, ["1", "psi"])["rank"] == 2
    _must_fail(
        lambda: PRIMARY.induced_fusion_tensor(ising, ["1", "sigma"]),
        PRIMARY.BasedRingExactStructureRejected)

    print(
        "based_ring_exact_structure_test=PASS exact based-ring axioms, "
        "exhaustive subrings, adjoint/upper series, nonabelian universal "
        "grading, complete factorized presentation fibres, independent "
        "replay, listed-automorphism and authority one-fault controls")


if __name__ == "__main__":
    main()
