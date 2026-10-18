"""Exhaust all singular subspaces of E8/2E8 and a specified 2^8 sign image.

Also enumerate all 256 sign lifts of one root reflection and all admissible
toral extensions. This does not enumerate O(E8) or all phase denominators.
"""
from collections import Counter
from pathlib import Path
import json
import sys
import numpy as np
import sympy as sp
from lattice_exact import (binary_basis, binary_span, bits, cocycle, compose,
    e8_basis, f_coeff, f_eval, integral, integer_kernel, mask, matrix_json,
    preimage_basis)
from check_certificates import bounded_i64, type_congruences

ROOT = Path(__file__).resolve().parents[1]


def singular_subspaces(G):
    vectors = [bits(x, 8) for x in range(256)]
    qs = [int((v.T * G * v)[0] / 2) & 1 for v in vectors]
    pairrows = [mask(G * v) for v in vectors]
    singular = [x for x in range(1, 256) if qs[x] == 0]
    levels = [{()}]
    for d in range(1, 5):
        subspaces = set()
        for K in levels[-1]:
            span = set(binary_span(K))
            for v in singular:
                if v not in span and all((pairrows[v] & w).bit_count() % 2 == 0 for w in K):
                    subspaces.add(binary_basis(K + (v,)))
        levels.append(subspaces)
    assert [len(s) for s in levels] == [1, 135, 1575, 2025, 270]
    return levels, vectors, qs


def sign_image_audit(B, G, maximal, vectors):
    roots = []
    for j in range(0, 8, 2):
        for sign in [-1, 1]:
            v = sp.zeros(8, 1)
            v[j], v[j + 1] = 1, sign
            roots.append(B.inv() * v)
    gens = [sp.eye(8) - a * a.T * G for a in roots]
    images = [sp.eye(8)]
    for S in gens:
        assert integral(S) and S.T * G * S == G
        images += [T * S for T in list(images)]
    assert len({tuple(S) for S in images}) == 256
    vs = np.array([list(map(int, v)) for v in vectors], dtype=np.int64)
    Gn = bounded_i64(G)
    counts = Counter()
    for S in images:
        Sn = bounded_i64(S)
        projected_bound = 8 * (1 + int(np.max(np.abs(Sn))))
        assert 64 * int(np.max(np.abs(Gn))) * projected_bound ** 2 < 2 ** 62
        projected2 = vs @ (np.eye(8, dtype=np.int64) + Sn).T
        fixed = np.all(projected2 % 2 == 0, axis=1)
        # Values for nonfixed words are never used.
        projected = projected2 // 2
        pair = (projected @ Gn @ projected.T) % 2
        minus = 8 - len((S - sp.eye(8)).nullspace())
        for K in maximal:
            if all(fixed[v] for v in K):
                counts["pointwise_fixed_pairs"] += 1
                if all(pair[v, w] == 0 for v in K for w in K):
                    counts["mixed_polar_pairs"] += 1
                    assert S == sp.eye(8) or S == -sp.eye(8)
                    counts["minus_dimension_" + str(minus)] += 1
    assert counts["mixed_polar_pairs"] == 540
    return {"image_order": 256, "image_rank": 8,
            "maximal_singular_subspaces": 270, "pairs_tested": 256 * 270,
            "counts": dict(counts), "generators": [matrix_json(S) for S in gens]}


def phase_type(G, C, S, phase, U):
    fc = f_coeff(C, S)
    b = sp.Matrix([f_eval(fc, U[:, j]) ^ ((phase & mask(U[:, j])).bit_count() & 1)
                   for j in range(U.cols)])
    if U.cols:
        value = sp.Rational(8 - U.cols, 4) + (b.T * (U.T * G * U).inv() * b)[0] / 2
    else:
        value = sp.Rational(2)
    assert value.q == 1
    return int(value) & 1


