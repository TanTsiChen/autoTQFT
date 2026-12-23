"""Independent check of the A470 signed contact and second-order returns.

Subject: A/FLAGSHIP_PHYS15.md Sec. 1 (contact (3), A465, (4) and the bare
Hermitian interaction), Sec. 2 (Hamiltonian (5)-(6)), Sec. 3 (electric
response, frames, K_0 of (9), (10), (11)).  Rebuilt from the text; no
Thread A script or data file is used.

Propositions:
  1. Contact: for U in {X, Z, X^dag, Z^dag} and s = +-1 (full sign space),
     f = s + i sqrt3 R, g = s - i sqrt3 R', R = 1 - 2P_{-1}(U),
     R' = 1 - 2P_1(U): f^dag f = g^dag g = 4, g f = 4 U^s; and
     E_21 f + h.c. equals 2 sigma_21(0) P_+ + 2 sum_tau sigma_21(2 pi tau/3)
     (1 + tau R)/2 (and the 32 line with D = -R').
  2. Vertex (16 lines): -E2/x^2 = 2/3 - (1 - G)/12, G = L N H K.
  3. Square (8 x 3^4 = 648 sign and trit-eigenvalue lines), literal one-way
     terms of (5) with D_p = 1: 24 occupied states reached, and
     -E2/x^2 = r_W - c0 (2 - W - W^dag), r_W = 2643498741069/4329404487874,
     c0 = 7592881178/2164702243937, W = Z_0^a X_1 Z_2^-c X_3^-ab.
  4. det K_0 = 1134927410069241856 and the l,r adjugate block of (10);
     r_W and c0 from K_0 agree with Prop. 3.
  5. Second-order gap (2): c0 (9 - sqrt 33)/2 < one wrong charge 1/6 and
     < one wrong flat Q 3 c0.
Adverse controls: ratio 1 instead of sqrt3 in f, g; R' = R (A466); C
activation by a field instead of the A, B densities (A467: vacuum moves at
t = 0); B source without C (A468: response independent of W).
Nonclaims: Secs. 4-8 (curvature bound in the many-body system, scalar
comparison, microscopic gap bounds, E1 = E8, category map, Sec. 8
blockade removal) are not re-derived here.
"""
import itertools
import math
import sys
import time
from fractions import Fraction as Fr

import numpy as np
import sympy as sy

T0 = time.time()
FAIL = []


def check(cond, msg):
    print(("PASS " if cond else "FAIL ") + msg)
    if not cond:
        FAIL.append(msg)


class Q:
    """a + b w over Q, w = exp(2 pi i/3), w^2 = -1 - w."""
    __slots__ = ("a", "b")

    def __init__(self, a=0, b=0):
        self.a, self.b = Fr(a), Fr(b)

    def __add__(self, o):
        o = o if isinstance(o, Q) else Q(o)
        return Q(self.a + o.a, self.b + o.b)

    __radd__ = __add__

    def __neg__(self):
        return Q(-self.a, -self.b)

    def __sub__(self, o):
        o = o if isinstance(o, Q) else Q(o)
        return Q(self.a - o.a, self.b - o.b)

    def __mul__(self, o):
        o = o if isinstance(o, Q) else Q(o)
        a, b, c, d = self.a, self.b, o.a, o.b
        return Q(a * c - b * d, a * d + b * c - b * d)

    __rmul__ = __mul__

    def conj(self):            # w -> w^2 = -1 - w
        return Q(self.a - self.b, -self.b)

    def inv(self):
        n = self.a * self.a - self.a * self.b + self.b * self.b
        cj = self.conj()
        return Q(cj.a / n, cj.b / n)

    def iszero(self):
        return self.a == 0 and self.b == 0

    def __eq__(self, o):
        o = o if isinstance(o, Q) else Q(o)
        return self.a == o.a and self.b == o.b

    def __repr__(self):
        return f"({self.a}+{self.b}w)"


W1 = Q(0, 1)
ISQ3 = Q(1, 2)          # i sqrt3 = 1 + 2w


def wpow(k):
    k %= 3
    return [Q(1), W1, W1 * W1][k]


def solve(A, b):
    n = len(A)
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for c in range(n):
        p = next(r for r in range(c, n) if not M[r][c].iszero())
        M[c], M[p] = M[p], M[c]
        inv = M[c][c].inv()
        M[c] = [e * inv for e in M[c]]
        for r in range(n):
            if r != c and not M[r][c].iszero():
                f = M[r][c]
                M[r] = [er - f * ec for er, ec in zip(M[r], M[c])]
    return [M[i][n] for i in range(n)]


