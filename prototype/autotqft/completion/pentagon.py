"""Coefficient-independent matrix-pentagon equations for optional research.

These functions enumerate mathematical coordinates and signed products, not
polynomial ideals, solver states or category verdicts. Labels are distinct
hashable objects; fusion maps (a,b,c) to nonnegative integers (absent means 0).
There is no commutativity or multiplicity-free assumption.

F keys are (a,b,c,d,e,f,alpha,beta,gamma,delta): row (e,alpha,beta),
column (f,gamma,delta), all multiplicity indices one-based. The caller supplies
coefficients and the appropriate unit convention. Missing F values must stay
unknown or cause an error, never silently become zero. Satisfying selected
equations alone does not establish a complete category.
"""

from itertools import product


def pentagon_coordinates(labels, fusion, *, inputs=None, outputs=None):
    """Yield all boundary path pairs for the explicitly selected pentagons.

    ``inputs=(a,b,c,d)`` selects one ordered quadruple; omitted means all.
    ``outputs`` selects an ordered subset of labels; omitted means all.
    Each result is (a,b,c,d,e,f,g,k,l,m1,m2,m3,n1,r1,r2):
    left path (((a b)_f c)_g d)_e and right path (a (b (c d)_l)_k)_e.
    No equation is sampled, deduplicated or assumed trivial. Only the current
    quadruple's nonempty tree lists are materialized. Input checks establish
    the coordinate domain, not associativity or categorifiability of fusion.
    """
    labels = tuple(labels)
    label_set = set(labels)
    if not labels or len(label_set) != len(labels):
        raise ValueError("pentagon labels must be nonempty and distinct")
    products, right_inputs = {}, {}
    for key, n in fusion.items():
        if (not isinstance(key, tuple) or len(key) != 3
                or any(label not in label_set for label in key)
                or type(n) is not int or n < 0):
            raise ValueError("fusion needs labelled triples and nonnegative integer multiplicities")
        if n:
            a,b,c = key
            products.setdefault((a,b), []).append((c,n))
            right_inputs.setdefault((a,c), []).append((b,n))
    # Index sparse support once, preserving the declared label order regardless
    # of fusion-dict insertion order. No rank-cubed dense tensor is built.
    order = {label:i for i,label in enumerate(labels)}
    for index in (products, right_inputs):
        for entries in index.values():
            entries.sort(key=lambda row:order[row[0]])
    if inputs is None:
        quadruples = product(labels, repeat=4)
    else:
        inputs = tuple(inputs)
        if len(inputs) != 4 or any(label not in label_set for label in inputs):
            raise ValueError("pentagon inputs must be four known labels")
        quadruples = (inputs,)
    outputs = labels if outputs is None else tuple(outputs)
    if len(set(outputs)) != len(outputs) or any(e not in label_set for e in outputs):
        raise ValueError("pentagon outputs must be distinct known labels")

    for a, b, c, d in quadruples:
        left, right = {}, {}
        for f, p in products.get((a, b), ()):
            for g, q in products.get((f, c), ()):
                for e, r in products.get((g, d), ()):
                    left.setdefault(e, []).append((f, g, p, q, r))
        for ell, p in products.get((c, d), ()):
            for k, q in products.get((b, ell), ()):
                right.setdefault(k, []).append((ell, p, q))
        for e in outputs:
            for f, g, m1, m2, m3 in left.get(e, ()):
                for k, r2 in right_inputs.get((a, e), ()):
                    for ell, n1, r1 in right.get(k, ()):
                        for indices in product(*(range(1, n + 1)
                                for n in (m1, m2, m3, n1, r1, r2))):
                            yield (a, b, c, d, e, f, g, k, ell, *indices)


def pentagon_terms(labels, fusion, coordinate):
    """Yield (sign, F-key tuple) terms of one complete pentagon residual.

    ``coordinate`` is an admissible path pair as returned above; ``labels``
    and ``fusion`` describe the same domain. Both sides include every internal
    simple and multiplicity index. Terms have degree two (+) or three (-)
    before substitution. Evaluation and any unit simplification belong to the
    caller; this function does not inspect or infer coefficient values.
    """
    a, b, c, d, e, f, g, k, ell, m1, m2, m3, n1, r1, r2 = coordinate
    for n2 in range(1, fusion.get((f, ell, e), 0) + 1):
        yield 1, (
            (f, c, d, e, g, ell, m2, m3, n1, n2),
            (a, b, ell, e, f, k, m1, n2, r1, r2))
    for h in labels:
        for s1, s2, t1 in product(
                range(1, fusion.get((b, c, h), 0) + 1),
                range(1, fusion.get((a, h, g), 0) + 1),
                range(1, fusion.get((h, d, k), 0) + 1)):
            yield -1, (
                (a, b, c, g, f, h, m1, m2, s1, s2),
                (a, h, d, e, g, k, s2, m3, t1, r2),
                (b, c, d, k, h, ell, s1, t1, n1, r1))
