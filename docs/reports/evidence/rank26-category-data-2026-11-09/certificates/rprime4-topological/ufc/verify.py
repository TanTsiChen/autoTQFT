"""Replay the complete rank-six unitary fusion-category certificate.

Only the Python standard library and python-flint are required. No saved
verdict is accepted as evidence. All paths are relative to this file.
Stored F matrices have left-tree rows and right-tree columns. They map
right-tree coefficient columns to left-tree coefficient columns.
"""
from collections import Counter
from fractions import Fraction
from functools import lru_cache
from pathlib import Path
import argparse
import copy
import hashlib
import itertools
import json
import lzma
import math
import platform
import resource
import sys
import time

import flint
from flint import fmpq, fmpq_mat, fmpq_poly

BASE = Path(__file__).resolve().parent
MOD = fmpq_poly([1, 0, 0, 0, -1, 0, 0, 0, 1])
ZERO, ONE, W = fmpq_poly(), fmpq_poly([1]), fmpq_poly([0, 1])
LABELS = ['1', 'g', 'h', 'gh', 'X', 'Y']


class CertificateError(Exception):
    pass


def require(condition, message):
    if not condition:
        raise CertificateError(message)


def no_duplicate_keys(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, f'duplicate JSON key: {key}')
        result[key] = value
    return result


def parse(raw):
    return json.loads(raw, object_pairs_hook=no_duplicate_keys)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def mul(a, b):
    if not a or not b:
        return ZERO
    if a == ONE:
        return b
    if b == ONE:
        return a
    return (a*b) % MOD


def power(a, n):
    if n < 0:
        g, inverse, _ = a.xgcd(MOD)
        require(g == ONE, 'division by a noninvertible field element')
        return power(inverse % MOD, -n)
    result = ONE
    while n:
        if n & 1:
            result = mul(result, a)
        a = mul(a, a)
        n //= 2
    return result


CONJ_POWERS = [power(W, (-j) % 24) for j in range(8)]
GALOIS_POWERS = [power(W, 5*j) for j in range(8)]


def transport(a, images):
    return sum((a[j]*images[j] for j in range(len(a))), ZERO)


def conjugate(a):
    return transport(a, CONJ_POWERS)


def decode(row):
    require(len(row) == 8, 'field coordinate vector must have length eight')
    return fmpq_poly([fmpq(str(x).replace('//', '/')) for x in row])


def encode(a):
    return [str(a[j]) for j in range(8)]


RADICAL_BASIS = [ONE, power(W, 3)+power(W, 21),
                 power(W, 2)+power(W, 22)]
RADICAL_BASIS.append(mul(RADICAL_BASIS[1], RADICAL_BASIS[2]))


def positive_lower_bound(a):
    require(conjugate(a) == a, 'nonreal Gram coefficient')
    augmented = fmpq_mat([[b[i] for b in RADICAL_BASIS]+[a[i]]
                         for i in range(8)])
    reduced, rank = augmented.rref()
    require(rank == 4 and all(reduced[i, 4] == 0 for i in range(4, 8)),
            'coefficient outside declared real radical subfield')
    coefficients = [Fraction(str(reduced[i, 4])) for i in range(4)]
    require(sum((fmpq(str(c))*b for c, b in zip(coefficients, RADICAL_BASIS)), ZERO) == a,
            'radical-coordinate reconstruction failed')
    scale = 10**12
    bounds = [(Fraction(1), Fraction(1))]
    for n in (2, 3, 6):
        k = math.isqrt(n*scale*scale)
        require(k*k <= n*scale*scale < (k+1)*(k+1), 'invalid square-root enclosure')
        bounds.append((Fraction(k, scale), Fraction(k+1, scale)))
    lower = sum(c*(lo if c >= 0 else hi) for c, (lo, hi) in zip(coefficients, bounds))
    require(lower > 0, 'Gram coefficient has no certified positive lower bound')
    return str(lower)


