#!/usr/bin/env python
"""Exact finite parts of the defect-one proof, starting with (21, 6, 15).

The universal lattice argument is defect_one_certificate.tex. This producer
does not claim to enumerate lattices, glue groups, or complete phase actions.
"""
import hashlib
import itertools
import json
import os
import sys
from collections import Counter
from pathlib import Path

import sympy as sp
from sympy.matrices.normalforms import hermite_normal_form

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/round6"


def binary_rank(rows):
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


def compositions(total, length):
    if length == 1:
        yield (total,)
    else:
        for first in range(total + 1):
            for rest in compositions(total - first, length - 1):
                yield (first,) + rest


def main():
    assert os.environ.get("CONDA_DEFAULT_ENV") == "instrMCPdev"
    OUT.mkdir(exist_ok=True)
    phase_records = []
    histogram = Counter()
    for x in range(64):
        for a in range(64):
            support = [s for s in range(64)
                       if not ((x & s).bit_count() % 2)
                       and not ((a & s).bit_count() % 2)]
            annihilator = [y for y in range(64)
                           if all((y & s).bit_count() % 2 == 0 for s in support)]
            label_rank = binary_rank(annihilator)
            assert label_rank == binary_rank([x, a]) <= 2
            assert set(annihilator) == {0, x, a, x ^ a}
            histogram[label_rank] += 1
            phase_records.append({"x": x, "a": a,
                                  "support_mask": sum(1 << s for s in support),
                                  "annihilator": annihilator,
                                  "odd_label_rank_bound": label_rank})

    overlap = []
    for cells in compositions(32, 4):
        # Ordering: n00, n10, n01, n11 for the two negative signs.
        n00, n10, n01, n11 = cells
        weights = [n10 + n11, n01 + n11, n10 + n01]
        if all(w % 8 == 0 for w in weights):
            assert 2 * n11 == weights[0] + weights[1] - weights[2]
            assert n11 % 4 == 0
            overlap.append({"cells": cells, "weights": weights,
                            "overlap": n11})

    odd_ledger = []
    for t in range(3):
        for odd_rank in range(8, 33, 8):
            for weights in compositions(odd_rank, 1 << t):
                labels = [x for x, w in enumerate(weights) if w]
                if binary_rank(labels) != t:
                    continue
                sign_weights = [sum(w for x, w in enumerate(weights)
                                    if (x & s).bit_count() % 2)
                                for s in range(1, 1 << t)]
                if any(w % 8 for w in sign_weights):
                    continue
                assert all(w >= 8 for w in sign_weights)
                h_even_bound = (32 - odd_rank) // 8
                bound = h_even_bound + t
                assert bound <= 4
                odd_ledger.append({"odd_label_rank": t, "odd_rank": odd_rank,
                                   "character_ranks": weights,
                                   "sign_weights": sign_weights,
                                   "even_character_count_bound": h_even_bound,
                                   "b_bound": bound})

    milgram = []
    for a, b in itertools.product(range(2), repeat=2):
        values = [(x * y + a * x + b * y) % 2
                  for x, y in itertools.product(range(2), repeat=2)]
        gauss_numerator = sum((-1) ** q for q in values)
        assert gauss_numerator in (-2, 2)
        milgram.append({"linear_terms": [a, b], "values": values,
                        "gauss_numerator": gauss_numerator,
                        "gauss_denominator": 2,
                        "signature_mod_8": 0 if gauss_numerator == 2 else 4})

    proof = OUT / "defect_one_certificate.tex"
    certificate = {
        "scope": "c=32, k=15, all negative ranks divisible by eight; arbitrary original character glue and phases",
        "first_tuple_r_b_k_delta": [21, 6, 15, 1],
        "theorem_b_upper_bound": 4,
        "proof_path": str(proof.relative_to(ROOT)),
        "proof_sha256": hashlib.sha256(proof.read_bytes()).hexdigest(),
        "auxiliary_lattice": {"rank": 32, "index_L_over_M": 1 << 17,
                              "determinant": 4,
                              "discriminant": "hyperbolic binary plane",
                              "projection_overlattice_indices": [1, 2]},
        "index_two_mask_pairs": {"allowed": [[0, 0], [1, 1]],
                                 "excluded_by_support": [[0, 1], [1, 0]]},
        "determinant_two_even_lattice_rank_parities": [1],
        "overlap_cases": overlap,
        "phase_bits": 6,
        "phase_cases": phase_records,
        "phase_rank_histogram": dict(sorted(histogram.items())),
        "odd_component_ledger": odd_ledger,
        "milgram_plane_refinements": milgram,
        "universal_steps_certified_by_written_proof": [
            "N is even, determinant four, with integral dual norms",
            "Every half-projection enlargement is integral of index one or two",
            "Index-two enlargement is B invariant",
            "A nontrivial mod-two block action forces even determinant-two eigensublattices",
            "Weighted sign intersections contradict their odd negative rank",
            "Arbitrary original phases normalize on the doubled integral character sum",
            "Exact mixed anomalies restrict to a common multiple of the odd norm parity"
        ],
        "all_lattices_enumerated": False,
        "Lean_formalized": False,
        "KILL": False,
        "conda_environment": os.environ["CONDA_DEFAULT_ENV"],
        "python": sys.executable
    }
    (OUT / "defect_one.json").write_text(json.dumps(certificate, indent=2) + "\n")

    # Scope boundary for tuple 2: an auxiliary lattice, not a type-zero action.
    d4 = sp.Matrix([[2, -1, 0, 0], [-1, 2, -1, -1],
                    [0, -1, 2, 0], [0, -1, 0, 2]])
    block_gram = sp.diag(d4, d4, d4, d4)
    dual = d4.inv()
    glue = sp.Matrix([list(dual.row(0)) * 4, list(dual.row(2)) * 4])
    rows = (2 * sp.eye(16)).col_join(2 * glue)
    assert all(x.q == 1 for x in rows)
    rows = rows.applyfunc(int)
    basis = hermite_normal_form(rows.T).T / 2
    gram = basis * block_gram * basis.T
    assert gram.det() == 16 and all(x.q == 1 for x in gram)
    assert all(gram[i, i] % 2 == 0 for i in range(16))
    inverse = gram.inv()
    assert all(inverse[i, i].q == 1 for i in range(16))
    assert all((2 * x).q == 1 for x in inverse)
    images = []
    for bit in range(2):
        signs = [(-1 if label >> bit & 1 else 1) for label in range(4) for _ in range(4)]
        matrix = basis * sp.diag(*signs) * basis.inv()
        assert all(x.q == 1 for x in matrix)
        images.append(matrix)
    for matrix in images + [images[0] * images[1]]:
        assert matrix * gram * matrix.T == gram
        pi = (sp.eye(16) + matrix) / 2
        assert all(x.q == 1 for x in pi * gram)
        assert (16 - sp.trace(matrix)) // 2 == 8
    character_projections = [basis * sp.diag(*[int(j // 4 == i) for j in range(16)])
                             * basis.inv() for i in range(4)]
    assert all(any(x.q > 1 for x in p * gram * p.T) for p in character_projections)
    encode = lambda matrix: [[str(x) for x in matrix.row(i)] for i in range(matrix.rows)]
    boundary = {
        "tuple_r_b_k_delta": [21, 7, 14, 2], "verdict": "OPEN",
        "excluded_subcase": "integral full character-projection lattice in the rescaled pairing",
        "full_tuple_excluded": False,
        "integral_envelope_bounds": [
            {"j": j, "exceptional_even_factors_at_most": 2-j,
             "effective_label_rank_at_most": j+2, "b_at_most": 4+j}
            for j in range(3)],
        "weighted_first_moment": [
            {"t": t, "nonzero_words": (1 << t)-1,
             "coordinate_occurrences": 1 << (t-1),
             "required_total_weight_multiple_of_eight": 8 if t == 1 else 16}
            for t in range(1, 5)],
        "auxiliary_polar_example": {
            "scope": "rank 16 determinant 16; append two fixed E8 blocks to reach rank 32; no phase action asserted",
            "D4_gram": encode(d4), "D4_dual_representative_rows": [0, 2],
            "glue_rows": encode(glue), "basis_in_D4_4": encode(basis),
            "gram": encode(gram), "image_matrices_row_convention": [encode(s) for s in images],
            "nonidentity_negative_ranks": [8, 8, 8],
            "full_character_projection_integral": False,
            "target_tuple_realized": False},
        "proof_path": "results/round6/tuple_02_boundary.tex",
        "proof_sha256": hashlib.sha256((OUT / "tuple_02_boundary.tex").read_bytes()).hexdigest(),
        "remaining": "nonintegral character envelopes at b=7 and their complete compatible phase systems",
        "KILL": False
    }
    (OUT / "tuple_02_boundary.json").write_text(json.dumps(boundary, indent=2) + "\n")
    print(json.dumps({"phase_cases": len(phase_records),
                      "phase_rank_histogram": dict(histogram),
                      "overlap_cases": len(overlap),
                      "odd_component_cases": len(odd_ledger), "b_bound": 4}))


if __name__ == "__main__":
    main()
