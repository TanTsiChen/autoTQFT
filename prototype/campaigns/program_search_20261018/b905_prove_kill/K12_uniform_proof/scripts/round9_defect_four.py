#!/usr/bin/env python
"""Finite subcase certificates for the next ordered tuple; NOT a closure."""
import hashlib
import itertools
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/round9"


def rank(rows):
    pivots = {}
    for row in rows:
        while row:
            j = row.bit_length()-1
            if j not in pivots:
                pivots[j] = row
                break
            row ^= pivots[j]
    return len(pivots)


def main():
    assert os.environ.get("CONDA_DEFAULT_ENV") == "instrMCPdev"
    phase = []
    for x, ell in itertools.product(range(16), repeat=2):
        mu = [int(not ((x & s).bit_count() % 2)) * ((ell & s).bit_count() % 2) for s in range(16)]
        kernel = [s for s in range(16) if (ell & s).bit_count() % 2 == 0]
        assert all(mu[s] == 0 for s in kernel)
        phase.append({"x": x, "ell": ell, "mu": mu, "zero_hyperplane": kernel})
    budgets = []
    for delta in (4, 5):
        for j in range(delta+1):
            for n in range(0, 33, 8):
                upper = (32-n)//8 + min(delta+j, 5*n//16)
                exceptional = upper == 10
                if exceptional:
                    assert (delta, j, n) == (5, 5, 32)
                budgets.append({"delta": delta, "index_exponent": j, "collected_rank": n,
                                "raw_image_bound": upper, "compression_equality_excluded": exceptional,
                                "final_image_bound": 9 if exceptional else upper})
    polar = []
    for mask in range(32):
        if mask.bit_count() % 2 == 0:
            continue
        rows = [0]*10
        for i in range(5):
            if mask >> i & 1:
                rows[2*i] = 1 << (2*i+1)
                rows[2*i+1] = 1 << (2*i)
        polar.append({"column_subset": mask, "polar_rows": rows, "polar_rank": rank(rows)})
        assert rank(rows) == 2*mask.bit_count()
    matrices = []
    edges = list(itertools.combinations(range(4), 2))
    for mask in range(64):
        rows = [0]*4
        for i, (a, b) in enumerate(edges):
            if mask >> i & 1:
                rows[a] |= 1 << b
                rows[b] |= 1 << a
        matrices.append({"code": mask, "rows": rows, "rank": rank(rows)})
    assert [sum(m["rank"] == r for m in matrices) for r in (0, 2, 4)] == [1, 35, 28]
    partitions = [{"index": 2**j, "determinants": [4**i, 4**(4-j-i)],
                   "excluded_in_both_parities": j == 1 and i == 0}
                  for j in range(1, 5) for i in range((4-j)//2+1)]
    proof = OUT / "tuple_04_boundary.tex"
    data = {"tuple": [21, 9, 12, 4], "verdict": "OPEN", "full_exclusion": False,
            "KILL": False, "new_Lean_formalization": False,
            "proof_path": str(proof.relative_to(ROOT)), "proof_sha256": hashlib.sha256(proof.read_bytes()).hexdigest(),
            "even_phase_line": phase, "integral_envelope_budgets": budgets,
            "five_column_polar_ranks": polar, "cut_partitions": partitions,
            "matrix_relaxation": {"scope": "Necessary binary conditions only; no lattice or phases.",
                "H": [0]*4, "Q": [0]*16, "characteristic_coefficient": 1,
                "matrices": matrices, "quotient_rank": 6, "is_complete_action": False}}
    (OUT / "tuple_04_boundary.json").write_text(json.dumps(data, indent=2) + "\n")
    print(json.dumps({"phase_lines": 256, "budget_rows": len(budgets), "cut_partitions": len(partitions),
                      "binary_quotient_rank": 6, "tuple_verdict": "OPEN"}))


if __name__ == "__main__":
    main()
