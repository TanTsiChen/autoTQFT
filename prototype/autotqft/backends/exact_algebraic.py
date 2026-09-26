"""Exact algebraic arithmetic and canonical scalar value encoding.

Shared Python mathematics for completion and independent verification: exact
common fields, minimal polynomials, root-of-unity recognition and spec@v3
real/imaginary lexicographic root serialization. Numerical values can order
trials but never select an accepted root or decide equality. This module has
no source-parser, solver, category-verdict or database authority.
"""

import functools
import math
from typing import Any

import sympy

from autotqft.evidence import exact_json as CI

_T = sympy.Symbol("_nf_t")


@functools.lru_cache(maxsize=1)
def phase_values_24():
    """Canonical literals and exact values of the selected 24th-root field.

    This finite table selects an arithmetic domain, not valid categories.
    """
    values = tuple(sympy.expand_complex(sympy.exp(
        2 * sympy.pi * sympy.I * sympy.Rational(k, 24))) for k in range(24))
    return tuple((CI.canonical_json(serialize(value)), value) for value in values)


def scalar_field_values(values):
    """Select bounded alphabets in Q(zeta_16) or Q(sqrt(2),sqrt(3),i).

    The latter is Q(zeta_24): its quadratic square classes are +/-1, +/-2,
    +/-3 and +/-6. Selected even quartics have roots +/-u +/-i*v with rational
    u^2, v^2 in classes 1,2,3,6; hence they lie in this same degree-eight field.
    Phi_8/Phi_16 additionally admit their complete primitive-root sets.
    Intersect domains over the WHOLE alphabet: Phi_16 mixed with sqrt(3), for
    example, stays native. This is a sufficient arithmetic selection, not an
    exhaustive field-membership test, category validity or identity.
    Canonical decoding still checks every selected literal and root index.
    """
    decoded, domains = {}, {"sixteenth", "twentyfourth"}
    for value in values:
        key = CI.canonical_json(value)
        if key in decoded:
            continue
        if set(value) != {"rat"}:
            coefficients = value.get("coeffs", ())
            memberships = set()
            if len(coefficients) == 3:
                c, b, a = coefficients
                discriminant = b*b - 4*a*c
                for square_class in (-6, -3, -2, -1, 2, 3, 6):
                    square, remainder = divmod(discriminant, square_class)
                    if not remainder and square > 0 and math.isqrt(square)**2 == square:
                        memberships.add("twentyfourth")
                        if square_class in (-1, 2, -2):
                            memberships.add("sixteenth")
            elif tuple(coefficients) == (1, 0, 0, 0, 0, 0, 0, 0, 1):
                memberships.add("sixteenth")
            elif len(coefficients) == 5 and coefficients[1] == coefficients[3] == 0:
                c, _, b, _, a = coefficients
                if tuple(coefficients) == (1, 0, 0, 0, 1):
                    memberships.add("sixteenth")
                # For a*x^4+b*x^2+c, |x|^2=sqrt(c/a). Negative
                # discriminant gives u^2=(2*sqrt(a*c)-b)/(4*a) and
                # v^2=(2*sqrt(a*c)+b)/(4*a). Test their square classes
                # using numerator*denominator; no approximate root test.
                if a > 0 and a*c > 0 and b*b < 4*a*c:
                    radius = math.isqrt(a*c)
                    if radius*radius == a*c and all(
                            any((square := product//d) > 0 and product % d == 0
                                and math.isqrt(square)**2 == square for d in (1,2,3,6))
                            for product in ((2*radius-b)*4*a, (2*radius+b)*4*a)):
                        memberships.add("twentyfourth")
            domains &= memberships
            if not domains:
                return None
        decoded[key] = decode(value)
    return decoded

# Compiled exact-arithmetic backend (Sage QQbar), used by `is_zero` when available. QQbar decides
# equality of algebraic numbers over the algebraic closure of Q with no primitive-element / minpoly
# construction, so it stays cheap on the number-field TOWERS (e.g. degree-6 CRootOf composites) where
# sympy's minimal_polynomial stalls in Hensel lifting. UNTRUSTED like any tool but for `is_zero` it is
# the exact test itself. Selected substrate controls live in
# `numberfield_test.py --full-composita`; they use exact expectations, not
# numerical proximity. A pass is not Lean evidence or qualification of an
# untested backend. Absent (outside Sage) -> None -> sympy fallback.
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
    bounded in degree). Arithmetic cost still depends on field degree and
    coefficient height; a field-element zero test is exact equality to zero.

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
            # assumes algebraic equality. Keep first occurrence within each
            # equal-priority group below.
            if not getattr(g, "is_rational", False) and g not in seen:
                seen.add(g)
                gens.append(g)
        # A larger known cyclotomic generator can avoid repeated extension
        # factorization for its contained phases. This only permutes the full
        # alphabet; exact primitive-element coordinates still prove every
        # embedding, with no assumed containment or dropped generator.
        def cyclotomic_degree(g):
            phase = _explicit_rational_exponential_phase(g)
            return 0 if phase is None else int(sympy.totient(phase.q))
        gens.sort(key=cyclotomic_degree, reverse=True)
        self._generator_coordinates = {}
        self.theta = None
        self.K = sympy.QQ
        if gens:
            try:
                try:
                    # The primitive-element algorithm already computes these
                    # exact embeddings; do not solve each one again on coercion.
                    polynomial, coeffs, reps = sympy.primitive_element(gens, _T, ex=True)
                    if len(coeffs) != len(gens) or len(reps) != len(gens):
                        raise ValueError("incomplete primitive-element coordinates")
                    theta = sum(c * g for c, g in zip(coeffs, gens))
                    domain = sympy.QQ.algebraic_field(sympy.AlgebraicNumber((
                        sympy.Poly(polynomial, _T), theta)))
                    coordinates = {g: tuple(rep) for g, rep in zip(gens, reps)}
                    self.theta, self.K = theta, domain
                    self._generator_coordinates = coordinates
                except Exception:                         # noqa: BLE001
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
        x = sympy.sympify(x)
        coordinates = self._generator_coordinates.get(x)
        if coordinates is not None:
            return self.K.new(list(coordinates))
        return self.K.from_sympy(x)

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
    x = sympy.sympify(x)
    if x.is_AlgebraicNumber:
        # In the field Q[t]/h, resultant_t(h, X-g(t)) is the characteristic
        # polynomial of multiplication by g. Characteristic zero and h
        # irreducible make it a power of the minimal polynomial; square-free
        # reduction recovers that polynomial, including proper subfields.
        # This retains exact coordinates and avoids expression expansion (and
        # SymPy's negative-power AlgebraicNumber minpoly failure).
        variable = sympy.Dummy("_nf_coordinate")
        h = x.minpoly.as_expr(variable)
        g = sympy.Poly(x.coeffs(), variable, domain=sympy.QQ).as_expr()
        return sympy.Poly(sympy.resultant(h, _T - g, variable), _T,
                          domain=sympy.QQ).sqf_part().monic()
    return sympy.Poly(sympy.minimal_polynomial(x, _T), _T)


