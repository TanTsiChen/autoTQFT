"""Coefficient-independent matrix hexagons for optional F/R research.

F uses source-row/target-column ten-component keys; R uses
(a,b,c,alpha,beta), with one-based multiplicity indices. No scalar arithmetic,
solver, unit simplification or category verdict belongs here. Missing values
remain symbolic or errors in the caller, never implicitly zero.
"""

from itertools import product


def hexagon_coordinates(labels, fusion, *, inputs=None, outputs=None):
    """Yield all path pairs for the selected ordered (a,b,c) and output d.

Each coordinate is (a,b,c,d,e,g,alpha,beta,gamma,delta), from
((c a)_e b)_d to (a (b c)_g)_d. Absent fusion triples mean zero.
The domain requires commutative fusion multiplicities for invertible braiding,
but does not check fusion associativity or categorifiability. Both hexagon
orientations have this same domain. No equation is assumed trivial or sampled.
"""
    labels = tuple(labels)
    label_set = set(labels)
    if not labels or len(label_set) != len(labels):
        raise ValueError("hexagon labels must be nonempty and distinct")
    products, right_inputs = {}, {}
    for key, n in fusion.items():
        if (not isinstance(key, tuple) or len(key) != 3
                or any(label not in label_set for label in key)
                or type(n) is not int or n < 0):
            raise ValueError("fusion needs labelled triples and nonnegative integer multiplicities")
        a,b,c = key
        if n != fusion.get((b,a,c), 0):
            raise ValueError("matrix hexagons require commutative fusion multiplicities")
        if n:
            products.setdefault((a,b), []).append((c,n))
            right_inputs.setdefault((a,c), []).append((b,n))
    order = {label:i for i,label in enumerate(labels)}
    for index in (products, right_inputs):
        for entries in index.values():
            entries.sort(key=lambda row:order[row[0]])
    if inputs is None:
        triples = product(labels, repeat=3)
    else:
        inputs = tuple(inputs)
        if len(inputs) != 3 or any(label not in label_set for label in inputs):
            raise ValueError("hexagon inputs must be three known labels")
        triples = (inputs,)
    outputs = labels if outputs is None else tuple(outputs)
    if len(set(outputs)) != len(outputs) or any(d not in label_set for d in outputs):
        raise ValueError("hexagon outputs must be distinct known labels")
    for a,b,c in triples:
        left = {}
        for e,p in products.get((c,a), ()):
            for d,q in products.get((e,b), ()):
                left.setdefault(d, []).append((e,p,q))
        for d in outputs:
            for e,p,q in left.get(d, ()):
                for al,be in product(range(1,p+1),range(1,q+1)):
                    for g,s in right_inputs.get((a,d), ()):
                        r = fusion.get((b,c,g), 0)
                        for ga,de in product(range(1,r+1),range(1,s+1)):
                            yield (a,b,c,d,e,g,al,be,ga,de)


def hexagon_terms(labels, fusion, coordinate, *, inverse=False):
    """Yield (sign, tuple of (table, key)) products for one full residual.

Tables are ``F`` and ``R``. With inverse=True the braid c_xy is replaced by
(c_yx)^-1: the table is ``R_inverse`` and its labels are reversed. Its value is
an entry of the inverse of the whole R_yx block, NOT the reciprocal of an
entry or the inverse of R_xy. Do not transpose the requested inverse entry.
If these entries are auxiliary unknowns, the method must separately impose
the matrix inverse identities. Selected equations alone do not prove
invertibility, completeness, coherence, unitarity or a category.

The coordinate must belong to hexagon_coordinates for the same fusion domain.
Strict-unit values and missing coefficients are the caller's responsibility.
"""
    if type(inverse) is not bool:
        raise ValueError("inverse must be Boolean")
    a,b,c,d,e,g,al,be,ga,de = coordinate

    def braid(x,y,z,i,j):
        return ("R_inverse", (y,x,z,i,j)) if inverse else ("R", (x,y,z,i,j))

    for i,j in product(range(1,fusion.get((a,c,e),0)+1),
                       range(1,fusion.get((c,b,g),0)+1)):
        yield 1, (braid(c,a,e,al,i),
                  ("F", (a,c,b,d,e,g,i,be,j,de)), braid(c,b,g,j,ga))
    for f in labels:
        for s,t,v in product(range(1,fusion.get((a,b,f),0)+1),
                             range(1,fusion.get((c,f,d),0)+1),
                             range(1,fusion.get((f,c,d),0)+1)):
            yield -1, (("F", (c,a,b,d,e,f,al,be,s,t)),
                       braid(c,f,d,t,v), ("F", (a,b,c,d,f,g,s,v,ga,de)))
