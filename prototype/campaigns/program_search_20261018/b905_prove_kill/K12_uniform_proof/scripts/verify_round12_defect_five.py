#!/usr/bin/env python
"""Independent finite verification of the defect-five proof inputs.

No producer imports. Quadratic coverage uses polar ranks and affine-flat
enumeration rather than the producer's 4,194,304-word Gray-code traversal.
The written proof supplies the lattice, VOA, and complete-phase arguments.
"""
import hashlib
import itertools
import json
import os
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/round12'


def bit(v):
    return v.bit_count() & 1


def rk(rows):
    pivots = {}
    for v in rows:
        while v:
            p = (v & -v).bit_length() - 1
            if p in pivots:
                v ^= pivots[p]
            else:
                pivots[p] = v
                break
    return len(pivots)


def space(rows):
    out = {0}
    for v in rows:
        out.update(w ^ v for w in tuple(out))
    return out


def verify_quadratics(record):
    pairs = list(itertools.combinations(range(6), 2))
    polar_counts = Counter()
    weights = Counter()
    for code in range(1 << 15):
        H = [0] * 6
        for k, (i, j) in enumerate(pairs):
            if code >> k & 1:
                H[i] |= 1 << j
                H[j] |= 1 << i
        r = rk(H)
        assert r % 2 == 0
        polar_counts[r] += 1
        # Walsh support has size 2^r; complement pairs balance signs.
        weights[32 - (1 << (5 - r // 2))] += 1 << r
        weights[32 + (1 << (5 - r // 2))] += 1 << r
        weights[32] += 128 - (1 << (r + 1))
    weights = {k: v for k, v in weights.items() if v}
    assert {int(k): v for k, v in record['weight_histogram'].items()} == weights
    assert sum(weights.values()) == 1 << 22
    flats = set()
    # Codimension-two affine flats, obtained from independent equations.
    for a in range(1, 64):
        for b in range(a + 1, 64):
            for u, v in itertools.product(range(2), repeat=2):
                flat = sum((bit(x & a) == u and bit(x & b) == v) << x for x in range(64))
                assert flat.bit_count() == 16
                flats.add(flat)
    assert len(flats) == record['minimum_supports'] == weights[16] == 2604
    digest = hashlib.sha256(b''.join(v.to_bytes(8, 'little') for v in sorted(flats))).hexdigest()
    assert digest == record['minimum_supports_sha256']
    # Quadratic evaluation is injective: 22 monomials have rank 22.
    masks = [sum(all(x >> j & 1 for j in S) << x for x in range(64))
             for n in range(3) for S in itertools.combinations(range(6), n)]
    assert rk(masks) == 22
    return {'polar_forms': 32768, 'polar_rank_histogram': dict(polar_counts),
            'affine_four_flats': len(flats), 'quadratic_functions_covered': sum(weights.values())}


def verify_codes(record):
    columns = [16 + x for x in range(16)]
    words = {sum(bit(u & x) << i for i, x in enumerate(columns)) for u in range(32)}
    assert len(words) == 32
    assert dict(Counter(w.bit_count() for w in words)) == {int(k): v for k, v in record['rm16_weight_histogram'].items()}
    products = {x & y for x in words for y in words}
    assert rk(products) == record['product_dimension'] == 11
    assert all(not bit(x & y) for x in words for y in products)
    # Matching dimensions proves the product-dual identity without listing 2^16 candidates.
    assert rk(words) + rk(products) == 16
    for e, z in itertools.product(range(2), repeat=2):
        A = {8: 30 + 4 * e + z, 16: 33 - 4 * e - 2 * z, 24: z}
        assert sum(A.values()) == 63
        assert sum(w * n for w, n in A.items()) == 32 * (24 - e)
        assert sum(w * w * n for w, n in A.items()) != 16 * ((24 - e) ** 2 + 24 - e)
    assert sum((16 - 1) // (1 << i) + 1 for i in range(10)) == record['griesmer_10_16'] == 36
    # Fourier reconstruction, for every choice of the full-negation word.
    for full in range(1, 32):
        w = [0] + [16 if u == full else 8 for u in range(1, 32)]
        multiplicities = [sum((-1 if bit(u & x) else 1) * (16 - 2 * w[u]) for u in range(32)) // 32
                          for x in range(32)]
        assert all(n == bit(x & full) for x, n in enumerate(multiplicities))
    support_counts = {}
    for n in (4, 12):
        hist = Counter()
        for S in itertools.combinations(range(16), n):
            hist[rk(x ^ S[0] for x in S)] += 1
        assert hist == {int(k): v for k, v in record['affine_support_difference_ranks'][str(n)].items()}
        assert min(hist) >= (2 if n == 4 else 4)
        support_counts[n] = sum(hist.values())
    h24 = Counter(x.bit_count() + y for x in words for y in (0, 8))
    h32 = Counter(x.bit_count() + y.bit_count() for x in words for y in words)
    assert h24 == {int(k): v for k, v in record['rank6_length24_weight_histogram'].items()}
    assert h32 == {int(k): v for k, v in record['rank10_length32_weight_histogram'].items()}
    return {'fourier_profiles': 31, 'affine_support_checks': support_counts,
            'rank6_codewords': sum(h24.values()), 'rank10_codewords': sum(h32.values())}


def apply(M, x):
    return sum(bit(row & x) << i for i, row in enumerate(M))


def compose(A, B):
    return tuple(sum(bit(A[i] & sum((B[k] >> j & 1) << k for k in range(2))) << j
                     for j in range(2)) for i in range(2))


def verify_matrices(records):
    forms = set()
    groups_checked = 0
    # Enumerate all norm tables directly; polarization must be bilinear.
    expected = set()
    for char in (0, 1):
        for q1, q2, q3 in itertools.product(range(4), repeat=3):
            Q = (0, q1, q2, q3)
            if (q3 - q1 - q2) % 2 or Q[char]:
                continue
            off = (q3 - q1 - q2) // 2 % 2
            H = (q1 % 2 + 2 * off, off + 2 * (q2 % 2))
            if all((H[i] >> i & 1) == bit(H[i] & char) for i in range(2)):
                expected.add((char, Q))
    for entry in records:
        char, Q = entry['characteristic'], tuple(entry['Q'])
        assert (char, Q) not in forms
        forms.add((char, Q))
        H = tuple(entry['H'])
        legal = set()
        for a, b, d in itertools.product(range(2), repeat=3):
            A = (a + 2 * b, b + 2 * d)
            if rk(A) % 2 and char in space(A):
                continue
            # Actual isometry on Gram [[H,I],[I,0]], checked on all vectors.
            T = []
            AH = compose(A, H)
            for i in range(2):
                T.append((1 << i) ^ AH[i] ^ (A[i] << 2))
            T += [4, 8]
            ok = True
            for x in range(16):
                y = sum(bit(row & x) << i for i, row in enumerate(T))
                z = sum(bit(row & y) << i for i, row in enumerate(T))
                norm_x = Q[x & 3] + 2 * bit((x & 3) & (x >> 2))
                norm_y = Q[y & 3] + 2 * bit((y & 3) & (y >> 2))
                if z != x or (norm_x - norm_y) % 4:
                    ok = False
                    break
            if ok:
                legal.add(A)
        assert legal == {tuple(A) for A in entry['legal']}
        # Exhaust every subset of the at-most-eight legal matrices.
        ordered = sorted(legal)
        expected_groups = set()
        for mask in range(1 << len(ordered)):
            S = frozenset(A for i, A in enumerate(ordered) if mask >> i & 1)
            if (0, 0) not in S:
                continue
            good = True
            for A, B in itertools.product(S, repeat=2):
                AB = compose(compose(A, H), B)
                BA = compose(compose(B, H), A)
                C = tuple(a ^ b ^ ab for a, b, ab in zip(A, B, AB))
                if AB != BA or C not in S:
                    good = False
                    break
            if good:
                expected_groups.add(S)
                assert len(S) <= 4
                if len(S) == 4 and char:
                    active = [next(iter(space(A) - {0})) for A in S if rk(A) == 1]
                    assert len(active) == 2 and active[0] ^ active[1] == char
                    assert all(Q[x] == 2 for x in active)
        assert expected_groups == {frozenset(tuple(A) for A in G) for G in entry['groups']}
        groups_checked += len(expected_groups)
    assert forms == expected and len(forms) == 12
    return {'norm_forms': len(forms), 'elementary_groups': groups_checked,
            'coverage': 'all norm tables and all subsets of each legal matrix set'}


def verify_phase_support():
    X = {sum(bit((16 + i) & u) << i for i in range(16)) for u in range(32)}
    full = 65535
    lines = [v for v in range(1, 1 << 16) if v.bit_count() % 4 == 0]
    assert len(lines) == 16511
    for c in lines:
        const = {x for x in X if x & c in (0, c)}
        assert len(const) <= 8  # A four-dimensional phase kernel cannot fit.
    planes = {frozenset((0, full, w, full ^ w)) for w in lines if w != full}
    assert len(planes) == 8255
    for C in planes:
        w = min(C - {0, full})
        constants = {x for x in X if x & w in C and x & (full ^ w) in C}
        assert len(constants) <= 4
        assert len(X & C) <= 4
    # Scalar phase sum under full negation and all polar coefficients.
    identities = 0
    for x, ell in itertools.product(range(32), range(0, 32, 2)):
        if not x & 1:
            continue
        for u, v in itertools.product(range(32), repeat=2):
            f = lambda t: (1 ^ bit(x & t)) & (1 ^ bit(ell & t))
            assert f(u) ^ f(u ^ 1) == 1 ^ bit(ell & u)
            assert f(u) ^ f(v) ^ f(u ^ v) ^ f(0) == (bit(x & u) * bit(ell & v)) ^ (bit(x & v) * bit(ell & u))
            identities += 1
    return {'doubly_even_constraint_lines': len(lines), 'even_constraint_planes': len(planes),
            'scalar_phase_identity_checks': identities}


def verify_semispin(rows):
    expected = set()
    for eps in (0, 1):
        for s in range(6):
            d = 2 ** (s + eps)
            if not 2 <= d <= 32:
                continue
            for k in range(32 // d):
                if d == 2 and eps == 0 and k == 15:
                    continue
                for z in (0, 1):
                    expected.add((s, eps, k, z))
    assert {(r['s'], r['epsilon'], r['k'], r['center']) for r in rows} == expected
    for r in rows:
        s, eps, k, z = r['s'], r['epsilon'], r['k'], r['center']
        d, m = 2 ** (s + eps), 2 * s + eps + k + z
        assert (r['d'], r['dimension']) == (d, m)
        if d == 2 and eps:
            expected_bound = 16
        elif d == 2:
            expected_bound = 3 + 14 if z else 2 + 2 + 14
        elif z:
            expected_bound = m + k
        elif d == 4 and not eps and k == 7:
            expected_bound = 11 + 6 + 2
        else:
            assert m <= 10
            expected_bound = 2 * m
        assert r['rank_plus_translation_bound'] == expected_bound <= 20
    # Every quadratic refinement of a symplectic four-space, all subspaces.
    subspaces = {frozenset((0,))}
    todo = list(subspaces)
    while todo:
        S = todo.pop()
        for v in range(1, 16):
            if v in S:
                continue
            T = S | {x ^ v for x in S}
            if T not in subspaces:
                subspaces.add(T)
                todo.append(T)
    anisotropic_checks = 0
    for ell in range(16):
        q = lambda x: ((x & 1) * (x >> 1 & 1)) ^ ((x >> 2 & 1) * (x >> 3 & 1)) ^ bit(x & ell)
        for S in subspaces:
            if all(q(x) for x in S - {0}):
                assert len(S) <= 4
            anisotropic_checks += 1
    # Nonsingularity of the length-16 even-weight quotient, without choosing a basis.
    even_basis = [(1 << i) | (1 << 15) for i in range(15)]
    gram = [sum(bit(a & b) << j for j, b in enumerate(even_basis)) for a in even_basis]
    assert rk(gram) == 14
    assert all((w.bit_count() // 2) % 2 == ((w ^ 65535).bit_count() // 2) % 2
               for w in range(65536) if w.bit_count() % 2 == 0)
    return {'parameter_budgets': len(rows), 'quadratic_anisotropic_checks': anisotropic_checks,
            'even_weight_quotient_polar_rank': 14}


def main():
    assert os.environ.get('CONDA_DEFAULT_ENV') == 'instrMCPdev'
    data = json.loads((OUT / 'defect_five.json').read_text())
    proof_hash = hashlib.sha256((OUT / 'defect_five_certificate.tex').read_bytes()).hexdigest()
    assert data['proof_sha256'] == proof_hash
    checks = {'quadratics': verify_quadratics(data['quadratic_codes']),
              'codes': verify_codes(data['code_identities']),
              'local_matrices': verify_matrices(data['local_two_dimensional_matrices']),
              'phases': verify_phase_support(), 'semispin': verify_semispin(data['semispin_budgets'])}
    partitions = {(a, d, 5 - a - d) for a in range(6) for d in range(a, 6) if a + d <= 5}
    assert {(r['a'], r['d'], r['j']) for r in data['central_cut_frontier']} == partitions
    assert {(a, d, j) for a, d, j in partitions if a >= 2} == {(2, 2, 1), (2, 3, 0)}
    report = {'round': 12, 'passed': True, 'producer_imported': False,
              'conda_environment': os.environ['CONDA_DEFAULT_ENV'], 'proof_sha256': proof_hash,
              'producer_certificate_sha256': hashlib.sha256((OUT / 'defect_five.json').read_bytes()).hexdigest(),
              'verifier_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              'checks': checks, 'central_cut_partitions': len(partitions),
              'scope': 'Independent finite inputs and coverage; the universal lattice/phase/VOA argument is the written proof.',
              'full_tuple_exclusion': True, 'excluded_tuple': [21, 10, 11, 5],
              'KILL': False, 'status_line': 'tuples_closed=15/15'}
    (OUT / 'defect_five_verification.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
