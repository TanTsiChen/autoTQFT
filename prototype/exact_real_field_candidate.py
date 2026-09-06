"""Exact ordered real fields for candidate realization evidence: QQ and real quadratic towers.

A tower ``QQ = K_0 < K_1 = K_0(sqrt D_1) < ... < K_m`` is declared by its radicands
``D_k in K_{k-1}``.  Every radicand must be positive and must not be a square in its
base field; both conditions are decided exactly, so every ``K_k`` is a field with one
real embedding fixed by ``sqrt D_k > 0``.  Elements are nested pairs ``a + b sqrt D_k``
down to rationals, and every comparison is decided exactly: for ``a`` and ``b`` of
opposite sign the sign of ``a + b sqrt D`` is the sign of ``a`` times the sign of
``a^2 - b^2 D``, which is nonzero because ``D`` is not a square.

This module is authority-free.  It supplies exact arithmetic and exact ordering only;
no floating-point value ever enters a comparison.  ``to_float`` exists for untrusted
numerical proposers and reports, never for a verdict.
"""

from __future__ import annotations

from fractions import Fraction
import math
from functools import lru_cache
from typing import Sequence


FIELD_KIND_RATIONAL = "QQ"
FIELD_KIND_TOWER = "real-quadratic-tower"


class ExactRealFieldRejected(ValueError):
    """The field declaration or an element is not an exact member of the declared field."""


def _reject(message: str) -> None:
    raise ExactRealFieldRejected(message)


def _fraction(value: object, label: str) -> Fraction:
    if isinstance(value, bool) or isinstance(value, float):
        _reject(label + " must be exact; bool and float are forbidden")
    if isinstance(value, Fraction):
        return value
    if isinstance(value, int):
        return Fraction(value)
    if isinstance(value, str):
        try:
            return Fraction(value)
        except (ValueError, ZeroDivisionError) as exc:
            raise ExactRealFieldRejected(label + " is not a rational string") from exc
    if type(value) is dict and set(value) == {"numerator", "denominator"}:
        numerator, denominator = value["numerator"], value["denominator"]
        if (
            isinstance(numerator, bool) or isinstance(denominator, bool)
            or type(numerator) is not int or type(denominator) is not int
            or denominator <= 0
        ):
            _reject(label + " must be a normalized rational with positive denominator")
        result = Fraction(numerator, denominator)
        if result.numerator != numerator or result.denominator != denominator:
            _reject(label + " is not normalized")
        return result
    _reject(label + " must be int, Fraction, rational string, or {numerator, denominator}")


def _rational_json(value: Fraction) -> dict[str, int]:
    return {"numerator": value.numerator, "denominator": value.denominator}


# ---------------------------------------------------------------------------
# Value-tree arithmetic.  A value at depth k is a Fraction (k == 0) or a pair
# (a, b) of depth k-1 values meaning a + b sqrt(D_k).
# ---------------------------------------------------------------------------

def _add(x, y, depth):
    if depth == 0:
        return x + y
    return (_add(x[0], y[0], depth - 1), _add(x[1], y[1], depth - 1))


def _neg(x, depth):
    if depth == 0:
        return -x
    return (_neg(x[0], depth - 1), _neg(x[1], depth - 1))


def _sub(x, y, depth):
    return _add(x, _neg(y, depth), depth)


def _mul(x, y, depth, radicands):
    if depth == 0:
        if not x: return x
        if not y: return y
        return x * y
    a, b = x
    c, d = y
    # Exact base-field/zero factors are common in Pauli and ladder products.
    # Do not recursively multiply the absent radical components.
    if _is_zero(b, depth - 1):
        if _is_zero(a, depth - 1): return x
        return (_mul(a, c, depth - 1, radicands), _mul(a, d, depth - 1, radicands))
    if _is_zero(d, depth - 1):
        if _is_zero(c, depth - 1): return y
        return (_mul(a, c, depth - 1, radicands), _mul(b, c, depth - 1, radicands))
    radicand = radicands[depth - 1]
    real = _add(_mul(a, c, depth - 1, radicands),
                _mul(_mul(b, d, depth - 1, radicands), radicand, depth - 1, radicands),
                depth - 1)
    root = _add(_mul(a, d, depth - 1, radicands), _mul(b, c, depth - 1, radicands), depth - 1)
    return (real, root)


def _zero(depth):
    if depth == 0:
        return Fraction()
    return (_zero(depth - 1), _zero(depth - 1))


