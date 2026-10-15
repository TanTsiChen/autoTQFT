#!/usr/bin/env python3
"""Exact integral programme for `budget_core`, pair by pair (exploratory, NOT machine-checked).

For a pair (N, k), kappa = N k, kappa^2 + 4N = f^2 s, a candidate centre Z(K) (list of
(dim Y, twist exponent r_Y) with theta_Y = exp(2 pi i r_Y)) and a twist modulus n (all twists of
Z(C) are taken in mu_n), the unknown is the integer square mass

    m(w) = sum_{theta_Z = w} b_Z^2          (w in mu_n),

which by the Ng-Schauenburg formula at i = X and `a_moments` satisfies, for every j,

    M_j := sum_w m(w) w^j = delta nu_j(X) + k x' t_j,                       (*)

with x = dim X, x' = kappa - x, delta = x - x', t_j = (1/N) sum_Y dim(Y)^2 theta_Y^j and nu_j(X) an
algebraic integer of Q(zeta_gcd(j,n)) (sum of j-th roots of unity, `fsInd_eq_sum_roots`), nu_1 = 0,
nu_2 = +-1, |sigma nu_j| <= alpha_j = dim Hom(1, X^j).  Conversely, given admissible nu_g at the
divisors g of n, (*) and Galois equivariance determine m by inverse DFT.

Per twist w, the simples with a_Z > 0 must satisfy (Fourier transform of `a_moments`)
    sum a^2 = 2 mK(w),  sum a b = k mK(w)   (mK(w) = sum_{theta_Y = w} dim(Y)^2),
with every (a, b) allowed by `vRow_norm_dvd` (a^2 + kappa a b - N b^2 | (4 + k^2 N) a^2),
`bZ_le_k_mul_aZ` (b <= k a) and dimension integrality (D^2 / dim(Z)^2 algebraic integer),
and at w = 1 the unit (1, 0) and V = (1, k).  The rest of m(w) is carried by pure-X simples
(b = 1 always allowed).  So the programme is feasible at w iff m(w) >= L(w) := minimal sum b^2.
"""
DLN = False  # impose the Dong-Lin-Ng symmetry m(w) = m(w^(u^2)) (exploratory)
import sys
from fractions import Fraction as Fr
from math import gcd, isqrt
from itertools import product
from collections import Counter
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from cyclo import Field, sqrt_sqfree, totient


def sqfree_decomp(v):
    f, s = 1, v
    p = 2
    while p * p <= s:
        while s % (p * p) == 0:
            s //= p * p
            f *= p
        p += 1
    return f, s


def divisors(n):
    return [d for d in range(1, n + 1) if n % d == 0]


def lcm(a, b):
    return a * b // gcd(a, b)


# ---------------- quadratic field Q(x), x^2 = N + kappa x ----------------
def quad_integral(N, kap, p, q):
    """p + q x integral?"""
    tr = 2 * p + q * kap
    nm = p * p + kap * p * q - N * q * q
    return Fr(tr).denominator == 1 and Fr(nm).denominator == 1


def eno_ok(N, k, a, b):
    """D^2/(a + b x)^2 algebraic integer, D = 2N + kappa x."""
    kap = N * k
    nm = a * a + kap * a * b - N * b * b
    if nm == 0:
        return False
    # y = D (a + b kappa - b x) / nm ; D = 2N + kap x
    # (2N + kap x)(c - b x) with c = a + b kap:  = 2Nc + (kap c - 2N b) x - kap b x^2
    c = a + b * kap
    p = 2 * N * c - kap * b * N
    q = kap * c - 2 * N * b - kap * b * kap
    return quad_integral(N, kap, Fr(p, nm), Fr(q, nm))


def vrow_ok(N, k, a, b):
    nm = a * a + N * k * a * b - N * b * b
    if nm == 0:
        return False
    return ((4 + k * k * N) * a * a) % abs(nm) == 0


def allowed_pairs(N, k, amax):
    out = []
    for a in range(1, amax + 1):
        for b in range(0, k * a + 1):
            if vrow_ok(N, k, a, b) and eno_ok(N, k, a, b):
                out.append((a, b))
    return out


def min_b2_ansatz(N, k, dims, unit):
    """Pairing ansatz: over each Z(K) simple Y (dimension dY) at this twist, exactly two simples
    (dY, b) and (dY, k dY - b), both allowed; the unit Y = 1 gives (1, 0), (1, k).
    `dims` = list of dY at this twist (the unit counted once if `unit`)."""
    tot = 0
    first = unit
    for dY in dims:
        if first and dY == 1:
            tot += k * k
            first = False
            continue
        best = None
        for b in range(0, k * dY + 1):
            if vrow_ok(N, k, dY, b) and eno_ok(N, k, dY, b) and \
               vrow_ok(N, k, dY, k * dY - b) and eno_ok(N, k, dY, k * dY - b):
                v = b * b + (k * dY - b) ** 2
                best = v if best is None else min(best, v)
        if best is None:
            return None
        tot += best
    return tot


