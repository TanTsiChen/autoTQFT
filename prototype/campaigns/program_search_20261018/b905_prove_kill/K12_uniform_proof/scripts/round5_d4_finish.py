#!/usr/bin/env python
"""Strengthen the D4^8 screen using all mixed polar forms on toral radicals."""
import json
import os
from collections import Counter
from pathlib import Path

import numpy as np
import sympy as sp

from round4_explore import linear_solve, rank
from round4_weighted_radicals import combine, singular_dimension
from round4_weighted_search import binary_rows, np_integer, qeval

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/round5"


def main():
    assert os.environ.get("CONDA_DEFAULT_ENV") == "instrMCPdev"
    data = json.loads((OUT / "d4_screen.json").read_text())
    records = []
    for model in data["models"]:
        if model["graph_representative"] == 0:
            continue  # D32+, covered by the inherited all-phase theorem.
        E = sp.Matrix(model["euclidean_basis"])
        G = np_integer(E * E.T)
        singles = [np.array(S, dtype=np.int64) for S in model["single_block_signs"]]
        for trial in model["trials"]:
            F = trial["toral_screen"]["F_basis"]
            if len(F) == 24:
                continue  # The uniform zero-fixed-glue proof applies.
            V = np.array([[(f >> j) & 1 for f in F] for j in range(32)], dtype=np.int64)
            forms = [binary_rows(V.T @ G @ V)]
            for row in trial["image_basis"]:
                S = np.eye(32, dtype=np.int64)
                for j in range(8):
                    if row >> j & 1:
                        S = S @ singles[j]
                P = (np.eye(32, dtype=np.int64) + S) @ V
                assert np.all(P % 2 == 0)
                P //= 2
                forms.append(binary_rows(P.T @ G @ P))
            q = lambda x: qeval(G, combine(F, x))
            R = linear_solve([(r, 0) for r in forms[0]], len(F))[1]
            assert not any(q(x) for x in R)
            target = 21 - trial["b"]
            required = target - rank(forms[0]) // 2
            assert len(R) - required == 1
            tests = []
            for mask in range(1, 1 << len(R)):
                T = [combine(R, t) for t in linear_solve([(mask, 0)], len(R))[1]]
                W = linear_solve([(combine(f, t), 0) for f in forms for t in T], len(F))[1]
                witt = singular_dimension(W, forms[0], q)
                tests.append({"hyperplane_mask": mask, "witt_index": witt})
            rec = {"graph_representative": model["graph_representative"],
                   "checks": trial["checks"], "F_basis": F, "forms": forms,
                   "R_basis": R, "target_k": target, "tests": tests,
                   "excluded": all(t["witt_index"] < target for t in tests)}
            records.append(rec)
            print(json.dumps({"graph": rec["graph_representative"], "checks": rec["checks"],
                              "counts": dict(Counter(t["witt_index"] for t in tests))}), flush=True)
    (OUT / "d4_fixed_glue.json").write_text(json.dumps({"models": records}) + "\n")


if __name__ == "__main__":
    main()
