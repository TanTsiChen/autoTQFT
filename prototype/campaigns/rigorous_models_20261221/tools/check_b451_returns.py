"""Independent check of the B451 (and B449) second-order data.

Subject: B/FLAGSHIP_PHYS16.md Sec. 1 (clock matrices, kinetic zeros and the
selector table, eqs. (3)-(4)), Sec. 2 (electric response, exchange
responses, eq. (7)) and Sec. 3 (commutator (8), bound (9), G_v action).
Everything is rebuilt from the text; no Thread B script or data is used.

Propositions:
  1. Clock: X^2 = (-1)^w, Z^2 = (-1)^u, ZX = iXZ, L X L = X^dag,
     L Z L = Z^dag; the clock vectors are orthonormal, X shifts j, Z gives
     i^j, L sends j to -j; Z and X have spectrum {1, i, -1, -i}.
  2. Vertex (16 lines of commuting L, N, H, K = +-1): the literal F block
     gives -E2/x^2 = (14 + 4G)/15 with G = L N H K.
  3. Square, mixed array (B450-452 selector table; B451 with V = 0 and
     B452 with V = 2J), literal legal graph from the one-way terms of (3)
     and the selector table in all 8 x 4^4 = 2048 sign and clock-eigenphase
     lines: 14 occupied words (B451), and
     -E2/x^2 = r_W - c_W |1 - lambda|^2, r_W = 454/637, c_W = 1/91,
     lambda the eigenphase of W_p = Z_0^a X_1 Z_2^-c X_3^-ab.
     det(S0 + z) = z^6 + 20 z^5 + 160 z^4 + 652 z^3 + 1416 z^2 + 1535 z + 637.
  4. Square, pair array (B449 table): r_W = 17/27, c_W = 49/7344.
  5. Commutator: W_p W_q = B_p W_q W_p for q above p (B_p = abcd);
     horizontal and diagonal neighbours commute.
  6. Column of three squares with one negative horizontal edge between the
     first two: min spec sum_j (1 - W_j)^dag (1 - W_j) = 6 - 2 sqrt 5; flat
     column gives 0.
  7. G_v = L N H K maps W_p to W_p^dag when v is corner 1 of p and to W_p at
     the other three corners, for every sign word.
Adverse controls: transfer sign +J; dropping "C excited requires A occupied"
(vacuum no longer an eigenvector at t = 0, B446); source i N replaced by N;
flat column; G_v without L.
Nonclaims: Secs. 4-6 (full-space comparison, vacancy estimates, the
finite-drive gap bounds, E1 = E22, the D4 category map, the path) are not
re-derived.
"""
import itertools
import math
import sys
import time
from fractions import Fraction as Fr

import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla
import sympy as sy

T0 = time.time()
FAIL = []


def check(cond, msg):
    print(("PASS " if cond else "FAIL ") + msg)
    if not cond:
        FAIL.append(msg)


# ---------------------------------------------------------------------------
# Exact Gaussian rationals
# ---------------------------------------------------------------------------
class G:
    __slots__ = ("re", "im")

    def __init__(self, re=0, im=0):
        self.re, self.im = Fr(re), Fr(im)

    def __add__(self, o):
        o = o if isinstance(o, G) else G(o)
        return G(self.re + o.re, self.im + o.im)

    __radd__ = __add__

    def __neg__(self):
        return G(-self.re, -self.im)

    def __sub__(self, o):
        o = o if isinstance(o, G) else G(o)
        return G(self.re - o.re, self.im - o.im)

    def __rsub__(self, o):
        return G(o) - self

    def __mul__(self, o):
        o = o if isinstance(o, G) else G(o)
        return G(self.re * o.re - self.im * o.im, self.re * o.im + self.im * o.re)

    __rmul__ = __mul__

    def conj(self):
        return G(self.re, -self.im)

    def inv(self):
        n = self.re * self.re + self.im * self.im
        return G(self.re / n, -self.im / n)

    def __truediv__(self, o):
        o = o if isinstance(o, G) else G(o)
        return self * o.inv()

    def iszero(self):
        return self.re == 0 and self.im == 0

    def __eq__(self, o):
        o = o if isinstance(o, G) else G(o)
        return self.re == o.re and self.im == o.im

    def __repr__(self):
        return f"({self.re}+{self.im}i)"


