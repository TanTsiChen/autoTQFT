#!/usr/bin/env python
"""Independent audit of the exact finite parts of the round-six proof.

No producer imports. Uses truth tables, explicit subspaces, and independent
loops rather than the producer's composition enumeration and row reduction.
The universal lattice proof is a written certificate, not a claimed Lean build.
"""
import hashlib
import itertools
import json
import os
import sys
from collections import Counter
from pathlib import Path

import sympy as sp

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/round6"


def span(vectors):
    space = {0}
    for x in vectors:
        space |= {a ^ x for a in tuple(space)}
    return space


def main():
    assert os.environ.get("CONDA_DEFAULT_ENV") == "instrMCPdev"
    path = OUT / "defect_one.json"
    data = json.loads(path.read_text())
    proof = ROOT / data["proof_path"]
    assert hashlib.sha256(proof.read_bytes()).hexdigest() == data["proof_sha256"]
    assert data["auxiliary_lattice"]["determinant"] == (1 << 17) ** 2 // (1 << 32) == 4
    assert [i for i in range(1, 5) if 4 % (i * i) == 0] == [1, 2]

    phase_cases = {(row["x"], row["a"]): row for row in data["phase_cases"]}
    assert len(phase_cases) == 64 ** 2
    histogram = Counter()
    dot_table = [[(x & y).bit_count() % 2 for y in range(64)] for x in range(64)]
    for x, a in itertools.product(range(64), repeat=2):
        row = phase_cases[x, a]
        # Expanded polynomial 1+x+a+xa, independent of the kernel construction.
        table = [1 ^ dot_table[x][s] ^ dot_table[a][s]
                 ^ (dot_table[x][s] & dot_table[a][s]) for s in range(64)]
        support = {s for s, val in enumerate(table) if val}
        assert 0 in support
        assert sum(1 << s for s in support) == row["support_mask"]
        annihilator = {z for z in range(64)
                       if not any(dot_table[z][s] for s in support)}
        assert annihilator == span([x, a]) == set(row["annihilator"])
        assert len(annihilator) in (1, 2, 4)
        rank = len(annihilator).bit_length() - 1
        assert rank == row["odd_label_rank_bound"] <= 2
        assert len(support) * len(annihilator) == 64
        histogram[rank] += 1
    assert {str(k): v for k, v in histogram.items()} == data["phase_rank_histogram"]

    overlaps = {}
    # Invert the three sign weights to derive the four joint dimensions.
    for w_s, w_t, w_st in itertools.product(range(0, 33, 8), repeat=3):
        n11 = (w_s + w_t - w_st) // 2
        n10, n01 = w_s - n11, w_t - n11
        n00 = 32 - n10 - n01 - n11
        if min(n00, n10, n01, n11) < 0:
            continue
        assert n11 % 4 == 0
        overlaps[n00, n10, n01, n11] = [w_s, w_t, w_st]
    recorded = {tuple(r["cells"]): r["weights"] for r in data["overlap_cases"]}
    assert recorded == overlaps
    assert all(r["overlap"] == r["cells"][3] for r in data["overlap_cases"])
    assert set(range(0, 33, 4)).isdisjoint(set(range(1, 33, 2)))

    expected_odd = {}
    for t in range(3):
        for weights in itertools.product(range(33), repeat=1 << t):
            n_o = sum(weights)
            if n_o not in (8, 16, 24, 32):
                continue
            labels = [x for x, w in enumerate(weights) if w]
            if len(span(labels)) != 1 << t:
                continue
            sign_weights = [sum(weights[x] for x in range(1 << t)
                                if (x & s).bit_count() % 2)
                            for s in range(1, 1 << t)]
            if any(w % 8 for w in sign_weights):
                continue
            assert all(w >= 8 for w in sign_weights)
            assert n_o >= 8 * t
            assert t + (32 - n_o) // 8 <= 4
            expected_odd[t, weights] = sign_weights
    recorded_odd = {(r["odd_label_rank"], tuple(r["character_ranks"])): r
                    for r in data["odd_component_ledger"]}
    assert expected_odd.keys() == recorded_odd.keys()
    for (t, weights), values in expected_odd.items():
        row = recorded_odd[t, weights]
        assert row["odd_rank"] == sum(weights)
        assert row["sign_weights"] == values
        assert row["even_character_count_bound"] == (32 - sum(weights)) // 8
        assert row["b_bound"] == t + (32 - sum(weights)) // 8

    for row in data["milgram_plane_refinements"]:
        a, b = row["linear_terms"]
        values = [0, b, a, a ^ b ^ 1]
        assert row["values"] == values
        gauss = values.count(0) - values.count(1)
        assert row["gauss_numerator"] == gauss
        assert row["gauss_denominator"] == 2
        assert row["signature_mod_8"] == (4 if a == b == 1 else 0)

    boundary_path = OUT / "tuple_02_boundary.json"
    boundary = json.loads(boundary_path.read_text())
    assert boundary["verdict"] == "OPEN" and not boundary["full_tuple_excluded"]
    assert hashlib.sha256((ROOT / boundary["proof_path"]).read_bytes()).hexdigest() == boundary["proof_sha256"]
    for row in boundary["weighted_first_moment"]:
        t = row["t"]
        possible = [n for n in range(0, 33, 8)
                    if (1 << (t-1)) * n >= 8 * ((1 << t)-1)]
        assert min(possible) == row["required_total_weight_multiple_of_eight"]
    for row in boundary["integral_envelope_bounds"]:
        j = row["j"]
        bounds = [4]
        for t in range(1, j+3):
            n = next(n for n in range(0, 33, 8)
                     if (1 << (t-1)) * n >= 8 * ((1 << t)-1))
            bounds.append((32-n)//8 + t)
        assert max(bounds) == row["b_at_most"] == 4+j
    aux = boundary["auxiliary_polar_example"]
    decode = lambda rows: sp.Matrix([[sp.Rational(x) for x in row] for row in rows])
    d4, basis, gram = map(decode, [aux["D4_gram"], aux["basis_in_D4_4"], aux["gram"]])
    assert d4.det() == 4
    assert all(d4[:i, :i].det() > 0 for i in range(1, 5))
    block = sp.diag(*[d4]*4)
    assert gram == basis * block * basis.T and gram.det() == 16
    assert all(x.q == 1 for x in gram)
    assert all(gram[i, i] % 2 == 0 for i in range(16))
    inv = gram.inv()
    assert all(inv[i, i].q == 1 for i in range(16))
    assert all((2*x).q == 1 for x in inv)
    # Verify the lattice is exactly the diagonal glue, rather than trusting HNF.
    candidates = sp.eye(16).col_join(decode(aux["glue_rows"]))
    assert all(x.q == 1 for x in candidates * basis.inv())
    assert abs(basis.det()) == sp.Rational(1, 4)
    dual = d4.inv()
    assert dual[0, 0] == dual[2, 2] == 1 and dual[0, 2] == sp.Rational(1, 2)
    actions = [decode(rows) for rows in aux["image_matrices_row_convention"]]
    assert actions[0] * actions[1] == actions[1] * actions[0]
    for mask in range(4):
        s = sp.eye(16)
        for bit in range(2):
            if mask >> bit & 1:
                s = s * actions[bit]
        assert all(x.q == 1 for x in s) and s*s == sp.eye(16)
        assert s * gram * s.T == gram
        assert all(x.q == 1 for x in ((sp.eye(16)+s)/2) * gram)
        assert sp.trace(s) == (16 if mask == 0 else 0)
    nonintegral = []
    for label in range(4):
        projector = sp.eye(16)
        for bit in range(2):
            projector = projector * (sp.eye(16) + (-1 if label >> bit & 1 else 1) * actions[bit]) / 2
        projected_gram = projector * gram * projector.T
        bad = next(((i, j, str(projected_gram[i, j])) for i in range(16) for j in range(16)
                    if projected_gram[i, j].q > 1), None)
        assert bad is not None
        nonintegral.append(bad)

    result = {"passed": True, "conda_environment": os.environ["CONDA_DEFAULT_ENV"],
              "python": sys.executable, "phase_pairs": len(phase_cases),
              "overlap_patterns": len(overlaps), "odd_component_patterns": len(expected_odd),
              "theorem_b_bound": data["theorem_b_upper_bound"],
              "proof_kind": "exact written lattice proof plus independently checked finite identities",
              "genus_enumeration_claimed": False, "Lean_formalized": False,
              "certificate_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
              "proof_sha256": data["proof_sha256"],
              "tuple_02_boundary_sha256": hashlib.sha256(boundary_path.read_bytes()).hexdigest(),
              "tuple_02_status": "OPEN", "nonintegral_projection_entries": nonintegral,
              "KILL": False}
    (OUT / "verification.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result))


if __name__ == "__main__":
    main()
