"""Fusion ring of C_A (right A-modules, A a connected commutative etale algebra in braided C).

Exact inputs: fusion N of C (ints), A = sum_nu a_nu nu (ints).
  G[lam][mu] = dim Hom_A(F lam, F mu) = sum_nu a_nu N_{nu mu}^lam     (F = free module functor)
  F is a tensor functor: F(lam) (x)_A F(mu) = F(lam (x) mu).
Module classes are rational vectors x over the F(lam) (x = sum x_lam F(lam)); <x,y> = x^T G y.
Rigorous resolution:
  * reduce(X) subtracts known simples s with multiplicity <X,s> (a nonneg integer); the result is a
    genuine module; if its norm is 1 it is a simple module.
  * every simple module is a summand of some F(lam); if every F(lam) reduces to 0 the list of simples
    is complete and T_ijk = <s_i (x) s_j, s_k> is the fusion ring of C_A.
  * otherwise the reduced F(lam) ('remainders') are genuine modules containing every unknown simple;
    they give an upper bound on the rank and on multiplicities (all coefficients are >= 0).
All arithmetic is exact (Fractions).
"""
from fractions import Fraction as Fr
import numpy as np


def gram(N, a):
    r = N.shape[0]
    G = np.zeros((r, r), dtype=np.int64)
    for nu in range(r):
        if a[nu]:
            G += a[nu] * N[nu].T
    assert (G == G.T).all(), 'A not self-dual?'
    return G


def ip(G, x, y):
    s = Fr(0)
    for i, u in x.items():
        row = G[i]
        for j, v in y.items():
            g = row[j]
            if g:
                s += u * v * int(g)
    return s


def sub(x, y, q):
    out = dict(x)
    for i, v in y.items():
        out[i] = out.get(i, Fr(0)) - q * v
    return {i: v for i, v in out.items() if v != 0}


def product(N, x, y):
    out = {}
    for l, u in x.items():
        for m, v in y.items():
            row = N[l, m]
            for n in np.nonzero(row)[0]:
                n = int(n)
                out[n] = out.get(n, Fr(0)) + u * v * int(row[n])
    return {i: v for i, v in out.items() if v != 0}


class Resolver:
    def __init__(self, N, a, order):
        self.N = N
        self.G = gram(N, a)
        self.S = []      # simple modules (norm 1)
        self.R = []      # remainders, genuine modules orthogonal to S, norm > 1
        self.Rcov = {}   # lam -> remainder of F(lam) (cover of all unknown simples)
        self.order = order

    def norm(self, x):
        return ip(self.G, x, x)

    def reduce(self, X):
        for s in self.S:
            m = ip(self.G, X, s)
            assert m >= 0 and m.denominator == 1, ('bad multiplicity', m)
            if m:
                X = sub(X, s, m)
        return X

    def add_simple(self, s):
        self.S.append(s)
        changed = True
        while changed:
            changed = False
            newR = []
            for X in self.R:
                X2 = self.reduce(X)
                n = self.norm(X2) if X2 else 0
                if n == 0:
                    continue
                if n == 1:
                    self.S.append(X2)
                    changed = True
                    continue
                newR.append(X2)
            self.R = self.dedupe(newR)
        for lam in list(self.Rcov):
            X2 = self.reduce(self.Rcov[lam])
            if not X2 or self.norm(X2) == 0:
                del self.Rcov[lam]
            else:
                self.Rcov[lam] = X2

    def dedupe(self, L):
        out = []
        for X in L:
            if not any(self.norm(sub(X, Y, 1)) == 0 for Y in out):
                out.append(X)
        return out

    def process(self, X):
        X = self.reduce(X)
        if not X:
            return False
        n = self.norm(X)
        if n == 0:
            return False
        if n == 1:
            self.add_simple(X)
            return True
        if not any(self.norm(sub(X, Y, 1)) == 0 for Y in self.R):
            self.R.append(X)
        return False

    def run(self, product_rounds=2):
        for lam in self.order:
            X = {lam: Fr(1)}
            self.Rcov[lam] = X
            self.process(X)
            X2 = self.reduce(X)
            if X2 and self.norm(X2) != 0:
                self.Rcov[lam] = X2
            else:
                self.Rcov.pop(lam, None)
        for _ in range(product_rounds):
            if not self.Rcov:
                break
            progress = False
            base = list(self.S)
            rems = list(self.R)
            for X in rems:
                for s in base:
                    if self.process(product(self.N, s, X)):
                        progress = True
            for i in range(len(rems)):
                for j in range(i, len(rems)):
                    if self.process(product(self.N, rems[i], rems[j])):
                        progress = True
            if not progress:
                break
        cov = self.dedupe([self.reduce(X) for X in self.Rcov.values()])
        # F(lam) are linearly dependent, so a nonzero coefficient vector can be the zero class
        self.cover = [X for X in cov if X and self.norm(X) != 0]
        return self