def inverse_matrix(a):
    n = len(a)
    m = [row.copy()+[ONE if i == j else ZERO for j in range(n)]
         for i, row in enumerate(a)]
    for j in range(n):
        pivot = next((i for i in range(j, n) if m[i][j]), None)
        require(pivot is not None, 'singular associator')
        m[j], m[pivot] = m[pivot], m[j]
        reciprocal = power(m[j][j], -1)
        m[j] = [mul(x, reciprocal) for x in m[j]]
        for i in range(n):
            if i != j and m[i][j]:
                c = m[i][j]
                m[i] = [x-mul(c, y) for x, y in zip(m[i], m[j])]
    return [row[n:] for row in m]


def expected_ring():
    result = {}
    for a, b in itertools.product(LABELS, repeat=2):
        if a in LABELS[:4] and b in LABELS[:4]:
            outputs = {LABELS[LABELS.index(a) ^ LABELS.index(b)]: 1}
        elif a in LABELS[:4] or b in LABELS[:4]:
            z, x = (a, b) if a in LABELS[:4] else (b, a)
            outputs = {('Y' if x == 'X' else 'X') if z in ('g', 'gh') else x: 1}
        else:
            outputs = {'g': 1, 'gh': 1, 'X': 4, 'Y': 4} if a == b else {
                '1': 1, 'h': 1, 'X': 4, 'Y': 4}
        result.update({(a, b, c): n for c, n in outputs.items()})
    return result