def galois_conjugates(x):
    """The Galois conjugates of x: the roots of its minimal polynomial over Q."""
    return minpoly(x).all_roots()


@functools.lru_cache(maxsize=None)
def inverse_totient_orders(degree):
    """All positive integers ``n`` with ``phi(n) == degree``.

    This is a complete finite enumeration, not a conductor search window.  If
    ``p`` divides ``n``, then ``p - 1`` divides ``phi(n)``.  Hence every prime
    divisor of a preimage is one more than a divisor of ``degree``.  For each
    such prime we enumerate exactly the powers ``p**a`` whose contribution

        phi(p**a) = p**(a - 1) * (p - 1)

    divides ``degree``, and exhaust the finite products of distinct prime-power
    choices.  The final exact totient equality is retained as a defensive
    check.  In particular, there is no empirical maximum order.
    """
    if (not isinstance(degree, int) or isinstance(degree, bool) or
            degree < 1):
        raise ValueError("inverse-totient degree must be a positive integer")

    primes = sorted({
        int(divisor + 1)
        for divisor in sympy.divisors(degree)
        if sympy.isprime(divisor + 1)
    })
    choices = []
    for prime in primes:
        prime_choices = []
        totient_factor = prime - 1
        prime_power = prime
        while degree % totient_factor == 0:
            prime_choices.append((totient_factor, prime_power))
            totient_factor *= prime
            prime_power *= prime
        choices.append(prime_choices)

    answers = set()

    def visit(position, remaining, order):
        if position == len(choices):
            if remaining == 1 and sympy.totient(order) == degree:
                answers.add(order)
            return
        visit(position + 1, remaining, order)
        for contribution, prime_power in choices[position]:
            if remaining % contribution == 0:
                visit(
                    position + 1,
                    remaining // contribution,
                    order * prime_power)

    visit(0, degree, 1)
    return tuple(sorted(answers))


