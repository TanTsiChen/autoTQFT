"""Independent exact check of the C366 fourth-order coefficients.

Subject: C/FLAGSHIP_PHYS13.md Sec. 1 (eqs. (2)-(4), blockade) and Sec. 3
(eqs. (6)-(8)).  The square and vertex blocks are rebuilt from the literal
one-way terms; no Thread C script is imported.  X_1, Z_0, Z_2, X_3 act on
different trits and commute, so in their joint eigenbasis each of the
8 sign x 81 trit lines is an exact 18-word problem over Q(omega).

With H = H0 - x(V + V^dag) (units J), vacuum P, reduced inverse R:
  E2 = -<V R V>,  E3 = <V R V R V>,
  E4 = -<V R V R V R V> + <V R^2 V><V R V>   (since <V> = 0).
Propositions (exact):
  1. Square: E2 = -13/6, E3 = 0, beta = <V R^2 V> = 47/36 in every line;
     E4 = 827/864 when W = 1 and 827/864 + 15/112 otherwise (kappa = 1),
     W = Z_0^a X_1 Z_2^-c X_3^-ab; and E4 = u4(kappa) + 3 tau(kappa)[W != 1]
     with u4, tau of eq. (6) at kappa = 1/2, 3/4.
  2. Vertex (D = 2): E2 = -1, beta = 1/2, E4 = (1 - G)/4 in all 16 lines.
  3. Pair folds 611/108, 43/18, 1 and the per-cell constant 20587/864 of (8).
  4. The degree sums 144 and 48 over the 648 physical assignments.
Adverse controls: kappa = 0 (no conversion); forbidding B = f without A;
C detuning 1 instead of 2.
Nonclaims: Secs. 4-7 (full-space comparison, E1 = E8, the gap, the path),
the softened variants and the platform are not re-derived.
"""
import itertools
import sys
import time
from fractions import Fraction as Fr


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
        return self + (-o)

    def __mul__(self, o):
        o = o if isinstance(o, Q) else Q(o)
        a, b, c, d = self.a, self.b, o.a, o.b
        return Q(a * c - b * d, a * d + b * c - b * d)

    __rmul__ = __mul__

    def conj(self):
        return Q(self.a - self.b, -self.b)

    def inv(self):
        n = (self * self.conj()).a
        c = self.conj()
        return Q(c.a / n, c.b / n)

    def __truediv__(self, o):
        return self * (o if isinstance(o, Q) else Q(o)).inv()

    def iszero(self):
        return self.a == 0 and self.b == 0

    def real(self):
        assert self.b == 0, (self.a, self.b)
        return self.a


def wpow(k):
    return [Q(1), Q(0, 1), Q(-1, -1)][k % 3]


def solve(A, b):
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


def matvec(M, v):
    return [sum((M[i][j] * v[j] for j in range(len(v)) if not M[i][j].iszero()), Q())
            for i in range(len(M))]


def dot(u, v):
    return sum((ui.conj() * vi for ui, vi in zip(u, v)), Q())


def series(words, H0, V, vac):
    """Exact E2, E3, E4 and beta for one vacuum line."""
    idx = {w: i for i, w in enumerate(words)}
    q = [i for i, w in enumerate(words) if w != vac]
    n = len(words)
    Hq = [[H0[i][j] for j in q] for i in q]

    def R(vec):  # reduced inverse on the complement of the vacuum
        sol = solve(Hq, [vec[i] for i in q])
        out = [Q() for _ in range(n)]
        for k, i in enumerate(q):
            out[i] = sol[k]
        return out

    e0 = [Q() for _ in range(n)]
    e0[idx[vac]] = Q(1)
    Vv = matvec(V, e0)
    y1 = R(Vv)
    a2 = dot(Vv, y1)                     # <V R V>
    beta = dot(y1, y1)                   # <V R^2 V>
    z = matvec(V, y1)
    z[idx[vac]] = Q()
    y2 = R(z)
    a3 = dot(y1, matvec(V, y1))          # <V R V R V>
    a4 = dot(y1, matvec(V, y2))          # <V R V R V R V>
    E2 = -a2.real()
    E3 = a3.real()
    E4 = -a4.real() + beta.real() * a2.real()
    return E2, E3, E4, beta.real()


