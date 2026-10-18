"""Reconstruct sharp actions and audit the maximal-toral projector theorem.

All arithmetic assertions are exact. Sign-valued lift generators are encoded
as phase masks; Statement L uses t=(m/2)*mask_bits, m=2^(r+1).
"""
from collections import Counter
from pathlib import Path
import hashlib
import json
import sys
import time
import numpy as np
import sympy as sp
from sympy.matrices.normalforms import hermite_normal_form
from lattice_exact import (assert_even_unimodular, binary_basis, binary_span,
    bits, bw32_basis, cocycle, compose, dplus_basis, e8_basis, f_coeff, f_eval,
    integral, integer_kernel, mask, matrix_json, preimage_basis, rm13_basis,
    solve_binary)

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results"


def standard_section(G, generators):
    """Solve simultaneously for a standard elementary section of a sign image.

    No splitting assumption: equations test all generator squares/commutators
    and standardness of all products. Failure raises an exception.
    """
    n, b = G.rows, len(generators)
    C = cocycle(G)
    images = [sp.eye(n)]
    # Each coordinate is a linear polynomial in b*n unknown phase bits;
    # its constant coefficient occupies bit b*n.
    polynomials = [[0] * n]
    constant = 1 << (b * n)
    for j, T in enumerate(generators):
        old = list(zip(images, polynomials))
        for S, p in old:
            fc = f_coeff(C, S)
            q = []
            for i in range(n):
                z = (1 << (j * n + i)) ^ (constant if f_eval(fc, T[:, i]) else 0)
                for h in range(n):
                    if int(T[h, i]) & 1:
                        z ^= p[h]
                q.append(z)
            images.append(S * T)
            polynomials.append(q)
    assert len({tuple(S) for S in images}) == 1 << b
    fixed = [integer_kernel(S - sp.eye(n)) for S in images]
    equations = []

    def equation(poly, value):
        equations.append((poly & (constant - 1), value ^ ((poly >> (b * n)) & 1)))

    # Full image group law (enough to enforce every square and commutator).
    for x, S in enumerate(images):
        fc = f_coeff(C, S)
        for y, T in enumerate(images):
            assert S * T == images[x ^ y]
            for i in range(n):
                z = polynomials[x ^ y][i] ^ polynomials[y][i]
                for h in range(n):
                    if int(T[h, i]) & 1:
                        z ^= polynomials[x][h]
                equation(z, f_eval(fc, T[:, i]))
        for u in fixed[x].columnspace():
            z = 0
            for i in range(n):
                if int(u[i]) & 1:
                    z ^= polynomials[x][i]
            equation(z, f_eval(fc, u))
    solution = solve_binary(equations, b * n)
    phases = [sum((((p & solution).bit_count() & 1) ^ ((p >> (b * n)) & 1)) << i
                  for i, p in enumerate(row)) for row in polynomials]
    return images, phases, fixed, len(equations)


def bounded_i64(A):
    assert integral(A)
    assert max([abs(int(x)) for x in A] + [0]) < 2 ** 50
    return np.array(A.tolist(), dtype=np.int64).reshape(A.rows, A.cols)


def type_congruences(G, S, phase, U, K):
    """Exact Statement L for every distinct fixed-character bit vector.

    Character fibers have equal size, so this covers every toral word. The
    arbitrary representative b in {0,1}^d is used exactly as in Statement L.
    """
    n, k, d = G.rows, K.cols, U.cols
    C = cocycle(G)
    fc = f_coeff(C, S)
    b0 = sum((f_eval(fc, U[:, j]) ^ ((phase & mask(U[:, j])).bit_count() & 1)) << j
             for j in range(d))
    restriction = U.T * G * K
    rb = binary_basis(mask(restriction[:, j]) for j in range(k))
    values = [b0 ^ z for z in binary_span(rb)]
    if d == 0:
        assert n % 8 == 0
        return {"fixed_rank": 0, "fixed_character_rank": 0, "checks": 1,
                "fiber_size": 1 << k, "b0": 0}
    H = U.T * G * U
    Hi = H.inv()
    denominator = int(sp.ilcm(*([int(x.q) for x in Hi] + [1])))
    Hnum = bounded_i64(Hi * denominator)
    max_entry = int(np.max(np.abs(Hnum)))
    assert 2 * d * d * max_entry + n * denominator < 2 ** 62
    for start in range(0, len(values), 4096):
        words = np.array(values[start:start + 4096], dtype=np.uint64)
        bs = ((words[:, None] >> np.arange(d, dtype=np.uint64)) & 1).astype(np.int64)
        nums = (n - d) * denominator + 2 * np.sum((bs @ Hnum) * bs, axis=1)
        assert np.all(nums % (8 * denominator) == 0)
    return {"fixed_rank": d, "fixed_gram_det": int(H.det()),
            "fixed_character_rank": len(rb), "checks": len(values),
            "fiber_size": 1 << (k - len(rb)), "b0": b0,
            "inverse_denominator": denominator}


