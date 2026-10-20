#!/usr/bin/env python
"""Finite inputs for the written defect-five proof, not a lattice search."""
import hashlib
import itertools
import json
import os
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/round12'


def parity(x):
    return x.bit_count() % 2


def span(rows):
    words = {0}
    for row in rows:
        words |= {w ^ row for w in tuple(words)}
    return words


def rank(rows):
    pivots = {}
    for row in rows:
        while row:
            p = row.bit_length() - 1
            if p in pivots:
                row ^= pivots[p]
            else:
                pivots[p] = row
                break
    return len(pivots)


def quadratic_codes():
    monomials = [(1 << 64) - 1]
    monomials += [sum((x >> i & 1) << x for x in range(64)) for i in range(6)]
    monomials += [sum(((x >> i & 1) * (x >> j & 1)) << x for x in range(64))
                  for i, j in itertools.combinations(range(6), 2)]
    hist = Counter({0: 1})
    word = 0
    flats = []
    for n in range(1, 1 << 22):
        word ^= monomials[(n & -n).bit_length() - 1]
        weight = word.bit_count()
        hist[weight] += 1
        if weight == 16:
            support = [x for x in range(64) if word >> x & 1]
            assert rank(x ^ support[0] for x in support) == 4
            flats.append(word)
    assert sum(hist.values()) == 1 << 22
    assert [w for w in sorted(hist) if w <= 24] == [0, 16, 24]
    assert len(flats) == 2604
    return {'dimension': 22, 'weight_histogram': dict(sorted(hist.items())),
            'minimum_supports': len(flats),
            'minimum_supports_sha256': hashlib.sha256(
                b''.join(w.to_bytes(8, 'little') for w in sorted(flats))).hexdigest()}


