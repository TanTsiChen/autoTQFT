"""Exact toral-orbit certificates for an all-rank obstruction to glue descent.

The proof is uniform in t; enumeration at t <= 4 audits its finite quadratic
and lattice formulas. This is an equality family, NOT a counterexample to L.
Every test must run in instrMCPdev.
"""
from collections import Counter
from pathlib import Path
import json
import sys

import sympy as sp
from sympy.matrices.normalforms import hermite_normal_form, smith_normal_form

from lattice_exact import binary_basis, binary_span, integral, matrix_json

ROOT = Path(__file__).resolve().parents[1]


def integer_matrix(A):
    assert integral(A)
    return sp.Matrix(A.rows, A.cols, [int(x) for x in A])


def quadratic(word, t):
    return sum(((word >> (2*j)) & 1) * ((word >> (2*j+1)) & 1)
               for j in range(t)) % 2


def lagrangians(t):
    """Grow singular subspaces, canonicalizing independently of lattice data."""
    singular = [v for v in range(1, 1 << (2*t)) if quadratic(v, t) == 0]
    level = {()}
    for _ in range(t):
        following = set()
        for U in level:
            words = set(binary_span(U))
            for v in singular:
                if v not in words and all(quadratic(v ^ u, t) == 0 for u in U):
                    following.add(binary_basis((*U, v)))
        level = following
    return sorted(level)


def model(t):
    n = 8*t
    D8 = sp.Matrix.hstack(2*sp.eye(8)[:, 0],
                         *(sp.eye(8)[:, 0]+sp.eye(8)[:, j] for j in range(1, 8)))
    D = sp.diag(*([D8]*t))
    lifts = sp.zeros(n, 2*t)
    for j in range(t):
        lifts[8*j:8*j+8, 2*j] = sp.ones(8, 1)/2
        lifts[:, 2*j+1] = lifts[:, 2*j]
        lifts[8*j, 2*j+1] -= 1
    M = hermite_normal_form(integer_matrix(2*D.inv().T))
    return D, lifts, M


def overlattice(D, lifts, U):
    vectors = [lifts*sp.Matrix([v >> i & 1 for i in range(lifts.cols)]) for v in U]
    return hermite_normal_form(integer_matrix(sp.Matrix.hstack(2*D, *(2*v for v in vectors))))/2


def main():
    assert Path(sys.prefix).name == "instrMCPdev"
    families = []
    for t in range(1, 5):
        D, lifts, M = model(t)
        n = 8*t
        vertices = []
        histogram = Counter()
        for U in lagrangians(t):
            T = overlattice(D, lifts, U)
            G = T.T*T
            assert abs(T.det()) == 1 and integral(G)
            assert all(G[i, i] % 2 == 0 for i in range(n))
            J = T.inv()*2
            assert integral(J)
            snf = smith_normal_form(integer_matrix(J), domain=sp.ZZ)
            factors = [abs(int(snf[i, i])) for i in range(n) if abs(snf[i, i]) > 1]
            half_rank = len(binary_basis(sum((((v >> (2*j)) ^ (v >> (2*j+1))) & 1) << j
                                                   for j in range(t)) for v in U))
            assert factors == [2]*(8*t-2*half_rank)+[4]*half_rank
            assert len(factors) == 8*t-half_rank
            histogram[len(factors)] += 1
            vertices.append({"U_basis": list(U), "basis": matrix_json(T),
                             "glue_invariant_factors": factors,
                             "half_projection_rank": half_rank,
                             "intersection_with_anisotropic_span_dimension": t-half_rank})
        total = 2
        for j in range(1, t):
            total *= 2**j+1
        assert len(vertices) == total
        families.append({"t": t, "c": n, "b": 4*t, "k": t, "r": 5*t,
            "delta": 3*t, "g_all_vertices": 8*t, "minimum_d": 7*t,
            "D_basis": matrix_json(D), "discriminant_lifts": matrix_json(lifts),
            "M_invariant_basis": matrix_json(M), "N_invariant_gram": matrix_json(M.T*M/2),
            "lagrangian_count": len(vertices), "d_histogram": dict(histogram),
            "vertices": vertices})
        print(json.dumps({key: families[-1][key] for key in
                          ["t", "lagrangian_count", "d_histogram", "minimum_d"]}), flush=True)
    result = {"status": "exact equality-family audit; no KILL", "python": sys.executable,
        "proof_scope": "uniform for every positive t; finite certificates for t=1,2,3,4",
        "action_source": "tensor powers of the full action in round3_glue.json",
        "transport_dependency": "K10 specified-action orbifold transport, not a new Lean proof",
        "families": families, "universal_Statement_L": "open"}
    (ROOT / "results/round4_toral_orbit.json").write_text(json.dumps(result, indent=2)+"\n")


if __name__ == "__main__":
    main()
