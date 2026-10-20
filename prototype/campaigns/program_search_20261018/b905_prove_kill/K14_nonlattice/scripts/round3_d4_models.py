"""Exact inner-group Fourier certificates for the A7^4 A1^4 orbifold.

The VOA identification and group hypotheses are proved in the report.
The optimizer only proposes coefficients; integer arithmetic verifies them.
"""
from fractions import Fraction as F
from itertools import product, combinations_with_replacement
import json
from pathlib import Path
import sys

import numpy as np
from scipy.optimize import linprog

sys.path.insert(0, str(Path(__file__).resolve().parent))
from d4_local_models import scheme

ROOT = Path(__file__).resolve().parents[1]


def local_models():
    q = [sum(((x >> (2*i)) & 1)*((x >> (2*i+1)) & 1)
             for i in range(3)) % 2 for x in range(64)]
    models = [dict(name=f"R{c}", q=[c*v for v in q]) for c in (1, 2, 3)]
    qt = []
    for u in range(32):
        x, z = u & 1, (u >> 1) & 1
        t = (u >> 2).bit_count() % 2
        qt.append((t*(1 ^ x ^ z)) | ((x*z) << 1))
    models.append(dict(name="T", q=qt))
    for m in models:
        m["scheme"] = scheme(m["q"])
    return models


def solve(ids, models):
    sch = [models[i]["scheme"] for i in ids] + [scheme(list(range(4)))]
    qvals = [s["quadratic_values"] for s in sch]
    ps = [np.array(s["character_sums"], dtype=np.int64) for s in sch]
    types = list(product(*(range(len(q)) for q in qvals)))
    allowed = []
    for t in types:
        qs = [qvals[i][v] for i, v in enumerate(t)]
        total=0
        for q in qs: total ^= q
        if total:
            continue
        if sum(bool(x) for x in qs) % 2:
            continue
        allowed.append(t)
    matrix = np.ones((len(types), len(allowed)), dtype=np.int64)
    for k, p in enumerate(ps):
        matrix *= p[np.array([t[k] for t in allowed])[None, :],
                    np.array([s[k] for s in types])[:, None]]
    aeq = np.zeros((1, len(allowed)))
    aeq[0, 0] = 1
    lp = linprog(-np.ones(len(allowed)), A_ub=-matrix,
                 b_ub=np.zeros(len(types)), A_eq=aeq, b_eq=[1],
                 bounds=(0, None), method="highs")
    assert lp.success, lp.message
    dual = [(i, F(round(float(-v)*2**40), 2**40))
            for i, v in enumerate(lp.ineqlin.marginals) if v < -1e-10]
    vals = [sum(c*int(matrix[i, j]) for i, c in dual)
            for j in range(len(allowed))]
    assert all(v < 0 for v in vals[1:])
    scale = max([F(1)] + [-1/v for v in vals[1:]])
    dual = [(i, c*scale) for i, c in dual]
    vals = [v*scale for v in vals]
    assert all(v <= -1 for v in vals[1:])
    bound = 1 + vals[0]
    dimension = 0
    while 2**(dimension+1) <= bound:
        dimension += 1
    return dict(models=list(ids), allowed_types=len(allowed),
                exact_cardinality_bound=str(bound),
                projective_rank_bound=dimension,
                inner_rank_bound=dimension+4,
                dual=[dict(type=types[i], coefficient=str(c)) for i, c in dual])


def main():
    models = local_models()
    # Simultaneous triality and factor permutations identify color counts.
    representatives = []
    for ids in combinations_with_replacement(range(4), 4):
        counts = [ids.count(i) for i in range(3)]
        if counts != sorted(counts, reverse=True):
            continue
        representatives.append(ids)
    rows = []
    for ids in representatives:
        row = solve(ids, models)
        rows.append(row)
        print(dict(models=ids, cardinality_bound=float(F(row["exact_cardinality_bound"])),
                   inner_rank_bound=row["inner_rank_bound"]), flush=True)
        (ROOT/"results/round3_d4_models.json").write_text(json.dumps(
            dict(status="IN_PROGRESS", models=models, bounds=rows), indent=2)+"\n")
    (ROOT/"results/round3_d4_models.json").write_text(json.dumps(
        dict(status="PASS", models=models, bounds=rows,
             inner_upper_bound=max(r["inner_rank_bound"] for r in rows)), indent=2)+"\n")


if __name__ == "__main__":
    main()