# ---------------------------------------------------------------------------
# 1. Contact matrices (float64 on full sign space)
# ---------------------------------------------------------------------------
w = np.exp(2j * np.pi / 3)
Xm = np.roll(np.eye(3), 1, axis=0)
Zm = np.diag([1, w, w ** 2])


def projk(U, k):
    """Spectral projector of U on eigenvalue w^k."""
    vals, vecs = np.linalg.eig(U)
    P = np.zeros((3, 3), complex)
    for j in range(3):
        if abs(vals[j] - w ** k) < 1e-9:
            v = vecs[:, j:j + 1]
            v = v / np.linalg.norm(v)
            P += v @ v.conj().T
    return P


def contact(U, ratio=math.sqrt(3), same=False):
    R = np.eye(3) - 2 * projk(U, -1)
    Rp = R if same else np.eye(3) - 2 * projk(U, 1)
    s = np.diag([1, -1])
    Ps = np.diag([1, 0])
    I2, I3 = np.eye(2), np.eye(3)
    f = np.kron(s, I3) + 1j * ratio * np.kron(I2, R)
    g = np.kron(s, I3) - 1j * ratio * np.kron(I2, Rp)
    Us = np.kron(Ps, U) + np.kron(I2 - Ps, U.conj().T)
    return f, g, Us, R, Rp


ok, okc1, okc2 = True, False, False
for U in (Xm, Zm, Xm.conj().T, Zm.conj().T):
    f, g, Us, R, Rp = contact(U)
    ok &= np.allclose(f.conj().T @ f, 4 * np.eye(6)) and np.allclose(g.conj().T @ g, 4 * np.eye(6))
    ok &= np.allclose(g @ f, 4 * Us)
    f2, g2, Us2, _, _ = contact(U, ratio=1.0)
    okc1 |= not np.allclose(g2 @ f2, 4 * Us2)
    f3, g3, Us3, _, _ = contact(U, same=True)
    okc2 |= not np.allclose(g3 @ f3, 4 * Us3)
check(ok, "contact: f^dag f = g^dag g = 4, g f = 4 U^s for U = X, Z, X^dag, Z^dag on the full sign space")
check(okc1, "CONTROL ratio 1 instead of sqrt3: g f != 4 U^s")
check(okc2, "CONTROL R' = R (A466): g f != 4 U^s")

# bare Hermitian interaction on the 48 states (marker 4 x sign 2 x trit 3)
def Eij(i, j):
    M = np.zeros((4, 4))
    M[i, j] = 1
    return M


def sigma(i, j, th):
    return np.exp(1j * th) * Eij(i, j) + np.exp(-1j * th) * Eij(j, i)


okb = True
for U in (Xm, Zm, Xm.conj().T, Zm.conj().T):
    f, g, Us, R, Rp = contact(U)
    for (i, j, F, D) in [(2, 1, f, R), (3, 2, g, -Rp)]:
        lit = np.kron(Eij(i, j), F) + np.kron(Eij(i, j), F).conj().T
        Ps = np.kron(np.diag([1, 0]), np.eye(3))
        bare = 2 * np.kron(sigma(i, j, 0), Ps)
        for tau in (1, -1):
            bare = bare + 2 * np.kron(sigma(i, j, 2 * np.pi * tau / 3),
                                      np.kron(np.eye(2), (np.eye(3) + tau * D) / 2))
        okb &= np.allclose(lit, bare)
check(okb, "bare form: E_ij F + h.c. = 2 sigma(0) P_+ + 2 sum_tau sigma(2 pi tau/3)(1 + tau D)/2 on all 48 states")

# ---------------------------------------------------------------------------
# 2. Vertex: F levels 0..3, diag 4 on 1..3, forward -h, h = H + iK
#    source (L, 0, iN).  Exact in Q(i)? h = H + iK is Gaussian; use sympy.
# ---------------------------------------------------------------------------
okv = True
for L, N, H, K in itertools.product((1, -1), repeat=4):
    h = H + sy.I * K
    # E_21 = |2><1| and E_32 = |3><2| put -h BELOW the diagonal (row = final level)
    M = sy.Matrix([[4, -sy.conjugate(h), 0], [-h, 4, -sy.conjugate(h)], [0, -h, 4]])
    b = sy.Matrix([L, 0, sy.I * N])
    resp = sy.simplify((b.H * M.inv() * b)[0, 0])
    G = L * N * H * K
    okv &= sy.simplify(resp - (sy.Rational(2, 3) - sy.Rational(1, 12) * (1 - G))) == 0
