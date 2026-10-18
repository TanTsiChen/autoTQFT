"""Independent read-back of the full quadratic-sign exclusion certificate.

Uses rational matrix conjugation, least-pivot elimination and a different,
ordered-span enumeration. Does not import the producer or its algorithms.
"""
from collections import Counter
from itertools import combinations
from math import prod
from pathlib import Path
import hashlib
import json
import sys
import time

import sympy as sp
from lattice_exact import assert_even_unimodular, bw32_basis, integral

ROOT = Path(__file__).resolve().parents[1]


def reduce_rows(values):
    pivots = {}
    for value in values:
        value = int(value)
        while value:
            pivot = value & -value
            if pivot in pivots:
                value ^= pivots[pivot]
            else:
                pivots[pivot] = value
                break
    for pivot in sorted(pivots, reverse=True):
        for other in sorted(pivots):
            if other < pivot and pivots[other] & pivot:
                pivots[other] ^= pivots[pivot]
    return tuple(pivots[p] for p in sorted(pivots))


def nullspace(values, n):
    reduced = reduce_rows(values)
    pivots = {v & -v for v in reduced}
    answer = []
    for j in range(n):
        if 1 << j not in pivots:
            x = 1 << j
            for row in reduced:
                if row >> j & 1:
                    x |= row & -row
            answer.append(x)
    return tuple(answer)


def matrix_rows(A):
    return tuple(sum((int(A[i, j]) % 2) << j for j in range(A.cols)) for i in range(A.rows))


def all_words(basis):
    words = {0}
    for x in basis:
        words |= {v ^ x for v in words}
    return tuple(sorted(words))