I_ = G(0, 1)
PH = [G(1), G(0, 1), G(-1), G(0, -1)]   # i^k


def ipow(k):
    return PH[k % 4]


def solve(A, b):
    """Solve A x = b exactly (A list of lists of G)."""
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
# 1. Clock matrices
# ---------------------------------------------------------------------------
QB = [(u, w) for u in (0, 1) for w in (0, 1)]
QI = {s: k for k, s in enumerate(QB)}
Xc = np.zeros((4, 4), complex)
Zc = np.zeros((4, 4), complex)
Lc = np.zeros((4, 4), complex)
for (u, w) in QB:
    Xc[QI[(1 - u, w)], QI[(u, w)]] = 1j ** w
    Zc[QI[(u, 1 - w)], QI[(u, w)]] = (-1) ** (u * (w + 1))
    Lc[QI[(u, w)], QI[(u, w)]] = (-1) ** (u * w)
ok = (np.allclose(Xc @ Xc, np.diag([(-1) ** w for (u, w) in QB])) and
      np.allclose(Zc @ Zc, np.diag([(-1) ** u for (u, w) in QB])) and
      np.allclose(Zc @ Xc, 1j * Xc @ Zc) and
      np.allclose(Lc @ Xc @ Lc, Xc.conj().T) and np.allclose(Lc @ Zc @ Lc, Zc.conj().T))
check(ok, "clock: X^2 = (-1)^w, Z^2 = (-1)^u, ZX = iXZ, L X L = X^dag, L Z L = Z^dag")
e00, e01 = np.eye(4)[QI[(0, 0)]], np.eye(4)[QI[(0, 1)]]
clk = [np.linalg.matrix_power(Xc, j) @ (e00 + e01) / math.sqrt(2) for j in range(4)]
Cm = np.array(clk).T
ok = np.allclose(Cm.conj().T @ Cm, np.eye(4))
ok &= all(np.allclose(Xc @ clk[j], clk[(j + 1) % 4]) for j in range(4))
ok &= all(np.allclose(Zc @ clk[j], 1j ** j * clk[j]) for j in range(4))
ok &= all(np.allclose(Lc @ clk[j], clk[(-j) % 4]) for j in range(4))
check(ok, "clock vectors orthonormal; X shifts j, Z gives i^j, L sends j to -j")
spec_ok = all(np.allclose(sorted(np.angle(np.linalg.eigvals(Mx)) % (2 * np.pi)),
                          [0, np.pi / 2, np.pi, 3 * np.pi / 2]) for Mx in (Xc, Zc))
check(spec_ok, "X and Z each have spectrum {1, i, -1, -i}")

# ---------------------------------------------------------------------------
# 2. Vertex: F levels (0, +, m, -), cost 3 each.
# ---------------------------------------------------------------------------
def vertex_E2(L, N, Hh, K, iN=True):
    f = G(Hh, -K)                      # H - iK
    # occupied order +, m, -
    M = [[G(3), -f, G(0)], [-f.conj(), G(3), -f], [G(0), -f.conj(), G(3)]]
    b = [G(L), G(0), (I_ * N) if iN else G(N)]
    y = solve(M, b)
    return sum((bi.conj() * yi for bi, yi in zip(b, y)), G(0))


okv, okc = True, False
for L, N, Hh, K in itertools.product((1, -1), repeat=4):
    Gv = L * N * Hh * K
    r = vertex_E2(L, N, Hh, K)
    okv &= (r == G(Fr(14 + 4 * Gv, 15)))
    if not (vertex_E2(L, N, Hh, K, iN=False) == G(Fr(14 + 4 * Gv, 15))):
        okc = True