check(okv, "vertex: -E2/x^2 = 2/3 - (1 - G)/12 in all 16 lines")

# ---------------------------------------------------------------------------
# 3. Square, literal one-way terms of (5), D_p = 1.
# ---------------------------------------------------------------------------
def Rk(k):    # R = 1 - 2[k = -1]
    return -1 if k % 3 == 2 else 1


def Rpk(k):   # R' = 1 - 2[k = 1]
    return -1 if k % 3 == 1 else 1


def fval(k, s, ratio=ISQ3, same=False):
    return Q(s) + ratio * Q(Rk(k))


def gval(k, s, ratio=ISQ3, same=False):
    return Q(s) - ratio * Q(Rk(k) if same else Rpk(k))


MST = [(A, B, C) for A in range(4) for B in range(4) for C in range(4)]
MI = {s: n for n, s in enumerate(MST)}


def square_resp(k0, k1, k2, k3, a, b, c, ctrl=None):
    """Return (-E2/x^2, number of occupied states reached)."""
    # contact parameters (U eigen-index k, sign s) per marker
    kA, sA = k0, a              # T_A(Z_0, a)
    kB, sB = (-k2) % 3, c       # T_B(Z_2^-1, c)
    kC, sC = (-k3) % 3, a * b   # T_C(X_3^-1, ab)
    same = ctrl == 'same'
    H = {}

    def add(i, j, v):          # H[i][j] += v and Hermitian partner
        H[(i, j)] = H.get((i, j), Q(0)) + v
        H[(j, i)] = H.get((j, i), Q(0)) + v.conj()

    src = {}
    for st in MST:
        A, B, C = st
        k = MI[st]
        for pos, (km, sm) in enumerate([(kA, sA), (kB, sB), (kC, sC)]):
            lev = st[pos]
            if lev == 1:
                new = list(st); new[pos] = 2
                add(MI[tuple(new)], k, -fval(km, sm, same=same))
            if lev == 2:
                new = list(st); new[pos] = 3
                add(MI[tuple(new)], k, -gval(km, sm, same=same))
        if A == 3 and B == 0:                       # E^A_03 E^B_10
            add(MI[(0, 1, C)], k, Q(-1))
        if C == 0:                                  # (n_A + n_B) E^C_10
            amp = (A != 0) + (B != 0)
            if ctrl == 'field':
                amp = 1
            if amp:
                add(MI[(A, B, 1)], k, Q(-amp))
    # sources from vacuum
    vac = MI[(0, 0, 0)]
    src[MI[(1, 0, 0)]] = -wpow(k1)                  # t E^A_10 X_1
    if ctrl == 'Balone':
        src[MI[(0, 3, 0)]] = Q(-1)
    else:
        src[MI[(0, 3, 3)]] = Q(-1)                  # t E^B_30 E^C_30
    # vacuum coupling at t = 0 (for the field control)
    vac_moves = any(j == vac and i != vac and not v.iszero() for (i, j), v in H.items())
    # component reached from the sources by J moves
    adj = {}
    for (i, j), v in H.items():
        if not v.iszero():
            adj.setdefault(j, set()).add(i)
    seen = set(src)
    stack = list(src)
    while stack:
        u = stack.pop()
        for v2 in adj.get(u, ()):
            if v2 not in seen and v2 != vac:
                seen.add(v2)
                stack.append(v2)
    occ = sorted(seen)
    pos = {s: n for n, s in enumerate(occ)}
    n = len(occ)
    Amat = [[Q(0)] * n for _ in range(n)]
    for s in occ:
        A, B, C = MST[s]
        Amat[pos[s]][pos[s]] = Q(4 * ((A != 0) + (B != 0) + (C != 0)))
    for (i, j), v in H.items():
        if i in pos and j in pos:
            Amat[pos[i]][pos[j]] = Amat[pos[i]][pos[j]] + v
    bvec = [src.get(s, Q(0)) for s in occ]
    y = solve(Amat, bvec)
    resp = Q(0)
    for bi, yi in zip(bvec, y):
        resp = resp + bi.conj() * yi
    return resp, n, vac_moves


