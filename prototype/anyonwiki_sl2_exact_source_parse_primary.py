#!/usr/bin/env python3
"""Closed primary exact-expression parser for AnyonWiki ``S+h`` pages.

This module parses one already authenticated source-token occurrence.  It does
not validate a modular datum, compare a category, judge the source, or assign a
record disposition.  Unsupported or source-underdetermined syntax becomes a
typed unresolved expression; missing exact-algebra runtime support remains an
operational failure.

The parser is deliberately handwritten.  It never calls ``sympify``, a LaTeX
converter, ``eval``, or a floating root selector.
"""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
import functools
import hashlib
import math
import re
from typing import Any

import sympy

import canonical_identity as CI
import external_record_native_claim_profile as NATIVE


PROOF_SCHEMA = "anyonwiki-exact-nonnegative-branch-proof@v1-candidate"
_X = sympy.Symbol("_anyonwiki_source_root_x")
_MINPOLY_X = sympy.Symbol("_anyonwiki_exact_value_x")


class AnyonWikiSL2PrimaryParseRejected(ValueError):
    """The caller-supplied token/span/alias envelope is malformed."""


class AnyonWikiSL2PrimaryParseOperationalUnavailable(RuntimeError):
    """An exact backend operation is unavailable; no source verdict follows."""


class _TypedUnresolved(Exception):
    def __init__(self, code: str, detail: str):
        super().__init__(detail)
        self.code = code
        self.detail = detail


@dataclass(frozen=True)
class _Node:
    value: Any
    instructions: tuple[dict[str, Any], ...]
    artifacts: tuple[tuple[str, bytes], ...] = ()
    formal_kind: str | None = None


def _reject(message: str) -> None:
    raise AnyonWikiSL2PrimaryParseRejected(message)


def _unresolved(code: str, detail: str) -> None:
    raise _TypedUnresolved(code, detail)


def _canonical_artifacts(*nodes: _Node) -> tuple[tuple[str, bytes], ...]:
    merged: dict[str, bytes] = {}
    for node in nodes:
        for artifact_id, raw in node.artifacts:
            if artifact_id in merged and merged[artifact_id] != raw:
                _reject("one proof artifact identity binds different bytes")
            merged[artifact_id] = raw
    return tuple(sorted(merged.items()))


def _primitive_minpoly(value: Any) -> sympy.Poly:
    try:
        polynomial = sympy.Poly(
            sympy.minimal_polynomial(value, _MINPOLY_X),
            _MINPOLY_X, domain=sympy.QQ)
        _denominator, integral = polynomial.clear_denoms(convert=True)
        _content, primitive = integral.primitive()
        if primitive.LC() < 0:
            primitive = -primitive
        if primitive.degree() < 1 or primitive.is_irreducible is not True:
            raise ValueError("minimal polynomial is not irreducible")
        return primitive
    except (NotImplementedError, sympy.PolynomialError, TypeError,
            ValueError) as exc:
        raise AnyonWikiSL2PrimaryParseOperationalUnavailable(
            "exact minimal-polynomial computation is unavailable") from exc


def _exact_zero(value: Any) -> bool:
    value = sympy.cancel(value)
    if value == 0:
        return True
    polynomial = _primitive_minpoly(value)
    return polynomial.degree() == 1 and polynomial.monic().as_expr() == (
        _MINPOLY_X)


def _interval_real_bounds(root: Any, interval: Any) -> tuple[Any, Any]:
    if root.is_real is True:
        return interval.a, interval.b
    return interval.ax, interval.bx


def _interval_imag_bounds(root: Any, interval: Any) -> tuple[Any, Any]:
    if root.is_real is True:
        return sympy.Integer(0), sympy.Integer(0)
    return interval.ay, interval.by


def _exact_root_objects(polynomial: sympy.Poly) -> list[Any]:
    """Return unsimplified exact roots so every root retains its isolator."""
    try:
        constructor = sympy.polys.rootoftools.ComplexRootOf._new
        roots = [
            constructor(polynomial, index)
            for index in range(polynomial.degree())]
    except (AttributeError, NotImplementedError, sympy.PolynomialError,
            TypeError, ValueError) as exc:
        raise AnyonWikiSL2PrimaryParseOperationalUnavailable(
            "exact isolating-root construction is unavailable") from exc
    if len(roots) != polynomial.degree() or any(
            not hasattr(root, "_get_interval") for root in roots):
        raise AnyonWikiSL2PrimaryParseOperationalUnavailable(
            "exact isolating-root construction is incomplete")
    return roots


