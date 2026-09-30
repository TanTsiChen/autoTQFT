#!/usr/bin/env python3
"""Control: the pruned canonical based-ring layout equals the exhaustive one.

`spine.canonical_based_ring_context` (stabilizer-orbit and bound pruning)
must return the same payload as an independent exhaustive search for every
based ring, and finish the rank-16 Z2^4 group ring, which the exhaustive
search cannot.  Group rings (abelian, S3, D4, Q8), multiplicity-free fusion
rings (Fibonacci, Ising, Tambara-Yamagami of V4), and multiplicity rings
(Rep(S3), Rep(A4)) are built inline, each in two label orders.
"""

from __future__ import annotations

import copy
import hashlib
import json
import itertools
from pathlib import Path
from unittest.mock import patch

import jsonschema
from sympy import ZZ
from sympy.polys.matrices import DomainMatrix
from sympy.polys.matrices.normalforms import smith_normal_decomp, smith_normal_form

from autotqft.evidence import exact_json as CI
from autotqft.evidence import reference as REFERENCE
from autotqft.identity import lattice as CGL
import random
import sys
import time

from autotqft.identity import spine as SPINE


def exhaustive_layout(labels, unit, rows):
    """Independent full-permutation oracle for valid small input controls.

    No primary parser, search domain, orbit pruning or cache is shared. Filter
    every unit-fixed bijection by the target involution, then minimize all
    nonunit coefficients. Input rejection is tested at the public owner.
    """
    tensor = {(a, b, c): n for a, b, c, n in rows}
    dual = {a: next(b for b in labels if tensor.get((a, b, unit)) == 1)
            for a in labels}
    nonunit = [a for a in labels if a != unit]
    self_count = sum(dual[a] == a for a in nonunit)
    target_dual = list(range(self_count + 1))
    for first in range(self_count + 1, len(labels), 2):
        target_dual.extend((first + 1, first))
    best, inverse, count = None, None, 0
    for permutation in itertools.permutations(nonunit):
        candidate = (unit,) + permutation
        if any(candidate[target_dual[i]] != dual[a] for i, a in enumerate(candidate)):
            continue
        vector = tuple(tensor.get((a, b, c), 0)
                       for a, b, c in itertools.product(permutation, repeat=3))
        if best is None or vector < best:
            best, inverse, count = vector, candidate, 1
        elif vector == best:
            count += 1
    assert best is not None
    rank = len(labels)
    return {
        "schema": "based-ring-canonical-key@v1",
        "canonicalization": "unit-duality-layout-lexmin@v1",
        "rank": rank, "labels": [str(i + 1) for i in range(rank)], "unit": "1",
        "dual_pair_count": (rank - self_count - 1) // 2,
        "dual": [str(i + 1) for i in target_dual],
        "canonical_cell_vector": list(best), "automorphism_order": count,
        "N": [[str(i + 1), str(j + 1), str(k + 1), tensor[a, b, c]]
              for i, a in enumerate(inverse) for j, b in enumerate(inverse)
              for k, c in enumerate(inverse) if tensor.get((a, b, c), 0)],
    }


def group_ring(elements, multiply, unit):
    labels = [str(e) for e in elements]
    rows = [[str(a), str(b), str(multiply(a, b)), 1] for a in elements for b in elements]
    return labels, str(unit), rows


def abelian(moduli):
    elements = list(itertools.product(*[range(m) for m in moduli]))
    return group_ring(elements, lambda a, b: tuple((x + y) % m for x, y, m in zip(a, b, moduli)), tuple(0 for _ in moduli))


def permutation_group(generators, degree):
    identity = tuple(range(degree))
    elements = {identity}
    frontier = [identity]
    compose = lambda p, q: tuple(p[q[i]] for i in range(degree))
    while frontier:
        current = frontier.pop()
        for g in generators:
            for product in (compose(current, g), compose(g, current)):
                if product not in elements:
                    elements.add(product)
                    frontier.append(product)
    elements = sorted(elements)
    return group_ring(elements, compose, identity)


def quaternion():
    # Q8 as pairs (sign, unit) with units 1, i, j, k.
    table = {("1", "1"): (1, "1"), ("1", "i"): (1, "i"), ("1", "j"): (1, "j"), ("1", "k"): (1, "k"),
             ("i", "1"): (1, "i"), ("i", "i"): (-1, "1"), ("i", "j"): (1, "k"), ("i", "k"): (-1, "j"),
             ("j", "1"): (1, "j"), ("j", "i"): (-1, "k"), ("j", "j"): (-1, "1"), ("j", "k"): (1, "i"),
             ("k", "1"): (1, "k"), ("k", "i"): (1, "j"), ("k", "j"): (-1, "i"), ("k", "k"): (-1, "1")}
    elements = [(s, u) for s in (1, -1) for u in ("1", "i", "j", "k")]
    def multiply(a, b):
        sign, unit = table[(a[1], b[1])]
        return (a[0] * b[0] * sign, unit)
    return group_ring(elements, multiply, (1, "1"))


