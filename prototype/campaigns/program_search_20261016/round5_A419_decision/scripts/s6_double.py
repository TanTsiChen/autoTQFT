"""Certify every fusion coefficient of the untwisted Drinfeld double of S6.

No input character table or previous fusion computation is used. Centralizer
characters are induced from cyclic wreath products; symmetric-group characters
use Murnaghan--Nakayama. The double S-matrix swaps commuting-pair orbits.
All character arithmetic is integral in Z[zeta_60], then Verlinde is evaluated
exactly in Q(sqrt(5)). Integer overflow bounds are checked before numpy products.
"""
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import permutations, product
from math import factorial, prod
import sys

import numpy as np
import sympy as sp

from common import OUT, save
from groups import compose, inverse


@lru_cache(None)
def partitions(n, lower=1):
    if not n:
        return ((),)
    return tuple((j,) + tail for j in range(lower, n + 1)
                 for tail in partitions(n - j, j))


@lru_cache(None)
def symmetric_character(lam, mu):
    """Integer Murnaghan--Nakayama, with border strips checked as cell sets."""
    assert sum(lam) == sum(mu)
    if not mu:
        return 1
    outer = {(i, j) for i, length in enumerate(reversed(lam))
             for j in range(length)}
    value = 0
    for nu in partitions(sum(lam) - mu[-1]):
        inner = {(i, j) for i, length in enumerate(reversed(nu))
                 for j in range(length)}
        if not inner <= outer:
            continue
        strip = outer - inner
        if any({(i + 1, j), (i, j + 1), (i + 1, j + 1)} <= strip
               for i, j in strip):
            continue
        todo = [next(iter(strip))]
        reached = set(todo)
        for i, j in todo:
            for cell in [(i - 1, j), (i + 1, j), (i, j - 1), (i, j + 1)]:
                if cell in strip and cell not in reached:
                    reached.add(cell)
                    todo.append(cell)
        if reached == strip:
            value += (-1) ** (len({i for i, j in strip}) - 1) * symmetric_character(nu, mu[:-1])
    return value


def cycles(p):
    unseen = set(range(len(p)))
    out = []
    while unseen:
        a = min(unseen)
        cycle = []
        while a in unseen:
            unseen.remove(a)
            cycle.append(a)
            a = p[a]
        out.append(tuple(cycle))
    return tuple(sorted(out, key=lambda x: (len(x), x)))


def representative(lam):
    p = bytearray(range(sum(lam)))
    start = 0
    for length in lam:
        for a in range(start, start + length):
            p[a] = start + (a - start + 1) % length
        start += length
    return bytes(p)


def canonicalize(p):
    """Return (cycle type, t) with p = t representative(type) t^-1."""
    cs = cycles(p)
    return tuple(map(len, cs)), bytes(v for c in cs for v in c)


def conjugate(a, b):
    return compose(compose(a, b), inverse(a))


# Coordinates of zeta_60 in the power basis modulo Phi_60.
variable = sp.Symbol('z')
modulus = [int(v) for v in reversed(sp.Poly(sp.cyclotomic_poly(60, variable), variable).all_coeffs())]
degree = len(modulus) - 1
ZERO = (0,) * degree
ONE = (1,) + (0,) * (degree - 1)


def reduce_polynomial(values):
    out = list(values) + [0] * max(0, degree - len(values))
    for i in range(len(out) - 1, degree - 1, -1):
        v = out[i]
        if v:
            for j in range(degree):
                out[i - degree + j] -= v * modulus[j]
    return tuple(out[:degree])


PHASE = tuple(reduce_polynomial([0] * i + [1]) for i in range(60))


def add(a, b):
    return tuple(x + y for x, y in zip(a, b))


def scale(a, n):
    return tuple(n * x for x in a)


@lru_cache(None)
def multiply(a, b):
    out = [0] * (2 * degree - 1)
    for i, v in enumerate(a):
        if v:
            for j, w in enumerate(b):
                if w:
                    out[i + j] += v * w
    return reduce_polynomial(out)


@lru_cache(None)
def conjugate_scalar(a):
    out = ZERO
    for j, v in enumerate(a):
        if v:
            out = add(out, scale(PHASE[-j % 60], v))
    return out


@lru_cache(None)
def multipartitions(n, colors):
    if not colors:
        return ((),) if not n else ()
    return tuple((p,) + rest for size in range(n + 1)
                 for p in partitions(size)
                 for rest in multipartitions(n - size, colors - 1))