@functools.lru_cache(maxsize=None)
def _real_complex_realpart_collision_possible(
        coefficients: tuple[int, ...]) -> bool:
    """Decide whether a real root can equal a nonreal root's real part.

    For ``f(u + i v) = A(u,v) + i v C(u,v)``, the resultant of ``A`` and
    ``C`` in ``v`` vanishes at every real part of a nonreal root.  The input
    minimal polynomial is irreducible, so a nontrivial gcd with that resultant
    is the exact condition under which a real/nonreal real-part collision may
    occur.  A zero gcd gives a proof that interval refinement must terminate;
    it is not an empirical iteration limit.
    """
    u = sympy.Symbol("_anyonwiki_root_real_part", real=True)
    v = sympy.Symbol("_anyonwiki_root_imag_part", real=True)
    expression = sum(
        sympy.Integer(coefficient) * _MINPOLY_X ** exponent
        for exponent, coefficient in enumerate(coefficients))
    try:
        substituted = sympy.expand_complex(
            expression.subs(_MINPOLY_X, u + sympy.I * v))
        real_part, imaginary_part = substituted.as_real_imag()
        real_polynomial = sympy.Poly(
            sympy.expand(real_part), u, v, domain=sympy.QQ)
        imaginary_quotient = sympy.Poly(
            sympy.cancel(sympy.expand(imaginary_part) / v),
            u, v, domain=sympy.QQ)
        resultant = sympy.Poly(sympy.resultant(
            real_polynomial.as_expr(), imaginary_quotient.as_expr(), v),
            u, domain=sympy.QQ)
        original = sympy.Poly(
            expression.subs(_MINPOLY_X, u), u, domain=sympy.QQ)
        return sympy.gcd(resultant, original).degree() > 0
    except (NotImplementedError, sympy.PolynomialError, TypeError,
            ValueError, ZeroDivisionError) as exc:
        raise AnyonWikiSL2PrimaryParseOperationalUnavailable(
            "exact real-part collision analysis is unavailable") from exc


def _compare_real_root_with_complex_root(
        polynomial: sympy.Poly, real_root: Any, complex_root: Any) -> int:
    """Compare one real root with one nonreal root in exact ``(Re, Im)`` order.

    SymPy 1.14 defines two exact ordered subsequences for ``ComplexRootOf``:
    increasing real roots, followed by conjugate-pair groups.  In particular,
    the latter sequence is not in general globally ordered by increasing real
    part.  The repository contract is instead one global ``(Re, Im)`` order,
    so this helper performs the exact real-versus-complex part of that merge;
    complex-versus-complex ordering is established separately from a
    resultant projection of every nonreal root's real part.
    """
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
    collision_possible = _real_complex_realpart_collision_possible(
        coefficients)
    same_real_part = collision_possible and _exact_zero(
        real_root - (complex_root + sympy.conjugate(complex_root)) / 2)
    if same_real_part:
        while True:
            imaginary_lower, imaginary_upper = _interval_imag_bounds(
                complex_root, complex_interval)
            if imaginary_upper < 0:
                return 1
            if imaginary_lower > 0:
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
    """Return a square-free polynomial containing every complex-root real part."""
    u = sympy.Symbol("_anyonwiki_complex_root_real_part", real=True)
    v = sympy.Symbol("_anyonwiki_complex_root_imag_part", real=True)
    expression = sum(
        sympy.Integer(coefficient) * _MINPOLY_X ** exponent
        for exponent, coefficient in enumerate(coefficients))
    try:
        substituted = sympy.expand_complex(
            expression.subs(_MINPOLY_X, u + sympy.I * v))
        real_part, imaginary_part = substituted.as_real_imag()
        real_polynomial = sympy.Poly(
            sympy.expand(real_part), u, v, domain=sympy.QQ)
        imaginary_quotient = sympy.Poly(
            sympy.cancel(sympy.expand(imaginary_part) / v),
            u, v, domain=sympy.QQ)
        resultant = sympy.Poly(sympy.resultant(
            real_polynomial.as_expr(), imaginary_quotient.as_expr(), v),
            u, domain=sympy.QQ).sqf_part()
        if resultant.degree() < 1:
            raise ValueError("complex-root real-part resultant is constant")
        return resultant
    except (NotImplementedError, sympy.PolynomialError, TypeError,
            ValueError, ZeroDivisionError) as exc:
        raise AnyonWikiSL2PrimaryParseOperationalUnavailable(
            "exact complex-root real-part projection is unavailable") from exc


