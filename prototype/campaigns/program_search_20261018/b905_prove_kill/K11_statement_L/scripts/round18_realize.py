"""A dependent-sign rank-21 radical witness on A1^2 D6 D4^3 D12."""
from pathlib import Path
from functools import reduce
import json
import sys

import sympy as sp
from sympy.matrices.normalforms import hermite_normal_form, smith_normal_form, smith_normal_decomp

from lattice_exact import (assert_even_unimodular, binary_basis, binary_kernel, binary_span,
    bits, cocycle, compose, f_coeff, f_eval, integral, integer_kernel, mask, matrix_json, solve_binary)
from round9_phase import phase_equations, phase_span
from round15_local import system, rhs_for
from round16_realize import dn

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/round18"


def main():
    assert Path(sys.prefix).name == "instrMCPdev"
    OUT.mkdir(exist_ok=True)
    ranks = [1, 1, 6, 4, 4, 4, 12]
    starts = [sum(ranks[:i]) for i in range(7)]
    local = [sp.Matrix([[2]])]*2+[dn(n).T*dn(n) for n in ranks[2:]]
    Q = sp.diag(*local)
    disc = []
    for i, n in enumerate(ranks):
        if i < 2:
            local_dual = [sp.Matrix([sp.Rational(1, 2)])]
        else:
            local_dual = [dn(n).inv()*sp.ones(n, 1)/2,
                          dn(n).inv()*sp.Matrix([-1]+[1]*(n-1))/2]
        for y in local_dual:
            v = sp.zeros(32, 1)
            v[starts[i]:starts[i]+n, 0] = y
            disc.append(v)
    p, aa, bb = 15, [3, 16, 64, 256, 1024], [5, 32, 128, 512, 2048]
    edges = [(0, j) for j in range(1, 5)]+[(1, 2), (2, 3), (3, 1)]
    H = binary_basis([p]+[bb[i] ^ reduce(int.__xor__,
            (aa[v if u == i else u] for u, v in edges if i in (u, v)), 0) for i in range(5)])
    def vector(word):
        return sum((disc[i] for i in range(12) if word >> i & 1), sp.zeros(32, 1))
    words = binary_span(H)
    assert len(words) == 64 and all((vector(w).T*Q*vector(w))[0] % 2 == 0 for w in words)
    T = hermite_normal_form(sp.Matrix.hstack(2*sp.eye(32), *(2*vector(w) for w in H)).applyfunc(int))/2
    G, J = T.T*Q*T, T.inv()
    assert_even_unimodular(G)
    assert integral(J) and abs(J.det()) == 64
    smith = smith_normal_form(J.applyfunc(int), domain=sp.ZZ)
    invariants = sorted(abs(int(smith[i, i])) for i in range(32))
    assert invariants == [1]*26+[2]*6
    for i, n in enumerate(ranks):
        D = smith_normal_form(J[:, starts[i]:starts[i]+n].applyfunc(int), domain=sp.ZZ)
        assert all(abs(D[j, j]) == 1 for j in range(n))
    masks = [1, 2, 12, 48, 192, 768, 3072]
    B = binary_kernel([7], 7)
    phases_R = [2, 13, 0, 0, 0, 0]
    eqR = phase_equations(B, [p], masks, p, 12)
    assignR = sum(t << (12*j) for j, t in enumerate(phases_R))
    assert all((a & assignR).bit_count() % 2 == v for a, v in eqR)
    assert phase_span(B, phases_R, masks, p) == (p,)
    HB = [h for h in words if all((h & sum(masks[i] for i in range(7) if w >> i & 1)) in words for w in B)]
    assert HB == [0]
    coordinate_signs = [sum(1 << k for i, n in enumerate(ranks) if w >> i & 1 for k in range(starts[i], starts[i]+n)) for w in B]
    signs, A = system(T, coordinate_signs)
    rhs = rhs_for(G, signs)
    C = cocycle(G)
    extra, rhs_extra = [], []
    for j, S in enumerate(signs):
        f = f_coeff(C, S)
        for i, v in enumerate(disc):
            w = 2*T.inv()*v
            assert integral(w)
            row = [0]*192
            row[32*j:32*(j+1)] = list(w)
            extra.append(row)
            rhs_extra.append((phases_R[j] >> i & 1) ^ f_eval(f, w))
    A = A.col_join(sp.Matrix(extra))
    rhs += rhs_extra
    try:
        assignment = solve_binary([(mask(A[i, :]), rhs[i]) for i in range(A.rows)], 192)
        phase = [sp.Rational(assignment >> j & 1, 2) for j in range(192)]
        solver = "exact binary solution of the full integer equations"
    except ValueError:
        D, P, V = smith_normal_decomp(A, domain=sp.ZZ)
        assert P*A*V == D
        rank = sum(D[i, i] != 0 for i in range(192))
        rr = P*sp.Matrix(rhs)
        assert all(rr[i] % 2 == 0 for i in range(rank, A.rows)), "No prescribed full section"
        y = sp.zeros(192, 1)
        for i in range(rank):
            y[i] = rr[i]/(2*D[i, i])
        phase = list(V*y)
        solver = "exact integer Smith solution in R/Z"
    M = int(sp.ilcm(*(v.q for v in phase)))
    phase_vectors = [sp.Matrix([int(M*v) % M for v in phase[32*i:32*(i+1)]]) for i in range(6)]
    def multiply(g, h):
        S, t = g; U, u = h
        f = f_coeff(C, S)
        correction = sp.Matrix([f_eval(f, U[:, i]) for i in range(32)])
        return S*U, (u+U.T*t+(M//2)*correction).applyfunc(lambda x: int(x) % M)
    I = sp.eye(32)
    identity = (I, sp.zeros(32, 1))
    generators = list(zip(signs, phase_vectors))
    for j, g in enumerate(generators):
        assert multiply(g, g) == identity
        assert all(multiply(g, h) == multiply(h, g) for h in generators[:j])
    elements = [identity]
    for g in generators:
        elements += [multiply(h, g) for h in list(elements)]
    records = []
    for word, (S, phase) in enumerate(elements):
        U = integer_kernel(S-I)
        f = f_coeff(C, S)
        vals = [int((phase.T*U[:, i])[0]+(M//2)*f_eval(f, U[:, i])) % M for i in range(U.cols)]
        assert all(v in (0, M//2) for v in vals)
        char = sp.Matrix([v//(M//2) for v in vals])
        value = sp.Integer(32-U.cols)+2*(char.T*(U.T*G*U).inv()*char)[0]
        assert value.q == 1 and value % 4 == 0
        records.append({"image_word": word, "phase_numerators": list(map(int, phase)),
                        "fixed_basis": matrix_json(U), "fixed_character": list(map(int, char)),
                        "type_numerator": int(value)})
    F = binary_kernel([mask((S-I)[i, :]) for S in signs for i in range(32)], 32)
    Rmat = 2*J*Q.inv()
    assert integral(Rmat)
    R = binary_basis(mask(Rmat[:, j]) for j in range(32))
    assert len(F) == 26 and len(R) == 6
    odd_planes = []
    for i in range(3, 7):
        Qi = local[i]; n = Qi.rows
        vals = [int((bits(w, n).T*Qi*bits(w, n))[0]/2) % 2 for w in range(1 << n)]
        gauss = sum((-1)**v for v in vals)//4
        assert gauss == -2**((n-2)//2)
        odd_planes.append({"character_block": i, "rank": n, "discriminant_length": 2,
                           "quotient_dimension": n-2, "quadratic_gauss_sum": gauss})
    result = {"scope": "one full positive lattice and elementary lift section for a dependent elementary-six rank-21 radical witness",
              "lattice": "A1^2 D6 D4^3 D12 with entangled graph glue", "c": 32, "d": 6, "b": 6,
              "target_r": 21, "target_k": 15, "count_point": [3, 4, 6, 1, 15],
              "character_ranks": ranks, "local_grams": [matrix_json(q) for q in local],
              "basis_in_character_coordinates": matrix_json(T), "gram": matrix_json(G),
              "character_sum_basis": matrix_json(J), "smith_invariants": invariants,
              "glue_basis": H, "discriminant_vectors_in_character_coordinates": [list(map(str, v)) for v in disc],
              "block_masks": masks, "image_checks": [7], "image_basis": B,
              "image_generators": [matrix_json(S) for S in signs], "radical_phase_assignment": phases_R,
              "radical_parity": p, "Z_dimension": 1, "fixed_glue_dimension": 0,
              "full_section_solver": solver, "phase_denominator": M,
              "generator_phase_numerators": [list(map(int, v)) for v in phase_vectors],
              "image_records": records, "fixed_residue_basis": F, "radical_basis": R,
              "alternating_gauss_checks": odd_planes, "no_scalar_negation": 127 not in binary_span(B),
              "section_exists": True, "full_rank21_completion_exists": False,
              "all_phase_rank_bound": 20, "all_phases_on_this_image_excluded": True,
              "completion_obstruction": "Z>=2 gives k<=14. For Z=<p>, the four individual alternating signs normalize to zero radical restrictions; k=15 would saturate the quotient and contradict their odd Arf invariant.",
              "KILL": False}
    (OUT/"elementary_d6_dependent_realization.json").write_text(json.dumps(result, indent=2)+"\n")
    print(json.dumps({"section_exists": True, "phase_denominator": M, "image_fibers": len(records), "all_phase_rank_bound": 20}), flush=True)


if __name__ == "__main__":
    main()
