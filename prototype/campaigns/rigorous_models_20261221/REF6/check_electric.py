"""Exact check of the 16-spin return and turn in A265, eq. (5)."""
import json
from fractions import Fraction as Q
from pathlib import Path

# Basis 1, sqrt(5), sqrt(17), sqrt(85).
rad = (1, 5, 17, 85)
one = (1, 0, 0, 0)
zero = (0, 0, 0, 0)


def mul(*args):
    u = one
    for v in args:
        z = [0] * 4
        for i, a in enumerate(u):
            for j, b in enumerate(v):
                z[i ^ j] += a * b * rad[i & j]
        u = tuple(z)
    return u


def scale(a, v):
    return tuple(a * b for b in v)


def add(*args):
    return tuple(map(sum, zip(*args)))


def inverse(u):
    a, b, c, d = u
    w = mul((a, -b, c, -d), (a, b, -c, -d), (a, -b, -c, d))
    n, *others = mul(w, u)
    assert n and not any(others)
    return scale(Q(1, n), w)


def weights(factors):
    """Accumulate excitation count using signed products of the two overlaps."""
    coeff = [one]
    for ground, excited in factors:
        coeff = [add(mul(x, ground), mul(y, excited))
                 for x, y in zip(coeff + [zero], [zero] + coeff)]
    return coeff


def electric(turn):
    # Bloch directions (1,0,2) and (1,0,4) give inner product 9/sqrt(85).
    a = (Q(1, 2), 0, 0, Q(9, 170))
    d = (Q(1, 2), Q(1, 10), 0, 0)
    strong = weights([(a, add(one, scale(-1, a)))] * 4)
    weak = weights([(d, scale(-1 if j < 8 * turn else 1, add(one, scale(-1, d))))
                    for j in range(12)])
    # Divide by sqrt(5) at the same time as by the energy cost.
    return add(*(mul(x, y, inverse((80, 2*k-12, 0, 2*h-4)))
                 for h, x in enumerate(strong) for k, y in enumerate(weak)))


def compare():
    record = json.loads(Path("../A/results/phys3_words.json").read_text())["H4_per_vertex"]
    for turn, key in enumerate(("identity_over_sqrt5", "B_over_sqrt5")):
        x, *others = electric(turn)
        assert not any(others) and x > 0
        assert -2*x == Q(record[key])
        print(key, -2*x)
        if turn:
            square = 5*(2*x)**2
            assert Q(10088833, 10**10)**2 < square < Q(10088834, 10**10)**2
            assert Q(1, 1000)**2 < square < Q(1, 900)**2
            print("10088833 < 10^10 kappa < 10088834")


if __name__ == "__main__":
    compare()