def _complex_realpart_ordinal(
        projection: sympy.Poly, root: Any) -> int:
    """Locate one nonreal root's real part in an exact resultant-root census."""
    interval = root._get_interval()
    while True:
        lower, upper = _interval_real_bounds(root, interval)
        width = upper - lower
        if width <= 0:
            raise AnyonWikiSL2PrimaryParseOperationalUnavailable(
                "complex-root real isolator has nonpositive width")
        try:
            projected = projection.intervals(eps=width / 4)
        except (NotImplementedError, sympy.PolynomialError, TypeError,
                ValueError) as exc:
            raise AnyonWikiSL2PrimaryParseOperationalUnavailable(
                "complex-root real-part isolation is unavailable") from exc
        if any(multiplicity != 1 for _bounds, multiplicity in projected):
            raise AnyonWikiSL2PrimaryParseOperationalUnavailable(
                "complex-root real-part projection is not square-free")
        candidates = [
            index for index, ((left, right), _multiplicity) in
            enumerate(projected, 1)
            if not (upper < left or right < lower)]
        if len(candidates) == 1:
            return candidates[0]
        if not candidates:
            raise AnyonWikiSL2PrimaryParseOperationalUnavailable(
                "complex-root real part escaped its exact projection")
        interval = interval.refine()


def _compare_complex_roots(
        left: Any, right: Any, realpart_ordinals: dict[Any, int]) -> int:
    """Compare two distinct nonreal roots in exact global ``(Re, Im)`` order."""
    if left.is_real is not False or right.is_real is not False:
        _reject("exact complex-root comparison received a real root")
    if left == right:
        return 0
    left_ordinal = realpart_ordinals[left]
    right_ordinal = realpart_ordinals[right]
    if left_ordinal != right_ordinal:
        return -1 if left_ordinal < right_ordinal else 1
    left_interval = left._get_interval()
    right_interval = right._get_interval()
    while True:
        left_lower, left_upper = _interval_imag_bounds(left, left_interval)
        right_lower, right_upper = _interval_imag_bounds(
            right, right_interval)
        if left_upper < right_lower:
            return -1
        if right_upper < left_lower:
            return 1
        left_interval = left_interval.refine()
        right_interval = right_interval.refine()


def _compare_canonical_roots(
        polynomial: sympy.Poly, left: Any, right: Any,
        realpart_ordinals: dict[Any, int]) -> int:
    if left == right:
        return 0
    if left.is_real is True and right.is_real is True:
        return -1 if left < right else 1
    if left.is_real is True and right.is_real is False:
        return _compare_real_root_with_complex_root(polynomial, left, right)
    if left.is_real is False and right.is_real is True:
        return -_compare_real_root_with_complex_root(polynomial, right, left)
    if left.is_real is False and right.is_real is False:
        return _compare_complex_roots(left, right, realpart_ordinals)
    raise AnyonWikiSL2PrimaryParseOperationalUnavailable(
        "exact root reality classification is incomplete")


def _canonical_exact_roots(polynomial: sympy.Poly) -> list[Any]:
    """Return every root in the repository's exact global ``(Re, Im)`` order."""
    backend_roots = _exact_root_objects(polynomial)
    coefficients = tuple(
        int(coefficient) for coefficient in reversed(
            polynomial.all_coeffs()))
    nonreal_roots = [root for root in backend_roots if root.is_real is False]
    projection = (
        _complex_realpart_polynomial(coefficients) if nonreal_roots else None)
    realpart_ordinals = {
        root: _complex_realpart_ordinal(projection, root)
        for root in nonreal_roots}
    ordered = sorted(
        backend_roots,
        key=functools.cmp_to_key(
            lambda left, right: _compare_canonical_roots(
                polynomial, left, right, realpart_ordinals)))
    if len(ordered) != polynomial.degree():
        raise AnyonWikiSL2PrimaryParseOperationalUnavailable(
            "exact canonical root merge is incomplete")
    return ordered


def serialize_exact_value(value: Any) -> dict[str, Any]:
    """Serialize an algebraic value without a floating selector."""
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
        roots = _canonical_exact_roots(polynomial)
        if len(roots) != polynomial.degree():
            raise ValueError("root enumeration is incomplete")
        matches = [
            index for index, root in enumerate(roots, 1)
            if polynomial.same_root(value, root)]
    except AnyonWikiSL2PrimaryParseOperationalUnavailable:
        raise
    except (NotImplementedError, sympy.PolynomialError, TypeError,
            ValueError) as exc:
        raise AnyonWikiSL2PrimaryParseOperationalUnavailable(
            "exact canonical root enumeration is unavailable") from exc
    if len(matches) != 1:
        raise AnyonWikiSL2PrimaryParseOperationalUnavailable(
            "exact value lacks one canonical root identity")
    coefficients = [
        int(coefficient) for coefficient in reversed(polynomial.all_coeffs())]
    return {
        "coeffs": coefficients,
        "root_order": "real_imag_lex_exact@v1",
        "root_index": matches[0],
    }


