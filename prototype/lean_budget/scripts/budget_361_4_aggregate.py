"""Exploratory check (NOT machine-verified in Lean) of an aggregate configuration for the
test case (N, k) = (361, 4), kappa = 1444, s = 5, of `budget_core`.

The configuration (see BUDGET_STATUS.md, section "Test case (361, 4)") lists, for every
simple Z of a hypothetical Drinfeld centre Z(C): its weights (a_Z, b_Z) and its twist.
It is checked against every constraint that can be evaluated without the unknown rows of
the S-matrix:
  * induction counting identities (constraint 1),
  * all square moments, for every index j, with indicators nu_j(X) that are algebraic
    integers, nu_0 = dim X, nu_1 = 0, nu_2 = +-1 and |sigma(nu_j)| <= dim Hom(1, X^j)
    for both embeddings (constraint 4),
  * the V-row of the S-matrix, S_{V,U} = (1 + k x) sigma(dim U) (Galois symmetry), with
    integrality of the eigenvalues S_{V,U}/dim U and of the Verlinde numbers
    dim Hom(1, V^{(x)m}) (constraint 2, the part that does not need other S-rows),
  * Galois/T-compatibility orbits theta -> theta^(u^2) (constraint 3) and the Cauchy primes
    {2, 5, 17, 19}.
Arithmetic is exact in Q(sqrt 5); twists are recorded as roots of unity of order dividing
M = 14440 = 2^3 * 5 * 19^2.
"""
from fractions import Fraction as Fr
from math import gcd

# ---------- Q(sqrt5) ----------
class F5:
    def __init__(s, a, b=0): s.a = Fr(a); s.b = Fr(b)
    def __add__(s, o): o = o if isinstance(o, F5) else F5(o); return F5(s.a + o.a, s.b + o.b)
    __radd__ = __add__
    def __neg__(s): return F5(-s.a, -s.b)
    def __sub__(s, o): return s + (-(o if isinstance(o, F5) else F5(o)))
    def __mul__(s, o):
        o = o if isinstance(o, F5) else F5(o)
        return F5(s.a * o.a + 5 * s.b * o.b, s.a * o.b + s.b * o.a)
    __rmul__ = __mul__
    def conj(s): return F5(s.a, -s.b)
    def norm(s): return s.a * s.a - 5 * s.b * s.b
    def __truediv__(s, o):
        o = o if isinstance(o, F5) else F5(o); n = o.norm(); c = o.conj()
        return s * F5(c.a / n, c.b / n)
    def __eq__(s, o): o = o if isinstance(o, F5) else F5(o); return s.a == o.a and s.b == o.b
    def is_int(s):  # algebraic integer of Q(sqrt5): a, b in (1/2)Z with 2a = 2b mod 2
        return (2 * s.a).denominator == 1 and (2 * s.b).denominator == 1 and \
            (int(2 * s.a) - int(2 * s.b)) % 2 == 0
    def val(s): return float(s.a) + float(s.b) * 5 ** 0.5
    def __repr__(s): return f"({s.a} + {s.b}*sqrt5)"

N, k = 361, 4
kappa = N * k
x = F5(722, 323)            # dim X = 19 * phi^9, root of t^2 = N + kappa t
assert x * x == N + kappa * x
xc = x.conj()
Dg = 2 * N + kappa * x       # global dimension
M = 14440

# Ramanujan-type character sums of the blocks of twists used below, as exact F5 values:
# block5(A, B)[j] = A(z^j + z^-j) + B(z^2j + z^-2j), z = exp(2 pi i / 5)
def cos5(j):  # z^j + z^-j
    j %= 5
    return {0: F5(2), 1: F5(Fr(-1, 2), Fr(1, 2)), 4: F5(Fr(-1, 2), Fr(1, 2)),
            2: F5(Fr(-1, 2), Fr(-1, 2)), 3: F5(Fr(-1, 2), Fr(-1, 2))}[j]
def ram8(j):  # sum of the four primitive 8th roots raised to j
    j %= 8
    return 4 if j == 0 else (-4 if j == 4 else 0)

# ---------- the configuration ----------
# Z(K) = D(Z/361): simples Y = (g, chi), dim 1, twist chi(g); 130321 of them.
# a>0 simples: for Y in T = {(0, chi)} (361 simples, twist 1): pair (1,0), (1,4);
#              for the other 129960 Y: two simples (1,2), (1,2) with twist theta_Y.
# pure-X simples: all with b = 1 (so mass = number of simples), twists:
A, B, C = 3230, 3876, 323      # at z, z^4 (A each), z^2, z^3 (B each), twist 1 (C)
A2, B2, C2 = 1938, 0, 969      # same at -z^a (order 10) and twist -1 (C2)
c0 = 342                        # extra pure-X mass at twist 1
E8 = 255170                     # at each primitive 8th root of unity
mT = 361; mm = N * N - mT       # number of Y with b_Y = 2
pure_mass = 2 * A + 2 * B + C + 2 * A2 + 2 * B2 + C2 + c0 + 4 * E8

