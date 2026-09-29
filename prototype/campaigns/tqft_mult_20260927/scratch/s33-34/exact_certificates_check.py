"""Exact (rational) verification of the square-moment dual certificates.

Main-workflow check of the referee report of 2026-09-29 (codex/tailbound). For each ring
R(K, kappa) in the table, the moment problem is: nonnegative rational weights on roots of
unity with total mass W = 2N + (N^2-1) k^2 / 2 and moments
    P_j = (x - x') (nu_j(rho) - k t_j / 2) - k^2 / 2,   j = 1, 2,
with x - x' = eta * c * sqrt(s), t_1 = 1, nu_1(rho) = 0, nu_2(rho) = nu = +-1 and t_2 = t
in the ring's branch set. Galois-orbit averaging over Gal(L / Q(sqrt s)) sends a root of
unity xi of order n with quadratic label eps to the coordinates (a1, b1, a2, b2) of
formula (3) of the referee report; a dual certificate y in Q^4 with
    f_y(n, eps) = y . (a1, b1, a2, b2) <= 1 for every orbit
and y . p > W refutes the moment problem (weak duality).

This script checks, with exact Fractions:
  (i)  f_y(n, eps) <= 1 for every n <= NMAX and eps = +-1, for every certificate used;
  (ii) y . p > W for every branch (eta, nu, t) with the certificate assigned to it;
  (iii) the tail cutoff N_0 of the referee report is below NMAX, and the elementary bound
        phi(m) >= 8 (m/30)^(7/8) for m <= NMAX.
The controls (Fibonacci, R(C3,3), R(C5,5), R(C3,6), R(C2,2)) have no certificate; for them
the script only reports that the certificate family never exceeds W (sanity), which is not a
proof of existence.
"""
from fractions import Fraction as Fr
from math import gcd
from sympy import factorint

NMAX = 12000

_cache = {}
def fac(n):
    if n not in _cache:
        _cache[n] = factorint(n)
    return _cache[n]

def mobius(n):
    f = fac(n)
    if any(e > 1 for e in f.values()):
        return 0
    return -1 if len(f) % 2 else 1

def phi(n):
    r = n
    for p in fac(n):
        r = r // p * (p - 1)
    return r

def squarefree(n):
    return all(e == 1 for e in fac(n).values())

def jacobi(a, n):
    """Jacobi symbol (a/n), n odd positive."""
    assert n > 0 and n % 2 == 1
    a %= n
    result = 1
    while a:
        while a % 2 == 0:
            a //= 2
            if n % 8 in (3, 5):
                result = -result
        a, n = n, a
        if a % 4 == 3 and n % 4 == 3:
            result = -result
        a %= n
    return result if n == 1 else 0

def kron(delta, a):
    """Kronecker symbol (delta/a) for a > 0."""
    if gcd(delta, a) != 1:
        return 0
    r = 1
    while a % 2 == 0:
        a //= 2
        r *= 0 if delta % 2 == 0 else (1 if delta % 8 in (1, 7) else -1)
    return r * jacobi(delta, a)

def coords(n, eps, delta, h):
    """Formula (3) of the referee report, with the odd-order sign rule (4) for xi^2."""
    a1 = Fr(mobius(n), phi(n))
    b1 = Fr(0)
    if n % delta == 0:
        q = n // delta
        if squarefree(q) and gcd(q, delta) == 1:
            b1 = Fr(h * eps * mobius(q) * kron(delta, q), phi(n))
    m2 = n // gcd(n, 2)
    a2 = Fr(mobius(m2), phi(m2))
    b2 = Fr(0)
    if m2 % delta == 0:
        eps2 = eps * kron(delta, 2) if n % 2 == 1 else eps
        q2 = m2 // delta
        if squarefree(q2) and gcd(q2, delta) == 1:
            b2 = Fr(h * eps2 * mobius(q2) * kron(delta, q2), phi(m2))
    return (a1, b1, a2, b2)

def dot(y, v):
    return sum(Fr(a) * Fr(b) for a, b in zip(y, v))

def disc(s):
    return s if s % 4 == 1 else 4 * s

# ring: name, N, k, branch t-set
RINGS = [
    ("R(C4,12)", 4, 3, [0, 2]),
    ("R(C2xC2,12)", 4, 3, [-2, 0, 2, 4]),
    ("R(C4,16)", 4, 4, [0, 2]),
    ("R(C5,20)", 5, 4, [1]),
    ("R(C6,18)", 6, 3, [0, 2]),
    ("R(Rep S3,18)", 6, 3, [-2, 0, 2, 4]),
    ("R(C7,28)", 7, 4, [1]),
    ("R(C3,12) [known excluded]", 3, 4, [1]),
    ("R(C1,2) [known excluded]", 1, 2, [1]),
]
CONTROLS = [("Fibonacci", 1, 1, [1]), ("R(C3,3)", 3, 1, [1]), ("R(C5,5)", 5, 1, [1]),
            ("R(C3,6)", 3, 2, [1]), ("R(C2,2)", 2, 1, [0, 2])]

