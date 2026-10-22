"""Experimental generator-data completion; not a verifier or a new core route.

Fix N, strict units, bases and all F blocks with first label in generators.
P(a,b,c,d), with first-a and first-b data known, forces the first-f data for
each summand f of a*b. Right-divide by the invertible known F(a,b,l;e), then
restrict to one copy of f. A coherent extension must have these values;
arbitrary seeds need not have any coherent extension. All completed candidates
still require independent full verification. No missing value becomes zero.
"""
from functools import cache
from itertools import product

from sympy.polys.matrices import DomainMatrix


def generation(labels, unit, fusion, generators):
    """A deterministic left-generation tree, not a categorifiability test."""
    labels, generators = tuple(labels), tuple(generators)
    if not labels or len(set(labels)) != len(labels) or unit not in labels:
        raise ValueError("distinct labels and a declared unit required")
    if not generators or any(g not in labels for g in generators):
        raise ValueError("select nonempty known generators")
    known = {unit, *generators}
    steps = []
    while len(known) < len(labels):
        following = [(f,a,b) for a in generators for b in labels if b in known
                     for f in labels if f not in known and fusion.get((a,b,f),0)]
        if not following:
            raise ValueError("selected objects do not generate every label")
        for f,a,b in following:
            if f not in known:
                steps.append((f,a,b))
                known.add(f)
    return steps


def reconstruct(labels, unit, fusion, generators, seed, field, *, copy=1, observe=None,
                targets=None):
    """Return forced F, either complete nonunit data or explicitly selected targets.

    copy chooses a spectator multiplicity in a*b -> f (clamped to its last
    copy). Its independence is a necessary compatibility condition, NOT
    asserted for arbitrary input. A required singular divisor or an absent
    coefficient raises; no free variable is assigned zero or seed repaired.
    Selected targets are computed recursively through the same generation tree,
    without expanding other first-label sectors. Their result is partial data.
    Only the needed generator entries must be supplied for selected targets;
    missing required entries raise. A mapping may decode exact values on demand.
    """
    if type(copy) is not int or copy < 1:
        raise ValueError("a positive spectator multiplicity is required")
    labels, generators = tuple(labels), tuple(generators)
    if any(type(n) is not int or n < 0 or len(k) != 3 or
           any(a not in labels for a in k) for k,n in fusion.items()):
        raise ValueError("labelled nonnegative integer fusion required")
    if any(fusion.get((unit,a,b),0) != int(a == b) or
           fusion.get((a,unit,b),0) != int(a == b) for a,b in product(labels,repeat=2)):
        raise ValueError("strict unit fusion required")
    steps = generation(labels, unit, fusion, generators)
    values = {}
    n = lambda a,b,c: fusion.get((a,b,c),0)

    def admissible(key):
        if (len(key) != 10 or any(a not in labels for a in key[:6]) or
                any(type(i) is not int for i in key[6:])):
            return False
        a,b,c,d,e,f,i,j,k,l = key
        return (1 <= i <= n(a,b,e) and 1 <= j <= n(e,c,d)
                and 1 <= k <= n(b,c,f) and 1 <= l <= n(a,f,d))

    if any(not admissible(k) or k[0] not in generators or unit in k[:3] for k in seed):
        raise ValueError("supply only nonunit generator-first coordinates, all admissible")

    @cache
    def paths(a,b,c,d):
        left = [(e,i,j) for e in labels for i in range(1,n(a,b,e)+1)
                for j in range(1,n(e,c,d)+1)]
        right = [(f,k,l) for f in labels for k in range(1,n(b,c,f)+1)
                 for l in range(1,n(a,f,d)+1)]
        if len(left) != len(right):
            raise ValueError("fusion path dimensions disagree")
        return left, right

    def entries(a):
        for b,c,d in product(labels,repeat=3):
            if unit in (a,b,c):
                continue
            left, right = paths(a,b,c,d)
            for e,i,j in left:
                for f,k,l in right:
                    yield (a,b,c,d,e,f,i,j,k,l)

    if targets is None and set(seed) != {key for a in generators for key in entries(a)}:
        raise ValueError("missing or extra generator-first F coordinates")
    via = {f:(a,b) for f,a,b in steps}

    def F(a,b,c,d,e,f,i,j,k,l):
        if a == unit:
            return field.convert(int(e == b and f == d and j == k))
        if b == unit:
            return field.convert(int(e == a and f == c and j == l))
        if c == unit:
            return field.convert(int(e == d and f == b and i == l))
        key = (a,b,c,d,e,f,i,j,k,l)
        if key in values:
            return values[key]
        if a in generators:
            values[key] = seed[key]
            return values[key]
        parent, other = via[a]
        spectator = min(copy,n(parent,other,a))
        left, right, inv = inverse(parent,other,f,d)
        column = left.index((a,spectator,l))
        value = field.zero
        for row,(r,r1,r2) in enumerate(right):
            weight = inv[row][column]
            if not weight:
                continue
            for h in labels:
                for s1,s2 in product(range(1,n(other,b,h)+1),range(1,n(parent,h,e)+1)):
                    first = F(parent,other,b,e,a,h,spectator,i,s1,s2)
                    if not first:
                        continue
                    for t1 in range(1,n(h,c,r)+1):
                        middle = F(parent,h,c,d,e,r,s2,j,t1,r2)
                        if middle:
                            value += (weight * first * middle *
                                      F(other,b,c,r,h,f,s1,t1,k,r1))
        values[key] = value
        return value

    @cache
    def inverse(a,b,c,d):
        left, right = paths(a,b,c,d)
        if observe:
            observe(f"inverse_start {a,b,c,d}",0,len(left))
        matrix = DomainMatrix([[F(a,b,c,d,e,f,i,j,k,l) for f,k,l in right]
                              for e,i,j in left], (len(left),len(right)), field)
        # Rows of the inverse are the right basis; columns are the left basis.
        inverse_values = matrix.inv().to_list()
        if observe:
            observe(f"inverse_done {a,b,c,d}",len(left),len(left))
        return left, right, inverse_values

    if targets is None:
        requested = (key for a in labels for key in entries(a))
        total = sum(len(left)*len(right) for a,b,c,d in product(labels,repeat=4)
                    if unit not in (a,b,c) for left,right in (paths(a,b,c,d),))
        result = values  # Do not duplicate the complete coordinate table/cache.
    else:
        requested, result = list(targets), {}
        total = len(requested)
    for done,key in enumerate(requested,1):
        if targets is not None and not admissible(key):
            raise ValueError("admissible F coordinates required")
        result[key] = F(*key)
        if observe:
            observe("coordinates",done,total)
    return result, steps
