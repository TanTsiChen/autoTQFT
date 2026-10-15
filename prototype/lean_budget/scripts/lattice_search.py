"""Heuristic integral feasibility search (exploratory, NOT machine-checked).

Same programme as `integral_program.csearch`, but instead of exhaustive enumeration it looks for
a feasible point: the integrality lattice of the parameters (all square masses integral) is
computed exactly with an integer Hermite normal form, and a local search along a reduced lattice
basis minimizes the total violation of m(w) >= L(w).  Every point found is re-verified exactly
(`integral_program.verify`).  A failure of this search proves nothing.
"""
import random
from fractions import Fraction as Fr
from math import gcd
import integral_program as ip


def hnf_columns(G):
    """Column-style HNF with unimodular transform.  G: list of rows (ints).
    Returns (H, U) with G U = H, H lower-echelon (in columns)."""
    m = len(G)
    ncol = len(G[0])
    A = [row[:] for row in G]
    U = [[1 if i == j else 0 for j in range(ncol)] for i in range(ncol)]

    def colop(i, j, a, b, c, d):
        # (col_i, col_j) <- (a col_i + b col_j, c col_i + d col_j)
        for r in range(m):
            x, y = A[r][i], A[r][j]
            A[r][i], A[r][j] = a * x + b * y, c * x + d * y
        for r in range(ncol):
            x, y = U[r][i], U[r][j]
            U[r][i], U[r][j] = a * x + b * y, c * x + d * y

    piv = 0
    for r in range(m):
        if piv >= ncol:
            break
        # gcd-reduce row r over columns piv..ncol-1 into column piv
        for j in range(piv + 1, ncol):
            if A[r][j] != 0:
                x, y = A[r][piv], A[r][j]
                # extended gcd
                g, s, t = egcd(x, y)
                # new col_piv = s col_piv + t col_j ; new col_j = (-y/g) col_piv + (x/g) col_j
                colop(piv, j, s, t, -y // g, x // g)
        if A[r][piv] != 0:
            if A[r][piv] < 0:
                colop(piv, piv, -1, 0, -1, 0) if False else None
                for rr in range(m):
                    A[rr][piv] = -A[rr][piv]
                for rr in range(ncol):
                    U[rr][piv] = -U[rr][piv]
            piv += 1
    return A, U, piv


def egcd(a, b):
    if b == 0:
        return (abs(a), 1 if a >= 0 else -1, 0)
    x0, x1, y0, y1 = 1, 0, 0, 1
    aa, bb = a, b
    while bb != 0:
        q = aa // bb
        aa, bb = bb, aa - q * bb
        x0, x1 = x1, x0 - q * x1
        y0, y1 = y1, y0 - q * y1
    if aa < 0:
        aa, x0, y0 = -aa, -x0, -y0
    return aa, x0, y0


def integrality_lattice(Cden, bden, den):
    """Solutions lam in Z^nv of Cden lam + bden = 0 (mod den) (Cden: n x nv ints).
    Returns (particular, basis of the solution lattice) or None."""
    n, nv = len(Cden), len(Cden[0])
    G = [Cden[e] + [den if t == e else 0 for t in range(n)] for e in range(n)]
    H, U, rank = hnf_columns(G)
    # solve H z = -b by forward substitution on pivot structure
    target = [-v for v in bden]
    z = [0] * (nv + n)
    # pivot columns: column c has its first nonzero at some row; reconstruct
    resid = target[:]
    col = 0
    for r in range(n):
        if col < rank and H[r][col] != 0:
            if resid[r] % H[r][col] != 0:
                return None
            q = resid[r] // H[r][col]
            z[col] = q
            for rr in range(n):
                resid[rr] -= q * H[rr][col]
            col += 1
        else:
            if resid[r] != 0:
                return None
    y = [sum(U[i][j] * z[j] for j in range(nv + n)) for i in range(nv + n)]
    part = y[:nv]
    gens = [[U[i][j] for i in range(nv)] for j in range(rank, nv + n)]
    gens = [g for g in gens if any(g)]
    basis = lattice_basis(gens, nv, den)
    return part, basis


def lattice_basis(gens, nv, den):
    # the lattice contains den * Z^nv ; HNF of generators (rows) gives a basis
    rows = [g[:] for g in gens] + [[den if i == j else 0 for i in range(nv)] for j in range(nv)]
    # row HNF via column HNF of the transpose
    T = [[rows[r][c] for r in range(len(rows))] for c in range(nv)]
    H, U, rank = hnf_columns(T)
    basis = [[H[i][j] for i in range(nv)] for j in range(rank)]
    return basis


def lll_reduce(B, delta=Fr(3, 4)):
    """Plain LLL on integer row vectors (exact Fractions; small dimensions only)."""
    B = [b[:] for b in B]
    n = len(B)

    def dot(u, v):
        return sum(a * b for a, b in zip(u, v))

    def gso(B):
        Bs, mu = [], [[Fr(0)] * n for _ in range(n)]
        for i in range(n):
            v = [Fr(x) for x in B[i]]
            for j in range(i):
                mu[i][j] = dot(B[i], Bs[j]) / dot(Bs[j], Bs[j])
                v = [a - mu[i][j] * b for a, b in zip(v, Bs[j])]
            Bs.append(v)
        return Bs, mu
    Bs, mu = gso(B)
    k = 1
    while k < n:
        for j in range(k - 1, -1, -1):
            q = round(mu[k][j])
            if q:
                B[k] = [a - q * b for a, b in zip(B[k], B[j])]
                Bs, mu = gso(B)
        if dot(Bs[k], Bs[k]) >= (delta - mu[k][k - 1] ** 2) * dot(Bs[k - 1], Bs[k - 1]):
            k += 1
        else:
            B[k], B[k - 1] = B[k - 1], B[k]
            Bs, mu = gso(B)
            k = max(k - 1, 1)
    return B


def setup(N, k, ZK, n, eps, nu2, ansatz=False):
    P = ip.Programme(N, k, ZK, n, eps, nu2)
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
    for g in ip.divisors(n):
        if g in fixedM:
            M = fixedM[g]
            if not P.fixed_by(M, n // g):
                return None, f"class {g}: forced moment not in Q(zeta_{n // g})"
            base = [a + b for a, b in zip(base, P.contribution(g, M))]
            continue
        ps = ip.param_space(P, g, bound)
        if ps is None:
            return None, f"class {g}: no rational nu_{g}"
        nu0, kvs, B = ps
        base = [a + b for a, b in zip(base, P.contribution(g, P.M_from_nu(g, nu0)))]
        for kv in kvs:
            variables.append(P.contribution(g, P.delta * kv))
    L = []
    for e in range(n):
        if ansatz:
            dims = [dY for (dY, r) in ZK if int(r * n) % n == e]
            lb = ip.min_b2_ansatz(N, k, dims, e == 0)
        else:
            lb = ip.min_b2(N, k, P.mK.get(e, 0), e == 0)
        if lb is None:
            return None, f"no (a,b) structure at twist e={e}"
        L.append(lb)
    return (P, base, variables, L), ""


def local_search(P, base, variables, L, tries=40, steps=400, seed=1, verbose=False,
                 max_verify=200):
    n = P.n
    nv = len(variables)
    den = 1
    for v in base + [x for c in variables for x in c]:
        den = den * v.denominator // gcd(den, v.denominator)
    Cden = [[int(variables[i][e] * den) for i in range(nv)] for e in range(n)]
    bden = [int(base[e] * den) for e in range(n)]
    lat = integrality_lattice(Cden, bden, den)
    if lat is None:
        return None, "no integral parameter point"
    part, basis = lat
    basis = lll_reduce(basis)
    Ld = [L[e] * den for e in range(n)]
    al = ip.alpha_list(P.N, P.kap, n + 1)
    moves = basis + [[-x for x in b] for b in basis]
    deltas = [[sum(Cden[e][i] * b[i] for i in range(nv)) for e in range(n)] for b in moves]

    def mvec(lam):
        return [bden[e] + sum(Cden[e][i] * lam[i] for i in range(nv)) for e in range(n)]

    def viol(mv):
        return sum(Ld[e] - mv[e] for e in range(n) if mv[e] < Ld[e])
    rng = random.Random(seed)
    tested = set()
    nver = 0
    for t in range(tries):
        lam = part[:]
        for b in basis:
            c = rng.randint(-2, 2)
            lam = [a + c * x for a, x in zip(lam, b)]
        mv = mvec(lam)
        v = viol(mv)
        for s in range(steps):
            if v == 0:
                key = tuple(lam)
                if key not in tested:
                    tested.add(key)
                    nver += 1
                    m = [Fr(x, den) for x in mv]
                    ok, why = ip.verify(P, m, al)
                    if ok:
                        return (lam, m), "found"
                    if nver >= max_verify:
                        return None, f"gave up after {nver} rejected feasible points"
            best, bv = None, None
            for idx in rng.sample(range(len(moves)), min(len(moves), 40)):
                d = deltas[idx]
                mv2 = [a + b for a, b in zip(mv, d)]
                v2 = viol(mv2)
                if bv is None or v2 < bv or (v2 == bv and rng.random() < 0.3):
                    best, bv = (idx, mv2), v2
            if bv > v and rng.random() < 0.7 and v > 0:
                idx = rng.randrange(len(moves))
                mv = [a + b for a, b in zip(mv, deltas[idx])]
                lam = [a + x for a, x in zip(lam, moves[idx])]
                v = viol(mv)
                continue
            idx, mv = best
            lam = [a + x for a, x in zip(lam, moves[idx])]
            v = bv
        if verbose:
            print("  try", t, "final violation", v / den, flush=True)
    return None, f"not found (rejected feasible points: {nver})"
