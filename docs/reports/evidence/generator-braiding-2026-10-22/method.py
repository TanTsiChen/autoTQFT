"""Experimental R reconstruction from generator-side braidings, not a verifier.

Fix complete F and the bases of every fusion space. For each simple c, supply
R(c,g) for generators g. If f is a summand of a*b with a,b already reached,
the forward hexagon forces R(c,f) as a diagonal spectator block of
F(c,a,b)^-1 [R(c,a) F(a,c,b) R(c,b)] F(a,b,c)^-1.
This proves at most uniqueness of a compatible extension. Arbitrary seeds
can violate the omitted spectator blocks, other hexagons or invertibility.
Every resulting category still needs the unchanged complete verifier.
"""
from functools import cache
from itertools import product

from sympy.polys.matrices import DomainMatrix as DM


def reconstruct(labels, unit, fusion, F, seeds, generators, steps, K, *, copy=1,
                observe=lambda *args: None):
    """Return all nonunit R coordinates, including zeros, over the exact field K.

    steps contains (new_simple, known_left, known_right) summand witnesses.
    It chooses a construction, not a search route or coherence certificate.
    F keys have six labels and four indices; R keys have three labels and two.
    Missing coefficients raise. No unfilled value is assigned zero.
    """
    labels, generators = tuple(labels), tuple(generators)
    if (not labels or len(set(labels)) != len(labels) or unit not in labels
            or not generators or len(set(generators)) != len(generators)
            or any(g not in labels or g == unit for g in generators)):
        raise ValueError("distinct labels, unit and nonunit generators required")
    if type(copy) is not int or copy < 1:
        raise ValueError("positive spectator copy required")
    if any(not isinstance(key, tuple) or len(key) != 3
           or any(x not in labels for x in key) or type(n) is not int or n < 0
           for key, n in fusion.items()):
        raise ValueError("labelled nonnegative integer fusion required")
    n = lambda a,b,c: fusion.get((a,b,c), 0)
    if any(n(a,b,c) != n(b,a,c) for a,b,c in product(labels, repeat=3)):
        raise ValueError("braiding requires commutative fusion multiplicities")
    if any(n(unit,a,b) != int(a == b) for a,b in product(labels, repeat=2)):
        raise ValueError("strict unit fusion required")
    known = {unit, *generators}
    steps = tuple(tuple(step) for step in steps)
    for f,a,b in steps:
        if f not in labels or f in known or a not in known or b not in known or not n(a,b,f):
            raise ValueError("invalid generation step")
        known.add(f)
    if known != set(labels):
        raise ValueError("generation steps do not reach all labels")

    def keys(a,b):
        return ((a,b,c,i,j) for c in labels
                for i,j in product(range(1,n(a,b,c)+1), repeat=2))

    expected = {k for a in labels if a != unit for g in generators for k in keys(a,g)}
    if set(seeds) != expected:
        raise ValueError("missing or extra generator-side R coordinates")
    R = dict(seeds)

    def r(a,b,c,i,j):
        return K.convert(int(i == j)) if unit in (a,b) else R[a,b,c,i,j]

    def f(a,b,c,d,e,g,i,j,k,l):
        if a == unit:
            return K.convert(int(e == b and g == d and j == k))
        if b == unit:
            return K.convert(int(e == a and g == c and j == l))
        if c == unit:
            return K.convert(int(e == d and g == b and i == l))
        return F[a,b,c,d,e,g,i,j,k,l]

    @cache
    def associator(a,b,c,d):
        left = [(e,i,j) for e in labels for i in range(1,n(a,b,e)+1)
                for j in range(1,n(e,c,d)+1)]
        right = [(g,k,l) for g in labels for k in range(1,n(b,c,g)+1)
                 for l in range(1,n(a,g,d)+1)]
        if len(left) != len(right):
            raise ValueError("fusion path dimensions disagree")
        matrix = DM([[f(a,b,c,d,e,g,i,j,k,l) for g,k,l in right]
                     for e,i,j in left], (len(left),len(right)), K)
        return left, right, matrix

    for target,a,b in steps:
        spectator = min(copy, n(a,b,target))
        for c in labels:
            if c == unit:
                continue
            for d in labels:
                size = n(c,target,d)
                if not size:
                    continue
                source, middle_left, A = associator(c,a,b,d)
                middle_right, end, B = associator(a,b,c,d)
                long = DM([[sum((r(c,a,e,al,i)*f(a,c,b,d,e,g,i,be,j,de)
                                *r(c,b,g,j,ga)
                                for i in range(1,n(a,c,e)+1)
                                for j in range(1,n(c,b,g)+1)), K.zero)
                            for g,ga,de in end] for e,al,be in source],
                          (len(source),len(end)), K)
                forced = (A.inv()*long*B.inv()).to_list()
                for i,j in product(range(1,size+1), repeat=2):
                    R[c,target,d,i,j] = forced[
                        middle_left.index((target,spectator,i))][
                        middle_right.index((target,spectator,j))]
        observe("second_label", target, len(R))
    return R


def construct(parameters):
    """Ordinary confined-method entry: partial.json contains F and only R seeds."""
    import json
    from autotqft_method_kit import exact_algebraic

    with open("partial.json", encoding="utf-8") as stream:
        spec = json.load(stream)
    algebra = exact_algebraic()
    decoder = algebra.LiteralDecoder(spec.get("coefficient_field"))

    def decode(table, count):
        return {tuple(k.split("|")[:count])+tuple(map(int,k.split("|")[count:])):
                decoder(v) for k,v in table.items()}

    F, seeds = decode(spec["F"],6), decode(spec["R"],3)
    field = algebra.Field([*F.values(), *seeds.values()])
    R = reconstruct(spec["labels"], spec["unit"],
        {tuple(row[:3]):row[3] for row in spec["N"]},
        {k:field(v) for k,v in F.items()}, {k:field(v) for k,v in seeds.items()},
        parameters["generators"], parameters["steps"], field.K,
        copy=parameters.get("copy",1))
    return dict(spec, R={"|".join(map(str,k)):algebra.serialize(v,field=field.K)
                        for k,v in R.items()})