# ---------------------------------------------------------------- square
def square_line(a, b, c, ph, kappa=Fr(1), det=(2, 2, 2), no_lone_f=False):
    i, j, k, l = ph
    r = a * b
    Al, Bl, Cl = ["0", a, "e"], ["0", c, "f"], ["0", r]
    words = [w for w in itertools.product(Al, Bl, Cl)
             if not (no_lone_f and w[1] == "f" and w[0] == "0")]
    idx = {w: n for n, w in enumerate(words)}
    n = len(words)
    H0 = [[Q() for _ in range(n)] for _ in range(n)]
    V = [[Q() for _ in range(n)] for _ in range(n)]
    for w in words:
        H0[idx[w]][idx[w]] = Q(det[0] * (w[0] != "0") + det[1] * (w[1] != "0")
                              + det[2] * (w[2] != "0"))

    def link(M, src, dst, amp):
        if src in idx and dst in idx:
            M[idx[dst]][idx[src]] = M[idx[dst]][idx[src]] + amp
            M[idx[src]][idx[dst]] = M[idx[src]][idx[dst]] + amp.conj()
    for w in words:
        A_, B_, C_ = w
        # strong: J E^B_{0f} E^C_{s0}  (B: f -> 0, C: 0 -> s), H has -(Y + Y^dag)
        if B_ == "f" and C_ == "0":
            link(H0, w, (A_, "0", r), Q(-1))
        # strong: kappa J E^A_{e s} E^B_{f t}  (A: s -> e, B: t -> f)
        if A_ == a and B_ == c and kappa:
            link(H0, w, ("e", "f", C_), Q(-kappa))
        # weak (V; H has -x(V + V^dag)):
        if A_ == "0":
            link(V, w, ("e", B_, C_), wpow(-j))        # E^A_{e0} X_1^-1
            link(V, w, (a, B_, C_), wpow(a * i))       # E^A_{s0} Z_0^s, s = a
        if B_ == "0":
            link(V, w, (A_, c, C_), wpow(-c * k))      # E^B_{s0} Z_2^-s, s = c
        if C_ == "0":
            link(V, w, (A_, B_, r), wpow(r * l))       # E^C_{s0} X_3^s, s = r
    return series(words, H0, V, ("0", "0", "0"))


def u4(k):
    return Fr(6945 - 540 * k - 616 * k * k) / (432 * (15 - k * k))


def tau(k):
    return Fr(5) * k / (8 * (15 - k * k))


def square_check(kappa=Fr(1), det=(2, 2, 2), no_lone_f=False, target=None):
    target = kappa if target is None else target
    bad = 0
    stats = set()
    for a, b, c in itertools.product((1, -1), repeat=3):
        for ph in itertools.product(range(3), repeat=4):
            E2, E3, E4, beta = square_line(a, b, c, ph, kappa, det, no_lone_f)
            i, j, k, l = ph
            wexp = (a * i + j - c * k - a * b * l) % 3
            want4 = u4(target) + (3 * tau(target) if wexp else 0)
            stats.add((E2, E3, beta))
            if not (E2 == Fr(-13, 6) and E3 == 0 and beta == Fr(47, 36) and E4 == want4):
                bad += 1
    return bad, stats


# ---------------------------------------------------------------- vertex
def vertex_check(D=2):
    bad = 0
    for L, N, H, K in itertools.product((1, -1), repeat=4):
        words = ["0", "x", "y", "z"]
        idx = {w: n for n, w in enumerate(words)}
        H0 = [[Q(D if (p == q and p != "0") else 0) for q in words] for p in words]
        V = [[Q() for _ in words] for _ in words]

        def link(src, dst, amp):
            V[idx[dst]][idx[src]] = V[idx[dst]][idx[src]] + amp
            V[idx[src]][idx[dst]] = V[idx[src]][idx[dst]] + amp.conj()
        link("0", "x", Q(L))     # E_{x0} L
        link("0", "y", Q(N))     # E_{y0} N
        link("x", "z", Q(H))     # E_{zx} H
        link("y", "z", Q(K))     # E_{zy} K
        E2, E3, E4, beta = series(words, H0, V, "0")
        G = L * N * H * K
        if not (E2 == Fr(-2, D) and E3 == 0 and beta == Fr(2, D * D)
                and E4 == Fr(2 * (1 - G), D ** 3)):
            bad += 1
    return bad