def sqfree_part(D):
    c, s = 1, 1
    for p, e in fac(D).items():
        c *= p ** (e // 2)
        if e % 2:
            s *= p
    return c, s

def certificates(delta, H, k, t, nu):
    """Referee formulas (12)-(13) with the branch assignment of the table; eta = 1."""
    e = 1 if delta % 8 == 4 else 0
    v = Fr(nu) - Fr(k * t, 2)
    sigma = 1 if v >= 0 else -1
    E = lambda sg: (Fr(-3, 2), Fr(-(H - e), 2), Fr(-1, 2), Fr(sg * H, 2))
    A = (Fr(-3, 2), Fr(-H) + Fr(1, 2), Fr(-1, 2), Fr(3, 2))
    B = (Fr(-3, 2), Fr(3, 2), Fr(-1, 2), Fr(-H) + Fr(1, 2))
    Z = (Fr(0), Fr(0), Fr(0), Fr(-H))
    if delta % 2 == 0:
        return {"E^sigma(v)": E(sigma), "E^-1": E(-1)}
    if delta == 17:
        return {"A": A, "Z": Z}
    if delta == 105:
        return {"A": A, "B": B}
    return {"E^sigma(v)": E(sigma)}

def assigned(name, delta, k, t, nu, certs):
    if delta % 2 == 0:
        return "E^-1" if name.startswith(("R(C7", "R(C3,12", "R(C1,2")) else "E^sigma(v)"
    if delta == 17:
        return "A" if t == 0 else "Z"
    if delta == 105:
        return "A" if nu == 1 else "B"
    return "E^sigma(v)"

def check_ring(name, N, k, tset, is_control):
    kappa = N * k
    D = kappa ** 2 + 4 * N
    c, s = sqfree_part(D)
    delta = disc(s)
    H, h = phi(delta), (1 if s % 4 == 1 else 2)
    W = Fr(2 * N) + Fr((N * N - 1) * k * k, 2)
    used = {}
    min_dual = None
    for eta in (1, -1):
        for nu in (1, -1):
            for t in tset:
                v = Fr(nu) - Fr(k * t, 2)
                p = (Fr(-k * k, 2), Fr(-eta * c * k, 2), Fr(-k * k, 2), Fr(eta * c) * v)
                certs = certificates(delta, H, k, t, nu)
                cname = assigned(name, delta, k, t, nu, certs)
                y = certs[cname]
                if eta == -1:
                    y = (y[0], -y[1], y[2], -y[3])
                val = dot(y, p)
                used[(cname, eta, t, nu)] = y
                min_dual = val if min_dual is None else min(min_dual, val)
    # (i) all-orbit dual feasibility for every certificate vector used
    worst = Fr(-10)
    S = 0
    for key, y in used.items():
        S = max(S, sum(abs(Fr(a)) for a in y))
        for n in range(1, NMAX + 1):
            for eps in (1, -1):
                val = dot(y, coords(n, eps, delta, h))
                if val > worst:
                    worst = val
    feasible = worst <= 1
    # (iii) tail cutoff N_0 = max(2M, 2 delta max Q), M = ceil(30 (S/8)^(8/7)) via 8^8 M^7 >= 30^7 S^8
    M = 1
    while Fr(8 ** 8) * Fr(M) ** 7 < Fr(30) ** 7 * Fr(S) ** 8:
        M += 1
    Q = [q for q in range(1, 200) if squarefree(q) and gcd(q, delta) == 1 and Fr(phi(q)) < Fr(h) * Fr(S) / H]
    N0 = max(2 * M, 2 * delta * max(Q))
    if not is_control:
        verdict = "EXCLUDED" if (min_dual > W and feasible) else "NOT EXCLUDED"
    else:
        # a control is refuted only by a feasible certificate exceeding W; the exclusion family is not
        # expected to be feasible here, so "no refutation" is the consistent outcome
        verdict = "CONTROL REFUTED (inconsistent)" if (min_dual > W and feasible) else "control: no refutation"
    print(f"{name}: N={N} k={k} kappa={kappa} Delta={D}={c}^2*{s} delta={delta} H={H} h={h} W={W} "
          f"min dual={min_dual} | max f_y over n<={NMAX}: {worst} feasible={feasible} | "
          f"S={S} M={M} Q={Q} N0={N0} N0<=NMAX={N0 <= NMAX} | {verdict}")

def check_phi_bound():
    bad = [m for m in range(1, NMAX + 1) if Fr(phi(m)) ** 8 * Fr(30) ** 7 < Fr(8) ** 8 * Fr(m) ** 7]
    print("phi(m) >= 8 (m/30)^(7/8) for all m <=", NMAX, ":", not bad, (bad[:5] if bad else ""))

if __name__ == "__main__":
    check_phi_bound()
    for r in RINGS:
        check_ring(*r, is_control=False)
    for r in CONTROLS:
        check_ring(*r, is_control=True)