class Category:
    def __init__(self, spec):
        require(spec['schema'] == 'spec@v3' and spec['indexing'] == 'multiplicity@v2',
                'unexpected specification schema')
        require(spec['labels'] == LABELS and spec['unit'] == '1', 'unexpected labelled object')
        require(spec['multiplicity_free'] is False, 'wrong multiplicity profile')
        require(spec['R'] == {} and spec['unrecognised'] == [], 'unexpected braiding or incomplete input')
        require(spec['coefficient_field'] == {
            'coeffs': [1, 0, 0, 0, -1, 0, 0, 0, 1],
            'root_index': 8, 'root_order': 'real_imag_lex_exact@v1'}, 'wrong complex embedding')
        self.N = {}
        for a, b, c, n in spec['N']:
            require(all(x in LABELS for x in (a, b, c)), 'unknown fusion label')
            require(type(n) is int and n > 0, 'invalid sparse fusion coefficient')
            require((a, b, c) not in self.N, 'duplicate fusion coordinate')
            self.N[a, b, c] = n
        require(self.N == expected_ring(), 'fusion tensor does not realize the stated Rprime(4) ring')
        self.F = {}
        alphabet = {}
        for key, value in spec['F'].items():
            fields = key.split('|')
            require(len(fields) == 10, 'malformed F key')
            a, b, c, d, e, f = fields[:6]
            require(all(x in LABELS for x in fields[:6]), 'unknown F label')
            indices = tuple(map(int, fields[6:]))
            bounds = (self.n(a, b, e), self.n(e, c, d), self.n(b, c, f), self.n(a, f, d))
            require(all(1 <= i <= n for i, n in zip(indices, bounds)), 'invalid F multiplicity index')
            coordinates = value['coordinates']
            require(len(coordinates) == 8, 'invalid F field degree')
            require(all(len(v) == 2 and all(type(z) is int for z in v) and v[1] > 0
                        for v in coordinates), 'F coordinates must be exact rational pairs')
            coordinate_key = tuple(map(tuple, coordinates))
            if coordinate_key not in alphabet:
                alphabet[coordinate_key] = fmpq_poly([fmpq(*v) for v in coordinates])
            self.F[key] = alphabet[coordinate_key]
            if '1' in (a, b, c):
                require(self.F[key] == self.unit_entry(a, b, c, d, e, f, *indices),
                        'redundant F coordinate contradicts strict units')
        self.blocks = {}
        self.rows = {}
        self.dual = {a: next(b for b in LABELS if self.n(a, b, '1')) for a in LABELS}

    def n(self, a, b, c):
        return self.N.get((a, b, c), 0)

    @staticmethod
    def unit_entry(a, b, c, d, e, f, i, j, k, ell):
        if a == '1':
            return ONE if e == b and f == d and j == k else ZERO
        if b == '1':
            return ONE if e == a and f == c and j == ell else ZERO
        if c == '1':
            return ONE if e == d and f == b and i == ell else ZERO
        raise CertificateError('nonunit input to unit-entry formula')

    def entry(self, a, b, c, d, e, f, i, j, k, ell):
        if '1' in (a, b, c):
            return self.unit_entry(a, b, c, d, e, f, i, j, k, ell)
        key = '|'.join(map(str, (a, b, c, d, e, f, i, j, k, ell)))
        require(key in self.F, f'missing admissible F coordinate: {key}')
        return self.F[key]

    def block(self, a, b, c, d):
        key = (a, b, c, d)
        if key not in self.blocks:
            left = [(e, i, j) for e in LABELS for i in range(1, self.n(a, b, e)+1)
                    for j in range(1, self.n(e, c, d)+1)]
            right = [(f, k, ell) for f in LABELS for k in range(1, self.n(b, c, f)+1)
                     for ell in range(1, self.n(a, f, d)+1)]
            require(len(left) == len(right), 'unequal fusion-tree dimensions')
            matrix = [[self.entry(a, b, c, d, e, f, i, j, k, ell)
                       for f, k, ell in right] for e, i, j in left]
            self.blocks[key] = (left, right, matrix)
            for source, row in zip(left, matrix):
                self.rows[key+source] = [(target, value) for target, value in zip(right, row) if value]
        return self.blocks[key]

    def row(self, a, b, c, d, e, i, j):
        return self.rows[a, b, c, d, e, i, j]

    def check_domain(self):
        require(self.dual == {'1': '1', 'g': 'g', 'h': 'h', 'gh': 'gh', 'X': 'Y', 'Y': 'X'},
                'wrong simple-object duality')
        for a, b, c in itertools.product(LABELS, repeat=3):
            require(self.n('1', a, b) == self.n(a, '1', b) == int(a == b), 'unit fusion')
            require(self.n(a, b, '1') == int(b == self.dual[a]), 'unit pairing')
            require(self.n(a, b, c) == self.n(self.dual[b], self.dual[a], self.dual[c]),
                    'duality does not reverse products')
            require(self.n(a, b, c) == self.n(self.dual[a], c, b)
                    == self.n(c, self.dual[b], a), 'Frobenius reciprocity')
        for a, b, c, d in itertools.product(LABELS, repeat=4):
            require(sum(self.n(a, b, e)*self.n(e, c, d) for e in LABELS)
                    == sum(self.n(b, c, f)*self.n(a, f, d) for f in LABELS), 'ring associativity')
            self.block(a, b, c, d)
        blocks = [m for _, _, m in self.blocks.values() if m]
        nonunit = sum(len(m)**2 for (a, b, c, _), (_, _, m) in self.blocks.items()
                      if '1' not in (a, b, c))
        require(sum('1' not in key.split('|')[:3] for key in self.F) == nonunit,
                'incomplete nonunit F domain')
        return {'fusion_coordinates': len(LABELS)**3, 'nonzero_fusion_coordinates': len(self.N),
                'ring_associativity_equations': len(LABELS)**4,
                'nonempty_associator_blocks': len(blocks),
                'all_associator_coordinates': sum(len(m)**2 for m in blocks),
                'nonunit_associator_coordinates': nonunit,
                'block_sizes': dict(sorted(Counter(map(len, blocks)).items()))}

    def check_duality(self):
        records = []
        for a in LABELS:
            da = self.dual[a]
            left, right, f = self.block(a, da, a, a)
            inverse = inverse_matrix(f)
            bubble = f[left.index(('1', 1, 1))][right.index(('1', 1, 1))]
            invbubble = inverse[right.index(('1', 1, 1))][left.index(('1', 1, 1))]
            l2, r2, fd = self.block(da, a, da, da)
            dualbubble = fd[l2.index(('1', 1, 1))][r2.index(('1', 1, 1))]
            require(bubble and dualbubble, 'zero rigidity bubble')
            evaluation = power(dualbubble, -1)
            require(mul(evaluation, invbubble) == ONE, 'first snake identity')
            require(mul(evaluation, dualbubble) == ONE, 'second snake identity')
            records.append({'object': a, 'left_dual': da, 'coevaluation_scalar': encode(ONE),
                            'evaluation_scalar': encode(evaluation), 'bubble': encode(bubble),
                            'paired_dimension': encode(power(mul(bubble, dualbubble), -1))})
        return {'snake_identities': 12, 'records': records}

    def check_pentagon(self, only=None):
        # Compose both paths around the associahedron on EVERY fusion-tree row.
        # Sparse dictionaries represent every unlisted coordinate as exact zero.
        # No strict-unit pentagon is skipped or replaced with a saved result.
        matrix_count = row_count = coordinate_count = 0
        last = time.monotonic()
        external = itertools.product(LABELS, repeat=5) if only is None else only
        for a, b, c, d, e in external:
            left = [(f, g, m1, m2, m3) for f in LABELS for g in LABELS
                    for m1 in range(1, self.n(a, b, f)+1)
                    for m2 in range(1, self.n(f, c, g)+1)
                    for m3 in range(1, self.n(g, d, e)+1)]
            right = {(l, k, n1, r1, r2) for l in LABELS for k in LABELS
                     for n1 in range(1, self.n(c, d, l)+1)
                     for r1 in range(1, self.n(b, l, k)+1)
                     for r2 in range(1, self.n(a, k, e)+1)}
            require(len(left) == len(right), 'unequal four-anyon fusion-tree dimensions')
            if not left:
                continue
            matrix_count += 1
            row_count += len(left)
            coordinate_count += len(left)*len(right)
            for f, g, m1, m2, m3 in left:
                short = {}
                for (l, n1, n2), x in self.row(f, c, d, e, g, m2, m3):
                    for (k, r1, r2), y in self.row(a, b, l, e, f, m1, n2):
                        key = (l, k, n1, r1, r2)
                        short[key] = short.get(key, ZERO)+mul(x, y)
                middle = {}
                for (h, s1, s2), x in self.row(a, b, c, g, f, m1, m2):
                    for (k, t1, r2), y in self.row(a, h, d, e, g, s2, m3):
                        key = (h, k, s1, t1, r2)
                        middle[key] = middle.get(key, ZERO)+mul(x, y)
                long = {}
                for (h, k, s1, t1, r2), xy in middle.items():
                    if not xy:
                        continue
                    for (l, n1, r1), z in self.row(b, c, d, k, h, s1, t1):
                        key = (l, k, n1, r1, r2)
                        long[key] = long.get(key, ZERO)+mul(xy, z)
                short = {k: v for k, v in short.items() if v}
                long = {k: v for k, v in long.items() if v}
                require(short.keys() <= right and long.keys() <= right, 'invalid pentagon target')
                require(short == long, f'pentagon failed: {(a,b,c,d,e,f,g,m1,m2,m3)}')
            if time.monotonic()-last > 15:
                print(f'Pentagon: {matrix_count} blocks, {coordinate_count} coordinates', flush=True)
                last = time.monotonic()
        return {'matrix_identities': matrix_count, 'fusion_tree_rows': row_count,
                'scalar_coordinates': coordinate_count, 'strict_unit_cases': 'evaluated explicitly'}