def main():
    t0 = time.time()
    ok = True

    def log(s):
        print(s, flush=True)
    bad, st = square_check()
    log(f"[1] square, kappa = 1: {648 - bad}/648 lines give E2 = -13/6, E3 = 0, "
        f"beta = 47/36, E4 = 827/864 + (15/112)[W != 1]; (E2, E3, beta) values seen: "
        f"{sorted(st)}")
    ok &= bad == 0 and u4(Fr(1)) == Fr(827, 864) and 3 * tau(Fr(1)) == Fr(15, 112)
    for kap in (Fr(1, 2), Fr(3, 4)):
        bk, _ = square_check(kappa=kap)
        log(f"    kappa = {kap}: {648 - bk}/648 lines match u4(kappa) + 3 tau(kappa)[W != 1]")
        ok &= bk == 0
    vb = vertex_check()
    log(f"[2] vertex, D = 2: {16 - vb}/16 lines give E2 = -1, beta = 1/2, E4 = (1 - G)/4")
    ok &= vb == 0
    aW, bW, aG, bG = Fr(13, 6), Fr(47, 36), Fr(1), Fr(1, 2)
    WW, WG, GG = 2 * aW * bW, aW * bG + aG * bW, 2 * aG * bG
    const = 2 * WW + 4 * WG + 2 * GG + u4(Fr(1))
    log(f"[3] pair folds WW, WG, GG = {WW}, {WG}, {GG}; per-cell constant {const} "
        f"(paper 20587/864: {const == Fr(20587, 864)}); second order per cell "
        f"{-(aW + aG)} (paper -19/6)")
    ok &= WW == Fr(611, 108) and WG == Fr(43, 18) and GG == 1 and const == Fr(20587, 864)
    Bv, Sv = (2, -1, -1), (0, 1, -1)
    s1 = s2 = 0
    for i, j, k, l in itertools.product(range(3), repeat=4):
        for a, b, c in itertools.product((1, -1), repeat=3):
            qv = 1 if (a * i + j - c * k - a * b * l) % 3 == 0 else 0
            s1 += qv * Bv[i] * Sv[j] * Sv[k] * Bv[l] * c
            s2 += qv * Sv[i] * Sv[j] * Sv[k] * Sv[l] * b * c
    log(f"[4] degree sums over 648 assignments: {s1} (paper 144), {s2} (paper 48)")
    ok &= s1 == 144 and s2 == 48
    b00, _ = square_check(kappa=Fr(0))
    log(f"    kappa = 0 (conversion off): {648 - b00}/648 lines match eq. (6) at kappa = 0, "
        f"i.e. E4 is independent of W: only the collision carries the trit phase")
    ok &= b00 == 0
    b0, st0 = square_check(kappa=Fr(0), target=Fr(1))
    bl, stl = square_check(no_lone_f=True)
    bd, _ = square_check(det=(2, 2, 1))
    log(f"[C] controls: kappa = 0 against the kappa = 1 prediction -> {b0}/648 lines off; no lone B = f "
        f"-> {bl}/648 off, E2 values {sorted({s[0] for s in stl})}; C detuning 1 -> "
        f"{bd}/648 off")
    ok &= b0 > 0 and bl > 0 and bd > 0
    log("[F] cell: T (spin one, 3), S (sign quartet, 4), F (singlet + triplet, 4), "
        "A, B (4), C (3) = 6 atoms; strengths 2J, J, t (kappa = 1); compass/exchange "
        "pair bonds, one pair conversion, ideal level-selective blockade; no rings")
    log(f"RESULT {'PASS' if ok else 'FAIL'}  elapsed {time.time() - t0:.1f} s")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