def projected_norms(G, images, K):
    """Independent full enumeration of projected toral norms in binary batches."""
    k, n = K.cols, G.rows
    counts = Counter()
    for S in images:
        W = (sp.eye(n) + S) * K / 2
        assert integral(W)
        Q = W.T * G * W
        assert all(Q[i, i] % 4 == 0 for i in range(k))
        assert all(x % 2 == 0 for x in Q)
        Qn = bounded_i64(Q)
        assert k * k * max([abs(int(x)) for x in Q] + [0]) < 2 ** 62
        for start in range(0, 1 << k, 4096):
            words = np.arange(start, min(start + 4096, 1 << k), dtype=np.uint64)
            z = ((words[:, None] >> np.arange(k, dtype=np.uint64)) & 1).astype(np.int64)
            norm = np.sum((z @ Qn) * z, axis=1)
            assert np.all(norm % 4 == 0)
            counts["enumerated"] += len(words)
    return dict(counts)


def projectors_and_bridge(G, generators, K, characters):
    n, k, b = G.rows, K.cols, len(generators)
    assert 2 * k == n
    T = preimage_basis([mask(K[:, i]) for i in range(k)], n)
    Gn = T.T * G * T / 2
    assert_even_unimodular(Gn)
    Ti = T.inv()
    for S in generators:
        assert integral(Ti * (sp.eye(n) + S) * T / 2)
    parts, ranks, blocks = [], [], []
    records = []
    for chi in sorted(set(characters)):
        E = sp.eye(n)
        for j, S in enumerate(generators):
            E = E * (sp.eye(n) + (-1 if (chi >> j) & 1 else 1) * S) / 2
        projector = Ti * E * T
        assert integral(projector) and projector * projector == projector
        V = hermite_normal_form(sp.Matrix(projector.rows, projector.cols,
                                         [int(x) for x in projector]))
        H = V.T * Gn * V
        assert_even_unimodular(H)
        assert V.cols % 8 == 0
        assert V.cols == characters.count(chi)
        parts.append(V)
        ranks.append(V.cols)
        blocks.extend([chi] * (V.cols // 8))
        records.append({"character": chi, "rank": V.cols,
                        "gram": matrix_json(H), "basis_in_N": matrix_json(V)})
    all_parts = sp.Matrix.hstack(*parts)
    assert abs(all_parts.det()) == 1
    assert sum(ranks) == n
    H8 = rm13_basis()
    p_basis = [x << (8 * j) for j in range(n // 8) for x in H8]
    i_basis = [sum((255 if (chi >> a) & 1 else 0) << (8 * j)
                   for j, chi in enumerate(blocks)) for a in range(b)]
    assert len(binary_basis(p_basis)) == k
    assert len(binary_basis(i_basis)) == b
    assert len(binary_basis(p_basis + i_basis)) == k
    P, I = binary_span(p_basis), binary_span(i_basis)
    assert all(x.bit_count() % 4 == 0 for x in P)
    assert all((x & y).bit_count() % 4 == 0 for x in P for y in I)
    return {"M_basis": matrix_json(T), "N_gram": matrix_json(Gn),
            "components": records, "P_basis_masks": p_basis, "I_basis_masks": i_basis,
            "P_dimension": k, "I_dimension": b, "product_checks": len(P) * len(I),
            "coarse_coordinate_dimension_capacity": 2 * len(records)}


def audit_action(name, B, scale, generators, K, characters, solve=True):
    started = time.monotonic()
    n, k = B.rows, K.cols
    G = B.T * B / scale
    assert_even_unimodular(G)
    C = cocycle(G)
    assert len(binary_basis(mask(K[:, j]) for j in range(k))) == k
    for S in generators:
        assert integral(S) and S.T * G * S == G and S * S == sp.eye(n)
        assert all(x % 2 == 0 for x in (S - sp.eye(n)) * K)
    if solve:
        images, phases, fixed, equation_count = standard_section(G, generators)
    else:
        images = [sp.eye(n)]
        for S in generators:
            images += [T * S for T in list(images)]
        phases = [0] * len(images)
        assert all(not f_coeff(C, S) for S in images)
        fixed = [integer_kernel(S - sp.eye(n)) for S in images]
        equation_count = 0
    for x, S in enumerate(images):
        for y, T in enumerate(images):
            R, p = compose(C, (S, phases[x]), (T, phases[y]))
            assert R == images[x ^ y] and p == phases[x ^ y]
    types = [type_congruences(G, S, p, U, K) for S, p, U in zip(images, phases, fixed)]
    assert all(t["b0"] == 0 for t in types)
    full_count = sum(t["checks"] * t["fiber_size"] for t in types)
    assert full_count == 1 << (k + len(generators))
    record = {"name": name, "c": n, "k": k, "b": len(generators),
              "r": k + len(generators), "gram": matrix_json(G),
              "toral_generators": matrix_json(K),
              "lattice_image_generators": [matrix_json(S) for S in generators],
              "standard_section_equations": equation_count,
              "images": [{"matrix": matrix_json(S), "phase_mask": p,
                          "fixed_basis": matrix_json(U), "type_checks": t}
                         for S, p, U, t in zip(images, phases, fixed, types)],
              "congruence_checks_after_character_fibers": sum(t["checks"] for t in types),
              "group_elements_covered": full_count,
              "nonidentity_elements_covered": full_count - 1,
              "independent_norm_enumeration": projected_norms(G, images, K),
              "bridge": projectors_and_bridge(G, generators, K, characters)}
    (OUT / (name + ".json")).write_text(json.dumps(record, indent=2) + "\n")
    small = {key: record[key] for key in ["name", "c", "k", "b", "r",
             "congruence_checks_after_character_fibers", "group_elements_covered"]}
    small["component_ranks"] = [x["rank"] for x in record["bridge"]["components"]]
    small["seconds"] = round(time.monotonic() - started, 3)
    print(json.dumps(small), flush=True)
    return small


def dplus_model(n):
    B = dplus_basis(n)
    Bi = B.inv()
    gens = [Bi * sp.diag(*[-1 if i // 8 == j else 1 for i in range(n)]) * B
            for j in range(n // 8)]
    candidates = []
    for j in range(n // 8):
        for h in rm13_basis():
            v = sp.zeros(n, 1)
            v[8*j:8*j+8, 0] = bits(h, 8)
            candidates.append(Bi * v)
    candidates.append(Bi * (2 * sp.eye(n)[:, 0]))
    basis, kept = [], []
    for v in candidates:
        assert integral(v)
        if len(binary_basis(basis + [mask(v)])) > len(basis):
            basis.append(mask(v))
            kept.append(v)
    assert len(basis) == n // 2
    K = sp.Matrix.hstack(*kept)
    return B, gens, K, [1 << (i // 8) for i in range(n)]


def main():
    assert Path(sys.prefix).name == "instrMCPdev", sys.executable
    OUT.mkdir(exist_ok=True)
    runs = []
    E = e8_basis()
    seed = [3, 17, 65, 140]
    for copies in [1, 2, 3]:
        n = 8 * copies
        B = sp.diag(*([E] * copies))
        K = sp.diag(*([sp.Matrix.hstack(*(bits(x, 8) for x in seed))] * copies))
        gens = [sp.diag(*[-1 if i // 8 == j else 1 for i in range(n)])
                for j in range(copies)]
        runs.append(audit_action("E8_" + str(copies), B, 1, gens, K,
                                 [1 << (i // 8) for i in range(n)], solve=False))
    for n in [16, 24]:
        B, gens, K, chars = dplus_model(n)
        runs.append(audit_action("D" + str(n) + "plus", B, 1, gens, K, chars))
    B = bw32_basis()
    Bi = B.inv()
    fs = [lambda j: 1, lambda j: j & 1, lambda j: (j >> 1) & 1,
          lambda j: (j & 1) * ((j >> 1) & 1)]
    gens = [Bi * sp.diag(*[(-1) ** f(j) for j in range(32)]) * B for f in fs]
    indices = [0,4,5,6,8,9,10,12,16,17,18,20,24,28,29,30]
    K = sp.eye(32)[:, indices]
    chars = [sum(f(j) << i for i, f in enumerate(fs)) for j in range(32)]
    runs.append(audit_action("BW32", B, 8, gens, K, chars, solve=False))
    result = {"status": "exact finite certificates; universal Statement L remains open",
              "python": sys.executable, "runs": runs,
              "input_sha256": {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
                               for p in sorted((ROOT / "inputs").rglob("*")) if p.is_file()}}
    (OUT / "certificates.json").write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    main()