class Metric:
    def __init__(self, category, witness):
        self.category = category
        self.a4 = decode(witness['a_fourth_power_coefficients'])
        self.positive_bounds = {'t^4': positive_lower_bound(self.a4)}
        self.gram = {}
        for key, diagonal in witness['vertex_gram_diagonals'].items():
            channel = tuple(key.split('|'))
            require(channel in category.N and len(diagonal) == category.N[channel], 'wrong Gram domain')
            self.gram[channel] = []
            for i, item in enumerate(diagonal):
                coeff, exponent = decode(item['coefficient']), item['power_of_positive_a']
                require(type(exponent) is int, 'noninteger Gram exponent')
                self.positive_bounds[f'{key}|{i}'] = positive_lower_bound(coeff)
                q, r = divmod(exponent, 4)
                self.gram[channel].append((mul(coeff, power(self.a4, q)), r))
        require(set(self.gram) == set(category.N), 'incomplete Gram domain')
        require(all(self.gram['1', a, a] == self.gram[a, '1', a] == [(ONE, 0)]
                    for a in LABELS), 'unit bases are not normalized')
        # Bind the compact mathematical witness to every explicit Gram entry.
        r2, r3, r6 = RADICAL_BASIS[1:]
        A = fmpq(9, 17)*ONE+fmpq(63, 136)*r2+fmpq(3, 17)*r3+fmpq(21, 136)*r6
        P = 4*ONE+3*r2
        Q = 1408*ONE+fmpq(8960, 9)*r2+fmpq(4480, 9)*r3+352*r6
        R = fmpq(27, 40)*ONE-fmpq(9, 20)*r2+fmpq(9, 40)*r3-fmpq(27, 160)*r6
        require(self.a4 == A, 'fourth root differs from the stated witness')
        for name, expected in [('a4', A), ('ac', P), ('ad', Q), ('bc', R)]:
            require(decode(witness['scalar_definitions'][name]) == expected,
                    'compact metric formula differs from certificate')
        alpha = (ONE, 1)
        beta = (mul(R, power(P, -1)), 1)
        gamma = (mul(P, power(A, -1)), 3)
        delta = (mul(Q, power(A, -1)), 3)
        first = {('X', 'X', 'X'), ('X', 'Y', 'Y'), ('Y', 'X', 'Y'), ('Y', 'Y', 'X')}
        second = {('X', 'X', 'Y'), ('X', 'Y', 'X'), ('Y', 'X', 'X'), ('Y', 'Y', 'Y')}
        for channel, diagonal in self.gram.items():
            expected = [alpha, alpha, beta, beta] if channel in first else (
                [gamma, gamma, delta, delta] if channel in second else [(ONE, 0)])
            require(diagonal == expected, 'explicit Gram disagrees with compact four-parameter formula')

    def product(self, x, y):
        q, r = divmod(x[1]+y[1], 4)
        return mul(mul(x[0], y[0]), power(self.a4, q)), r

    def check_block(self, key, identity_metric=False):
        a, b, c, d = key
        left, right, f = self.category.block(*key)
        hl = [self.product(self.gram[a, b, e][i-1], self.gram[e, c, d][j-1]) for e, i, j in left]
        hr = [self.product(self.gram[b, c, e][k-1], self.gram[a, e, d][ell-1]) for e, k, ell in right]
        if identity_metric:
            hl, hr = [(ONE, 0)]*len(left), [(ONE, 0)]*len(right)
        for j in range(len(right)):
            for k in range(len(right)):
                residual = [ZERO, ZERO, ZERO, ZERO]
                for i, (coefficient, exponent) in enumerate(hl):
                    if f[i][j] and f[i][k]:
                        residual[exponent] += mul(mul(conjugate(f[i][j]), coefficient), f[i][k])
                if j == k:
                    coefficient, exponent = hr[j]
                    residual[exponent] -= coefficient
                require(not any(residual), f'unitary metric equation failed: {key}, {j}, {k}')

    def check_all(self):
        blocks = entries = 0
        for key, (left, _, _) in self.category.blocks.items():
            if left:
                self.check_block(key)
                blocks += 1
                entries += len(left)**2
        return {'positive_vertex_grams': len(self.gram), 'associator_isometry_blocks': blocks,
                'isometry_coordinates': entries, 'positive_lower_bounds': self.positive_bounds,
                'invertibility': 'all square F blocks are isometries for strictly positive metrics'}


