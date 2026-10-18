"""Try to complete the new mixed elementary-six count witness on D6 D10 D4^4."""
from pathlib import Path
import json
import sys

import sympy as sp
from sympy.matrices.normalforms import hermite_normal_form, smith_normal_form

from lattice_exact import (assert_even_unimodular, binary_basis, binary_kernel,
    binary_span, bits, cocycle, compose, f_coeff, f_eval, integral, integer_kernel,
    mask, matrix_json, solve_binary)
from round9_phase import phase_equations, phase_span, xor_contradiction
from round16_realize import dn

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/round17"


def complete(result, T, G, J, ranks, signs, solution, unrestricted):
    """Full section and an exact codimension-two anomaly model, with rank bound."""
    I, C = sp.eye(32), cocycle(G)
    generators = [(signs[j], (solution >> (32*j)) & ((1 << 32)-1)) for j in range(5)]
    last = (-I, 0)
    for g in generators:
        last = compose(C, last, g)
    generators.append(last)
    assert last[0] == signs[5]
    F = binary_kernel([mask((S-I)[i, :]) for S in signs for i in range(32)], 32)
    assert len(F) == 26
    # Additional unrestricted sections may have larger radical phase span.
    # At rank 21, k>=15 forces Z=<p>; the normalized class below is unique.
    assert result["full_section_kernel_dimension"] == 5*len(F) == 130
    root_gram = J.T*G*J
    Rmatrix = 2*J*root_gram.inv()
    assert integral(Rmatrix)
    R = binary_basis(mask(Rmatrix[:, j]) for j in range(32))
    assert len(R) == 6
    def q(w):
        v = bits(w, 32)
        return int((v.T*G*v)[0]/2) % 2
    odd = next(w for w in R if q(w))
    zero_R = binary_basis(w ^ (odd if q(w) else 0) for w in R)
    assert len(zero_R) == 5
    # Normalize each of the four retained alternating signs to be trivial on J.
    Fphase = [mask(G*bits(w, 32)) for w in F]
    for j in range(2, 6):
        S, phase = generators[j]
        ff = f_coeff(C, S)
        eq = []
        for col in range(32):
            v = mask(J[:, col])
            row = sum(((v & ph).bit_count() % 2) << i for i, ph in enumerate(Fphase))
            eq.append((row, ((phase & v).bit_count() % 2) ^ f_eval(ff, J[:, col])))
        x = solve_binary(eq, 26)
        for i, ph in enumerate(Fphase):
            if x >> i & 1:
                phase ^= ph
        U = integer_kernel(S-I)
        char = sp.Matrix([((phase & mask(U[:, l])).bit_count() % 2) ^ f_eval(ff, U[:, l]) for l in range(U.cols)])
        val = 32-U.cols+2*(char.T*(U.T*G*U).inv()*char)[0]
        assert val.q == 1 and val % 4 == 0
        if int(val/4) % 2 != 1:
            phase ^= mask(G*bits(odd, 32))
        generators[j] = (S, phase)
    for j, g in enumerate(generators):
        assert compose(C, g, g) == (I, 0)
        assert all(compose(C, g, h) == compose(C, h, g) for h in generators[:j])
    W, local_coordinates = [], []
    starts = [sum(ranks[:i]) for i in range(6)]
    for i, n in enumerate(ranks):
        A = root_gram[starts[i]:starts[i]+n, starts[i]:starts[i]+n]
        rows = [mask(A[j, :]) for j in range(n)]
        def beta(v, w):
            return sum(((v >> j) & 1)*((rows[j] & w).bit_count() % 2) for j in range(n)) % 2
        chosen = []
        while len(chosen) < n-2:
            v = next(v for v in range(1, 1 << n) if all(beta(v, u) == 0 for u in chosen)
                     and any(beta(v, w) for w in range(1 << n)))
            w = next(w for w in range(1, 1 << n) if beta(v, w)
                     and all(beta(w, u) == 0 for u in chosen))
            chosen += [v, w]
        local_coordinates.append(chosen)
        for v in chosen:
            word = mask(J[:, starts[i]:starts[i]+n]*bits(v, n))
            if i < 2 and q(word):
                word ^= odd
            assert q(word) == int(i >= 2)
            W.append(word)
    toral = [*W, odd, *zero_R]
    assert len(W) == 20 and len(binary_basis(toral)) == len(F) == 26
    V = sp.Matrix.hstack(*(bits(w, 32) for w in toral))
    records = []
    for word in range(16):
        S, phase = I, 0
        for j in range(4):
            if word >> j & 1:
                S, phase = compose(C, (S, phase), generators[j+2])
        U = integer_kernel(S-I)
        ff = f_coeff(C, S)
        char = sp.Matrix([((phase & mask(U[:, l])).bit_count() % 2) ^ f_eval(ff, U[:, l]) for l in range(U.cols)])
        inverse = (U.T*G*U).inv()
        value = 32-U.cols+2*(char.T*inverse*char)[0]
        assert value.q == 1 and int(value) % 8 == 4*(word.bit_count() % 2)
        shift2 = U*inverse*char
        projected = (I+S)*V/2
        assert integral(projected)
        polar = projected.T*G*projected
        linear = [int((shift2.T*G*projected[:, j])[0]+polar[j, j]/2) % 2 for j in range(26)]
        expected_l = [0]*12+[int(not word >> (j//2) & 1) for j in range(8)]+[1]+[0]*5
        expected_p = [1 << (j ^ 1) if j < 12 or j < 20 and not word >> ((j-12)//2) & 1 else 0 for j in range(26)]
        assert linear == expected_l and [mask(polar[j, :]) for j in range(26)] == expected_p
        records.append({"image_word": word, "phase_mask": phase, "fixed_basis": matrix_json(U),
                        "fixed_character": list(map(int, char)), "type_numerator": int(value),
                        "toral_linear": linear, "toral_polar": expected_p})
    result.update(status="REALIZED_ALL_PHASES_HAVE_RANK_AT_MOST_20",
                  generator_phases=[p for S, p in generators], fixed_residue_basis=F,
                  toral_basis=toral, local_quotient_coordinates=local_coordinates,
                  restricted_image_records=records, original_equation_count=len(unrestricted),
                  original_equation_rank=len(binary_basis(row for row, _ in unrestricted)),
                  maximal_elementary_groups_at_Z1=1,
                  restricted_anomaly="sum_{i=0}^3 [e_i+(1+e_i)(x_i+y_i+x_i*y_i)] + sum_{j=0}^5 u_j*v_j + z; five radical bits absent",
                  rank_bound=20, all_phases_on_this_image_excluded=True,
                  rank_bound_proof="dim Z>=2 gives r<=20. For Z=<p>, the normalized radical class is unique: set the two nonalternating signs to zero (cost 2); set z=0 (cost 1); remove one unused zero radical (cost 1); absorb six hyperbolic planes (cost 6); four H8 code blocks give Liu bound 10; total 20")


def main():
    assert Path(sys.prefix).name == "instrMCPdev"
    OUT.mkdir(exist_ok=True)
    ranks = [6, 10, 4, 4, 4, 4]
    starts = [sum(ranks[:i]) for i in range(6)]
    p, a0, b0 = 15, 3, 5
    aa = [a0]+[1 << (2*i) for i in range(2, 6)]
    bb = [b0]+[2 << (2*i) for i in range(2, 6)]
    edges = [(0, j) for j in range(1, 5)]+[(1, 2), (2, 3), (3, 1)]
    adjacency = [sum(1 << (v if u == i else u) for u, v in edges if i in (u, v)) for i in range(5)]
    H = binary_basis([p]+[bb[i] ^ __import__("functools").reduce(int.__xor__,
          (aa[j] for j in range(5) if adjacency[i] >> j & 1), 0) for i in range(5)])
    words = binary_span(H)
    D = [dn(n) for n in ranks]
    Jroot = sp.diag(*D)
    def vector(word):
        result = sp.zeros(32, 1)
        for i, n in enumerate(ranks):
            s, c = sp.ones(n, 1)/2, sp.Matrix([-1]+[1]*(n-1))/2
            result[starts[i]:starts[i]+n, 0] = (word >> (2*i) & 1)*s+(word >> (2*i+1) & 1)*c
        return result
    assert len(words) == 64
    assert all((vector(w).T*vector(w))[0] % 2 == 0 for w in words)
    assert all(sum(bool(w >> (2*i) & 3) for i in range(6)) != 1 for w in words)
    spanning = sp.Matrix.hstack(2*Jroot, *(2*vector(w) for w in H))
    assert integral(spanning)
    T = hermite_normal_form(spanning.applyfunc(int))/2
    G, J = T.T*T, T.inv()*Jroot
    assert_even_unimodular(G)
    assert integral(J) and abs(J.det()) == 64
    smith = smith_normal_form(J.applyfunc(int), domain=sp.ZZ)
    assert sorted(abs(int(smith[i, i])) for i in range(32)) == [1]*26+[2]*6
    masks = [3 << (2*i) for i in range(6)]
    phases = [p, p, 0, 0, 0, 0]
    eq = phase_equations([1 << i for i in range(6)], binary_kernel(H, 12), masks, p, 12)
    assignment = sum(t << (12*i) for i, t in enumerate(phases))
    assert all((row & assignment).bit_count() % 2 == rhs for row, rhs in eq)
    assert phase_span([1 << i for i in range(6)], phases, masks, p) == (p,)
    normalized_radical = phase_equations([1 << i for i in range(6)], [p], masks, p, 12)
    normalized_radical += [(sum(1 << (12*i+j) for i in range(6)), 0) for j in range(12)]
    assert len(binary_basis(row for row, _ in normalized_radical)) == 72
    assert all((row & assignment).bit_count() % 2 == rhs for row, rhs in normalized_radical)
    C = cocycle(G)
    signs = [T.inv()*sp.diag(*[-1 if starts[j] <= i < starts[j]+ranks[j] else 1 for i in range(32)])*T for j in range(6)]
    fs = [f_coeff(C, S) for S in signs]
    full = []
    for j, S in enumerate(signs[:5]):
        for l in range(32):
            full.append((mask((sp.eye(32)+S)[:, l]) << (32*j), f_eval(fs[j], S[:, l])))
        for k in range(j):
            for l in range(32):
                row = (mask((signs[k]-sp.eye(32))[:, l]) << (32*j)) ^ (mask((sp.eye(32)-S)[:, l]) << (32*k))
                full.append((row, f_eval(fs[k], S[:, l]) ^ f_eval(fs[j], signs[k][:, l])))
    unrestricted = list(full)
    # Two dual spinors generate each discriminant; their doubles lie in J.
    for j in range(5):
        for i in range(6):
            for bit in range(2):
                v = 2*T.inv()*vector(1 << (2*i+bit))
                assert integral(v)
                full.append((mask(v) << (32*j), ((phases[j] >> (2*i+bit)) & 1) ^ f_eval(fs[j], v)))
    result = {"scope": "one positive lattice and one prescribed radical phase class at the next mixed elementary-six count point",
              "character_ranks": ranks, "character_lattices": ["D6", "D10"]+["D4"]*4,
              "c": 32, "d": 6, "b": 6, "target_r": 21, "target_k": 15,
              "count_point": [2, 4, 6, 1, 15], "glue_basis": H,
              "gram": matrix_json(G), "basis_in_euclidean_coordinates": matrix_json(T),
              "character_sum_basis": matrix_json(J), "radical_phase_assignment": phases,
              "radical_parity": p, "Z_dimension": 1,
              "image_generators": [matrix_json(S) for S in signs],
              "equations": [[hex(row), rhs] for row, rhs in full],
              "all_elementary_d6_excluded": False, "KILL": False}
    try:
        solution = solve_binary(full, 160)
    except ValueError:
        result.update(status="FULL_PHASE_CONTRADICTION_FOR_PRESCRIBED_RADICAL_CLASS",
                      xor_contradiction=xor_contradiction(full))
    else:
        result.update(status="FULL_SECTION_FEASIBLE_TORAL_COMPLETION_REQUIRED",
                      full_section_assignment=hex(solution),
                      full_section_kernel_dimension=160-len(binary_basis(row for row, _ in full)))
        complete(result, T, G, J, ranks, signs, solution, unrestricted)
    (OUT/"elementary_d6_mixed_realization.json").write_text(json.dumps(result, indent=2)+"\n")
    print(json.dumps({"mixed_realization": result["status"], "count_point": result["count_point"]}), flush=True)


if __name__ == "__main__":
    main()