def _proof_artifact(operation: str, operand: Any, result: Any) -> tuple[dict, bytes]:
    operand_value = serialize_exact_value(operand)
    result_value = serialize_exact_value(result)
    route = (
        "EXACT_NONNEGATIVE_RATIONAL" if operand.is_Rational is True else
        "EXACT_ALGEBRAIC_ORDER_CERTIFICATE")
    document = {
        "schema": PROOF_SCHEMA,
        "operation": operation,
        "operand_exact_value": operand_value,
        "result_exact_value": result_value,
        "proof_route": route,
        "operand_real_and_nonnegative_proved": True,
        "source_truth_authority": False,
        "source_datum_validity_authority": False,
    }
    raw = CI.canonical_bytes(document)
    return NATIVE.artifact_reference(PROOF_SCHEMA, raw), raw


def _prove_nonnegative(value: Any, operation: str, result: Any) -> tuple[dict, bytes]:
    if value.is_real is not True:
        _unresolved(
            "AMBIGUOUS_EXACT_BRANCH",
            operation + " operand is not exactly proved real")
    predicate = sympy.simplify(value >= 0)
    if predicate is not sympy.true:
        _unresolved(
            "AMBIGUOUS_EXACT_BRANCH",
            operation + " operand is not exactly proved nonnegative")
    return _proof_artifact(operation, value, result)


class _IntegerPolynomialParser:
    """Strict parser for the integer ``x`` polynomial inside source Root."""

    def __init__(self, text: str):
        self.text = "".join(text.split())
        self.index = 0

    def _peek(self) -> str:
        return self.text[self.index:self.index + 1]

    def _take(self, token: str) -> None:
        if not self.text.startswith(token, self.index):
            _unresolved(
                "UNSUPPORTED_SOURCE_TOKEN",
                "source Root polynomial escaped its integer grammar")
        self.index += len(token)

    def parse(self) -> sympy.Poly:
        expression = self._sum()
        if self.index != len(self.text):
            _unresolved(
                "UNSUPPORTED_SOURCE_TOKEN",
                "source Root polynomial has an unconsumed suffix")
        try:
            polynomial = sympy.Poly(expression, _X, domain=sympy.ZZ)
        except sympy.PolynomialError:
            _unresolved(
                "UNSUPPORTED_SOURCE_TOKEN",
                "source Root polynomial is not integral")
        if polynomial.degree() < 1 or polynomial.LC() <= 0:
            _unresolved(
                "UNSUPPORTED_SOURCE_TOKEN",
                "source Root polynomial degree or leading sign is invalid")
        return polynomial

    def _sum(self) -> Any:
        sign = sympy.Integer(1)
        if self._peek() and self._peek() in "+-":
            if self._peek() == "-":
                sign = -1
            self.index += 1
        value = sign * self._product()
        while self._peek() and self._peek() in "+-":
            operator = self._peek()
            self.index += 1
            term = self._product()
            value = value + term if operator == "+" else value - term
        return value

    def _product(self) -> Any:
        value = self._power()
        while self.index < len(self.text) and (
                self._peek() == "*" or self._peek().isdigit() or
                (self._peek() and self._peek() in "x(")):
            if self._peek() == "*":
                self.index += 1
            value *= self._power()
        return value

    def _power(self) -> Any:
        value = self._atom()
        if self._peek() == "^":
            self.index += 1
            if self._peek() == "{":
                self.index += 1
                exponent = self._natural()
                self._take("}")
            else:
                exponent = self._natural()
            value **= exponent
        return value

    def _natural(self) -> int:
        start = self.index
        while self._peek().isdigit():
            self.index += 1
        if start == self.index:
            _unresolved(
                "UNSUPPORTED_SOURCE_TOKEN",
                "source Root polynomial exponent is not natural")
        return int(self.text[start:self.index])

    def _atom(self) -> Any:
        if self._peek().isdigit():
            return sympy.Integer(self._natural())
        if self._peek() == "x":
            self.index += 1
            return _X
        if self._peek() == "(":
            self.index += 1
            value = self._sum()
            self._take(")")
            return value
        _unresolved(
            "UNSUPPORTED_SOURCE_TOKEN",
            "source Root polynomial has an unsupported atom")