def check_galois(category, original):
    require(original['field_embedding'] == 'w=exp(pi*i/12)'
            and original['field_polynomial_ascending'] == ['1', '0', '0', '0', '-1', '0', '0', '0', '1'],
            'original field or embedding differs')
    require(original['labels'] == LABELS and original['unit'] == '1', 'original labels differ')
    require({(a, b, c): n for a, b, c, n in original['N']} == category.N, 'Galois changed N')
    indices = original['F_alphabet_indices_zero_based']
    require(set(indices) == set(category.F), 'original and conjugate F domains differ')
    alphabet = [decode(row) for row in original['alphabet_coefficients_ascending']]
    transported = [transport(a, GALOIS_POWERS) for a in alphabet]
    for key, i in indices.items():
        require(type(i) is int and 0 <= i < len(alphabet), 'invalid original alphabet index')
        require(category.F[key] == transported[i], f'Galois coordinate mismatch: {key}')
    original_dims = {}
    for a in LABELS:
        if a == '1':
            original_dims[a] = ONE
            continue
        da = category.dual[a]
        k = '|'.join((a, da, a, a, '1', '1', '1', '1', '1', '1'))
        kd = '|'.join((da, a, da, da, '1', '1', '1', '1', '1', '1'))
        original_dims[a] = power(mul(alphabet[indices[k]], alphabet[indices[kd]]), -1)
    sqrt2 = RADICAL_BASIS[1]
    original_global = sum(original_dims.values(), ZERO)
    require(original_global == 72*ONE-48*sqrt2, 'original categorical dimension mismatch')
    return {'F_coordinates_compared': len(indices), 'map': 'w -> w^5',
            'original_global_dimension': encode(original_global),
            'same_fusion_ring': True, 'a_gauge_equivalence_is_not_claimed': True}