check(okv, "vertex: -E2/x^2 = (14 + 4G)/15 in all 16 lines, G = L N H K")
check(okc, "CONTROL source N instead of iN breaks (14 + 4G)/15 (must differ)")

# ---------------------------------------------------------------------------
# 3-4. Square: literal legal graph from (3) and the selector table.
# ---------------------------------------------------------------------------
LEVA = [0, 1, -1, 'e']
LEVC_MIX = [0, 1, -1]
LEVC_PAIR = [0, 1, -1, 'f']


def forbidden(st, signs, variant, drop_c_rule=False):
    """Set of forbidden pairs present in marker state st = (A, B, C)."""
    A, B, C = st
    a, b, c = signs
    r = a * b
    bad = set()
    if A in (1, -1) and A != a:
        bad.add(('A', 'sa'))
    if B in (1, -1) and B != c:
        bad.add(('B', 'sc'))
    if C in (1, -1) and C != r:
        bad.add(('C', 'sr'))
    if variant in ('mix', 'B450') and not drop_c_rule and C in (1, -1) and A == 0:
        bad.add(('C', 'A'))
    if variant == 'pair':
        if C == 'f' and A == 0:
            bad.add(('C', 'A'))
        if C in (1, -1) and B == 0:
            bad.add(('C', 'B'))
    if variant in ('pair', 'B450') and A != 0 and B != 0:
        bad.add(('A', 'B'))
    return bad


def touches(bad, changed):
    return any(m in changed for pair in bad for m in pair)


def square_terms(variant, ph):
    """One-way terms: list of (coef, phase, kind, changes) where changes maps
    marker -> (from, to).  kind 't' (weak) or 'J'.  ph = dict of data
    eigenphases as functions of sigma: keys 'Z0', 'Z2', 'X3', 'X1'."""
    T = []
    # Y^0 (J): transfer A e->0, B 0->e
    T.append((1, G(1), 'J', {'A': ('e', 0), 'B': (0, 'e')}))
    for s in (1, -1):
        T.append((1, ph['Z0'](s), 'J', {'A': (s, 'e')}))          # [e:s]_A Z_0^s
        T.append((1, ph['Z2'](-s), 'J', {'B': ('e', s)}))         # [s:e]_B Z_2^-s
    if variant in ('mix', 'B450'):
        for tau in (1, -1):
            T.append((1, ph['X3'](-tau), 'J', {'C': (tau, 0)}))   # [0:tau]_C X_3^-tau
        for s in (1, -1):
            for tau in (1, -1):
                T.append((1, G(1), 't', {'A': (0, s), 'C': (0, tau)}))
            T.append((1, ph['X1'](-1), 't', {'B': (0, s)}))       # [s:0]_B X_1^-1
    else:  # pair (B449)
        T.append((1, ph['X1'](1), 'J', {'C': ('f', 0)}))          # [0:f]_C X_1
        for tau in (1, -1):
            T.append((1, ph['X3'](-tau), 'J', {'C': (0, tau)}))   # [tau:0]_C X_3^-tau
        for s in (1, -1):
            T.append((1, G(1), 't', {'A': (0, s), 'C': (0, 'f')}))
            for tau in (1, -1):
                T.append((1, G(1), 't', {'B': (0, s), 'C': (0, tau)}))
    return T


