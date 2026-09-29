"""Exact checks for numbers introduced in the 2026-09-28 revision of report-draft.md.
slack = D - r + 2 - M^2 - M; signs decided exactly (sympy: rational comparison after squaring)."""
import sympy as sp
from sympy import sqrt, Rational, Integer

def sgn(e):
    """exact sign of p + q*sqrt(c) with rational p, q, c (c squarefree positive integer or 0)."""
    e = sp.radsimp(sp.expand(e))
    if e.is_Rational:
        return int(sp.sign(e))
    p, q, c = Integer(0), Integer(0), None
    for t in sp.Add.make_args(e):
        if t.is_Rational:
            p += t
        else:
            co, rest = t.as_coeff_Mul(); b = rest ** 2; assert b.is_Rational
            c = b if c is None else c; assert c == b; q += co
    sp_, sq = int(sp.sign(p)), int(sp.sign(q))
    if sp_ >= 0 and sq >= 0: return 1 if (sp_ or sq) else 0
    if sp_ <= 0 and sq <= 0: return -1
    diff = p * p - q * q * c
    return 0 if diff == 0 else (sp_ if diff > 0 else sq)

def near_group(n, m):
    d = (m + sqrt(m * m + 4 * n)) / 2
    M = max(1, m)
    D = sp.expand(n + d * d)
    return D, sp.radsimp(sp.expand(D - (n + 1) + 2 - M * M - M)), d

print("1. extra-special 2-groups of order 2^(2a+1), m = 2^a (Izumi Thm 1.1(2)):")
for a in range(1, 6):
    n, m = 2 ** (2 * a + 1), 2 ** a
    D, s, d = near_group(n, m)
    assert d == 2 ** (a + 1) and D == 3 * 2 ** (2 * a + 1) and s == 3 * 4 ** a - 2 ** a + 1
    alt = sp.sqrt((2 * a) ** 2 + 4 * n)   # the reading m = 2a
    print(f"   a={a}: n={n}, m=2^a={m}, d={d}, D={D}=3*2^(2a+1), slack={s}=3*4^a-2^a+1;"
          f" m=2a would give sqrt(m^2+4n)={alt} ({'rational' if alt.is_Rational else 'irrational'})")

print("2. k = 3 near-group slacks, abelian and cyclic |G| <= 8 (all must be < 0):")
for n in range(1, 9):
    D, s, d = near_group(n, 3 * n)
    print(f"   n={n}: slack(R(G,{3*n})) = {s}  sign {sgn(s)}")
    assert sgn(s) == -1

print("3. Z(Z3+6): D = (24+12 sqrt3)^2, r = 27; largest M with nonnegative slack:")
Dz = sp.expand((24 + 12 * sqrt(3)) ** 2)
Mmax = max(M for M in range(1, 200) if sgn(Dz - 27 + 2 - M * M - M) >= 0)
print(f"   D = {Dz}; slack >= 0 iff M <= {Mmax} (sign flips at M = {Mmax+1}); quoted M = 5 slack = {sp.expand(Dz-25-30)}")

print("4. unsquared right side k^2 n^2 + 2kn - 2n - 2 < 0 for integers k, n >= 1:")
neg = [(k, n) for k in range(1, 60) for n in range(1, 60) if k * k * n * n + 2 * k * n - 2 * n - 2 < 0]
print("   negative only at", neg, "(k=1: n^2-2 >= 2 for n >= 2; k >= 2: k^2n^2+2kn-2n-2 >= 4n^2+2n-2 > 0)")
D, s, d = near_group(1, 1)
lhs, rhs = 4 * 1 * 1 * (1 - 2), 8 + 8 - 4 - 8 - 4
print(f"   at (k,n)=(1,1): MB slack {s} (sign {sgn(s)}); polynomial form {lhs} <= {rhs}: {lhs <= rhs}")

print("5. rank-2/near-group k=2 infimum 3/4 (never attained) -- closed form 1 - 1/(1+sqrt(1+1/n))^2:")
for n in (1, 2, 3, 10, 100):
    D, s, d = near_group(n, 2 * n)
    assert sp.simplify(s - (1 - 1 / (1 + sqrt(1 + Rational(1, n))) ** 2)) == 0
    print(f"   n={n}: slack={s} ~ {float(s):.6f}; sign(slack-3/4)={sgn(s - Rational(3,4))}")

print("6. Schopieray Prop 4.4/4.5 at p=7 (k=2m even): x = squarefree part of 7m^2+1; bound phi(x)^2/x <= (64/36)(7+1/m^2)")
def sqfree(v):
    return sp.prod([p for p, e in sp.factorint(v).items() if e % 2])
for k in (2, 6, 10, 62, 78):
    m = k // 2; x = sqfree(7 * m * m + 1)
    lhs = Rational(sp.totient(x) ** 2, x); rhs = Rational(64, 36) * (7 + Rational(1, m * m))
    print(f"   k={k}: x={x}, phi(x)^2/x={lhs} <= {rhs}: {lhs <= rhs}  (2 | x: {x % 2 == 0})")

print("7. primes that can divide 7m^2+1 (need -7 a square mod p): p < 60 ->",
      [p for p in sp.primerange(2, 60) if p == 2 or sp.legendre_symbol((-7) % p, p) == 1])