class _ExactTeXParser:
    """Closed recursive-descent parser returning exact values and postfix."""

    def __init__(self, text: str, aliases: dict[str, dict[str, Any]]):
        if not isinstance(text, str) or not text:
            _reject("source expression token is empty")
        self.original = text
        self.text = text.replace(r"\left", "").replace(r"\right", "")
        self.aliases = aliases
        self.index = 0

    def _skip(self) -> None:
        while self.index < len(self.text) and self.text[self.index].isspace():
            self.index += 1

    def _starts(self, token: str) -> bool:
        self._skip()
        return self.text.startswith(token, self.index)

    def _take(self, token: str) -> None:
        self._skip()
        if not self.text.startswith(token, self.index):
            _unresolved(
                "UNSUPPORTED_SOURCE_TOKEN",
                "source expression escaped the closed grammar")
        self.index += len(token)

    def _peek(self) -> str:
        self._skip()
        return self.text[self.index:self.index + 1]

    def _atom_starts_here(self) -> bool:
        self._skip()
        if self.index >= len(self.text):
            return False
        character = self.text[self.index]
        return character.isdigit() or character in "({\\iDe"

    def parse(self) -> _Node:
        node = self._expression(set())
        self._skip()
        if self.index != len(self.text):
            _unresolved(
                "UNSUPPORTED_SOURCE_TOKEN",
                "source expression has an unconsumed suffix")
        if node.formal_kind is not None or any(
                instruction["opcode"].startswith("_")
                for instruction in node.instructions):
            _unresolved(
                "UNSUPPORTED_SOURCE_TOKEN",
                "formal constant escaped its registered source construct")
        return node

    def _expression(self, stops: set[str]) -> _Node:
        self._skip()
        sign = 1
        if self._starts("+"):
            self._take("+")
        elif self._starts("-"):
            self._take("-")
            sign = -1
        node = self._product(stops | {"+", "-"})
        if sign == -1:
            node = _Node(
                -node.value,
                node.instructions + ({"opcode": "NEGATE"},),
                node.artifacts)
        while True:
            self._skip()
            if self.index >= len(self.text) or self._peek() in stops:
                return node
            if self._starts("+"):
                self._take("+")
                right = self._product(stops | {"+", "-"})
            elif self._starts("-"):
                self._take("-")
                right = self._product(stops | {"+", "-"})
                right = _Node(
                    -right.value,
                    right.instructions + ({"opcode": "NEGATE"},),
                    right.artifacts)
            else:
                return node
            node = _Node(
                node.value + right.value,
                node.instructions + right.instructions +
                    ({"opcode": "ADD", "arity": 2},),
                _canonical_artifacts(node, right))

    def _product(self, stops: set[str]) -> _Node:
        node = self._power()
        while True:
            self._skip()
            if self.index >= len(self.text) or self._peek() in stops:
                return node
            if self._starts("/"):
                self._take("/")
                right = self._power()
                if _exact_zero(right.value):
                    _unresolved(
                        "AMBIGUOUS_EXACT_BRANCH",
                        "source expression divides by exact zero")
                node = _Node(
                    node.value / right.value,
                    node.instructions + right.instructions +
                        ({"opcode": "DIVIDE"},),
                    _canonical_artifacts(node, right))
            elif self._starts("*"):
                self._take("*")
                right = self._power()
                node = self._multiply(node, right)
            elif self._atom_starts_here():
                right = self._power()
                node = self._multiply(node, right)
            else:
                return node

    @staticmethod
    def _multiply(left: _Node, right: _Node) -> _Node:
        return _Node(
            left.value * right.value,
            left.instructions + right.instructions +
                ({"opcode": "MULTIPLY", "arity": 2},),
            _canonical_artifacts(left, right))

    def _power(self) -> _Node:
        base = self._atom()
        self._skip()
        if not self._starts("^"):
            if base.formal_kind == "E_BASE":
                _unresolved(
                    "UNSUPPORTED_SOURCE_TOKEN",
                    "source e constant lacks its registered exact phase exponent")
            return base
        self._take("^")
        exponent = self._group("{", "}") if self._starts("{") else self._atom()
        if base.formal_kind == "E_BASE":
            quotient = sympy.cancel(exponent.value / (sympy.I * sympy.pi))
            if quotient.is_Rational is not True:
                _unresolved(
                    "UNSUPPORTED_SOURCE_TOKEN",
                    "source exponential is not exp(i*pi*q) for rational q")
            rational = sympy.Rational(quotient)
            return _Node(
                sympy.exp(sympy.I * sympy.pi * rational),
                ({
                    "opcode": "EXP_I_PI_RATIONAL",
                    "numerator": int(rational.p),
                    "denominator": int(rational.q),
                },))
        exponent_value = sympy.cancel(exponent.value)
        if exponent_value.is_Integer is True:
            integer = int(exponent_value)
            return _Node(
                base.value ** integer,
                base.instructions + ({
                    "opcode": "INTEGER_POWER", "exponent": integer},),
                base.artifacts)
        if exponent_value == sympy.Rational(2, 3):
            result = sympy.real_root(base.value ** 2, 3)
            reference, raw = _prove_nonnegative(
                base.value, "NONNEGATIVE_POWER_2_OVER_3", result)
            return _Node(
                result,
                base.instructions + ({
                    "opcode": "NONNEGATIVE_POWER_2_OVER_3",
                    "proof_route": (
                        "EXACT_NONNEGATIVE_RATIONAL"
                        if base.value.is_Rational is True else
                        "EXACT_ALGEBRAIC_ORDER_CERTIFICATE"),
                    "proof_artifact": reference,
                },),
                tuple(sorted((dict(base.artifacts) | {
                    reference["artifact_id"]: raw}).items())))
        _unresolved(
            "UNSUPPORTED_SOURCE_TOKEN",
            "source exponent escaped the integer or exact 2/3 grammar")

    def _natural(self) -> int:
        self._skip()
        start = self.index
        while self.index < len(self.text) and self.text[self.index].isdigit():
            self.index += 1
        if start == self.index:
            _unresolved(
                "UNSUPPORTED_SOURCE_TOKEN",
                "source expression expected a natural number")
        return int(self.text[start:self.index])

    def _group(self, opening: str, closing: str) -> _Node:
        self._take(opening)
        node = self._expression({closing})
        self._take(closing)
        return node

    def _command(self) -> str:
        self._take("\\")
        start = self.index
        while self.index < len(self.text) and self.text[self.index].isalpha():
            self.index += 1
        if start == self.index:
            _unresolved(
                "UNSUPPORTED_SOURCE_TOKEN", "source TeX command is empty")
        return self.text[start:self.index]

    def _root(self) -> _Node:
        self._take("[")
        start = self.index
        depth = 0
        comma = None
        while self.index < len(self.text):
            character = self.text[self.index]
            if character in "({":
                depth += 1
            elif character in ")}":
                depth -= 1
            elif character == "," and depth == 0:
                comma = self.index
                break
            self.index += 1
        if comma is None:
            _unresolved(
                "UNSUPPORTED_SOURCE_TOKEN",
                "source Root lacks one top-level index separator")
        polynomial_text = self.text[start:comma]
        self.index += 1
        source_index = self._natural()
        self._take("]")
        polynomial = _IntegerPolynomialParser(polynomial_text).parse()
        _content, primitive = polynomial.primitive()
        if primitive.LC() < 0:
            primitive = -primitive
        if primitive != polynomial or primitive.is_irreducible is not True:
            _unresolved(
                "UNSUPPORTED_SOURCE_TOKEN",
                "source Root polynomial is not primitive and irreducible")
        degree = polynomial.degree()
        if not 1 <= source_index <= degree:
            _unresolved(
                "UNSUPPORTED_SOURCE_TOKEN",
                "source Root index is out of range")
        try:
            roots = _exact_root_objects(polynomial)
            real_roots = [root for root in roots if root.is_real is True]
        except (NotImplementedError, sympy.PolynomialError, ValueError) as exc:
            raise AnyonWikiSL2PrimaryParseOperationalUnavailable(
                "exact source Root enumeration is unavailable") from exc
        nonreal = [root for root in roots if root.is_real is False]
        if len(roots) != degree or len(nonreal) % 2:
            raise AnyonWikiSL2PrimaryParseOperationalUnavailable(
                "exact source Root accounting is incomplete")
        pair_count = len(nonreal) // 2
        if pair_count > 1:
            _unresolved(
                "UNRESOLVED_SOURCE_ROOT_ORDER",
                "source does not order multiple complex-conjugate pairs")
        source_roots = list(real_roots)
        if pair_count == 1:
            negative = [
                root for root in nonreal if root._get_interval().by < 0]
            positive = [
                root for root in nonreal if root._get_interval().ay > 0]
            if len(negative) != 1 or len(positive) != 1:
                raise AnyonWikiSL2PrimaryParseOperationalUnavailable(
                    "complex source Root signs are not exactly isolated")
            source_roots.extend([negative[0], positive[0]])
        if len(source_roots) != degree:
            raise AnyonWikiSL2PrimaryParseOperationalUnavailable(
                "source Root order is incomplete")
        value = source_roots[source_index - 1]
        canonical = serialize_exact_value(value)
        if set(canonical) != {"coeffs", "root_order", "root_index"}:
            _reject("nonlinear source Root serialized as a rational")
        coefficients = [
            int(coefficient) for coefficient in reversed(
                polynomial.all_coeffs())]
        state = (
            "EXACT_ALL_REAL" if not nonreal else
            "EXACT_SINGLE_COMPLEX_CONJUGATE_PAIR")
        return _Node(value, ({
            "opcode": "SOURCE_ROOT",
            "polynomial_coefficients": coefficients,
            "source_index": source_index,
            "source_order_state": state,
            "source_to_canonical_root_index": canonical["root_index"],
            "canonical_value": canonical,
        },))

    def _alias(self, alias: str) -> _Node:
        try:
            binding = self.aliases[alias]
        except KeyError:
            _unresolved(
                "UNDEFINED_FP_ALIAS",
                "source FP alias lacks an exact same-record binding")
        if set(binding) != {
                "object_ordinal", "value", "definition_reference"}:
            _reject("FP alias binding has an unknown field set")
        ordinal = binding["object_ordinal"]
        if type(ordinal) is not int or ordinal < 1 or alias not in {
                "D_" + str(ordinal), "d_" + str(ordinal)}:
            _reject("FP alias binding has a mismatched object ordinal")
        canonical = serialize_exact_value(binding["value"])
        return _Node(binding["value"], ({
            "opcode": "FP_DIMENSION_ALIAS",
            "alias": alias,
            "object_ordinal": ordinal,
            "definition_reference": binding["definition_reference"],
            "canonical_value": canonical,
        },))

    def _atom(self) -> _Node:
        self._skip()
        character = self._peek()
        if character.isdigit():
            integer = self._natural()
            return _Node(
                sympy.Integer(integer),
                ({"opcode": "INTEGER", "integer": integer},))
        if character == "(":
            return self._group("(", ")")
        if character == "{":
            return self._group("{", "}")
        if character == "i":
            self._take("i")
            return _Node(sympy.I, ({"opcode": "CONSTANT_I"},))
        if character == "e":
            self._take("e")
            return _Node(sympy.E, (), formal_kind="E_BASE")
        alias_match = re.match(r"[Dd]_[1-9][0-9]*", self.text[self.index:])
        if alias_match is not None:
            alias = alias_match.group(0)
            self.index += len(alias)
            return self._alias(alias)
        if character and character in "Dd":
            _unresolved(
                "UNDEFINED_FP_ALIAS",
                "source FP alias spelling is not registered")
        if character != "\\":
            _unresolved(
                "UNSUPPORTED_SOURCE_TOKEN",
                "source expression contains an unregistered atom")
        name = self._command()
        if name == "frac":
            numerator = self._group("{", "}")
            denominator = self._group("{", "}")
            if _exact_zero(denominator.value):
                _unresolved(
                    "AMBIGUOUS_EXACT_BRANCH",
                    "source fraction divides by exact zero")
            return _Node(
                numerator.value / denominator.value,
                numerator.instructions + denominator.instructions +
                    ({"opcode": "DIVIDE"},),
                _canonical_artifacts(numerator, denominator))
        if name == "sqrt":
            radicand = self._group("{", "}")
            result = sympy.sqrt(radicand.value)
            reference, raw = _prove_nonnegative(
                radicand.value, "NONNEGATIVE_SQUARE_ROOT", result)
            return _Node(
                result,
                radicand.instructions + ({
                    "opcode": "NONNEGATIVE_SQUARE_ROOT",
                    "proof_route": (
                        "EXACT_NONNEGATIVE_RATIONAL"
                        if radicand.value.is_Rational is True else
                        "EXACT_ALGEBRAIC_ORDER_CERTIFICATE"),
                    "proof_artifact": reference,
                },),
                tuple(sorted((dict(radicand.artifacts) | {
                    reference["artifact_id"]: raw}).items())))
        if name == "pi":
            return _Node(sympy.pi, ({"opcode": "_FORMAL_PI"},),
                         formal_kind="PI")
        if name == "phi":
            return _Node(
                (sympy.Integer(1) + sympy.sqrt(5)) / 2,
                ({"opcode": "CONSTANT_PHI"},))
        if name in {"sin", "cos"}:
            argument = self._atom()
            quotient = sympy.cancel(argument.value / sympy.pi)
            if quotient.is_Rational is not True:
                _unresolved(
                    "UNSUPPORTED_SOURCE_TOKEN",
                    "source trigonometric angle is not rational*pi")
            rational = sympy.Rational(quotient)
            opcode = "SIN_PI_RATIONAL" if name == "sin" else (
                "COS_PI_RATIONAL")
            value = (
                sympy.sin(sympy.pi * rational) if name == "sin" else
                sympy.cos(sympy.pi * rational))
            return _Node(value, ({
                "opcode": opcode,
                "numerator": int(rational.p),
                "denominator": int(rational.q),
            },))
        if name == "text":
            self._take("{")
            self._take("Root")
            self._take("}")
            return self._root()
        _unresolved(
            "UNSUPPORTED_SOURCE_TOKEN",
            "source expression uses an unregistered TeX command")


