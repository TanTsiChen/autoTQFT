"""Exploratory (NOT machine-verified) exact LP for `budget_core` pairs (N, k) with the
cyclotomic indicator constraint

    nu_j(X) in Q(zeta_j)   for every j >= 1        (*)

(Ng-Schauenburg: (E_X^{(j)})^j = id on Hom(1, X^{(x)j}), so nu_j(X) = Tr E^{(j)} is a sum of
j-th roots of unity), together with t_j in Q(zeta_j) for the integral part.

Write A_j = sum_Z w_Z theta_Z^j (all centre simples, w_Z = (b_Z - k a_Z/2)^2) and
delta = 2 d_X - kappa = eps f sqrt s.  The square moments give A_j = delta (nu_j - k t_j / 2).
If sqrt s is not in Q(zeta_j), (*) forces the rational part T(A_j) to vanish:

    sum_omega mu(omega) T(omega^j) = 0,      mu = twist distribution of the weights w.

T(omega^j) = Moebius(m')/phi(m'), m' = order of omega^j.  These are linear constraints on mu,
added to the classical first/second moment constraints (coordinates T(y), T(y h)/s).

Usage: python3 cyclo_indicator_lp.py N k [exp2] [expodd]
"""
import sys
from fractions import Fraction as Fr
from math import gcd

sys.path.insert(0, __file__.rsplit('/', 1)[0])
from moment_lp import factor, mobius_phi, T_elem, mul, sqrt_elem, simplex_feasible, \
    squarefree_part


def disc_field(s):
    return s if s % 4 == 1 else 4 * s


def sqrt_in_cyclo(s, j):
    d = disc_field(s)
    jj = j if j % 2 == 0 else 2 * j
    return jj % d == 0


def Tm(m):
    mu, ph = mobius_phi(m)
    return Fr(mu, ph)


def classes(N, k, e2=5, eodd=2):
    kappa = N * k
    disc = kappa * kappa + 4 * N
    s, f = squarefree_part(disc)
    primes = sorted(set(factor(N * disc)) | {2})
    L = 1
    for p in primes:
        L *= p ** (e2 if p == 2 else eodd)
    h = sqrt_elem(s, L)
    cls = {}
    for e in range(L):
        m = L // gcd(e, L)
        y = {e: Fr(1)}
        y2 = {(2 * e) % L: Fr(1)}
        key = (m, T_elem(mul(y, h, L), L) / s, T_elem(mul(y2, h, L), L) / s)
        cls[key] = cls.get(key, 0) + 1
    return s, f, L, sorted(cls)


def divisors(n):
    return [d for d in range(1, n + 1) if n % d == 0]


