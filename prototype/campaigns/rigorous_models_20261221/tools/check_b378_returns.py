"""Independent exact check of the B378 second-order coefficients.

Subject: B/FLAGSHIP_PHYS12.md Sec. 1 (eqs. (2)-(3), blockade table) and
Sec. 2 (eqs. (4)-(6)).  The occupied blocks are rebuilt from the literal
one-way terms and the blockade table; no Thread B script is imported.

Vertex: in each joint (L, N, H, K) line, the spin-one block
  M = diag(3) - J(f [+:m] + f [m:-] + h.c.),  f = H - iK,
and the source amplitudes (L, 0, iN) give the return -t^2 v^dag M^-1 v.
Square: X_1, Z_0, Z_2, X_3 act on different corners and commute; in their
joint eigenbasis every internal move is a cube-root phase, so each of the
8 x 81 sign-and-trit lines is an exact 8-state problem over Q(omega).

Propositions (exact):
  1. Vertex return: v^dag M^-1 v = 6/5 when G = LNHK = +1 and 2/3 when -1,
     in all 16 lines.
  2. Square return: u^dag S^-1 u = 17/27 when W = 1 and 17/27 - 49/2448
     otherwise, in all 648 lines, W = Z_0^a X_1 Z_2^-c X_3^-ab; so eq. (6).
  3. The occupied square block minus I/2 is positive definite in every
     line (exact leading minors), and the vertex block minus I/2 is (its spectrum is 1, 3, 5).
  4. Gauge covariance: conjugation by G_v sends W_p to W_p at corners 0, 2,
     3 and to W_p^dag at corner 1.
Adverse controls: a collinear field H + K, a missing C-sign blockade rule,
an A detuning of 2J instead of 3J.
Nonclaims: Secs. 3-6 (frames, scalar gas, full gap, E1 = E8), Sec. 7 and
the platform are not re-derived.
"""
import itertools
import sys
import time
from fractions import Fraction as Fr


class Q:
    """a + b*w over Q, w = omega (w^2 = -1 - w), or a + b*i when mode='i'."""
    __slots__ = ("a", "b", "m")

    def __init__(self, a=0, b=0, m="w"):
        self.a, self.b, self.m = Fr(a), Fr(b), m

    def __add__(self, o):
        o = lift(o, self.m)
        return Q(self.a + o.a, self.b + o.b, self.m)

    __radd__ = __add__

    def __neg__(self):
        return Q(-self.a, -self.b, self.m)

    def __sub__(self, o):
        return self + (-lift(o, self.m))

    def __mul__(self, o):
        o = lift(o, self.m)
        if self.m == "w":
            # (a + b w)(c + d w) = ac + (ad + bc) w + bd w^2, w^2 = -1 - w
            a, b, c, d = self.a, self.b, o.a, o.b
            return Q(a * c - b * d, a * d + b * c - b * d, "w")
        a, b, c, d = self.a, self.b, o.a, o.b
        return Q(a * c - b * d, a * d + b * c, "i")

    __rmul__ = __mul__

    def conj(self):
        if self.m == "w":
            # conj(a + b w) = a + b w^2 = (a - b) - b w
            return Q(self.a - self.b, -self.b, "w")
        return Q(self.a, -self.b, "i")

    def norm(self):
        return (self * self.conj()).a

    def inv(self):
        n = self.norm()
        c = self.conj()
        return Q(c.a / n, c.b / n, self.m)

    def __truediv__(self, o):
        return self * lift(o, self.m).inv()

    def iszero(self):
        return self.a == 0 and self.b == 0

    def __eq__(self, o):
        return (self - lift(o, self.m)).iszero()


def lift(x, m):
    return x if isinstance(x, Q) else Q(x, 0, m)


def wpow(k):
    k %= 3
    return [Q(1), Q(0, 1), Q(-1, -1)][k]


def solve(A, b):
    """Exact Gaussian elimination; returns x with A x = b."""
    n = len(A)
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for c in range(n):
        p = next(r for r in range(c, n) if not M[r][c].iszero())
        M[c], M[p] = M[p], M[c]
        inv = M[c][c].inv()
        M[c] = [x * inv for x in M[c]]
        for r in range(n):
            if r != c and not M[r][c].iszero():
                f = M[r][c]
                M[r] = [x - f * y for x, y in zip(M[r], M[c])]
    return [M[i][n] for i in range(n)]


def leading_minors_positive(A):
    """Hermitian A: all leading pivots of LDL^dag are positive rationals."""
    n = len(A)
    M = [row[:] for row in A]
    for c in range(n):
        piv = M[c][c]
        if piv.b != 0 or piv.a <= 0:
            return False
        for r in range(c + 1, n):
            f = M[r][c] / piv
            M[r] = [x - f * y for x, y in zip(M[r], M[c])]
    return True