def fusion_ring(labels, unit, products):
    """products: {(a, b): {c: n}} for non-unit pairs; the unit acts trivially."""
    rows = []
    for a in labels:
        for b in labels:
            if a == unit:
                rows.append([a, b, b, 1])
            elif b == unit:
                rows.append([a, b, a, 1])
            else:
                for c, n in products[(a, b)].items():
                    rows.append([a, b, c, n])
    return labels, unit, rows


def fibonacci():
    return fusion_ring(["1", "t"], "1", {("t", "t"): {"1": 1, "t": 1}})


def ising():
    return fusion_ring(["1", "s", "p"], "1", {("s", "s"): {"1": 1, "p": 1}, ("s", "p"): {"s": 1}, ("p", "s"): {"s": 1}, ("p", "p"): {"1": 1}})


def tambara_yamagami_v4():
    group = ["0", "a", "b", "c"]
    add = {("a", "a"): "0", ("b", "b"): "0", ("c", "c"): "0", ("a", "b"): "c", ("b", "a"): "c", ("a", "c"): "b", ("c", "a"): "b", ("b", "c"): "a", ("c", "b"): "a"}
    products = {}
    for g in group[1:]:
        for h in group[1:]:
            products[(g, h)] = {add[(g, h)]: 1}
        products[(g, "m")] = {"m": 1}
        products[("m", g)] = {"m": 1}
    products[("m", "m")] = {g: 1 for g in group}
    return fusion_ring(group + ["m"], "0", products)


def rep_s3():
    return fusion_ring(["1", "e", "r"], "1", {("e", "e"): {"1": 1}, ("e", "r"): {"r": 1}, ("r", "e"): {"r": 1}, ("r", "r"): {"1": 1, "e": 1, "r": 1}})


def rep_a4():
    # Irreducibles 1, w, w2 (the three one-dimensional, w2 dual to w), and the three-dimensional t.
    products = {("w", "w"): {"w2": 1}, ("w", "w2"): {"1": 1}, ("w2", "w"): {"1": 1}, ("w2", "w2"): {"w": 1},
                ("w", "t"): {"t": 1}, ("t", "w"): {"t": 1}, ("w2", "t"): {"t": 1}, ("t", "w2"): {"t": 1},
                ("t", "t"): {"1": 1, "w": 1, "w2": 1, "t": 2}}
    return fusion_ring(["1", "w", "w2", "t"], "1", products)


def shuffled(case, seed):
    labels, unit, rows = case
    order = list(labels)
    random.Random(seed).shuffle(order)
    return order, unit, rows


def checked_context(labels, unit, rows):
    context = SPINE.canonical_based_ring_context(labels, unit, rows)
    payload, source = context["payload"], context["canonical_to_source"]
    original = {tuple(row[:3]): row[3] for row in rows if row[3]}
    canonical = {tuple(row[:3]): row[3] for row in payload["N"]}
    assert {tuple(source[label] for label in key): value for key, value in canonical.items()} == original
    actions = context["canonical_automorphisms"]
    assert len({tuple(sigma) for sigma in actions}) == len(actions) == payload["automorphism_order"]
    for sigma in actions:
        action = dict(zip(payload["labels"], sigma))
        assert set(sigma) == set(payload["labels"]) and action[payload["unit"]] == payload["unit"]
        assert {tuple(action[label] for label in key): value for key, value in canonical.items()} == canonical
    assert SPINE.canonical_based_ring(labels, unit, rows) == payload
    # Both public views are detached from the bounded mathematical cache.
    actions[0][0] = "altered"
    source[payload["unit"]] = "altered"
    reopened = SPINE.canonical_based_ring_context(labels, unit, rows)
    assert reopened["canonical_to_source"][payload["unit"]] == unit
    assert reopened["canonical_automorphisms"][0][0] == payload["unit"]
    return payload