def build_square(variant, signs, ph, v0=0, transfer_sign=1, drop_c_rule=False):
    levC = LEVC_PAIR if variant == 'pair' else LEVC_MIX
    states = [(A, B, C) for A in LEVA for B in LEVA for C in levC]
    idx = {s: k for k, s in enumerate(states)}
    terms = square_terms(variant, ph)
    H = {}
    pos = {'A': 0, 'B': 1, 'C': 2}
    for st in states:
        for (coef, phase, kind, ch) in terms:
            if any(st[pos[m]] != fr for m, (fr, to) in ch.items()):
                continue
            new = list(st)
            for m, (fr, to) in ch.items():
                new[pos[m]] = to
            new = tuple(new)
            changed = set(ch)
            if touches(forbidden(st, signs, variant, drop_c_rule), changed) or \
               touches(forbidden(new, signs, variant, drop_c_rule), changed):
                continue
            sgn = transfer_sign if (kind == 'J' and 'B' in ch and 'A' in ch) else 1
            amp = -(phase * coef) * sgn          # H = diag - (Y + Y^dag)
            H.setdefault(kind, {})
            H[kind][(idx[new], idx[st])] = H[kind].get((idx[new], idx[st]), G(0)) + amp
            H[kind][(idx[st], idx[new])] = H[kind].get((idx[st], idx[new]), G(0)) + amp.conj()
    diag = {}
    for st in states:
        A, B, C = st
        nA, nB, nC = int(A != 0), int(B != 0), int(C != 0)
        diag[idx[st]] = 3 * (nA + nB) + nC + v0 * nA * nB
    return states, idx, diag, H.get('J', {}), H.get('t', {})


def reachable(states, idx, Hall, start):
    seen, stack = {start}, [start]
    adj = {}
    for (i, j), v in Hall.items():
        if not v.iszero():
            adj.setdefault(j, set()).add(i)
    while stack:
        k = stack.pop()
        for k2 in adj.get(k, ()):
            if k2 not in seen:
                seen.add(k2)
                stack.append(k2)
    return seen


def square_E2(variant, signs, ph, v0=0, transfer_sign=1):
    states, idx, diag, HJ, Ht = build_square(variant, signs, ph, v0, transfer_sign)
    vac = idx[(0, 0, 0)]
    allH = dict(HJ)
    for k, v in Ht.items():
        allH[k] = allH.get(k, G(0)) + v
    comp = sorted(reachable(states, idx, allH, vac))
    occ = [k for k in comp if k != vac]
    pos = {k: n for n, k in enumerate(occ)}
    n = len(occ)
    A = [[G(0)] * n for _ in range(n)]
    for k in occ:
        A[pos[k]][pos[k]] = G(diag[k])
    for (i, j), v in HJ.items():
        if i in pos and j in pos:
            A[pos[i]][pos[j]] = A[pos[i]][pos[j]] + v
    b = [Ht.get((k, vac), G(0)) for k in occ]
    y = solve(A, b)
    resp = sum((bi.conj() * yi for bi, yi in zip(b, y)), G(0))
    return resp, n, (A, occ, states)


def phases(z0, x1, z2, x3):
    return {'Z0': lambda s: ipow(z0 * s), 'Z2': lambda s: ipow(z2 * s),
            'X3': lambda s: ipow(x3 * s), 'X1': lambda s: ipow(x1 * s)}


def lam(z0, x1, z2, x3, a, b, c):
    return ipow(z0 * a + x1 - z2 * c - x3 * a * b)


def run_square(variant, rW, cW, v0=0, transfer_sign=1):
    good, nwords = 0, set()
    for a, b, c in itertools.product((1, -1), repeat=3):
        for z0, x1, z2, x3 in itertools.product(range(4), repeat=4):
            resp, n, _ = square_E2(variant, (a, b, c), phases(z0, x1, z2, x3), v0, transfer_sign)
            nwords.add(n)
            l = lam(z0, x1, z2, x3, a, b, c)
            d = G(1) - l
            mod2 = (d * d.conj()).re
            if resp == G(rW - cW * mod2):
                good += 1
    return good, nwords


g1, nw1 = run_square('mix', Fr(454, 637), Fr(1, 91), v0=0)
check(g1 == 2048 and nw1 == {14},
      f"B451 square: -E2/x^2 = 454/637 - (1/91)|1 - lambda|^2 in {g1}/2048 lines; occupied words {nw1} (claim 14)")
