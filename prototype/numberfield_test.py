"""Focused regressions for the exact common-number-field substrate."""

import sympy

import numberfield as NF


def main():
    zeta16 = (
        sympy.sqrt(2 + sympy.sqrt(2)) / 2
        + sympy.I * sympy.sqrt(2 - sympy.sqrt(2)) / 2
    )
    generators = [zeta16, zeta16, zeta16**3, zeta16**3] * 128
    field = NF.Field(generators)

    assert field.degree == 8
    z = field(zeta16)
    assert z**8 == -field.one
    assert field(zeta16**3) == z**3
    print("numberfield_test: duplicate exact generators preserve Q(zeta_16)")


if __name__ == "__main__":
    main()