def graph_group_controls():
    # All rank-two binary tensors, not just commutative or associative rings:
    # ordered ports, zeros and repeated indices must agree with direct cells.
    permutations = list(itertools.permutations(range(2)))
    comparisons = 0
    for values in itertools.product((0, 1), repeat=8):
        source = [[[values[4*a+2*b+c] for c in range(2)] for b in range(2)]
                  for a in range(2)]
        for relabel in permutations:
            target = [[[source[relabel[a]][relabel[b]][relabel[c]] for c in range(2)]
                       for b in range(2)] for a in range(2)]
            for unit in range(2):
                expected = [p for p in permutations if p[0] == unit and all(
                    source[a][b][c] == target[p[a]][p[b]][p[c]]
                    for a,b,c in itertools.product(range(2),repeat=3))]
                assert SPINE.based_ring_isomorphisms(source,target,0,unit) == expected
                comparisons += 1
    # Different exact values must not be equated by their local graph colours.
    assert SPINE.based_ring_isomorphisms([[[1]]],[[[2**70]]],0,0) == []
    labels, unit, rows = abelian((2,)*4)
    SPINE._canonical_based_ring_cached.cache_clear()
    with patch.object(SPINE.PermutationGroup, "generate_schreier_sims",
                      side_effect=AssertionError("payload expanded complete Aut(N)")):
        payload = SPINE.canonical_based_ring(labels,unit,rows)
        assert payload["automorphism_order"] == 20160
        payload["N"][0][3] = 999
        assert SPINE.canonical_based_ring(labels,unit,rows)["N"][0][3] == 1
    context = SPINE.canonical_based_ring_context(labels,unit,rows)
    assert len(context["canonical_automorphisms"]) == 20160
    # Only the group kernel, not full rank-32 lexmin or category verification.
    labels, unit, rows = abelian((2,)*5)
    domain = SPINE._based_ring_layout_domain(labels,unit,rows)
    graph, colours = SPINE._tensor_graph(domain["table"],domain["unit"])
    group = SPINE._tensor_automorphisms(graph,colours,32)
    assert group.order() == 9999360  # product(32 - 2**i, i=0..4)
    for g in group.generators:
        assert all(domain["table"][g(a)][g(b)][g(c)] == n
                   for a,plane in enumerate(domain["table"])
                   for b,row in enumerate(plane) for c,n in enumerate(row))
    print(f"TENSOR_GRAPH_CONTROLS_PASS complete_fibres={comparisons} compact_order=9999360")


def rejects(function, label, contains=None):
    try:
        function()
    except (ValueError, CI.IdentityCollisionError, jsonschema.ValidationError) as exc:
        if contains is not None:
            assert contains in str(exc), (label, exc)
        return
    raise AssertionError("invalid exact-identity input accepted: " + label)


def _smith_kernel(matrix):
    """Independent small exact oracle, not a second runtime constructor."""
    rows, columns = len(matrix), len(matrix[0]) if matrix else 0
    domain = DomainMatrix([[ZZ(x) for x in row] for row in matrix],
                          (rows, columns), ZZ)
    diagonal, transform, _right = smith_normal_decomp(domain)
    diagonal, transform = diagonal.to_Matrix(), transform.to_Matrix()
    rank = sum(diagonal[i, i] != 0 for i in range(min(rows, columns)))
    basis = [[int(transform[i, j]) for j in range(rows)] for i in range(rank, rows)]
    return CGL.canonical_row_hnf(basis, ambient_dimension=rows)


