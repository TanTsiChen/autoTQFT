"""Source-blind SymPy implementation of the repository exact-root contract.

This module is intentionally independent of every external-source parser.  It
rebuilds and serializes ``spec@v3`` algebraic values using the same mathematical
``(real part, imaginary part)`` exact root order as the Julia/Nemo contract.
No finite decimal selects a root or participates in equality.
"""

import functools
import math
from typing import Any

import sympy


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
            sympy.minimal_polynomial(value, _X), _X, domain=sympy.QQ)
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


def canonical_exact_roots(polynomial: sympy.Poly) -> list[Any]:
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


def decode(value: dict[str, Any]) -> sympy.Expr:
    if not isinstance(value, dict):
        _reject("exact algebraic value is not an object")
    if set(value) == {"rat"}:
        pair = value["rat"]
        if (
                not isinstance(pair, list) or len(pair) != 2 or
                not all(_is_int(item) for item in pair) or pair[1] <= 0 or
                math.gcd(abs(pair[0]), pair[1]) != 1):
            _reject("exact rational value is not canonical")
        return sympy.Rational(pair[0], pair[1])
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
    polynomial = sympy.Poly(
        list(reversed(coefficients)), _X, domain=sympy.ZZ)
    if polynomial.is_irreducible is not True:
        _reject("indexed exact polynomial is reducible")
    roots = canonical_exact_roots(polynomial)
    index = value["root_index"]
    if not 1 <= index <= len(roots):
        _reject("exact algebraic root index is out of range")
    selected = roots[index - 1]
    if serialize(selected) != value:
        _reject("exact algebraic value is not canonically indexed")
    return selected


def serialize(value: Any) -> dict[str, Any]:
    value = sympy.cancel(value)
    if value.is_Rational is True:
        rational = sympy.Rational(value)
        return {"rat": [int(rational.p), int(rational.q)]}
    polynomial = _primitive_minpoly(value)
    if polynomial.degree() == 1:
        leading, constant = polynomial.all_coeffs()
        rational = sympy.Rational(-constant, leading)
        return {"rat": [int(rational.p), int(rational.q)]}
    roots = canonical_exact_roots(polynomial)
    try:
        matches = [
            index for index, root in enumerate(roots, 1)
            if polynomial.same_root(value, root)]
    except (NotImplementedError, sympy.PolynomialError, TypeError,
            ValueError) as exc:
        raise ProductExactAlgebraicOperationalUnavailable(
            "exact root identity comparison is unavailable") from exc
    if len(matches) != 1:
        raise ProductExactAlgebraicOperationalUnavailable(
            "exact value lacks one canonical root identity")
    return {
        "coeffs": [
            int(coefficient)
            for coefficient in reversed(polynomial.all_coeffs())],
        "root_order": ROOT_ORDER,
        "root_index": matches[0],
    }
