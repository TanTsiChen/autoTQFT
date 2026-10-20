"""Small exact augmentation-module calculations for hereditary bounds."""
from itertools import combinations
import numpy as np
from algebra import bits, echelon, nullspace, pack, rank, reduce, span


def complement(small, large):
    base = echelon(small)
    result = []
    for x in large:
        if reduce(x, base):
            result.append(x)
            base = echelon(base+[x])
    return result


def coordinates(x, basis):
    value = 0
    for i in reversed(range(len(basis))):
        y = basis[i]
        if x >> (y.bit_length()-1) & 1:
            x ^= y
            value ^= 1 << i
    assert x == 0
    return value


def filtration(engine, matrices):
    aa = [(s-engine.identity) % 2 for s in matrices]
    layers = [[]]
    while len(layers[-1]) != 40:
        perp = np.array([bits(x, 40) for x in nullspace(layers[-1], 40)], dtype=np.int64).reshape(-1, 40)
        new = nullspace([pack(row) for a in aa for row in perp @ a.T], 40)
        assert len(new) > len(layers[-1])
        layers.append(new)
    return aa, layers


def difference_tensors(aa, layers, degree):
    """Return F-valued tensors on a complement of T_degree in T_(degree+1)."""
    n = len(aa)
    fixed = echelon(layers[1])
    top = complement(layers[degree], layers[degree+1])
    vv = np.array([bits(x, 40) for x in top], dtype=np.int64).reshape(-1, 40)
    tuples = list(combinations(range(n), degree))
    # Contraction columns in C*: all degree-1 remaining arguments, F coordinates.
    contractions = list(combinations(range(n), degree-1))
    places = {x: i for i, x in enumerate(contractions)}
    result = [[0]*(len(contractions)*len(fixed)) for _ in top]
    for inds in tuples:
        values = vv
        for i in inds:
            values = values @ aa[i] % 2
        for j, row in enumerate(values):
            word = coordinates(pack(row), fixed)
            for i in inds:
                rest = tuple(k for k in inds if k != i)
                for k in range(len(fixed)):
                    if word >> k & 1:
                        result[j][places[rest]*len(fixed)+k] ^= 1 << i
    return top, result


def tensor_spectrum(tensors):
    from collections import Counter
    counts = Counter()
    value = [0]*len(tensors[0])
    previous = 0
    for i in range(1, 1 << len(tensors)):
        gray = i ^ (i >> 1)
        change = (gray ^ previous).bit_length()-1
        previous = gray
        value = [x ^ y for x, y in zip(value, tensors[change])]
        counts[rank(value)] += 1
    return dict(sorted(counts.items()))