def main():
    assert Path(sys.prefix).name == "instrMCPdev"
    started = time.monotonic()
    path = ROOT/"results/round6_bw_full.json"
    data = json.loads(path.read_text())
    B = bw32_basis()
    G = B.T*B/8
    assert B == sp.Matrix(data["basis"]) and G == sp.Matrix(data["gram"])
    assert_even_unimodular(G)
    Bi = B.inv()
    monomials = [(i,) for i in range(5)] + list(combinations(range(5), 2))

    def image(word):
        diagonal = [1-2*(sum(all(x >> j & 1 for j in m)
                       for i, m in enumerate(monomials) if word >> i & 1) % 2) for x in range(32)]
        return Bi*sp.diag(*diagonal)*B

    generators = [image(1 << i) for i in range(15)]
    T = sp.Matrix(data["filtration_basis_mod_two"])
    Ti = T.inv_mod(2)
    actions = []
    for S in generators:
        assert integral(S) and S.T*G*S == G and S*S == sp.eye(32)
        A = Ti*(S-sp.eye(32))*T % 2
        assert A[:1, :] == sp.zeros(1, 32)
        assert A[:16, 1:] == sp.zeros(16, 31)
        assert A[:31, 16:] == sp.zeros(31, 16)
        actions.append(A)
    first = sp.Matrix.hstack(*(A[1:16, 0] for A in actions))
    pairing = sp.Matrix.vstack(*(A[31, 16:31] for A in actions))
    assert first == sp.Matrix(data["first_layer_coordinate_matrix"])
    assert pairing == sp.Matrix(data["top_pairing_matrix"])
    first.inv_mod(2)
    pairing.inv_mod(2)
    mult = [pairing*A[16:31, 1:16]*first % 2 for A in actions]
    assert all(M == M.T and all(M[i, i] == 0 for i in range(15)) for M in mult)
    assert all(mult[i][:, j] == mult[j][:, i] for i in range(15) for j in range(15))
    gen_rows = [matrix_rows(M) for M in mult]
    assert [list(r) for r in gen_rows] == data["multiplication_generator_rows"]
    rows = []
    ranks = []
    for word in range(1 << 15):
        rs = [0]*15
        for i in range(15):
            if word >> i & 1:
                rs = [x ^ y for x, y in zip(rs, gen_rows[i])]
        rows.append(rs)
        ranks.append(len(reduce_rows(rs)))
    assert Counter(ranks[1:]) == {6: 651, 10: 18228, 14: 13888}
    assert hashlib.sha256(bytes(ranks[1:])).hexdigest() == data["multiplication_rank_sha256"]
    for v in range(1, 1 << 15):
        if ranks[v] == 10:
            ann = nullspace(rows[v], 15)
            double = nullspace([r for w in ann for r in rows[w]], 15)
            assert len(double) == 1

    low = {0} | {v for v in range(1, 1 << 15) if ranks[v] == 6}
    # Removing the highest binary pivot gives a unique predecessor. Requiring
    # x to be the least element of the new coset enumerates each span once.
    level = [((0,), ())]
    counts = []
    for dim in range(1, 5):
        next_level = []
        for U, constraints in level:
            candidates = low.copy()
            for u in U[1:]:
                candidates &= {v ^ u for v in low}
            for x in sorted(v for v in candidates if v > U[-1]):
                coset = tuple(sorted(x ^ u for u in U))
                if x != coset[0]:
                    continue
                combined = reduce_rows((*constraints, *rows[x]))
                if len(combined) <= 10:
                    next_level.append((tuple(sorted((*U, *coset))), combined))
        level = next_level
        assert len({u for u, _ in level}) == len(level)
        counts.append(len(level))
    assert counts == data["low_rank_subspaces_with_annihilator_at_least_five"] == [651, 9765, 9765, 1953]
    closures = {all_words(nullspace(r, 15)) for _, r in level}
    assert len(closures) == 63
    saved = {all_words(rec["nonconstant_image_basis"]): rec for rec in data["exceptional_images"]}
    assert set(saved) == closures
    patterns = Counter()
    for words, record in saved.items():
        basis = record["nonconstant_image_basis"]
        assert len(reduce_rows(basis)) == 5 and len(words) == 32
        gens = [image(w) for w in basis]
        constraints = [r for S in gens for r in matrix_rows(S-sp.eye(32))]
        F = nullspace(constraints, 32)
        assert len(F) == 16
        assert reduce_rows(F) == reduce_rows(record["fixed_basis"])
        V = sp.Matrix(32, 16, lambda i, j: F[j] >> i & 1)
        S = image(record["polar_witness_word"])
        assert record["polar_witness_word"] in words
        projected = (V+S*V)/2
        assert integral(projected)
        H = projected.T*G*projected
        assert all(H[i, i] % 2 == 0 for i in range(16))
        assert len(reduce_rows(matrix_rows(H))) == record["polar_rank"] == 8
        assert record["upper_rank"] == 6+16-8//2 == 18
        characters = Counter()
        for x in range(32):
            values = []
            for w in basis:
                values.append(sum(all(x >> j & 1 for j in m)
                                  for i, m in enumerate(monomials) if w >> i & 1) % 2)
            characters[tuple(values)] += 1
        patterns[tuple(sorted(characters.values()))] += 1
    choose = lambda n, k: prod(2**(n-i)-1 for i in range(k)) // prod(2**(k-i)-1 for i in range(k))
    covered = sum(choose(16, k) for k in range(17))
    assert covered == data["subspaces_covered_by_proof"] == 134732283882873635911
    assert data["not_excluded"] == 0
    result = {"status": "passed", "python": sys.executable,
        "scope": "independent full RM(2,5) image-subgroup exclusion, not full O(BW32)",
        "multiplication_masks_checked": 32767, "rank_ten_double_annihilators_checked": 18228,
        "independent_low_subspace_counts": counts,
        "exceptional_images_checked": 63, "exceptional_upper_rank": 18,
        "exceptional_character_patterns": [{"ranks": list(p), "count": c} for p, c in sorted(patterns.items())],
        "subspaces_covered_by_proof": covered, "not_excluded": 0,
        "first_open_lattice_rank": 32, "universal_L": "OPEN; no KILL",
        "elapsed_seconds": round(time.monotonic()-started, 3),
        "result_sha256": {path.name: hashlib.sha256(path.read_bytes()).hexdigest()}}
    (ROOT/"results/round6_bw_verification.json").write_text(json.dumps(result, indent=2)+"\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
