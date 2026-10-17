"""Exact checks supporting (not replacing) the proofs in B905_DECISION.tex.

Run: source ~/miniforge3/etc/profile.d/conda.sh && conda activate instrMCPdev
     python scripts/check_b905.py
"""
from collections import Counter
from fractions import Fraction as Q
from itertools import combinations, product
import json
import math
from pathlib import Path

import numpy as np
import sympy as sp

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results"


def gf2_rank(rows):
    pivots = {}
    for x in rows:
        while x:
            p = x.bit_length() - 1
            if p in pivots:
                x ^= pivots[p]
            else:
                pivots[p] = x
                break
    return len(pivots)


def binary_cohomology():
    out = []
    for n in range(1, 9):
        monomials = [sum(1 << j for j in c) for d in (1, 2, 3)
                     for c in combinations(range(n), d)]
        rows = [sum(int((x & m) == m) << j for j, m in enumerate(monomials))
                for x in range(1, 1 << n)]
        rank = gf2_rank(rows)
        assert rank == len(monomials)
        out.append({"n": n, "H3_dimension": len(monomials),
                    "all_cyclic_restriction_rank": rank})
    return {"restriction_matrices": out,
            "type_III_rank3_cyclic_support": [7],
            "type_III_cyclic_exponent_sum": {str(p): sum(range(p)) % p for p in (2, 3, 5)},
            "scope": "Finite checks; injectivity for all binary ranks is proved by square-free monomial independence."}


