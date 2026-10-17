"""Full-sector real modular LP, reduced exactly by orthogonal averaging.

All coefficients through conformal weight 24 are constrained nonnegative.
The complete modular transformation law is imposed through a modular-form
basis. Integrality is NOT an LP constraint. The report proves all-order
feasibility for the explicit tensor certificates; LP feasibility alone does
not prove all-order positivity or the existence of a VOA.
"""
from fractions import Fraction as Q
from functools import lru_cache
from itertools import combinations
import json
from pathlib import Path

import numpy as np
from scipy.optimize import linprog
import sympy as sp

from series import modular_bases, poly_mul

ROOT = Path(__file__).resolve().parents[1]
M = 48


@lru_cache(None)
def bases(k):
    return modular_bases(k, M)


def parameterized_constraints(k, n):
    v, s = bases(k)
    coeff = [[Q(1)] + [Q(0)] * (k - 1)]
    coeff += [[Q(0)] + [Q(int(i == j)) for i in range(1, k)] for j in range(1, k)]
    coeff += [[Q(2 ** (8 * k), 2 ** n) - 64 ** k] + [-Q(64 ** (k - j)) for j in range(1, k)]]
    f = [[sum(coeff[j][r] * v[j][i] for j in range(k + 1)) for r in range(k)] for i in range(M + 1)]
    st = [[sum(coeff[j][r] * s[j][i] for j in range(k + 1)) for r in range(k)] for i in range(M + 1)]
    N = 2 ** n
    sizes = [1, (N - 1) * (N + 2) // 2, N * (N - 1) // 2]
    # These are totals. Dividing each nonvacuum block by its strictly positive
    # orbit size gives the constraints on EVERY individual sector.
    blocks = [f,
              [[N * st[i][r] - f[i][r] if i % 2 == 0 else Q(0) for r in range(k)] for i in range(M + 1)],
              [[N * st[i][r] if i % 2 else Q(0) for r in range(k)] for i in range(M + 1)]]
    rows, labels = [], []
    for sector, block in enumerate(blocks):
        for i, row in enumerate(block):
            if any(row):
                rows.append(row)
                labels.append([sector, i])
    return coeff, blocks, rows, labels, sizes


def recover_exact(rows, numerical):
    def values(point):
        return [r[0] + sum(a * x for a, x in zip(r[1:], point)) for r in rows]
    point = [Q(float(x)).limit_denominator(10 ** 9) for x in numerical]
    if all(v >= 0 for v in values(point)):
        return point, "rational reconstruction"
    active = []
    for row in rows:
        scale = max(abs(float(z)) for z in row)
        residual = float(row[0]) + np.dot([float(z) for z in row[1:]], numerical)
        if any(row[1:]) and abs(residual) <= 1e-8 * scale:
            active.append(row)
    for selected in combinations(active, len(numerical)):
        a = sp.Matrix([r[1:] for r in selected])
        if a.det() == 0:
            continue
        b = sp.Matrix([-r[0] for r in selected])
        point = [Q(z) for z in a.inv() * b]
        if all(v >= 0 for v in values(point)):
            return point, "exact active-face reconstruction"
    return None, "not certified"


def tensor_certificate(k, n):
    """Products of the genuine c=8 seed and K2's all-order c=16 forms."""
    ranks = [10] * (k // 2)
    ranks[-1] += n - 5 * (k % 2) - sum(ranks)
    assert min(ranks) >= 10
    polynomial = [Q(1), Q(-56)] if k % 2 else [Q(1)]
    for r in ranks:
        polynomial = poly_mul(polynomial, [Q(1), Q(-112), Q(3072) + Q(2 ** 16, 2 ** r)])
    return polynomial, ranks


def evaluate(blocks, point):
    return [[r[0] + sum(a * x for a, x in zip(r[1:], point)) for r in block] for block in blocks]


def probe(k, n):
    coeff, blocks, rows, labels, sizes = parameterized_constraints(k, n)
    a, b = [], []
    for row in rows:
        scale = max(abs(float(z)) for z in row)
        a.append([-float(z) / scale for z in row[1:]])
        b.append(float(row[0]) / scale)
    sol = linprog([0.] * (k - 1), A_ub=a, b_ub=b, bounds=[(None, None)] * (k - 1), method="highs")
    point, method = recover_exact(rows, sol.x) if sol.success else (None, "LP unsuccessful")
    polynomial, ranks = tensor_certificate(k, n)
    exact = evaluate(blocks, polynomial[1:-1])
    assert all(x >= 0 for block in exact for x in block)
    assert [r[0] + sum(a * x for a, x in zip(r[1:], polynomial[1:-1])) for r in coeff] == polynomial
    assert exact[0][0] == 1 and exact[1][0] == exact[2][0] == 0
    individual = [[z / size for z in block] for block, size in zip(exact, sizes)]
    nonintegral = []
    for s, series in enumerate(individual):
        for j, z in enumerate(series):
            if z.denominator != 1:
                nonintegral.append(dict(orbit=s, weight=str(Q(j, 2)), value=str(z)))
                break
    return dict(c=8*k, n=n, number_of_sectors=str(4**n), orbit_sizes=[str(z) for z in sizes],
                lp_success=bool(sol.success), lp_message=sol.message,
                lp_exact_certificate_method=method,
                lp_exact_point=None if point is None else [str(x) for x in point],
                lp_exact_feasible=None if point is None else all(x >= 0 for block in evaluate(blocks, point) for x in block),
                real_variables=k-1, nonzero_inequalities=len(rows), cutoff_weight=M//2,
                analytic_tensor_ranks=ranks, analytic_basis_coefficients=[str(x) for x in polynomial],
                analytic_exact_truncation_feasible=True,
                analytic_all_order_positive=True,
                all_order_reason="Orthogonal averaging of tensor products; analytic proof in K3_REPORT.tex",
                first_individual_integrality_failures=nonintegral,
                vacuum_integral_basis=all(x.denominator == 1 for x in polynomial),
                integral_sector_cusp_bound_satisfied=n <= 8*k-3,
                individual_coefficients_through_weight_3=[[str(x) for x in block[:7]] for block in individual])


def main():
    records = []
    for k in (3, 4, 5):
        for n in sorted({5*k, 5*k+1, 8*k-3, 8*k, 64}):
            record = probe(k, n)
            records.append(record)
            print(json.dumps({z: record[z] for z in ("c", "n", "lp_success", "lp_exact_feasible", "analytic_exact_truncation_feasible")}), flush=True)
    out = dict(constraints=["SL2(Z) covariance for D(C2^n), after eta^c normalization",
                           "holomorphy of eta^c times each character at all Gamma(2) cusps",
                           "unique vacuum of weight zero; all other sectors have strictly positive lowest weight",
                           "correct integral/half-integral T parity",
                           "nonnegative coefficients in every individual sector through conformal weight 24"],
               symmetry_reduction="Exact equivalence for REAL feasibility; not for integer feasibility",
               not_imposed=["integer multiplicities", "VOA or OPE existence", "Lie algebra classification", "higher-genus sewing"],
               analytic_result="No finite rank bound from these real conditions, even with all coefficients and a nonzero character in each sector, at c=24,32,40",
               records=records)
    (ROOT/"results/bootstrap.json").write_text(json.dumps(out, indent=2)+"\n")


if __name__ == "__main__":
    main()