def _integer_kernel_controls():
    controls = [[], [[]], [[], []], [[0]], [[2]],
                [[2, 0], [0, 2], [1, 1]], [[2**70, -2**72], [1, -4], [0, 0]]]
    for rows, columns in ((1, 1), (1, 2), (2, 1), (2, 2), (3, 2)):
        controls.extend([list(values[i * columns:(i + 1) * columns])
                         for i in range(rows)]
                        for values in itertools.product((-1, 0, 1), repeat=rows * columns))
    rng = random.Random(20260825)
    controls.extend([[rng.randrange(-3, 4) for _ in range(columns)] for _ in range(rows)]
                    for rows in range(1, 9) for columns in range(1, 6) for _ in range(12))
    tall = []
    for _ in range(96):
        row = [0] * 11
        for column in rng.sample(range(11), 4):
            row[column] = rng.choice((-1, 1))
        tall.append(row)
    controls.append(tall)
    for matrix in controls:
        original = copy.deepcopy(matrix)
        expected = _smith_kernel(matrix)
        assert CGL.canonical_saturated_left_kernel(matrix) == expected
        if expected:
            for mutation in (expected[:-1], [[2*x for x in expected[0]], *expected[1:]],
                             [*expected, [0]*len(matrix)]):
                rejects(lambda: CGL.validate_canonical_saturated_left_kernel(matrix, mutation),
                        "incomplete, nonprimitive or dependent kernel")
        assert matrix == original
    for invalid in (None, [1, 2], [[1], [1, 2]], [[True]], [[1.0]]):
        rejects(lambda: CGL.integer_left_kernel_candidate(invalid), "invalid integer matrix")

    matrix = [[1, 0, -1], [0, 1, -1], [1, -1, 0], [2, -1, -1]]
    events = []
    def observe(phase, state, **details):
        events.append((phase, state, details))
        return {"forged": "result"}
    expected = _smith_kernel(matrix)
    with patch("flint.fmpz_mat", side_effect=AssertionError("unit system invoked HNF")):
        assert CGL.integer_left_kernel_candidate(matrix, observer=observe) == expected
    assert [(phase, state) for phase, state, _ in events] == [
        ("UNIT_PIVOT_KERNEL", "STARTED"), ("UNIT_PIVOT_KERNEL", "RETURNED")]
    assert (events[0][2]["rows"], events[0][2]["columns"]) == (4, 3)
    assert all(details["elapsed_seconds"] >= 0 for _, state, details in events if state == "RETURNED")
    def broken(*args, **kwargs):
        raise RuntimeError("synthetic observer failure")
    assert CGL.integer_left_kernel_candidate(matrix, observer=broken) == expected
    # The last variable has no unit coefficient, but an earlier one does.
    # Preserve the complete integral lattice, then normalize its basis once.
    earlier_unit = [[1], [2], [0]]
    events.clear()
    from flint import fmpz_mat
    earlier_expected = _smith_kernel(earlier_unit)
    with patch("flint.fmpz_mat", wraps=fmpz_mat) as constructor:
        earlier_actual = CGL.integer_left_kernel_candidate(earlier_unit)
        assert earlier_actual == earlier_expected
        assert constructor.call_count == 1
        assert len(constructor.call_args.args[0][0]) == len(earlier_unit)
    assert CGL.validate_canonical_saturated_left_kernel(earlier_unit, earlier_actual) == earlier_expected
    assert CGL.integer_left_kernel_candidate(earlier_unit, observer=observe) == earlier_expected
    assert [(phase, state) for phase, state, _ in events] == [
        ("UNIT_PIVOT_KERNEL", "STARTED"), ("UNIT_KERNEL_HNF", "STARTED"),
        ("UNIT_KERNEL_HNF", "RETURNED"), ("UNIT_PIVOT_KERNEL", "RETURNED")]
    assert CGL.integer_left_kernel_candidate(earlier_unit, observer=broken) == earlier_expected
    events.clear()
    with patch("flint.fmpz_mat", side_effect=RuntimeError("synthetic native failure")):
        try:
            CGL.integer_left_kernel_candidate(earlier_unit, observer=observe)
        except RuntimeError as exc:
            assert str(exc) == "synthetic native failure"
        else:
            raise AssertionError("normalization failure became a kernel")
    assert [(phase, state) for phase, state, _ in events] == [
        ("UNIT_PIVOT_KERNEL", "STARTED"), ("UNIT_KERNEL_HNF", "STARTED"),
        ("UNIT_KERNEL_HNF", "FAILED"), ("UNIT_PIVOT_KERNEL", "FAILED")]
    # A successful earlier pivot must not hide a later nonunit constraint.
    residual = [[1, 0], [2, 0], [0, 2], [0, 3]]
    assert CGL._unit_pivot_kernel(residual) is None
    assert CGL.canonical_saturated_left_kernel(residual) == _smith_kernel(residual)
    fallback = [[2], [3]]
    events.clear()
    assert CGL.integer_left_kernel_candidate(fallback, observer=observe) == _smith_kernel(fallback)
    assert [(phase, state) for phase, state, _ in events] == [
        (phase, state) for phase in ("UNIT_PIVOT_KERNEL", "GRAPH_LATTICE_HNF", "KERNEL_EXTRACTION")
        for state in ("STARTED", "RETURNED")]
    events.clear()
    with patch("flint.fmpz_mat", side_effect=RuntimeError("synthetic native failure")):
        try:
            CGL.integer_left_kernel_candidate(fallback, observer=observe)
        except RuntimeError as exc:
            assert str(exc) == "synthetic native failure"
        else:
            raise AssertionError("native failure became a kernel")
    assert [(phase, state) for phase, state, _ in events] == [
        ("UNIT_PIVOT_KERNEL", "STARTED"), ("UNIT_PIVOT_KERNEL", "RETURNED"),
        ("GRAPH_LATTICE_HNF", "STARTED"), ("GRAPH_LATTICE_HNF", "FAILED")]
    # A matching modular lower bound plus independent annihilating HNF rows
    # proves exact rank without rational elimination or invoking the producer.
    from sympy import isprime
    assert isprime(65521)
    with patch.object(CGL, "integer_left_kernel_candidate", side_effect=AssertionError("producer called")), \
         patch.object(DomainMatrix, "rref", side_effect=AssertionError("rational rank repeated")):
        assert CGL.validate_canonical_saturated_left_kernel(matrix, expected) == expected
    # Rank loss at the selected prime is never a nullity certificate. Retain
    # full sparse Gauss-Jordan as fallback, distinct from native dense HNF/RREF.
    rref = DomainMatrix.rref
    fallback_calls = []
    def sparse_rref(self, *, method):
        assert self.rep.fmt == "sparse" and method == "GJ"
        fallback_calls.append(self.shape)
        return rref(self, method=method)
    with patch.object(CGL, "integer_left_kernel_candidate", side_effect=AssertionError("producer called")), \
         patch.object(DomainMatrix, "rref", sparse_rref):
        for ramified in ([[65521], [0]], [[65521, 0], [0, 1], [0, 0]]):
            basis = _smith_kernel(ramified)
            assert CGL.validate_canonical_saturated_left_kernel(ramified, basis) == basis
        assert fallback_calls == [(2, 1), (3, 2)]
        rejects(lambda: CGL.validate_canonical_saturated_left_kernel(
            [[65521], [0]], [[1, 0], [0, 1]]), "modular rank loss cannot hide nonannihilation")
        rejects(lambda: CGL.validate_canonical_saturated_left_kernel(
            [[0], [0]], [[1, 0]]), "incomplete kernel despite exact modular rank", "wrong rank")