def _embed(value: Fraction, depth):
    if depth == 0:
        return value
    return (_embed(value, depth - 1), _zero(depth - 1))


def _is_zero(x, depth):
    if depth == 0:
        return x == 0
    return _is_zero(x[0], depth - 1) and _is_zero(x[1], depth - 1)


def _sign(x, depth, radicands):
    if depth == 0:
        return (x > 0) - (x < 0)
    a, b = x
    sign_a = _sign(a, depth - 1, radicands)
    sign_b = _sign(b, depth - 1, radicands)
    if sign_a == 0:
        return sign_b
    if sign_b == 0 or sign_a == sign_b:
        return sign_a
    radicand = radicands[depth - 1]
    difference = _sub(_mul(a, a, depth - 1, radicands),
                      _mul(_mul(b, b, depth - 1, radicands), radicand, depth - 1, radicands),
                      depth - 1)
    sign_difference = _sign(difference, depth - 1, radicands)
    if sign_difference == 0:
        raise RuntimeError("radicand is a square in its base field; the tower is not a field")
    return sign_a * sign_difference


def _inverse(x, depth, radicands):
    if depth == 0:
        if x == 0:
            raise ZeroDivisionError("division by zero in an exact real field")
        return 1 / x
    a, b = x
    radicand = radicands[depth - 1]
    norm = _sub(_mul(a, a, depth - 1, radicands),
                _mul(_mul(b, b, depth - 1, radicands), radicand, depth - 1, radicands),
                depth - 1)
    if _is_zero(norm, depth - 1):
        if _is_zero(x, depth):
            raise ZeroDivisionError("division by zero in an exact real field")
        raise RuntimeError("radicand is a square in its base field; the tower is not a field")
    inverse_norm = _inverse(norm, depth - 1, radicands)
    return (_mul(a, inverse_norm, depth - 1, radicands),
            _neg(_mul(b, inverse_norm, depth - 1, radicands), depth - 1))


def _square_root(x, depth, radicands):
    """Return an exact square root of ``x`` in ``K_depth`` or ``None`` if none exists."""
    if depth == 0:
        if x < 0:
            return None
        numerator_root = math.isqrt(x.numerator)
        denominator_root = math.isqrt(x.denominator)
        if numerator_root ** 2 != x.numerator or denominator_root ** 2 != x.denominator:
            return None
        return Fraction(numerator_root, denominator_root)
    u, v = x
    radicand = radicands[depth - 1]
    if _is_zero(v, depth - 1):
        root = _square_root(u, depth - 1, radicands)
        if root is not None:
            return (root, _zero(depth - 1))
        quotient = _mul(u, _inverse(radicand, depth - 1, radicands), depth - 1, radicands)
        root = _square_root(quotient, depth - 1, radicands)
        if root is not None:
            return (_zero(depth - 1), root)
        return None
    # (a + b sqrt D)^2 = u + v sqrt D  =>  a^2 + b^2 D = u, 2ab = v, and
    # a^2 = (u +- sqrt(u^2 - v^2 D)) / 2 must be a square in the base field.
    discriminant = _sub(_mul(u, u, depth - 1, radicands),
                        _mul(_mul(v, v, depth - 1, radicands), radicand, depth - 1, radicands),
                        depth - 1)
    discriminant_root = _square_root(discriminant, depth - 1, radicands)
    if discriminant_root is None:
        return None
    half = _embed(Fraction(1, 2), depth - 1)
    for signed_root in (discriminant_root, _neg(discriminant_root, depth - 1)):
        a_squared = _mul(_add(u, signed_root, depth - 1), half, depth - 1, radicands)
        a = _square_root(a_squared, depth - 1, radicands)
        if a is None or _is_zero(a, depth - 1):
            continue
        b = _mul(v, _inverse(_mul(a, _embed(Fraction(2), depth - 1), depth - 1, radicands),
                             depth - 1, radicands), depth - 1, radicands)
        candidate = (a, b)
        if _is_zero(_sub(_mul(candidate, candidate, depth, radicands), x, depth), depth):
            if _sign(candidate, depth, radicands) < 0:
                candidate = _neg(candidate, depth)
            return candidate
    return None


