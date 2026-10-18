"""Two-block-glue D4^5 D12 realization; the phase gap excludes all sections."""
from pathlib import Path
import json
import sys

import sympy as sp
from sympy.matrices.normalforms import hermite_normal_form, smith_normal_form

from lattice_exact import (assert_even_unimodular, binary_basis, binary_kernel,
    binary_span, bits, cocycle, compose, f_coeff, f_eval, integral, mask,
    matrix_json, solve_binary)

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/round17"


def dn(n):
    D = sp.zeros(n)
    for i in range(n-1):
        D[i, i], D[i+1, i] = 1, -1
    D[n-2, n-1] = D[n-1, n-1] = 1
    return D


def main():
    assert Path(sys.prefix).name == "instrMCPdev"
    OUT.mkdir(exist_ok=True)
    ranks = [4]*5+[12]
    starts = [sum(ranks[:i]) for i in range(6)]
    edge_list = [(i, 5) for i in range(5)]
    adjacency = [sum(1 << (v if u == i else u) for u, v in edge_list if i in (u, v)) for i in range(6)]
    H = [sum(((adjacency[i] >> j & 1) | (2 if i == j else 0)) << (2*j) for j in range(6)) for i in range(6)]
    words = binary_span(H)
    def q(h):
        return sum(((h >> (2*i) & 1)*(h >> (2*i+1) & 1))
                   + ((h >> (2*i) & 1)+(h >> (2*i+1) & 1)) for i in range(6)) % 2
    assert len(set(words)) == 64 and all(q(h) == 0 for h in words)
    assert min(sum(bool(h >> (2*i) & 3) for i in range(6)) for h in words if h) >= 2
    coset_minima = [sum(0 if not (h >> (2*i) & 3) else
                       1 if i < 5 or (h >> (2*i) & 3) == 3 else 3 for i in range(6)) for h in words]
    assert min(v for v in coset_minima if v) == 2
    root_count = sum(2*n*(n-1) for n in ranks)
    for h in words:
        if h and coset_minima[words.index(h)] == 2:
            root_count += __import__("math").prod(1 if not (h >> (2*i) & 3) else 8 if i < 5 else 24 for i in range(6))
    assert root_count == 1024
    D = [dn(n) for n in ranks]
    Jroot = sp.diag(*D)
    local_grams = [x.T*x for x in D]
    disc = []
    for n in ranks:
        s = sp.ones(n, 1)/2
        c = sp.Matrix([-1]+[1]*(n-1))/2
        disc.append((s, c))
    def glue_vector(h):
        result = sp.zeros(32, 1)
        for i, (a, b) in enumerate(disc):
            result[starts[i]:starts[i]+ranks[i], 0] = (h >> (2*i) & 1)*a+(h >> (2*i+1) & 1)*b
        return result
    spanning = sp.Matrix.hstack(2*Jroot, *(2*glue_vector(h) for h in H))
    assert integral(spanning)
    T = hermite_normal_form(spanning.applyfunc(int))/2
    G, J = T.T*T, T.inv()*Jroot
    assert_even_unimodular(G)
    assert integral(J) and abs(J.det()) == 64
    smith = smith_normal_form(J.applyfunc(int), domain=sp.ZZ)
    assert sorted(abs(int(smith[i, i])) for i in range(32)) == [1]*26+[2]*6
    C = cocycle(G)
    signs = [T.inv()*sp.diag(*[-1 if starts[j] <= i < starts[j]+ranks[j] else 1 for i in range(32)])*T for j in range(6)]
    fs = [f_coeff(C, S) for S in signs]
    equations = []
    for j, S in enumerate(signs[:5]):
        for l in range(32):
            equations.append((mask((sp.eye(32)+S)[:, l]) << (32*j), f_eval(fs[j], S[:, l])))
        for k in range(j):
            for l in range(32):
                row = (mask((signs[k]-sp.eye(32))[:, l]) << (32*j)) ^ (mask((sp.eye(32)-S)[:, l]) << (32*k))
                equations.append((row, f_eval(fs[k], S[:, l]) ^ f_eval(fs[j], signs[k][:, l])))
    F = binary_kernel([mask((S-sp.eye(32))[i, :]) for S in signs for i in range(32)], 32)
    equation_rank = len(binary_basis(row for row, _ in equations))
    assert len(F) == 26 and 160-equation_rank >= 5*len(F)
    normalized = list(equations)
    for j in range(5):
        for l in range(32):
            normalized.append((mask(J[:, l]) << (32*j), f_eval(fs[j], J[:, l])))
    assert 160-len(binary_basis(row for row, _ in normalized)) == 30
    solution = solve_binary(normalized, 160)
    generators = [(signs[j], (solution >> (32*j)) & ((1 << 32)-1)) for j in range(5)]
    last = (-sp.eye(32), 0)
    for g in generators:
        last = compose(C, last, g)
    generators.append(last)
    assert last[0] == signs[5]
    for j, g in enumerate(generators):
        assert compose(C, g, g) == (sp.eye(32), 0)
        assert all(compose(C, g, h) == compose(C, h, g) for h in generators[:j])
        assert all(f_eval(fs[j], J[:, l]) ^ ((g[1] & mask(J[:, l])).bit_count() % 2) == 0 for l in range(32))
    W, local_W, quotient_norms = [], [], []
    for i, A in enumerate(local_grams):
        n = A.rows
        local = []
        vectors = [bits(v, n) for v in range(1 << n)]
        norm = [int((v.T*A*v)[0]/2) % 2 for v in vectors]
        while len(local) < n-2:
            desired_norm = int(len(local) == 0)
            candidates = [v for v in range(1, 1 << n) if norm[v] == desired_norm
                and all((vectors[v].T*A*vectors[w])[0] % 2 == 0 for w in local)]
            pair = next((v, w) for v in candidates for w in candidates
                        if (vectors[v].T*A*vectors[w])[0] % 2)
            local += list(pair)
            quotient_norms += [desired_norm]*2
        local_W.append(local)
        W += [mask(J[:, starts[i]:starts[i]+n]*bits(v, n)) for v in local]
    Rmatrix = T.inv()*2*Jroot*sp.diag(*local_grams).inv()
    assert integral(Rmatrix)
    R = binary_basis(mask(Rmatrix[:, j]) for j in range(32))
    assert len(R) == 6 and len(W) == 20
    assert len(binary_basis([*W, *R])) == 26
    assert len(binary_basis([*W, *R, *F])) == 26
    V = sp.Matrix.hstack(*(bits(v, 32) for v in [*W, *R]))
    elements = [(sp.eye(32), 0)]
    for g in generators:
        elements += [compose(C, h, g) for h in list(elements)]
    records = []
    quotient_blocks = [i for i, n in enumerate(ranks) for _ in range(n-2)]
    for word, (S, phase) in enumerate(elements):
        fixed_blocks = [i for i in range(6) if not word >> i & 1]
        positions = [j for i in fixed_blocks for j in range(starts[i], starts[i]+ranks[i])]
        shortened = [h for h in words if all(not (h >> (2*i) & 3) for i in range(6) if word >> i & 1)]
        n = len(positions)
        if n:
            base = sp.diag(*(D[i] for i in fixed_blocks))
            spanning = sp.Matrix.hstack(2*base,
                *(2*glue_vector(h)[positions, :] for h in binary_basis(shortened)))
            assert integral(spanning)
            fixed_root = hermite_normal_form(spanning.applyfunc(int))/2
            embedding = sp.zeros(32, n)
            for j, pos in enumerate(positions):
                embedding[pos, :] = fixed_root[j, :]
            U = T.inv()*embedding
        else:
            U = sp.zeros(32, 0)
        assert integral(U) and S*U == U
        fc = f_coeff(C, S)
        chars = sp.Matrix([f_eval(fc, U[:, j]) ^ ((phase & mask(U[:, j])).bit_count() % 2) for j in range(n)])
        value, w = sp.Integer(32-n), sp.zeros(32, 1)
        if n:
            coefficients = (U.T*G*U).inv()*chars
            value += 2*(chars.T*coefficients)[0]
            w = U*coefficients
        assert value.q == 1 and value % 4 == 0
        assert int(value/4) % 2 == word.bit_count() % 2
        projected = (sp.eye(32)+S)*V/2
        assert integral(projected)
        P = projected.T*G*projected
        linear = [(w.T*G*projected[:, j])[0]+P[j, j]/2 for j in range(26)]
        assert all(v.q == 1 for v in linear)
        linear = [int(v) % 2 for v in linear]
        polar = [mask(P[j, :]) for j in range(26)]
        expected_linear = [int(quotient_norms[j] and not word >> quotient_blocks[j] & 1) if j < 20 else 0 for j in range(26)]
        expected_polar = [1 << (j ^ 1) if j < 20 and not word >> quotient_blocks[j] & 1 else 0 for j in range(26)]
        assert linear == expected_linear and polar == expected_polar
        records.append({"image_word": word, "phase_mask": phase, "fixed_basis": matrix_json(U),
            "fixed_character": list(map(int, chars)), "type_numerator": int(value),
            "toral_linear": linear, "toral_polar": polar})
        if word % 16 == 0:
            print(json.dumps({"mixed_image": word, "fixed_rank": n}), flush=True)
    result = {"lattice": "D4^5 orthogonal D12 with star graph glue and two-block glue words",
        "character_lattices": ["D4"]*5+["D12"], "character_ranks": ranks,
        "root_system": "D20 D12", "root_count": root_count, "glue_coset_minimum_norms": coset_minima,
        "c": 32, "d": 6, "b": 6, "target_r": 21, "target_k": 15,
        "count_point": [0, 6, 6, 0, 15], "radical_parity": 0, "radical_phase_assignment": 0,
        "H_B_dimension": 0, "Z_dimension": 0, "radical_count_target_feasible": True,
        "adjacency": adjacency, "glue_basis": H,
        "basis_in_euclidean_coordinates": matrix_json(T), "gram": matrix_json(G),
        "character_sum_basis": matrix_json(J), "local_quotient_coordinates": local_W,
        "image_generators": [matrix_json(S) for S in signs], "generator_phases": [g[1] for g in generators],
        "section_equation_count": len(equations), "section_equation_rank": equation_rank,
        "unrestricted_section_affine_dimension": 160-equation_rank, "zero_Z_maximal_elementary_groups": 1,
        "fixed_residue_basis": F, "quotient_toral_basis": W, "radical_toral_basis": R,
        "maximal_group_dimension": 32, "image_records": records,
        "quotient_norms": quotient_norms,
        "anomaly_model": "sum_{i<6} [e_i+(1+e_i)(x_i+y_i+x_i*y_i)] + (1+e5)sum_{j=1}^4 u_j*v_j; six radical bits do not occur",
        "rank_bound_proof": "Z nonzero implies dim Z>=2 and r<=20. For Z=0, normalize the section to be trivial on J; impose e5=0 (cost 1), absorb H8 (cost 4), use six H8 code blocks and Liu bound 15; total 20",
        "rank_bound": 20, "all_phases_on_this_image_excluded": True,
        "all_elementary_d6_excluded": False, "KILL": False}
    (OUT / "elementary_d6_two_block_realization.json").write_text(json.dumps(result, indent=2)+"\n")
    print(json.dumps({"elementary_d6": "exact realization; every phase completion has rank at most 20",
                      "images_checked": 64, "zero_Z_maximal_group_dimension": 32}), flush=True)


if __name__ == "__main__":
    main()
