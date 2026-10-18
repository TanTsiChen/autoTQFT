"""A full positive rank-32 realization of the two-tetrad boundary.

The lattice and an elementary lift section exist. Every candidate toral
kernel of dimension fifteen is excluded already by the exact polar form.
"""
from functools import reduce
from itertools import product
from pathlib import Path
import json
import sys

import sympy as sp
from sympy.matrices.normalforms import hermite_normal_form, smith_normal_form

from lattice_exact import (assert_even_unimodular, binary_basis, binary_kernel,
    binary_span, bits, cocycle, compose, f_coeff, f_eval, integral, mask,
    matrix_json, solve_binary, integer_kernel)
from round13_realize import dn

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/round14"


def main():
    assert Path(sys.prefix).name == "instrMCPdev"
    OUT.mkdir(exist_ok=True)
    ranks = [3]*7+[11]
    starts = [sum(ranks[:i]) for i in range(8)]
    Jroot = sp.diag(*(dn(n) for n in ranks))
    I8 = sp.eye(8)
    glue = [sp.Matrix([1, 1, 1, 1, 2, 0, 0, 0]), sp.Matrix([2, 0, 0, 0, 1, 1, 1, 1])]
    glue += [2*(I8[:, start]+I8[:, start+j]) for start in (0, 4) for j in range(1, 4)]
    words = {(0,)*8}
    for row in glue:
        words = {tuple((a+k*int(b)) % 4 for a, b in zip(v, row)) for v in words for k in range(4)}
    assert len(words) == 256
    def vector(word):
        return sp.Matrix([sp.Rational(word[i], 2) for i, n in enumerate(ranks) for _ in range(n)])
    T = hermite_normal_form(sp.Matrix.hstack(2*Jroot, *(2*vector(v) for v in glue)).applyfunc(int))/2
    G, J = T.T*T, T.inv()*Jroot
    assert_even_unimodular(G)
    assert integral(J) and abs(J.det()) == 256
    smith = smith_normal_form(J.applyfunc(int), domain=sp.ZZ)
    invariants = sorted(abs(int(smith[i, i])) for i in range(32))
    assert invariants == [1]*26+[2]*4+[4]*2
    image_words = [3, 5, 9, 48, 80, 255]
    signs = [T.inv()*sp.diag(*[-1 if word >> i & 1 else 1 for i, n in enumerate(ranks) for _ in range(n)])*T for word in image_words]
    assert signs[-1] == -sp.eye(32) and all(integral(S) and S.T*G*S == G for S in signs)
    labels = [sum(((word >> i) & 1) << j for j, word in enumerate(image_words)) for i in range(8)]
    assert len(set(labels)) == 8 and len(binary_basis(labels)) == 6
    C, I = cocycle(G), sp.eye(32)
    fs = [f_coeff(C, S) for S in signs[:5]]
    equations = []
    for j, S in enumerate(signs[:5]):
        for l in range(32):
            equations.append((mask((I+S)[:, l]) << (32*j), f_eval(fs[j], S[:, l])))
        for k in range(j):
            for l in range(32):
                row = (mask((signs[k]-I)[:, l]) << (32*j)) ^ (mask((I-S)[:, l]) << (32*k))
                equations.append((row, f_eval(fs[k], S[:, l]) ^ f_eval(fs[j], signs[k][:, l])))
    solution = solve_binary(equations, 160)
    generators = [(S, (solution >> (32*j)) & ((1 << 32)-1)) for j, S in enumerate(signs[:5])]+[(signs[-1], 0)]
    for j, g in enumerate(generators):
        assert compose(C, g, g) == (I, 0)
        assert all(compose(C, g, h) == compose(C, h, g) for h in generators[:j])
    F = binary_kernel([mask((S-I)[i, :]) for S in signs for i in range(32)], 32)
    V = sp.Matrix.hstack(*(bits(v, 32) for v in F))
    polar = [mask((V.T*G*V)[i, :]) for i in range(len(F))]
    polar_rank = len(binary_basis(polar))
    assert len(F) == 26 and polar_rank == 24
    U = binary_basis(mask((S-I)[:, j]) for S in signs for j in range(32))
    UV = sp.Matrix.hstack(*(bits(v, 32) for v in U))
    upolar = [mask((UV.T*G*UV)[i, :]) for i in range(len(U))]
    assert len(U) == 6 and len(binary_basis(upolar)) == 4
    assert all(not (bits(v, 32).T*G*bits(u, 32))[0] % 2 for v in F for u in U)
    elements = [(I, 0)]
    for g in generators:
        elements += [compose(C, h, g) for h in list(elements)]
    records = []
    for word, (S, phase) in enumerate(elements):
        fixed = integer_kernel(S-I)
        n = fixed.cols
        fc = f_coeff(C, S)
        char = sp.Matrix([f_eval(fc, fixed[:, j]) ^ ((phase & mask(fixed[:, j])).bit_count() % 2) for j in range(n)])
        value = sp.Integer(32-n)
        if n:
            value += 2*(char.T*(fixed.T*G*fixed).inv()*char)[0]
        assert value.q == 1 and value % 4 == 0
        records.append({"image_word": word, "phase_mask": phase, "fixed_basis": matrix_json(fixed),
                        "fixed_character": list(map(int, char)), "type_numerator": int(value)})
    minima = []
    new_roots = 0
    for word in sorted(words):
        norm = sum(sp.Rational(n, 4) if a % 2 else int(bool(a)) for a, n in zip(word, ranks))
        minima.append(str(norm))
        if norm == 2:
            assert all(a % 2 == 0 for a in word)
            new_roots += __import__("math").prod(2*n for a, n in zip(word, ranks) if a)
    root_count = sum(2*n*(n-1) for n in ranks)+new_roots
    assert root_count == 1024
    result = {"lattice": "D3^7 D11 with coupled two-tetrad order-four glue", "root_system": "D12 D20",
              "root_count": root_count, "character_ranks": ranks, "character_labels": labels,
              "c": 32, "d": 6, "g": 8, "b": 6, "target_k": 15, "target_r": 21,
              "basis_in_euclidean_coordinates": matrix_json(T), "gram": matrix_json(G),
              "character_sum_basis": matrix_json(J), "smith_invariants": invariants,
              "glue_generators": [list(map(int, v)) for v in glue], "glue_words": sorted(words),
              "glue_coset_minimum_norms": minima, "image_sign_words": image_words,
              "image_generators": [matrix_json(S) for S in signs], "generator_phases": [g[1] for g in generators],
              "section_equations": [[hex(row), rhs] for row, rhs in equations],
              "section_equation_rank": len(binary_basis(row for row, rhs in equations)),
              "section_exists": True, "image_records": records,
              "fixed_residue_basis": F, "fixed_polar_rows": polar, "fixed_polar_rank": polar_rank,
              "commutator_residue_basis": U, "commutator_polar_rows": upolar, "nu": 2,
              "toral_dimension_bound": len(F)-polar_rank//2, "all_phase_rank_bound": 20,
              "exclusion_reason": "every commuting toral kernel is isotropic in the 26-dimensional fixed space of polar rank 24, so k<=14",
              "all_phases_on_this_image_excluded": True, "KILL": False}
    (OUT / "non_elementary_d6_realization.json").write_text(json.dumps(result, indent=2)+"\n")
    print(json.dumps({"realization": result["lattice"], "section_exists": True,
                      "image_fibers": 64, "fixed_dimension": 26, "fixed_polar_rank": 24,
                      "all_phase_rank_bound": 20}), flush=True)


if __name__ == "__main__":
    main()
