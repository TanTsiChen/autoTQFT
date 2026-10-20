#!/usr/bin/env python
"""Independent, standard-library-only verifier of affh83_certificate.json.

No imports from the generator. In particular, length-8 completeness is
checked by RREF enumeration, and affine derivatives are evaluated directly.
The generator separately exhausts Jacobi for the explicit root algebra.
The mathematical reduction of arbitrary actions is in AffH83_result.md.
"""

from collections import Counter
from itertools import combinations, product
import json
from pathlib import Path
import resource
import sys


def dot(x, y):
    return sum(a * b for a, b in zip(x, y))


def bits(x, n):
    return tuple((x >> j) & 1 for j in range(n))


def add(x, y):
    return tuple((a + b) % 2 for a, b in zip(x, y))


def int_word(x):
    return sum(a << j for j, a in enumerate(x))


def tuple_span(rows, n):
    vectors = [bits(v, n) for v in rows]
    return sorted({tuple(sum(t * v[j] for t, v in zip(coeff, vectors)) % 2
                         for j in range(n))
                   for coeff in product([0, 1], repeat=len(vectors))})


def affine_radical(words):
    q = {x: (sum(x) // 4) % 2 for x in words}
    return [d for d in words if all(q[add(c, d)] == (q[c] + q[d]) % 2 for c in words)]


def verify_codes(data):
    for w, tr, square, q in data["weight_rows"]:
        signs = [-1] * w + [1] * (16 - w)
        assert tr == sum(a * b for a, b in combinations(signs, 2))
        # Direct cancellation of two copies of the ordered Clifford word.
        monomial, sign = list(range(w)), 1
        for i in range(w):
            pos = monomial.index(i)
            sign *= (-1) ** (len(monomial) - pos)
            monomial.pop(pos)
        assert square == sign and not monomial
        assert q == (w // 4) % 2
    assert [row[0] for row in data["weight_rows"]] == list(range(17))
    assert data["four_coordinate_patterns"] == [int_word(v) for v in product([0, 1], repeat=4)
                                                 if sum(v) % 4 == 0]

    certified = set()
    for rows in data["length8_code_bases"]:
        words = tuple_span(rows, 8)
        assert len(words) == 16 and all(sum(x) % 4 == 0 for x in words)
        assert affine_radical(words) == [(0,) * 8, (1,) * 8]
        certified.add(tuple(words))
    assert len(certified) == len(data["length8_code_bases"]) == 30

    # Each 4-dimensional subspace has one RREF basis. The allowed free
    # entries are precisely nonpivot columns to the right of each pivot.
    # Pruning on row weights and orthogonality is necessary and sufficient
    # for a doubly-even span, by the binary weight/intersection identity.
    enumerated, rref_space = set(), 0
    for pivots in combinations(range(8), 4):
        free = [[j for j in range(p + 1, 8) if j not in pivots] for p in pivots]
        rref_space += 2 ** sum(map(len, free))
        options = []
        for p, cols in zip(pivots, free):
            rows = []
            for values in product([0, 1], repeat=len(cols)):
                row = [0] * 8
                row[p] = 1
                for j, value in zip(cols, values):
                    row[j] = value
                if sum(row) % 4 == 0:
                    rows.append(tuple(row))
            options.append(rows)
        for rows in product(*options):
            if all(dot(u, v) % 2 == 0 for u, v in combinations(rows, 2)):
                enumerated.add(tuple(tuple_span([int_word(r) for r in rows], 8)))
    assert rref_space == 200787 and enumerated == certified

    assert len(data["length16_examples"]) == 2
    assert {ex["name"] for ex in data["length16_examples"]} == {
        "H8_direct_sum_H8", "paired_D16_plus"}
    for ex in data["length16_examples"]:
        words = tuple_span(ex["basis"], 16)
        assert len(words) == 256 and all(sum(x) % 4 == 0 for x in words)
        actual_radical = sorted(int_word(x) for x in affine_radical(words))
        assert actual_radical == ex["radical"]
        expected_radical = [0, 255, 65280, 65535] if ex["name"] == "H8_direct_sum_H8" else [0, 65535]
        assert actual_radical == expected_radical
        assert {str(k): v for k, v in Counter(map(sum, words)).items()} == ex["weight_distribution"]
    return {"rref_subspaces_covered": rref_space, "length8_codes": len(certified),
            "direct_affine_derivative_pairs": 30 * 16 ** 2 + 2 * 256 ** 2}


def sparse_comm(a, b):
    result = {}
    for first, second, sign in ((a, b, 1), (b, a, -1)):
        for (i, j), v in first.items():
            for (k, l), w in second.items():
                if j == k:
                    result[i, l] = result.get((i, l), 0) + sign * v * w
    return {ij: v for ij, v in result.items() if v}


def verify_roots(data):
    g, b2 = data["gram"], data["basis_twice"]
    assert all(sum(b2[k][i] * b2[k][j] for k in range(8)) == 4 * g[i][j]
               for i in range(8) for j in range(8))
    expected_g = [
        [2, 0, -1, 0, 0, 0, 0, 0], [0, 2, 0, -1, 0, 0, 0, 0],
        [-1, 0, 2, -1, 0, 0, 0, 0], [0, -1, -1, 2, -1, 0, 0, 0],
        [0, 0, 0, -1, 2, -1, 0, 0], [0, 0, 0, 0, -1, 2, -1, 0],
        [0, 0, 0, 0, 0, -1, 2, -1], [0, 0, 0, 0, 0, 0, -1, 2],
    ]
    assert g == expected_g
    roots = list(map(tuple, data["roots"]))
    assert len(set(roots)) == len(roots) == 240
    doubled = [tuple(dot(row, x) for row in b2) for x in roots]
    expected = set()
    for i, j in combinations(range(8), 2):
        for a, b in product([-2, 2], repeat=2):
            y = [0] * 8
            y[i], y[j] = a, b
            expected.add(tuple(y))
    expected |= {y for y in product([-1, 1], repeat=8) if y.count(-1) % 2 == 0}
    assert set(doubled) == expected
    assert all(sum(v * v for v in y) == 8 for y in doubled)
    lookup = {x: i for i, x in enumerate(roots)}

    def root_sum(a, b):
        return lookup.get(tuple(x + y for x, y in zip(roots[a], roots[b])))

    def epsilon(a, b):
        exponent = sum(roots[a][i] * roots[b][i] for i in range(8))
        exponent += sum(roots[a][i] * g[i][j] * roots[b][j]
                        for i in range(8) for j in range(i))
        return -1 if exponent % 2 else 1

    traces = [8 + sum(-1 if dot(bits(v, 8), x) % 2 else 1 for x in roots) for v in range(256)]
    assert traces == data["toral_traces"]
    assert Counter(traces) == {-8: 135, 24: 120, 248: 1}
    seen = set()
    for v, parent, reflection in data["singular_orbit_tree"]:
        assert v not in seen and traces[v] == -8
        if not seen:
            assert (v, parent, reflection) == (1, 1, -1)
        else:
            assert parent in seen and 0 <= reflection < 8
            u = bits(parent, 8)
            image = tuple((u[j] - u[reflection] * g[reflection][j]) % 2 for j in range(8))
            assert v == int_word(image)
        seen.add(v)
    assert seen == {v for v, tr in enumerate(traces) if tr == -8}

    d8_signs, spin_signs = dict(data["d8_root_signs"]), dict(data["half_spin_signs"])
    d8 = [a for a, y in enumerate(doubled) if all(v % 2 == 0 for v in y)]
    half = [a for a in range(240) if a not in d8]
    assert set(d8_signs) == set(d8) and set(spin_signs) == set(half)
    assert len(data["d8_root_signs"]) == 112 and len(data["half_spin_signs"]) == 128
    assert all(s in (-1, 1) for s in list(d8_signs.values()) + list(spin_signs.values()))
    matrices = {}
    for a in d8:
        y = doubled[a]
        pos, neg = [i for i, v in enumerate(y) if v == 2], [i for i, v in enumerate(y) if v == -2]
        if len(pos) == 2:
            i, j = pos
            matrix = {(i, 8 + j): 1, (j, 8 + i): -1}
        elif len(neg) == 2:
            i, j = neg
            matrix = {(8 + j, i): 1, (8 + i, j): -1}
        else:
            i, j = pos[0], neg[0]
            matrix = {(i, j): 1, (8 + j, 8 + i): -1}
        matrices[a] = {ij: s * d8_signs[a] for ij, s in matrix.items()}
    for a, b in product(d8, repeat=2):
        c = root_sum(a, b)
        if c is not None:
            rhs = {ij: s * epsilon(a, b) for ij, s in matrices[c].items()}
        elif all(u + v == 0 for u, v in zip(roots[a], roots[b])):
            rhs = {(i, i): -v // 2 for i, v in enumerate(doubled[a]) if v}
            rhs.update({(8 + i, 8 + i): v // 2 for i, v in enumerate(doubled[a]) if v})
        else:
            rhs = {}
        assert sparse_comm(matrices[a], matrices[b]) == rhs

    # Exterior operations use sorted lists, independently of the bit-mask
    # implementation in the generator.
    nonzero_edges = 0
    for a, b in product(d8, half):
        occupied = [i for i, v in enumerate(doubled[b]) if v > 0]
        plus = [i for i, v in enumerate(doubled[a]) if v == 2]
        minus = [i for i, v in enumerate(doubled[a]) if v == -2]
        if len(plus) == 2:
            operations = [(plus[1], True), (plus[0], True)]
        elif len(minus) == 2:
            operations = [(minus[0], False), (minus[1], False)]
        else:
            operations = [(minus[0], False), (plus[0], True)]
        sign = 1
        for i, create in operations:
            if (i in occupied) == create:
                sign = 0
                break
            sign *= (-1) ** sum(j < i for j in occupied)
            if create:
                occupied.append(i)
                occupied.sort()
            else:
                occupied.remove(i)
        c = root_sum(a, b)
        if sign == 0:
            assert c is None
        else:
            assert c is not None
            assert tuple(1 if i in occupied else -1 for i in range(8)) == doubled[c]
            assert d8_signs[a] * spin_signs[b] * sign == epsilon(a, b) * spin_signs[c]
            nonzero_edges += 1
    assert nonzero_edges == 3584
    return {"roots": len(roots), "toral_characters": len(traces),
            "d8_bracket_pairs": 112 ** 2, "half_spin_pairs": 112 * 128}


def main():
    if not __debug__:
        raise RuntimeError("Do not run this checker with python -O")
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name("affh83_certificate.json")
    data = json.loads(path.read_text())
    assert data["format"] == "AffH83-paper-support-v1"
    counts = verify_codes(data) | verify_roots(data)
    rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    counts["peak_rss_bytes"] = rss if sys.platform == "darwin" else rss * 1024
    assert counts["peak_rss_bytes"] < 4_000_000_000
    Path(__file__).with_name("affh83_independent_output.json").write_text(json.dumps(counts, indent=2) + "\n")
    print(json.dumps(counts, indent=2))
    print("Certificate accepted by the independent verifier.")


if __name__ == "__main__":
    main()
