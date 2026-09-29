"""Fusion ring of C_A (right A-modules, A a connected commutative etale algebra in braided C).

Exact inputs: fusion N of C (ints), A = sum_nu a_nu nu (ints).
  G_{lam,mu} = dim Hom_A(F(mu),F(lam)) = sum_nu a_nu N_{nu lam}^mu     (F = free module functor)
  F is a tensor functor: F(lam) (x)_A F(mu) = F(lam (x) mu).
Every simple A-module is a summand of some F(lam).  Greedy orthogonal decomposition of the
F(lam) (processed in order of FP dimension) produces 'atoms' = vectors in span_Q{F(lam)}:
  norm 1 atoms are simple A-modules lying in the span;
  norm n>1 atoms that no F(lam) separates are unresolved blocks (e.g. fixed-point
  resolution): at most n simple components (exactly n distinct ones for a cyclic
  stabilizer with trivial cocycle).
All arithmetic is exact (Fractions).  Structure constants between atoms:
  <x (x) y, z> computed exactly; for simple atoms this is N_{xy}^z, for blocks it is an
  UPPER BOUND for each individual component multiplicity (all coefficients are >= 0).
"""
from fractions import Fraction as Fr
import numpy as np


class Atom:
    def __init__(self, c, norm):
        self.c = c  # dict lam -> Fraction
        self.norm = norm


def gram(N, a):
    """G[lam][mu] = sum_nu a_nu N_{nu mu}^lam = dim Hom_A(F lam, F mu); symmetric for self-dual A."""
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


def decompose(N, a, order):
    G = gram(N, a)
    atoms = []
    decomp = {}
    partial = []
    for lam in order:
        X = {lam: Fr(1)}
        coeffs = []
        rem = dict(X)
        for t_i, t in enumerate(atoms):
            m = ip(G, X, t.c)
            if m == 0:
                continue
            if t.norm == 1:
                q = m
            else:
                if m % t.norm != 0:
                    partial.append((lam, t_i, m, t.norm))
                q = Fr(m, t.norm)
            coeffs.append((t_i, q))
            for i, u in t.c.items():
                rem[i] = rem.get(i, Fr(0)) - q * u
        rem = {i: u for i, u in rem.items() if u != 0}
        nrm = ip(G, rem, rem) if rem else Fr(0)
        assert nrm >= 0
        if nrm > 0:
            atoms.append(Atom(rem, nrm))
            coeffs.append((len(atoms) - 1, Fr(1)))
        decomp[lam] = coeffs
    return G, atoms, decomp, partial


def product(N, x, y):
    """x (x) y in span coordinates: F(l)F(m) = sum N_lm^n F(n)"""
    out = {}
    for l, u in x.items():
        for m, v in y.items():
            row = N[l, m]
            for n in np.nonzero(row)[0]:
                n = int(n)
                out[n] = out.get(n, Fr(0)) + u * v * int(row[n])
    return out


def atom_ring(N, G, atoms):
    k = len(atoms)
    T = [[[None] * k for _ in range(k)] for _ in range(k)]
    for i in range(k):
        for j in range(i, k):
            p = product(N, atoms[i].c, atoms[j].c)
            for l in range(k):
                v = ip(G, p, atoms[l].c)
                T[i][j][l] = T[j][i][l] = v
    return T


def summarize(N, a, dims, hs, D_C_lo, D_C_hi, dimA_lo, dimA_hi):
    r = N.shape[0]
    order = sorted(range(r), key=lambda i: (i != 0, round(dims[i], 9), i))
    G, atoms, decomp, partial = decompose(N, a, order)
    T = atom_ring(N, G, atoms)
    k = len(atoms)
    resolved = all(t.norm == 1 for t in atoms) and not partial
    # checks: all T entries nonneg integers when all simple
    Mlo = 0
    Mub = 0
    for i in range(k):
        for j in range(k):
            for l in range(k):
                v = T[i][j][l]
                assert v >= 0
                if atoms[i].norm == atoms[j].norm == atoms[l].norm == 1:
                    assert v.denominator == 1
                    Mlo = max(Mlo, int(v))
                Mub = max(Mub, v)
    Mub = int(np.floor(float(Mub))) if Mub.denominator != 1 else int(Mub)
    r_ub = sum(int(t.norm) for t in atoms)
    r_lo = sum(1 for t in atoms if t.norm == 1) + sum(1 for t in atoms if t.norm > 1)
    # C-content of atoms: [s : lam] = <s, F(lam)>
    content = []
    local = []
    for t in atoms:
        cont = {}
        for lam in range(r):
            v = ip(G, t.c, {lam: Fr(1)})
            if v:
                cont[lam] = v
        content.append(cont)
        for lam, v in cont.items():
            assert v > 0 and v.denominator == 1, ('non-integral content', v)
        hset = {hs[lam] % 1 for lam in cont}
        local.append(len(hset) == 1)
    D_lo = D_C_lo / dimA_hi
    D_hi = D_C_hi / dimA_lo
    return dict(atoms=atoms, T=T, resolved=resolved, partial=partial, Mlo=Mlo, Mub=Mub,
                r_ub=r_ub, r_lo=r_lo, content=content, local=local, D_lo=D_lo, D_hi=D_hi, decomp=decomp)


def pf_bounds(Nmat, v):
    """Collatz-Wielandt bounds for PF eigenvalue of nonnegative int matrix Nmat with positive int vector v."""
    r = len(v)
    Nv = [sum(int(Nmat[x, y]) * v[y] for y in range(r) if Nmat[x, y]) for x in range(r)]
    ratios = [Fr(Nv[x], v[x]) for x in range(r)]
    return min(ratios), max(ratios)
