"""Validation battery for the exact zero decision -- the safety net for migrating `is_zero`/`Field` off
sympy onto a compiled exact-arithmetic backend (Sage QQbar / PARI / Singular reduction).

`zero_status` is part of the TRUST CORE: terminal callers fail closed on "unknown";
the strict Boolean `is_zero` raises rather than guessing. A backend swap must be a VALIDATED
migration, not a leap of faith.  This module holds a battery of algebraic expressions whose zero /
nonzero status is known (computed to high precision at build time, so the battery is self-checking),
spanning the exact regimes that break sympy: rational, quadratic, number-field TOWERS (Q(sqrt(phi),
zeta)), casus-irreducibilis cubics (2cos(2pi/7), no real radical form), and roots of unity, plus a
genuine nonzero at each level.  `cross_check(is_zero_fn)` runs a candidate `is_zero` (in a
time-budgeted child, so a stall is TIMEOUT not a hang) and reports OK / WRONG / TIMEOUT per case.

A new backend is admissible only when it returns the correct answer on EVERY case where the current
sympy `is_zero` is also correct, AND resolves (not TIMEOUT) the tower/cubic cases sympy stalls on.
"""
import multiprocessing as mp

import sympy

_phi = sympy.GoldenRatio
_c7 = 2 * sympy.cos(2 * sympy.pi / 7)            # casus irreducibilis cubic (minpoly t^3+t^2-2t-1)
_z5 = sympy.exp(2 * sympy.I * sympy.pi / 5)
_z7 = sympy.exp(2 * sympy.I * sympy.pi / 7)

# (name, expression) -- expected zero/nonzero is computed numerically below (self-checking).
CASES = [
    ("rational zero", sympy.Integer(0)),
    ("rational nonzero", sympy.Rational(-3, 7)),
    ("quadratic zero (sqrt2)", sympy.sqrt(2) ** 2 - 2),
    ("quadratic zero (golden)", _phi ** 2 - _phi - 1),
    ("quadratic nonzero", sympy.sqrt(2) - sympy.Rational(99, 70)),
    ("tower zero Q(sqrt phi)", sympy.sqrt(_phi) ** 2 - _phi),
    ("tower zero Q(sqrt5,zeta5)", (_z5 + 1 / _z5) - (sympy.sqrt(5) - 1) / 2),   # 2cos(2pi/5)=(√5-1)/2
    ("tower nonzero (sqrtphi+zeta7)", sympy.sqrt(_phi) + _z7),
    ("cubic zero (2cos2pi/7 minpoly)", _c7 ** 3 + _c7 ** 2 - 2 * _c7 - 1),
    ("cubic nonzero (2cos2pi/7 -1)", _c7 - 1),
    ("root of unity zero (z7^7-1)", _z7 ** 7 - 1),
    ("root of unity alias zero", _z5 - sympy.exp(-8 * sympy.I * sympy.pi / 5)),
    ("deep tower zero (cubic x cyclotomic)", (_c7 * _z7) ** 0 - 1),            # (anything)^0 - 1 = 0
    ("mixed tower nonzero", _c7 * _z7 - _phi),
]


def _expected(expr):
    """Ground-truth zero/nonzero by high-precision evaluation (the battery is self-checking)."""
    v = complex(sympy.N(expr, 45))
    return abs(v) < 1e-30


BATTERY = [(name, expr, _expected(expr)) for name, expr in CASES]


# Field-CONSTRUCTION cases: the REAL blow-up is not isolated is_zero but `NF.Field(generators)` ->
# sympy.primitive_element on a compositum tower / a CRootOf (casus-irreducibilis) generator. A
# migration must build a working exact field (or an is_zero substrate) over these WITHOUT stalling.
_x = sympy.Symbol("x")
FIELD_CASES = [
    ("Q(sqrt2)", [sympy.sqrt(2)]),
    ("Q(sqrt5, zeta5)", [sympy.sqrt(5), _z5]),
    ("Q(sqrtphi, zeta10) [Fibonacci tower]", [sympy.sqrt(_phi), sympy.exp(2 * sympy.I * sympy.pi / 10)]),
    ("Q(2cos2pi/7, zeta7) [FR_3_1_0_3-like]", [_c7, _z7]),
    ("Q(CRootOf cubic, zeta7)", [sympy.CRootOf(_x ** 3 + _x ** 2 - 2 * _x - 1, 0), _z7]),
]


def _child(fn, expr, q):
    try:
        q.put(("ok", bool(fn(expr))))
    except Exception as exc:                                           # noqa: BLE001
        q.put(("error", "%s: %s" % (type(exc).__name__, exc)))