def _dyadic_value_enclosure(value, depth, roots, scale):
    """Integer endpoints enclosing a value in units of 1/scale; no floats."""
    if depth == 0:
        numerator = value.numerator * scale
        return numerator // value.denominator, -((-numerator) // value.denominator)
    a, b = value
    alo, ahi = _dyadic_value_enclosure(a, depth - 1, roots, scale)
    if _is_zero(b, depth - 1):
        return alo, ahi
    blo, bhi = _dyadic_value_enclosure(b, depth - 1, roots, scale)
    rlo, rhi = roots[depth - 1]
    products = (blo * rlo, blo * rhi, bhi * rlo, bhi * rhi)
    return alo + min(products) // scale, ahi - ((-max(products)) // scale)


@lru_cache(maxsize=64)
def _dyadic_root_enclosures(radicands, bits):
    scale = 1 << bits
    roots = []
    for depth, radicand in enumerate(radicands):
        lo, hi = _dyadic_value_enclosure(radicand, depth, roots, scale)
        # The field constructor has proved each radicand positive. A coarse
        # enclosure may nevertheless have a negative lower endpoint.
        lower = math.isqrt(max(lo, 0) * scale)
        upper = math.isqrt(hi * scale)
        if upper * upper != hi * scale:
            upper += 1
        roots.append((lower, upper))
    return tuple(roots)


def _to_float(x, depth, radicands):
    if depth == 0:
        return float(x)
    a, b = x
    return _to_float(a, depth - 1, radicands) + _to_float(b, depth - 1, radicands) * math.sqrt(
        _to_float(radicands[depth - 1], depth - 1, radicands))


def _leaf_denominator_lcm(x, depth):
    if depth == 0:
        return x.denominator
    return math.lcm(_leaf_denominator_lcm(x[0], depth - 1), _leaf_denominator_lcm(x[1], depth - 1))


def _value_json(x, depth):
    if depth == 0:
        return _rational_json(x)
    return {"a": _value_json(x[0], depth - 1), "b": _value_json(x[1], depth - 1)}


def _parse_value(value, depth, label):
    if depth == 0:
        return _fraction(value, label)
    if type(value) is not dict or set(value) != {"a", "b"}:
        _reject(label + " must be an object with exactly a and b at tower depth %d" % depth)
    return (_parse_value(value["a"], depth - 1, label + ".a"),
            _parse_value(value["b"], depth - 1, label + ".b"))


# ---------------------------------------------------------------------------
# Public field and element objects
# ---------------------------------------------------------------------------

class RealQuadraticTower:
    """``QQ`` (depth 0) or an iterated real quadratic extension declared by radicands."""

    def __init__(self, radicands: Sequence[object] = ()):
        self._radicands: list[object] = []
        for depth, radicand in enumerate(radicands):
            value = _parse_value(radicand, depth, "radicand %d" % (depth + 1))
            if _sign(value, depth, self._radicands) <= 0:
                _reject("radicand %d must be positive in its base field" % (depth + 1))
            if _square_root(value, depth, self._radicands) is not None:
                _reject("radicand %d is a square in its base field; the extension "
                        "would not be a field" % (depth + 1))
            self._radicands.append(value)
        self.depth = len(self._radicands)

    # -- declaration -------------------------------------------------------
    def to_json(self) -> dict[str, object]:
        if self.depth == 0:
            return {"kind": FIELD_KIND_RATIONAL}
        return {
            "kind": FIELD_KIND_TOWER,
            "radicands": [_value_json(radicand, depth)
                          for depth, radicand in enumerate(self._radicands)],
        }

    @classmethod
    def from_json(cls, declaration: object) -> "RealQuadraticTower":
        if type(declaration) is not dict or "kind" not in declaration:
            _reject("coefficient field declaration must be an object with a kind")
        if declaration == {"kind": FIELD_KIND_RATIONAL}:
            return cls()
        if (
            set(declaration) != {"kind", "radicands"}
            or declaration["kind"] != FIELD_KIND_TOWER
            or type(declaration["radicands"]) is not list
            or not declaration["radicands"]
        ):
            _reject("coefficient field declaration must be QQ or a nonempty real quadratic tower")
        return cls(declaration["radicands"])

    def __eq__(self, other) -> bool:
        return self is other or (isinstance(other, RealQuadraticTower) and self.to_json() == other.to_json())

    def __hash__(self) -> int:
        return hash(repr(self.to_json()))

    def __repr__(self) -> str:
        return "RealQuadraticTower(%r)" % (self.to_json(),)

    # -- elements ------------------------------------------------------------
    def zero(self) -> "Scalar":
        return Scalar(self, _zero(self.depth))

    def one(self) -> "Scalar":
        return Scalar(self, _embed(Fraction(1), self.depth))

    def embed(self, value: object, label: str = "scalar") -> "Scalar":
        """Embed a rational (int, Fraction, rational string, or rational JSON)."""
        if isinstance(value, Scalar):
            if value.field != self:
                _reject(label + " belongs to a different coefficient field")
            return value
        return Scalar(self, _embed(_fraction(value, label), self.depth))

    def parse(self, value: object, label: str = "scalar") -> "Scalar":
        """Parse the canonical JSON of an element at this field's full depth."""
        if isinstance(value, Scalar):
            return self.embed(value, label)
        return Scalar(self, _parse_value(value, self.depth, label))

    def coerce(self, value: object, label: str = "scalar") -> "Scalar":
        """Accept an element, a rational, or full-depth element JSON."""
        if isinstance(value, Scalar):
            return self.embed(value, label)
        if type(value) is dict and set(value) == {"a", "b"}:
            return self.parse(value, label)
        return self.embed(value, label)

    def sqrt_of_radicand(self, depth: int) -> "Scalar":
        """The generator ``sqrt D_depth`` (1-based depth) embedded at full depth."""
        if type(depth) is not int or not 1 <= depth <= self.depth:
            _reject("tower depth out of range")
        value = _embed(Fraction(1), depth - 1)
        generator = (_zero(depth - 1), value)
        for level in range(depth, self.depth):
            generator = (generator, _zero(level))
        return Scalar(self, generator)

    def radicand_element(self, depth: int) -> "Scalar":
        """The radicand ``D_depth`` (1-based) embedded at this field's full depth."""
        if type(depth) is not int or not 1 <= depth <= self.depth:
            _reject("tower depth out of range")
        value = self._radicands[depth - 1]
        for level in range(depth - 1, self.depth):
            value = (value, _zero(level))
        return Scalar(self, value)

    def is_rational_field(self) -> bool:
        return self.depth == 0


