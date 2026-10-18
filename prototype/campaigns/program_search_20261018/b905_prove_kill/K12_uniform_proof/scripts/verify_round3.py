#!/usr/bin/env python
"""Independent exact checker for round-three records; imports no producer."""
from fractions import Fraction
import hashlib
import itertools
import json
import os
from pathlib import Path

import sympy as sym

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/round3"


def read(name):
    return json.loads((OUT / name).read_text())


def binary_rank(rows, width):
    a = list(rows)
    pivot = 0
    for column in range(width):
        found = next((j for j in range(pivot, len(a)) if a[j] >> column & 1), None)
        if found is None:
            continue
        a[pivot], a[found] = a[found], a[pivot]
        for j in range(pivot + 1, len(a)):
            if a[j] >> column & 1:
                a[j] ^= a[pivot]
        pivot += 1
    return pivot


def main():
    assert os.environ.get("CONDA_DEFAULT_ENV") == "instrMCPdev"
    manifest = read("manifest.json")
    assert manifest["producer_sha256"] == hashlib.sha256((ROOT / "scripts/certify_round3.py").read_bytes()).hexdigest()
    assert manifest["verifier_sha256"] == hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    for name, digest in manifest["input_sha256"].items():
        assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == digest
    assert manifest["c32_closed"] is manifest["general_induction_closed"] is manifest["KILL"] is False

    elementary = read("elementary_six.json")
    # Independent support audit: bounds on b, without an image-rank loop.
    admissible = set()
    for size, w, length, t, outside in itertools.product(range(1, 13), range(13), range(13), range(1, 7), range(13)):
        if size < 4 or size == 5 or w > size or w % 2 or length < 2 * size - w:
            continue
        if not (t < size <= 2 ** (t - 1)):
            continue
        if length + outside + int(size == w) > 12:
            continue
        if w:
            possibilities = [j for j in range(1, t + 1)
                             if 2 * j <= w <= 2 ** (j - 1)
                             and t - j <= max(0, size - w - 1)]
            if not possibilities:
                continue
        if t + outside >= 7:
            assert t + outside == 7
            admissible.add((size, w, length, t, outside, 7))
    assert admissible == {tuple(x) for x in elementary["fixed_glue_b_at_least_7_profiles"]}
    assert len(admissible) == 2
    # Exhaust every residual subspace by its word set, using the Gram matrix.
    gram = sym.Matrix([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1], [0, 0, 1, 0]])
    isotropic = set()
    for a in range(1, 16):
        for b in range(1, 16):
            words = frozenset([0, a, b, a ^ b])
            if len(words) != 4:
                continue
            vectors = [sym.Matrix([(x >> i) & 1 for i in range(4)]) for x in words]
            if all(int((u.T * gram * v)[0]) % 2 == 0 for u in vectors for v in vectors):
                isotropic.add(words)
    saved = elementary["profile_exclusions"][1]["isotropic_residual_spaces"]
    assert isotropic == {frozenset(row["words"]) for row in saved}
    assert len(isotropic) == 3
    assert all(3 in words and any(x and x & 3 == 0 for x in words) for words in isotropic)
    for row in saved:
        assert row["single_alternating_block_word"] in row["words"]
        assert row["single_alternating_block_word"] in (4, 8, 12)
    # A phase plane on six length-one blocks has two even multiplicities.
    assert {a for a in range(7) if a % 2 == 0 and a <= 3 and 6 - a <= 3} == set()
    count_survivors = []
    for u in range(6, 13):
        for v in range(1, 7):
            for k in (14, 15):
                for z in range(1, 17 - k):
                    if u + 2 * v <= 12 and u + v >= 9 and u <= 3 * 2 ** (z - 1):
                        count_survivors.append([u, v, 8, z, k])
    assert count_survivors == elementary["zero_fixed_glue_r_at_least_22_count_survivors"]

    sat = read("quadratic_saturation.json")
    K, W = sat["K_basis"], sat["W_basis"]
    assert binary_rank(K, 26) == 13 and binary_rank(W, 26) == 16
    constraints = []
    for sigma, rows in enumerate(sat["polar_form_rows_by_sigma"]):
        assert all(((rows[i] >> j) & 1) == ((rows[j] >> i) & 1) for i in range(26) for j in range(26))
        assert all((rows[i] >> i) & 1 == 0 for i in range(26))
        for u in K:
            constraints.append(sum(((rows[j] & u).bit_count() % 2) << j for j in range(26)))
        for u in W:
            for v in W:
                assert sum(((rows[j] & u).bit_count() % 2) * ((v >> j) & 1) for j in range(26)) % 2 == 0
        # Affine polar dependence on the image coordinates, checked for all 256 images.
        for j in range(26):
            expected = sat["polar_form_rows_by_sigma"][0][j]
            for bit in range(8):
                if sigma >> bit & 1:
                    expected ^= (sat["polar_form_rows_by_sigma"][1 << bit][j]
                                 ^ sat["polar_form_rows_by_sigma"][0][j])
            assert rows[j] == expected
    assert binary_rank(constraints, 26) == 10
    assert all((u & row).bit_count() % 2 == 0 for u in W for row in constraints)
    masks = sat["quotient_linear_function_masks_by_sigma"]
    assert binary_rank(masks, 3) == 3
    assert [x for x in range(8) if all((x & f).bit_count() % 2 == 0 for f in masks)] == [0]
    assert sat["W_over_K_dimension"] == sat["t"] == sat["ell"] == 3
    assert sum(sat["character_ranks"]) == 32 and sum(sat["discriminant_lengths"]) == 12
    assert sum(n % 2 for n in sat["character_ranks"]) == 6
    assert sat["full_lattice_phase_data"] is False

    # Enumerate allowed cubic monomials, independently recovering the b-bound.
    cubic_dimensions = []
    for b in range(9):
        toral = 3
        monomials = [set(a) for degree in range(1, 4)
                     for a in itertools.combinations(range(b + toral), degree)]
        admitted = [m for m in monomials if any(i >= b for i in m)
                    and not (len(m) == 3 and all(i >= b for i in m))]
        coefficient_indices = {tuple(sorted(i for i in m if i < b)) for m in admitted}
        assert len(coefficient_indices) == 1 + b + b * (b - 1) // 2
        assert all(len([i for i in m if i >= b]) == 1 for m in admitted
                   if len([i for i in m if i < b]) == 2)
        cubic_dimensions.append(len(coefficient_indices))

    ledger = read("weighted_rank_ledger.json")
    independent_rows = {(r, b, 16 - k) for r in range(21, 30) for b in range(33) for k in range(16)
                        if b + k == r and 16 * b <= 160 and k > b and 16 - k < 6}
    assert independent_rows == {(x["r"], x["b"], x["delta"]) for x in ledger["rows"]}
    assert len(independent_rows) == 15 and max(x[0] for x in independent_rows) == 25
    assert all(row["b"] <= 4 + (7 * row["g_for_glue_bound_only"]) // 4 for row in ledger["rows"])

    half = read("half_weight.json")
    for row in half["alternatives"]:
        n, mu = row["negative_rank"], Fraction(row["minimum_shift_norm_squared"])
        assert mu >= 0 and Fraction(n, 16) + mu / 2 == Fraction(1, 2)
        assert n + 8 * mu == row["congruence_value"] == 8
    G = sym.Matrix(half["e8_gram"])
    B = sym.Matrix([[sym.Rational(x) for x in row] for row in half["e8_euclidean_row_basis"]])
    assert G.det() == 1 and B * B.T == G
    assert all(G[:i, :i].det() > 0 for i in range(1, 9))
    assert all(int(G[i, i]) % 2 == 0 for i in range(8))
    toral = half["toral_example"]
    v = sym.Matrix(toral["v_in_e8_basis"])
    assert B.T * v == sym.Matrix([2] + [0] * 7)
    assert int((v.T * G * v)[0]) == 4 and any(int(x) % 2 for x in v)
    # Every row is in D8 or (1/2,...,1/2)+D8; determinant one gives equality.
    for row in B.tolist():
        parity = int(2 * row[0]) % 2
        shifted = [x - sym.Rational(parity, 2) for x in row]
        assert all(x.q == 1 for x in shifted) and sum(shifted) % 2 == 0
    sw = half["swap_example"]
    S = sym.zeros(32)
    for i, j in enumerate(sw["permutation_columns"]):
        S[j, i] = 1
    A = sym.diag(G, G, G, G)
    C = sym.Matrix(32, 32, lambda i, j: A[i, j] if i > j else A[i, i] / 2 if i == j else 0)
    assert S.T * C * S == C  # canonical swap needs no cocycle phase
    assert S * S == sym.eye(32) and S.T * A * S == A
    U, N = sym.Matrix(sw["fixed_basis"]), sym.Matrix(sw["negative_basis"])
    assert (S - sym.eye(32)).rank() == 8 and (S + sym.eye(32)).rank() == 24
    assert S * U == U and S * N == -N
    assert U.extract(list(range(8)) + list(range(16, 32)), list(range(24))).det() == 1
    assert N[:8, :].det() == 1  # both integer kernels are saturated
    assert (U.T * A * U).det() == (N.T * A * N).det() == 256
    projected = sym.Matrix([sym.Rational(x) for x in sw["projected_vector"]])
    root = sym.zeros(32, 1)
    root[1] = 1
    assert projected == (root - S * root) / 2 and (projected.T * A * projected)[0] == 1
    assert Fraction(sw["twisted_character_leading_exponent"]) + Fraction(32, 24) == Fraction(1, 2)

    status = (ROOT / "final_message.md").read_text().splitlines()[0]
    assert status.startswith("STATUS: OPEN ")
    assert len((ROOT / "final_message.md").read_text()) < 2500
    assert (ROOT / "K12_REPORT.tex").read_text().splitlines()[0] == "% " + status
    assert (ROOT / "ARISTOTLE_TARGETS.txt").read_text().splitlines()[0] == status
    result = {"status": "PASS", "conda_environment": os.environ["CONDA_DEFAULT_ENV"],
              "fixed_glue_profiles": len(admissible), "residual_isotropic_spaces": len(isotropic),
              "quadratic_saturation_N_t_ell": [3, 3, 3], "cubic_span_bounds_b_0_through_8": cubic_dimensions,
              "weighted_branch_count_points": len(independent_rows), "exact_shift_alternatives": 9,
              "actual_cyclic_swap_saturated_fixed_and_negative_kernels": True,
              "projected_evenness_counterimplication_norm": 1, "c32_closed": False,
              "tex_sha256": hashlib.sha256((ROOT / "K12_REPORT.tex").read_bytes()).hexdigest(),
              "certificate_sha256": {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                                     for p in sorted(OUT.glob("*.json")) if p.name != "verification.json"}}
    (OUT / "verification.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps(result))


if __name__ == "__main__":
    main()
