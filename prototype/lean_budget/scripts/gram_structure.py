#!/usr/bin/env python3
"""Exploratory (NOT machine-checked): the induced-object Gram constraint for (N, k) = (5, 8).

For a rank-one extension C = K + X with K = Vec_G pointed (G abelian of order n) and a centre
simple Z write v_Z(g) = [F Z : g], b_Z = [F Z : X].  Adjunction gives

    sum_Z v_Z(g) v_Z(h) = dim Hom(I g, I h) = [F I g : h] = n delta_{gh} + 1,
    sum_Z v_Z(g) b_Z    = [F I g : X] = kappa = k n.

Ostrik: I(1) = 1 + V + sum_{psi != 1} Z_psi, F Z_psi = 1 + g_psi + k X, so after removing I(1)
the remaining a > 0 simples carry vectors w on G \\ {1} with sum w w^T = (n-1) I + J and
sum_{Z ∋ g} w_Z(g) b_Z = k (n - 1).

Untwisted K (Z(K) = D(Z_5)): the twist-one class is exhausted by I(1) (sum a^2 = 2 mK(1) = 18),
and the remainder lives on the four classes theta in mu_5 \\ {1} (exponents 6, 12, 18, 24 mod 30),
each with sum a^2 = 8, sum a b = 32.  We enumerate
  1. skeletons: the vectors w per class, subject to the Gram identity;
  2. b-values: allowed types (a, b), per-class sum a b = 32, per-point sum w b = 32, and the
     Dong-Lin-Ng type symmetry (classes 6 <-> 24, 12 <-> 18 swap (a, b) -> (a, k a - b)).
"""
import sys
from itertools import combinations, combinations_with_replacement, product
from collections import Counter
sys.path.insert(0, __file__.rsplit('/', 1)[0])

N, K = 5, 8
P = N - 1
PTS = range(P)
B1 = [0, 1, 4, 7, 8]
B2 = [0, 8, 16]
CLASSES = [6, 12, 18, 24]


def vec(*idx):
    v = [0] * P
    for i in idx:
        v[i] += 1
    return tuple(v)


W1 = [vec(g) for g in PTS]
W2 = [vec(g, h) for g, h in combinations(PTS, 2)] + [vec(g, g) for g in PTS]


def skeleton_options():
    opts = []
    for c in combinations_with_replacement(W2, 2):
        opts.append(tuple(sorted(c)))
    for w0 in W2:
        for c in combinations_with_replacement(W1, 4):
            opts.append(tuple(sorted((w0,) + c)))
    for c in combinations_with_replacement(W1, 8):
        opts.append(tuple(sorted(c)))
    return opts


def gram(sk):
    G = [[0] * P for _ in PTS]
    for w in sk:
        for i in PTS:
            for j in PTS:
                G[i][j] += w[i] * w[j]
    return G


TARGET = [[N if i == j else 1 for j in PTS] for i in PTS]


def skeletons():
    opts = skeleton_options()
    grams = [gram(o) for o in opts]
    out = []

    def rec(ci, start, G, chosen):
        if ci == 4:
            if G == TARGET:
                out.append(tuple(chosen))
            return
        for idx in range(len(opts)):
            g2 = grams[idx]
            ok = True
            NG = [[G[i][j] + g2[i][j] for j in PTS] for i in PTS]
            for i in PTS:
                for j in PTS:
                    if NG[i][j] > TARGET[i][j]:
                        ok = False
                        break
                if not ok:
                    break
            if ok:
                rec(ci + 1, 0, NG, chosen + [opts[idx]])
    rec(0, 0, [[0] * P for _ in PTS], [])
    return out


def bvals(w):
    return B1 if sum(w) == 1 else B2


def assignments(sk):
    """b-assignments for one skeleton (tuple of 4 classes in order CLASSES)."""
    blocks = [(ci, w) for ci, cl in enumerate(sk) for w in cl]
    res = []

    def rec(i, bs):
        if i == len(blocks):
            # per class sum a b = 32
            for ci in range(4):
                if sum(sum(w) * b for (cj, w), b in zip(blocks, bs) if cj == ci) != 32:
                    return
            for g in PTS:
                if sum(w[g] * b for (cj, w), b in zip(blocks, bs)) != K * P:
                    return
            ty = [tuple(sorted((sum(w), b) for (cj, w), b in zip(blocks, bs) if cj == ci))
                  for ci in range(4)]
            phi = lambda t: tuple(sorted((a, K * a - b) for a, b in t))
            if ty[3] != phi(ty[0]) or ty[2] != phi(ty[1]):
                return
            res.append((tuple(bs), ty))
            return
        ci, w = blocks[i]
        # partial pruning: class sums
        for b in bvals(w):
            nb = bs + [b]
            s = sum(sum(ww) * bb for (cj, ww), bb in zip(blocks, nb) if cj == ci)
            if s > 32:
                continue
            if any(sum(ww[g] * bb for (cj, ww), bb in zip(blocks, nb)) > K * P for g in PTS):
                continue
            rec(i + 1, nb)
    rec(0, [])
    return res


if __name__ == "__main__":
    sks = skeletons()
    print("skeletons", len(sks), flush=True)
    shapes = Counter(tuple(tuple(sorted(sum(w) for w in cl)) for cl in sk) for sk in sks)
    print("shape patterns", len(shapes))
    for s, c in shapes.items():
        print(c, s)
    # canonical up to point permutation to save time
    from itertools import permutations
    seen = set()
    reps = []
    for sk in sks:
        best = None
        for p in permutations(PTS):
            sk2 = tuple(tuple(sorted(tuple(w[p[i]] for i in PTS) for w in cl)) for cl in sk)
            if best is None or sk2 < best:
                best = sk2
        if best not in seen:
            seen.add(best)
            reps.append(best)
    print("skeletons up to S_4", len(reps), flush=True)
    total = 0
    types_found = Counter()
    for sk in reps:
        a = assignments(sk)
        total += len(a)
        for bs, ty in a:
            types_found[tuple(ty)] += 1
    print("b-assignments", total)
    print("distinct per-class type patterns", len(types_found))
    for t, c in types_found.most_common(60):
        print(c, t)