# ------------------------------------------------------------- vertex
def vertex_block(L, N, H, K, J=1, collinear=False):
    m = "i"
    f = Q(H, K, m) if collinear else Q(H, -K, m)   # f = H - iK  (or H + K real)
    if collinear:
        f = Q(H + K, 0, m)
    z = Q(0, 0, m)
    M = [[Q(3 * J, 0, m), -f * J, z],
         [-f.conj() * J, Q(3 * J, 0, m), -f * J],
         [z, -f.conj() * J, Q(3 * J, 0, m)]]
    v = [Q(L, 0, m), z, Q(0, N, m)]   # (L, 0, iN)
    return M, v


def vertex_check(collinear=False):
    bad = 0
    pos = True
    for L, N, H, K in itertools.product((1, -1), repeat=4):
        M, v = vertex_block(L, N, H, K, collinear=collinear)
        y = solve(M, v)
        r = sum((vi.conj() * yi for vi, yi in zip(v, y)), Q(0, 0, "i"))
        G = L * N * H * K
        want = Fr(6, 5) if G == 1 else Fr(2, 3)
        if not (r.b == 0 and r.a == want):
            bad += 1
        Mm = [[M[i][j] - (Q(Fr(1, 2), 0, "i") if i == j else Q(0, 0, "i")) for j in range(3)]
              for i in range(3)]
        pos &= leading_minors_positive(Mm)
    return bad, pos


# ------------------------------------------------------------- square
def square_words(a, b, c, rules_ok=True):
    """Legal occupied (A, B, C) words from the blockade table."""
    A_lv = ["0", "e", 1, -1]
    C_lv = ["0", "f", 1, -1]
    words = []
    for A_, B_, C_ in itertools.product(A_lv, A_lv, C_lv):
        nA, nB = A_ != "0", B_ != "0"
        if not (nA or nB or C_ != "0"):
            continue  # empty = vacuum, not in the occupied block
        if nA and nB:
            continue                      # n_A = 1 -> B = 0
        if C_ == "f" and not nA:
            continue                      # C = f -> n_A = 1
        if C_ in (1, -1) and not nB:
            continue                      # C = sigma -> n_B = 1
        if A_ in (1, -1) and A_ != a:
            continue                      # A = sigma -> a = sigma
        if B_ in (1, -1) and B_ != c:
            continue                      # B = sigma -> c = sigma
        if rules_ok and C_ in (1, -1) and C_ != a * b:
            continue                      # C = sigma -> ab = sigma
        words.append((A_, B_, C_))
    return words


def square_block(a, b, c, ph, detA=3, rules_ok=True):
    """Occupied block H0 (J = 1) and source vector u for one line.

    ph = (z0, x1, z2, x3): eigenvalue exponents of Z_0, X_1, Z_2, X_3.
    Internal one-way terms Y (H contains -(Y + Y^dag)):
      [e:0]_B [0:e]_A ; [0:f]_C X_1 ; [e:s]_A Z_0^s ; [s:e]_B Z_2^-s ;
      [s:0]_C X_3^-s.
    Sources t: [s:0]_A [f:0]_C and [s:0]_B [t:0]_C.
    """
    z0, x1, z2, x3 = ph
    words = square_words(a, b, c, rules_ok)
    idx = {w: i for i, w in enumerate(words)}
    n = len(words)
    Hm = [[Q(0) for _ in range(n)] for _ in range(n)]
    for w in words:
        A_, B_, C_ = w
        Hm[idx[w]][idx[w]] = Q(detA * (A_ != "0") + 3 * (B_ != "0") + (C_ != "0"))

    def add(src, dst, amp):
        if src in idx and dst in idx:
            Hm[idx[dst]][idx[src]] = Hm[idx[dst]][idx[src]] - amp
            Hm[idx[src]][idx[dst]] = Hm[idx[src]][idx[dst]] - amp.conj()
    for w in words:
        A_, B_, C_ = w
        if A_ == "e" and B_ == "0":                       # [e:0]_B [0:e]_A
            add(w, ("0", "e", C_), Q(1))
        if C_ == "f":                                     # [0:f]_C X_1
            add(w, (A_, B_, "0"), wpow(x1))
        if A_ in (1, -1):                                 # [e:s]_A Z_0^s
            add(w, ("e", B_, C_), wpow(z0 * A_))
        if B_ == "e":                                     # [s:e]_B Z_2^-s
            for s in (1, -1):
                add(w, (A_, s, C_), wpow(-z2 * s))
        if C_ == "0":                                     # [s:0]_C X_3^-s
            for s in (1, -1):
                add(w, (A_, B_, s), wpow(-x3 * s))
    u = [Q(0) for _ in range(n)]
    for s in (1, -1):
        if (s, "0", "f") in idx:
            u[idx[(s, "0", "f")]] = u[idx[(s, "0", "f")]] + Q(1)
        for tt in (1, -1):
            if ("0", s, tt) in idx:
                u[idx[("0", s, tt)]] = u[idx[("0", s, tt)]] + Q(1)
    return Hm, u


