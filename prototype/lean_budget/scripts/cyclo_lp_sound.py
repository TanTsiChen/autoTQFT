"""Exploratory exact LP (NOT machine-verified), sound for ALL twist orders.

Constraints (for a pair (N, k) of `budget_core`, kappa = N k, kappa^2 + 4N = f^2 s):

  mu = mu0 + mua >= 0       twist distribution of the weights w_Z = (b_Z - k a_Z/2)^2
  D >= 0                    twist distribution of (dim Y)^2 over Z(K), on N-supported orders
  sum mu = f^2 s / 2,  A_1 = -(k/2) delta,  A_2 = delta (nu - k t / 2)     (classical)
  T(A_j) = 0                for every j in J with sqrt s not in Q(zeta_j)   (NEW: nu_j in Q(zeta_j))
  sum D = N^2, sum D omega = N, sum D omega^2 = N t
  T(h sum D omega^j) = 0    for j in J with sqrt s not in Q(zeta_j)          (t_j in Q(zeta_j))
  mua <= (k^2/2) D classwise (twist sharing, b <= k a), D(1) >= 1, mua(1) >= k^2/2.

Here A_j = sum mu(omega) omega^j, delta = eps f h, h = sqrt s.  Soundness for arbitrary orders:
features of a root of unity only depend on the local p-adic valuations of its order capped at
(max_{j in J} v_p(j)) + 2 (+ conductor of h), and on local Legendre classes; classes are built
prime by prime and multiplied (T is multiplicative across coprime orders).

Usage: python3 cyclo_lp_sound.py N k e2 eodd      (J = divisors of 2^e2 * prod p^eodd)
"""
import sys
from fractions import Fraction as Fr
from itertools import product

sys.path.insert(0, __file__.rsplit('/', 1)[0])
from moment_lp import factor, mobius_phi, simplex_feasible, squarefree_part


def Tm(m):
    mu, ph = mobius_phi(m)
    return Fr(mu, ph)


