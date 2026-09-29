"""Exact Lie data, Freudenthal multiplicities and Kac-Walton fusion for C(g,k).

All fusion coefficients are exact integers (Kac-Walton with affine Weyl reflections).
Inner products are exact Fractions.  Normalization: long roots have (a,a)=2.
"""
from fractions import Fraction as Fr
from functools import lru_cache
import itertools
import numpy as np


def sym_form(typ, n):
    """Symmetric matrix B_ij=(alpha_i,alpha_j), Bourbaki numbering."""
    B = [[Fr(0)] * n for _ in range(n)]
    def link(i, j, v):
        B[i][j] = B[j][i] = Fr(v)
    if typ == 'A':
        for i in range(n):
            B[i][i] = Fr(2)
        for i in range(n - 1):
            link(i, i + 1, -1)
    elif typ == 'B':
        for i in range(n):
            B[i][i] = Fr(2)
        B[n - 1][n - 1] = Fr(1)
        for i in range(n - 1):
            link(i, i + 1, -1)
    elif typ == 'C':
        for i in range(n):
            B[i][i] = Fr(1)
        B[n - 1][n - 1] = Fr(2)
        for i in range(n - 2):
            link(i, i + 1, Fr(-1, 2))
        link(n - 2, n - 1, -1)
    elif typ == 'D':
        for i in range(n):
            B[i][i] = Fr(2)
        for i in range(n - 2):
            link(i, i + 1, -1)
        link(n - 3, n - 1, -1)
    elif typ == 'E':
        for i in range(n):
            B[i][i] = Fr(2)
        # Bourbaki: 1-3-4-5-6-7-8, 2-4
        link(0, 2, -1); link(1, 3, -1)
        for i in range(2, n - 1):
            link(i, i + 1, -1)
    elif typ == 'F':
        B[0][0] = B[1][1] = Fr(2); B[2][2] = B[3][3] = Fr(1)
        link(0, 1, -1); link(1, 2, -1); link(2, 3, Fr(-1, 2))
    elif typ == 'G':
        B[0][0] = Fr(2, 3); B[1][1] = Fr(2)
        link(0, 1, -1)
    else:
        raise ValueError(typ)
    return B


