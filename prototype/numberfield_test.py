"""Focused regressions for the exact common-number-field substrate."""

import json
import os
from unittest.mock import patch

import sympy

from autotqft.backends import exact_algebraic as NF
from autotqft.backends import scalar_alphabets as ALPHABETS
from autotqft.evidence import exact_json as CI


def zero_decision_controls():
    """No numerical verdict after an unavailable exact decision."""
    phi = sympy.GoldenRatio
    for expression, expected in ((0, "zero"), (sympy.Rational(1, 10**80), "nonzero"),
                                 (phi**2-phi-1, "zero"),
                                 (sympy.sqrt(2)-sympy.sqrt(3), "nonzero")):
        assert NF.zero_status(expression) == expected
    for expression in (0.1, sympy.Symbol("x"), sympy.nan, sympy.oo):
        assert NF.zero_status(expression) == "unknown"
    for error in (NotImplementedError, ValueError, TypeError, sympy.PolynomialError,
                  sympy.polys.polyerrors.NotAlgebraic):
        with patch.object(sympy, "minimal_polynomial", side_effect=error("exact backend unavailable")), \
                patch.object(sympy.Expr, "equals", side_effect=AssertionError("heuristic equality is not exact evidence")):
            assert NF.zero_status(sympy.sqrt(2)-sympy.sqrt(3)) == "unknown"
            assert NF.zero_status(0) == "zero"
            assert NF.zero_status(sympy.Rational(-1, 7)) == "nonzero"
    with patch.object(NF, "_qqbar_is_zero", side_effect=AssertionError("ambient backend probe")):
        assert NF.zero_status(sympy.sqrt(2)) == "nonzero"
    for value, expected in ((None, "unknown"), (True, "zero"), (False, "nonzero")):
        with patch.object(NF, "_qqbar_is_zero", return_value=value) as selected, \
                patch.object(sympy, "minimal_polynomial", side_effect=AssertionError("silent fallback")):
            assert NF.zero_status(phi**2-phi-1, backend="sage") == expected
            selected.assert_called_once()
    print("EXACT_ZERO_DECISION_PASS backend_failure_is_unknown=true heuristic_fallback=false")


def literal_controls():
    def root(coeffs, index=1, order=NF.ROOT_ORDER):
        return dict(coeffs=coeffs, root_order=order, root_index=index)

    valid = [{"rat": [0, 1]}, {"rat": [-3, 7]}, root([1, 0, 1]),
             root([1, 0, 1], 2), root([-2, 0, 1]), root([1, 1, 1]),
             root([1, 0, 0, 0, 1], 4), root([-1, -1, 0, 1], 3)]
    bad = [None, [], {}, {"rat": [2, 2]}, {"rat": [1, -1]},
           {"rat": [1, 0]}, {"rat": [True, 1]}, {"rat": [1.0, 1]},
           {"rat": (1, 1)}, {"rat": [1]}, {"rat": [1, 1], "extra": 0},
           root([1, 1]), root([2, 0, 2]), root([-1, 0, -1]),
           root([1, 0, 0]), root([-1, 0, 1]), root([0, 0, 1]),
           root([True, 0, 1]), root([1.0, 0, 1]), root([1, 0, 1], 0),
           root([1, 0, 1], 3), root([1, 0, 1], True), root([1, 0, 1], 1.0),
           root([1, 0, 1], 1, "decimal"),
           {"coeffs": [1, 0, 1], "re": 0, "im": 1}]
    with patch.object(NF, "canonical_exact_roots", side_effect=AssertionError(
            "literal validation must not isolate or select roots")):
        for value in valid:
            assert NF.validate_literal(value) is value
        for value in bad:
            try:
                NF.validate_literal(value)
            except NF.ProductExactAlgebraicRejected:
                pass
            else:
                raise AssertionError(("accepted a noncanonical exact literal", value))
    for value in valid[:7]:
        assert NF.serialize(NF.decode(value)) == value
    print("EXACT_LITERAL_CONTROLS_PASS canonical_no_repair=true no_root_isolation=true")