def _hnf_support_controls():
    from flint import fmpz_mat
    from sympy import Matrix
    from sympy.matrices.normalforms import smith_normal_form
    # FLINT allows terminal zero rows; our full kernel basis excludes them.
    def compare(rows):
        expected = all(any(row) for row in rows) and fmpz_mat(rows).is_hnf() if rows else True
        assert CGL._is_row_hnf(rows) == expected, rows
        canonical = [[int(value) for value in row] for row in fmpz_mat(rows).hnf().tolist()
                     if any(row)] if rows else []
        diagonal = smith_normal_form(Matrix(canonical), domain=ZZ) if canonical else None
        primitive = not canonical or all(abs(diagonal[i, i]) == 1 for i in range(len(canonical)))
        try:
            CGL._validate_saturated_row_lattice(canonical)
            saturated = True
        except ValueError:
            saturated = False
        assert saturated == primitive, canonical
    compare([])
    for values in itertools.product((-1, 0, 1), repeat=6):
        compare([list(values[:3]), list(values[3:])])
    rng = random.Random(260914)
    for _ in range(600):
        width, height = rng.randrange(1, 13), rng.randrange(1, 9)
        rows = [[rng.randrange(-9, 10) for _ in range(width)] for _ in range(height)]
        compare(rows)
        canonical = [list(row) for row in fmpz_mat(rows).hnf().tolist() if any(row)]
        compare(canonical)
        if canonical:
            compare(list(reversed(canonical)))
            compare(canonical + [canonical[0]])
            compare([[-x for x in canonical[0]], *canonical[1:]])
            for _ in range(4):
                changed = [list(row) for row in canonical]
                changed[rng.randrange(len(changed))][rng.randrange(width)] += rng.choice((-2, -1, 1, 2))
                compare(changed)