def check_dimensions(category, duality):
    sqrt2 = RADICAL_BASIS[1]
    dimensions = {a: ONE if a in LABELS[:4] else 4*ONE+3*sqrt2 for a in LABELS}
    for a, b in itertools.product(LABELS, repeat=2):
        require(mul(dimensions[a], dimensions[b])
                == sum((category.n(a, b, c)*dimensions[c] for c in LABELS), ZERO), 'FP character')
    for record in duality['records']:
        d = dimensions[record['object']]
        require(decode(record['paired_dimension']) == mul(d, d), 'paired dimension mismatch')
    global_dimension = sum((mul(d, d) for d in dimensions.values()), ZERO)
    require(global_dimension == 72*ONE+48*sqrt2, 'global FP dimension')
    return {'rank': 6, 'maximum_fusion_multiplicity': 4,
            'simple_FP_dimensions': {a: encode(d) for a, d in dimensions.items()},
            'global_FP_dimension': encode(global_dimension),
            'positive_dimension_character_equations': 36}


def expect_rejection(name, operation):
    try:
        operation()
    except CertificateError as exc:
        return {'name': name, 'rejected': True, 'reason': str(exc)}
    raise CertificateError(f'adverse control accepted: {name}')


def negative_controls(spec, witness):
    outcomes = []
    missing = copy.deepcopy(spec)
    del missing['F'][next(k for k in missing['F'] if '1' not in k.split('|')[:3])]
    outcomes.append(expect_rejection('missing admissible F coordinate', lambda: Category(missing).check_domain()))
    altered = copy.deepcopy(spec)
    key = 'X|X|X|X|X|X|1|1|1|1'
    numerator, denominator = altered['F'][key]['coordinates'][0]
    altered['F'][key]['coordinates'][0] = [numerator+denominator, denominator]
    bad = Category(altered)
    bad.check_domain()
    outcomes.append(expect_rejection('corrupted F, pentagon check',
                                    lambda: bad.check_pentagon(only=[('X',)*5])))
    outcomes.append(expect_rejection('corrupted F, metric check',
                                    lambda: Metric(bad, witness).check_block(('X',)*4)))
    good = Category(spec)
    good.check_domain()
    metric = Metric(good, witness)
    outcomes.append(expect_rejection('incorrect identity metric',
                                    lambda: metric.check_block(('X',)*4, identity_metric=True)))
    negative = copy.deepcopy(witness)
    negative['vertex_gram_diagonals']['X|X|X'][0]['coefficient'] = ['-1']+['0']*7
    outcomes.append(expect_rejection('negative Gram coefficient', lambda: Metric(good, negative)))
    incomplete = copy.deepcopy(witness)
    del incomplete['vertex_gram_diagonals']['X|X|X']
    outcomes.append(expect_rejection('missing Gram block', lambda: Metric(good, incomplete)))
    redundant = copy.deepcopy(spec)
    redundant['F']['1|X|X|X|X|X|1|1|1|1'] = {'coordinates': [[0, 1]]*8}
    outcomes.append(expect_rejection('contradictory strict-unit coordinate', lambda: Category(redundant)))
    ring = copy.deepcopy(spec)
    ring['N'][0][3] += 1
    outcomes.append(expect_rejection('altered fusion tensor', lambda: Category(ring)))
    return outcomes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, help='write a fresh receipt; defaults to stdout only')
    parser.add_argument('--negative-controls', action='store_true', help='also reject deliberately damaged inputs')
    args = parser.parse_args()
    start = time.perf_counter()
    manifest_raw = (BASE/'manifest.json').read_bytes()
    manifest = parse(manifest_raw)
    for name, expected in manifest['files'].items():
        require(Path(name).name == name, 'manifest path must be a local file name')
        require(sha((BASE/name).read_bytes()) == expected, f'file hash mismatch: {name}')
    unit, factors = MOD.factor()
    require(unit == 1 and len(factors) == 1 and factors[0] == (MOD, 1), 'coefficient polynomial not irreducible')
    require(power(W, 24) == ONE and all(power(W, n) != ONE for n in (1, 2, 3, 4, 6, 8, 12)),
            'coefficient generator does not have order 24')
    require(transport(MOD, [power(W, 5*j) for j in range(9)]) == ZERO, 'invalid Galois map')
    for b, n in zip(RADICAL_BASIS[1:], (2, 3, 6)):
        require(mul(b, b) == n*ONE, 'radical identity')
    spec_raw = lzma.decompress((BASE/'category.spec.json.xz').read_bytes())
    require(sha(spec_raw) == manifest['category_uncompressed_sha256'], 'category payload hash')
    spec = parse(spec_raw)
    original_raw = lzma.decompress((BASE/'original-parent.json.xz').read_bytes())
    provenance = parse((BASE/'provenance.json').read_bytes())
    require(sha(original_raw) == provenance['original_record_uncompressed_sha256'],
            'original source-record payload hash')
    original = parse(original_raw)
    witness = parse((BASE/'unitary-witness.json').read_bytes())
    category = Category(spec)
    domain = category.check_domain()
    print('Complete fusion and F domains checked', flush=True)
    galois = check_galois(category, original)
    duality = category.check_duality()
    dimensions = check_dimensions(category, duality)
    print('Galois provenance, explicit snake identities and dimensions checked', flush=True)
    metric = Metric(category, witness).check_all()
    print('All positive metrics and associator isometries checked', flush=True)
    pentagon = category.check_pentagon()
    require(pentagon['scalar_coordinates'] == 2738304, 'unexpected pentagon coverage')
    require(domain['all_associator_coordinates'] == 19744 and domain['nonempty_associator_blocks'] == 400,
            'unexpected associator coverage')
    controls = negative_controls(spec, witness) if args.negative_controls else []
    result = {
        'status': 'EXACT_UNITARY_FUSION_CATEGORY_CERTIFICATE_PASSED',
        'claim': 'The specified C_plus is a unitary categorification of Rprime(4).',
        'manifest_sha256': sha(manifest_raw), 'category_sha256': sha(spec_raw),
        'environment': {'python': platform.python_version(), 'python_flint': flint.__version__},
        'arithmetic': 'exact rational polynomial arithmetic modulo Phi_24 and t^4-A; no numerical tolerance',
        'domain': domain, 'galois': galois, 'duality': duality, 'dimensions': dimensions,
        'unitarity': metric, 'pentagon': pentagon, 'negative_controls': controls,
        'scope': {'complete_NF': True, 'compatible_positive_metric': True,
                  'explicit_left_and_right_duals': True, 'braiding_verified_on_C_plus': False,
                  'novelty_proved_by_this_program': False, 'formal_proof_assistant_checked': False},
        'elapsed_seconds': time.perf_counter()-start,
        'peak_rss_bytes': resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*(1 if sys.platform == 'darwin' else 1024)}
    text = json.dumps(result, indent=2)+'\n'
    if args.output:
        args.output.write_text(text)
        print(f'Certificate passed; fresh receipt: {args.output}', flush=True)
    else:
        print(text, flush=True)


if __name__ == '__main__':
    try:
        main()
    except CertificateError as error:
        print(f'CERTIFICATE REJECTED: {error}', file=sys.stderr)
        sys.exit(1)