g2, nw2 = run_square('mix', Fr(454, 637), Fr(1, 91), v0=2)
check(g2 == 2048, f"B452 (V = 2J): same response in {g2}/2048 lines")
g3, nw3 = run_square('B450', Fr(454, 637), Fr(1, 91), v0=0)
check(g3 == 2048 and nw3 == {6}, f"B450 (A,B exclusive): same response in {g3}/2048 lines; words {nw3} (claim 6)")
g4, nw4 = run_square('pair', Fr(17, 27), Fr(49, 7344), v0=0)
check(g4 == 2048, f"B449 pair array: -E2/x^2 = 17/27 - (49/7344)|1 - lambda|^2 in {g4}/2048 lines; words {nw4}")
gc, _ = run_square('mix', Fr(454, 637), Fr(1, 91), v0=0, transfer_sign=-1)
check(gc == 0 or gc < 2048, f"CONTROL transfer sign +J: claim holds in only {gc}/2048 lines (must be < 2048)")

# determinant of the 6-word core (single-side words of B451) as a polynomial
resp, n, (A, occ, states) = square_E2('mix', (1, 1, 1), phases(0, 0, 0, 0))
core = [k for k in range(len(occ)) if not (states[occ[k]][0] != 0 and states[occ[k]][1] != 0)]
z = sy.Symbol('z')
S0 = sy.Matrix(len(core), len(core), lambda i, j: sy.Rational(A[core[i]][core[j]].re) + sy.I * sy.Rational(A[core[i]][core[j]].im))
poly = sy.expand((S0 + z * sy.eye(len(core))).det())
target = z**6 + 20*z**5 + 160*z**4 + 652*z**3 + 1416*z**2 + 1535*z + 637
check(len(core) == 6 and sy.simplify(poly - target) == 0, f"det(S0 + z) = {poly}")

# control B446: drop "C requires A" -> vacuum couples at t = 0
states, idx, diag, HJ, Ht = build_square('mix', (1, 1, 1), phases(0, 0, 0, 0), drop_c_rule=True)
vac = idx[(0, 0, 0)]
leak = any(j == vac and i != vac and not v.iszero() for (i, j), v in HJ.items())
states2, idx2, diag2, HJ2, Ht2 = build_square('mix', (1, 1, 1), phases(0, 0, 0, 0))
leak2 = any(j == idx2[(0, 0, 0)] and i != j and not v.iszero() for (i, j), v in HJ2.items())
check(leak and not leak2, "CONTROL without 'C excited requires A' the J part moves the vacuum (B446); with it, it does not")

# ---------------------------------------------------------------------------
# 5. Commutators of neighbouring words on shared clocks
# ---------------------------------------------------------------------------
def mp(M, e):
    return np.linalg.matrix_power(M, e % 4)


ok = True
for a, b, c, d in itertools.product((1, -1), repeat=4):
    # q above p: shared v+y (p: X^-ab, q: Z^d) and v+x+y (p: Z^-c, q: X)
    Wp = np.kron(mp(Xc, -a * b), mp(Zc, -c))
    Wq = np.kron(mp(Zc, d), Xc)
    ok &= np.allclose(Wp @ Wq, (a * b * c * d) * (Wq @ Wp))
check(ok, "vertical neighbours: W_p W_q = (abcd) W_q W_p on the shared clocks, all 16 sign words")
ok = True
for a2, b2 in itertools.product((1, -1), repeat=2):
    c = b2  # s_y at v+x is b of the right square
    Wp = np.kron(Xc, mp(Zc, -c))               # p at v+x (corner 1) and v+x+y (corner 2)
    Wr = np.kron(mp(Zc, a2), mp(Xc, -a2 * b2))  # right square corners 0 and 3
    ok &= np.allclose(Wp @ Wr, Wr @ Wp)
check(ok, "horizontal neighbours commute (phases cancel across a vertical side)")

# ---------------------------------------------------------------------------
# 6. Three-square column, 8 clocks (65536 states)
# ---------------------------------------------------------------------------
TR = [(x, y) for y in range(4) for x in range(2)]


def clock_op(ops):
    M = sp.identity(1, format='csr', dtype=complex)
    for t in TR:
        M = sp.kron(M, sp.csr_matrix(ops.get(t, np.eye(4))), format='csr')
    return M


