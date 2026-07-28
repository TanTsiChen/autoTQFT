"""Focused regressions for the exact common-number-field substrate."""

import json
import os

import sympy

import numberfield as NF


def main():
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
    main()