class Lie:
    def __init__(self, typ, n):
        self.typ, self.n = typ, n
        self.name = f"{typ}{n}"
        B = sym_form(typ, n)
        self.B = B
        # Cartan C_ij = (alpha_i^vee, alpha_j) = 2B_ij/B_ii ; alpha_j in Dynkin labels = column j
        self.C = [[2 * B[i][j] / B[i][i] for j in range(n)] for i in range(n)]
        for row in self.C:
            for v in row:
                assert v.denominator == 1
        self.Cint = [[int(v) for v in row] for row in self.C]
        # simple roots as Dynkin label vectors
        self.alpha = [tuple(self.Cint[i][j] for i in range(n)) for j in range(n)]
        # weight form F = (omega_i, omega_j) = D C^{-1} with D=diag(B_jj/2)  (F C = D)
        import sympy
        Cm = sympy.Matrix(n, n, lambda i, j: sympy.Rational(self.C[i][j].numerator, self.C[i][j].denominator))
        Ci = Cm.inv()
        # (omega_i, alpha_j) = delta_ij B_jj/2.  alpha_j = sum_l C_lj omega_l -> (omega_i,alpha_j)=sum_l C_lj F_il
        Dm = sympy.diag(*[sympy.Rational(B[j][j].numerator, B[j][j].denominator) / 2 for j in range(n)])
        Fm = Dm * Ci  # guess; verify below
        # we need F with F*C = D  => F = D * C^{-1}
        Fm = Dm * Ci
        # verify symmetric and consistency
        for i in range(n):
            for j in range(n):
                assert Fm[i, j] == Fm[j, i], (typ, n)
        self.F = [[Fr(int(sympy.fraction(Fm[i, j])[0]), int(sympy.fraction(Fm[i, j])[1])) for j in range(n)] for i in range(n)]
        self._pos_roots()
        self.rho = tuple([1] * n)
        # highest root theta (max height), comarks
        th = max(self.pos_roots_coef, key=lambda c: sum(c))
        self.theta_coef = th
        self.theta = self.coef_to_dyn(th)
        self.comarks = [th[i] * B[i][i] / 2 for i in range(n)]
        for c in self.comarks:
            assert c.denominator == 1
        self.comarks = [int(c) for c in self.comarks]
        self.hdual = 1 + sum(self.comarks)
        assert self.ip(self.theta, self.theta) == 2

    def coef_to_dyn(self, c):
        return tuple(sum(self.Cint[i][j] * c[j] for j in range(self.n)) for i in range(self.n))

    def _pos_roots(self):
        n = self.n
        B = self.B
        simple = [tuple(1 if i == j else 0 for i in range(n)) for j in range(n)]
        roots = set(simple)
        layer = list(simple)
        def ipc(a, b):
            return sum(a[i] * b[j] * B[i][j] for i in range(n) for j in range(n))
        while layer:
            new = []
            for r in layer:
                for j in range(n):
                    # alpha-string through r in direction alpha_j: r + alpha_j is a root iff p - q > 0 ...
                    # use: q = max k with r - k alpha_j root ; p = q - <r, alpha_j^vee>
                    q = 0
                    while True:
                        t = tuple(r[i] - (q + 1) * (1 if i == j else 0) for i in range(n))
                        if t in roots:
                            q += 1
                        else:
                            break
                    pairing = 2 * ipc(r, simple[j]) / B[j][j]
                    p = q - pairing
                    if p > 0:
                        t = tuple(r[i] + (1 if i == j else 0) for i in range(n))
                        if t not in roots:
                            roots.add(t)
                            new.append(t)
            layer = new
        self.pos_roots_coef = sorted(roots, key=lambda c: (sum(c), c))
        self.pos_roots = [self.coef_to_dyn(c) for c in self.pos_roots_coef]

    def ip(self, x, y):
        n = self.n
        return sum(x[i] * y[j] * self.F[i][j] for i in range(n) for j in range(n))

    def dim(self, lam):
        num = Fr(1)
        rho = self.rho
        lr = tuple(lam[i] + 1 for i in range(self.n))
        for a in self.pos_roots:
            num *= self.ip(lr, a) / self.ip(rho, a)
        assert num.denominator == 1
        return int(num)

    def reflect(self, x, i):
        xi = x[i]
        a = self.alpha[i]
        return tuple(x[j] - xi * a[j] for j in range(self.n))

    def dominant(self, x):
        """dominant representative of the Weyl orbit"""
        x = list(x)
        n = self.n
        while True:
            for i in range(n):
                if x[i] < 0:
                    xi = x[i]
                    a = self.alpha[i]
                    for j in range(n):
                        x[j] -= xi * a[j]
                    break
            else:
                return tuple(x)

    def orbit(self, mu):
        seen = {mu}
        stack = [mu]
        while stack:
            x = stack.pop()
            for i in range(self.n):
                if x[i] != 0:
                    y = self.reflect(x, i)
                    if y not in seen:
                        seen.add(y)
                        stack.append(y)
        return seen

    @lru_cache(maxsize=None)
    def dominant_mults(self, lam):
        """Freudenthal: dict dominant weight -> multiplicity in V_lam."""
        n = self.n
        pr = self.pos_roots
        # dominant weights <= lam by subtracting positive roots, staying dominant
        doms = {lam: 0}
        stack = [lam]
        while stack:
            x = stack.pop()
            for a in pr:
                y = tuple(x[i] - a[i] for i in range(n))
                if all(v >= 0 for v in y) and y not in doms:
                    doms[y] = 0
                    stack.append(y)
        # depth = height of lam - mu in simple-root coordinates; order by (lam+rho)^2-(mu+rho)^2 increasing
        lr = tuple(lam[i] + 1 for i in range(n))
        nl = self.ip(lr, lr)
        order = sorted(doms, key=lambda m: nl - self.ip(tuple(m[i] + 1 for i in range(n)), tuple(m[i] + 1 for i in range(n))))
        mult = {lam: 1}
        ipa = {}
        for mu in order:
            if mu == lam:
                continue
            mr = tuple(mu[i] + 1 for i in range(n))
            denom = nl - self.ip(mr, mr)
            s = Fr(0)
            for a in pr:
                j = 1
                while True:
                    y = tuple(mu[i] + j * a[i] for i in range(n))
                    dy = self.dominant(y)
                    m = mult.get(dy)
                    if m is None:
                        # weight above lam or not in rep
                        if dy in doms:
                            raise RuntimeError('order')
                        break
                    if m:
                        s += m * self.ip(y, a)
                    j += 1
            v = 2 * s / denom
            assert v.denominator == 1 and v >= 0
            mult[mu] = int(v)
        return {m: v for m, v in mult.items() if v}

    @lru_cache(maxsize=None)
    def weights(self, lam):
        """list of (weight, mult) for V_lam"""
        out = []
        for mu, m in self.dominant_mults(lam).items():
            for w in self.orbit(mu):
                out.append((w, m))
        assert sum(m for _, m in out) == self.dim(lam)
        return tuple(out)

    def level(self, lam):
        return sum(self.comarks[i] * lam[i] for i in range(self.n))

    def alcove(self, k):
        n = self.n
        out = []
        def rec(i, rem, cur):
            if i == n:
                out.append(tuple(cur))
                return
            c = self.comarks[i]
            for v in range(rem // c + 1):
                rec(i + 1, rem - c * v, cur + [v])
        rec(0, k, [])
        out.sort(key=lambda w: (self.level(w), w))
        return out

    def affine_fold(self, x, ell):
        """x = shifted weight (lam+rho). Return (sign, y) with y in open alcove, or (0,None)."""
        x = list(x)
        n = self.n
        sign = 1
        th = self.theta
        cm = self.comarks
        while True:
            moved = False
            for i in range(n):
                if x[i] < 0:
                    xi = x[i]
                    a = self.alpha[i]
                    for j in range(n):
                        x[j] -= xi * a[j]
                    sign = -sign
                    moved = True
                    break
            if moved:
                continue
            if any(v == 0 for v in x):
                return 0, None
            lv = sum(cm[i] * x[i] for i in range(n))
            if lv > ell:
                t = lv - ell
                for j in range(n):
                    x[j] -= t * th[j]
                sign = -sign
                continue
            if lv == ell:
                return 0, None
            return sign, tuple(x)

    def conformal_weight(self, lam, k):
        l2 = tuple(lam[i] + 2 for i in range(self.n))
        return self.ip(lam, l2) / (2 * (k + self.hdual))

    def dual(self, lam):
        """contragredient: -w0(lam). compute via lowest weight."""
        # lowest weight of V_lam = w0 lam ; find it as the weight with all labels <=0 in orbit of lam
        for w in self.orbit(lam):
            if all(v <= 0 for v in w):
                return tuple(-v for v in w)
        raise RuntimeError


def fusion(L, k):
    """Return (labels, N) with N[a][b][c] = N_{ab}^c exact ints (numpy int64)."""
    labels = L.alcove(k)
    idx = {w: i for i, w in enumerate(labels)}
    r = len(labels)
    ell = k + L.hdual
    N = np.zeros((r, r, r), dtype=np.int64)
    n = L.n
    dims = [L.dim(w) for w in labels]
    for a in range(r):
        wa = L.weights(labels[a])
        for b in range(a, r):
            # use smaller rep's weights
            if dims[b] < dims[a]:
                wts, base = L.weights(labels[b]), labels[a]
            else:
                wts, base = wa, labels[b]
            acc = {}
            for w, m in wts:
                x = tuple(base[i] + w[i] + 1 for i in range(n))
                s, y = L.affine_fold(x, ell)
                if s:
                    c = idx[tuple(v - 1 for v in y)]
                    acc[c] = acc.get(c, 0) + s * m
            for c, v in acc.items():
                assert v >= 0
                N[a, b, c] = v
                N[b, a, c] = v
    return labels, N


def check_fusion(N, dual):
    r = N.shape[0]
    assert all(N[0, a, b] == (a == b) for a in range(r) for b in range(r))
    for a in range(r):
        for b in range(r):
            assert N[a, b, 0] == (b == dual[a])
    for a in range(r):
        for b in range(r):
            for c in range(r):
                assert N[a, b, c] == N[dual[a], c, b]
    Nf = N.astype(np.float64)  # entries are small integers: float64 matmul is exact here
    assert Nf.max() < 2 ** 20 and r ** 2 * Nf.max() ** 2 < 2 ** 52
    rng = range(r) if r <= 150 else sorted(set(range(0, r, max(1, r // 40))) | {r - 1})
    for a in rng:
        lhs = Nf @ Nf[a]                      # [b] -> N_b N_a
        rhs = np.tensordot(Nf[a], Nf, axes=(1, 0))  # [b] -> sum_c N_ab^c N_c
        assert (lhs == rhs).all()
    return True
