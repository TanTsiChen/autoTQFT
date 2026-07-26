"""Exact number-field arithmetic substrate (prototype, P1).

Algebraic numbers handled through their minimal polynomials over Q. This gives:
  - a three-valued EXACT zero decision `zero_status`; the compatibility helper
    `is_zero` returns a Boolean only when that decision closes and raises
    `ExactDecisionUnknown` otherwise. A heuristic threshold would make an
    `EXACT_CERTIFIED` grade a fiction;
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

# Compiled exact-arithmetic backend (Sage QQbar), used by `is_zero` when available. QQbar decides
# equality of algebraic numbers over the algebraic closure of Q with no primitive-element / minpoly
# construction, so it stays cheap on the number-field TOWERS (e.g. degree-6 CRootOf composites) where
# sympy's minimal_polynomial stalls in Hensel lifting. UNTRUSTED like any tool but for `is_zero` it is
# the exact test itself; it is validated against the sympy path on a battery (`is_zero_battery.py`)
# and, ultimately, against Lean. Absent (not running under the Sage env) -> None -> sympy fallback.
_QQBAR = None


class FieldConstructionError(ValueError):
    """The exact common field could not be constructed."""


class ExactDecisionUnknown(RuntimeError):
    """An exact Boolean decision was requested but the backend did not close it."""


def _qqbar_is_zero(x):
    """Exact zero test of the concrete (symbol-free) algebraic number x via Sage QQbar, or None if
    Sage is unavailable or x is not coercible to an algebraic number (then the caller falls back)."""
    global _QQBAR
    if _QQBAR is None:
        try:
            from sage.all import QQbar, SR                             # noqa: E402
            _QQBAR = (QQbar, SR)
        except Exception:                                             # noqa: BLE001
            _QQBAR = False
    if not _QQBAR:
        return None
    QQbar, SR = _QQBAR
    try:
        return bool(QQbar(SR(x)).is_zero())
    except Exception:                                                 # noqa: BLE001
        return None                                                  # not algebraic / uncoercible


def is_zero(x):
    """Exact Boolean zero test, raising if the exact decision is unavailable.

    Terminal callers normally use `zero_status` and map "unknown" to their typed
    UNRESOLVED outcome. This helper exists for callers that genuinely require a
    Boolean and makes an undecided result impossible to confuse with nonzero.
    """
    status = zero_status(x)
    if status == "unknown":
        raise ExactDecisionUnknown("could not decide exact zero equality")
    return status == "zero"


# Historical synonym kept for callers that want to state intent explicitly.
is_zero_exact = is_zero


def zero_status(x):
    """Three-valued exact zero test: "zero", "nonzero", or "unknown".

    A checker maps "unknown" to UNRESOLVED rather than guessing nonzero."""
    x = sympy.expand(x)
    if x == 0:
        return "zero"
    if x.atoms(sympy.Float):
        return "unknown"
    if getattr(x, "free_symbols", set()):
        simplified = sympy.simplify(x)
        if simplified == 0:
            return "zero"
        eq = simplified.equals(0)
        return {True: "zero", False: "nonzero"}.get(eq, "unknown")
    z = _qqbar_is_zero(x)
    if z is not None:
        return "zero" if z else "nonzero"
    try:
        return "zero" if sympy.minimal_polynomial(x, _T) == _T else "nonzero"
    except (sympy.PolynomialError, NotImplementedError, ValueError, TypeError):
        eq = x.equals(0)
        return {True: "zero", False: "nonzero"}.get(eq, "unknown")


class Field:
    """A fixed number field Q(theta) for exact, fast arithmetic on a known set of
    algebraic quantities.

    A bare `minimal_polynomial` is slow when an expression mixes redundant
    generators sympy will not unify on its own -- e.g. a `GoldenRatio` and a root
    of unity `exp(4*I*pi/5)`, even though sqrt(5) already lives in Q(zeta_5). Given
    the generators up front, this builds a single primitive element theta once,
    exposes the exact algebraic-field domain `K = QQ(theta)`, and lets a caller do
    all arithmetic on domain elements (coefficient vectors, auto-reduced and
    bounded): products/quotients are O(1) and a zero test is `x == field.zero`.
    Rigorous *and* fast -- the substrate the modular checker's admissibility runs
    on, and the reason exact verification here is not a speed compromise.

    Use `field(expr)` to convert an atom (e.g. a quantum dimension or a twist) into
    K, then compose with `+ - * /` and compare against `field.zero`. `is_zero(expr)`
    reduces a stray sympy expression into K for the non-hot paths."""

    def __init__(self, generators):
        gens = []
        seen = set()
        for g in generators:
            g = sympy.sympify(g)
            # F/R tables commonly repeat the same exact algebraic atom hundreds
            # of times. primitive_element treats every list position as a
            # separate generator, so retaining structural duplicates can turn a
            # small cyclotomic field into a large amount of redundant work.
            #
            # This is deliberately only SymPy's exact structural equality: it
            # never identifies distinct expressions from numerical proximity or
            # assumes algebraic equality. The first occurrence fixes the stable
            # generator order.
            if not getattr(g, "is_rational", False) and g not in seen:
                seen.add(g)
                gens.append(g)
        self.theta = None
        self.K = sympy.QQ
        if gens:
            try:
                _minpoly, coeffs = sympy.primitive_element(gens, _T)
                self.theta = sum(c * g for c, g in zip(coeffs, gens))
                self.K = sympy.QQ.algebraic_field(self.theta)
            except Exception as exc:                       # noqa: BLE001
                raise FieldConstructionError(
                    "could not construct the exact common algebraic field") from exc
        self.one = self.K.one
        self.zero = self.K.zero
        self.degree = self.K.mod.degree() if self.theta is not None else 1

    def __call__(self, x):
        """Convert a sympy expression (an atom of the field) to a domain element."""
        return self.K.from_sympy(sympy.sympify(x))

    def is_zero(self, x):
        """Exact zero test in this field, falling back to the field-free exact test
        for anything not expressible in Q(theta). For hot loops, prefer explicit
        domain arithmetic and `== self.zero`."""
        x = sympy.expand(x)
        if x == 0:
            return True
        if getattr(x, "free_symbols", set()):
            return bool(sympy.simplify(x) == 0)
        try:
            return self.K.from_sympy(x) == self.zero
        except Exception:                                  # noqa: BLE001
            return is_zero(x)


def exact_sign(x):
    """Sign (+1 / -1 / 0) of a real algebraic number, or None if undecided."""
    x = sympy.sympify(x)
    if x.is_positive:
        return 1
    if x.is_negative:
        return -1
    status = zero_status(x)
    if status == "zero":
        return 0
    return None


def minpoly(x):
    """The minimal polynomial of x over Q, as a sympy Poly in a fixed symbol."""
    return sympy.Poly(sympy.minimal_polynomial(x, _T), _T)


def galois_conjugates(x):
    """The Galois conjugates of x: the roots of its minimal polynomial over Q."""
    return minpoly(x).all_roots()


def as_root_of_unity(v):
    """If the algebraic number v is a root of unity, return it canonically as
    exp(2*I*pi*k/n) in lowest terms; otherwise None.

    Exact, not a numerical guess. v's minimal polynomial over Q is compared against
    the cyclotomic polynomials Phi_m: a match PROVES v is a primitive m-th root of
    unity -- one of the phi(m) roots of Phi_m (only finitely many m have
    phi(m) = deg, all below a small bound). Those roots are separated on the unit
    circle by >= 2*pi/m, so evaluating v to 30 digits selects which one
    unambiguously (nearest candidate agrees to < 1e-18, next is > 1e-6 away); if the
    selection is ever ambiguous we return None rather than guess.

    R/F-symbols of a modular category lie in a cyclotomic field, so this
    canonicalises a bloated solver expression (nested radicals in GoldenRatio, a
    solved braiding eigenvalue, ...) into the clean form the exact checkers evaluate
    quickly -- turning a minutes-long is_zero on the hexagon residues into seconds,
    with no loss of rigor. Returns None for anything not a root of unity (a real
    quantum dimension, a general algebraic R), so callers keep the exact value."""
    v = sympy.sympify(v)
    if v == 0 or getattr(v, "free_symbols", set()):
        return None
    try:
        p = sympy.Poly(sympy.minimal_polynomial(v, _T), _T)
    except (sympy.PolynomialError, NotImplementedError, ValueError, TypeError):
        return None
    d = p.degree()
    m = next((k for k in range(1, 4 * d * d + 6)
              if sympy.totient(k) == d
              and sympy.Poly(sympy.cyclotomic_poly(k, _T), _T) == p), None)
    if m is None:                                          # minimal polynomial not cyclotomic
        return None
    diffs = sorted((abs(sympy.N(sympy.exp(2 * sympy.I * sympy.pi * sympy.Rational(k, m)) - v, 30)), k)
                   for k in range(m) if sympy.igcd(k, m) == 1)
    if diffs[0][0] > sympy.Rational(1, 10 ** 18) or (len(diffs) > 1 and diffs[1][0] < sympy.Rational(1, 10 ** 6)):
        return None                                        # no clean match / ambiguous -> do not guess
    return sympy.exp(2 * sympy.I * sympy.pi * sympy.Rational(diffs[0][1], m))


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
