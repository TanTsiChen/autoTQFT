"""Experimental R reconstruction from generator braidings, not a verifier.

Fix complete F and the bases of every fusion space. For each simple c, supply
R(c,g) for generators g. If f is a summand of a*b with a,b already reached,
the forward hexagon forces R(c,f) as a diagonal spectator block of
F(c,a,b)^-1 [R(c,a) F(a,c,b) R(c,b)] F(a,b,c)^-1.
Alternatively, supplied R(g,h) on generator pairs first determines generator-
side values using the second hexagon, then uses the same reconstruction.
This proves at most uniqueness of a compatible extension. Arbitrary seeds
can violate the omitted spectator blocks, other hexagons or invertibility.
Every resulting category still needs the unchanged complete verifier.
"""
from functools import cache
from itertools import product

from sympy.polys.matrices import DomainMatrix as DM


def fixed_inverse(matrix):
    """Invert supplied F in its coefficient field, not in unknown R variables.

    A polynomial search ring may carry the unknown braiding. Its F entries
    must still be constants: convert_to refuses an unknown-dependent F block.
    Numeric reconstruction already uses a field and takes the ordinary path.
    """
    K = matrix.domain
    base = K.domain if K.is_PolynomialRing else K
    return matrix.convert_to(base).inv().convert_to(K)


def reverse_composites(labels, fusion, value, K, *, inputs=None):
    """Compose c_(a tensor b),c using known F and R(a,c), R(b,c).

    Put A=F(c,a,b), B=F(a,b,c), C=F(a,c,b). The reverse-braiding
    equation is S^-1 C T^-1 = A D^-1 B, with S=R(a,c), T=R(b,c)
    and D the spectator-diagonal R(f,c). For invertible braidings it is
    equivalent to B T C^-1 S A - D = 0. Only the *fixed* F matrix C is
    inverted in this implementation. It is a necessary condition, not an
    invertibility test, and introduces neither unknown poles nor divisions.
    Yield all spectator blocks of B T C^-1 S A, with their row/column paths.
    The caller either extracts a candidate summand or checks the entire matrix.
    """
    n = lambda a,b,c: fusion.get((a,b,c),0)

    @cache
    def associator(a,b,c,d):
        left = [(e,i,j) for e in labels for i in range(1,n(a,b,e)+1)
                for j in range(1,n(e,c,d)+1)]
        right = [(g,k,l) for g in labels for k in range(1,n(b,c,g)+1)
                 for l in range(1,n(a,g,d)+1)]
        matrix = DM([[value('F',(a,b,c,d,e,g,i,j,k,l))
                      for g,k,l in right] for e,i,j in left],
                    (len(left),len(right)),K)
        return left,right,matrix

    def braid(source,target,a,b):
        return DM([[value('R',(a,b,e,i,k)) if e==g and j==l else K.zero
                    for g,k,l in target] for e,i,j in source],
                  (len(source),len(target)),K)

    triples = product(labels,repeat=3) if inputs is None else (inputs,)
    blocks = ((a,b,c,d) for a,b,c in triples for d in labels
              if any(n(c,a,e)*n(e,b,d) for e in labels))
    for a,b,c,d in blocks:
        start,middle_left,A = associator(c,a,b,d)
        middle_right,end,B = associator(a,b,c,d)
        swapped_start,swapped_end,C = associator(a,c,b,d)
        S = braid(swapped_start,start,a,c)
        T = braid(end,swapped_end,b,c)
        yield (a,b,c,d),middle_right,middle_left,B*T*fixed_inverse(C)*S*A


def coefficients(F, R, unit, K):
    """Exact fixed F and current R, with strict-unit values only."""
    def value(table,key):
        if table == 'R':
            return K.convert(int(key[3] == key[4])) if unit in key[:2] else R[key]
        a,b,c,d,e,f,i,j,k,l = key
        if a == unit: return K.convert(int(e == b and f == d and j == k))
        if b == unit: return K.convert(int(e == a and f == c and j == l))
        if c == unit: return K.convert(int(e == d and f == b and i == l))
        return F[key]
    return value


