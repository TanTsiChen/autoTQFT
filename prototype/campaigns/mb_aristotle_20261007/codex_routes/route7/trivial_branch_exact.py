"""Exact checks for the trivial-character investigation.

Run from this directory with the <local-python-env> conda environment and `python`.
The restricted ansatz certificate is NOT a nonexistence certificate for the
whole trivial-character branch. No numerical minimization is used here.
"""

from itertools import product
import json
from pathlib import Path

import numpy as np
import sympy as sp


def invariant_ansatz_certificate():
    """Universal scalar certificate once the three pairing tensors span b."""
    n, k, t, aa, pp, qq = sp.symbols("N k t A P Q")
    f_i = 2 * aa - 1
    f_s = pp + qq
    f_d = k * aa + 2 * (pp + qq) + t
    h = sp.expand(2 * f_d - 4 * f_s - k * f_i)
    dimension = n * t**2 + n * k * t - 1
    assert h == k + 2 * t
    assert sp.expand(n * h**2 - 4 * dimension) == n * k**2 + 4
    cases = []
    for nn, kk in product((5, 6), (3, 4)):
        hh = h.subs({n: nn, k: kk})
        dd = dimension.subs({n: nn, k: kk})
        gb = sp.groebner([hh, dd], t)
        assert list(gb) == [1]
        cases.append({"N": nn, "k": kk, "certificate_denominator": nn * kk**2 + 4,
                      "groebner_basis": [str(x) for x in gb]})
    return {
        "scope": "b_g = x_g I + y_g delta delta^T + z_g flip, scalar C, k >= 2",
        "forced_identity": str(h) + " = 0",
        "certificate": "1 = (N*(k+2*t)^2 - 4*(N*t^2+N*k*t-1))/(N*k^2+4)",
        "cases": cases,
    }


def contraction_syzygy():
    """Check a polynomial identity, using independent integer b and reverse b.

    This is an implementation check of the proof by finite sum rearrangement.
    The random arrays are NOT purported solutions. Every calculation is exact.
    K = sum_u p10(0,ell;r,u,r,u,p,x).
    K = sum G*b - sum b*T + sum_q F0/sqrt(N) + c*T/sqrt(N).
    G is a p5 defect, T a p3 defect, and F0 a p1 defect at group zero.
    """
    rng = np.random.default_rng(5102026)
    t, c = sp.symbols("t c")
    reports = []
    for n, k in ((3, 1), (3, 2), (5, 3), (5, 4), (6, 3), (6, 4)):
        b = rng.integers(-2, 3, size=(n, k, k, k, k), dtype=np.int64)
        reverse = rng.integers(-2, 3, size=b.shape, dtype=np.int64)
        root_n = sp.sqrt(n)
        count = 0
        # Exhaust all retained indices; no equality or conjugacy is imposed.
        for ell, r, p, x in product(range(n), range(k), range(k), range(k)):
            shifted = b[(np.arange(n) + ell) % n, p, x]
            raw_gram = np.einsum("guqs,guts->gqt", reverse[:, r], b[:, r])
            lhs_cubic = int(np.einsum("gqt,gqt->", raw_gram, shifted))
            rhs_quadratic = sum(int(b[ell, p, y, r, r]) *
                                sum(int(b[0, x, u, y, u]) for u in range(k))
                                for y in range(k))
            contracted = lhs_cubic - rhs_quadratic + c * t / root_n * int(p == x)

            gram_term = (lhs_cubic
                         - sp.Rational(1, n) * sum(int(shifted[g, q, q])
                                                   for g in range(n) for q in range(k))
                         + t * int(b[ell, p, x, r, r]))
            trace_term = -sum(int(b[ell, p, y, r, r]) *
                              (sum(int(b[0, x, u, y, u]) for u in range(k))
                               + t * int(x == y)) for y in range(k))
            fourier_term = sum(
                (sum(int(b[g, p, x, q, q]) for g in range(n)) / root_n
                 - c * int(b[0, x, q, p, q])) / root_n for q in range(k))
            last_trace = c / root_n * (
                sum(int(b[0, x, u, p, u]) for u in range(k)) + t * int(x == p))
            assert sp.expand(contracted - gram_term - trace_term
                             - fourier_term - last_trace) == 0
            count += 1
        reports.append({"N": n, "k": k, "exact_index_checks": count})
    return {"scope": "scalar C, epsilon=+1, self-conjugate labels; arbitrary reverse coefficients",
            "result": "contracted cubic defect lies in the ideal of p1,p3,p5",
            "cases": reports}