rW = Fr(2643498741069, 4329404487874)
c0 = Fr(7592881178, 2164702243937)
good, sizes, cnt = 0, set(), {0: 0, 1: 0, 2: 0}
t1 = time.time()
for a, b, c in itertools.product((1, -1), repeat=3):
    for k0, k1, k2, k3 in itertools.product(range(3), repeat=4):
        resp, n, _ = square_resp(k0, k1, k2, k3, a, b, c)
        sizes.add(n)
        lam = (a * k0 + k1 - c * k2 - a * b * k3) % 3
        cnt[lam] += 1
        want = rW - (0 if lam == 0 else 3 * c0)
        good += (resp == Q(want))
check(good == 648 and sizes == {24},
      f"square: -E2/x^2 = r_W - c0(2 - W - W^dag) in {good}/648 lines; occupied states {sizes} (claim 24); phases {cnt}")
print(f"  square lines took {time.time() - t1:.1f} s")

# controls
bad_same = sum(square_resp(k0, k1, k2, k3, 1, 1, 1, 'same')[0] !=
               Q(rW - (0 if (k0 + k1 - k2 - k3) % 3 == 0 else 3 * c0))
               for k0, k1, k2, k3 in itertools.product(range(3), repeat=4))
check(bad_same > 0, f"CONTROL R' = R: {bad_same}/81 lines off the claim (must be > 0)")
_, _, vm = square_resp(0, 0, 0, 0, 1, 1, 1, 'field')
_, _, vm0 = square_resp(0, 0, 0, 0, 1, 1, 1)
check(vm and not vm0, "CONTROL C activation by a field (A467) moves the vacuum at t = 0; the density force does not")
offB = sum(square_resp(k0, k1, k2, k3, 1, 1, 1, 'Balone')[0] !=
           Q(rW - (0 if (k0 + k1 - k2 - k3) % 3 == 0 else 3 * c0))
           for k0, k1, k2, k3 in itertools.product(range(3), repeat=4))
check(offB > 0, f"CONTROL B source without C (A468): {offB}/81 lines off the W-claim (X_3 lost; must be > 0)")

# ---------------------------------------------------------------------------
# 4. K_0 of (9)
# ---------------------------------------------------------------------------
def tri(d, bs):
    n = len(d)
    M = sy.zeros(n, n)
    for i in range(n):
        M[i, i] = d[i]
    for i, bb in enumerate(bs):
        M[i, i + 1] = -bb
        M[i + 1, i] = -bb
    return M


K0 = sy.kronecker_product(tri([4] * 6, [2, 2, 1, 2, 2]), sy.eye(4)) + \
    sy.kronecker_product(sy.eye(6), tri([0, 4, 4, 4], [1, 2, 2]))
detK = K0.det()
l, r = 0 * 4 + 0, 5 * 4 + 3
Kinv = K0.inv()
adj = (Kinv * detK)
check(detK == 1134927410069241856, f"det K_0 = {detK}")
check(adj[l, l] == 514481177451823104 and adj[l, r] == 3980856487051264 and adj[r, r] == 170534443552866304,
      f"adjugate l,r block = {adj[l, l]}, {adj[l, r]}, {adj[r, r]}")
rW0 = Kinv[l, l] + Kinv[r, r] + 2 * Kinv[l, r]
check(sy.Rational(rW0) == sy.Rational(rW.numerator, rW.denominator) and Kinv[l, r] == sy.Rational(c0.numerator, c0.denominator),
      f"from K_0: r_W = {rW0}, c(0) = {Kinv[l, r]}")

# ---------------------------------------------------------------------------
# 5. gap ordering
# ---------------------------------------------------------------------------
d = (9 - math.sqrt(33)) / 2
gap2 = float(c0) * d
check(13 / 8 < d < 163 / 100 and gap2 < 1 / 6 and gap2 < 3 * float(c0),
      f"Delta^[2] J/t^2 = c0 (9 - sqrt33)/2 = {gap2:.10f} < 1/6 and < 3 c0 = {3 * float(c0):.6f}")

print(f"elapsed {time.time() - T0:.1f} s")
print("OVERALL", "PASS" if not FAIL else f"FAIL ({len(FAIL)}): {FAIL}")
sys.exit(1 if FAIL else 0)
