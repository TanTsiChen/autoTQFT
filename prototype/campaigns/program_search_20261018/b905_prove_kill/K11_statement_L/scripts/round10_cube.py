"""An exact D4^8 realization outside E8^4 and its complete lift obstruction."""
from pathlib import Path
import json
import sys

import sympy as sp
from sympy.matrices.normalforms import hermite_normal_form, smith_normal_form

from lattice_exact import (assert_even_unimodular, binary_basis, binary_kernel,
    binary_span, bits, cocycle, compose, f_coeff, f_eval, integral, mask,
    matrix_json, solve_binary)

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/round10"


def main():
    assert Path(sys.prefix).name == "instrMCPdev"
    OUT.mkdir(exist_ok=True)
    old = json.loads((ROOT / "results/round9/templates.json").read_text())
    block = old["templates"]["2"]["blocks"][0]
    disc = block["disc_representatives_in_roots"]
    local_code = block["local_code"]
    assert len(local_code) == 1
    adjacency = [sum(1 << (i ^ (1 << j)) for j in range(3)) for i in range(8)]
    H = [sum((2 if j == i else (adjacency[i] >> j) & 1) << (2*j) for j in range(8))
         for i in range(8)]
    def support(x):
        return sum(bool(x >> (2*i) & 3) for i in range(8))
    glue_words = binary_span(H)
    minimum = min(support(x) for x in glue_words if x)
    assert minimum == 4 and all(support(x) % 2 == 0 for x in glue_words)
    def root_word(h):
        result = 0
        for i in range(8):
            x = h >> (2*i) & 3
            w = (disc[0] if x & 1 else 0) ^ (disc[1] if x & 2 else 0)
            result |= w << (4*i)
        return result
    code = binary_basis([local_code[0] << (4*i) for i in range(8)] + [root_word(x) for x in H])
    assert len(code) == 16
    assert all(v.bit_count() % 4 == 0 for v in code)
    assert all((v & w).bit_count() % 2 == 0 for v in code for w in code)
    T = hermite_normal_form(sp.Matrix.hstack(2*sp.eye(32), *(bits(v, 32) for v in code)))/2
    G = 2*T.T*T
    assert_even_unimodular(G)
    D = hermite_normal_form(sp.Matrix.hstack(2*sp.eye(4), bits(local_code[0], 4)))/2
    Jroot = sp.diag(*([D]*8))
    J = T.inv()*Jroot
    assert integral(J) and abs(J.det()) == 256
    smith = smith_normal_form(J.applyfunc(int), domain=sp.ZZ)
    assert sorted(abs(int(smith[i, i])) for i in range(32)) == [1]*24+[2]*8
    C = cocycle(G)
    signs = [T.inv()*sp.diag(*[-1 if i//4 == j else 1 for i in range(32)])*T for j in range(8)]
    fs = [f_coeff(C, s) for s in signs]
    equations = []
    for j in range(7):
        s = signs[j]
        for l in range(32):
            equations.append((mask((sp.eye(32)+s)[:, l]) << (32*j), f_eval(fs[j], s[:, l])))
        for k in range(j):
            for l in range(32):
                row = (mask((signs[k]-sp.eye(32))[:, l]) << (32*j)) ^ (
                    mask((sp.eye(32)-s)[:, l]) << (32*k))
                rhs = f_eval(fs[k], s[:, l]) ^ f_eval(fs[j], signs[k][:, l])
                equations.append((row, rhs))
    F = binary_kernel([mask((s-sp.eye(32))[i, :]) for s in signs for i in range(32)], 32)
    assert len(F) == 24
    affine_dim = 224-len(binary_basis(a for a, _ in equations))
    assert affine_dim == 7*len(F), (affine_dim, len(F))
    phase_equations = list(equations)
    for j in range(7):
        for l in range(32):
            phase_equations.append((mask(J[:, l]) << (32*j), f_eval(fs[j], J[:, l])))
    solution = solve_binary(phase_equations, 224)
    generators = [(signs[j], (solution >> (32*j)) & ((1 << 32)-1)) for j in range(7)]
    last = (-sp.eye(32), 0)
    for g in generators:
        last = compose(C, last, g)
    assert last[0] == signs[7]
    generators.append(last)
    for j, g in enumerate(generators):
        assert compose(C, g, g) == (sp.eye(32), 0)
        assert all(f_eval(fs[j], J[:, l]) ^ ((g[1] & mask(J[:, l])).bit_count() % 2) == 0
                   for l in range(32))
        for h in generators[:j]:
            assert compose(C, g, h) == compose(C, h, g)
    # Two anisotropic quotient vectors per D4; eight radical vectors.
    DG = 2*D.T*D
    local_pair = next((i, j) for i in range(4) for j in range(i+1, 4)
                     if DG[i, i] % 4 == 2 and DG[j, j] % 4 == 2 and DG[i, j] % 2)
    W = [mask(J[:, 4*i+j]) for i in range(8) for j in local_pair]
    Rmatrix = T.inv()*2*Jroot*(sp.diag(*([DG]*8))).inv()
    assert integral(Rmatrix)
    R = binary_basis(mask(Rmatrix[:, j]) for j in range(32))
    assert len(R) == 8
    V = sp.Matrix.hstack(*(bits(v, 32) for v in [*W, *R]))
    assert len(binary_basis([*W, *R])) == 24
    assert len(binary_basis([*W, *R, *F])) == 24
    records = []
    elements = [(sp.eye(32), 0)]
    for g in generators:
        elements += [compose(C, h, g) for h in list(elements)]
    for word, (s, phase) in enumerate(elements):
        fixed_positions = [i for i in range(32) if not (word >> (i//4) & 1)]
        support_mask = sum(1 << i for i in fixed_positions)
        shortened = binary_basis(v for v in binary_span(code) if not v & ~support_mask)
        n = len(fixed_positions)
        if n:
            local_words = [sum(((v >> i) & 1) << j for j, i in enumerate(fixed_positions)) for v in shortened]
            fixed_root = hermite_normal_form(sp.Matrix.hstack(2*sp.eye(n), *(bits(v, n) for v in local_words)))/2
            embedding = sp.zeros(32, n)
            for j, i in enumerate(fixed_positions):
                embedding[i, :] = fixed_root[j, :]
            U = T.inv()*embedding
        else:
            U = sp.zeros(32, 0)
        assert integral(U)
        fc = f_coeff(C, s)
        chars = sp.Matrix([f_eval(fc, U[:, j]) ^ ((phase & mask(U[:, j])).bit_count() % 2)
                           for j in range(n)])
        value = sp.Integer(32-n)
        w = sp.zeros(32, 1)
        if n:
            coeff = (U.T*G*U).inv()*chars
            value += 2*(chars.T*coeff)[0]
            w = U*coeff
        assert value.q == 1 and value % 4 == 0
        assert int(value/4) % 2 == word.bit_count() % 2
        projected = (sp.eye(32)+s)*V/2
        assert integral(projected)
        gram = projected.T*G*projected
        linear = [(w.T*G*projected[:, j])[0]+gram[j, j]/2 for j in range(24)]
        assert all(x.q == 1 for x in linear)
        linear = [int(x) % 2 for x in linear]
        polar = [mask(gram[j, :]) for j in range(24)]
        expected_linear = [int(not (word >> (j//2) & 1)) if j < 16 else 0 for j in range(24)]
        expected_polar = [(1 << (j ^ 1)) if j < 16 and not (word >> (j//2) & 1) else 0
                          for j in range(24)]
        assert linear == expected_linear and polar == expected_polar
        records.append({"image_word": word, "phase_mask": phase, "fixed_basis": matrix_json(U),
            "fixed_character": list(map(int, chars)), "type_numerator": int(value),
            "toral_linear": linear, "toral_polar": polar})
        if word % 64 == 0:
            print(json.dumps({"cube_image": word, "fixed_rank": n}), flush=True)
    result = {"lattice": "D4^8 with cube-graph discriminant glue", "d": 8, "b": 8,
        "root_system": "D4^8", "root_count": 192,
        "adjacency": adjacency, "glue_basis": H, "glue_minimum_block_support": minimum,
        "root_code_basis": list(code), "basis_in_roots": matrix_json(T), "gram": matrix_json(G),
        "character_sum_basis": matrix_json(J), "local_D4_basis_in_roots": matrix_json(D),
        "image_generators": [matrix_json(s) for s in signs],
        "generator_phases": [g[1] for g in generators], "section_assignment": hex(solution),
        "section_equation_count": len(equations), "section_equation_rank": 224-affine_dim,
        "section_affine_dimension": affine_dim, "maximal_elementary_groups": 1,
        "fixed_residue_basis": F, "quotient_toral_basis": W, "radical_toral_basis": list(R),
        "maximal_group_dimension": 32, "image_records": records,
        "anomaly_model": "sum_i [epsilon_i + (1+epsilon_i)*(x_i+y_i+x_i*y_i)]",
        "hamming_code_length": 64,
        "code_map": "Each (epsilon_i,x_i,y_i) maps to (15,51,85) in H8; the eight radical bits map to the eight all-one words.",
        "rank_bound": 20, "target_rank": 21, "target_toral_rank": 13,
        "all_phases_for_this_image_excluded": True, "all_images_on_this_lattice_excluded": False,
        "KILL": False}
    (OUT / "cube_d4.json").write_text(json.dumps(result, indent=2)+"\n")
    print(json.dumps({"cube_status": "exact realization; all phases on full block-sign image excluded",
                      "rank_bound": 20, "images_checked": len(records)}), flush=True)


if __name__ == "__main__":
    main()
