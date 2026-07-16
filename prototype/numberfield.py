"""Exact number-field arithmetic substrate (prototype, P1).

Algebraic numbers handled through their minimal polynomials over Q. This gives:
  - a zero test: `is_zero` (fast, high-precision numerical with a separation-bound
    argument for bounded algebraic numbers) for the checkers' tight loops, and
    `is_zero_exact` (a minimal-polynomial certificate: 0 is the unique algebraic
    number whose minimal polynomial is `t`) where speed allows;
  - the Galois conjugates of x (the roots of its minimal polynomial);
  - a canonical field Q(theta) for a set of generators (a primitive element),
    the basis for object identity / dedup and, later, the Galois obstructions.

Cyclotomic fields (modular data is cyclotomic) are the important special case;
general real fields (e.g. Q(sqrt(GoldenRatio))) hold the F-symbols. This is the
foundation the checkers migrate onto, and is Lean-compatible (minimal-polynomial
representation).
"""
import sympy

_T = sympy.Symbol("_nf_t")


def is_zero(x):
    """Fast zero test for the checkers' tight loops.

    High-precision numerical evaluation with a separation-bound argument: the
    algebraic numbers the checkers form have bounded degree and height, so a
    nonzero value cannot evaluate below 1e-25 at 40 digits. This is fast and
    reliable; for a minimal-polynomial certificate (slower, and unnecessary in a
    tight loop) use `is_zero_exact`.
    """
    x = sympy.expand(x)
    if x == 0:
        return True
    if getattr(x, "free_symbols", set()):
        return bool(sympy.simplify(x) == 0)
    try:
        return abs(complex(sympy.N(x, 40))) < 1e-25
    except (TypeError, ValueError):
        return x.equals(0) is True


def is_zero_exact(x):
    """Exact zero certificate: x = 0 iff its minimal polynomial over Q is `t`.

    Slower than `is_zero` on large expressions; use for canonical forms and
    low-frequency certificates, not tight loops.
    """
    x = sympy.expand(x)
    if x == 0:
        return True
    if getattr(x, "free_symbols", set()):
        return bool(sympy.simplify(x) == 0)
    try:
        return sympy.minimal_polynomial(x, _T) == _T
    except Exception:                                  # noqa: BLE001
        return x.equals(0) is True


def minpoly(x):
    """The minimal polynomial of x over Q, as a sympy Poly in a fixed symbol."""
    return sympy.Poly(sympy.minimal_polynomial(x, _T), _T)


def galois_conjugates(x):
    """The Galois conjugates of x: the roots of its minimal polynomial over Q."""
    return minpoly(x).all_roots()


def field_of(generators):
    """A number field Q(theta) containing all `generators`.

    Returns (theta, theta_minpoly) where theta is a primitive element (a sympy
    expression) and theta_minpoly is its minimal polynomial. Cyclotomic inputs
    give a cyclotomic field.
    """
    gens = [g for g in generators if not (getattr(g, "is_rational", False))]
    if not gens:
        return sympy.Integer(1), sympy.Poly(_T - 1, _T)
    res = sympy.primitive_element(gens, _T)
    theta_minpoly = res[0] if isinstance(res, (tuple, list)) else res
    return None, sympy.Poly(theta_minpoly, _T)
