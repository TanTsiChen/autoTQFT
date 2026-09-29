"""Exact budget slack for a fusion ring given by integer structure constants.

slack = D - r + 2 - M^2 - M, D = FPdim = sum d_i^2.
D is the Perron-Frobenius eigenvalue of the symmetric nonnegative integer matrix
K = sum_i N_i N_i^T  ((N_i)_{ab} = N_{ia}^b), since K d = (sum_i d_i d_{i*}) d.
Exact rational bounds for D:
  lower: Rayleigh quotient v^T K v / v^T v   (any nonzero rational v; K symmetric)
  upper: Collatz-Wielandt max_a (K v)_a / v_a (any positive rational v; K >= 0)
Both computed in exact integer/Fraction arithmetic.  Floats only choose v.
"""
from fractions import Fraction as Fr
import numpy as np


def dual_of(N):
    r = N.shape[0]
    du = []
    for a in range(r):
        bs = [b for b in range(r) if N[a, b, 0] == 1]
        assert len(bs) == 1
        du.append(bs[0])
    return du


def pf_vector(N):
    r = N.shape[0]
    S = N.sum(axis=0).astype(float)  # (sum_a N_a)_{xy}
    # PF left/right: N_a d = d_a d  with (N_a)_{xy}=N_{ax}^y ; sum_y N_{ax}^y d_y = d_a d_x
    T = S  # T_{xy} = sum_a N_{ax}^y
    w, V = np.linalg.eig(T)
    i = np.argmax(w.real)
    v = np.abs(V[:, i].real)
    v = v / v[0]
    # refine by power iteration on T
    for _ in range(200):
        v2 = T @ v
        v2 = v2 / v2[0]
        if np.max(np.abs(v2 - v)) < 1e-15:
            v = v2
            break
        v = v2
    return v


def multiplicity_max(N, dual):
    r = N.shape[0]
    M = int(N.max())
    arg = [tuple(int(t) for t in x) for x in np.argwhere(N == M)]
    xxx_selfdual = [a for (a, b, c) in arg if a == b == c and dual[a] == a]
    only_selfdual_xxx = all(a == b == c and dual[a] == a for (a, b, c) in arg)
    return M, arg, xxx_selfdual, only_selfdual_xxx


def D_bounds(N, v_float=None, scale=2 ** 40):
    r = N.shape[0]
    if v_float is None:
        v_float = pf_vector(N)
    v = [max(1, int(round(x * scale))) for x in v_float]
    Nobj = [[[int(N[i, a, b]) for b in range(r)] for a in range(r)] for i in range(r)]
    num = 0
    Kv = [0] * r
    for i in range(r):
        Ni = Nobj[i]
        # w = N_i^T v : w_b = sum_a N_{ia}^b v_a
        w = [0] * r
        for a in range(r):
            va = v[a]
            row = Ni[a]
            for b in range(r):
                if row[b]:
                    w[b] += row[b] * va
        num += sum(x * x for x in w)
        # K v += N_i w : (N_i w)_a = sum_b N_{ia}^b w_b
        for a in range(r):
            row = Ni[a]
            s = 0
            for b in range(r):
                if row[b]:
                    s += row[b] * w[b]
            Kv[a] += s
    den = sum(x * x for x in v)
    lower = Fr(num, den)
    upper = max(Fr(Kv[a], v[a]) for a in range(r))
    return lower, upper


def budget(N, dual=None, v_float=None):
    if dual is None:
        dual = dual_of(N)
    r = N.shape[0]
    M, arg, xxx, only = multiplicity_max(N, dual)
    lo, hi = D_bounds(N, v_float)
    c = r - 2 + M * M + M
    return dict(r=r, M=M, D_lo=lo, D_hi=hi, slack_lo=lo - c, slack_hi=hi - c,
                D_float=float(lo), slack_float=float(lo - c), argmax=arg[:6],
                selfdual_XXX=xxx, only_selfdual_XXX=only,
                certified_holds=(lo - c) >= 0, certified_violates=(hi - c) < 0)


def K_matrix(N):
    r = N.shape[0]
    K = np.zeros((r, r), dtype=object)
    for i in range(r):
        Ni = N[i].astype(object)
        K = K + Ni.dot(Ni.T)
    return K


def exact_D(N, lo, hi):
    """Minimal polynomial (sympy Poly, integer) of D=FPdim(R): the irreducible factor of charpoly(K)
    having a root in [lo,hi] (checked by exact Sturm root counting)."""
    import flint
    import sympy
    r = N.shape[0]
    K = K_matrix(N)
    Km = flint.fmpz_mat([[int(K[a, b]) for b in range(r)] for a in range(r)])
    cp = Km.charpoly()
    c, facs = cp.factor()
    x = sympy.Symbol('x')
    found = []
    for f, e in facs:
        coeffs = [int(t) for t in f.coeffs()]  # low -> high
        P = sympy.Poly(list(reversed(coeffs)), x)
        cnt = P.count_roots(sympy.Rational(lo.numerator, lo.denominator), sympy.Rational(hi.numerator, hi.denominator))
        if cnt:
            found.append(P)
    assert len(found) == 1, found
    return found[0]
