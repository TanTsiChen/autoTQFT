#!/usr/bin/env python
"""Unit-independent obstruction for the non-elementary d=6 rank-22 target.

The exhaustive form screen is retained as exploratory data.  This smaller
certificate uses integral carrier matrices and odd norm-two-scale lines;
it proves the obstruction for all local units without enumerating them.
"""
import itertools
import json
import os
from functools import reduce
from pathlib import Path

import sympy as sp

from round4_explore import rank, span
from round4_nonel import annihilator_basis, beta, carrier, lagrangians

ROOT = Path(__file__).resolve().parents[1]


def independent_with_sources(rows):
    chosen, sources = [], []
    for source, row in enumerate(rows):
        if rank(chosen + [row]) > len(chosen):
            chosen.append(row)
            sources.append(source)
    return chosen, sources


def main():
    assert os.environ.get("CONDA_DEFAULT_ENV") == "instrMCPdev"
    records = []
    for w, P in lagrangians():
        for c in range(64):
            if c != min(c ^ x for x in w):
                continue
            single = next((x for x in w if x and x & 15 == 0 and beta(c, x) == 0), None)
            if single is not None:
                records.append({"P": P, "c": c, "single_character_glue": single})
                continue
            T = carrier(P, c)
            Ti = T.inv()
            residues = [sum((int(Ti[i, j]) % 2) << i for i in range(10)) for j in range(4, 8)]
            tests = []
            for inner, alt in itertools.product((0, 1, 3), (0, 1)):
                checks = [15, 768, inner | 240 | (alt << 8)]
                B = annihilator_basis(checks, 10)
                S = [Ti * sp.diag(*[-1 if b >> i & 1 else 1 for i in range(10)]) * T for b in B]
                assert all(x.q == 1 for s in S for x in s)
                rows = [sum((int(s[i, j] - int(i == j)) % 2) << i for i in range(10))
                        for s in S for j in range(10)]
                U, sources = independent_with_sources(rows)
                Uwords = span(U)
                assert len(U) == 6 and all(r and r in Uwords for r in residues)
                # The actual coordinate line e_(4+j) has norm 2*u_j,
                # u_j odd. Membership in U is independent of all units.
                coefficient_masks = []
                for r in residues:
                    coefficient_masks.append(next(m for m in range(1 << len(U))
                                                  if reduce(int.__xor__,
                                                      (U[i] for i in range(len(U)) if m >> i & 1), 0) == r))
                tests.append({"inner": inner, "alternating_bit": alt, "sign_basis": B,
                              "U_basis": U, "U_source_columns": sources,
                              "odd_coordinate_residues": residues,
                              "residue_U_coefficients": coefficient_masks})
            records.append({"P": P, "c": c,
                            "carrier_basis": [[str(x) for x in row] for row in T.tolist()], "tests": tests})
    result = {"scope": "non-elementary d=6, c=32, b=7, k=15; all local units",
              "residual_bilinear_space": "I_4 + U_2", "glue_type": "Z/4 + (Z/2)^5",
              "lagrangians": len(lagrangians()), "carrier_count": len(records),
              "single_character_rejections": sum("single_character_glue" in r for r in records),
              "odd_radical_models": sum(len(r.get("tests", [])) for r in records),
              "nu_lower_bound": 1, "k_upper_bound": 14, "r_upper_bound": 21,
              "rank22_excluded": True, "rank21_excluded": False, "carriers": records}
    (ROOT / "results/round4/non_elementary_exclusion.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({k: v for k, v in result.items() if k != "carriers"}))


if __name__ == "__main__":
    main()