class Scalar:
    """An exact element of one ``RealQuadraticTower``; totally ordered, hashable."""

    __slots__ = ("field", "value")

    def __init__(self, field: RealQuadraticTower, value):
        self.field = field
        self.value = value

    def _other(self, other) -> "Scalar":
        if isinstance(other, Scalar):
            if other.field != self.field:
                _reject("arithmetic across different coefficient fields")
            return other
        return self.field.embed(other)

    def __add__(self, other):
        other = self._other(other)
        return Scalar(self.field, _add(self.value, other.value, self.field.depth))

    __radd__ = __add__

    def __sub__(self, other):
        other = self._other(other)
        return Scalar(self.field, _sub(self.value, other.value, self.field.depth))

    def __rsub__(self, other):
        return self._other(other).__sub__(self)

    def __mul__(self, other):
        other = self._other(other)
        return Scalar(self.field, _mul(self.value, other.value, self.field.depth,
                                       self.field._radicands))

    __rmul__ = __mul__

    def __truediv__(self, other):
        other = self._other(other)
        inverse = _inverse(other.value, self.field.depth, self.field._radicands)
        return Scalar(self.field, _mul(self.value, inverse, self.field.depth,
                                       self.field._radicands))

    def __rtruediv__(self, other):
        return self._other(other).__truediv__(self)

    def __neg__(self):
        return Scalar(self.field, _neg(self.value, self.field.depth))

    def __pos__(self):
        return self

    def __abs__(self):
        return -self if self.sign() < 0 else self

    def sign(self) -> int:
        return _sign(self.value, self.field.depth, self.field._radicands)

    def __bool__(self) -> bool:
        return not _is_zero(self.value, self.field.depth)

    def _compare(self, other) -> int:
        return (self - other).sign()

    def __eq__(self, other) -> bool:
        if not isinstance(other, (Scalar, int, Fraction, str)) or isinstance(other, bool):
            return NotImplemented
        try:
            return self._compare(other) == 0
        except ExactRealFieldRejected:
            return False

    def __ne__(self, other) -> bool:
        result = self.__eq__(other)
        return result if result is NotImplemented else not result

    def __lt__(self, other) -> bool:
        return self._compare(other) < 0

    def __le__(self, other) -> bool:
        return self._compare(other) <= 0

    def __gt__(self, other) -> bool:
        return self._compare(other) > 0

    def __ge__(self, other) -> bool:
        return self._compare(other) >= 0

    def __hash__(self) -> int:
        return hash((repr(self.field.to_json()), repr(self.to_json())))

    def __repr__(self) -> str:
        return "Scalar(%r)" % (self.to_json(),)

    def to_json(self):
        return _value_json(self.value, self.field.depth)

    def denominator_lcm(self) -> int:
        """Least common multiple of the denominators of all rational components."""
        return _leaf_denominator_lcm(self.value, self.field.depth)

    def dyadic_enclosure(self, bits: int) -> tuple[int, int]:
        """Return integers l,u proving l/2^bits <= self <= u/2^bits.

        Rational endpoints use directed integer division; positive radicals
        use directed integer square roots. Interval arithmetic encloses every
        operation in the tower. The width is not promised to be one unit:
        cancellations or large coefficients can produce wider enclosures.
        """
        if type(bits) is not int or bits < 1:
            _reject("dyadic precision must be a positive integer")
        roots = _dyadic_root_enclosures(tuple(self.field._radicands), bits)
        return _dyadic_value_enclosure(self.value, self.field.depth, roots, 1 << bits)

    def to_float(self) -> float:
        """Untrusted floating-point image for numerical proposers and reports only."""
        return _to_float(self.value, self.field.depth, self.field._radicands)

    def square_root(self) -> "Scalar | None":
        root = _square_root(self.value, self.field.depth, self.field._radicands)
        return None if root is None else Scalar(self.field, root)

    def as_rational(self) -> Fraction:
        """The rational value, or a typed rejection if the element is irrational."""
        value = self.value
        for _ in range(self.field.depth):
            a, b = value
            if not _is_zero_any(b):
                _reject("element is not rational")
            value = a
        return value

    def decimal_lower_bound(self, digits: int) -> str:
        """An exact decimal ``m / 10^digits <= self`` with ``m`` maximal, as a string."""
        return _decimal_rounding(self, digits, downward=True)

    def decimal_upper_bound(self, digits: int) -> str:
        return _decimal_rounding(self, digits, downward=False)