def _validate_span_for_token(token: str, span: dict[str, Any]) -> None:
    if not isinstance(span, dict) or set(span) != {
            "source_artifact_id", "byte_start", "byte_end_exclusive",
            "byte_count", "sha256"}:
        _reject("source expression span has the wrong field set")
    start = span["byte_start"]
    end = span["byte_end_exclusive"]
    count = span["byte_count"]
    if (
            type(start) is not int or type(end) is not int or
            type(count) is not int or start < 0 or end <= start or
            count != end - start or count != len(token.encode("utf-8")) or
            span["sha256"] != hashlib.sha256(
                token.encode("utf-8")).hexdigest()
    ):
        _reject("source expression span does not bind its exact token")


def _residual(code: str, detail: str) -> dict[str, str]:
    return {
        "code": code,
        "detail": detail,
        "verdict_consequence": (
            "TYPED_UNRESOLVED_NO_SOURCE_FALSE_NO_ERROR_NO_DISPOSITION"),
    }


def parse_source_expression(
        token: str, source_span: dict[str, Any], *,
        aliases: dict[str, dict[str, Any]] | None = None,
) -> tuple[dict[str, Any], dict[str, bytes]]:
    """Parse one exact source expression or return one typed residual."""
    expression, artifacts, _exact_value = parse_source_expression_evaluated(
        token, source_span, aliases=aliases)
    return expression, artifacts