def zero_block_spectrum():
    """An exact all-k matrix model for the unit-group quadratic identities.

    This model need not extend to group Fourier/reflection or cubic equations.
    It demonstrates that the spectrum at g=0 itself allows arbitrary k.
    """
    cases = []
    for n, k in product((5, 6), (3, 4)):
        m = k * k
        delta = sp.Matrix([int(r == t) for r, t in product(range(k), repeat=2)])
        flip = sp.zeros(m)
        for r, t in product(range(k), repeat=2):
            flip[r * k + t, t * k + r] = 1
        eye = sp.eye(m)
        cap = delta * delta.T
        projection = cap / k
        # Keep t=1/d symbolic and reduce modulo the dimension polynomial.
        t = sp.symbols("t", real=True)
        dim_poly = n * t**2 + n * k * t - 1
        symmetric = (eye + flip) / 2
        antisymmetric = (eye - flip) / 2
        b0 = (symmetric - projection) / sp.sqrt(n) + sp.I * antisymmetric / sp.sqrt(n) - t * projection
        assert b0 == b0.T
        assert sp.conjugate(b0) == flip * b0
        assert b0 * delta == -t * delta
        for value in b0 * b0 - flip / n + t * cap:
            assert sp.rem(sp.expand(value), dim_poly, t) == 0
        for value in b0.conjugate().T * b0 - eye / n + t * cap:
            assert sp.rem(sp.expand(value), dim_poly, t) == 0
        cases.append({"N": n, "k": k, "dimension": m,
                      "eigenvalue_multiplicities": {
                          "-1/d": 1, "1/sqrt(N)": k * (k + 1) // 2 - 1,
                          "i/sqrt(N)": k * (k - 1) // 2}})
    return {"scope": "unit-group block only, not a near-group solution", "cases": cases}


def z3_plus_6_data():
    """Reusable exact coefficients for Izumi Case I of Z/3 + 6.

    Use x=0, y=sqrt(sqrt(3)/24) in the paper's displayed O(2) gauge orbit.
    The paper's typo in xi(0) is corrected by its following proof.
    """
    qexpr = sp.sqrt(3)
    yexpr = sp.sqrt(qexpr / 24)
    field = sp.QQ.algebraic_field(sp.I, qexpr, yexpr)
    cv = field.from_sympy
    zero, one = field.zero, field.one
    q, ii, yy = cv(qexpr), cv(sp.I), cv(yexpr)
    z = (-one + ii * q) / cv(sp.Integer(2))
    c = (q - ii) / cv(sp.Integer(2))
    d = cv(sp.Integer(3)) + cv(sp.Integer(2)) * q
    conj = lambda value: cv(sp.conjugate(field.to_sympy(value)).expand(complex=True))
    a = [one, z, z]
    f0 = [one, -z / cv(sp.Integer(2)), -z / cv(sp.Integer(2))]
    f1 = [one, z, z]
    fp = [zero, z * ii, -z * ii]
    rot = [[conj(c * a[g]) * z**(g * h) / q for h in range(3)] for g in range(3)]
    xi = [-(q - one) / cv(sp.Integer(2)) * f for f in f0]
    eta1, eta2 = [[sign * yy * f for f in fp] for sign in (one, -one)]
    mu = [-(q - one) / cv(sp.Integer(6)) * f0[g] + f1[g] / cv(sp.Integer(3)) for g in range(3)]
    rmu = [sum((rot[g][h] * mu[h] for h in range(3)), zero) for g in range(3)]
    rrmu = [sum((rot[g][h] * rmu[h] for h in range(3)), zero) for g in range(3)]
    matrices = [[[xi[g], eta2[g], eta2[g], mu[g]],
                 [eta2[g], rrmu[g], rmu[g], eta1[g]],
                 [eta2[g], rmu[g], rrmu[g], eta1[g]],
                 [mu[g], eta1[g], eta1[g], xi[g]]] for g in range(3)]
    b = lambda g, r, s, t, u: matrices[g % 3][2 * r + t][2 * s + u]
    bbar = {(g, r, s, t, u): conj(b(g, r, s, t, u))
            for g, r, s, t, u in product(range(3), *([range(2)] * 4))}
    return field, q, ii, z, c, d, a, b, bbar


def exact_z3_plus_6():
    """All p1--p10 in the exact algebraic number field of the control."""
    field, q, ii, z, c, d, a, b, bbar = z3_plus_6_data()
    cv, zero, one = field.from_sympy, field.zero, field.one
    counts = {f"p{i}": 0 for i in range(1, 11)}

    def check(name, value):
        assert value == zero, (name, field.to_sympy(value))
        counts[name] += 1

    for g, r, s, t, u in product(range(3), *([range(2)] * 4)):
        check("p1", sum((z**(g * h) * b(h, r, s, t, u) for h in range(3)), zero) / q
              - c * a[g] * b(g, s, t, r, u))
        check("p4", sum((bbar[g, j, r, l, s] * b(g, j, t, l, u)
                          for j, l in product(range(2), repeat=2)), zero)
              - one * int(r == t and s == u) / cv(sp.Integer(3))
              + one * int(g == 0 and r == s and t == u) / d)
        check("p5", sum((b(g, r, j, s, l) * bbar[g, t, j, u, l]
                          for j, l in product(range(2), repeat=2)), zero)
              - one * int(r == t and s == u) / cv(sp.Integer(3))
              + one * int(g == 0 and r == s and t == u) / d)
        check("p6", zero)  # Every character is 1, so there is no forbidden entry.
        check("p7", bbar[g, r, s, t, u] - a[g] * b(-g, t, s, r, u))
        check("p8", bbar[g, r, s, t, u] - a[g] * b(-g, r, u, t, s))
        check("p9", b(g, r, s, t, u) - b(g, t, u, r, s))
    for r, s in product(range(2), repeat=2):
        check("p2", sum((b(0, j, r, j, s) for j in range(2)), zero) + one * int(r == s) / d)
        check("p3", sum((b(0, r, j, s, j) for j in range(2)), zero) + one * int(r == s) / d)
    for h, ell, r, u, v, w, p, x in product(range(3), range(3), *([range(2)] * 6)):
        lhs = sum((bbar[g, v, w, j, s] * b(g + h, r, u, t, s) * b(g + ell, p, x, j, t)
                   for g, j, s, t in product(range(3), range(2), range(2), range(2))), zero)
        rhs = z**((-h * ell) % 3) * sum((b(ell, p, y, v, r) * b(h, x, w, y, u)
                                        for y in range(2)), zero)
        rhs -= c / (d * q) * int(r == u and w == v and x == p)
        check("p10", lhs - rhs)
    assert d**2 == cv(sp.Integer(3)) + cv(sp.Integer(6)) * d
    return {"method": "exact arithmetic in QQ(i,sqrt(3),sqrt(sqrt(3)/24))",
            "characters": [1, 1], "epsilon": 1,
            "C": "exp(-pi*i/6) I", "d": "3+2*sqrt(3)",
            "identically_zero_checks": counts,
            "not_in_pairing_ansatz": "b^{11}_{12}(1)=-i*zeta3*sqrt(sqrt(3)/24) is nonzero"}


def main():
    result = {}
    for name, function in (("pairing_ansatz", invariant_ansatz_certificate),
                           ("contracted_cubic", contraction_syzygy),
                           ("zero_block", zero_block_spectrum),
                           ("Z3_plus_6", exact_z3_plus_6)):
        result[name] = function()
        print(json.dumps({name: result[name]}, indent=2), flush=True)
    # This pre-existing symbolic calculation checks a k=1 positive control.
    from exact_experiment import z3_scalar
    result["k1_control"] = z3_scalar()
    output = Path("results/trivial_branch_exact.json")
    output.parent.mkdir(exist_ok=True)
    output.write_text(json.dumps(result, indent=2) + "\n")
    print(f"Wrote {output}", flush=True)


if __name__ == "__main__":
    main()