def identity_controls():
    _hnf_support_controls()
    _integer_kernel_controls()
    class NormalizedInt(int):
        def __int__(self):
            return 7
    rows = [[0, -(2**100), NormalizedInt(3)]]
    normalized, width = CGL.integer_matrix(rows, "test matrix")
    assert normalized == [[0, -(2**100), 7]] and width == 3
    normalized[0][0] = 9
    assert rows[0][0] == 0  # The checked matrix still owns its rows.
    for invalid in ([[True]], [[1.0]], [["1"]], [[1], []]):
        rejects(lambda: CGL.integer_matrix(invalid, "test matrix"),
                "invalid integer matrix")
    # Exact ADR 0023 saturated gauge-character lattices. Julia exercises the
    # same controls through Nemo/FLINT in spine_identity_v2_test.jl.
    lattice_controls = [
        (
            [[1, 0], [0, 1], [1, 1]],
            [[1, 1, -1]],
        ),
        (
            [[1], [-2]],
            [[2, 1]],
        ),
        (
            [[1, 0], [0, 1], [1, 1], [2, -1]],
            [[1, 1, -1, 0], [0, 3, -2, 1]],
        ),
        (
            [[1], [-2], [0]],
            [[2, 1, 0], [0, 0, 1]],
        ),
        (
            [[1, 0], [0, 1]],
            [],
        ),
        (
            [[], [], []],
            [[1, 0, 0], [0, 1, 0], [0, 0, 1]],
        ),
    ]
    for exponent_matrix, expected_basis in lattice_controls:
        basis = CGL.canonical_saturated_left_kernel(
            exponent_matrix)
        assert basis == expected_basis
        assert CGL.validate_canonical_saturated_left_kernel(
            exponent_matrix, basis) == basis

    exponent_matrix, basis = lattice_controls[2]
    unimodular_mutation = [
        [
            basis[0][column] + 2 * basis[1][column]
            for column in range(len(basis[0]))
        ],
        [
            -basis[0][column] - basis[1][column]
            for column in range(len(basis[0]))
        ],
    ]
    assert CGL.canonicalize_saturated_left_kernel(
        exponent_matrix, unimodular_mutation) == basis
    rejects(
        lambda: CGL.canonicalize_saturated_left_kernel(
            exponent_matrix,
            [[2 * value for value in basis[0]], basis[1]]),
        "finite-index gauge-character sublattice",
        "nonsaturated")
    rejects(
        lambda: CGL.validate_canonical_saturated_left_kernel(
            exponent_matrix, unimodular_mutation),
        "noncanonical unimodular kernel basis",
        "row-Hermite")
    rejects(
        lambda: CGL.validate_canonical_saturated_left_kernel(
            exponent_matrix, [basis[0]]),
        "incomplete gauge-character kernel basis",
        "wrong rank")
    wrong = copy.deepcopy(basis)
    wrong[0][0] += 1
    rejects(
        lambda: CGL.validate_canonical_saturated_left_kernel(
            exponent_matrix, wrong),
        "non-annihilating gauge-character basis")

    # The nonrecursive saturation criterion is exact against an independent
    # Smith-invariant oracle.  Single rows cover composite HNF pivots with a
    # primitive trailing entry (for example [2, 1]); two-row ternary matrices
    # cover interacting pivot primes and dependent inputs after canonical HNF.
    saturation_trials = []
    for width in range(1, 5):
        saturation_trials.extend(
            [list(values)]
            for values in itertools.product(range(-2, 3), repeat=width)
            if any(values))
    saturation_trials.extend(
        [list(values[:3]), list(values[3:])]
        for values in itertools.product((-1, 0, 1), repeat=6)
        if any(values[:3]) and any(values[3:]))
    compared = 0
    for rows in saturation_trials:
        canonical = CGL.canonical_row_hnf(
            rows, ambient_dimension=len(rows[0]))
        if not canonical or not CGL._is_row_hnf(canonical):
            continue
        matrix = DomainMatrix(
            [[ZZ(value) for value in row] for row in canonical],
            (len(canonical), len(canonical[0])), ZZ)
        if int(matrix.rank()) != len(canonical):
            continue
        diagonal = smith_normal_form(matrix).to_Matrix()
        oracle = all(
            abs(int(diagonal[index, index])) == 1
            for index in range(len(canonical)))
        try:
            CGL._validate_saturated_row_lattice(canonical)
            observed = True
        except ValueError:
            observed = False
        assert observed is oracle, (rows, canonical, oracle, observed)
        compared += 1
    assert compared >= 1300

    # The large-coordinate SP2 path uses exactly the same integer
    # annihilation proposition, but its exponent matrix and HNF basis are both
    # structurally sparse.  Lock the sparse implementation against an
    # independent dense dot-product oracle over exhaustive small signed rows.
    for width in range(1, 5):
        for mask in range(1 << (2 * width)):
            matrix = [
                [
                    ((mask >> (2 * index)) & 3) - 1
                    for index in range(width)
                ],
                [1 if index % 2 == 0 else -1 for index in range(width)],
                [0 for _index in range(width)],
            ]
            trial_rows = [
                [left, right, zero]
                for left in (-2, -1, 0, 1, 2)
                for right in (-1, 0, 1)
                for zero in (0, 1)
            ]
            for trial in trial_rows:
                dense = all(
                    sum(
                        trial[row] * matrix[row][column]
                        for row in range(len(matrix))) == 0
                    for column in range(width))
                try:
                    CGL._validate_sparse_left_annihilation(
                        matrix, [trial], width)
                    sparse = True
                except ValueError:
                    sparse = False
                assert sparse is dense

    controls = json.loads((Path(__file__).resolve().parents[2] / "fixtures" /
                           "spine_identity_v2_controls.json").read_text())
    assert controls["schema"] == "spine-identity-controls@v3"
    labels = controls["labels"]
    unit = controls["unit"]
    tensor = controls["N"]
    f_signature = controls["canonical_f_orbit_signature"]
    joint_signature = controls[
        "canonical_joint_fr_orbit_signature"]

    # Identical exact presentations reuse the expensive permutation minimum,
    # while callers receive isolated mutable copies.  Cache eviction is only
    # a performance event and therefore cannot alter these exact bytes.
    SPINE._canonical_based_ring_cached.cache_clear()
    cached_first = SPINE.canonical_based_ring(labels, unit, tensor)
    after_first = SPINE._canonical_based_ring_cached.cache_info()
    cached_second = SPINE.canonical_based_ring(labels, unit, tensor)
    after_second = SPINE._canonical_based_ring_cached.cache_info()
    assert after_first.misses == 1 and after_first.hits == 0
    assert after_second.misses == 1 and after_second.hits == 1
    assert cached_first == cached_second
    SPINE._canonical_based_ring_cached.cache_clear()
    assert SPINE.canonical_based_ring(labels, unit, tensor) == cached_second
    cached_first["labels"][0] = "caller-mutation"
    assert SPINE.canonical_based_ring(labels, unit, tensor) == cached_second
    reordered_cached = SPINE.canonical_based_ring(
        labels, unit, list(reversed(tensor)))
    assert reordered_cached == cached_second
    assert SPINE._canonical_based_ring_cached.cache_info().misses == 2

    based_ring_identity = SPINE.mint_based_ring_identity(
        labels, unit, tensor)
    assert based_ring_identity["id"] == controls["expected"]["BR"]
    SPINE.validate_based_ring_identity(based_ring_identity)

    # N-row order and simple-object names are presentation only.  The
    # historical short-ID implementation did not satisfy even the first
    # invariant.
    f_identity = SPINE.mint_spine_identity(
        "F", labels, unit, tensor,
        canonical_f_orbit_signature=f_signature)
    assert f_identity["id"] == controls["expected"]["F"]
    reordered = SPINE.mint_spine_identity(
        "F", labels, unit, list(reversed(tensor)),
        canonical_f_orbit_signature=f_signature)
    assert reordered == f_identity
    renamed_tensor = [
        [
            "z" if label == "x" else label
            for label in row[:3]
        ] + [row[3]]
        for row in reversed(tensor)
    ]
    renamed = SPINE.mint_spine_identity(
        "F", ["z", "1"], "1", renamed_tensor,
        canonical_f_orbit_signature=f_signature)
    assert renamed == f_identity
    assert (
        f_identity["payload"]["based_ring_identity"] ==
        based_ring_identity)

    # A rank-three control exercises a genuine nontrivial dual-pair
    # permutation rather than only changing one non-unit object's spelling.
    z3_tensor = [
        ["1", "1", "1", 1],
        ["1", "a", "a", 1],
        ["1", "b", "b", 1],
        ["a", "1", "a", 1],
        ["b", "1", "b", 1],
        ["a", "a", "b", 1],
        ["a", "b", "1", 1],
        ["b", "a", "1", 1],
        ["b", "b", "a", 1],
    ]
    z3_identity = SPINE.mint_based_ring_identity(
        ["1", "a", "b"], "1", z3_tensor)
    z3_renamed_tensor = [
        [
            {"1": "1", "a": "v", "b": "u"}[label]
            for label in row[:3]
        ] + [row[3]]
        for row in reversed(z3_tensor)
    ]
    assert SPINE.mint_based_ring_identity(
        ["u", "1", "v"], "1", z3_renamed_tensor) == z3_identity
    assert z3_identity["payload"]["automorphism_order"] == 2
    z3_spine_identity = SPINE.mint_spine_identity(
        "F", ["1", "a", "b"], "1", z3_tensor,
        canonical_f_orbit_signature=f_signature)
    assert SPINE.mint_spine_identity(
        "F", ["u", "1", "v"], "1", z3_renamed_tensor,
        canonical_f_orbit_signature=f_signature) == z3_spine_identity

    # Identity arithmetic itself has no Int8/native-Int coefficient ceiling.
    large_coefficient = 2 ** 100
    large_identity = SPINE.mint_based_ring_identity(
        ["1", "x"], "1", [
            ["1", "1", "1", 1],
            ["1", "x", "x", 1],
            ["x", "1", "x", 1],
            ["x", "x", "1", 1],
            ["x", "x", "x", large_coefficient],
        ])
    assert large_identity["id"] == (
        "BR2-sha256-"
        "48ddc70d4a24578e33d60a4e746da283dfb2a612458a59640665501e5999a879")

    changed_signature = SPINE.mint_spine_identity(
        "F", labels, unit, tensor,
        canonical_f_orbit_signature='[[1,0],[{"rat":[-1,1]}]]')
    assert changed_signature["id"] != f_identity["id"]
    rejects(
        lambda: SPINE.mint_spine_identity(
            "F", labels, unit, tensor,
            canonical_f_orbit_signature='[ 1 ]'),
        "noncanonical orbit-signature serialization")

    r_identity = SPINE.mint_spine_identity(
        "R", labels, unit, tensor,
        canonical_f_orbit_signature=f_signature,
        canonical_joint_fr_orbit_signature=joint_signature)
    assert r_identity["id"] == controls["expected"]["R"]
    # Mirror the repeated based-ring operations used by one SP2 kernel
    # validation.  Only the source presentation and its canonical relabeling
    # are cache misses; all repeated full permutation minima are exact hits.
    SPINE._canonical_based_ring_cached.cache_clear()
    probe_based = SPINE.mint_based_ring_identity(labels, unit, tensor)
    probe_f = SPINE.mint_spine_identity(
        "F", labels, unit, tensor,
        canonical_f_orbit_signature=f_signature)
    probe_r = SPINE.mint_spine_identity(
        "R", labels, unit, tensor,
        canonical_f_orbit_signature=f_signature,
        canonical_joint_fr_orbit_signature=joint_signature)
    SPINE.validate_spine_identity(probe_f, expected_level="F")
    SPINE.validate_spine_identity(probe_r, expected_level="R")
    assert SPINE.expected_f_parent_identity(probe_r) == probe_f
    assert SPINE.mint_based_ring_identity(labels, unit, tensor) == probe_based
    assert SPINE._canonical_based_ring_cached.cache_info().misses == 2
    assert SPINE._canonical_based_ring_cached.cache_info().hits >= 5
    nocat_identity = SPINE.mint_spine_identity(
        "NOCAT", labels, unit, tensor)
    assert nocat_identity["id"] == controls["expected"]["NOCAT"]
    SPINE.validate_spine_identity(nocat_identity, expected_level="NOCAT")
    for signature in ("[]", "[[1]]"):
        rejects(lambda: SPINE.mint_spine_identity("NOCAT", labels, unit, tensor,
            canonical_f_orbit_signature=signature), "NOCAT with F signature")
        rejects(lambda: SPINE.mint_spine_identity("NOCAT", labels, unit, tensor,
            canonical_joint_fr_orbit_signature=signature), "NOCAT with F/R signature")
    for identity in (based_ring_identity, f_identity, r_identity, nocat_identity):
        reference = REFERENCE.canonical_identity_reference(identity)
        REFERENCE.validate_identity_reference(reference)
        REFERENCE.validate_identity_reference(reference, {identity["id"]: identity})
        changed = copy.deepcopy(reference)
        changed["id"] = "absent"
        rejects(lambda: REFERENCE.validate_identity_reference(changed), "wrong identity address")
        rejects(lambda: REFERENCE.validate_identity_reference(reference, {}), "missing expected identity")
    with patch.object(CI, "_identity_digest", return_value="a"*64):
        left = SPINE.mint_spine_identity("F", labels, unit, tensor,
            canonical_f_orbit_signature=f_signature)
        right = SPINE.mint_spine_identity("F", labels, unit, tensor,
            canonical_f_orbit_signature=joint_signature)
        assert left["id"] == right["id"]
        rejects(lambda: CI.compare_identity_for_write(left,right), "full identity collision")
        rejects(lambda: REFERENCE.validate_identity_reference(
            REFERENCE.canonical_identity_reference(left), {right["id"]:right}),
            "resolved identity collision")
    assert hashlib.sha256(CI.canonical_envelope_bytes(
        f_identity["domain"], "SP", f_identity["payload"])).hexdigest() == f_identity["digest"]
    print("SPINE_IDENTITY_CONTROLS_PASS full_envelopes=true independent_lattices=true collisions=true")