def parse_source_expression_evaluated(
        token: str, source_span: dict[str, Any], *,
        aliases: dict[str, dict[str, Any]] | None = None,
) -> tuple[dict[str, Any], dict[str, bytes], Any | None]:
    """Parse once and also return the process-local exact value when proved.

    The third return value is never a persisted identity or authority-bearing
    result.  It exists so the primary block assembler can compose the explicit
    source prefactor with each physical cell without reparsing either token.
    """
    _validate_span_for_token(token, source_span)
    try:
        node = _ExactTeXParser(token, aliases or {}).parse()
        exact_value = serialize_exact_value(node.value)
    except _TypedUnresolved as exc:
        return ({
            "source_token": token,
            "source_span": source_span,
            "parse_state": "TYPED_UNRESOLVED",
            "residuals": [_residual(exc.code, exc.detail)],
        }, {}, None)
    return ({
        "source_token": token,
        "source_span": source_span,
        "parse_state": "PARSED_EXACT",
        "postfix_instructions": list(node.instructions),
        "exact_value": exact_value,
    }, dict(node.artifacts), node.value)


def parse_h_coordinate(
        token: str, source_span: dict[str, Any],
) -> dict[str, Any]:
    """Parse one source ``h`` token as its canonical class in Q/Z."""
    _validate_span_for_token(token, source_span)
    stripped = token.strip()
    matched = re.fullmatch(r"([+-]?[0-9]+)(?:/([1-9][0-9]*))?", stripped)
    if matched is not None:
        numerator = int(matched.group(1))
        denominator = int(matched.group(2) or "1")
    else:
        latex = re.fullmatch(
            r"([+-]?)\s*\\frac\{([0-9]+)\}\{([1-9][0-9]*)\}",
            stripped)
        if latex is not None:
            numerator = int(latex.group(2))
            if latex.group(1) == "-":
                numerator = -numerator
            denominator = int(latex.group(3))
        else:
            numerator = denominator = None
    if numerator is None or denominator is None:
        return {
            "source_token": token,
            "source_span": source_span,
            "parse_state": "TYPED_UNRESOLVED",
            "residuals": [_residual(
                "NONRATIONAL_H_TOKEN",
                "source h token is not a signed integer or rational")],
        }
    value = Fraction(numerator, denominator)
    representative = value % 1
    return {
        "source_token": token,
        "source_span": source_span,
        "parse_state": "PARSED_EXACT",
        "exact_value": {
            "numerator": representative.numerator,
            "denominator": representative.denominator,
            "normalization": "unique_representative_in_[0,1)@v1",
        },
    }