def leg(a, p):
    a %= p
    if a == 0:
        return 0
    return 1 if pow(a, (p - 1) // 2, p) == 1 else -1


_TM = {}


def T_local(y, P):
    """normalized trace of sum c_e zeta_P^e"""
    from math import gcd
    tot = Fr(0)
    for e, c in y.items():
        m = P // gcd(e % P, P)
        if m not in _TM:
            _TM[m] = Tm(m)
        tot += c * _TM[m]
    return tot


def mul(x, y, P):
    r = {}
    for e1, c1 in x.items():
        for e2, c2 in y.items():
            e = (e1 + e2) % P
            r[e] = r.get(e, 0) + c1 * c2
    return r


def disc_field(s):
    return s if s % 4 == 1 else 4 * s


def sqrt_in_cyclo(s, j):
    d = disc_field(s)
    jj = j if j % 2 == 0 else 2 * j
    return jj % d == 0


def local_classes(p, cap, s):
    """list of (valuation, T(w hp), T(w^2 hp)) with multiplicities ignored"""
    P = p ** cap
    if p == 2:
        h = {0: Fr(1)}
        if s % 2 == 0:
            h = mul(h, {P // 8: Fr(1), (7 * P // 8) % P: Fr(1)}, P)
        r = sum(1 for q in factor(s) if q % 4 == 3)
        for _ in range(r):
            h = mul(h, {(3 * P // 4) % P: Fr(1)}, P)
    elif s % p == 0:
        out = {(0, Fr(0), Fr(0))}
        for a in range(1, p):
            out.add((1, Fr(leg(-a, p) * p, p - 1), Fr(leg(-2 * a, p) * p, p - 1)))
        for v in range(2, cap + 1):
            out.add((v, Fr(0), Fr(0)))
        return sorted(out)
    else:
        return sorted({(v, Tm(p ** v), Tm(p ** max(0, v))) for v in range(cap + 1)})
    out = set()
    for e in range(P):
        from math import gcd
        v = 0
        m = P // gcd(e, P)
        while m % p == 0:
            m //= p
            v += 1
        out.add((v, T_local(mul({e: Fr(1)}, h, P), P), T_local(mul({(2 * e) % P: Fr(1)}, h, P), P)))
    return sorted(out)


def build(N, k, e2, eodd, Jsel=None):
    kappa = N * k
    disc = kappa * kappa + 4 * N
    s, f = squarefree_part(disc)
    primes = sorted(set(factor(N * disc)) | {2})
    J0 = 1
    for p in primes:
        J0 *= p ** (e2 if p == 2 else eodd)
    J = [j for j in range(1, J0 + 1) if J0 % j == 0 and not sqrt_in_cyclo(s, j)]
    if Jsel is not None:
        J = sorted(set([1, 2] + [j for j in Jsel if j in J]))
    caps = {p: (e2 if p == 2 else eodd) + 2 + (3 if p == 2 else 1) for p in primes}
    loc = {p: local_classes(p, caps[p], s) for p in primes}
    Np = set(factor(N))
    cls = []
    for combo in product(*[loc[p] for p in primes]):
        vals = {p: c[0] for p, c in zip(primes, combo)}
        f1 = Fr(1); f2 = Fr(1)
        for c in combo:
            f1 *= c[1]; f2 *= c[2]
        f1 /= s; f2 /= s
        tj = []
        for j in J:
            t = Fr(1)
            for p in primes:
                vj = 0; jj = j
                while jj % p == 0:
                    jj //= p; vj += 1
                t *= Tm(p ** max(0, vals[p] - vj))
            tj.append(t)
        t2 = Fr(1)
        for p in primes:
            t2 *= Tm(p ** max(0, vals[p] - (1 if p == 2 else 0)))
        Nsupp = all(vals[p] == 0 for p in primes if p not in Np)
        cls.append(dict(v=vals, f1=f1, f2=f2, tj=tj, t1=tj[J.index(1)], t2=t2, Nsupp=Nsupp,
                        unit=all(v == 0 for v in vals.values())))
    # merge classes with identical features
    seen = {}
    for c in cls:
        key = (c['f1'], c['f2'], tuple(c['tj']), c['t1'], c['t2'], c['Nsupp'], c['unit'])
        if key not in seen:
            seen[key] = c
    cls = list(seen.values())
    return s, f, primes, J, cls


def Dh_feature(cls_entry, j, primes, s, caps, loc_h_cache):
    raise NotImplementedError


def run(N, k, e2, eodd, verbose=True, want_sol=False, Jsel=None, useD=True):
    s, f, primes, J, cls = build(N, k, e2, eodd, Jsel)
    W0 = Fr(f * f * s, 2)
    n = len(cls)
    dcls = [i for i, c in enumerate(cls) if c['Nsupp']]
    nd = len(dcls)
    nv = 2 * n + 2 * nd + 2
    i1 = [i for i, c in enumerate(cls) if c['unit']]
    surv = []
    for eps in (1, -1):
        for nu in (1, -1):
            for t in range(-N, N + 1):
                if N % 2 == 1 and t != 1:
                    continue
                A, rhs = [], []
                def mu_row(vals):
                    r = [Fr(0)] * nv
                    for i in range(n):
                        r[i] = vals[i]; r[n + i] = vals[i]
                    return r
                def D_row(vals):
                    r = [Fr(0)] * nv
                    for a, i in enumerate(dcls):
                        r[2 * n + a] = vals[i]
                    return r
                A.append(mu_row([Fr(1)] * n)); rhs.append(W0)
                A.append(mu_row([c['f1'] for c in cls])); rhs.append(-Fr(k * eps * f, 2))
                A.append(mu_row([c['f2'] for c in cls])); rhs.append(eps * f * (nu - Fr(k * t, 2)))
                for jj in range(len(J)):
                    A.append(mu_row([c['tj'][jj] for c in cls])); rhs.append(Fr(0))
                A.append(D_row([Fr(1)] * n)); rhs.append(Fr(N * N))
                A.append(D_row([c['t1'] for c in cls])); rhs.append(Fr(N))
                A.append(D_row([c['f1'] for c in cls])); rhs.append(Fr(0))
                A.append(D_row([c['t2'] for c in cls])); rhs.append(Fr(N * t))
                A.append(D_row([c['f2'] for c in cls])); rhs.append(Fr(0))
                for a, i in enumerate(dcls):
                    if not useD: continue
                    r = [Fr(0)] * nv
                    r[n + i] = Fr(1); r[2 * n + nd + a] = Fr(1); r[2 * n + a] = -Fr(k * k, 2)
                    A.append(r); rhs.append(Fr(0))
                for i in range(n):
                    if useD and i not in dcls:
                        r = [Fr(0)] * nv; r[n + i] = Fr(1); A.append(r); rhs.append(Fr(0))
                u = i1[0]; a1 = dcls.index(u)
                r = [Fr(0)] * nv; r[2 * n + a1] = Fr(1); r[nv - 2] = Fr(-1); A.append(r); rhs.append(Fr(1))
                r = [Fr(0)] * nv; r[n + u] = Fr(1); r[nv - 1] = Fr(-1); A.append(r); rhs.append(Fr(k * k, 2))
                if simplex_feasible(A, rhs):
                    surv.append((eps, nu, t))
    if verbose:
        print(f"[sound] (N,k)=({N},{k}) s={s} f={f} primes={primes} #classes={n} #J={len(J)}")
        print("feasible branches (eps, nu, t):", surv, flush=True)
    return surv


if __name__ == "__main__":
    run(*[int(x) for x in sys.argv[1:5]])


def screen(N, k, e2, eodd, Jsel=None, useD=False, exact=False):
    """Float (or exact) screening; t is a continuous variable in [-N, N] (t = 1 for odd N)."""
    import fsimplex
    s, f, primes, J, cls = build(N, k, e2, eodd, Jsel)
    W0 = Fr(f * f * s, 2)
    n = len(cls)
    dcls = [i for i, c in enumerate(cls) if c['Nsupp']] if useD else []
    nd = len(dcls)
    # vars: mu (n) [mu0+mua merged if not useD], mua (n if useD), D (nd), slack (nd), tp, tm, st, su
    nmu = n
    na = n if useD else 0
    off_a = nmu; off_D = nmu + na; off_s = off_D + nd; off_t = off_s + nd
    nv = off_t + 5
    i1 = [i for i, c in enumerate(cls) if c['unit']][0]
    surv = []
    for eps in (1, -1):
        for nu in (1, -1):
            A, rhs = [], []
            def R():
                return [Fr(0)] * nv
            def mu_row(vals):
                r = R()
                for i in range(n):
                    r[i] = vals[i]
                    if useD:
                        r[off_a + i] = vals[i]
                return r
            A.append(mu_row([Fr(1)] * n)); rhs.append(W0)
            A.append(mu_row([c['f1'] for c in cls])); rhs.append(-Fr(k * eps * f, 2))
            r = mu_row([c['f2'] for c in cls])
            # sum mu f2 = eps f nu - eps f k t / 2 ,  t = tp - tm
            r[off_t] = Fr(eps * f * k, 2); r[off_t + 1] = -Fr(eps * f * k, 2)
            A.append(r); rhs.append(Fr(eps * f * nu))
            for jj in range(len(J)):
                A.append(mu_row([c['tj'][jj] for c in cls])); rhs.append(Fr(0))
            # t bounds
            if N % 2 == 1:
                r = R(); r[off_t] = Fr(1); r[off_t + 1] = Fr(-1); A.append(r); rhs.append(Fr(1))
            else:
                r = R(); r[off_t] = Fr(1); r[off_t + 2] = Fr(1); A.append(r); rhs.append(Fr(N))
                r = R(); r[off_t + 1] = Fr(1); r[off_t + 3] = Fr(1); A.append(r); rhs.append(Fr(N))
            # unit mass >= k^2/2 (on mua if useD else mu)
            r = R(); r[(off_a if useD else 0) + i1] = Fr(1); r[off_t + 4] = Fr(-1)
            A.append(r); rhs.append(Fr(k * k, 2))
            if useD:
                def D_row(vals):
                    r = R()
                    for a, i in enumerate(dcls):
                        r[off_D + a] = vals[i]
                    return r
                A.append(D_row([Fr(1)] * n)); rhs.append(Fr(N * N))
                A.append(D_row([c['t1'] for c in cls])); rhs.append(Fr(N))
                A.append(D_row([c['f1'] for c in cls])); rhs.append(Fr(0))
                r = D_row([c['t2'] for c in cls]); r[off_t] = -Fr(N); r[off_t + 1] = Fr(N)
                A.append(r); rhs.append(Fr(0))
                A.append(D_row([c['f2'] for c in cls])); rhs.append(Fr(0))
                for a, i in enumerate(dcls):
                    r = R(); r[off_a + i] = Fr(1); r[off_s + a] = Fr(1); r[off_D + a] = -Fr(k * k, 2)
                    A.append(r); rhs.append(Fr(0))
                for i in range(n):
                    if i not in dcls:
                        r = R(); r[off_a + i] = Fr(1); A.append(r); rhs.append(Fr(0))
            ok = simplex_feasible(A, rhs) if exact else fsimplex.feasible(A, rhs)
            if ok:
                surv.append((eps, nu))
    return surv
