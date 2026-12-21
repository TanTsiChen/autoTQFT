"""Exact two-endpoint interchange check for FLAGSHIP_A23 (3), independent of the clock."""
from itertools import product


def corner(incoming, outgoing, leg, new_incoming, new_outgoing):
    """Return signed monomial (coefficient, degree) in t for a tau insertion."""
    a, b, c, e, f, z = 1, incoming, leg, new_incoming, outgoing, new_outgoing
    if 1 in (a+b+e, e+c+z, b+c+f, a+f+z):
        return 0, 0
    if a == b == c == z == 1:
        if e != f:
            return 1, 1
        return (1 if e == 0 else -1), 2
    return 1, 0


def add_product(poly, sign, *factors):
    degree = 0
    for coefficient, power in factors:
        degree += power
        sign *= coefficient
    poly[degree] += sign


def check():
    # First face traverses p -> x -> q, second traverses r -> x -> s
    # in the opposite direction on x. Uppercase denotes the final value.
    count = 0
    for labels in product((0, 1), repeat=10):
        p, q, r, s, x, P, Q, R, S, X = labels
        diff = [0] * 9
        for y in (0, 1):
            add_product(diff, 1,
                        corner(p, x, s, P, y), corner(x, q, r, y, Q),
                        corner(r, y, Q, R, X), corner(y, s, P, X, S))
            add_product(diff, -1,
                        corner(r, x, q, R, y), corner(x, s, p, y, S),
                        corner(p, y, S, P, X), corner(y, q, R, X, Q))
        # t^4 = 1 - t^2, with maximum initial degree 8
        for k in range(8, 3, -1):
            diff[k - 4] += diff[k]
            diff[k - 2] -= diff[k]
        if any(diff[:4]):
            raise ArithmeticError((labels, diff[:4]))
        count += 1
    print("Shared-edge interchange holds exactly for", count, "endpoint assignments.")


if __name__ == "__main__":
    check()