def compositum_controls(*, zero_backend="sympy"):
    """Full former migration battery, with exact expectations, not a tolerance.

    This known-long substrate qualification is explicitly selected, not added
    to the ordinary gate. Cyclotomic containment gives the last two degrees;
    adjoining sqrt(phi) to Q(zeta_10) is a quadratic extension.
    """
    from time import perf_counter
    phi = sympy.GoldenRatio
    c7 = 2*sympy.cos(2*sympy.pi/7)
    z5, z7 = (sympy.exp(2*sympy.I*sympy.pi/n) for n in (5, 7))
    cases = [
        ("rational zero", 0, True), ("rational nonzero", sympy.Rational(-3,7), False),
        ("sqrt2", sympy.sqrt(2)**2-2, True), ("golden", phi**2-phi-1, True),
        ("quadratic nonzero", sympy.sqrt(2)-sympy.Rational(99,70), False),
        ("sqrtphi", sympy.sqrt(phi)**2-phi, True),
        ("cyclotomic real part", z5+1/z5-(sympy.sqrt(5)-1)/2, True),
        ("tower nonzero", sympy.sqrt(phi)+z7, False),
        ("cubic polynomial", c7**3+c7**2-2*c7-1, True),
        ("cubic nonzero", c7-1, False), ("seventh root", z7**7-1, True),
        ("phase alias", z5-sympy.exp(-8*sympy.I*sympy.pi/5), True),
        ("zeroth power", (c7*z7)**0-1, True), ("mixed tower", c7*z7-phi, False),
        ("below former numerical tolerance", sympy.Rational(1,10**80), False),
    ]
    for name, expression, expected in cases:
        print("EXACT_ZERO_START", name, flush=True)
        started = perf_counter()
        assert NF.zero_status(expression, backend=zero_backend) == ("zero" if expected else "nonzero"), name
        print("EXACT_ZERO_PASS", name, perf_counter()-started, flush=True)
    x = sympy.Symbol("x")
    for name, generators, degree in (
            ("sqrt2", [sympy.sqrt(2)], 2),
            ("sqrt5/zeta5", [sympy.sqrt(5),z5], 4),
            ("sqrtphi/zeta10", [sympy.sqrt(phi),sympy.exp(sympy.I*sympy.pi/5)], 8),
            ("cubic/zeta7", [c7,z7], 6),
            ("CRootOf/zeta7", [sympy.CRootOf(x**3+x**2-2*x-1,0),z7], 6)):
        print("EXACT_FIELD_START", name, flush=True)
        started = perf_counter()
        field = NF.Field(generators)
        assert field.degree == degree, (name, field.degree)
        for generator in generators:
            assert field(generator) == field.K.from_sympy(generator), name
        print("EXACT_FIELD_PASS", name, degree, perf_counter()-started, flush=True)