def min_b2(N, k, mk, unit, pairs_cache={}):
    """minimal sum b^2 over multisets of allowed (a,b), a>0, with sum a^2 = 2 mk,
    sum a b = k mk (including the unit (1,0) and V (1,k) if `unit`).  None if impossible."""
    if mk == 0:
        return 0
    key = (N, k, mk, unit)
    if key in pairs_cache:
        return pairs_cache[key]
    A2, AB = 2 * mk, k * mk
    base2, baseab, baseb2 = 0, 0, 0
    if unit:
        base2, baseab, baseb2 = 2, k, k * k
    A2 -= base2
    AB -= baseab
    amax = isqrt(A2) if A2 > 0 else 0
    items = allowed_pairs(N, k, max(amax, 1))
    INF = 10 ** 18
    # dp over (sum a^2, sum ab)
    dp = {(0, 0): 0}
    frontier = {(0, 0): 0}
    best = INF
    # BFS-ish relaxation (unbounded knapsack on 2D)
    table = [[INF] * (AB + 1) for _ in range(A2 + 1)]
    table[0][0] = 0
    for s2 in range(A2 + 1):
        row = table[s2]
        for sab in range(AB + 1):
            v = row[sab]
            if v == INF:
                continue
            for (a, b) in items:
                n2, nab = s2 + a * a, sab + a * b
                if n2 <= A2 and nab <= AB:
                    w = v + b * b
                    if w < table[n2][nab]:
                        table[n2][nab] = w
    r = table[A2][AB] if A2 >= 0 and AB >= 0 else INF
    res = None if r == INF else r + baseb2
    pairs_cache[key] = res
    return res


def alpha_list(N, kap, J):
    """alpha_j = dim Hom(1, X^j), j = 0..J"""
    al, be = [1], [0]  # X^0 = 1 :  alpha_0 = 1 (unit), beta_0 = 0
    a1, b1 = 0, 1
    out = [1, 0]
    a, b = 0, 1
    for j in range(2, J + 1):
        a, b = b, N * a + kap * b
        out.append(a)
    return out


