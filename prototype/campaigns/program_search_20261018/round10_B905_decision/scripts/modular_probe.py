"""Exploratory orbit-averaged modular-character positivity, not a VOA classification."""
from fractions import Fraction as Q
from itertools import combinations
import json
from math import comb
from pathlib import Path
import numpy as np
import sympy as sp
from scipy.optimize import linprog

ROOT = Path(__file__).resolve().parents[1]
M = 20


def mul(a, b):
    c = [0] * (M + 1)
    for i, x in enumerate(a):
        if x:
            for j, y in enumerate(b[:M + 1 - i]):
                c[i + j] += x * y
    return c


def power(a, n):
    b = [1] + [0] * M
    for _ in range(n):
        b = mul(a, b)
    return b


def add(a, b, scale=1):
    return [x + scale * y for x, y in zip(a, b)]


def rational_certificate(constraints, numerical):
    """Recover an exact feasible point; floating feasibility alone never certifies it."""
    candidate = [Q(float(v)).limit_denominator(10 ** 9) for v in numerical]

    def evaluate(values):
        return [row[0] + sum(a * b for a, b in zip(row[1:], values))
                for row in constraints]

    values = evaluate(candidate)
    if all(v >= 0 for v in values):
        return candidate, values, "rational reconstruction, checked exactly"
    # Reconstruct an active-face intersection when independent rounding places
    # a point just outside a facet. Zero coordinates are candidate hyperplanes,
    # not additional constraints of the original relaxation.
    equalities = []
    dimension = len(numerical)
    for i, x in enumerate(numerical):
        if abs(x) < 1e-10:
            equalities.append([Q(0)] + [Q(int(i == j)) for j in range(dimension)])
    for row in constraints:
        scale = max(abs(float(v)) for v in row)
        residual = float(row[0]) + sum(float(a) * b for a, b in zip(row[1:], numerical))
        if any(row[1:]) and abs(residual) <= 1e-9 * scale:
            equalities.append(row)
    for equations in combinations(equalities, dimension):
        matrix = sp.Matrix([row[1:] for row in equations])
        if matrix.det() == 0:
            continue
        rhs = sp.Matrix([-row[0] for row in equations])
        point = [Q(int(v.p), int(v.q)) for v in matrix.inv() * rhs]
        exact_values = evaluate(point)
        if all(v >= 0 for v in exact_values):
            return point, exact_values, "exact active-face intersection"
    return candidate, values, "uncertified rational reconstruction"


def probe(k, n):
    D = 2 ** n
    singular = D * D // 2 + D // 2 - 1
    nonsingular = D * D // 2 - D // 2
    t2 = [int(any(i == j * (j + 1) for j in range(M))) for i in range(M + 1)]
    x = [0] + [16 * z for z in power(t2, 4)[:-1]]
    t4 = [0] * (M + 1)
    t4[0] = 1
    for j in range(1, M):
        if j * j <= M:
            t4[j * j] = 2 * (-1) ** j
    y = power(t4, 4)
    u = add(x, y, 2)
    xs, ys = y, x
    xt, yt = add(x, y), [-v for v in x]
    eta = [1] + [0] * M
    for j in range(1, M // 2 + 1):
        f = [0] * (M + 1)
        for r in range(M // (2 * j) + 1):
            f[2 * j * r] = comb(8 * k + r - 1, r)
        eta = mul(eta, f)
    bases = []
    for a, b in [(x, y), (xs, ys), (xt, yt)]:
        bases.append([mul(power(a, 2 * j), power(add(a, b, 2), 2 * k - 2 * j)) for j in range(k + 1)])
    # a0=2^(-2k), ak=D^(-1)-a0-sum(a1,...,a_{k-1}).
    coeffs = [[Q(1, 2 ** (2 * k))] + [Q(0)] * (k - 1)]
    coeffs += [[Q(0)] + [Q(int(i == j)) for j in range(1, k)] for i in range(1, k)]
    coeffs += [[Q(1, D) - Q(1, 2 ** (2 * k))] + [Q(-1)] * (k - 1)]
    p = []
    for basis in bases:
        p.append([[sum(coeffs[j][v] * basis[j][i] for j in range(k + 1)) for v in range(k)] for i in range(M + 1)])
    blocks = [p[0], [[(Q(D, 2) * (p[1][i][v] + p[2][i][v]) - p[0][i][v]) / singular for v in range(k)] for i in range(M + 1)],
              [[Q(D, 2 * nonsingular) * (p[1][i][v] - p[2][i][v]) for v in range(k)] for i in range(M + 1)]]
    chars = []
    for block in blocks:
        cols = [mul([row[v] for row in block], eta) for v in range(k)]
        chars.append([[cols[v][i] for v in range(k)] for i in range(M + 1)])
    assert chars[0][0] == [Q(1)] + [Q(0)] * (k - 1)
    assert all(z == 0 for z in chars[1][0])
    constraints = []
    labels = []
    for sector, series in enumerate(chars):
        for i, row in enumerate(series):
            if any(row):
                constraints.append(row)
                labels.append([sector, i])
    ar, br = [], []
    for row in constraints:
        scale = max(abs(float(z)) for z in row)
        ar.append([-float(z) / scale for z in row[1:]])
        br.append(float(row[0]) / scale)
    sol = linprog([0] * (k - 1), A_ub=ar, b_ub=br, bounds=[(None, None)] * (k - 1), method='highs')
    # Recover a rational candidate and check it without floating point.
    # This is only a certificate for this finite relaxation, not for a VOA.
    if sol.success:
        rational_variables, rational_values, certificate_method = rational_certificate(constraints, sol.x)
    else:
        rational_variables, rational_values, certificate_method = None, None, None
    out = {"c": 8 * k, "n": n, "numeric_feasible": sol.success, "message": sol.message,
           "variables": sol.x.tolist() if sol.success else None,
           "rational_variables": [str(v) for v in rational_variables] if sol.success else None,
           "certificate_method": certificate_method,
           "rational_finite_relaxation_pass": all(v >= 0 for v in rational_values) if sol.success else None,
           "rational_minimum_coefficient": str(min(rational_values)) if sol.success else None,
           "truncation_t_degree": M,
           "omitted_constraints": ["integrality", "individual module characters", "higher coefficients", "VOA existence"],
           "coefficients_through_t6": [[[str(z) for z in row] for row in series[:7]] for series in chars],
           "status": "exploratory necessary conditions only; floating feasibility is not a proof"}
    return out


if __name__ == '__main__':
    out = [probe(k, n) for k, n in [(2,10),(2,11),(3,15),(3,16),(3,20),(4,21)]]
    (ROOT/'results/modular_probe.json').write_text(json.dumps(out, indent=2)+'\n')
    print(json.dumps([{k:r[k] for k in ['c','n','numeric_feasible','variables']} for r in out], indent=2))
