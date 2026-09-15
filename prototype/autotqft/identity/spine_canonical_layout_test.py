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

import itertools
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


def main():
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