class Programme:
    def __init__(self, N, k, ZK, n, eps, nu2):
        self.N, self.k = N, k
        self.kap = kap = N * k
        f, s = sqfree_decomp(kap * kap + 4 * N)
        self.f, self.s = f, s
        self.n = n
        F = self.F = Field(n)
        rs = sqrt_sqfree(F, s)
        self.x = (F.const(kap) + rs * (eps * f)) * Fr(1, 2)
        self.xp = F.const(kap) - self.x
        self.delta = self.x - self.xp
        self.eps, self.nu2 = eps, nu2
        assert self.x * self.x == F.const(N) + self.x * kap
        # Z(K) data
        self.ZK = ZK
        self.mK = Counter()
        for (dY, r) in ZK:
            e = r * n
            assert e.denominator == 1, (r, n)
            self.mK[int(e) % n] += dY * dY
        assert sum(self.mK.values()) == N * N
        self.t = [F.from_pairs([(e * j, Fr(c, N)) for e, c in self.mK.items()]) for j in range(n)]
        self.dinv = self.delta.inverse()

    def unit_lift(self, u, mod):
        n = self.n
        v = u % mod if mod > 1 else 1
        while gcd(v, n) != 1:
            v += mod
        return v

    def nu_from_M(self, j, M):
        return (M - self.xp * (self.k) * self.t[j % self.n]) * self.dinv

    def M_from_nu(self, j, nu):
        return self.delta * nu + self.xp * self.k * self.t[j % self.n]

    def subfield_basis(self, g):
        """Q-basis of Q(zeta_g) inside F: zeta_g^i, i < phi(g)."""
        n = self.n
        return [self.F.root((n // g) * i) for i in range(totient(g))]

    def fixed_by(self, el, mod):
        """el fixed by all sigma_u, u = 1 mod `mod`, u unit mod n"""
        n = self.n
        for u in range(1, n):
            if gcd(u, n) == 1 and (u - 1) % mod == 0:
                if not (el.galois(u) == el):
                    return False
        return True

    def candidates(self, g, bound):
        """All nu_g in Z[zeta_g] with M_g in Q(zeta_{n/g}) and conjugates bounded by `bound`."""
        n, F = self.n, self.F
        basis = self.subfield_basis(g)
        dim = len(basis)
        # linear conditions: for u = 1 mod n/g: sigma_u(M_g) = M_g
        gens = [u for u in range(1, n) if gcd(u, n) == 1 and (u - 1) % (n // g) == 0 and u != 1]
        # M_g = delta * sum c_i b_i + k xp t_g ; condition affine in c
        rows, rhs = [], []
        const = self.xp * self.k * self.t[g % n]
        cols = [self.delta * b for b in basis]
        for u in gens:
            lhs_cols = [c.galois(u) - c for c in cols]
            r0 = const - const.galois(u)
            for coord in range(F.deg):
                rows.append([lc.v[coord] for lc in lhs_cols])
                rhs.append(r0.v[coord])
        sol = solve_affine(rows, rhs, dim)
        if sol is None:
            return []
        part, kern, free = sol
        out = []
        B = int(bound) + 1
        ranges = [range(-B, B + 1)] * len(free)
        for fv in product(*ranges):
            c = list(part)
            for lam, kv in zip(fv, kern):
                c = [ci + lam * ki for ci, ki in zip(c, kv)]
            if not all(Fr(ci).denominator == 1 for ci in c):
                continue
            nu = F.zero()
            for ci, b in zip(c, basis):
                nu = nu + b * ci
            if not nu.is_integral():
                continue
            if nu.conj_abs_max() > bound + 1e-9:
                continue
            out.append(nu)
        return out

    def contribution(self, g, M):
        """vector over e of (1/n) sum_{gcd(j,n)=g} zeta^{-e j} M_j"""
        n, F = self.n, self.F
        mod = n // g
        us = [u for u in range(mod) if gcd(u, mod) == 1] if mod > 1 else [0]
        Ms = []
        for u in us:
            j = g * u % n
            ul = self.unit_lift(u, mod)
            Ms.append((j, M.galois(ul)))
        out = []
        for e in range(n):
            tot = F.zero()
            for j, Mj in Ms:
                tot = tot + Mj * F.root(-e * j)
            out.append(tot.rat() / n)
        return out


def solve_affine(rows, rhs, dim):
    """Solve rows * c = rhs over Q. Returns (particular, kernel basis vectors, free indices)."""
    A = [list(map(Fr, r)) + [Fr(b)] for r, b in zip(rows, rhs)]
    piv = []
    r = 0
    for col in range(dim):
        p = None
        for i in range(r, len(A)):
            if A[i][col] != 0:
                p = i
                break
        if p is None:
            continue
        A[r], A[p] = A[p], A[r]
        pv = A[r][col]
        A[r] = [v / pv for v in A[r]]
        for i in range(len(A)):
            if i != r and A[i][col] != 0:
                fct = A[i][col]
                A[i] = [vi - fct * vr for vi, vr in zip(A[i], A[r])]
        piv.append(col)
        r += 1
    for i in range(r, len(A)):
        if A[i][dim] != 0:
            return None
    free = [c for c in range(dim) if c not in piv]
    part = [Fr(0)] * dim
    for i, col in enumerate(piv):
        part[col] = A[i][dim]
    kern = []
    for fcol in free:
        v = [Fr(0)] * dim
        v[fcol] = Fr(1)
        for i, col in enumerate(piv):
            v[col] = -A[i][fcol]
        kern.append(v)
    return part, kern, free


def run(N, k, ZK, n, eps, nu2, verbose=True, max_combos=10 ** 6):
    P = Programme(N, k, ZK, n, eps, nu2)
    F = P.F
    kap = P.kap
    divs = divisors(n)
    # fixed classes
    fixed = {}
    fixed[n] = P.M_from_nu(0, P.x)          # residue 0: nu_0 = x
    if 1 != n:
        fixed[1] = P.M_from_nu(1, F.zero())   # nu_1 = 0
    tot = (fixed[n]).rat()
    assert tot == 2 * N + kap * kap
    if n % 2 == 0 and 2 != n:
        fixed[2] = P.M_from_nu(2, F.const(nu2))
    bound = Fr(2 * N + kap * kap) / abs(complex(P.delta.embed()).real) + Fr(k * N, 2)
    bound = float(bound)
    cand = {}
    for g in divs:
        if g in fixed:
            M = fixed[g]
            # M must lie in Q(zeta_{n/g})
            if not P.fixed_by(M, n // g):
                return ("infeasible", f"fixed class g={g} not in Q(zeta_{n // g})")
            cand[g] = [M]
        else:
            nus = P.candidates(g, bound)
            cand[g] = [P.M_from_nu(g, nu) for nu in nus]
            if not cand[g]:
                return ("infeasible", f"no admissible nu_{g}")
    sizes = {g: len(c) for g, c in cand.items()}
    # contributions
    contrib = {g: [P.contribution(g, M) for M in cand[g]] for g in divs}
    # lower bounds per twist
    L = []
    for e in range(n):
        lb = min_b2(N, k, P.mK.get(e, 0), e == 0)
        if lb is None:
            return ("infeasible", f"no (a,b) structure at twist e={e}, mK={P.mK.get(e, 0)}")
        L.append(lb)
    # search
    order = sorted(divs, key=lambda g: sizes[g])
    ncomb = 1
    for g in divs:
        ncomb *= sizes[g]
    if verbose:
        print(f"  sizes {sizes}, combos {ncomb}")
    if ncomb > max_combos:
        return ("too-big", sizes)
    sols = []
    for choice in product(*[range(sizes[g]) for g in order]):
        m = [Fr(0)] * n
        for g, i in zip(order, choice):
            cv = contrib[g][i]
            m = [a + b for a, b in zip(m, cv)]
        if all(v.denominator == 1 and v >= L[e] for e, v in enumerate(m)):
            sols.append((dict(zip(order, choice)), m))
    if not sols:
        return ("infeasible", "no integral m(w) >= L(w)")
    # verify nu_r for every residue
    al = alpha_list(N, kap, n + 1)
    good = []
    for ch, m in sols:
        ok, why = verify(P, m, al)
        if ok:
            good.append((ch, m))
    if not good:
        return ("infeasible", "all candidates fail residue checks")
    return ("feasible", good, L, P)


def verify(P, m, al):
    F, n = P.F, P.n
    for r in range(n):
        Mr = F.from_pairs([(e * r, v) for e, v in enumerate(m) if v])
        nu = P.nu_from_M(r, Mr)
        if r == 0:
            if not (nu == P.x):
                return False, "nu_0"
            continue
        g = gcd(r, n)
        if not nu.is_integral():
            return False, f"nu_{r} not integral"
        if not P.fixed_by(nu, g):
            return False, f"nu_{r} not in Q(zeta_{g})"
        if r == 1 and not (nu == F.zero()):
            return False, "nu_1"
        if r == 2 and not (nu == F.const(1) or nu == F.const(-1)):
            return False, "nu_2"
        if al[r] < 10**15 and nu.conj_abs_max() > al[r] + 1e-6:
            return False, f"nu_{r} exceeds alpha_{r}"
    ok, why = prime_power_congruences(P, m)
    if not ok:
        return False, why
    return True, ""


def nu_at(P, m, r):
    F, n = P.F, P.n
    r %= n
    if r == 0:
        return P.x
    Mr = F.from_pairs([(e * r, v) for e, v in enumerate(m) if v])
    return P.nu_from_M(r, Mr)


def prime_power_congruences(P, m, bound_mult=4):
    """nu_j = sum of alpha_j j-th roots of unity  ==>  nu_j = alpha_j mod (1 - zeta_{p^a})
    for j = p^a.  Checked for all prime powers j <= bound_mult * n."""
    F, n = P.F, P.n
    J = bound_mult * n
    al = alpha_list(P.N, P.kap, J + 1)
    for j in range(2, J + 1):
        p = min(d for d in range(2, j + 1) if j % d == 0)
        t = j
        while t % p == 0:
            t //= p
        if t != 1:
            continue
        nu = nu_at(P, m, j)
        q = 1
        while n % (q * p) == 0 and q * p <= j:
            q *= p
        diff = nu - al[j]
        if q == 1:
            if not diff.is_rational() or diff.rat().denominator != 1 or diff.rat() % p != 0:
                return False, f"congruence at j={j}"
        else:
            u = F.const(1) - F.root(n // q)
            if not (diff * u.inverse()).is_integral():
                return False, f"congruence at j={j}"
    return True, ""


if __name__ == "__main__":
    pass


# ---------------------------------------------------------------------------------------
# Lattice search with interval pruning (replaces the brute-force product in `run`).
# ---------------------------------------------------------------------------------------
def param_space(P, g, bound):
    """Affine parametrisation nu_g = nu0 + sum lam_i kv_i (rational), free coords in [-B, B]."""
    n, F = P.n, P.F
    basis = P.subfield_basis(g)
    dim = len(basis)
    gens = [u for u in range(1, n) if gcd(u, n) == 1 and (u - 1) % (n // g) == 0 and u != 1]
    if DLN:
        gens = sorted(set(gens) | {u * u % n for u in range(1, n) if gcd(u, n) == 1} - {1})
    rows, rhs = [], []
    const = P.xp * P.k * P.t[g % n]
    cols = [P.delta * b for b in basis]
    for u in gens:
        lhs_cols = [c.galois(u) - c for c in cols]
        r0 = const - const.galois(u)
        for coord in range(F.deg):
            rows.append([lc.v[coord] for lc in lhs_cols])
            rhs.append(r0.v[coord])
    sol = solve_affine(rows, rhs, dim)
    if sol is None:
        return None
    part, kern, free = sol

    def tonu(c):
        nu = F.zero()
        for ci, b in zip(c, basis):
            nu = nu + b * ci
        return nu
    nu0 = tonu(part)
    kvs = [tonu(kv) for kv in kern]
    B = int(bound) + 1
    return nu0, kvs, B


def search(N, k, ZK, n, eps, nu2, max_leaves=10 ** 7, want=3, verbose=False):
    P = Programme(N, k, ZK, n, eps, nu2)
    F = P.F
    kap = P.kap
    divs = divisors(n)
    bound = float(Fr(2 * N + kap * kap)) / abs(P.delta.embed().real) + k * N / 2
    base = [Fr(0)] * n
    variables = []   # (g, contribution vector of kernel element, kernel El)
    fixedM = {n: P.M_from_nu(0, P.x)}
    if n != 1:
        fixedM[1] = P.M_from_nu(1, F.zero())
    if n % 2 == 0 and n != 2:
        fixedM[2] = P.M_from_nu(2, F.const(nu2))
    for g in divs:
        if g in fixedM:
            M = fixedM[g]
            if not P.fixed_by(M, n // g):
                return ("infeasible", f"class {g}: forced moment not in Q(zeta_{n // g})")
            if DLN and not all(M.galois(u * u % n) == M for u in range(1, n) if gcd(u, n) == 1):
                return ("infeasible", f"class {g}: forced moment not fixed by squares (DLN)")
            cv = P.contribution(g, M)
            base = [a + b for a, b in zip(base, cv)]
            continue
        ps = param_space(P, g, bound)
        if ps is None:
            return ("infeasible", f"class {g}: no rational nu_{g}")
        nu0, kvs, B = ps
        cv = P.contribution(g, P.M_from_nu(g, nu0))
        base = [a + b for a, b in zip(base, cv)]
        for kv in kvs:
            ck = P.contribution(g, P.delta * kv)   # linear part
            variables.append((g, ck, B, kv))
    L = []
    for e in range(n):
        lb = min_b2(N, k, P.mK.get(e, 0), e == 0)
        if lb is None:
            return ("infeasible", f"no (a,b) structure at twist e={e}")
        L.append(lb)
    nv = len(variables)
    # suffix bounds: for remaining vars, min and max possible contribution per e
    suf_min = [[Fr(0)] * n for _ in range(nv + 1)]
    for i in range(nv - 1, -1, -1):
        g, ck, B, kv = variables[i]
        suf_min[i] = [suf_min[i + 1][e] + min(ck[e] * B, -ck[e] * B) for e in range(n)]
    al = alpha_list(N, kap, n + 1)
    sols = []
    leaves = [0]

    def dfs(i, cur, lam):
        if len(sols) >= want or leaves[0] > max_leaves:
            return
        # prune: cur + suf_min[i] must be able to reach >= L ... need max, so use upper bound
        for e in range(n):
            # max achievable = cur + (-suf_min) since symmetric box
            if cur[e] - suf_min[i][e] < L[e]:
                return
        if i == nv:
            leaves[0] += 1
            if all(v.denominator == 1 and v >= L[e] for e, v in enumerate(cur)):
                ok, why = verify(P, cur, al)
                if ok:
                    sols.append((list(lam), list(cur)))
            return
        g, ck, B, kv = variables[i]
        for l in range(-B, B + 1):
            nxt = [a + l * b for a, b in zip(cur, ck)]
            lam.append(l)
            dfs(i + 1, nxt, lam)
            lam.pop()
    dfs(0, base, [])
    if verbose:
        print(f"  vars {[(v[0], v[2]) for v in variables]}, leaves {leaves[0]}")
    if sols:
        return ("feasible", sols, L, P)
    if leaves[0] > max_leaves:
        return ("unknown", "search budget exceeded")
    return ("infeasible", "no admissible integral configuration")


CSEARCH_EXE = "bnb"


def csearch(N, k, ZK, n, eps, nu2, maxsol=200000, want=3, verbose=False, timeout=3000,
            ansatz=False, maxnodes=200000000):
    """As `search`, with the integer enumeration done by csearch/dfs (C)."""
    import subprocess, os
    P = Programme(N, k, ZK, n, eps, nu2)
    F = P.F
    kap = P.kap
    divs = divisors(n)
    bound = float(Fr(2 * N + kap * kap)) / abs(P.delta.embed().real) + k * N / 2
    base = [Fr(0)] * n
    variables = []
    fixedM = {n: P.M_from_nu(0, P.x)}
    if n != 1:
        fixedM[1] = P.M_from_nu(1, F.zero())
    if n % 2 == 0 and n != 2:
        fixedM[2] = P.M_from_nu(2, F.const(nu2))
    for g in divs:
        if g in fixedM:
            M = fixedM[g]
            if not P.fixed_by(M, n // g):
                return ("infeasible", f"class {g}: forced moment not in Q(zeta_{n // g})")
            if DLN and not all(M.galois(u * u % n) == M for u in range(1, n) if gcd(u, n) == 1):
                return ("infeasible", f"class {g}: forced moment not fixed by squares (DLN)")
            cv = P.contribution(g, M)
            base = [a + b for a, b in zip(base, cv)]
            continue
        ps = param_space(P, g, bound)
        if ps is None:
            return ("infeasible", f"class {g}: no rational nu_{g}")
        nu0, kvs, B = ps
        if len(kvs) == 1:
            kv = kvs[0]
            lim = min((bound + abs(nu0.embed(u))) / abs(kv.embed(u))
                      for u in F.units() if abs(kv.embed(u)) > 1e-12)
            B = int(lim + 1e-9)
        cv = P.contribution(g, P.M_from_nu(g, nu0))
        base = [a + b for a, b in zip(base, cv)]
        for kv in kvs:
            ck = P.contribution(g, P.delta * kv)
            variables.append((g, ck, B, kv, nu0))
    L = []
    for e in range(n):
        if ansatz:
            dims = [dY for (dY, r) in ZK if int(r * n) % n == e]
            lb = min_b2_ansatz(N, k, dims, e == 0)
        else:
            lb = min_b2(N, k, P.mK.get(e, 0), e == 0)
        if lb is None:
            return ("infeasible", f"no (a,b) structure at twist e={e}")
        L.append(lb)
    den = 1
    for v in base + [x for var in variables for x in var[1]]:
        den = lcm(den, v.denominator)
    lines = [f"{n} {len(variables)} {den} {maxsol}",
             " ".join(str(int(v * den)) for v in base),
             " ".join(str(v) for v in L)]
    for var in variables:
        lines.append(str(var[2]) + " " + " ".join(str(int(v * den)) for v in var[1]) + " -1")
    exe = os.path.join(os.path.dirname(os.path.abspath(__file__)), "csearch", CSEARCH_EXE)
    out = subprocess.run([exe, str(maxnodes)], input="\n".join(lines) + "\n",
                         capture_output=True, text=True, timeout=timeout)
    capped = "CAPPED" in out.stderr
    raw = [list(map(int, l.split())) for l in out.stdout.strip().split("\n") if l.strip()]
    if verbose:
        print(f"  vars {[(v[0], v[2]) for v in variables]} den {den} raw {len(raw)}", flush=True)
    al = alpha_list(N, kap, n + 1)
    sols = []
    reasons = Counter()
    for lam in raw:
        m = list(base)
        for l, var in zip(lam, variables):
            m = [a + l * b for a, b in zip(m, var[1])]
        ok, why = verify(P, m, al)
        if ok:
            sols.append((lam, m))
            if len(sols) >= want:
                break
        else:
            reasons[why.split(' ')[0] + ' ' + why.split(' ')[-1] if why else why] += 1
    if sols:
        return ("feasible", sols, L, P)
    if len(raw) >= maxsol or capped:
        return ("unknown", f"search capped; raw {len(raw)}; reasons {dict(reasons)}")
    return ("infeasible", f"raw {len(raw)} all rejected: {dict(reasons)}")


def lp_relaxation(N, k, ZK, n, eps, nu2, ansatz=False, box=True):
    """Rational relaxation (nu parameters real, m real): is it feasible?  Exact simplex."""
    from lp_solve import simplex_solve
    P = Programme(N, k, ZK, n, eps, nu2)
    F = P.F
    kap = P.kap
    bound = float(Fr(2 * N + kap * kap)) / abs(P.delta.embed().real) + k * N / 2
    base = [Fr(0)] * n
    variables = []
    fixedM = {n: P.M_from_nu(0, P.x)}
    if n != 1:
        fixedM[1] = P.M_from_nu(1, F.zero())
    if n % 2 == 0 and n != 2:
        fixedM[2] = P.M_from_nu(2, F.const(nu2))
    for g in divisors(n):
        if g in fixedM:
            M = fixedM[g]
            if not P.fixed_by(M, n // g):
                return False
            base = [a + b for a, b in zip(base, P.contribution(g, M))]
            continue
        ps = param_space(P, g, bound)
        if ps is None:
            return False
        nu0, kvs, B = ps
        base = [a + b for a, b in zip(base, P.contribution(g, P.M_from_nu(g, nu0)))]
        for kv in kvs:
            variables.append((P.contribution(g, P.delta * kv), B))
    L = []
    for e in range(n):
        if ansatz:
            dims = [dY for (dY, r) in ZK if int(r * n) % n == e]
            lb = min_b2_ansatz(N, k, dims, e == 0)
        else:
            lb = min_b2(N, k, P.mK.get(e, 0), e == 0)
        if lb is None:
            return False
        L.append(lb)
    nv = len(variables)
    # unknowns: p_i, q_i (lam = p - q), s_e
    A, b = [], []
    for e in range(n):
        row = [variables[i][0][e] for i in range(nv)] + [-variables[i][0][e] for i in range(nv)]
        row += [Fr(-1) if t == e else Fr(0) for t in range(n)]
        A.append(row)
        b.append(Fr(L[e]) - base[e])
    return simplex_solve(A, b)


def min_b2_items(N, k, mk, unit):
    """As min_b2, returning an optimal multiset of (a, b) (including unit and V if `unit`)."""
    if mk == 0:
        return []
    A2, AB = 2 * mk, k * mk
    base = []
    if unit:
        base = [(1, 0), (1, k)]
        A2 -= 2
        AB -= k
    amax = isqrt(A2) if A2 > 0 else 1
    items = allowed_pairs(N, k, max(amax, 1))
    INF = 10 ** 18
    table = [[INF] * (AB + 1) for _ in range(A2 + 1)]
    back = [[None] * (AB + 1) for _ in range(A2 + 1)]
    table[0][0] = 0
    for s2 in range(A2 + 1):
        for sab in range(AB + 1):
            v = table[s2][sab]
            if v == INF:
                continue
            for it in items:
                a, b = it
                n2, nab = s2 + a * a, sab + a * b
                if n2 <= A2 and nab <= AB and v + b * b < table[n2][nab]:
                    table[n2][nab] = v + b * b
                    back[n2][nab] = (s2, sab, it)
    if table[A2][AB] == INF:
        return None
    out = list(base)
    s2, sab = A2, AB
    while (s2, sab) != (0, 0):
        p2, pab, it = back[s2][sab]
        out.append(it)
        s2, sab = p2, pab
    return out


def explicit_config(P, m, ansatz=False):
    """Explicit list of simples (a, b, e) from the square masses m (pure-X part: b = 1)."""
    N, k, n = P.N, P.k, P.n
    simples = []
    for e in range(n):
        if ansatz:
            dims = [dY for (dY, r) in P.ZK if int(r * n) % n == e]
            items = []
            first = (e == 0)
            for dY in dims:
                if first and dY == 1:
                    items += [(1, 0), (1, k)]
                    first = False
                    continue
                best = None
                for b in range(0, k * dY + 1):
                    if vrow_ok(N, k, dY, b) and eno_ok(N, k, dY, b) and \
                       vrow_ok(N, k, dY, k * dY - b) and eno_ok(N, k, dY, k * dY - b):
                        v = b * b + (k * dY - b) ** 2
                        if best is None or v < best[0]:
                            best = (v, b)
                items += [(dY, best[1]), (dY, k * dY - best[1])]
        else:
            items = min_b2_items(N, k, P.mK.get(e, 0), e == 0) or []
        used = sum(b * b for a, b in items)
        rest = int(m[e]) - used
        assert rest >= 0
        for (a, b) in items:
            simples.append((a, b, e))
        for _ in range(rest):
            simples.append((0, 1, e))
    return simples


def check_explicit(P, simples, mmax=8):
    """Independent re-check of an explicit configuration: counting identities, a-moments,
    indicator integrality for every residue, V-row / ENO, and V-power Verlinde numbers."""
    from verlinde_v import verlinde_V, Qx
    N, k, n, F = P.N, P.k, P.n, P.F
    kap = N * k
    rep = {}
    rep['sum_a2'] = sum(a * a for a, b, e in simples) == 2 * N * N
    rep['sum_ab'] = sum(a * b for a, b, e in simples) == kap * N
    rep['sum_b2'] = sum(b * b for a, b, e in simples) == 2 * N + kap * kap
    # a-moments per twist
    from collections import defaultdict
    A2, AB = defaultdict(int), defaultdict(int)
    for a, b, e in simples:
        A2[e] += a * a
        AB[e] += a * b
    rep['a_class'] = all(A2[e] == 2 * P.mK.get(e, 0) and AB[e] == k * P.mK.get(e, 0)
                         for e in range(n))
    rep['vrow_eno_ble'] = all(a == 0 or (vrow_ok(N, k, a, b) and eno_ok(N, k, a, b) and b <= k * a)
                              for a, b, e in simples)
    # indicators directly from NS at i = X:  D nu_j = sum theta^j (a + b x) b
    Dg = P.x * P.x + N
    ok = True
    for j in range(n):
        tot = F.zero()
        for a, b, e in simples:
            if b:
                tot = tot + F.root(e * j) * ((P.x * b + a) * b)
        nu = tot * Dg.inverse()
        if j == 0:
            ok &= (nu == P.x)
            continue
        ok &= nu.is_integral() and P.fixed_by(nu, gcd(j, n))
        if j == 1:
            ok &= (nu == F.zero())
        if j == 2:
            ok &= (nu == F.const(1) or nu == F.const(-1))
    rep['indicators'] = ok
    cnt = Counter((a, b) for a, b, e in simples)
    lst = [(a, b, c) for (a, b), c in cnt.items()]
    res = {}
    for sgn in [1, -1]:
        hs, okv, eig = verlinde_V(N, k, lst, mmax, sgn)
        res[sgn] = (okv, eig, [str(h.p) if h.q == 0 else f"{h.p}+{h.q}x" for h in hs[:6]])
    rep['verlinde_V'] = res
    rep['rank'] = len(simples)
    return rep


def multisets_at(N, k, mk, unit, cap, limit=2000):
    """All multisets of allowed (a,b), a>0, with sum a^2 = 2 mk, sum ab = k mk, sum b^2 <= cap
    (unit and V included if `unit`).  Returned as sorted tuples."""
    if mk == 0:
        return [()]
    A2, AB = 2 * mk, k * mk
    base = []
    if unit:
        base = [(1, 0), (1, k)]
        A2 -= 2
        AB -= k
        cap -= k * k
    amax = isqrt(A2) if A2 > 0 else 1
    items = allowed_pairs(N, k, max(amax, 1))
    out = []

    def rec(i, s2, sab, sb2, cur):
        if len(out) >= limit:
            return
        if s2 == A2 and sab == AB:
            out.append(tuple(sorted(base + cur)))
            return
        if i == len(items):
            return
        a, b = items[i]
        # use item i zero or more times
        rec(i + 1, s2, sab, sb2, cur)
        c = 1
        while s2 + c * a * a <= A2 and sab + c * a * b <= AB and sb2 + c * b * b <= cap:
            rec(i + 1, s2 + c * a * a, sab + c * a * b, sb2 + c * b * b, cur + [(a, b)] * c)
            c += 1
    rec(0, 0, 0, 0, [])
    return out


def structure_search(P, m, mmax=8, max_states=200000):
    """Choose a>0 structures per twist so that the global (a,b)-multiset is invariant under
    (a,b) -> (a, ka-b) (`exists_galois_ab_perm`) and the V-row Verlinde numbers
    dim Hom(1, V^j), j <= mmax, are nonnegative integers (for one of the two signs)."""
    from verlinde_v import verlinde_V
    N, k, n = P.N, P.k, P.n
    states = {(): None}
    choice = {}
    for e in range(n):
        opts = multisets_at(N, k, P.mK.get(e, 0), e == 0, int(m[e]))
        if not opts:
            return None, f"no structure at e={e}"
        if len(opts) == 1 and opts[0] == ():
            continue
        new = {}
        for st in states:
            for o in opts:
                c = Counter(dict(st))
                c.update(o)
                key = tuple(sorted(c.items()))
                if key not in new:
                    new[key] = (st, e, o)
                    choice[key] = (st, e, o)
                if len(new) > max_states:
                    return None, "too many states"
        states = new
    total = sum(int(v) for v in m)
    good = []
    for st in states:
        c = dict(st)
        if any(c.get((a, b), 0) != c.get((a, k * a - b), 0) for (a, b) in c):
            continue
        used = sum(cnt * b * b for (a, b), cnt in c.items())
        pure = total - used
        lst = [(a, b, cnt) for (a, b), cnt in c.items()] + [(0, 1, pure)]
        for sgn in [1, -1]:
            hs, okv, eig = verlinde_V(N, k, lst, mmax, sgn)
            if okv and eig:
                # recover per-twist structures
                per = {}
                key = st
                while key in choice:
                    prev, e, o = choice[key]
                    per[e] = o
                    key = prev
                good.append((c, pure, sgn, [str(h.p) for h in hs[:6]], per))
                break
    return good, f"{len(states)} states"


def explicit_from_structure(P, m, per):
    simples = []
    for e in range(P.n):
        items = list(per.get(e, ()))
        used = sum(b * b for a, b in items)
        rest = int(m[e]) - used
        assert rest >= 0
        simples += [(a, b, e) for a, b in items]
        simples += [(0, 1, e)] * rest
    return simples
