"""Catalogue of candidate centres Z(K) (dims, twists) for integral K of small dimension.
Exploratory.  Pointed abelian centres: all metric groups with a Lagrangian ~ A (p-parts combined).
Non-abelian D^omega(G): flux formula with cyclic (or Schur-trivial) centralizers:
theta(g, rho) = eta_g * rho(g)/dim rho with eta_g = exp(2 pi i p_g / ord(g)^2), p_g the restriction
of omega to <g>."""
from fractions import Fraction as Fr
from metric_groups import metric_groups


def frac1(v):
    return v - (v.numerator // v.denominator)


def combine(tw1, tw2):
    return tuple(sorted(frac1(a + b) for a in tw1 for b in tw2))


def pointed(A_parts):
    """A_parts: list of p-primary abelian groups (tuples). Returns list of (label, ZK)."""
    lists = [[(f"{A}#{i}", tw) for i, tw in enumerate(metric_groups(A))] for A in A_parts]
    out = [("", (Fr(0),))]
    for L in lists:
        out = [(l1 + " " + l2, combine(t1, t2)) for (l1, t1) in out for (l2, t2) in L]
    res, seen = [], set()
    for lab, tw in out:
        if tw in seen:
            continue
        seen.add(tw)
        res.append(("pointed " + lab.strip(), [(1, r) for r in tw]))
    return res


def S3_twisted(p2, p3):
    Y = [(1, Fr(0)), (1, Fr(0)), (2, Fr(0))]
    for j in range(2):
        Y.append((3, frac1(Fr(j, 2) + Fr(p2, 4))))
    for j in range(3):
        Y.append((2, frac1(Fr(j, 3) + Fr(p3, 9))))
    return Y


def S3_all():
    return [(f"D^w(S3) p2={p2} p3={p3}", S3_twisted(p2, p3)) for p2 in range(2) for p3 in range(3)]


def _flux(size, dims_twists):
    return [(size * d, frac1(t)) for d, t in dims_twists]


def A4_untwisted():
    Y = _flux(1, [(1, 0), (1, 0), (1, 0), (3, 0)])
    Y += _flux(3, [(1, 0), (1, 0), (1, Fr(1, 2)), (1, Fr(1, 2))])
    for _ in range(2):
        Y += _flux(4, [(1, Fr(j, 3)) for j in range(3)])
    return Y


def D12_untwisted():
    Y = _flux(1, [(1, 0)] * 4 + [(2, 0)] * 2)
    Y += _flux(1, [(1, 0), (1, 0), (1, Fr(1, 2)), (1, Fr(1, 2)), (2, Fr(1, 2)), (2, 0)])
    Y += _flux(2, [(1, Fr(j, 6)) for j in range(6)])
    Y += _flux(2, [(1, Fr(j % 3, 3)) for j in range(6)])
    for _ in range(2):
        Y += _flux(3, [(1, 0), (1, 0), (1, Fr(1, 2)), (1, Fr(1, 2))])
    return Y


def Dic3_twisted(r=0):
    """D^omega(Dic3), omega = r in H^3 = Z12, restricted to cyclic subgroups by reduction
    (model; for r = 0 this is the untwisted double)."""
    def eta(order):
        return Fr(r % order, order * order)
    Y = _flux(1, [(1, 0)] * 4 + [(2, 0)] * 2)
    e2 = eta(2)
    Y += _flux(1, [(1, e2), (1, e2 + Fr(1, 2)), (1, e2), (1, e2 + Fr(1, 2)), (2, e2 + Fr(1, 2)), (2, e2)])
    Y += _flux(2, [(1, eta(6) + Fr(j, 6)) for j in range(6)])
    Y += _flux(2, [(1, eta(3) + Fr(j % 3, 3)) for j in range(6)])
    for _ in range(2):
        Y += _flux(3, [(1, eta(4) + Fr(j, 4)) for j in range(4)])
    return Y


def check_total(Y, N):
    return sum(d * d for d, t in Y) == N * N