def W_op(p, sx, sy_):
    x, y = p
    a, b, c = sx[(x, y)], sy_[(x, y)], sy_[(x + 1, y)]
    return clock_op({(x, y): mp(Zc, a), (x + 1, y): Xc, (x + 1, y + 1): mp(Zc, -c),
                     (x, y + 1): mp(Xc, -a * b)})


def min_loss(sx, sy_):
    Id = sp.identity(4 ** len(TR), format='csr', dtype=complex)
    S = None
    for p in [(0, 0), (0, 1), (0, 2)]:
        W = W_op(p, sx, sy_)
        term = (Id - W).conj().T @ (Id - W)
        S = term if S is None else S + term
    vals = spla.eigsh(S, k=2, which='SA', return_eigenvectors=False, tol=1e-12)
    return min(vals.real)


sx = {(x, y): 1 for x in range(2) for y in range(4)}
sy_ = {(x, y): 1 for x in range(2) for y in range(4)}
sxc = dict(sx)
sxc[(0, 1)] = -1
m1 = min_loss(sxc, sy_)
check(abs(m1 - (6 - 2 * math.sqrt(5))) < 1e-8, f"curved column: min loss {m1:.12f}, 6 - 2 sqrt5 = {6 - 2 * math.sqrt(5):.12f}")
m0 = min_loss(sx, sy_)
check(abs(m0) < 1e-8, f"CONTROL flat column: min loss {m0:.2e} (must be 0)")

# ---------------------------------------------------------------------------
# 7. G_v action on W_p for the four squares at v
# ---------------------------------------------------------------------------
def local_W_and_G(p, corner_of_v, a, b, c, dropL=False):
    """Restrict to the clock at v and the bits read by W_p that G_v flips.
    Returns whether G W G^dag equals W (or W^dag at corner 1)."""
    # bit values seen by W after G (flips): G flips s_x(v), s_y(v), s_x(v-x), s_y(v-y)
    # W_p reads a = s_x(p), b = s_y(p), c = s_y(p+x).
    # Positions of p relative to v: corner 0: p = v; 1: p = v - x; 2: p = v - x - y; 3: p = v - y.
    flips = {0: ('a', 'b'), 1: ('a', 'c'), 2: ('c',), 3: ('b',)}[corner_of_v]
    a2 = -a if 'a' in flips else a
    b2 = -b if 'b' in flips else b
    c2 = -c if 'c' in flips else c
    # clock factors of W_p at each corner (exponent, axis)
    def factors(a, b, c):
        return [mp(Zc, a), Xc, mp(Zc, -c), mp(Xc, -a * b)]
    f_before = factors(a, b, c)
    f_after = factors(a2, b2, c2)          # W with flipped bits
    Lm = np.eye(4) if dropL else Lc
    # G W G^dag = (L at corner_of_v) W(flipped bits) (L at corner_of_v)
    W_conj = []
    for k in range(4):
        M = f_after[k]
        if k == corner_of_v:
            M = Lm @ M @ Lm
        W_conj.append(M)
    Wb = f_before
    def kron4(fs):
        out = np.eye(1)
        for M in fs:
            out = np.kron(out, M)
        return out
    lhs, w0 = kron4(W_conj), kron4(Wb)
    want = w0.conj().T if corner_of_v == 1 else w0
    return np.allclose(lhs, want)


okg, badL = True, 0
for corner in range(4):
    for a, b, c in itertools.product((1, -1), repeat=3):
        okg &= local_W_and_G(None, corner, a, b, c)
        badL += not local_W_and_G(None, corner, a, b, c, dropL=True)
check(okg, "G_v W_p G_v^dag = W_p^dag at corner 1 and W_p at corners 0, 2, 3, all sign words")
check(badL > 0, f"CONTROL G_v without L: {badL} (corner, sign) cases fail (must be > 0)")

print(f"elapsed {time.time() - T0:.1f} s")
print("OVERALL", "PASS" if not FAIL else f"FAIL ({len(FAIL)}): {FAIL}")
sys.exit(1 if FAIL else 0)