def _field_child(build_fn, gens, q):
    try:
        q.put(("ok", build_fn(gens)))                                 # e.g. the field degree
    except Exception as exc:                                          # noqa: BLE001
        q.put(("error", "%s: %s" % (type(exc).__name__, exc)))


def cross_check_field(build_fn, budget=25, label="Field"):
    """Run a field-construction `build_fn(gens)` over FIELD_CASES in time-budgeted children; report
    BUILT(degree) / TIMEOUT / ERROR per case.  TIMEOUT is exactly the primitive-element blow-up a
    compiled backend must eliminate.  `budget=0` disables the diagnostic watchdog."""
    if budget < 0:
        raise ValueError("battery budget must be nonnegative")
    ctx = mp.get_context("fork")
    rows, n_built, n_to, n_err = [], 0, 0, 0
    for name, gens in FIELD_CASES:
        q = ctx.Queue()
        p = ctx.Process(target=_field_child, args=(build_fn, gens, q))
        p.start(); p.join(None if budget == 0 else budget)
        if p.is_alive():
            p.terminate(); p.join()
            rows.append((name, "TIMEOUT")); n_to += 1
            continue
        kind, val = q.get() if not q.empty() else ("error", "no result")
        if kind == "error":
            rows.append((name, "ERROR:%s" % val)); n_err += 1
        else:
            rows.append((name, "BUILT (deg %s)" % val)); n_built += 1
    return {"label": label, "rows": rows, "n_built": n_built, "n_timeout": n_to,
            "n_error": n_err, "n": len(FIELD_CASES)}


def cross_check(is_zero_fn, budget=20, label="is_zero"):
    """Run `is_zero_fn` over the battery in time-budgeted children; return per-case verdicts and a
    summary (n_ok / n_wrong / n_timeout / n_error).  `budget=0` disables
    the diagnostic watchdog."""
    if budget < 0:
        raise ValueError("battery budget must be nonnegative")
    ctx = mp.get_context("fork")
    rows, n_ok, n_wrong, n_to, n_err = [], 0, 0, 0, 0
    for name, expr, expected in BATTERY:
        q = ctx.Queue()
        p = ctx.Process(target=_child, args=(is_zero_fn, expr, q))
        p.start(); p.join(None if budget == 0 else budget)
        if p.is_alive():
            p.terminate(); p.join()
            rows.append((name, expected, "TIMEOUT")); n_to += 1
            continue
        kind, val = q.get() if not q.empty() else ("error", "no result")
        if kind == "error":
            rows.append((name, expected, "ERROR:%s" % val)); n_err += 1
        elif val == expected:
            rows.append((name, expected, "OK")); n_ok += 1
        else:
            rows.append((name, expected, "WRONG (got %s)" % val)); n_wrong += 1
    return {"label": label, "rows": rows,
            "n_ok": n_ok, "n_wrong": n_wrong, "n_timeout": n_to, "n_error": n_err, "n": len(BATTERY)}


def _print(res):
    print("is_zero battery [%s]: %d/%d OK, %d WRONG, %d TIMEOUT, %d ERROR"
          % (res["label"], res["n_ok"], res["n"], res["n_wrong"], res["n_timeout"], res["n_error"]))
    for name, expected, verdict in res["rows"]:
        mark = "  " if verdict == "OK" else ">>"
        print("  %s %-38s expect_zero=%-5s  %s" % (mark, name, expected, verdict))


def _print_field(res):
    print("Field-construction battery [%s]: %d/%d BUILT, %d TIMEOUT, %d ERROR"
          % (res["label"], res["n_built"], res["n"], res["n_timeout"], res["n_error"]))
    for name, verdict in res["rows"]:
        mark = "  " if verdict.startswith("BUILT") else ">>"
        print("  %s %-40s %s" % (mark, name, verdict))


if __name__ == "__main__":
    from autotqft.backends import exact_algebraic as NF
    print("Battery of %d is_zero cases (self-checked). Baseline = current sympy NF.is_zero:\n"
          % len(BATTERY))
    _print(cross_check(NF.is_zero, budget=20, label="sympy NF.is_zero (current)"))
    print()
    _print_field(cross_check_field(lambda gens: NF.Field(gens).degree, budget=25,
                                   label="sympy NF.Field (current)"))
    print("\nThe WRONG/TIMEOUT rows are exactly what a compiled backend (Sage QQbar / PARI / Singular"
          "\nreduction) must fix; it is admissible iff OK on every case the current test is OK on AND"
          "\nit resolves the tower/cubic cases sympy stalls on (esp. the Field-construction TIMEOUTs).")
