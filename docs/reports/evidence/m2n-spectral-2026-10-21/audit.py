"""Exact necessary screens for Izumi's m=2|G| Cases I/II, not completion.

Source: arXiv:1512.04288v2, Sections 10.2, 10.3 and 10.6. The C3 positive
control also checks the original cubic (8.24). SymPy number fields perform
exact arithmetic; no floating-point sign decides a mathematical conclusion.
No original research, category database or maintained verifier is imported.
"""

import argparse
import json
import time
from collections import Counter
from functools import cache
from itertools import combinations_with_replacement, product
from math import isqrt
from pathlib import Path

import sympy as S
from sympy.polys.matrices import DomainMatrix as DM


def conjugator(field, generator_image):
    def conjugate(value):
        answer = field.zero
        for coefficient in value.to_list():
            answer = answer * generator_image + field(coefficient)
        return answer
    return conjugate


def matrix(rows, field):
    return DM(rows, (len(rows), len(rows[0])), field)


def same(left, right):
    assert left.to_list() == right.to_list()


@cache
def spectral_data(n, pairing):
    # z denotes exp(2*pi*i/60), not the library's arbitrary displayed root.
    t = S.Symbol("t")
    field = S.QQ.alg_field_from_poly(S.Poly(S.cyclotomic_poly(60, t), t))
    z = field.unit
    cc = conjugator(field, z**-1)
    w, root = z**20, z**(60 // n)
    sn = z**5 + z**-5 if n == 3 else 1 + 2 * (z**12 + z**-12)
    c = {(3, 1): z**-5, (3, 2): z**5,
         (5, 1): z**-10, (5, 2): field.one}[n, pairing]
    a = [root**((-pow(2, -1, n) * pairing * g*g) % n) for g in range(n)]
    assert sn * sn == field(n) and c**3 * sum(a, field.zero) / sn == field.one
    r = matrix([[cc(c*a[g])*root**(pairing*g*h)/sn for h in range(n)]
                for g in range(n)], field)
    eye = DM.eye(n, field).to_dense()
    same(r*r*r, eye)
    same(r.applyfunc(cc, field).transpose()*r, eye)
    j = matrix([[cc(a[g]) if h == (-g) % n else field.zero
                 for h in range(n)] for g in range(n)], field)
    same(j*j.applyfunc(cc, field), eye)
    same(r*j, j*(r*r).applyfunc(cc, field))
    projectors = [(eye + r*w**-k + r*r*w**(-2*k))*field(S.Rational(1, 3)) for k in range(3)]
    same(sum(projectors[1:], projectors[0]), eye)
    dims, weights = [], []
    # Independent real formulas fix the chosen complex embedding of P_k(0,0).
    cosines = {(3, 1): [S.sqrt(3), 0, -S.sqrt(3)],
               (3, 2): [S.sqrt(3), -S.sqrt(3), 0],
               (5, 1): [1, 1, -2], (5, 2): [2, -1, -1]}[n, pairing]
    for k, p in enumerate(projectors):
        same(p, p.applyfunc(cc, field).transpose())
        for l, q in enumerate(projectors):
            same(p*q, p if k == l else DM.zeros((n, n), field).to_dense())
        diagonal = [p.to_list()[g][g] for g in range(n)]
        trace = sum(diagonal, field.zero)
        dim = next(i for i in range(n+1) if trace == field(i))
        assert p.rank() == dim
        dims.append(dim)
        cosine = cosines[k]
        embedded = sn if cosine == S.sqrt(3) else -sn if cosine == -S.sqrt(3) else field(cosine)
        assert cc(c)*w**-k + c*w**k == embedded
        assert diagonal[0] == (1 + embedded/sn)/3
        weight = S.simplify((1 + cosine/S.sqrt(n))/3)
        assert weight.is_nonnegative is True
        weights.append(weight)
    return dims, weights


def component_values(case, kind, sn, d, x, k1, k2):
    """Evaluations in central, central+1, central+2 eigenspaces."""
    if case == 1:
        common = -1/(6*d) + (k1/(3*sn) if kind == "B" else 0)
        central = -1/(6*d) + (x if kind == "A" else -k1/(6*sn))
        return [central, common+k2/(2*S.sqrt(3)*sn), common-k2/(2*S.sqrt(3)*sn)]
    common = k1/(6*sn) if kind == "A" else k1/(2*sn)
    central = (k1/(6*sn)-x)*S.I if kind == "A" else 0
    return [central, (common+1/(2*S.sqrt(3)*d))*S.I, (common-1/(2*S.sqrt(3)*d))*S.I]


def boundary_identity_controls():
    """Derive component evaluations by finite Fourier inversion, not fitting.

    X absorbs the free real boundary amplitude in Type A. The omitted component
    is the only one depending on X, so the screens apply to its whole interval.
    """
    sn, d = S.symbols("s d", positive=True)
    x, k1, k2 = S.symbols("X k1 k2", real=True)
    w = (-1 + S.sqrt(3)*S.I)/2
    checks = 0
    for case, kind, p, q in product((1, 2), ("A", "B"), range(3), range(3)):
        if case == 2 and p != q:
            continue
        central = (-p-q) % 3 if case == 1 else p
        if case == 1:
            a = x if kind == "A" else k1/(2*sn)
            b = a if kind == "A" else -a
            f0 = -1/(2*d) + a
            rf0 = w**(-p-q)*(b + k2*S.I/(2*sn))
            r2f0 = S.conjugate(rf0)
        else:
            f0 = (k1/(2*sn)-x)*S.I if kind == "A" else k1*S.I/sn
            rf0 = w**p*(-1/(2*d) - (x if kind == "A" else k1/(2*sn))*S.I)
            r2f0 = -S.conjugate(rf0)
        expected = component_values(case, kind, sn, d, x, k1, k2)
        for offset in range(3):
            j = (central+offset) % 3
            actual = (f0 + w**-j*rf0 + w**(-2*j)*r2f0)/3
            assert S.simplify(S.expand_complex(actual-expected[offset])) == 0
            # Sum of the published Gram relations: coefficient of ||mu_j||^2.
            coefficient = 2-w**(j-central)-w**(central-j)
            assert S.simplify(S.expand_complex(coefficient)) == (0 if offset == 0 else 3)
            checks += 2
    return checks


def rational_sign(expression):
    """Certificate for these multiquadratic expressions, with no float signs.

    Bound each positive sqrt(k) between adjacent rationals, certified by integer
    squaring. Failure to separate zero stops this audit instead of pruning.
    """
    expression = S.expand(expression)
    if expression == 0:
        return False, ["0", "0"]
    for scale in (10**4, 10**8, 10**12):
        lower = upper = S.Integer(0)
        for term in S.Add.make_args(expression):
            coefficient, radical = term.as_coeff_Mul()
            assert coefficient.is_Rational
            if radical == 1:
                lo = hi = S.Integer(1)
            else:
                assert radical.is_Pow and radical.exp == S.Rational(1, 2)
                assert radical.base.is_Integer and radical.base > 0
                k = int(radical.base)
                floor = isqrt(k*scale*scale)
                assert floor*floor <= k*scale*scale < (floor+1)*(floor+1)
                lo, hi = S.Rational(floor, scale), S.Rational(floor+1, scale)
            lower += coefficient*(lo if coefficient >= 0 else hi)
            upper += coefficient*(hi if coefficient >= 0 else lo)
        if lower > 0 or upper < 0:
            return bool(lower > 0), [str(lower), str(upper)]
    raise ArithmeticError("exact interval did not decide the bound; no screen result")


def norm_screen(weights, values, budget):
    """Cauchy--Schwarz at 0 in orthogonal eigenspaces; exact sign only."""
    lower = S.Integer(0)
    for weight, value in zip(weights, values):
        value = S.simplify(value)
        if weight == 0:
            if value != 0:
                return {"excluded": True, "reason": "zero evaluation space"}
        else:
            lower += value**2/weight  # values are real, or imaginary amplitudes
    lower = S.simplify(S.radsimp(lower))
    gap = S.simplify(S.radsimp(lower-budget))
    excluded, interval = rational_sign(gap)
    return {"excluded": excluded, "reason": "evaluation norm bound",
            "lower_bound": str(lower), "budget": str(budget), "gap_interval": interval}


def screen(n, pairing, case, p, q, kind, k1, k2):
    dims, weights = spectral_data(n, pairing)
    if (case == 2 or p == q) and dims[p] < 2:
        return {"excluded": True, "reason": "published eigenspace dimension"}
    if case == 2 and kind == "B" and dims[p] - int(weights[p] != 0) < 2:
        return {"excluded": True, "reason": "published zero-evaluation kernel dimension"}
    d, sn = n+S.sqrt(n*n+n), S.sqrt(n)
    central = (-p-q) % 3 if case == 1 else p
    weights = [weights[(central+j) % 3] for j in (1, 2)]
    values = component_values(case, kind, sn, d, S.Integer(0), k1, k2)[1:]
    if case == 1:
        budget = S.Rational(1, 3)
    else:
        values = [v/S.I for v in values]
        budget = S.simplify(S.Rational(1, 3)-2/(3*d))
    return norm_screen(weights, values, budget)


def positive_control():
    """Known C3+6 representative: y=0, x^2=sqrt(3)/24 (Lemma 10.20)."""
    x_expr = S.sqrt(S.sqrt(3)/24)
    field = S.QQ.algebraic_field(S.I, x_expr)
    cc = conjugator(field, field.from_sympy(S.conjugate(field.ext.as_expr())))
    x, i = field.from_sympy(x_expr), field.from_sympy(S.I)
    sn, d = 24*x*x, 3+48*x*x
    w, c = (-1+i*sn)/2, (sn-i)/2
    f0, fp, f1 = [field.one, -w/2, -w/2], [field.zero, w*i, -w*i], [field.one, w, w]
    a = [field.one, w, w]
    r = matrix([[cc(c*a[g])*w**(g*h)/sn for h in range(3)] for g in range(3)], field)
    for f, phase in ((f0, 0), (fp, 0), (f1, 1)):
        column = matrix([[v] for v in f], field)
        same(r*column, column*w**phase)
        assert [cc(a[g]*f[-g % 3]) for g in range(3)] == f
    xi = [-(sn-1)*f0[g]/2 + x*fp[g] for g in range(3)]
    mu = [-(sn-1)*f0[g]/6 - x*fp[g] + f1[g]/3 for g in range(3)]
    rm = [row[0] for row in (r*matrix([[v] for v in mu], field)).to_list()]
    r2m = [row[0] for row in (r*r*matrix([[v] for v in mu], field)).to_list()]
    zero = field.zero
    blocks = [matrix([[xi[g], zero, zero, mu[g]], [zero, r2m[g], rm[g], zero],
                      [zero, rm[g], r2m[g], zero], [mu[g], zero, zero, xi[g]]], field)
              for g in range(3)]
    v = matrix([[field.one], [zero], [zero], [field.one]], field)
    same(blocks[0]*v, v*(-field.one/d))
    for g, b in enumerate(blocks):
        gram = DM.eye(4, field).to_dense()*field(S.Rational(1, 3))
        if g == 0:
            gram -= v*v.transpose()*(field.one/d)
        same(b.applyfunc(cc, field).transpose()*b, gram)
        same(b*b.applyfunc(cc, field).transpose(), gram)
    rows = [b.to_list() for b in blocks]
    def b(g, r, s, t, u):
        return rows[g % 3][2*r+t][2*s+u]
    linear, cubic = 0, 0
    for g, r0, s, t, u in product(range(3), range(2), range(2), range(2), range(2)):
        value = b(g, r0, s, t, u)
        assert sum((w**(g*h)*b(h, r0, s, t, u) for h in range(3)), zero)/sn == c*a[g]*b(g, s, t, r0, u)
        assert cc(value) == a[g]*b(-g, t, s, r0, u)
        assert cc(value) == a[g]*b(-g, r0, u, t, s)
        assert value == b(g, t, u, r0, s)
        linear += 4
    residuals = []
    for h, k in product(range(3), repeat=2):
        for r0, u, v0, w0, p, xx in product(range(2), repeat=6):
            lhs = sum((cc(b(g, v0, w0, q, s))*b(g+h, r0, u, t, s)*b(g+k, p, xx, q, t)
                       for g in range(3) for q, s, t in product(range(2), repeat=3)), zero)
            rhs = w**(-h*k)*sum((b(k, p, y, v0, r0)*b(h, xx, w0, y, u) for y in range(2)), zero)
            if r0 == u and w0 == v0 and xx == p:
                rhs -= c/(d*sn)
            residuals.append(lhs-rhs)
            cubic += 1
    assert all(value == zero for value in residuals)
    # Endpoint equality must survive, including an absent third eigenspace.
    positive = screen(3, 1, 1, 0, 0, "B", 1, 1)
    assert not positive["excluded"]
    assert positive["gap_interval"] == ["0", "0"]
    return {"group": "C3", "multiplicity": 6, "boundary_entries": 4,
            "gram_entries": 96, "linear_equalities": linear, "cubic_equalities": cubic,
            "positive_screen": positive}


def compare_original(root, charts):
    """Read only the 18 selected producer records; never rerun their fits."""
    records = []
    for chart in charts:
        pairing, case = chart["pairing"], chart["case"]
        p, q = chart["phases"]
        first = case == 1 and pairing == 1 and p == q == 1
        if first:
            name = "izumi-c5m10-case1-first/result.json"
        elif case == 1:
            name = f"izumi-c5m10-case1-discrete-phases/pairing{pairing}-phases{p}{q}/result.json"
        else:
            name = f"izumi-c5m10-case2-first/pairing{pairing}-phase{p}/result.json"
        original = json.loads((root/name).read_text(encoding="utf-8"))
        assert original["group"] == "C5" and original["multiplicity"] == 10
        assert original["case"] == ("I" if case == 1 else case)
        assert original["pairing_exponent"] == pairing and original["phases"] == [p, q]
        assert original["eigenspace_dimensions"] == spectral_data(5, pairing)[0]
        if case == 2:
            assert original["complexified"] is False
        else:
            assert original["assumptions"].startswith("C* equations;")
        assert original["results"]
        assert all(r["maximum_scaled_gram_residual"] > 1e-7 for r in original["results"])
        records.append({"input": name, "seeds": len(original["results"]),
                        "whole_chart_now_excluded": chart["chart_excluded"]})
    return records


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--original-results", type=Path, help="optional retained research results directory")
    args = parser.parse_args()
    started = time.monotonic()
    spectra = {(n, k): spectral_data(n, k) for n, k in product((3, 5), (1, 2))}
    identities = boundary_identity_controls()
    positive = positive_control()
    records = []
    for pairing, case in product((1, 2), (1, 2)):
        phases = combinations_with_replacement(range(3), 2) if case == 1 else ((p, p) for p in range(3))
        for p, q in phases:
            branches = []
            for kind in ("A", "B"):
                # I/A is independent of k1 and its free boundary parameter;
                # II/A is independent of k2 and its free boundary parameter.
                signs = product((1, -1), repeat=2) if case == 1 and kind == "B" else ((k, k) for k in (1, -1))
                for k1, k2 in signs:
                    label = {"type": kind}
                    if case == 1 and kind == "A":
                        label["k2"] = k2
                    else:
                        label["k1"] = k1
                        if case == 1:
                            label["k2"] = k2
                    branches.append({**label, **screen(5, pairing, case, p, q, kind, k1, k2)})
            records.append({"pairing": pairing, "case": case, "phases": [p, q], "branches": branches,
                            "chart_excluded": all(b["excluded"] for b in branches)})
    assert screen(3, 1, 1, 1, 1, "B", 1, 1)["excluded"]  # Wrong rotation.
    assert screen(3, 1, 1, 0, 0, "B", 1, -1)["excluded"]  # Wrong boundary sign.
    assert norm_screen([0], [S.Integer(1)], S.Integer(1))["excluded"]
    assert norm_screen([S.Rational(1, 3)], [S.Rational(1, 3)], S.Rational(1, 3)-S.Rational(1, 100))["excluded"]
    counts = Counter("excluded" if b["excluded"] else "unresolved" for r in records for b in r["branches"])
    assert dict(counts) == {"excluded": 58, "unresolved": 38}
    assert sum(r["chart_excluded"] for r in records) == 4
    print(json.dumps({
        "status": "checked necessary conditions; surviving branches unresolved",
        "scope": "C*-conjugation, trivial multiplicity characters, published m=2|G| Cases I/II. "
                 "Not a complexified screen, category construction, unrestricted exclusion or novelty claim.",
        "spectra": [{"n": n, "pairing": k, "dimensions": dims,
                     "evaluation_weights": list(map(str, weights))}
                    for (n, k), (dims, weights) in spectra.items()],
        "boundary_and_budget_identities": identities, "positive_control": positive,
        "adverse_controls": 4, "charts": records,
        "branch_counts": dict(counts),
        "original_receiving": compare_original(args.original_results, records) if args.original_results else None,
        "elapsed_seconds": time.monotonic()-started,
    }, indent=2))


if __name__ == "__main__":
    main()
