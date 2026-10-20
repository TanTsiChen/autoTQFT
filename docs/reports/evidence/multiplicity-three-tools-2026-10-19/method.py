"""Untrusted, bounded Rep(H_27) construction; not a registered constructor.

The control tests complete F construction from group actions with genuine
multiplicity three. H_27 and its representation category are known objects;
neither novelty nor unitarity in these coordinates is claimed.
"""
from itertools import product
import json
import time

import sympy as S
from sympy.polys.matrices import DomainMatrix as DM
from autotqft_method_kit import exact_algebraic, presentation, tensor_basis


def construct(parameters):
    assert parameters == {"order": 27}
    started = time.monotonic()
    tensor, algebra = tensor_basis(), exact_algebraic()
    field = S.QQ.algebraic_field((-1 + S.sqrt(3)*S.I)/2)
    phase = field.unit
    assert phase**2 + phase + field.one == field.zero
    elements = list(product(range(3), repeat=3))
    index = {g: i for i, g in enumerate(elements)}

    def multiply(g, h):
        a, b, c = g
        x, y, z = h
        return ((a+x) % 3, (b+y) % 3, (c+z+a*y) % 3)

    inverse = [index[(-a % 3, -b % 3, (-c+a*b) % 3)] for a,b,c in elements]
    assert all(multiply(g, elements[inverse[i]]) == elements[0]
               for i,g in enumerate(elements))
    assert all(multiply(multiply(g,h),k) == multiply(g,multiply(h,k))
               for g,h,k in product(elements, repeat=3))
    labels = [f"L{a}{b}" for a,b in product(range(3), repeat=2)] + ["X1", "X2"]
    unit = labels[0]
    dimensions = {a: 1 if a.startswith("L") else 3 for a in labels}
    actions = {}
    for u,v in product(range(3), repeat=2):
        actions[f"L{u}{v}"] = [DM.from_dok({(0,0): phase**((u*a+v*b) % 3)},
                                           (1,1), field) for a,b,c in elements]
    for k in (1,2):
        actions[f"X{k}"] = [DM.from_dok({((j+b) % 3,j): phase**(k*(c+a*j) % 3)
                                         for j in range(3)}, (3,3), field)
                              for a,b,c in elements]
    for a in labels:
        assert actions[a][0] == DM.eye(dimensions[a], field)
        assert all(actions[a][i]*actions[a][j] == actions[a][index[multiply(g,h)]]
                   for i,g in enumerate(elements) for j,h in enumerate(elements))
    characters = {a: [sum((m[i][i] for i in range(dimensions[a])), field.zero)
                       for m in (matrix.to_list() for matrix in actions[a])]
                  for a in labels}
    assert sum(d*d for d in dimensions.values()) == len(elements)
    assert all(sum((characters[a][i]*characters[b][inverse[i]] for i in range(27)),
                   field.zero) == field(27*int(a == b)) for a,b in product(labels, repeat=2))

    def observe(phase, completed, total):
        print(json.dumps({"phase": phase, "completed": completed, "total": total,
                          "seconds": round(time.monotonic()-started, 3)}), flush=True)

    observe("GROUP_AND_CHARACTERS", 1, 1)
    fusion, maps = {}, {}
    for ordinal,(a,b) in enumerate(product(labels, repeat=2), 1):
        images = [tensor.kronecker(x,y) for x,y in zip(actions[a],actions[b])]
        for c in labels:
            value = sum((characters[a][i]*characters[b][i]*characters[c][inverse[i]]
                         for i in range(27)), field.zero)/field(27)
            n = field.to_sympy(value)
            assert n.is_Integer and n >= 0
            if not n:
                continue
            fusion[a,b,c] = int(n)
            if a == unit or b == unit:
                assert c == (b if a == unit else a) and n == 1
                basis = [DM.eye(dimensions[c], field)]
            else:
                basis = tensor.reynolds_basis(actions[c], images, inverse, int(n), projections=True)
            assert all(t*m == r*t for t in basis for m,r in zip(images,actions[c]))
            maps[a,b,c] = basis
        whole = DM.vstack(*(t for c in labels for t in maps.get((a,b,c), [])))
        size = dimensions[a]*dimensions[b]
        assert whole.shape == (size,size) and whole.det() != field.zero
        if b == labels[-1]:
            observe("SPLITTING_BASES", ordinal, len(labels)**2)
    assert len(fusion) == 137 and max(fusion.values()) == 3
    assert fusion["X1","X1","X2"] == fusion["X2","X2","X1"] == 3
    encoded = {}

    def encode(value):
        if value not in encoded:
            encoded[value] = algebra.serialize(value, field=field)
        return encoded[value]

    F, R = tensor.recouple(labels, dimensions, maps, fusion, field,
                           encode=encode, projections=True, observe=observe)
    assert len(F) == 2408 and not R
    observe("COMPLETE_NF", len(F), len(F))
    return presentation(labels, unit, [(*key,n) for key,n in fusion.items()], F,
                        ring="Rep-H27", cat="known-H27-control",
                        indexing="multiplicity@v2")
