#!/usr/bin/env python
"""Complete toral-kernel screen on neighbours surviving individual polar tests."""
import itertools
import json
import os
from collections import Counter
from pathlib import Path

import numpy as np
import sympy as sp

from round4_explore import linear_solve, rank, span
from round4_weighted_search import binary_rows, np_integer, qeval

ROOT = Path(__file__).resolve().parents[1]


def combine(rows, x):
    value = 0
    for j, r in enumerate(rows):
        if x >> j & 1:
            value ^= r
    return value


def singular_dimension(rows, form, q):
    pending = rows[:]
    radical = []
    pairs = arf = 0
    def pair(x, y):
        return (combine(form, x) & y).bit_count() % 2
    while pending:
        a = pending.pop()
        j = next((j for j, b in enumerate(pending) if pair(a, b)), None)
        if j is None:
            radical.append(a)
        else:
            b = pending.pop(j)
            pairs += 1
            arf ^= q(a) & q(b)
            pending = [x ^ (a if pair(b, x) else 0) ^ (b if pair(a, x) else 0) for x in pending]
    return len(radical) + pairs - (1 if any(q(x) for x in radical) else arf)


def main():
    assert os.environ.get("CONDA_DEFAULT_ENV") == "instrMCPdev"
    data = json.loads((ROOT / "results/round4/weighted_search.json").read_text())
    records = []
    for seed in data["seeds"]:
        E = sp.Matrix(seed["euclidean_basis"])
        G = E * E.T * sp.Rational(seed["inner_product_scale"])
        Ei = E.inv()
        for trial in seed["trials"]:
            for neighbour in trial["neighbours"]:
                if neighbour["toral_screen"]["rank21_excluded"]:
                    continue
                P = sp.Matrix(neighbour["basis"])
                Pi = P.inv()
                H = np_integer(P.T * G * P)
                Ss = [np_integer(Pi * (E * sp.diag(*[-1 if w >> j & 1 else 1 for j in range(32)]) * Ei).T * P)
                      for w in trial["code_basis_masks"]]
                F = neighbour["toral_screen"]["F_basis"]
                V = np.array([[(f >> j) & 1 for f in F] for j in range(32)], dtype=np.int64)
                fdim = len(F)
                forms = [binary_rows(V.T @ H @ V)]
                for S in Ss:
                    W = (np.eye(32, dtype=np.int64) + S) @ V
                    assert np.all(W % 2 == 0)
                    W //= 2
                    forms.append(binary_rows(W.T @ H @ W))
                q = lambda x: qeval(H, combine(F, x))
                R = linear_solve([(r, 0) for r in forms[0]], fdim)[1]
                odd = next((r for r in R if q(r)), None)
                R0 = ([r ^ (odd if q(r) else 0) for r in R if r != odd] if odd else R)
                target = 21 - trial["b"]
                required = target - rank(forms[0]) // 2
                codim = len(R0) - required
                assert codim in (0, 1)
                subspaces = [(0, R0)] if codim == 0 else [
                    (a, [combine(R0, x) for x in linear_solve([(a, 0)], len(R0))[1]])
                    for a in range(1, 1 << len(R0))]
                tests = []
                for mask, T in subspaces:
                    equations = [(combine(form, t), 0) for t in T for form in forms]
                    W = linear_solve(equations, fdim)[1]
                    kw = singular_dimension(W, forms[0], q)
                    tests.append({"hyperplane_mask": mask, "common_orthogonal_dimension": len(W),
                                  "toral_witt_index": kw, "excluded": kw < target})
                rec = {"seed": seed["seed"], "b": trial["b"], "singular_residue": neighbour["singular_residue"],
                       "target_k": target, "F_basis": F, "forms": forms, "radical_basis": R,
                       "singular_radical_basis": R0, "required_intersection_dimension": required,
                       "tests": tests, "all_excluded": all(t["excluded"] for t in tests)}
                records.append(rec)
                print(json.dumps({k: v for k, v in rec.items() if k not in ("tests", "forms", "F_basis", "radical_basis", "singular_radical_basis")}), flush=True)
                print(Counter(t["toral_witt_index"] for t in tests), flush=True)
    (ROOT / "results/round4/weighted_radical_screen.json").write_text(json.dumps({"models": records,
        "scope": "the three retained neighbour images only", "all_models_excluded": all(r["all_excluded"] for r in records)}, indent=2) + "\n")


if __name__ == "__main__":
    main()