def cyclotomic_coordinate_controls():
    from flint import ctx
    for order in (5, 8, 9, 12, 16, 18):
        field = sympy.QQ.algebraic_field(sympy.exp(2*sympy.I*sympy.pi/order))
        z = field.unit
        for value in (field.zero, field.one, -field.one, z, -z, z**2, z/field(3), z+1):
            expected = NF.serialize(field.to_sympy(value))
            assert NF.serialize(value, field=field) == expected
    assert NF.serialize(sympy.QQ(2,3), field=sympy.QQ) == {"rat":[2,3]}
    field = sympy.QQ.algebraic_field(sympy.exp(sympy.I*sympy.pi/18))
    z = field.unit
    for inexact in (True,0.5,1j,sympy.Float("0.5")+sympy.I):
        try:
            NF.serialize(inexact,field=field)
        except NF.ProductExactAlgebraicRejected:
            pass
        else:
            raise AssertionError("field conversion silently repaired an inexact input")
    actual = (-z**10+z**3+z**4)/field(3)
    expected = dict(coeffs=[1,-18,270,378,1944,7290,-2916,-39366,39366,-39366,-177147,0,531441],
                    root_order=NF.ROOT_ORDER,root_index=12)
    with patch.object(NF, "canonical_exact_roots", side_effect=AssertionError("discarded field coordinates")):
        assert NF.serialize(actual, field=field) == expected
    polynomial = NF._primitive_minpoly(field.to_alg_num(actual))
    try:
        NF._cyclotomic_field_root_index(field, actual, polynomial+1)
    except NF.ProductExactAlgebraicOperationalUnavailable:
        pass
    else:
        raise AssertionError("unverified conjugates acquired an index")
    # Four real parts +/-sqrt(2) +/-q*sqrt(3), each with imaginary parts
    # +/-1/7. q lies strictly below sqrt(2/3); the middle pair is closer than
    # 10^-100, but its order is exact. No tolerance may merge it or tie it.
    from math import isqrt
    field = sympy.QQ.algebraic_field(sympy.exp(sympy.I*sympy.pi/12))
    z = field.unit
    denominator = 10**110
    q = sympy.Rational(isqrt(2*denominator**2//3),denominator)
    assert q*q < sympy.Rational(2,3) < (q+sympy.Rational(1,denominator))**2
    close = (z**3+z**-3) - field.convert(q)*(z**2+z**-2) + z**6/field(7)
    precision = ctx.prec
    assert NF.serialize(close, field=field)["root_index"] == 6
    assert ctx.prec == precision
    for failure in (ValueError("backend failure"),NotImplementedError("backend absent")):
        with patch.object(NF,"_cyclotomic_field_root_index",side_effect=failure):
            try:
                NF.serialize(actual,field=sympy.QQ.algebraic_field(sympy.exp(sympy.I*sympy.pi/18)))
            except NF.ProductExactAlgebraicOperationalUnavailable:
                pass
            else:
                raise AssertionError("backend failure acquired a scalar")
    print("CYCLOTOMIC_COORDINATES_PASS complete_conjugates=true exact_ties=true adaptive_precision=true")


def main():
    zero_decision_controls()
    literal_controls()
    cyclotomic_coordinate_controls()
    values = [sympy.Rational(a, 3) + sympy.Rational(b, 2)*sympy.sqrt(3)*sympy.I
              for a in (-2, 0, 3) for b in (-3, 0, 2)]
    literals = [NF.serialize(value) for value in values]
    decoded = ALPHABETS.scalar_field_values(literals + literals)
    assert len(decoded) == len(literals)
    field = NF.Field(decoded.values())
    assert field.degree == 2
    for value, literal in zip(values, literals):
        actual = decoded[CI.canonical_json(literal)]
        assert field(actual) == field(value)
        assert NF.serialize(actual) == literal
    for outside in (sympy.sqrt(5), sympy.exp(2*sympy.pi*sympy.I/5)):
        assert ALPHABETS.scalar_field_values(literals + [NF.serialize(outside)]) is None
    malformed = {"coeffs": [3, 0, 1], "root_order": NF.ROOT_ORDER, "root_index": 0}
    try:
        ALPHABETS.scalar_field_values([malformed])
    except ValueError:
        pass
    else:
        raise AssertionError("field membership bypassed canonical root validation")
    sixteenth = [sympy.exp(sympy.I*sympy.pi*k/8) for k in range(16)]
    sixteenth += [sympy.Rational(a,3)+sympy.Rational(b,2)*sympy.sqrt(d)
                  for d in (-1,2,-2) for a in (-2,0,3) for b in (-3,2)]
    literals16 = [NF.serialize(value) for value in sixteenth]
    decoded16 = ALPHABETS.scalar_field_values(literals16 + literals16)
    field16 = NF.Field(decoded16.values())
    assert field16.degree == 8
    for value,literal in zip(sixteenth,literals16):
        actual = field16(decoded16[CI.canonical_json(literal)])
        assert actual == field16(value)
        assert NF.serialize(field16.K.to_alg_num(actual)) == literal
    for outside in (sympy.sqrt(3), sympy.sqrt(5), sympy.sqrt(6)*sympy.I,
                    sympy.exp(sympy.I*sympy.pi/16)):
        assert ALPHABETS.scalar_field_values(literals16 + [NF.serialize(outside)]) is None
    assert ALPHABETS.scalar_field_values(literals + literals16) is None
    # Every quadratic subfield and every sign of the admitted off-axis
    # quartics stays in the same degree-eight compositum. This finite grid
    # checks the exact square-class criterion, not numerical membership.
    twentyfourth = [sympy.Rational(a,3)+sympy.Rational(b,2)*sympy.sqrt(d)
                    for d in (-6,-3,-2,-1,2,3,6) for a in (-2,0,3) for b in (-3,2)]
    twentyfourth += [r*sympy.sqrt(d)+s*sympy.I*sympy.sqrt(e)
                     for d in (1,2,3,6) for e in (1,2,3,6)
                     for r,s in ((1,1),(-1,1),(1,-1),(-1,-1),
                                 (sympy.Rational(2,3),sympy.Rational(-3,2)))]
    literals24 = [NF.serialize(value) for value in twentyfourth]
    decoded24 = ALPHABETS.scalar_field_values(literals24+literals24)
    assert decoded24 is not None
    field24 = NF.Field(decoded24.values())
    assert field24.degree == 8
    for value,literal in zip(twentyfourth,literals24):
        actual = field24(decoded24[CI.canonical_json(literal)])
        assert actual == field24(value)
        assert NF.serialize(field24.K.to_alg_num(actual)) == literal
    for outside in (sympy.sqrt(5), sympy.sqrt(7)*sympy.I,
                    sympy.exp(sympy.I*sympy.pi/8),
                    sympy.sqrt(2)+sympy.I*sympy.sqrt(5)):
        assert ALPHABETS.scalar_field_values(literals24+[NF.serialize(outside)]) is None
    for malformed in (
            {"coeffs":[1,0,-2,0,4],"root_order":NF.ROOT_ORDER,"root_index":5},
            {"coeffs":[2,0,-4,0,8],"root_order":NF.ROOT_ORDER,"root_index":1}):
        try:
            ALPHABETS.scalar_field_values([malformed])
        except ValueError:
            pass
        else:
            raise AssertionError("quartic selection bypassed the canonical literal boundary")
    print("EXACT_TWENTYFOURTH_ALPHABET_PASS",len(literals24),flush=True)
    # Exact embeddings from the primitive-element algorithm must retain the
    # selected complex roots, general coercion and fresh local domain elements.
    for generators in ([0, 1, sympy.Rational(-3, 7)],
                       [sympy.sqrt(2), sympy.sqrt(3)],
                       [sympy.sqrt(2), -sympy.sqrt(2), 1/sympy.sqrt(2)] * 3,
                       [sympy.sqrt(2 + sympy.sqrt(2)), sympy.I],
                       [sympy.exp(2*sympy.pi*sympy.I/5)**k for k in range(1, 5)]):
        field = NF.Field(iter(generators))
        for value in generators:
            exact = sympy.sympify(value)
            assert field(exact) == field.K.from_sympy(exact)
            if not exact.is_Rational:
                assert field(exact) is not field(exact)
        for a in generators:
            for b in generators:
                assert field(a)*field(b) == field.K.from_sympy(sympy.sympify(a)*b)
    primitive = sympy.primitive_element
    zeta5 = sympy.exp(2*sympy.pi*sympy.I/5)
    zeta20 = sympy.exp(sympy.pi*sympy.I/10)
    generators = [sympy.sqrt(5), zeta5, zeta20, -sympy.sqrt(5), zeta5] * 3
    with patch.object(sympy, "primitive_element", wraps=primitive) as construction:
        field = NF.Field(iter(generators))
    proposed = construction.call_args_list[0].args[0]
    assert proposed[0] == zeta20 and set(proposed) == set(generators)
    assert len(proposed) == len(set(generators))
    for value in generators:
        assert field(value) == field.K.from_sympy(value)
    calls = []
    def unavailable_coordinates(*args, **kwargs):
        calls.append(bool(kwargs.get("ex")))
        if kwargs.get("ex"):
            raise ValueError("forced unavailable primitive coordinates")
        return primitive(*args, **kwargs)
    with patch.object(sympy, "primitive_element", unavailable_coordinates):
        field = NF.Field(iter([sympy.sqrt(2)] * 3))
        assert field(sympy.sqrt(2))**2 == 2*field.one
        assert not field._generator_coordinates
    assert calls == [True, False]

    assert NF.inverse_totient_orders(1) == (1, 2)
    assert NF.inverse_totient_orders(2) == (3, 4, 6)
    assert NF.inverse_totient_orders(4) == (5, 8, 10, 12)
    assert 900 in NF.inverse_totient_orders(240)
    assert NF.root_of_unity_orders_in_field_degree(4) == (
        1, 2, 3, 4, 5, 6, 8, 10, 12)

    controls = json.load(open(os.path.join(
        os.path.dirname(__file__),
        "fixtures", "root_of_unity_exact_controls.json")))
    assert controls["schema"] == "root-of-unity-exact-controls@v1"
    for case in controls["cases"]:
        input_order = case["input_order"]
        input_exponent = case["input_exponent"]
        value = sympy.exp(
            2 * sympy.pi * sympy.I *
            sympy.Rational(input_exponent, input_order))
        data = NF.root_of_unity_data(value)
        assert data is not None
        assert data[1:] == (
            sympy.Rational(
                case["canonical_exponent"],
                case["canonical_order"]),
            case["canonical_order"])

    zeta16 = (
        sympy.sqrt(2 + sympy.sqrt(2)) / 2
        + sympy.I * sympy.sqrt(2 - sympy.sqrt(2)) / 2
    )
    zeta16_data = NF.root_of_unity_data(zeta16)
    assert zeta16_data is not None
    assert zeta16_data[1:] == (sympy.Rational(1, 16), 16)

    x = sympy.Symbol("_numberfield_test_x")
    cyclotomic_root = sympy.CRootOf(sympy.cyclotomic_poly(5, x), 0)
    cyclotomic_data = NF.root_of_unity_data(cyclotomic_root)
    assert cyclotomic_data is not None
    assert cyclotomic_data[2] == 5
    assert NF.root_of_unity_data(sympy.sqrt(2)) is None

    # Keep complete selected ambient fields, including nonprimitive powers
    # whose minimal polynomial is smaller than their supplied coordinate field.
    # An independent coordinate equality checks the separation-based result.
    for order in (3, 4, 5, 8):
        generator = sympy.exp(2 * sympy.pi * sympy.I / order)
        for exponent in range(order):
            value = sympy.AlgebraicNumber(generator, [1] + [0] * exponent)
            expected_phase = sympy.Rational(exponent, order)
            actual = NF.root_of_unity_data(value)
            assert actual is not None and actual[1:] == (expected_phase, int(expected_phase.q))
            reference = sympy.polys.numberfields.to_number_field(actual[0], generator)
            assert reference.root == value.root and reference.coeffs() == value.coeffs()
            assert NF.minpoly(value).as_expr(x) == sympy.cyclotomic_poly(actual[2], x)
        # Near a unit root is not a unit root, even far below the ordering
        # heuristic's floating precision. The exact minpoly premise must fail.
        assert NF.root_of_unity_data(generator * (1 + sympy.Rational(1, 10**60))) is None

    generators = [zeta16, zeta16, zeta16**3, zeta16**3] * 128
    field = NF.Field(generators)

    assert field.degree == 8
    z = field(zeta16)
    assert z**8 == -field.one
    assert field(zeta16**3) == z**3
    print(
        "numberfield_test: complete inverse totient, exact root identity, "
        "order>840, and duplicate generators pass")


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--full-composita", action="store_true",
                        help="also qualify all former migration-battery exact zero and compositum cases")
    parser.add_argument("--zero-backend", choices=("sympy", "sage"), default="sympy",
                        help="explicit exact zero backend for the selected full-composita battery")
    options = parser.parse_args()
    main()
    if options.full_composita:
        compositum_controls(zero_backend=options.zero_backend)
