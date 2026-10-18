"""Bounded exact scalar alphabets for verifier and identity kernel selection.

Selection is a sufficient arithmetic-domain test, not a category verdict.
Canonical literal keys belong here; the reusable exact algebra stays independent
of evidence serialization and repository imports.
"""

import functools
import math

import sympy

from autotqft.evidence import exact_json as CI
from autotqft.backends import exact_algebraic as EXACT


@functools.lru_cache(maxsize=1)
def phase_values_24():
    """Canonical literals and exact values of the selected 24th-root field.

    This finite table selects an arithmetic domain, not valid categories.
    """
    values = tuple(sympy.expand_complex(sympy.exp(
        2 * sympy.pi * sympy.I * sympy.Rational(k, 24))) for k in range(24))
    return tuple((CI.canonical_json(EXACT.serialize(value)), value) for value in values)


def scalar_field_values(values, *, generator=None):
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
    reader = EXACT.LiteralDecoder(generator)
    for value in values:
        key = CI.canonical_json(value)
        if key in decoded:
            continue
        if set(value) != {"rat"}:
            coefficients = (generator or {}).get("coeffs", ()) if "coordinates" in value else value.get("coeffs", ())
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
        decoded[key] = reader(value)
    return decoded