def wreath_coordinates(g, x):
    by_length = defaultdict(list)
    for cycle in cycles(g):
        by_length[len(cycle)].append(cycle)
    coordinates = []
    for length, blocks in sorted(by_length.items()):
        lookup = {v: (j, u) for j, block in enumerate(blocks)
                  for u, v in enumerate(block)}
        mapped = [lookup[x[block[0]]] for block in blocks]
        sigma = tuple(j for j, u in mapped)
        shifts = tuple(u for j, u in mapped)
        for i, block in enumerate(blocks):
            assert all(x[v] == blocks[sigma[i]][(u + shifts[i]) % length]
                       for u, v in enumerate(block))
        coordinates.append((length, sigma, shifts))
    return tuple(coordinates)


@lru_cache(None)
def wreath_character(labels, coordinates):
    """Little-group induction from C_l^m to C_l wr S_m."""
    length, sigma, shifts = coordinates
    multiplicities = tuple(map(sum, labels))
    sigma_cycles = cycles(sigma)
    out = ZERO
    for coloring in product(range(length), repeat=len(sigma)):
        if tuple(coloring.count(j) for j in range(length)) != multiplicities:
            continue
        if any(coloring[i] != coloring[sigma[i]] for i in range(len(sigma))):
            continue
        coefficient = prod(symmetric_character(labels[j], tuple(sorted(
            len(c) for c in sigma_cycles if coloring[c[0]] == j)))
                           for j in range(length))
        exponent = (60 // length) * sum(j * u for j, u in zip(coloring, shifts))
        out = add(out, scale(PHASE[exponent % 60], coefficient))
    return out


def centralizer_table(g, group):
    elements = [x for x in group if compose(g, x) == compose(x, g)]
    remaining = set(elements)
    reps, sizes, class_lookup = [], [], {}
    while remaining:
        x = min(remaining)
        orbit = {conjugate(h, x) for h in elements}
        assert orbit <= remaining
        remaining -= orbit
        index = len(reps)
        class_lookup.update((v, index) for v in orbit)
        reps.append(x)
        sizes.append(len(orbit))
    factors = sorted(Counter(map(len, cycles(g))).items())
    labels = list(product(*(multipartitions(m, length) for length, m in factors)))
    assert len(labels) == len(reps)
    chars = []
    for label in labels:
        row = []
        for x in reps:
            v = ONE
            for part, coords in zip(label, wreath_coordinates(g, x)):
                v = multiply(v, wreath_character(part, coords))
            row.append(v)
        chars.append(row)
    for i, row in enumerate(chars):
        for j, other in enumerate(chars):
            inner = ZERO
            for size, a, b in zip(sizes, row, other):
                inner = add(inner, scale(multiply(a, conjugate_scalar(b)), size))
            assert inner == scale(ONE, len(elements) if i == j else 0)
    identity_col = class_lookup[bytes(range(len(g)))]
    degrees = []
    for row in chars:
        assert not any(row[identity_col][1:]) and row[identity_col][0] > 0
        degrees.append(row[identity_col][0])
    assert sum(d * d for d in degrees) == len(elements)
    return dict(representative=g, order=len(elements), reps=reps, sizes=sizes,
                lookup=class_lookup, labels=labels, chars=chars, degrees=degrees)


def main():
    assert '<local-python-env>' in sys.executable
    n = 6
    order = factorial(n)
    group = [bytes(p) for p in permutations(range(n))]
    types = partitions(n)
    tables = [centralizer_table(representative(lam), group) for lam in types]
    print('All 11 centralizer character tables pass exact orthogonality', flush=True)
    type_index = {lam: i for i, lam in enumerate(types)}
    offsets, orbit_offsets, simples, orbits, dimensions = [], [], [], [], []
    for i, table in enumerate(tables):
        offsets.append(len(simples))
        orbit_offsets.append(len(orbits))
        for j, label in enumerate(table['labels']):
            simples.append(dict(cycle_type=types[i], wreath_labels=label,
                                dimension=order // table['order'] * table['degrees'][j]))
            dimensions.append(simples[-1]['dimension'])
        for j, x in enumerate(table['reps']):
            orbits.append((i, j))
    rank = len(simples)
    assert rank == len(orbits) == 92
    assert sum(d * d for d in dimensions) == order * order
    swapped = []
    weights = []
    for i, j in orbits:
        table = tables[i]
        x = table['reps'][j]
        lam, t = canonicalize(x)
        ii = type_index[lam]
        assert conjugate(t, tables[ii]['representative']) == x
        jj = tables[ii]['lookup'][conjugate(inverse(t), table['representative'])]
        swapped.append(orbit_offsets[ii] + jj)
        weights.append(order // table['order'] * table['sizes'][j])
    assert all(swapped[swapped[u]] == u and weights[u] == weights[swapped[u]]
               for u in range(rank))
    # A = |G| S. Characters live on the conjugacy orbits of commuting pairs.
    A = [[ZERO for j in range(rank)] for i in range(rank)]
    for u, (i, j) in enumerate(orbits):
        ii, jj = orbits[swapped[u]]
        left = tables[i]['chars']
        right = tables[ii]['chars']
        for a in range(len(left)):
            for b in range(len(right)):
                term = scale(multiply(conjugate_scalar(left[a][j]),
                                      conjugate_scalar(right[b][jj])), weights[u])
                ia, ib = offsets[i] + a, offsets[ii] + b
                A[ia][ib] = add(A[ia][ib], term)
    root5 = add(ONE, scale(add(PHASE[12], PHASE[48]), 2))
    assert multiply(root5, root5) == scale(ONE, 5)
    pivot = next(j for j in range(1, degree) if root5[j])
    a0 = np.zeros((rank, rank), dtype=np.int64)
    a1 = a0.copy()
    for i, row in enumerate(A):
        for j, value in enumerate(row):
            assert value[pivot] % root5[pivot] == 0
            b = value[pivot] // root5[pivot]
            residual = add(value, scale(root5, -b))
            assert not any(residual[1:])
            a0[i, j], a1[i, j] = residual[0], b
    assert np.array_equal(a0, a0.T) and np.array_equal(a1, a1.T)
    norm = max(int(np.max(np.abs(a0))), int(np.max(np.abs(a1))))
    assert 6 * rank * norm ** 2 < 2**63
    assert np.array_equal(a0 @ a0 + 5 * (a1 @ a1), order**2 * np.eye(rank, dtype=np.int64))
    assert not np.any(a0 @ a1 + a1 @ a0)
    trivial_local = next(i for i, row in enumerate(tables[0]['chars']) if all(v == ONE for v in row))
    unit = offsets[0] + trivial_local
    assert not np.any(a1[unit]) and list(a0[unit]) == dimensions
    assert all(order % d == 0 for d in dimensions)
    weights = np.array([order // d for d in dimensions], dtype=np.int64)
    # Conservative bound for every dot product below, including intermediates.
    overflow_bound = 36 * rank * norm ** 3 * int(max(weights))
    assert overflow_bound < 2**63
    tensor = np.empty((rank, rank, rank), dtype=np.int16)
    for i in range(rank):
        t0 = weights * (a0 * a0[i] + 5 * a1 * a1[i])
        t1 = weights * (a0 * a1[i] + a1 * a0[i])
        n0 = t0 @ a0.T + 5 * (t1 @ a1.T)
        n1 = t0 @ a1.T + t1 @ a0.T
        assert not np.any(n1)
        assert not np.any(n0 % order**3)
        coefficients = n0 // order**3
        assert int(coefficients.min()) >= 0 and int(coefficients.max()) < 2**15
        tensor[i] = coefficients
    assert np.array_equal(tensor[unit], np.eye(rank, dtype=np.int16))
    assert np.array_equal(tensor, tensor.transpose(1, 0, 2))
    assert np.array_equal(tensor, tensor.transpose(0, 2, 1))
    dims = np.array(dimensions, dtype=np.int64)
    assert np.array_equal(tensor.astype(np.int64) @ dims, dims[:, None] * dims[None, :])
    maximum = int(tensor.max())
    witnesses = np.argwhere(tensor == maximum)
    assert maximum == 13
    np.savez_compressed(OUT / 's6_double_fusion_tensor.npz', fusion=tensor,
                        S_times_720_rational=a0, S_times_720_sqrt5=a1)
    save('s6_double_fusion.json', dict(
        status='EXACT_INDEPENDENTLY_COMPUTED', group='S6', order=order,
        double_rank=rank, global_dimension=order**2, maximum=maximum,
        coefficient_count=rank**3, coefficient_histogram=dict(sorted(Counter(map(int, tensor.ravel())).items())),
        method='Wreath-product induction, Murnaghan--Nakayama, commuting-pair Fourier transform, exact Verlinde',
        field='Q(sqrt(5)); intermediate characters in Z[zeta_60]',
        unit_index=unit, simples=simples, maximum_witness_count=len(witnesses),
        first_witness_indices=witnesses[:10].tolist(),
        first_witness_labels=[simples[int(i)] for i in witnesses[0]],
        S_times_720_rational=a0.tolist(), S_times_720_sqrt5=a1.tolist(),
        overflow_bound=overflow_bound,
        checks=['All centralizer character tables exactly orthogonal',
                'Commuting-pair swap is an involution preserving weights',
                'S symmetric and S^2=I exactly', 'Correct unit row and dimensions',
                'All 778688 Verlinde coefficients are nonnegative integers',
                'Unit, tensor symmetry and dimension identities']))
    print('Certified D(S6) maximum:', maximum, 'over', rank**3, 'coefficients', flush=True)


if __name__ == '__main__':
    main()
