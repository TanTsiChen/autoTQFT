"""Exact round-3 audit of a norm-four E8 frame with large generator glue.

Exhaust the 2,048 sign-lift classes modulo two-torsion torus conjugation
for the ONE image RM(1,3) acting on Euclidean coordinates of D8+.
Normalize the lift of -1 to phase zero. This permits arbitrary original
phases, because commuting with canonical -1 forces sign phases.
Check every singular toral subspace and save a full sharp action certificate.
This is not an unrestricted lattice or E8 subgroup search.
"""
from collections import Counter
from pathlib import Path
import hashlib
import json
import sys

import sympy as sp

from e8_exhaustive import singular_subspaces
from glue_neighbors import character_glue, section_equations, two_neighbor
from lattice_exact import (assert_even_unimodular, binary_basis, binary_kernel,
    binary_span, bits, cocycle, compose, dplus_basis, f_coeff, f_eval, integral,
    integer_kernel, mask, matrix_json, preimage_basis, solve_binary)

ROOT = Path(__file__).resolve().parents[1]


def packed(xs):
    return sum(int(bool(x)) << i for i, x in enumerate(xs))


def audit():
    assert Path(sys.prefix).name == "instrMCPdev"
    basis = dplus_basis(8)
    G = basis.T * basis
    assert_even_unimodular(G)
    C = cocycle(G)
    signs = [170, 204, 240]
    generators = [basis.inv() * sp.diag(*[(-1)**(w >> i & 1) for i in range(8)])
                  * basis for w in signs]
    images = [sp.eye(8)]
    for S in generators + [-sp.eye(8)]:
        assert integral(S) and S.T * G * S == G
        images += [T * S for T in list(images)]
    assert len({tuple(S) for S in images}) == 16
    glue = character_glue(G, generators + [-sp.eye(8)])
    assert glue["invariant_factors"] == [2] * 6 + [4]
    assert all(x["rank"] == 1 and x["determinant"] == 4
               for x in glue["components"])
    equations = section_equations(G, generators)
    particular = solve_binary(equations, 24)
    null = binary_kernel([a for a, _ in equations], 24)
    cob = binary_basis(sum(mask((S-sp.eye(8)).T * sp.eye(8)[:, j]) << (8*i)
                          for i, S in enumerate(generators)) for j in range(8))
    assert all((a & v).bit_count() % 2 == 0 for a, _ in equations for v in cob)
    spanbasis, quotient = list(cob), []
    for v in null:
        if len(binary_basis(spanbasis + [v])) > len(spanbasis):
            spanbasis.append(v)
            quotient.append(v)
    assert (len(null), len(cob), len(quotient)) == (15, 4, 11)

    levels, vectors, qs = singular_subspaces(G)
    spaces = [[(sum(1 << v for v in binary_span(K)), K) for K in sorted(level)]
              for level in levels]
    toral_phase = [mask(G*v) for v in vectors]
    fcs = [f_coeff(C, S) for S in images]
    columns = [[mask(S[:, i]) for i in range(8)] for S in images]
    corrections = [[packed(f_eval(fcs[x], T[:, j]) for j in range(8))
                    for T in images] for x in range(16)]
    pull = [[packed((p & u).bit_count() & 1 for u in cols) for p in range(256)]
            for cols in columns]
    fixed_basis, good, fixed = [], [], []
    for x, S in enumerate(images):
        U = integer_kernel(S-sp.eye(8))
        fixed_basis.append(U)
        d = U.cols
        Hi = (U.T * G * U).inv() if d else sp.zeros(0)
        us = [mask(U[:, j]) for j in range(d)]
        fs = [f_eval(fcs[x], U[:, j]) for j in range(d)]
        flags = []
        for p in range(256):
            square = pull[x][p] ^ p ^ corrections[x][x]
            z = sp.Matrix([((p & u).bit_count() & 1) ^ f for u, f in zip(us, fs)])
            anomaly = 8-d+2*(z.T * Hi * z)[0] if d else sp.Integer(8)
            flags.append(square == 0 and anomaly % 8 == 0)
        good.append(flags)
        fixed.append([mask((S-sp.eye(8))*v) == 0 for v in vectors])
    allowed = [[packed(fixed[x][v] and qs[v] == 0
                       and good[x][p ^ toral_phase[v]]
                       and good[x ^ 8][p ^ toral_phase[v]] for v in range(256))
                for p in range(256)] for x in range(8)]
    histogram = Counter()
    witnesses = {}
    digest = hashlib.sha256()
    for v in binary_span(quotient):
        assignment = particular ^ v
        phases = [0]
        image_words = [0]
        admissible = allowed[0][0]
        ok = True
        for i in range(3):
            x, p = 1 << i, assignment >> (8*i) & 255
            new = []
            for y, q in zip(image_words, phases):
                z, phase = y ^ x, p ^ pull[x][q] ^ corrections[y][x]
                if not good[z][phase] or not good[z ^ 8][phase]:
                    ok = False
                    break
                admissible &= allowed[z][phase]
                new.append((z, phase))
            if not ok:
                break
            image_words += [z for z, _ in new]
            phases += [p for _, p in new]
        if ok:
            k = next(k for k in range(4, -1, -1)
                     if any(m & ~admissible == 0 for m, K in spaces[k]))
            K = next(K for m, K in spaces[k] if m & ~admissible == 0)
            histogram[k] += 1
            if k not in witnesses:
                witnesses[k] = (assignment, K, phases + phases)
            digest.update(bytes([*assignment.to_bytes(3, 'little'), k]))
        else:
            histogram[-1] += 1
            digest.update(bytes([*assignment.to_bytes(3, 'little'), 255]))
    k = max(witnesses)
    assert k + 4 <= 5
    assignment, K, phases = witnesses[k]
    assert len(phases) == len(images)
    for x, S in enumerate(images):
        for y, T in enumerate(images):
            U, p = compose(C, (S, phases[x]), (T, phases[y]))
            assert U == images[x ^ y] and p == phases[x ^ y]
    M = preimage_basis(K, 8)
    bad = []
    for i, S in enumerate(generators):
        P = M.inv()*(sp.eye(8)+S)*M/2
        if not integral(P):
            bad.append({"generator": i, "matrix": matrix_json(P)})
    assert k == 1 and bad
    T, H, D, adjusted = two_neighbor(G, bits(K[0], 8))
    ngens = [T.inv()*S*T for S in generators+[-sp.eye(8)]]
    assert all(integral(S) for S in ngens)
    neighbour_glue = character_glue(H, ngens)
    pair = G*bits(K[0], 8)
    j = next(j for j in range(8) if int(pair[j]) % 2)
    dual = 2*T.inv()*sp.eye(8)[:, j]
    assert integral(dual) and mask(dual)
    TT, HH, _, _ = two_neighbor(H, dual)
    assert integral(T*TT) and abs((T*TT).det()) == 1
    neighbour = {"basis": matrix_json(T), "gram": matrix_json(H),
        "intersection_basis": matrix_json(D), "adjusted_lift": matrix_json(adjusted),
        "generators": [matrix_json(S) for S in ngens], "glue": neighbour_glue,
        "dual_toral_vector": matrix_json(dual), "return_basis": matrix_json(TT),
        "returns_to_original_lattice": True}
    record = {"status": "exact finite audit; no KILL",
        "python": sys.executable, "scope": "one RM(1,3) coordinate-sign image on D8+=E8",
        "c": 8, "b": 4, "k": k, "r": 4+k, "delta": 4-k,
        "g_log_index": 8, "d_glue_generators": 7,
        "gram": matrix_json(G), "euclidean_basis": matrix_json(basis),
        "sign_generators": signs+[255], "glue": glue,
        "phase_equations": [list(x) for x in equations],
        "particular_solution": particular, "homogeneous_basis": list(null),
        "torus_coboundaries": list(cob), "quotient_basis": quotient,
        "phase_class_count": 1 << len(quotient),
        "maximum_toral_dimension_histogram": dict(histogram),
        "enumeration_sha256": digest.hexdigest(),
        "witness_phase_assignment": assignment, "toral_basis_masks": list(K),
        "M_basis": matrix_json(M), "nonintegral_projectors": bad,
        "unique_nonzero_toral_neighbour": neighbour,
        "images": [{"matrix": matrix_json(S), "phase_mask": p,
                    "fixed_basis": matrix_json(U)}
                   for S, p, U in zip(images, phases, fixed_basis)],
        "group_element_count": 1 << (4+k), "Statement_L": "satisfied",
        "pairing_dimension_claim_2d_le_c": 14 <= 8}
    out = ROOT / "results/round3_glue.json"
    out.write_text(json.dumps(record, indent=2)+"\n")
    print(json.dumps({key: record[key] for key in ["status", "c", "b", "k", "r",
        "delta", "g_log_index", "d_glue_generators", "phase_class_count",
        "maximum_toral_dimension_histogram", "group_element_count"]}, indent=2))
    print("neighbour glue", neighbour_glue["index"], neighbour_glue["invariant_factors"])


if __name__ == "__main__":
    audit()