def square_check(detA=3, rules_ok=True):
    bad = 0
    pos = True
    nonfunc = 0
    for a, b, c in itertools.product((1, -1), repeat=3):
        seen = {}
        for ph in itertools.product(range(3), repeat=4):
            Hm, u = square_block(a, b, c, ph, detA, rules_ok)
            y = solve(Hm, u)
            r = sum((ui.conj() * yi for ui, yi in zip(u, y)), Q(0))
            z0, x1, z2, x3 = ph
            wexp = (a * z0 + x1 - c * z2 - a * b * x3) % 3
            want = Fr(17, 27) if wexp == 0 else Fr(17, 27) - Fr(49, 2448)
            if not (r.b == 0 and r.a == want):
                bad += 1
            key = wexp
            val = (r.a, r.b)
            if key in seen and seen[key] != val:
                nonfunc += 1
            seen.setdefault(key, val)
            n = len(Hm)
            Hh = [[Hm[i][j] - (Q(Fr(1, 2)) if i == j else Q(0)) for j in range(n)]
                  for i in range(n)]
            pos &= leading_minors_positive(Hh)
    return bad, pos, nonfunc


# ------------------------------------------------------------- gauge
def gauge_check():
    """W = Z_0^a X_1 Z_2^-c X_3^-ab as exponent data; G_v at each corner.

    Conjugation by G_v: L = D_v inverts the trit operator at v; N flips the
    two outgoing signs at v; H, K flip the incoming horizontal/vertical signs.
    Sign atoms: a = s_x(0), b = s_y(0), c = s_y(1).  Corner k sits at
    0:(0,0) 1:(1,0) 2:(1,1) 3:(0,1); s_x(v) is the edge v -> v+x, s_y(v) the
    edge v -> v+y.
    """
    pos = {0: (0, 0), 1: (1, 0), 2: (1, 1), 3: (0, 1)}
    signs = {"a": ("x", (0, 0)), "b": ("y", (0, 0)), "c": ("y", (1, 0))}
    results = {}
    for k, v in pos.items():
        flipped = set()
        flipped |= {("x", v), ("y", v)}                     # N
        flipped.add(("x", (v[0] - 1, v[1])))                # H
        flipped.add(("y", (v[0], v[1] - 1)))                # K
        out = {}
        for sa, sb, sc in itertools.product((1, -1), repeat=3):
            val = {"a": sa, "b": sb, "c": sc}
            new = {nm: (-val[nm] if signs[nm] in flipped else val[nm]) for nm in val}
            # exponents (corner0 Z, corner1 X, corner2 Z, corner3 X)
            e_old = (val["a"], 1, -val["c"], -val["a"] * val["b"])
            e_new = [new["a"], 1, -new["c"], -new["a"] * new["b"]]
            e_new[k] = -e_new[k]                             # D_v inverts
            e_new = tuple(e_new)
            if e_new == e_old:
                out[(sa, sb, sc)] = "W"
            elif e_new == tuple(-x for x in e_old):
                out[(sa, sb, sc)] = "Wdag"
            else:
                out[(sa, sb, sc)] = "other"
        results[k] = set(out.values())
    return results


def main():
    t0 = time.time()
    ok = True
    lines = []

    def log(s):
        print(s, flush=True)
        lines.append(s)
    vb, vpos = vertex_check()
    log(f"[1] vertex return in 16 (L,N,H,K) lines: {16 - vb}/16 equal 6/5 (G=+1) or "
        f"2/3 (G=-1); M - I/2 positive definite in every line (spectrum 1, 3, 5): {vpos}")
    ok &= vb == 0 and vpos
    sb, spos, nf = square_check()
    log(f"[2] square return in 8 x 81 = 648 lines: {648 - sb}/648 equal 17/27 (W=1) "
        f"or 17/27 - 49/2448; depends on W only: {nf == 0}")
    log(f"[3] occupied square block minus I/2 positive definite in every line: {spos}")
    ok &= sb == 0 and spos and nf == 0
    g = gauge_check()
    gk = {k: sorted(v) for k, v in g.items()}
    gauge_ok = g[0] == {"W"} and g[1] == {"Wdag"} and g[2] == {"W"} and g[3] == {"W"}
    log(f"[4] conjugation by G_v at corners 0..3: {gk}: {gauge_ok}")
    ok &= gauge_ok
    cb, _ = vertex_check(collinear=True)
    rb, _, rnf = square_check(rules_ok=False)
    db, _, _ = square_check(detA=2)
    log(f"[C] controls: collinear field -> {cb}/16 vertex lines wrong; missing C-sign "
        f"rule -> {rb}/648 square lines wrong; A detuning 2J -> {db}/648 wrong")
    ok &= cb > 0 and rb > 0 and db > 0
    log("[F] cell: T (trit), S (two sign bits, 4), F (singlet + spin one, 4), A, B, C "
        "(4 each) = 6 atoms, <= 4 levels; strengths J, 3J, t; detunings, resonant "
        "flip-flop exchange, pair creation, level-selective blockade")
    log(f"RESULT {'PASS' if ok else 'FAIL'}  elapsed {time.time() - t0:.1f} s")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