def main():
    identity_controls()
    graph_group_controls()
    cases = {
        "Z2": abelian((2,)), "Z3": abelian((3,)), "Z4": abelian((4,)), "V4": abelian((2, 2)), "Z5": abelian((5,)),
        "Z6": abelian((2, 3)), "Z7": abelian((7,)), "Z8": abelian((8,)), "Z2xZ4": abelian((2, 4)), "Z2^3": abelian((2, 2, 2)),
        "Z3^2": abelian((3, 3)),
        "S3": permutation_group([(1, 0, 2), (1, 2, 0)], 3),
        "D4": permutation_group([(1, 2, 3, 0), (0, 3, 2, 1)], 4),
        "Q8": quaternion(),
        "Fibonacci": fibonacci(), "Ising": ising(), "TY(V4)": tambara_yamagami_v4(), "Rep(S3)": rep_s3(), "Rep(A4)": rep_a4(),
    }
    expected_orders = {"Z2^3": 168, "S3": 6, "D4": 8, "Q8": 24, "V4": 6, "Z3^2": 48, "TY(V4)": 6, "Rep(A4)": 2}
    compared = 0
    for name, case in cases.items():
        for variant in (case, shuffled(case, 1), shuffled(case, 2)):
            labels, unit, rows = variant
            pruned = checked_context(labels, unit, rows)
            exhaustive = exhaustive_layout(labels, unit, rows)
            assert pruned == exhaustive, "pruned layout differs from exhaustive on " + name
            if name in expected_orders:
                assert pruned["automorphism_order"] == expected_orders[name], (name, pruned["automorphism_order"])
            compared += 1
    # The public identity domain validates unit and dual pairing, not
    # associativity. Its exact minimum also covers these non-ring tensors;
    # no fusion theorem or machine-integer ceiling can enter the pruning.
    random_values = random.Random(736)
    for rank in range(2, 6):
        for _ in range(8):
            products = {(a, b): {c: n for c in range(rank)
                        if (n := (int(a == b) if c == 0 else
                                  random_values.choice((0, 1, 2, 2**70))))}
                        for a in range(1, rank) for b in range(1, rank)}
            labels, unit, rows = fusion_ring(list(range(rank)), 0, products)
            labels, unit = list(map(str, labels)), str(unit)
            rows = [[str(a), str(b), str(c), n] for a, b, c, n in rows]
            assert checked_context(labels, unit, rows) == exhaustive_layout(labels, unit, rows)
            compared += 1
    labels, unit, rows = abelian((2, 2, 2, 2))
    SPINE._canonical_based_ring_cached.cache_clear()
    started = time.time()
    rank16 = SPINE.canonical_based_ring_context(labels, unit, rows)["payload"]
    seconds = time.time() - started
    assert rank16["automorphism_order"] == 20160 and rank16["rank"] == 16
    assert seconds < 60, "rank-16 layout took %.1f s" % seconds
    for seed in (3, 4):
        order, _, _ = shuffled((labels, unit, rows), seed)
        assert SPINE.canonical_based_ring_context(order, unit, rows)["payload"] == rank16, "rank-16 layout depends on label order"
    print("spine_canonical_layout_test: PASS cases=%d pruned_equals_exhaustive=true z2_4_rank16=true z2_4_seconds=%.1f" % (compared, seconds))
    return 0


if __name__ == "__main__":
    sys.exit(main())