def e8_data():
    roots2 = []
    for i, j in combinations(range(8), 2):
        for si, sj in product((-2, 2), repeat=2):
            r = [0] * 8
            r[i], r[j] = si, sj
            roots2.append(r)
    roots2 += [list(s) for s in product((-1, 1), repeat=8) if sum(x < 0 for x in s) % 2 == 0]
    assert len(roots2) == 240
    roots2 = np.array(roots2, dtype=np.int64)
    inv = []
    for name, beta2 in [("A1E7", [2, -2, 0, 0, 0, 0, 0, 0]),
                        ("D8", [4, 0, 0, 0, 0, 0, 0, 0])]:
        beta2 = np.array(beta2, dtype=np.int64)
        fixed = int(np.sum((roots2 @ beta2) % 8 == 0))
        norm = Q(int(beta2 @ beta2), 4)
        inv.append({"centralizer": name, "beta_norm": str(norm),
                    "cyclic_anomaly": int(norm / 2) % 2,
                    "fixed_roots": fixed, "fixed_dim": fixed + 8,
                    "adjoint_trace": 2 * (fixed + 8) - 248})
    assert [x["adjoint_trace"] for x in inv] == [24, -8]
    # A conventional simple-root basis, with columns equal to twice the roots.
    basis2 = [[1, -1, -1, -1, -1, -1, -1, 1],
              [2, 2, 0, 0, 0, 0, 0, 0], [-2, 2, 0, 0, 0, 0, 0, 0]]
    for i in range(1, 6):
        v = [0] * 8
        v[i], v[i + 1] = -2, 2
        basis2.append(v)
    B2 = sp.Matrix(basis2).T
    G = B2.T * B2 / 4
    assert G.det() == 1
    assert all(x.q == 1 for x in B2.inv() * sp.Matrix(roots2.T))
    G = np.array(G, dtype=np.int64)
    pair = roots2 @ np.array(B2, dtype=np.int64) // 4
    assert np.all((roots2 @ np.array(B2, dtype=np.int64)) % 4 == 0)
    classes = Counter()
    for v in product(range(3), repeat=8):
        if not any(v):
            continue
        v = np.array(v, dtype=np.int64)
        q = int(v @ G @ v) // 2 % 3
        fixed = int(np.sum((pair @ v) % 3 == 0)) + 8
        tr = (3 * fixed - 248) // 2
        classes[(q, fixed, tr)] += 1
    assert sorted(classes.values()) == [240, 1920, 2160, 2240]
    # Construct a maximal totally isotropic subspace of E8/3E8.
    iso = []
    span = {tuple([0] * 8)}
    for coeff in product(range(3), repeat=8):
        if coeff in span:
            continue
        v = np.array(coeff, dtype=np.int64)
        if (int(v @ G @ v) // 2) % 3:
            continue
        if any(int(v @ G @ w) % 3 for w in iso):
            continue
        iso.append(v)
        span = {tuple(int(x) for x in ((np.array(w) + a * v) % 3))
                for w in span for a in range(3)}
        if len(iso) == 4:
            break
    assert len(span) == 81 and len(iso) == 4
    assert all((int(np.array(v) @ G @ np.array(v)) // 2) % 3 == 0 for v in span)
    return {"involutions": inv,
            "c8_fixed_weight_one": [{"n": n, "dimension": str(Q(256, 2 ** n) - 8)} for n in range(1, 12)],
            "order3_torus_elements": [{"anomaly_mod3": q, "fixed_dim": d, "adjoint_trace": t, "count": c}
                                      for (q, d, t), c in sorted(classes.items())],
            "order3_isotropic_basis_simple_root_coordinates": [v.tolist() for v in iso],
            "order3_isotropic_subspace_size": len(span)}


def code_bounds():
    pts = list(product(range(2), repeat=4))
    rows = [(1 << 16) - 1] + [sum(p[i] << j for j, p in enumerate(pts)) for i in range(4)]
    assert gf2_rank(rows) == 5
    words = [0]
    for row in rows:
        words += [w ^ row for w in words]
    enum = dict(sorted(Counter(w.bit_count() for w in words).items()))
    assert enum == {0: 1, 8: 30, 16: 1}
    clifford_codes = []
    for blocks in (2, 3):
        tensor_rows = [row << (16 * block) for block in range(blocks) for row in rows]
        tensor_words = [0]
        for row in tensor_rows:
            tensor_words += [w ^ row for w in tensor_words]
        dimension = 5 * blocks
        assert gf2_rank(tensor_rows) == dimension
        assert len(set(tensor_words)) == 2 ** dimension
        assert all(w.bit_count() % 8 == 0 for w in tensor_words)
        assert all((a & b).bit_count() % 2 == 0 for a in tensor_rows for b in tensor_rows)
        assert (1 << (16 * blocks)) - 1 in tensor_words
        clifford_codes.append({
            "length": 16 * blocks, "dimension": dimension,
            "generator_rows_hex": [hex(row) for row in tensor_rows],
            "weight_enumerator": dict(sorted(Counter(w.bit_count() for w in tensor_words).items())),
            "contains_volume_word": True, "Clifford_group_rank_before_volume_quotient": dimension + 1,
            "faithful_semispin_rank_after_quotient": dimension})
    # With z absent, the projective commutator form has rank 2s.
    # The sign code on ker(mu|rad) has dimension dim(ker)+1.
    tables = []
    for fermions in (32, 48):
        for nonzero_radical_square in (False, True):
            for s in range(6):
                d = 2 ** (s + int(nonzero_radical_square))
                if fermions % d:
                    continue
                N = fermions // d
                if d == 1:
                    B = 5 * N // 16  # Primary theorem only needed at N=32,48.
                elif d == 2:
                    B = N // 2
                elif d == 4:
                    B = N - 1
                else:
                    B = N
                rmax = 2 * s + B - 1 + int(nonzero_radical_square)
                assert rmax <= (10 if fermions == 32 else 15)
                tables.append({"real_fermion_dimension": fermions,
                               "mu_nonzero_on_radical": nonzero_radical_square, "s": s,
                               "minimum_real_block_dimension": d, "code_length": N,
                               "code_dimension_bound": B, "rank_bound_without_z": rmax})
    return {"RM_1_4_rows_hex": [hex(x) for x in rows], "weight_enumerator": enum,
            "Clifford_attainment_codes": clifford_codes,
            "tensor_seed_ranks": [{"c": 8 * k, "rank": 5 * k} for k in range(1, 5)],
            "semispin_bounds": tables,
            "scope": "Block dimension inequalities and code-bound arithmetic, not conjugacy enumeration."}


def involution_norms():
    data = {}
    for ell in (8, 16, 24):
        # The HSpin(2ell) central element is represented by the shift e1.
        h = [Q(1, 4)] * ell
        hz = h.copy()
        hz[0] += 1
        rho_h = sum(x * x for x in h) / 2
        rho_hz = sum(x * x for x in hz) / 2
        data[str(ell)] = {"quarter_shift_norm_over_2": str(rho_h),
                          "z_quarter_shift_norm_over_2": str(rho_hz),
                          "anomalies_mod2": [int(4 * rho_h) % 2, int(4 * rho_hz) % 2],
                          "difference_mod2": int(4 * (rho_hz - rho_h)) % 2}
        assert data[str(ell)]["difference_mod2"] == 1
    return {"quarter_shift": data,
            "semispin32_sign_cases": [{"negative_real_dimension": k,
                                       "rho_mod_half": str(Q(k, 16) % Q(1, 2)),
                                       "anomaly": (k // 4) % 2,
                                       "adjoint_trace": ((32 - 2 * k) ** 2 - 32) // 2}
                                      for k in range(0, 33, 4)],
            "semispin32_complex_structure_adjoint_trace": 16,
            "e8_product_allowed_traces": {"identity": 496, "B_1": 240, "B_B": -16,
                                          "A_A": 48, "factor_exchange": 0}}


def main():
    OUT.mkdir(exist_ok=True)
    data = {"binary_anomaly": binary_cohomology(), "E8": e8_data(),
            "codes_and_semispin": code_bounds(), "involution_checks": involution_norms()}
    (OUT / "exact_checks.json").write_text(json.dumps(data, indent=2) + "\n")
    print(json.dumps({"status": "PASS", "E8_order3": data["E8"]["order3_torus_elements"],
                      "semispin32_max_rank_without_z": max(x["rank_bound_without_z"] for x in data["codes_and_semispin"]["semispin_bounds"] if x["real_fermion_dimension"] == 32),
                      "semispin48_max_rank_without_z": max(x["rank_bound_without_z"] for x in data["codes_and_semispin"]["semispin_bounds"] if x["real_fermion_dimension"] == 48),
                      "output": "results/exact_checks.json"}, indent=2))


if __name__ == "__main__":
    main()
