"""Fusion subcategories (closed subsets) of a fusion ring, by closure and joins."""
import numpy as np


def closure(N, gens):
    r = N.shape[0]
    S = set(gens) | {0}
    changed = True
    # support of products
    sup = N > 0
    while changed:
        changed = False
        cur = sorted(S)
        for a in cur:
            for b in cur:
                for c in np.nonzero(sup[a, b])[0]:
                    c = int(c)
                    if c not in S:
                        S.add(c)
                        changed = True
    return frozenset(S)


def all_subcats(N):
    r = N.shape[0]
    gen1 = {}
    for x in range(r):
        gen1.setdefault(closure(N, [x]), x)
    subs = set(gen1)
    frontier = set(subs)
    while frontier:
        new = set()
        for A in frontier:
            for B in list(subs):
                if A <= B or B <= A:
                    continue
                J = closure(N, sorted(A | B))
                if J not in subs:
                    new.add(J)
        subs |= new
        frontier = new
        if len(subs) > 2000:
            raise RuntimeError('too many subcats')
    return sorted(subs, key=lambda s: (len(s), sorted(s)))


def restrict(N, S):
    S = sorted(S)
    return N[np.ix_(S, S, S)]
