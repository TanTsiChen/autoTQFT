"""Exploratory (NOT machine-verified) exact LP test of the first two square moments of
`CentreDataEven` for a pair (N, k) of `budget_core`.

The constraints are exactly those used by `CentreDataEven.weak_duality` /
`CentreDataEven.exists_branch` (MomentDuality.lean), projected to Q(sqrt s) (by Galois
averaging, feasibility of the full cyclotomic system is equivalent to feasibility of the
projected one):

  w_y >= 0 on roots of unity y whose order involves only the Cauchy primes
  (primes dividing N (kappa^2 + 4N)), plus a "sink" of roots with zero projections;
  sum w = W = 2N + (N^2 - 1) k^2 / 2;
  sum w y   = P1 = -(k/2)(eps f sqrt s + k);
  sum w y^2 = P2 = eps f sqrt s (nu - k t / 2) - k^2/2,  nu = +-1, t in Z, |t| <= N.

Projection coordinates: T(z) and T(z h)/s, with T the normalized trace and h = sqrt s
realised by Gauss sums.  The LP is solved exactly (Fractions, Bland's rule).

Usage: python3 moment_lp.py N k
"""
import sys
from fractions import Fraction as Fr
from math import gcd, isqrt


def factor(n):
    f, p = {}, 2
    while p * p <= n:
        while n % p == 0:
            f[p] = f.get(p, 0) + 1
            n //= p
        p += 1
    if n > 1:
        f[n] = f.get(n, 0) + 1
    return f


def mobius_phi(m):
    f = factor(m)
    mu = 0 if any(e > 1 for e in f.values()) else (-1) ** len(f)
    ph = 1
    for p, e in f.items():
        ph *= (p - 1) * p ** (e - 1)
    return mu, ph


_T = {}


def T_root(e, L):
    """normalized trace of zeta_L^e"""
    m = L // gcd(e % L, L)
    if m not in _T:
        mu, ph = mobius_phi(m)
        _T[m] = Fr(mu, ph)
    return _T[m]


def T_elem(x, L):
    return sum((c * T_root(e, L) for e, c in x.items()), Fr(0))


def mul(x, y, L):
    r = {}
    for e1, c1 in x.items():
        for e2, c2 in y.items():
            e = (e1 + e2) % L
            r[e] = r.get(e, 0) + c1 * c2
    return {e: c for e, c in r.items() if c != 0}


def legendre(a, p):
    a %= p
    if a == 0:
        return 0
    return 1 if pow(a, (p - 1) // 2, p) == 1 else -1


def sqrt_elem(s, L):
    """group-ring element h with h^2 = s, built from Gauss sums (L divisible by 4s or 8s)"""
    h = {0: Fr(1)}
    for p in factor(s):
        if p == 2:
            hp = {L // 8: Fr(1), (7 * L // 8) % L: Fr(1)}
        else:
            g = {(a * L // p) % L: Fr(legendre(a, p)) for a in range(1, p)}
            if p % 4 == 1:
                hp = g
            else:  # g^2 = -p ; sqrt p = -i g
                hp = mul({(3 * L // 4) % L: Fr(1)}, g, L)
        h = mul(h, hp, L)
    return h


def simplex_feasible(A, b):
    """Exact phase-I simplex: is {x >= 0 : A x = b} nonempty?  (Bland's rule)"""
    m, n = len(A), len(A[0])
    A = [row[:] for row in A]
    b = b[:]
    for i in range(m):
        if b[i] < 0:
            A[i] = [-v for v in A[i]]
            b[i] = -b[i]
    # tableau with artificials
    tab = [A[i] + [Fr(1) if j == i else Fr(0) for j in range(m)] + [b[i]] for i in range(m)]
    basis = [n + i for i in range(m)]
    ncol = n + m
    # objective: minimize sum of artificials -> reduced costs
    def obj_row():
        r = [Fr(0)] * (ncol + 1)
        for i in range(m):
            if basis[i] >= n:
                for j in range(ncol + 1):
                    r[j] += tab[i][j]
        for j in range(n, ncol):
            if j in basis:
                r[j] = Fr(0)
        return r
    while True:
        z = obj_row()
        enter = None
        for j in range(n):
            if j not in basis and z[j] > 0:
                enter = j
                break
        if enter is None:
            return z[ncol] == 0
        best, leave = None, None
        for i in range(m):
            if tab[i][enter] > 0:
                ratio = tab[i][ncol] / tab[i][enter]
                if best is None or ratio < best or (ratio == best and basis[i] < basis[leave]):
                    best, leave = ratio, i
        if leave is None:
            return z[ncol] == 0
        piv = tab[leave][enter]
        tab[leave] = [v / piv for v in tab[leave]]
        for i in range(m):
            if i != leave and tab[i][enter] != 0:
                f = tab[i][enter]
                tab[i] = [a - f * c for a, c in zip(tab[i], tab[leave])]
        basis[leave] = enter


def squarefree_part(n):
    f = factor(n)
    s, fsq = 1, 1
    for p, e in f.items():
        if e % 2:
            s *= p
        fsq *= p ** (e // 2)
    return s, fsq


def features(N, k):
    kappa = N * k
    disc = kappa * kappa + 4 * N
    s, f = squarefree_part(disc)
    primes = sorted(set(factor(N * disc)) | {2})
    # L: enough so that y and y^2 (with h of conductor dividing 8s) are covered
    L = 1
    for p in primes:
        L *= p ** (5 if p == 2 else 1)
    for p in factor(s):
        if L % (p * p) != 0:
            L *= p
    h = sqrt_elem(s, L)
    feats = set()
    for e in range(L):
        y = {e: Fr(1)}
        y2 = {(2 * e) % L: Fr(1)}
        feats.add((T_root(e, L), T_elem(mul(y, h, L), L) / s,
                   T_root(2 * e, L), T_elem(mul(y2, h, L), L) / s))
    feats.add((Fr(0),) * 4)
    return s, f, sorted(feats), L


def run(N, k, verbose=True):
    s, f, feats, L = features(N, k)
    W = 2 * N + Fr((N * N - 1) * k * k, 2)
    survivors = []
    for eps in (1, -1):
        for nu in (1, -1):
            for t in range(-N, N + 1):
                rhs = [W, -Fr(k * k, 2), -Fr(k * eps * f, 2), -Fr(k * k, 2),
                       eps * f * (nu - Fr(k * t, 2))]
                A = [[Fr(1)] * len(feats)] + [[ft[i] for ft in feats] for i in range(4)]
                if simplex_feasible(A, rhs):
                    survivors.append((eps, nu, t))
    if verbose:
        print(f"(N,k)=({N},{k}) s={s} f={f} L={L} #features={len(feats)}")
        print("feasible branches (eps, nu, t):", survivors)
    return survivors


if __name__ == "__main__":
    run(int(sys.argv[1]), int(sys.argv[2]))