@functools.lru_cache(maxsize=None)
def root_of_unity_orders_in_field_degree(field_degree):
    """All possible orders of roots of unity in a number field of this degree.

    If ``z`` has order ``n`` and lies in ``K``, then
    ``Q(z) = Q(zeta_n)`` and the tower law gives
    ``phi(n) = [Q(z):Q]`` dividing ``[K:Q]``.  Conversely this routine only
    proposes the finite set allowed by that necessary theorem; callers still
    check the candidate element by exact field arithmetic.
    """
    if (not isinstance(field_degree, int) or isinstance(field_degree, bool) or
            field_degree < 1):
        raise ValueError("number-field degree must be a positive integer")
    orders = set()
    for subdegree in sympy.divisors(field_degree):
        orders.update(inverse_totient_orders(int(subdegree)))
    return tuple(sorted(orders))


def _explicit_rational_exponential_phase(v):
    """Recognise an exact ``exp(2*pi*I*h)`` syntax with rational ``h``."""
    if v.func != sympy.exp or len(v.args) != 1:
        return None
    phase = sympy.simplify(v.args[0] / (2 * sympy.pi * sympy.I))
    if not isinstance(phase, sympy.Rational):
        return None
    return phase % 1


@functools.lru_cache(maxsize=None)
def root_of_unity_data(v):
    """Return an exact canonical root-of-unity record, or ``None``.

    The result is ``(canonical_value, phase, order)`` with
    ``canonical_value = exp(2*pi*I*phase)``, ``phase`` in ``[0,1)``, and the
    proved multiplicative ``order``.  The minimal polynomial is compared only
    against the complete inverse-totient list.  Its particular conjugate is
    then identified using the polynomial's proved root-separation bound.

    Numerical approximations may order the conjugate trials for speed.  No
    tolerance, nearest-root decision, or library root-array position can admit
    a result. Both arguments of ``same_root`` are proved roots of the same
    exact cyclotomic polynomial before its separation test is used.
    """
    v = sympy.sympify(v)
    if v == 0 or getattr(v, "free_symbols", set()):
        return None

    explicit_phase = _explicit_rational_exponential_phase(v)
    if explicit_phase is not None:
        order = int(explicit_phase.q)
        return (
            sympy.exp(2 * sympy.I * sympy.pi * explicit_phase),
            explicit_phase,
            order)

    try:
        polynomial = minpoly(v)
    except (
            sympy.PolynomialError, NotImplementedError,
            ValueError, TypeError):
        return None
    degree = polynomial.degree()
    order = next((
        candidate_order
        for candidate_order in inverse_totient_orders(degree)
        if sympy.Poly(
            sympy.cyclotomic_poly(candidate_order, _T), _T,
            domain=polynomial.domain) ==
        polynomial), None)
    if order is None:
        return None
    if degree == 1:
        phase = sympy.Rational(0 if order == 1 else 1, order)
        return sympy.exp(2 * sympy.I * sympy.pi * phase), phase, order
    # Only embedded root comparison needs an expression. Passing an
    # AlgebraicNumber into evalf would ask its buggy minpoly_of_element path
    # to recompute the polynomial just proved from exact coordinates above.
    comparison_value = v.as_expr() if v.is_AlgebraicNumber else v

    candidates = [
        (
            exponent,
            sympy.exp(
                2 * sympy.I * sympy.pi *
                sympy.Rational(exponent, order)))
        for exponent in range(order)
        if sympy.igcd(exponent, order) == 1
    ]
    # Proposal ordering only. The exact polynomial separation test decides
    # identity. Evaluate separately: an exactly zero difference can otherwise
    # make numerical ordering chase unbounded cancellation precision.
    try:
        approximate_value = complex(sympy.N(comparison_value, 40))
        candidates.sort(
            key=lambda row: abs(complex(sympy.N(row[1], 40)) - approximate_value))
    except (TypeError, ValueError):
        pass
    for exponent, candidate in candidates:
        try:
            # minimal_polynomial(v) == Phi_order and gcd(exponent, order)==1
            # establish both root premises. This reuses SymPy's root-separation
            # algorithm, also used by the repository exact-value codec, and
            # avoids rebuilding an isomorphic number field for each candidate.
            if polynomial.same_root(comparison_value, candidate):
                phase = sympy.Rational(exponent, order)
                return candidate, phase, order
        except Exception:                                  # noqa: BLE001
            continue
    return None


