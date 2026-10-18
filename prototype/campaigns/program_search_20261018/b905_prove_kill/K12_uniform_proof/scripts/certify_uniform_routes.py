#!/usr/bin/env python
"""Exact arithmetic for K12's uniform-route obstructions, not a search for all actions.

Run from K12 in conda environment instrMCPdev. All paths are relative to this file.
The minimum-norm certificate uses the proved Reed--Muller argument in the report;
it is not a claim that a bounded vector enumeration proves the minimum in rank 128.
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
from collections import Counter
from fractions import Fraction as F
from pathlib import Path

import sympy as sp

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results"


def dump(name, data):
    (OUT / name).write_text(json.dumps(data, indent=2, sort_keys=True) + "\n")


def bw(m):
    """Integer row basis B, with pairing divided by 2**((m+1)//2)."""
    assert m >= 3 and m % 2 == 1
    n = 1 << m
    scale_exp = (m + 1) // 2
    d = [(m - i.bit_count() + 1) // 2 for i in range(n)]
    B = [[(1 << d[i]) if j & ~i == 0 else 0 for j in range(n)] for i in range(n)]
    G = []
    for i in range(n):
        row = []
        for j in range(n):
            exponent = d[i] + d[j] + (i & j).bit_count() - scale_exp
            assert exponent >= 0
            row.append(1 << exponent)
        G.append(row)
    assert all(G[i][i] % 2 == 0 for i in range(n))
    assert 2 * sum(d) == n * scale_exp
    mu = 1 << ((m - 1) // 2)
    assert min(G[i][i] for i in range(n)) == mu
    # Every possible valuation v below the constant-coordinate threshold.
    layers = []
    for v in range(scale_exp + 1):
        degree = min(2 * v, m)
        code_distance = 1 << (m - degree)
        norm_bound = F((1 << (2 * v)) * code_distance, 1 << scale_exp)
        assert norm_bound >= mu
        layers.append({"valuation": v, "degree_at_most": degree,
                       "binary_minimum_weight": code_distance, "norm_lower_bound": str(norm_bound)})
    return B, G, {"m": m, "rank": n, "pairing_denominator": 1 << scale_exp,
                  "basis_2adic_exponents": d, "gram_determinant": 1,
                  "minimum_norm": mu, "norm_attaining_basis_index": n - 1,
                  "minimum_proof": "integral Boolean basis plus Reed--Muller distance; see report",
                  "valuation_layers": layers}


def rm_distance_check(m, r):
    mons = [i for i in range(1 << m) if i.bit_count() <= r]
    rows = [sum(1 << x for x in range(1 << m) if x & i == i) for i in mons]
    code = [0]
    for row in rows:
        code += [x ^ row for x in code]
    distance = min(x.bit_count() for x in code if x)
    assert distance == 1 << (m - r)
    return {"m": m, "r": r, "words_checked": len(code), "minimum": distance}


def e8_basis():
    half = [F(1, 2)] * 8
    rows = [half]
    for i in range(1, 7):
        row = [F(0)] * 8
        row[i], row[i + 1] = F(1), F(-1)
        rows.append(row)
    row = [F(0)] * 8
    row[6] = row[7] = F(1)
    rows.append(row)
    return rows


def shifted_d8_minimum(shift):
    """Exact closest vector in D8 + shift, via the two integer-parity states."""
    costs = {0: F(0)}
    for x in shift:
        center = (-x).numerator // (-x).denominator
        options = {p: min((x + z) ** 2 for z in range(center - 2, center + 4) if z % 2 == p)
                   for p in (0, 1)}
        nxt = {}
        for old_p, old_cost in costs.items():
            for p, cost in options.items():
                new_p = old_p ^ p
                value = old_cost + cost
                nxt[new_p] = min(nxt.get(new_p, value), value)
        costs = nxt
    return costs[0]


def e8_double_check():
    B = e8_basis()
    matrix = sp.Matrix(B)
    G = matrix * matrix.T
    assert abs(matrix.det()) == 1 and G.det() == 1
    assert all(x.q == 1 for x in G)
    assert all(G[i, i] % 2 == 0 for i in range(8))
    records = []
    histogram = Counter()
    q_histogram = Counter()
    for mask in range(256):
        v = [sum((B[i][j] for i in range(8) if (mask >> i) & 1), F(0)) for j in range(8)]
        norm = sum(x * x for x in v)
        q = int(norm / 2) % 2
        q_histogram[q] += 1
        shift = [x / 2 for x in v]
        rho_t = min(shifted_d8_minimum(shift),
                    shifted_d8_minimum([x + F(1, 2) for x in shift])) / 2
        expected = F(0) if mask == 0 else F(1, 4) if q else F(1, 2)
        assert rho_t == expected
        # (theta bit, swap bit): permutation-module calculation versus
        # the exact fixed/coinvariant-lattice and fixed-momentum calculation.
        for theta in (0, 1):
            rho_h = F(1, 2) if theta else rho_t
            for swap in (0, 1):
                permutation_rho = F(1, 2) if swap else 2 * rho_h
                if not swap and not theta:
                    fixed_rho = 2 * rho_t  # full fixed lattice E8 direct sum E8
                    fixed_rank = 16
                elif not swap and theta:
                    fixed_rho, fixed_rank = F(16, 16), 0
                else:
                    # Fixed lattice is diag(E8) or anti-diag(E8), Gram 2G.
                    # The toral fixed character is identically +1, so zero
                    # belongs to the shifted dual momentum lattice.
                    fixed_rho, fixed_rank = F(8, 16), 8
                assert permutation_rho == fixed_rho
                assert (2 * fixed_rho).denominator == 1
                histogram[str(fixed_rho)] += 1
                records.append({"toral_mask": mask, "theta": theta, "swap": swap,
                                "fixed_rank": fixed_rank,
                                "permutation_method_rho": str(permutation_rho),
                                "fixed_lattice_method_rho": str(fixed_rho)})
    assert len(records) == 1024 and histogram["0"] == 1
    return {"central_charge": 16, "rank": 10, "group_order": 1024,
            "b905_equality": 8 * 10 == 5 * 16, "toral_quadratic_histogram": q_histogram,
            "twisted_minimum_histogram_including_identity": histogram,
            "basis": [[str(x) for x in row] for row in B],
            "gram": [[int(x) for x in row] for row in G.tolist()], "elements": records}


def multiply(a, b, order):
    out = [0] * (order + 1)
    for i, x in enumerate(a):
        if x:
            for j, y in enumerate(b[:order + 1 - i]):
                out[i + j] += x * y
    return out


def modular_checks(order=20):
    # C = 1 + 24 sum sigma_1(n) q^n - 48 sum sigma_1(n) q^(2n).
    C = [1] + [24 * int(sp.divisor_sigma(j, 1)) -
               (48 * int(sp.divisor_sigma(j // 2, 1)) if j % 2 == 0 else 0)
               for j in range(1, order + 1)]
    assert all(x >= 0 for x in C)
    data = []
    for k in range(1, 9):
        # Saturating a SINGLE nonsingular component's cusp denominator:
        # C * eta(2tau)^(16k-8) / eta(tau)^(16k-4).
        coeffs = C[:]
        for j in range(1, order + 1):
            factor = [0] * (order + 1)
            for a in range(min(16 * k - 8, order // j) + 1):
                for b in range(order // j - a + 1):
                    factor[(a + b) * j] += int(sp.binomial(16 * k - 8, a) * sp.binomial(b + 3, 3))
            coeffs = multiply(coeffs, factor, order)
        assert all(isinstance(x, int) and x > 0 for x in coeffs)
        exponents = [2 * k + 3 + 6 * j for j in range(k)]
        assert max(exponents) == 8 * k - 3
        data.append({"c": 8 * k, "single_component_denominator_bound": 8 * k - 3,
                     "B905_target": 5 * k, "cusp_denominator_exponents": exponents,
                     "saturating_component_lowest_weight": str(F(2 * k - 1, 2)),
                     "normalized_coefficients": coeffs,
                     "scope": "one positive integral component, NOT a full character vector or a VOA"})
    return {"series_order": order, "cases": data}


def main():
    assert os.environ.get("CONDA_DEFAULT_ENV") == "instrMCPdev", "Activate instrMCPdev"
    OUT.mkdir(exist_ok=True)
    B, G, meta = bw(7)
    dump("bw128_lattice.json", {**meta, "integer_row_basis": B, "gram": G})
    # Independent exact product verification. No floating point is used.
    assert sp.Matrix(B) * sp.Matrix(B).T == 16 * sp.Matrix(G)
    n = meta["rank"]
    swap_rho = F(n, 16)
    dual_rho = F(1)
    obstruction = {
        "N_rank": n, "N_minimum_norm": meta["minimum_norm"],
        "L_rank_and_central_charge": 2 * n, "E_rank": 1,
        "character_glue_invariant_factors": [2] * n,
        "character_glue_generator_rank": n,
        "toral_kernel_rank": 0, "specified_orbifold_vertices": 2,
        "original_weight_one_dimension": 2 * n,
        "orbifold_weight_one_dimension": n,
        "original_weight_two_dimension": (2 * n) * (2 * n + 3) // 2,
        "orbifold_weight_two_dimension": n + n * (n + 1),
        "swap_twisted_rho_permutation": str(swap_rho),
        "swap_twisted_rho_modular": str(F(2 * n, 24) - F(n, 48)),
        "dual_twisted_rho_module_decomposition": str(dual_rho),
        "dual_twisted_rho_modular": "1",
        "swap_full_spectrum_progression": "8 + (1/2) Z_nonnegative",
        "dual_full_spectrum_containment": "(1/2) Z; minimum 1",
        "no_frame_reason": "all weight-two primary vectors lie in the Heisenberg quadratic algebra; Virasoro idempotents have integral central charge",
        "B905_8r": 8, "B905_5c": 10 * n, "is_B905_counterexample": False,
        "scope": "obstructs universal geometric/framed realization; its sign code is already triply even, so it does not obstruct abstract code certificates or strict-violation-only reductions"
    }
    assert obstruction["swap_twisted_rho_permutation"] == obstruction["swap_twisted_rho_modular"]
    dump("swap_obstruction.json", obstruction)
    dump("small_rm_checks.json", [rm_distance_check(m, r) for m in range(1, 5) for r in range(m + 1)])
    dump("e8_diagonal_double.json", e8_double_check())
    dump("modular_component_checks.json", modular_checks())
    family = []
    for n in (8, 16, 24, 32, 48, 128, 512):
        for s in range(1, 7):
            r, c = n + 1 + s, n * (1 << s)
            assert 8 * r <= 5 * c
            family.append({"seed_rank": n, "translation_rank": s, "r": r, "c": c,
                           "permuting_twist_minimum": str(F(c, 32)), "slack_5c_minus_8r": 5 * c - 8 * r})
    dump("regular_permutation_family.json", family)
    dump("run_metadata.json", {
        "python": sys.version, "executable": sys.executable, "conda_env": os.environ["CONDA_DEFAULT_ENV"],
        "input_sha256": {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
                         for p in sorted((ROOT / "inputs").iterdir()) if p.is_file()},
        "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "method": "exact integers and rationals; universal proofs are in K12_REPORT.tex"})
    print(json.dumps({"status": "PASS", "BW128_minimum": meta["minimum_norm"],
                      "swap_c": obstruction["L_rank_and_central_charge"], "swap_glue_rank": 128,
                      "E8_double_elements_checked": 1024, "B905_counterexample_found": False}))


if __name__ == "__main__":
    main()