def squarefree(n):
    return all(n % (p * p) for p in range(2, int(n ** 0.5) + 1))


def summarize(N, a, dims, hs, D_C_lo, D_C_hi, dimA_lo, dimA_hi, stab=None):
    """stab: for a simple-current algebra A=sum_{h in H} h, lam -> |Stab_H(lam)|.  A remainder equal to the
    unreduced F(lam) with norm |Stab| squarefree is an H-orbit of |Stab| distinct simple components."""
    r = N.shape[0]
    order = sorted(range(r), key=lambda i: (i != 0, round(dims[i], 9), i))
    Rv = Resolver(N, a, order).run()
    S, cover = Rv.S, Rv.cover
    G = Rv.G
    atoms = S + cover
    norms = [Fr(1)] * len(S) + [Rv.norm(X) for X in cover]
    k = len(atoms)
    assert S[0] == {0: Fr(1)}
    T = [[[None] * k for _ in range(k)] for _ in range(k)]
    for i in range(k):
        for j in range(i, k):
            p = product(N, atoms[i], atoms[j])
            for l in range(k):
                v = ip(G, p, atoms[l])
                assert v >= 0 and v.denominator == 1
                T[i][j][l] = T[j][i][l] = int(v)
    resolved = not cover
    adims = [float(sum(u * dims[i] for i, u in x.items())) for x in atoms]
    nS = len(S)
    blockn = [1] * k
    if stab is not None:
        for t in range(nS, k):
            X = atoms[t]
            if len(X) == 1:
                (lam, u), = X.items()
                if u == 1 and norms[t] == stab[lam] and squarefree(stab[lam]):
                    blockn[t] = stab[lam]
        # division is valid only if no component of any fixed-point orbit is a known simple, i.e. every
        # lam with nontrivial stabilizer survives as its own unreduced orbit block (then all known simples
        # are free-orbit modules F(lam), which H fixes).
        fixed = [lam for lam, n in stab.items() if n > 1]
        ok = all(any(blockn[t] > 1 and ip(G, {lam: Fr(1)}, atoms[t]) == norms[t] == stab[lam]
                     for t in range(nS, k)) for lam in fixed)
        if not ok:
            blockn = [1] * k
            stab = None
    Mlo = 0
    Mub = 0
    Mub_by = None
    for i in range(k):
        for j in range(k):
            for l in range(k):
                v = T[i][j][l]
                if i < nS and j < nS and l < nS:
                    Mlo = max(Mlo, v)
                    bnd = v
                elif stab is not None:
                    # H permutes the blockn[t] components of an orbit block transitively and fixes every
                    # known simple, so each component triple has >= max blockn equal-valued H-images
                    # inside the atom triple.
                    div = max(blockn[t] for t in (i, j, l))
                    bnd = v // div
                else:
                    bnd = v
                if bnd > Mub:
                    Mub, Mub_by = bnd, (i, j, l)
    r_ub = nS + sum(int(n) for n in norms[nS:])
    r_lo = nS + (1 if cover else 0)
    content = []
    local = []
    for x in atoms:
        cont = {}
        for lam in range(r):
            v = ip(G, x, {lam: Fr(1)})
            assert v >= 0 and v.denominator == 1
            if v:
                cont[lam] = int(v)
        content.append(cont)
        local.append(len({hs[lam] % 1 for lam in cont}) == 1)
    return dict(S=S, cover=cover, atoms=atoms, norms=norms, T=T, resolved=resolved, Mlo=Mlo, Mub=Mub,
                Mub_by=Mub_by, blockn=blockn, r_lo=r_lo, r_ub=r_ub, content=content, local=local, adims=adims,
                D_lo=D_C_lo / dimA_hi, D_hi=D_C_hi / dimA_lo, nS=nS)


def pf_bounds(Nmat, v):
    r = len(v)
    Nv = [sum(int(Nmat[x, y]) * v[y] for y in range(r) if Nmat[x, y]) for x in range(r)]
    ratios = [Fr(Nv[x], v[x]) for x in range(r)]
    return min(ratios), max(ratios)