def run(N, k, e2=5, eodd=2, verbose=True):
    kappa = N * k
    s, f, L, cls = classes(N, k, e2, eodd)
    W0 = Fr(f * f * s, 2)  # total mass including 1 and V
    Js = [j for j in divisors(L) if not sqrt_in_cyclo(s, j)]
    surv = []
    for eps in (1, -1):
        for nu in (1, -1):
            for t in range(-N, N + 1):
                if N % 2 == 1 and t != 1:
                    continue
                rows, rhs = [], []
                rows.append([Fr(1)] * len(cls)); rhs.append(W0)
                # j = 1:  A_1 = -(k/2) delta
                rows.append([c[1] for c in cls]); rhs.append(-Fr(k * eps * f, 2))
                # j = 2:  A_2 = delta (nu - k t/2)
                rows.append([c[2] for c in cls]); rhs.append(eps * f * (nu - Fr(k * t, 2)))
                for j in Js:
                    rows.append([Tm(c[0] // gcd(c[0], j)) for c in cls]); rhs.append(Fr(0))
                # mass at theta = 1 at least k^2/2 (the simples 1 and V): slack variable
                n = len(cls)
                A = [r + [Fr(0)] for r in rows]
                A.append([Fr(1) if c[0] == 1 else Fr(0) for c in cls] + [Fr(-1)])
                rhs.append(Fr(k * k, 2))
                if simplex_feasible(A, rhs):
                    surv.append((eps, nu, t))
    if verbose:
        print(f"(N,k)=({N},{k}) s={s} f={f} L={L} #classes={len(cls)} #J={len(Js)}")
        print("feasible branches (eps, nu, t):", surv)
    return surv


if __name__ == "__main__":
    a = [int(x) for x in sys.argv[1:]]
    run(*a)


def run_full(N, k, e2=5, eodd=2, verbose=True, extra_bounds=True):
    """Adds the Z(K) mass D (twist sharing, b <= k a, t_j in Q(zeta_j)) to `run`."""
    kappa = N * k
    s, f, L, cls = classes(N, k, e2, eodd)
    Nprimes = set(factor(N)) | {1}
    def Nsupp(m):
        return all(p in factor(N) for p in factor(m))
    W0 = Fr(f * f * s, 2)
    Js = [j for j in divisors(L) if not sqrt_in_cyclo(s, j)]
    n = len(cls)
    dcls = [i for i, c in enumerate(cls) if Nsupp(c[0])]
    nd = len(dcls)
    # variables: mu0 (n), mua (n), D (nd), slacks for mua <= k^2/2 D (nd) and for unit lower bounds (2)
    nv = 2 * n + 2 * nd + 2
    surv = []
    for eps in (1, -1):
        for nu in (1, -1):
            for t in range(-N, N + 1):
                if N % 2 == 1 and t != 1:
                    continue
                A, rhs = [], []
                def row():
                    return [Fr(0)] * nv
                def mu_row(vals):
                    r = row()
                    for i in range(n):
                        r[i] = vals[i]; r[n + i] = vals[i]
                    return r
                def D_row(vals):
                    r = row()
                    for a, i in enumerate(dcls):
                        r[2 * n + a] = vals[i]
                    return r
                A.append(mu_row([Fr(1)] * n)); rhs.append(W0)
                A.append(mu_row([c[1] for c in cls])); rhs.append(-Fr(k * eps * f, 2))
                A.append(mu_row([c[2] for c in cls])); rhs.append(eps * f * (nu - Fr(k * t, 2)))
                for j in Js:
                    A.append(mu_row([Tm(c[0] // gcd(c[0], j)) for c in cls])); rhs.append(Fr(0))
                # Z(K)
                A.append(D_row([Fr(1)] * n)); rhs.append(Fr(N * N))
                A.append(D_row([Tm(c[0]) for c in cls])); rhs.append(Fr(N))
                A.append(D_row([c[1] for c in cls])); rhs.append(Fr(0))
                A.append(D_row([Tm(c[0] // gcd(c[0], 2)) for c in cls])); rhs.append(Fr(N * t))
                A.append(D_row([c[2] for c in cls])); rhs.append(Fr(0))
                # mua_i + slack = k^2/2 D_i ; mua_i = 0 where no D
                for a, i in enumerate(dcls):
                    r = row(); r[n + i] = Fr(1); r[2 * n + nd + a] = Fr(1); r[2 * n + a] = -Fr(k * k, 2)
                    A.append(r); rhs.append(Fr(0))
                for i in range(n):
                    if i not in dcls:
                        r = row(); r[n + i] = Fr(1); A.append(r); rhs.append(Fr(0))
                # unit class: D >= 1, mua >= k^2/2
                i1 = [i for i, c in enumerate(cls) if c[0] == 1][0]
                a1 = dcls.index(i1)
                r = row(); r[2 * n + a1] = Fr(1); r[nv - 2] = Fr(-1); A.append(r); rhs.append(Fr(1))
                r = row(); r[n + i1] = Fr(1); r[nv - 1] = Fr(-1); A.append(r); rhs.append(Fr(k * k, 2))
                if simplex_feasible(A, rhs):
                    surv.append((eps, nu, t))
    if verbose:
        print(f"[full] (N,k)=({N},{k}) s={s} f={f} L={L} #classes={n} #J={len(Js)}")
        print("feasible branches (eps, nu, t):", surv)
    return surv