def reflection_audit(G, levels, vectors, qs):
    C = cocycle(G)
    root = sp.eye(8)[:, 1]
    S = sp.eye(8) - root * root.T * G
    U = integer_kernel(S - sp.eye(8))
    Uminus = integer_kernel(-S - sp.eye(8))
    theta = (-sp.eye(8), 0)
    fixed = [v for v in range(256) if mask((S - sp.eye(8)) * vectors[v]) == 0]
    toral_phases = [mask(G * v) for v in vectors]
    type_table = {}
    counts = Counter()
    for p in range(256):
        square = compose(C, (S, p), (S, p))
        if square[1] != 0:
            counts["order_four"] += 1
        else:
            a = phase_type(G, C, S, p, U)
            type_table[p] = a
            counts["order_two_type_" + str(a)] += 1
    assert counts == Counter(order_four=128, order_two_type_0=72, order_two_type_1=56)
    maximum = 0
    lift_records = []
    witness = None
    for p, a in type_table.items():
        if a:
            continue
        gt = compose(C, (S, p), theta)
        assert gt == compose(C, theta, (S, p))
        assert phase_type(G, C, gt[0], gt[1], Uminus) == 0
        allowed = {v for v in fixed if qs[v] == 0 and type_table[p ^ toral_phases[v]] == 0}
        per_rank = []
        chosen = None
        for d, spaces in enumerate(levels):
            passed = [K for K in sorted(spaces) if all(v in allowed for v in binary_span(K))]
            per_rank.append(len(passed))
            if passed:
                maximum = max(maximum, d)
                chosen = passed[0]
        lift_records.append({"phase_mask": p, "admissible_toral_subspaces_by_dimension": per_rank})
        if witness is None and chosen is not None:
            K = sp.Matrix.hstack(*(bits(x, 8) for x in chosen))
            images = [(sp.eye(8), 0), (S, p), theta, gt]
            data = []
            for T, q in images:
                V = integer_kernel(T - sp.eye(8))
                data.append({"matrix": matrix_json(T), "phase_mask": q,
                             "fixed_basis": matrix_json(V),
                             "type_checks": type_congruences(G, T, q, V, K)})
            M = preimage_basis(chosen, 8)
            projected_matrix = M.inv() * (sp.eye(8) + S) * M / 2
            assert not integral(projected_matrix)
            bad = next((i, j, projected_matrix[i, j]) for i in range(8) for j in range(8)
                       if projected_matrix[i, j].q != 1)
            witness = {"gram": matrix_json(G), "c": 8, "b": 2,
                       "k": len(chosen), "r": len(chosen) + 2,
                       "toral_basis_masks": list(chosen), "images": data,
                       "M_basis": matrix_json(M), "N_gram": matrix_json(M.T * G * M / 2),
                       "N_determinant": int((M.T * G * M / 2).det()),
                       "nonintegral_projector": matrix_json(projected_matrix),
                       "nonintegral_entry": [bad[0], bad[1], str(bad[2])],
                       "isotypic_dimensions": [1, 7]}
    assert maximum == 3 and witness["k"] == 3
    return {"lift_counts": dict(counts), "lift_records": lift_records,
            "maximum_toral_dimension": maximum,
            "sharp_nonmaximal_toral_witness": witness}


def main():
    assert Path(sys.prefix).name == "instrMCPdev"
    B = e8_basis()
    G = B.T * B
    levels, vectors, qs = singular_subspaces(G)
    print("All singular subspaces:", [len(x) for x in levels], flush=True)
    result = {"python": sys.executable,
              "scope": "all singular subspaces; a specified root-sign image and all sign lifts of one reflection",
              "singular_subspace_counts": [len(x) for x in levels],
              "maximal_singular_bases": [list(x) for x in sorted(levels[4])],
              "sign_image": sign_image_audit(B, G, levels[4], vectors),
              "reflection": reflection_audit(G, levels, vectors, qs)}
    path = ROOT / "results/e8_exhaustive.json"
    path.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"result": str(path.relative_to(ROOT)),
                      "mixed_polar_pairs": result["sign_image"]["counts"]["mixed_polar_pairs"],
                      "reflection_maximum_k": result["reflection"]["maximum_toral_dimension"],
                      "nonmaximal_witness_r": result["reflection"]["sharp_nonmaximal_toral_witness"]["r"]}), flush=True)


if __name__ == "__main__":
    main()