def as_root_of_unity(v):
    """Return the exact canonical root-of-unity value, or ``None``.

    This compatibility surface delegates to :func:`root_of_unity_data`; see
    that function for the complete inverse-totient and exact-embedding
    contract.
    """
    data = root_of_unity_data(v)
    return None if data is None else data[0]


ROOT_ORDER = "real_imag_lex_exact@v1"
_X = sympy.Symbol("_product_exact_root")


class ProductExactAlgebraicRejected(ValueError):
    """The exact algebraic value violates the canonical input contract."""


class ProductExactAlgebraicOperationalUnavailable(RuntimeError):
    """The exact backend could not complete a required algebraic operation."""


def _reject(message: str) -> None:
    raise ProductExactAlgebraicRejected(message)


def _is_int(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def _primitive_minpoly(value: Any) -> sympy.Poly:
    try:
        polynomial = sympy.Poly(
            minpoly(value).as_expr(_X), _X, domain=sympy.QQ)
        _denominator, integral = polynomial.clear_denoms(convert=True)
        _content, primitive = integral.primitive()
        if primitive.LC() < 0:
            primitive = -primitive
        primitive = sympy.Poly(primitive, _X, domain=sympy.ZZ)
        if primitive.degree() < 1 or primitive.is_irreducible is not True:
            raise ValueError("minimal polynomial is not irreducible")
        return primitive
    except (NotImplementedError, sympy.PolynomialError, TypeError,
            ValueError) as exc:
        raise ProductExactAlgebraicOperationalUnavailable(
            "exact minimal-polynomial computation is unavailable") from exc


def _exact_zero(value: Any) -> bool:
    value = sympy.cancel(value)
    if value == 0:
        return True
    polynomial = _primitive_minpoly(value)
    return polynomial.degree() == 1 and polynomial.monic().as_expr() == _X


def _exact_root_objects(polynomial: sympy.Poly) -> list[Any]:
    try:
        constructor = sympy.polys.rootoftools.ComplexRootOf._new
        roots = [
            constructor(polynomial, index)
            for index in range(polynomial.degree())]
    except (AttributeError, NotImplementedError, sympy.PolynomialError,
            TypeError, ValueError) as exc:
        raise ProductExactAlgebraicOperationalUnavailable(
            "exact isolating-root construction is unavailable") from exc
    if len(roots) != polynomial.degree() or any(
            not hasattr(root, "_get_interval") for root in roots):
        raise ProductExactAlgebraicOperationalUnavailable(
            "exact isolating-root construction is incomplete")
    return roots


def _interval_real_bounds(root: Any, interval: Any) -> tuple[Any, Any]:
    return ((interval.a, interval.b) if root.is_real is True else
            (interval.ax, interval.bx))


def _interval_imag_bounds(root: Any, interval: Any) -> tuple[Any, Any]:
    return ((sympy.Integer(0), sympy.Integer(0))
            if root.is_real is True else (interval.ay, interval.by))


@functools.lru_cache(maxsize=None)
def _real_complex_realpart_collision_possible(
        coefficients: tuple[int, ...]) -> bool:
    u = sympy.Symbol("_product_root_real_part", real=True)
    v = sympy.Symbol("_product_root_imag_part", real=True)
    expression = sum(
        sympy.Integer(coefficient) * _X ** exponent
        for exponent, coefficient in enumerate(coefficients))
    try:
        substituted = sympy.expand_complex(
            expression.subs(_X, u + sympy.I * v))
        real_part, imaginary_part = substituted.as_real_imag()
        real_polynomial = sympy.Poly(
            sympy.expand(real_part), u, v, domain=sympy.QQ)
        imaginary_quotient = sympy.Poly(
            sympy.cancel(sympy.expand(imaginary_part) / v),
            u, v, domain=sympy.QQ)
        resultant = sympy.Poly(sympy.resultant(
            real_polynomial.as_expr(), imaginary_quotient.as_expr(), v),
            u, domain=sympy.QQ)
        original = sympy.Poly(expression.subs(_X, u), u, domain=sympy.QQ)
        return sympy.gcd(resultant, original).degree() > 0
    except (NotImplementedError, sympy.PolynomialError, TypeError,
            ValueError, ZeroDivisionError) as exc:
        raise ProductExactAlgebraicOperationalUnavailable(
            "exact real-part collision analysis is unavailable") from exc


def _compare_real_complex(
        polynomial: sympy.Poly, real_root: Any, complex_root: Any) -> int:
    if real_root.is_real is not True or complex_root.is_real is not False:
        _reject("exact root merge received roots of the wrong kind")
    real_interval = real_root._get_interval()
    complex_interval = complex_root._get_interval()
    real_lower, real_upper = _interval_real_bounds(real_root, real_interval)
    complex_lower, complex_upper = _interval_real_bounds(
        complex_root, complex_interval)
    if real_upper < complex_lower:
        return -1
    if complex_upper < real_lower:
        return 1
    coefficients = tuple(
        int(coefficient) for coefficient in reversed(
            polynomial.all_coeffs()))
    same_real_part = (
        _real_complex_realpart_collision_possible(coefficients) and
        _exact_zero(
            real_root -
            (complex_root + sympy.conjugate(complex_root)) / 2))
    if same_real_part:
        while True:
            lower, upper = _interval_imag_bounds(
                complex_root, complex_interval)
            if upper < 0:
                return 1
            if lower > 0:
                return -1
            complex_interval = complex_interval.refine()
    while True:
        real_lower, real_upper = _interval_real_bounds(
            real_root, real_interval)
        complex_lower, complex_upper = _interval_real_bounds(
            complex_root, complex_interval)
        if real_upper < complex_lower:
            return -1
        if complex_upper < real_lower:
            return 1
        real_interval = real_interval.refine()
        complex_interval = complex_interval.refine()


@functools.lru_cache(maxsize=None)
def _complex_realpart_polynomial(
        coefficients: tuple[int, ...]) -> sympy.Poly:
    u = sympy.Symbol("_product_complex_root_real_part", real=True)
    v = sympy.Symbol("_product_complex_root_imag_part", real=True)
    expression = sum(
        sympy.Integer(coefficient) * _X ** exponent
        for exponent, coefficient in enumerate(coefficients))
    try:
        substituted = sympy.expand_complex(
            expression.subs(_X, u + sympy.I * v))
        real_part, imaginary_part = substituted.as_real_imag()
        real_polynomial = sympy.Poly(
            sympy.expand(real_part), u, v, domain=sympy.QQ)
        imaginary_quotient = sympy.Poly(
            sympy.cancel(sympy.expand(imaginary_part) / v),
            u, v, domain=sympy.QQ)
        result = sympy.Poly(sympy.resultant(
            real_polynomial.as_expr(), imaginary_quotient.as_expr(), v),
            u, domain=sympy.QQ).sqf_part()
        if result.degree() < 1:
            raise ValueError("complex real-part polynomial is constant")
        return result
    except (NotImplementedError, sympy.PolynomialError, TypeError,
            ValueError, ZeroDivisionError) as exc:
        raise ProductExactAlgebraicOperationalUnavailable(
            "exact complex-root real-part projection is unavailable") from exc


def _complex_realpart_ordinal(projection: sympy.Poly, root: Any) -> int:
    interval = root._get_interval()
    while True:
        lower, upper = _interval_real_bounds(root, interval)
        width = upper - lower
        if width <= 0:
            raise ProductExactAlgebraicOperationalUnavailable(
                "complex-root real isolator has nonpositive width")
        try:
            projected = projection.intervals(eps=width / 4)
        except (NotImplementedError, sympy.PolynomialError, TypeError,
                ValueError) as exc:
            raise ProductExactAlgebraicOperationalUnavailable(
                "complex-root real-part isolation is unavailable") from exc
        if any(multiplicity != 1 for _bounds, multiplicity in projected):
            raise ProductExactAlgebraicOperationalUnavailable(
                "complex-root real-part projection is not square-free")
        candidates = [
            index for index, ((left, right), _multiplicity) in
            enumerate(projected, 1)
            if not (upper < left or right < lower)]
        if len(candidates) == 1:
            return candidates[0]
        if not candidates:
            raise ProductExactAlgebraicOperationalUnavailable(
                "complex-root real part escaped its exact projection")
        interval = interval.refine()


def _compare_complex(
        left: Any, right: Any, ordinals: dict[Any, int]) -> int:
    if left == right:
        return 0
    left_ordinal = ordinals[left]
    right_ordinal = ordinals[right]
    if left_ordinal != right_ordinal:
        return -1 if left_ordinal < right_ordinal else 1
    left_interval = left._get_interval()
    right_interval = right._get_interval()
    while True:
        left_lower, left_upper = _interval_imag_bounds(left, left_interval)
        right_lower, right_upper = _interval_imag_bounds(right, right_interval)
        if left_upper < right_lower:
            return -1
        if right_upper < left_lower:
            return 1
        left_interval = left_interval.refine()
        right_interval = right_interval.refine()


def _compare_roots(
        polynomial: sympy.Poly, left: Any, right: Any,
        ordinals: dict[Any, int]) -> int:
    if left == right:
        return 0
    if left.is_real is True and right.is_real is True:
        return -1 if left < right else 1
    if left.is_real is True and right.is_real is False:
        return _compare_real_complex(polynomial, left, right)
    if left.is_real is False and right.is_real is True:
        return -_compare_real_complex(polynomial, right, left)
    if left.is_real is False and right.is_real is False:
        return _compare_complex(left, right, ordinals)
    raise ProductExactAlgebraicOperationalUnavailable(
        "exact root reality classification is incomplete")


def _quadratic_tower_roots(polynomial: sympy.Poly) -> list[Any] | None:
    """Exact ordered radicals avoid repeated RootOf isolation in common fields.

    For an even quartic, solve the quadratic in x^2. Its discriminant and
    exact signs distinguish real, imaginary, mixed and off-axis roots;
    each returned list is in the same real/imaginary lexicographic order.
    An undecided sign leaves the complete generic isolating-root path intact.
    """
    degree = polynomial.degree()
    if degree not in (2, 4) or polynomial.domain not in (sympy.ZZ, sympy.QQ):
        return None
    if degree == 2:
        a, b, c = polynomial.all_coeffs()
        discriminant = b*b - 4*a*c
        if discriminant == 0:
            return None
        center = -b/(2*a)
        delta = sympy.sqrt(discriminant)/(2*abs(a))
        return [center-delta, center+delta]
    a, odd3, b, odd1, c = polynomial.all_coeffs()
    discriminant = b*b - 4*a*c
    if odd3 or odd1 or discriminant == 0:
        return None
    if discriminant < 0:
        # ac>0 and sqrt(c/a)>abs(b/(2a)), so both squared magnitudes
        # are strictly positive. For z=u+iv they give u^2-v^2=-b/(2a)
        # and (u^2+v^2)^2=c/a. Thus these are all four distinct roots,
        # ordered first by real part (-u,+u), then by imaginary part.
        radius, center = sympy.sqrt(c/a), -b/(2*a)
        u = sympy.sqrtdenest(sympy.sqrt((radius+center)/2))
        v = sympy.sqrtdenest(sympy.sqrt((radius-center)/2))
        return [-u-sympy.I*v, -u+sympy.I*v, u-sympy.I*v, u+sympy.I*v]
    center, delta = -b/(2*a), sympy.sqrt(discriminant)/(2*abs(a))
    lower, upper = center-delta, center+delta
    signs = (exact_sign(lower), exact_sign(upper))
    if signs == (1, 1):
        small, large = [sympy.sqrtdenest(sympy.sqrt(value)) for value in (lower, upper)]
        return [-large, -small, small, large]
    if signs == (-1, -1):
        large, small = [sympy.sqrtdenest(sympy.sqrt(-value)) for value in (lower, upper)]
        return [-sympy.I*large, -sympy.I*small, sympy.I*small, sympy.I*large]
    if signs == (-1, 1):
        real = sympy.sqrtdenest(sympy.sqrt(upper))
        imaginary = sympy.sqrtdenest(sympy.sqrt(-lower))
        return [-real, -sympy.I*imaginary, sympy.I*imaginary, real]
    return None


def canonical_exact_roots(polynomial: sympy.Poly) -> list[Any]:
    # For Phi_m all roots are exactly the primitive m-th roots. Cosine is
    # strictly decreasing on [0, pi]; the two roots with equal real part have
    # opposite imaginary signs. Thus integer phase ordering gives precisely
    # the contract's real/imaginary lexicographic order, without isolation or
    # treating conjugate roots as unrelated algebraic generators downstream.
    # The complete inverse-totient list is only a proposal; polynomial equality
    # proves applicability. Other irreducible polynomials keep the old path.
    degree = polynomial.degree()
    order = next((n for n in inverse_totient_orders(degree)
                  if polynomial == sympy.Poly(sympy.cyclotomic_poly(n, _X), _X)), None)
    radius = sympy.Integer(1)
    if (order is None and polynomial.domain in (sympy.ZZ, sympy.QQ)
            and degree >= 2 and degree & (degree - 1) == 0
            and len(polynomial.terms()) == 2 and polynomial.TC() * polynomial.LC() > 0):
        # For a*x^(2^k)+c with c/a>0 the complete roots are the positive
        # radius (c/a)^(1/2^k) times primitive 2^(k+1)-th roots of unity.
        # Positive real scaling preserves the exact root order. Keeping the
        # shared phase explicit avoids independent RootOf extension searches
        # for coefficients such as zeta_16/sqrt(2) in a changed vertex gauge.
        order = 2 * degree
        radius = (polynomial.TC() / polynomial.LC()) ** sympy.Rational(1, degree)
    if order is not None:
        exponents = sorted(
            (e for e in range(order) if math.gcd(e, order) == 1),
            key=lambda e: (-min(e, order - e), 0 if 2 * e > order else 1))
        return [radius * sympy.exp(2 * sympy.pi * sympy.I * sympy.Rational(e, order))
                for e in exponents]
    radicals = _quadratic_tower_roots(polynomial)
    if radicals is not None:
        return radicals
    roots = _exact_root_objects(polynomial)
    coefficients = tuple(
        int(coefficient) for coefficient in reversed(
            polynomial.all_coeffs()))
    nonreal = [root for root in roots if root.is_real is False]
    projection = (
        _complex_realpart_polynomial(coefficients) if nonreal else None)
    ordinals = {
        root: _complex_realpart_ordinal(projection, root)
        for root in nonreal}
    ordered = sorted(
        roots,
        key=functools.cmp_to_key(
            lambda left, right: _compare_roots(
                polynomial, left, right, ordinals)))
    if len(ordered) != polynomial.degree():
        raise ProductExactAlgebraicOperationalUnavailable(
            "exact canonical root merge is incomplete")
    return ordered


@functools.lru_cache(maxsize=None)
def _irreducible_literal_polynomial(coefficients):
    return bool(sympy.Poly(
        list(reversed(coefficients)), _X, domain=sympy.ZZ).is_irreducible)


def validate_literal(value):
    """Check canonical rational/indexed-root syntax without isolating roots.

    An irreducible polynomial over Q has exactly its degree many distinct
    complex roots. Its primitive positive-leading integer representative and
    one in-range canonical index specify a value; decoding still establishes
    the exact selected embedding. This is not a category or identity proof.
    The input is returned unchanged, never reduced or repaired.
    """
    if not isinstance(value, dict):
        _reject("exact algebraic value is not an object")
    if set(value) == {"rat"}:
        pair = value["rat"]
        if (
                not isinstance(pair, list) or len(pair) != 2 or
                not all(_is_int(item) for item in pair) or pair[1] <= 0 or
                math.gcd(abs(pair[0]), pair[1]) != 1):
            _reject("exact rational value is not canonical")
        return value
    if set(value) != {"coeffs", "root_order", "root_index"}:
        _reject("exact algebraic value has an unknown field set")
    coefficients = value["coeffs"]
    if (
            not isinstance(coefficients, list) or len(coefficients) < 3 or
            not all(_is_int(item) for item in coefficients) or
            coefficients[-1] <= 0 or
            functools.reduce(
                math.gcd, (abs(item) for item in coefficients), 0) != 1 or
            value["root_order"] != ROOT_ORDER or
            not _is_int(value["root_index"])):
        _reject("indexed exact algebraic value is not canonical")
    if not _irreducible_literal_polynomial(tuple(coefficients)):
        _reject("indexed exact polynomial is reducible")
    if not 1 <= value["root_index"] < len(coefficients):
        _reject("exact algebraic root index is out of range")
    return value


def decode(value: dict[str, Any]) -> sympy.Expr:
    validate_literal(value)
    if "rat" in value:
        return sympy.Rational(*value["rat"])
    polynomial = sympy.Poly(
        list(reversed(value["coeffs"])), _X, domain=sympy.ZZ)
    roots = canonical_exact_roots(polynomial)
    index = value["root_index"]
    selected = roots[index - 1]
    if serialize(selected) != value:
        _reject("exact algebraic value is not canonically indexed")
    return selected


def _cyclotomic_field_root_index(field, value, polynomial):
    """Local finite proof of the canonical index in a supplied cyclotomic field.

    Check every distinct candidate against the minimal polynomial and exhaust
    its degree. Exact conjugation decides equal real parts; certified balls
    decide only the sign of a component already known to be nonzero. Thus no
    decimal tolerance, approximate root selection or precision cap is used.
    """
    phase = _explicit_rational_exponential_phase(field.ext.as_expr())
    if phase is None:
        return None
    from flint import acb, ctx, fmpq
    if list(field.mod.to_list()) != sympy.Poly(
            sympy.cyclotomic_poly(int(phase.q), _X), _X).all_coeffs():
        raise ProductExactAlgebraicOperationalUnavailable(
            "field polynomial does not match its cyclotomic embedding")

    def evaluate(coefficients, argument):
        result = argument * 0
        for coefficient in coefficients:
            result = result * argument + coefficient
        return result
    roots = {evaluate(value.to_list(), field.unit**e)
             for e in range(int(phase.q)) if math.gcd(e, int(phase.q)) == 1}
    coefficients = [field.convert(c) for c in polynomial.all_coeffs()]
    if (len(roots) != polynomial.degree() or value not in roots or
            any(evaluate(coefficients, root) != field.zero for root in roots)):
        raise ProductExactAlgebraicOperationalUnavailable(
            "cyclotomic coordinates did not exhaust the exact root set")
    inverse, ordinal = field.unit**-1, 1
    for root in roots - {value}:
        difference = root - value
        real_zero = difference + evaluate(difference.to_list(), inverse) == field.zero
        coefficients = [fmpq(int(c.numerator), int(c.denominator)) for c in difference.to_list()]
        precision = 64
        while True:
            # scientific-ref: Python_FLINT_certified_balls@0.9.0
            with ctx.workprec(precision):
                generator = acb(fmpq(int(2*phase.p), int(phase.q))).exp_pi_i()
                rectangle = evaluate(coefficients, generator)
                part = rectangle.imag if real_zero else rectangle.real
                if part < 0:
                    ordinal += 1
                    break
                if part > 0:
                    break
            precision *= 2
    return ordinal


def serialize(value: Any, *, field=None) -> dict[str, Any]:
    """Canonical exact literal, retaining supplied fixed-field coordinates."""
    if field is not None:
        if isinstance(value, (bool, float, complex)) or (
                isinstance(value, sympy.Basic) and value.has(sympy.Float)):
            _reject("field scalar must be exact, not a float or boolean")
        element = field.convert(value)
        value = (field.to_alg_num(element) if field.is_AlgebraicField and
                 not element.is_ground else field.to_sympy(element))
    value = sympy.sympify(value)
    # Number-field coordinates are already exact and reduced. Generic cancel
    # can expand/print their RootOf embedding merely to reorder generators.
    if not value.is_AlgebraicNumber:
        value = sympy.cancel(value)
    if value.is_Rational is True:
        rational = sympy.Rational(value)
        return {"rat": [int(rational.p), int(rational.q)]}
    polynomial = _primitive_minpoly(value)
    if polynomial.degree() == 1:
        leading, constant = polynomial.all_coeffs()
        rational = sympy.Rational(-constant, leading)
        return {"rat": [int(rational.p), int(rational.q)]}
    try:
        match = (_cyclotomic_field_root_index(field, element, polynomial)
                 if field is not None and field.is_AlgebraicField and polynomial.degree() > 4 else None)
    except (NotImplementedError, sympy.PolynomialError, TypeError, ValueError) as exc:
        raise ProductExactAlgebraicOperationalUnavailable(
            "exact cyclotomic root ordering is unavailable") from exc
    roots = canonical_exact_roots(polynomial) if match is None else []
    comparison_value = value.as_expr() if value.is_AlgebraicNumber else value
    try:
        # The exact irreducible minimal polynomial has distinct roots in
        # characteristic zero, and canonical_exact_roots lists all of them.
        # One proved match therefore determines the unique canonical index.
        match = match or next((
            index for index, root in enumerate(roots, 1)
            if comparison_value == root or
            polynomial.same_root(comparison_value, root)), None)
    except (NotImplementedError, sympy.PolynomialError, TypeError,
            ValueError) as exc:
        raise ProductExactAlgebraicOperationalUnavailable(
            "exact root identity comparison is unavailable") from exc
    if match is None:
        raise ProductExactAlgebraicOperationalUnavailable(
            "exact value lacks one canonical root identity")
    return {
        "coeffs": [
            int(coefficient)
            for coefficient in reversed(polynomial.all_coeffs())],
        "root_order": ROOT_ORDER,
        "root_index": match,
    }
