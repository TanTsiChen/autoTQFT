"""Independent SymPy differential for ADR 0021 trace-form point counts.

The production witness replayer uses Julia ``SparsePoly`` arithmetic.  This
test deliberately reconstructs standard monomials and multiplication matrices
through SymPy, then computes

    T[i,j] = trace(M_i * M_j)

directly.  It shares neither the production normal-form representation nor the
production trace-assembly formula.
"""

import itertools

from sympy import Matrix, Poly, QQ, groebner, symbols


class PositiveDimensional(Exception):
    pass


def _standard_monomial_exponents(basis):
    leading = [
        polynomial.LM(order=basis.order).exponents
        for polynomial in basis.polys
    ]
    dimension = len(basis.gens)
    bounds = []
    for variable in range(dimension):
        pure_powers = [
            exponent[variable]
            for exponent in leading
            if exponent[variable] > 0 and
            all(
                exponent[other] == 0
                for other in range(dimension)
                if other != variable)
        ]
        if not pure_powers:
            raise PositiveDimensional(
                "leading ideal has no pure power for one variable")
        bounds.append(min(pure_powers))
    return [
        exponent
        for exponent in itertools.product(
            *(range(bound) for bound in bounds))
        if not any(
            all(
                exponent[index] >= initial[index]
                for index in range(dimension))
            for initial in leading)
    ]


def trace_form_rank(polynomials, generators):
    """Return ``(scheme_length, trace_rank)`` over ``QQ`` exactly."""
    basis = groebner(
        polynomials, *generators, domain=QQ, order="grevlex")
    if not basis.is_zero_dimensional:
        raise PositiveDimensional("quotient is not zero dimensional")
    exponents = _standard_monomial_exponents(basis)
    monomials = [
        Poly.from_dict(
            {exponent: QQ.one},
            generators,
            domain=QQ).as_expr()
        for exponent in exponents
    ]
    exponent_index = {
        exponent: index
        for index, exponent in enumerate(exponents)
    }
    multiplication = []
    for left in monomials:
        columns = []
        for right in monomials:
            _, remainder = basis.reduce(left * right)
            polynomial = Poly(
                remainder, *generators, domain=QQ)
            column = [QQ.zero] * len(monomials)
            for exponent, coefficient in polynomial.terms():
                if exponent not in exponent_index:
                    raise AssertionError(
                        "normal form escaped the standard-monomial basis")
                column[exponent_index[exponent]] = coefficient
            columns.append(column)
        multiplication.append(Matrix.hstack(*[
            Matrix(column) for column in columns
        ]))
    trace_gram = Matrix([
        [
            (multiplication[left] *
             multiplication[right]).trace()
            for right in range(len(monomials))
        ]
        for left in range(len(monomials))
    ])
    return len(monomials), int(trace_gram.rank())


def main():
    x, y = symbols("x y")
    controls = [
        # The committed Julia witness control.
        ([x**2, y**2], (x, y), (4, 1)),
        # An irreducible residue field contributes both geometric embeddings.
        ([x**2 + 1], (x,), (2, 2)),
        # One doubled rational point plus one reduced rational point.
        ([x**2 * (x - 1)], (x,), (3, 2)),
        # Two conjugate points, each with scheme multiplicity two.
        ([(x**2 - 2)**2], (x,), (4, 2)),
        # A reduced split quotient.
        ([x * (x - 1) * (x + 1)], (x,), (3, 3)),
        # Product of one nilpotent direction with three reduced y-points.
        ([x**2, y**3 - y], (x, y), (6, 3)),
    ]
    for polynomials, generators, expected in controls:
        assert trace_form_rank(
            polynomials, generators) == expected

    try:
        trace_form_rank([x * y], (x, y))
    except PositiveDimensional:
        pass
    else:
        raise AssertionError(
            "positive-dimensional quotient received a finite point count")

    print(
        "trace_form_independent_test: independent SymPy multiplication-"
        "matrix ranks match six radical/nonradical QQ controls")


if __name__ == "__main__":
    main()
