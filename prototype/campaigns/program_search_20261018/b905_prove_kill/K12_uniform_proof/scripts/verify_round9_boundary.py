#!/usr/bin/env python
"""Independent verifier of the determinant-256 partial results."""
import hashlib
import itertools
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/round9"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def binary_rank(matrix):
    rows = [list(r) for r in matrix]
    p = 0
    for j in range(len(rows[0]) if rows else 0):
        pivot = next((k for k in range(p, len(rows)) if rows[k][j]), None)
        if pivot is None:
            continue
        rows[p], rows[pivot] = rows[pivot], rows[p]
        for k in range(len(rows)):
            if k != p and rows[k][j]:
                rows[k] = [a ^ b for a, b in zip(rows[k], rows[p])]
        p += 1
    return p


def main():
    assert os.environ.get("CONDA_DEFAULT_ENV") == "instrMCPdev"
    data = json.loads((OUT / "tuple_04_boundary.json").read_text())
    assert data["verdict"] == "OPEN" and not data["full_exclusion"]
    assert data["proof_sha256"] == sha(ROOT / data["proof_path"])
    seen = set()
    for rec in data["even_phase_line"]:
        x, ell = rec["x"], rec["ell"]
        assert (x, ell) not in seen
        seen.add((x, ell))
        zero = []
        for s in range(16):
            a = sum((x >> j & 1)*(s >> j & 1) for j in range(4)) % 2
            b = sum((ell >> j & 1)*(s >> j & 1) for j in range(4)) % 2
            # ANF evaluation, rather than the producer's factored evaluation.
            assert rec["mu"][s] == b ^ (a*b)
            if b == 0:
                zero.append(s)
                assert rec["mu"][s] == 0
        assert zero == rec["zero_hyperplane"] and len(zero) in (8, 16)
    assert len(seen) == 256
    seen = set()
    for rec in data["integral_envelope_budgets"]:
        d, j, n = rec["delta"], rec["index_exponent"], rec["collected_rank"]
        seen.add((d, j, n))
        feasible_t = [t for t in range(11) if t <= d+j and 16*t <= 5*n]
        bound = max(t + (32-n)//8 for t in feasible_t)
        assert bound == rec["raw_image_bound"]
        exceptional = (d, j, n) == (5, 5, 32)
        assert rec["compression_equality_excluded"] == exceptional
        assert rec["final_image_bound"] == (9 if exceptional else bound)
        assert rec["final_image_bound"] <= (8 if d == 4 else 9)
    assert seen == {(d, j, n) for d in (4, 5) for j in range(d+1) for n in range(0, 33, 8)}
    for rec in data["five_column_polar_ranks"]:
        mask = rec["column_subset"]
        def F(v):
            return sum((1 ^ (v >> (2*i) & 1))*(1 ^ (v >> (2*i+1) & 1))
                       for i in range(5) if mask >> i & 1) % 2
        polar = [[F((1 << i) ^ (1 << j)) ^ F(1 << i) ^ F(1 << j) ^ F(0)
                  for j in range(10)] for i in range(10)]
        assert [sum(v << j for j, v in enumerate(row)) for row in polar] == rec["polar_rows"]
        assert binary_rank(polar) == rec["polar_rank"] == 2*mask.bit_count()
        if mask.bit_count() >= 3:
            assert rec["polar_rank"] > 2
    partitions = data["cut_partitions"]
    expected = [(2**j, 4**i, 4**(4-j-i)) for j in range(1, 5) for i in range((4-j)//2+1)]
    assert [(p["index"], *p["determinants"]) for p in partitions] == expected
    assert len(partitions) == 6
    for p in partitions:
        assert p["index"]**2 * p["determinants"][0]*p["determinants"][1] == 256
        assert p["excluded_in_both_parities"] == (p["index"] == 2 and p["determinants"] == [1, 64])
    relaxation = data["matrix_relaxation"]
    assert not relaxation["is_complete_action"] and relaxation["Q"] == [0]*16
    mats = {}
    for rec in relaxation["matrices"]:
        A = tuple(tuple(row >> j & 1 for j in range(4)) for row in rec["rows"])
        assert all(A[i][j] == A[j][i] for i, j in itertools.product(range(4), repeat=2))
        assert all(A[i][i] == 0 for i in range(4))
        assert binary_rank(A) == rec["rank"] and rec["rank"] % 2 == 0
        for u in itertools.product((0, 1), repeat=4):
            assert sum(u[i]*A[i][j]*u[j] for i, j in itertools.product(range(4), repeat=2)) % 2 == 0
        mats[A] = rec["rank"]
    assert len(mats) == 64 and [list(mats.values()).count(r) for r in (0, 2, 4)] == [1, 35, 28]
    for A, B in itertools.product(mats, repeat=2):
        assert tuple(tuple(a ^ b for a, b in zip(r, s)) for r, s in zip(A, B)) in mats
    result = {"passed": True, "conda_environment": os.environ["CONDA_DEFAULT_ENV"],
              "proof_sha256": data["proof_sha256"], "certificate_sha256": sha(OUT / "tuple_04_boundary.json"),
              "verifier_sha256": sha(Path(__file__)), "tuple_verdict": "OPEN", "full_exclusion": False,
              "counts": {"phase_line_values": 4096, "integral_budget_rows": 55,
                         "odd_sums_of_five_columns": 16, "determinant_partitions": 6,
                         "binary_matrices": 64, "binary_products": 4096},
              "scope": "Partial cut exclusions and a necessary-condition relaxation; no realized action."}
    (OUT / "boundary_verification.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result))


if __name__ == "__main__":
    main()
