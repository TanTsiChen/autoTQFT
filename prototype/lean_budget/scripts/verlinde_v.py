"""V-row Verlinde check for an explicit configuration (exploratory, NOT machine-checked).

Given (N, k) and an explicit list of centre simples (a, b, multiplicity) (twists are irrelevant
here), compute dim Hom(1, V^m) = D^-2 sum_Z dim(Z)^2 lambda_Z^m with the Galois-determined V-row
eigenvalue lambda_Z = s (1 + k x) tau(dim Z) / dim Z  (s = +-1 global sign; for pure-X simples
lambda = -s).  Exact arithmetic in Q(x), x^2 = N + kappa x.
"""
from fractions import Fraction as Fr


class Qx:
    def __init__(s, N, kap, p, q=0):
        s.N, s.kap, s.p, s.q = N, kap, Fr(p), Fr(q)

    def _c(s, o):
        return o if isinstance(o, Qx) else Qx(s.N, s.kap, o)

    def __add__(s, o):
        o = s._c(o); return Qx(s.N, s.kap, s.p + o.p, s.q + o.q)
    __radd__ = __add__

    def __neg__(s):
        return Qx(s.N, s.kap, -s.p, -s.q)

    def __sub__(s, o):
        return s + (-s._c(o))

    def __mul__(s, o):
        o = s._c(o)
        # (p + q x)(r + t x) = pr + (pt + qr) x + qt (N + kap x)
        return Qx(s.N, s.kap, s.p * o.p + s.q * o.q * s.N, s.p * o.q + s.q * o.p + s.q * o.q * s.kap)
    __rmul__ = __mul__

    def conj(s):  # x -> kap - x
        return Qx(s.N, s.kap, s.p + s.q * s.kap, -s.q)

    def norm(s):
        return (s * s.conj()).p

    def inv(s):
        n = s.norm(); c = s.conj()
        return Qx(s.N, s.kap, c.p / n, c.q / n)

    def __truediv__(s, o):
        return s * s._c(o).inv()

    def is_rational_int(s):
        return s.q == 0 and s.p.denominator == 1

    def is_integral(s):
        tr = 2 * s.p + s.q * s.kap
        nm = s.norm()
        return Fr(tr).denominator == 1 and Fr(nm).denominator == 1


def verlinde_V(N, k, simples, mmax=8, sign=1):
    """simples: list of (a, b, mult).  Returns (list of Hom(1, V^m)), ok flag, eigen-integrality."""
    kap = N * k
    x = Qx(N, kap, 0, 1)
    Vd = 1 + k * x
    D = 2 * N + kap * x
    tot_dim2 = Qx(N, kap, 0)
    lams = []
    eig_ok = True
    for (a, b, mult) in simples:
        d = a + b * x
        if a == 0:
            lam = Qx(N, kap, -sign)
        else:
            lam = Vd * d.conj() / d * sign
        if not lam.is_integral():
            eig_ok = False
        lams.append((d, lam, mult))
        tot_dim2 = tot_dim2 + d * d * mult
    out = []
    ok = True
    assert (tot_dim2 - D * D).p == 0 and (tot_dim2 - D * D).q == 0, "sum dim^2 != D^2"
    for m in range(mmax + 1):
        s = Qx(N, kap, 0)
        for d, lam, mult in lams:
            p = Qx(N, kap, 1)
            for _ in range(m):
                p = p * lam
            s = s + d * d * p * mult
        h = s / (D * D)
        out.append(h)
        if not (h.is_rational_int() and h.p >= 0):
            ok = False
    return out, ok, eig_ok
