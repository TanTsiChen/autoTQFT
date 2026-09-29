# Main-workflow independent check of the session-40/42 square-moment obstruction.
# Moment problem (exact for j=1,2 after Q(sqrt D)-orbit averaging): nonnegative weights on orbits,
# sum w E^(1) = P_1, sum w E^(2) = P_2, minimize mass; compare with W. LP dual gives the certificate;
# it is checked on all orbits of order <= LCHK and bounded beyond by |features| <= C/phi(n).
import math, cmath, itertools
import numpy as np
from scipy.optimize import linprog
from sympy import mobius, totient, jacobi_symbol, factorint

def sqfree(n):
    s = 1; c = 1
    for p, e in factorint(n).items():
        c *= p ** (e // 2)
        if e % 2: s *= p
    return s, c

def kron(D, a):
    res = 1
    while a % 2 == 0:
        a //= 2
        res *= 0 if D % 2 == 0 else (1 if D % 8 in (1, 7) else -1)
    return res * int(jacobi_symbol(D % a, a)) if a > 1 else res

def setup(Delta):
    s, c0 = sqfree(Delta)                  # Delta = c0^2 * s
    disc = s if s % 4 == 1 else 4 * s
    return s, c0, disc

def orbit(n, s, disc):
    phi = int(totient(n)); mu = int(mobius(n))
    if n % disc:
        return [(mu / phi, 0.0)], 0.0
    G = sum(kron(disc, a) * cmath.exp(2j * math.pi * a / n) for a in range(1, n + 1) if math.gcd(a, n) == 1)
    sc = (G / math.sqrt(s)).real / phi
    return [(mu / phi, sc), (mu / phi, -sc)], abs(G) / math.sqrt(disc)

def feats(n, s, disc):
    o1, g1 = orbit(n, s, disc)
    n2 = n // math.gcd(n, 2)
    o2, g2 = orbit(n2, s, disc)
    out = []
    for i, (r1, s1) in enumerate(o1):
        eps = 1 if i == 0 else -1
        if len(o2) == 1:
            r2, s2 = o2[0]
        else:
            # xi = zeta_n^b with chi(b) = eps. For even n, xi^2 = zeta_{n/2}^b keeps chi(b);
            # for odd n, xi^2 = zeta_n^{2b} has chi(2b) = chi(2) * eps.
            eps2 = eps if n % 2 == 0 else kron(disc, 2) * eps
            r2, s2 = o2[0][0], eps2 * o2[0][1]
        out.append((r1, s1, r2, s2))
    return out, max(g1, g2)

def solve(N, kappa, t2s, L=3400, LCHK=5000):
    k, rem = divmod(kappa, N); assert rem == 0
    Delta = kappa * kappa + 4 * N
    s, c0, disc = setup(Delta)
    W = 2 * N + (N * N - 1) * k * k / 2
    cols = []
    for n in range(1, L + 1):
        cols += feats(n, s, disc)[0]
    A = np.array(cols).T
    rows = []
    worst_branch = None
    for root, nu, t2 in itertools.product((1, -1), (1, -1), t2s):
        b = np.array([-k*k/2, root*c0*(-k/2), -k*k/2, root*c0*(nu - k*t2/2)])
        res = linprog(np.ones(A.shape[1]), A_eq=A, b_eq=b, bounds=(0, None), method='highs')
        if res.status != 0:
            rows.append((root, nu, t2, 'infeasible', None)); continue
        y = res.eqlin.marginals
        mx, gmax = -1e9, 0.0
        for n in range(1, LCHK + 1):
            fs, g = feats(n, s, disc)
            gmax = max(gmax, g)
            for f in fs:
                mx = max(mx, float(np.dot(y, f)))
        rows.append((root, nu, t2, round(res.fun, 6), round(mx, 9), round(float(np.abs(y).sum()), 3), round(gmax, 6)))
    return W, s, c0, disc, rows

rings = [
    ("R(C4,12)", 4, 12, (0, 2)), ("R(C2xC2,12)", 4, 12, (-2, 0, 2, 4)), ("R(C4,16)", 4, 16, (0, 2)),
    ("R(C5,20)", 5, 20, (1,)), ("R(C6,18)", 6, 18, (0, 2)), ("R(Rep S3,18)", 6, 18, (-2, 0, 2, 4)),
    ("R(C7,28)", 7, 28, (1,)),
    ("control R(C3,6)", 3, 6, (1,)), ("control R(C2,2)", 2, 2, (0, 2)), ("control Fibonacci R(C1,1)", 1, 1, (1,)),
    ("control R(C5,5)", 5, 5, (1,)), ("control R(C3,3)", 3, 3, (1,)),
    ("known-excluded R(C3,12)", 3, 12, (1,)), ("known-excluded R(C1,2)", 1, 2, (1,)),
]
for name, N, kappa, t2s in rings:
    W, s, c0, disc, rows = solve(N, kappa, t2s)
    feas = [r for r in rows if r[3] != 'infeasible']
    mn = min(r[3] for r in feas) if feas else None
    certok = all(r[4] <= 1 + 1e-9 for r in feas)
    print(f"{name}: sqrt(Delta)={c0}*sqrt({s}), disc {disc}, W={W}; min required mass over branches = {mn}; "
          f"{'EXCLUDED' if (mn is None or mn > W + 1e-9) else 'survives'}; duals<=1 on orders<=5000: {certok}; "
          f"max sum|y| {max(r[5] for r in feas) if feas else None}; max |G_n|/sqrt(disc) {max(r[6] for r in feas) if feas else None}; "
          f"infeasible branches {sum(1 for r in rows if r[3]=='infeasible')}")