def _is_zero_any(value) -> bool:
    if isinstance(value, Fraction):
        return value == 0
    return _is_zero_any(value[0]) and _is_zero_any(value[1])


def _decimal_rounding(scalar: Scalar, digits: int, *, downward: bool) -> str:
    if type(digits) is not int or digits < 0:
        _reject("decimal digits must be a nonnegative integer")
    scale = 10 ** digits
    estimate = math.floor(scalar.to_float() * scale)
    # Correct the floating-point estimate with exact comparisons.
    candidate = estimate
    while scalar.field.embed(Fraction(candidate, scale)) > scalar:
        candidate -= 1
    while scalar.field.embed(Fraction(candidate + 1, scale)) <= scalar:
        candidate += 1
    if not downward and scalar.field.embed(Fraction(candidate, scale)) != scalar:
        candidate += 1
    sign = "-" if candidate < 0 else ""
    magnitude = abs(candidate)
    if digits == 0:
        return sign + str(magnitude)
    text = str(magnitude).rjust(digits + 1, "0")
    return sign + text[:-digits] + "." + text[-digits:]


# ---------------------------------------------------------------------------
# Convenience constructors for the fields the repository's examples need
# ---------------------------------------------------------------------------

def rational_field() -> RealQuadraticTower:
    return RealQuadraticTower()


def quadratic_field(radicand: object) -> RealQuadraticTower:
    """``QQ(sqrt radicand)`` for a positive non-square rational radicand."""
    return RealQuadraticTower([radicand])


def golden_ratio_field() -> RealQuadraticTower:
    """``QQ(sqrt 5)``, containing the golden ratio and ``cos(2 pi / 5) = (sqrt 5 - 1) / 4``."""
    return RealQuadraticTower([5])


def golden_ratio_root_field() -> RealQuadraticTower:
    """``QQ(sqrt 5)(sqrt phi)`` with ``phi = (1 + sqrt 5) / 2``, the field of unitary Fibonacci F-symbols."""
    base = golden_ratio_field()
    phi = (base.one() + base.sqrt_of_radicand(1)) / 2
    return RealQuadraticTower([5, phi.to_json()])


def pentagonal_trigonometric_field() -> RealQuadraticTower:
    """``QQ(sqrt 5)(sqrt(10 + 2 sqrt 5))``, containing ``sin(2 pi / 5) = sqrt(10 + 2 sqrt 5) / 4``."""
    base = golden_ratio_field()
    radicand = base.embed(10) + base.sqrt_of_radicand(1) * 2
    return RealQuadraticTower([5, radicand.to_json()])