def code_identities():
    rm = span([65535] + [sum((x >> i & 1) << x for x in range(16)) for i in range(4)])
    products = span(x & y for x in rm for y in rm)
    dual = {x for x in range(1 << 16) if all(not parity(x & y) for y in products)}
    assert dual == rm and len(products) == 1 << 11
    code24 = {x | (y << 16) for x in rm for y in (0, 255)}
    code32 = {x | (y << 16) for x in rm for y in rm}
    assert all(x.bit_count() % 8 == 0 for x in code24 | code32)
    labels = [1 | (x << 1) for x in range(16)]
    support_hist = {}
    for n in (4, 12):
        h = Counter()
        for S in itertools.combinations(labels, n):
            h[rank(x ^ S[0] for x in S)] += 1
        assert min(h) >= (2 if n == 4 else 4)
        support_hist[n] = dict(sorted(h.items()))
    moments = []
    for e, z in itertools.product(range(2), repeat=2):
        lhs, rhs = 162 - 12 * e + 2 * z, 150 - 12 * e
        assert lhs != rhs
        moments.append({'zero_column': e, 'weight_24_words': z, 'lhs': lhs, 'rhs': rhs})
    return {'rm16_weight_histogram': dict(Counter(x.bit_count() for x in rm)),
            'product_dimension': 11,
            'rank6_length24_weight_histogram': dict(Counter(x.bit_count() for x in code24)),
            'rank10_length32_weight_histogram': dict(Counter(x.bit_count() for x in code32)),
            'affine_support_difference_ranks': support_hist,
            'excluded_distinct_column_moments': moments,
            'griesmer_10_16': sum((16 + (1 << i) - 1) // (1 << i) for i in range(10))}


def mv(A, v):
    return sum(parity(row & v) << i for i, row in enumerate(A))


def mul(A, B):
    return tuple((B[0] if row & 1 else 0) ^ (B[1] if row & 2 else 0) for row in A)


def local_matrices():
    matrices = [(x | (y << 1), y | (z << 1))
                for x, y, z in itertools.product(range(2), repeat=3)]
    matrices.sort()
    records = []
    for characteristic in (0, 1):
        for q0, q1, off in itertools.product(range(4), range(4), range(2)):
            Q = [(q0 * (v & 1) + q1 * (v >> 1) + 2 * off * (v & 1) * (v >> 1)) % 4
                 for v in range(4)]
            H = (q0 % 2 | (off << 1), off | ((q1 % 2) << 1))
            if Q[characteristic] or any((H[i] >> i & 1) != parity(H[i] & characteristic) for i in range(2)):
                continue
            legal = []
            for A in matrices:
                if mul(mul(A, H), A) != (0, 0):
                    continue
                if rank(A) % 2 and characteristic in span(A):
                    continue
                if all(Q[mv(A, v)] == 2 * parity(sum((A[i] >> i & 1) << i for i in range(2)) & v)
                       for v in range(4)):
                    legal.append(A)
            products = {}
            for A, B in itertools.product(legal, repeat=2):
                AB, BA = mul(mul(A, H), B), mul(mul(B, H), A)
                P = tuple(a ^ b ^ ab for a, b, ab in zip(A, B, AB))
                if AB == BA and P in legal:
                    products[A, B] = P
            groups = {frozenset([(0, 0)])}
            todo = list(groups)
            while todo:
                G = todo.pop()
                for A in legal:
                    if A in G or any((A, B) not in products for B in G):
                        continue
                    new = G | {products[A, B] for B in G}
                    if new not in groups:
                        groups.add(new)
                        todo.append(new)
            assert max(map(len, groups)) <= 4
            for G in groups:
                if len(G) == 4 and characteristic:
                    ones = [next(iter(span(A) - {0})) for A in G if rank(A) == 1]
                    assert H == (0, 0) and len(ones) == 2
                    assert ones[0] ^ ones[1] == characteristic
                    assert all(Q[v] == 2 for v in ones)
            records.append({'characteristic': characteristic, 'Q': Q, 'H': H,
                            'legal': legal, 'groups': sorted([sorted(G) for G in groups], key=lambda G: (len(G), G))})
    return records


def semispin_budgets():
    rows = []
    for s in range(6):
        for eps in (0, 1):
            d = 1 << (s + eps)
            if d == 1 or d > 32:
                continue
            for k in range(32 // d):
                for center in (0, 1):
                    m = 2 * s + eps + k + center
                    if d == 2 and eps:
                        bound, method = 16, 'toral quadratic space'
                    elif d == 2:
                        # Even sign code of length 16 modulo the scalar.
                        if k > 14:
                            continue
                        bound, method = (17 if center else 18), 'quadratic radical of dimension 14'
                    elif center:
                        bound, method = m + k, 'translations inject into projective radical'
                    elif d == 4 and not eps and k == 7:
                        bound, method = 19, 'anisotropic translation image of dimension at most two'
                    else:
                        bound, method = 2 * m, 'group dimension at most ten'
                    assert bound <= 20
                    rows.append({'s': s, 'epsilon': eps, 'd': d, 'k': k, 'center': center,
                                 'dimension': m, 'rank_plus_translation_bound': bound, 'method': method})
    return rows


def cut_frontier():
    rows = []
    for a in range(6):
        for d in range(a, 6):
            j = 5 - a - d
            if j < 0:
                continue
            if a == 0:
                reason = 'unimodular phase cost; equality has integral full envelope'
            elif a == 1:
                reason = 'determinant-four phase cost j>=4 forces a unimodular other side'
            elif j == 0:
                reason = 'even projected product and rank-16 product bound'
            else:
                assert (a, d, j) == (2, 2, 1)
                reason = 'odd cut transports; even cut violates determinant-sixteen phase cost j>=3'
            rows.append({'a': a, 'd': d, 'j': j, 'reason': reason})
    return rows


def main():
    assert os.environ.get('CONDA_DEFAULT_ENV') == 'instrMCPdev'
    data = {'round': 12, 'proof_sha256': hashlib.sha256((OUT / 'defect_five_certificate.tex').read_bytes()).hexdigest(),
            'quadratic_codes': quadratic_codes(), 'code_identities': code_identities(),
            'local_two_dimensional_matrices': local_matrices(),
            'semispin_budgets': semispin_budgets(), 'central_cut_frontier': cut_frontier(),
            'scope': 'Finite inputs to the written lattice and full-phase proof; no VOA realization asserted.',
            'KILL': False}
    (OUT / 'defect_five.json').write_text(json.dumps(data, indent=2) + '\n')
    print(json.dumps({'quadratic_functions': 1 << 22, 'local_norm_forms': len(data['local_two_dimensional_matrices']),
                      'semispin_budgets': len(data['semispin_budgets']), 'cut_partitions': len(data['central_cut_frontier'])}))


if __name__ == '__main__':
    main()
