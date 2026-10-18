#!/usr/bin/env python
"""Exact round-three certificates. No claimed full lattice counterexample.

Run in instrMCPdev. Mathematical coverage proofs are in K12_REPORT.tex;
the finite records below certify their small arithmetic and linear cores.
"""
from fractions import Fraction as Q
import hashlib
import itertools
import json
import os
from pathlib import Path
import sys

import sympy as sp

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/round3"


def save(name, data):
    (OUT / name).write_text(json.dumps(data, indent=2, sort_keys=True) + "\n")


def rank(rows):
    pivots = {}
    for value in rows:
        while value:
            bit = value.bit_length() - 1
            if bit in pivots:
                value ^= pivots[bit]
            else:
                pivots[bit] = value
                break
    return len(pivots)


def span(rows):
    result = {0}
    for row in rows:
        result |= {x ^ row for x in tuple(result)}
    return result


def support_certificate():
    """All count profiles of a nonzero h in H_B with b >= 7 at d=6."""
    survivors = set()
    for size in range(4, 13):
        if size == 5:
            continue  # all-one affine code, no unit vectors
        for odd_support in [0, 8, 10, 12]:
            if odd_support > size:
                continue
            for length in range(2 * size - odd_support, 13):
                for affine_dim in range(2, min(6, size - 1) + 1):
                    if size > 2 ** (affine_dim - 1):
                        continue
                    odd_dims = [0] if not odd_support else range(1, odd_support // 2 + 1)
                    for odd_dim in odd_dims:
                        if odd_support and odd_support > 2 ** (odd_dim - 1):
                            continue
                        extra = size - odd_support
                        kernel_bound = max(0, extra - 1)
                        if not odd_dim <= affine_dim <= odd_dim + kernel_bound:
                            continue
                        # If all selected entries have odd self-pairing, any
                        # alternating character block must be outside support.
                        alt_outside = int(size == odd_support)
                        for outside_blocks in range(max(0, 12 - length - alt_outside) + 1):
                            if outside_blocks > 12 - length - alt_outside:
                                continue
                            for image_rank in (7, 8):
                                if image_rank <= affine_dim + outside_blocks:
                                    survivors.add((size, odd_support, length, affine_dim,
                                                   outside_blocks, image_rank))
    expected = {(4, 0, 8, 3, 4, 7), (8, 8, 8, 4, 3, 7)}
    assert survivors == expected
    hamming = span([255, 170, 204, 240])
    assert len(hamming) == 16
    assert all((a & b).bit_count() % 2 == 0 for a in hamming for b in hamming)
    residual_spaces = []
    def pairing(x, y):
        return ((x & y & 3).bit_count() + ((x >> 2) & 1) * ((y >> 3) & 1)
                + ((x >> 3) & 1) * ((y >> 2) & 1)) % 2
    spaces = {tuple(sorted(span([a, b]))) for a in range(1, 16) for b in range(a + 1, 16)
              if rank([a, b]) == 2}
    for words in sorted(spaces):
        if all(pairing(a, b) == 0 for a in words for b in words):
            single = next(x for x in words if x and x & 3 == 0)
            residual_spaces.append({"words": words, "single_alternating_block_word": single})
    assert len(spaces) == 35 and len(residual_spaces) == 3
    low_z = []
    for u, v, z, k in itertools.product(range(6, 13), range(1, 7), range(1, 3), range(14, 16)):
        if u + v >= 9 and u + 2 * v <= 12 and u <= 3 * 2 ** (z - 1) and k + z <= 16:
            low_z.append([u, v, 8, z, k])
    assert low_z == [[6, 3, 8, 2, 14]]
    splits = [{"sizes": [a, 6 - a], "both_even": a % 2 == 0,
               "both_at_most_three": max(a, 6 - a) <= 3} for a in range(7)]
    assert not any(row["both_even"] and row["both_at_most_three"] for row in splits)
    save("elementary_six.json", {
        "scope": "c=32, elementary d=6, complete actions; inherited low-charge and K11 phase theorems",
        "profile_columns": ["support_size", "odd_self_pairing_count", "support_discriminant_length",
                            "affine_code_dimension", "outside_character_count", "image_rank"],
        "fixed_glue_b_at_least_7_profiles": sorted(survivors),
        "profile_exclusions": [
            {"profile": [4, 0, 8, 3, 4, 7], "individual_determinant_two_signs": 4,
             "delta_lower_bound": 4, "r_upper_bound": 19},
            {"profile": [8, 8, 8, 4, 3, 7], "support_code_basis": [255, 170, 204, 240],
             "residual_bilinear_form": "I_1 + I_1 + U_2",
             "all_two_spaces": len(spaces), "isotropic_residual_spaces": residual_spaces,
             "failure": "each residual self-dual space has forbidden single-character glue"}],
        "zero_fixed_glue_r_at_least_22_count_survivors": low_z,
        "six_length_one_phase_evaluation_splits": splits,
        "remaining_violating_rank": 21,
        "remaining_zero_fixed_glue": {"b": 8, "k": 13, "delta": 3, "z": 3},
        "remaining_nonzero_fixed_glue": {"b": 6, "k": 15, "delta": 1},
        "all_elementary_six_excluded": False,
        "non_elementary_six_r22": {"b": 7, "k": 15, "delta": 1, "status": "unresolved"}
    })


def saturation_certificate():
    # This is only a binary relaxation, with the exact surviving rank budgets.
    # It deliberately supplies no Gram matrix, glue, or lift-phase certificate.
    character_ranks = [1, 1, 1, 1, 1, 7, 4, 4, 12]
    lengths = [1] * 6 + [2] * 3
    labels = [1 << i for i in range(8)] + [255]
    blocks = []
    cursor = 6
    for n, a in zip(character_ranks, lengths):
        pairs = [(j, j + 1) for j in range(cursor, cursor + n - a, 2)]
        cursor += n - a
        blocks.append(pairs)
    assert cursor == 26
    K = [1 << i for i in range(3)] + [1 << a for pairs in blocks for a, _ in pairs]
    quotient = [1 << i for i in (3, 4, 5)]
    matrices = []
    linear = []
    for sigma in range(256):
        rows = [0] * 26
        for label, pairs in zip(labels, blocks):
            if (sigma & label).bit_count() % 2 == 0:
                for a, b in pairs:
                    rows[a] ^= 1 << b
                    rows[b] ^= 1 << a
        matrices.append(rows)
        linear.append(1 ^ (3 if sigma & 1 else 0) ^ (5 if sigma & 2 else 0))
    equations = []
    for rows in matrices:
        for u in K:
            equation = 0
            for i in range(26):
                if u >> i & 1:
                    equation ^= rows[i]
            equations.append(equation)
    W = [1 << i for i in range(6)] + K[3:]
    assert rank(K) == 13 and rank(W) == 16 and rank(equations) == 10
    assert all((u & row).bit_count() % 2 == 0 for u in W for row in equations)
    assert rank(linear) == 3
    zero_set = [v for v in range(8) if all((v & f).bit_count() % 2 == 0 for f in linear)]
    assert zero_set == [0]
    save("quadratic_saturation.json", {
        "scope": "binary relaxation ONLY; not a realized lattice, gluing, or full action",
        "c": 32, "d": 6, "b": 8, "k": 13, "r": 21, "delta": 3,
        "count_point_u_v_b_z_k": [6, 3, 8, 3, 13],
        "character_ranks": character_ranks, "discriminant_lengths": lengths, "character_labels": labels,
        "F_dimension": 26, "radical_basis": [1 << i for i in range(6)],
        "K_basis": K, "W_basis": W, "quotient_basis": quotient,
        "polar_form_rows_by_sigma": matrices,
        "quotient_linear_function_masks_by_sigma": linear,
        "W_over_K_dimension": 3, "t": 3, "ell": 3, "common_zero_set": zero_set,
        "odd_character_ranks": 6, "projected_evenness_failure_required_and_compatible": True,
        "full_lattice_phase_data": False,
        "uniform_span_bound": "t <= 1 + b + binomial(b,2); t-ell <= b+1",
        "elementary_HB_zero_polar_bound": "t-ell <= min(b+1,c/2-d)",
        "saturation_identity": "W=K+R; dim(W/K)=t=ell=z"
    })


def rank_ledger():
    rows = []
    for r in range(21, 30):
        for delta in range(1, 17):
            k = 16 - delta
            b = r - k
            if 16 * b <= 160 and k > b and delta < 6:
                assert b <= 4 + 7 * 6 // 4
                rows.append({"r": r, "s": r - 20, "b": b, "k": k, "delta": delta,
                             "g_for_glue_bound_only": 6})
    assert len(rows) == 15 and max(row["r"] for row in rows) == 25
    save("weighted_rank_ledger.json", {
        "scope": "triply-even sign-code branch ONLY; counts do not assert realization",
        "rows": rows, "rank_upper_bound": 25, "excluded_ranks": [26, 27, 28, 29],
        "glue_bound": "r <= 5c/8 + floor(7g/4) - delta",
        "g_is_not_d_for_non_elementary_glue": True,
        "unrestricted_r21_r22_or_r_ge_23_excluded": False
    })


def half_weight_certificate():
    seed = json.loads((ROOT / "results/e8_diagonal_double.json").read_text())
    G = sp.Matrix(seed["gram"])
    B = sp.Matrix([[sp.Rational(x) for x in row] for row in seed["basis"]])
    assert B * B.T == G and G.det() == 1
    assert all(G[:i, :i].det() > 0 for i in range(1, 9))
    v = (sp.Matrix([[2] + [0] * 7]) * B.inv()).T
    assert all(x.q == 1 for x in v) and (v.T * G * v)[0] == 4
    ambient = sp.diag(G, G, G, G)
    S = sp.zeros(32)
    for i in range(32):
        j = i + 8 if i < 8 else i - 8 if i < 16 else i
        S[j, i] = 1
    U = sp.zeros(32, 24)
    N = sp.zeros(32, 8)
    for i in range(8):
        U[i, i] = U[i + 8, i] = 1
        N[i, i], N[i + 8, i] = 1, -1
    for i in range(16):
        U[i + 16, i + 8] = 1
    assert S * S == sp.eye(32) and S.T * ambient * S == ambient
    assert S * U == U and S * N == -N
    H = U.T * ambient * U
    neg = N.T * ambient * N
    assert H.det() == neg.det() == 256
    x = sp.zeros(32, 1)
    x[1] = 1  # norm-two root in the first E8
    projected = (sp.eye(32) - S) * x / 2
    assert (projected.T * ambient * projected)[0] == 1
    alternatives = []
    for negative_rank in range(9):
        shift_norm = Q(8 - negative_rank, 8)
        assert Q(negative_rank, 16) + shift_norm / 2 == Q(1, 2)
        assert negative_rank + 8 * shift_norm == 8
        alternatives.append({"negative_rank": negative_rank, "minimum_shift_norm_squared": str(shift_norm),
                             "shift_energy": str(shift_norm / 2), "congruence_value": 8})
    save("half_weight.json", {
        "alternatives": alternatives,
        "all_n_from_0_through_8_realized": False,
        "n8_zero_shift_implies": ["trivial fixed-lattice character", "(x,sigma*x) even for every x in L",
                                    "integral norms on both fixed and negative dual lattices"],
        "n8_discriminant_length_candidates": [0, 2, 4, 6, 8],
        "example_scope": "two actual cyclic actions on E8^4, each of rank one, not high-rank violations",
        "e8_gram": [list(map(int, row)) for row in G.tolist()],
        "e8_euclidean_row_basis": [[str(x) for x in row] for row in B.tolist()],
        "toral_example": {"v_in_e8_basis": list(map(int, v)), "v_norm_squared": 4,
                           "shift_in_euclidean_coordinates": [1] + [0] * 7,
                           "coset_minimum_squared_norm": 1, "negative_rank": 0, "rho": "1/2",
                           "integer_odd_sum_coset_minimum": 1, "half_integer_coset_norm_lower_bound": 2},
        "swap_example": {"permutation_columns": [next(j for j in range(32) if S[j, i]) for i in range(32)],
                         "fixed_basis": [list(map(int, row)) for row in U.tolist()],
                         "negative_basis": [list(map(int, row)) for row in N.tolist()],
                         "fixed_determinant": 256, "negative_determinant": 256,
                         "fixed_shift": 0, "negative_rank": 8, "rho": "1/2",
                         "twisted_character_leading_exponent": str(-Q(8, 48) - Q(16, 24)),
                         "D_equals_L": True, "projected_vector": [str(x) for x in projected],
                         "projected_norm_squared": 1},
        "high_rank_exclusion_proved": False
    })


def main():
    assert os.environ.get("CONDA_DEFAULT_ENV") == "instrMCPdev"
    OUT.mkdir(parents=True, exist_ok=True)
    support_certificate()
    saturation_certificate()
    rank_ledger()
    half_weight_certificate()
    save("manifest.json", {
        "python": sys.executable, "conda_environment": os.environ["CONDA_DEFAULT_ENV"],
        "producer_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "verifier_sha256": hashlib.sha256((ROOT / "scripts/verify_round3.py").read_bytes()).hexdigest(),
        "input_sha256": {name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest()
                         for name in ["inputs/K11_REPORT.tex", "inputs/K10_REPORT.tex",
                                      "results/e8_diagonal_double.json"]},
        "completed_exclusions": ["elementary d=6 and c=32: r>=22",
                                  "arbitrary d=6 and c=32: r>=23 (with inherited non-elementary b<=7)",
                                  "triply-even sign-code branch at c=32: r>=26"],
        "c32_closed": False, "general_induction_closed": False, "KILL": False
    })
    print(json.dumps({"status": "CERTIFICATES_WRITTEN", "directory": str(OUT), "c32_closed": False}))


if __name__ == "__main__":
    main()