def reconstruct_from_pairs(labels, unit, fusion, F, seeds, generators, steps, K, *, copy=1):
    """Generator-pair R -> generator-side R -> complete unverified R.

    The second hexagon first propagates the first argument against each
    generator. The existing first-hexagon construction then propagates the
    second argument. This proves uniqueness *if* a compatible braiding exists;
    chosen diagonal spectator blocks do not certify any of the other equations.
    """
    generators,steps = tuple(generators),tuple(tuple(step) for step in steps)
    if type(copy) is not int or copy < 1:
        raise ValueError('positive spectator copy required')
    if (not generators or len(set(generators))!=len(generators)
            or any(g not in labels or g==unit for g in generators)):
        raise ValueError('distinct nonunit generators required')
    expected = {(a,b,c,i,j) for a,b in product(generators,repeat=2) for c in labels
                for i,j in product(range(1,fusion.get((a,b,c),0)+1),repeat=2)}
    if set(seeds)!=expected:
        raise ValueError('missing or extra generator-pair R coordinates')
    R = dict(seeds)
    value = coefficients(F,R,unit,K)
    known = {unit,*generators}
    for target,a,b in steps:
        if (target not in labels or target in known or a not in known or b not in known
                or not fusion.get((a,b,target),0)):
            raise ValueError('invalid generation step')
        spectator = min(copy,fusion[a,b,target])
        for g in generators:
            for (_,_,_,d),rows,columns,forced in reverse_composites(
                    labels,fusion,value,K,inputs=(a,b,g)):
                size = fusion.get((target,g,d),0)
                values = forced.to_list()
                for i,j in product(range(1,size+1),repeat=2):
                    R[target,g,d,i,j] = values[
                        rows.index((target,spectator,i))][columns.index((target,spectator,j))]
        known.add(target)
    # This existing owner also checks the full domain and generation contract.
    return reconstruct(labels,unit,fusion,F,R,generators,steps,K,copy=copy)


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
    value = coefficients(F,R,unit,K)

    @cache
    def associator(a,b,c,d):
        left = [(e,i,j) for e in labels for i in range(1,n(a,b,e)+1)
                for j in range(1,n(e,c,d)+1)]
        right = [(g,k,l) for g in labels for k in range(1,n(b,c,g)+1)
                 for l in range(1,n(a,g,d)+1)]
        if len(left) != len(right):
            raise ValueError("fusion path dimensions disagree")
        matrix = DM([[value('F',(a,b,c,d,e,g,i,j,k,l)) for g,k,l in right]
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
                long = DM([[sum((value('R',(c,a,e,al,i))*value('F',(a,c,b,d,e,g,i,be,j,de))
                                *value('R',(c,b,g,j,ga))
                                for i in range(1,n(a,c,e)+1)
                                for j in range(1,n(c,b,g)+1)), K.zero)
                            for g,ga,de in end] for e,al,be in source],
                          (len(source),len(end)), K)
                forced = (fixed_inverse(A)*long*fixed_inverse(B)).to_list()
                for i,j in product(range(1,size+1), repeat=2):
                    R[c,target,d,i,j] = forced[
                        middle_left.index((target,spectator,i))][
                        middle_right.index((target,spectator,j))]
        observe("second_label", target, len(R))
    return R


def construct(parameters):
    """Confined entry: complete F and side (default) or pair R seeds in partial.json."""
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
    scope = parameters.get("seed_scope","side")
    if scope not in ("side","pairs"):
        raise ValueError("seed_scope must be side or pairs")
    operation = reconstruct_from_pairs if scope=="pairs" else reconstruct
    R = operation(spec["labels"], spec["unit"],
        {tuple(row[:3]):row[3] for row in spec["N"]},
        {k:field(v) for k,v in F.items()}, {k:field(v) for k,v in seeds.items()},
        parameters["generators"], parameters["steps"], field.K,
        copy=parameters.get("copy",1))
    return dict(spec, R={"|".join(map(str,k)):algebra.serialize(v,field=field.K)
                        for k,v in R.items()})