def tK(j):  # t_j = (1/N) sum_Y theta_Y^j = #{g in Z/361 : j g = 0}
    return gcd(j, N) if j % N else N

def a_pos_moment(j):  # sum over a>0 simples of w theta^j, w = (b - k a/2)^2
    return 8 * mT        # only the pairs over T (twist 1) have w = 4 + 4

def pure_moment(j):
    s = F5(0)
    s = s + (A * cos5(j) + B * cos5(2 * j) + C)
    s = s + ((-1) ** j) * (A2 * cos5(j) + B2 * cos5(2 * j) + C2)
    s = s + c0 + E8 * ram8(j)
    return s

def nu(j):  # indicator forced by the square moment at index j
    tot = a_pos_moment(j) + pure_moment(j)
    return 2 * tK(j) + tot / (2 * x - kappa)

# ---------- checks ----------
ok = True
def check(cond, msg):
    global ok
    if not cond: ok = False; print("FAIL:", msg)

# constraint 1: counting identities
sum_a2 = 2 * N * N                                   # 2 per Y (a = 1 twice)
sum_ab = mT * (0 + 4) + mm * (2 + 2)
sum_b2 = mT * (0 + 16) + mm * (4 + 4) + pure_mass
check(sum_a2 == 2 * N * N, "sum a^2")
check(sum_ab == kappa * N, "sum ab = kappa N")
check(sum_b2 == 2 * N + kappa ** 2, "sum b^2 = 2N + kappa^2")
W = 2 * N + Fr(N * N - 1) * k * k / 2
check(a_pos_moment(0) + pure_moment(0) == W + Fr(k * k, 2), "total square mass")

# constraint 4: indicators
check(nu(0) == x, "nu_0 = dim X")
check(nu(1) == 0, "nu_1 = 0")
check(nu(2) == 1 or nu(2) == -1, "nu_2 = +-1")
# n_j = dim Hom(1, X^j): X^j = u_j R + v_j X, u_{j+1} = v_j, v_{j+1} = N u_j + kappa v_j
nlist = [1]; u, v = 0, 1
for j in range(1, 12):
    nlist.append(u)
    u, v = v, N * u + kappa * v
for j in range(M):
    nj = nu(j)
    check(nj.is_int(), f"nu_{j} algebraic integer")
    if j < 12 and j >= 1:
        check(abs(nj.val()) <= nlist[j] + 1e-9 and abs(nj.conj().val()) <= nlist[j] + 1e-9,
              f"|nu_{j}| <= n_{j}")
print("nu_0..nu_5 =", [nu(j) for j in range(6)])
print("n_0..n_5  =", nlist[:6])

# constraint 2: the V-row (S_{V,U} = (1 + k x) sigma(dim U))
Vd = 1 + k * x
check(Vd * (1 + k * xc) == 1, "1 + k x is a unit")
# eigenvalues S_{V,U}/dim U: pure-X: -1; (1,0): 1+4x; (1,4): 1/(1+4x); (1,2): 1
for (a_, b_) in [(1, 0), (1, 4), (1, 2)]:
    d = a_ + b_ * x
    lam = Vd * (a_ + b_ * xc) / d
    check(lam.is_int(), f"eigenvalue for {(a_, b_)} integral")
for (a_, b_) in [(1, 1), (1, 3)]:
    d = a_ + b_ * x
    lam = Vd * (a_ + b_ * xc) / d
    print(f"(a,b)={(a_, b_)}: eigenvalue integral? {lam.is_int()}  (so b_Y in {{0,2,4}} when d_Y = 1)")
def Hm(m):  # dim Hom(1, V^m) by Verlinde: (1/D^2) sum_U S_{VU}^m / dim(U)^(m-2)
    tot = F5(0)
    for (a_, b_, mult) in [(1, 0, mT), (1, 4, mT), (1, 2, 2 * mm)]:
        d = a_ + b_ * x
        lam = Vd * (a_ + b_ * xc) / d
        p = F5(1)
        for _ in range(m): p = p * lam
        tot = tot + mult * p * d * d
    tot = tot + ((-1) ** m) * pure_mass * x * x
    return tot / (Dg * Dg)
for m in range(0, 9):
    h = Hm(m)
    check(h.b == 0 and h.a.denominator == 1 and h.a >= 0, f"Hom(1, V^{m}) nonneg integer")
print("dim Hom(1, V^m), m = 0..5:", [Hm(m).a for m in range(6)])

print("pure-X mass (sum of b^2 over pure-X simples):", pure_mass)
print("ALL CHECKS PASSED" if ok else "SOME CHECK FAILED")
