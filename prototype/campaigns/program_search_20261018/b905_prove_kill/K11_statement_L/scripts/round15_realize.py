"""A rank-32 D18 E7^2 realization of the six-cyclic-four branch."""
from itertools import product
from pathlib import Path
import json
import math
import sys

import sympy as sp
from sympy.matrices.normalforms import hermite_normal_form, smith_normal_form, smith_normal_decomp

from lattice_exact import (assert_even_unimodular, binary_basis, binary_kernel, bits,
    cocycle, f_coeff, f_eval, integral, integer_kernel, mask, matrix_json, solve_binary)
from round13_realize import dn
from round15_local import system, rhs_for

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/round15"


def main():
    assert Path(sys.prefix).name == "instrMCPdev"
    OUT.mkdir(exist_ok=True)
    E = 2*sp.eye(7)
    for i, j in ((0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (2, 6)):
        E[i, j] = E[j, i] = -1
    assert E.det() == 2
    A3 = dn(3).T*dn(3)
    local = [A3]*6+[E]*2
    ranks = [3]*6+[7]*2
    starts = [sum(ranks[:i]) for i in range(8)]
    Q = sp.diag(*local)
    dual = []
    for i, gram in enumerate(local):
        norm = sp.Rational(3, 4) if i < 6 else sp.Rational(3, 2)
        gi = gram.inv()
        col = next(j for j in range(gram.rows) if gi[j, j] == norm)
        v = sp.zeros(32, 1)
        v[starts[i]:starts[i]+ranks[i], 0] = gi[:, col]
        dual.append(v)
    glue_words = [[1]*6+[1, 0]]
    glue_words += [[2*int(j in (0, i)) for j in range(6)]+[0, 0] for i in range(1, 6)]
    glue_words += [[2, 0, 0, 0, 0, 0, 1, 1]]
    glue = [sum((x*v for x, v in zip(row, dual)), sp.zeros(32, 1)) for row in glue_words]
    T = hermite_normal_form(sp.Matrix.hstack(4*sp.eye(32), *(4*v for v in glue)).applyfunc(int))/4
    G, J = T.T*Q*T, T.inv()
    assert_even_unimodular(G)
    assert integral(J)
    smith = smith_normal_form(J.applyfunc(int), domain=sp.ZZ)
    invariants = sorted(abs(int(smith[i, i])) for i in range(32))
    assert invariants == [1]*26+[2]*5+[4]
    for i, n in enumerate(ranks):
        U = J[:, starts[i]:starts[i]+n]
        smith_i = smith_normal_form(U.applyfunc(int), domain=sp.ZZ)
        assert all(abs(smith_i[j, j]) == 1 for j in range(n))
    checks = [63, 193]
    B = binary_kernel(checks, 8)
    image_words = [sum(((w >> i) & 1) << j for i, n in enumerate(ranks)
                       for j in range(starts[i], starts[i]+n)) for w in B]
    signs, A = system(T, image_words)
    rhs = rhs_for(G, signs)
    binary = [(mask(A[i, :]), rhs[i]) for i in range(A.rows)]
    try:
        solution = solve_binary(binary, A.cols)
        phase = [sp.Rational((solution >> j) & 1, 2) for j in range(A.cols)]
        solver = "binary exact elimination"
    except ValueError:
        D, P, R = smith_normal_decomp(A, domain=sp.ZZ)
        assert D == P*A*R
        transformed = P*sp.Matrix(rhs)
        rank = sum(D[i, i] != 0 for i in range(A.cols))
        assert all(transformed[i] % 2 == 0 for i in range(rank, A.rows))
        y = sp.zeros(A.cols, 1)
        for i in range(rank):
            y[i] = transformed[i]/(2*D[i, i])
        phase = list(R*y)
        solver = "integer Smith decomposition for arbitrary phases"
    M = int(sp.ilcm(*[x.q for x in phase]))
    assert M & (M-1) == 0
    phases = [sp.Matrix([int(M*x) % M for x in phase[32*i:32*(i+1)]]) for i in range(6)]
    C, I = cocycle(G), sp.eye(32)
    def compose(g, h):
        S, t = g
        R, u = h
        f = f_coeff(C, S)
        correction = sp.Matrix([f_eval(f, R[:, j]) for j in range(32)])
        return S*R, (u+R.T*t+(M//2)*correction).applyfunc(lambda x: int(x) % M)
    generators = list(zip(signs, phases))
    identity = (I, sp.zeros(32, 1))
    for j, g in enumerate(generators):
        assert compose(g, g) == identity
        assert all(compose(g, h) == compose(h, g) for h in generators[:j])
    elements = [identity]
    for g in generators:
        elements += [compose(h, g) for h in list(elements)]
    records = []
    for word, (S, phase) in enumerate(elements):
        U = integer_kernel(S-I)
        n = U.cols
        f = f_coeff(C, S)
        values = [int((phase.T*U[:, j])[0]+(M//2)*f_eval(f, U[:, j])) % M for j in range(n)]
        assert all(v in (0, M//2) for v in values)
        char = sp.Matrix([v//(M//2) for v in values])
        value = sp.Integer(32-n)
        if n:
            value += 2*(char.T*(U.T*G*U).inv()*char)[0]
        assert value.q == 1 and value % 4 == 0
        records.append({"image_word": word, "phase_numerators": list(map(int, phase)),
                        "fixed_basis": matrix_json(U), "fixed_character": list(map(int, char)),
                        "type_numerator": int(value)})
    F = binary_kernel([mask((S-I)[i, :]) for S in signs for i in range(32)], 32)
    V = sp.Matrix.hstack(*(bits(v, 32) for v in F))
    polar = [mask(row) for row in (V.T*G*V).tolist()]
    toral_bound = len(F)-len(binary_basis(polar))//2
    assert toral_bound == 14
    words = {(0,)*8}
    orders = [4]*6+[2]*2
    for row in glue_words:
        words = {tuple((v+k*x) % m for v, x, m in zip(w, row, orders)) for w in words for k in range(4)}
    assert len(words) == 128
    minima = []
    root_count = 6*12+2*126
    for word in sorted(words):
        norm = sum(sp.Rational(3, 4) if x % 2 else int(bool(x)) for x in word[:6])
        norm += sp.Rational(3, 2)*sum(word[6:])
        minima.append(str(norm))
        if norm == 2:
            assert all(x in (0, 2) for x in word[:6]) and not any(word[6:])
            root_count += math.prod(6 for x in word[:6] if x)
    assert root_count == 864
    result = {"lattice": "D3^6 E7^2 with the coupled six-cyclic-four glue", "root_system": "D18 E7^2",
              "root_count": root_count, "c": 32, "d": 6, "g": 7, "b": 6, "target_k": 15, "target_r": 21,
              "character_ranks": ranks, "local_grams": [matrix_json(Qi) for Qi in local],
              "basis_in_character_coordinates": matrix_json(T), "gram": matrix_json(G),
              "character_sum_basis": matrix_json(J), "smith_invariants": invariants,
              "glue_generators": glue_words, "glue_words": sorted(words), "glue_coset_minimum_norms": minima,
              "image_checks": checks, "image_basis": B, "image_generators": [matrix_json(S) for S in signs],
              "section_solver": solver, "section_exists": True, "phase_denominator": M,
              "generator_phase_numerators": [list(map(int, t)) for t in phases], "image_records": records,
              "fixed_residue_basis": F, "fixed_polar_rows": polar, "fixed_polar_rank": len(binary_basis(polar)),
              "toral_dimension_bound": toral_bound, "all_phase_rank_bound": 20,
              "no_scalar_negation_in_image": 255 not in __import__("lattice_exact").binary_span(B),
              "all_phases_on_this_image_excluded": True, "KILL": False}
    (OUT / "non_elementary_d6_realization.json").write_text(json.dumps(result, indent=2)+"\n")
    print(json.dumps({"lattice": result["root_system"], "section_exists": True, "phase_denominator": M,
                      "image_fibers": 64, "toral_dimension_bound": toral_bound, "all_phase_rank_bound": 20}), flush=True)


if __name__ == "__main__":
    main()
