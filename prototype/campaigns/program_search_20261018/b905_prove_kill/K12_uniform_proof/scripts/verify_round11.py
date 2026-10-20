#!/usr/bin/env python
"""Independent finite audit: actual 8-dimensional maps, no producer import."""
import hashlib
import itertools
import json
import math
import os
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/round11'
PAIRS = [(i, j) for i in range(4) for j in range(i, 4)]


def lin(cols, word):
    result = 0
    while word:
        bit = word & -word
        result ^= cols[bit.bit_length()-1]
        word ^= bit
    return result


def vectors(gens):
    result = {0}
    for g in gens:
        result.update([v ^ g for v in result])
    return result


def matrix_cols(code):
    A = [0]*4
    for bit, (i, j) in enumerate(PAIRS):
        if code & (1 << bit):
            A[j] |= 1 << i
            A[i] |= 1 << j
    return tuple(A)


MATRICES = [matrix_cols(a) for a in range(1024)]


def general_linear():
    out = []
    for a in range(1, 16):
        for b in set(range(1, 16))-{a}:
            ab = vectors((a, b))
            for c in set(range(16))-ab:
                abc = vectors((a, b, c))
                for d in set(range(16))-abc:
                    out.append((a, b, c, d))
    assert len(out) == 20160
    return out


def expected_forms(odd):
    forms = set()
    off = list(itertools.combinations(range(4), 2))
    for bits in range(64):
        H = [[0]*4 for _ in range(4)]
        for k, (i, j) in enumerate(off):
            H[i][j] = H[j][i] = bits >> k & 1
        if odd:
            for i in range(1, 4):
                H[i][i] = H[0][i]
        for upper in itertools.product((0, 2), repeat=4-odd):
            diag = ([0] if odd else [])+list(upper)
            for i in range(4):
                diag[i] += H[i][i]
            Q = tuple((sum(diag[i] for i in range(4) if v >> i & 1)
                       +2*sum(H[i][j] for i, j in off if v >> i & 1 and v >> j & 1)) % 4
                      for v in range(16))
            forms.add(Q)
    assert len(forms) == (512 if odd else 1024)
    return forms


def projection_masks():
    """P A symmetric is the independent test for a symmetric block split."""
    projections = []
    for P in itertools.product(range(16), repeat=4):
        if any(lin(P, p) != p for p in P):
            continue
        im = vectors(P)
        if len(im) in (1, 16):
            continue
        allowed = 0
        for code, A in enumerate(MATRICES):
            PA = [lin(P, col) for col in A]
            if all((PA[j] >> i & 1) == (PA[i] >> j & 1)
                   for i, j in itertools.combinations(range(4), 2)):
                allowed |= 1 << code
        projections.append((P, im, allowed))
    assert len(projections) == 800
    return projections


def check_case(rec, projections):
    H = tuple(rec['H_rows'])
    assert H == MATRICES[rec['H_code']]
    Q = rec['Q']
    assert all((Q[x ^ y]-Q[x]-Q[y]) % 4 == 2*((x & lin(H, y)).bit_count() % 2)
               for x in range(16) for y in range(16))
    norms = [((Q[z & 15]+2*((z & 15) & (z >> 4)).bit_count()) % 4) for z in range(256)]
    transformations = {}
    for code, A in enumerate(MATRICES):
        # Gram [[H,I],[I,0]], C=(I,0)^t. These are actual maps on F_2^8.
        perm = tuple(((z & 15) ^ lin(A, lin(H, z & 15) ^ (z >> 4))) | (z & 240)
                     for z in range(256))
        cols = tuple(perm[1 << j] for j in range(8))
        if any(perm[col] != 1 << j for j, col in enumerate(cols)):
            continue
        if any(norms[perm[z]] != norms[z] for z in range(256)):
            continue
        image = vectors(cols[j] ^ (1 << j) for j in range(8))
        rank = len(image).bit_length()-1
        if rank % 2 and (not rec['odd'] or 1 in image):
            continue
        transformations[code] = (cols, perm, image)
    assert set(transformations) == set(rec['legal_matrices'])
    inverse = {data[0]: code for code, data in transformations.items()}
    products = {}
    for a, (ac, ap, _) in transformations.items():
        for b, (bc, bp, _) in transformations.items():
            ab = tuple(ap[x] for x in bc)
            if ab != tuple(bp[x] for x in ac):
                continue
            if ab in inverse:
                products[a, b] = inverse[ab]
    saved = {frozenset(g) for g in rec['groups']}
    assert len(saved) == len(rec['groups']) and frozenset([0]) in saved
    histogram = Counter()
    supports = Counter()
    indecomp_count = 0
    for G in saved:
        assert 0 in G and G <= transformations.keys() and len(G) & (len(G)-1) == 0
        assert all(products.get((a, b), -1) in G for a in G for b in G)
        # Coverage: every elementary one-generator extension occurs in the list.
        for a in transformations.keys()-G:
            coset = [products.get((a, b), -1) for b in G]
            if -1 not in coset:
                extended = G | frozenset(coset)
                assert extended in saved
        W = vectors(v for a in G for v in transformations[a][2])
        q, w = len(G).bit_length()-1, len(W).bit_length()-1
        histogram[q] += 1
        supports[f'{q},{w},{int(1 in W)}'] += 1
        assert q <= 6
        if rec['H_code']:
            assert q <= 3
            assert not (rec['odd'] and q == 3) or 1 in W
        if q >= 5 or (q == 4 and w != 4):
            assert rec['H_code'] == 0
            if q >= 5:
                assert w == 4
            else:
                assert rec['odd'] and w == 3 and 1 not in W
            group_mask = sum(1 << a for a in G)
            for P, im, mask in projections:
                if not im <= W or len(im) == len(W):
                    continue
                assert group_mask & ~mask
            indecomp_count += 1
    assert dict(histogram) == {int(k): v for k, v in rec['quotient_rank_histogram'].items()}
    assert dict(supports) == rec['support_histogram']
    assert indecomp_count == rec['indecomposable_groups_checked']
    return len(saved)


def matchings(points):
    if not points:
        yield ()
        return
    a = points[0]
    for b in points[1:]:
        for rest in matchings(tuple(x for x in points if x not in (a, b))):
            yield (1 << a | 1 << b,)+rest


def check_small(data):
    for n in (2, 4, 6, 8):
        pair_codes = {frozenset(vectors(m)) for m in matchings(tuple(range(n)))}
        hamming_codes = set()
        if n == 8:
            H8 = vectors((255, 170, 204, 240))
            for perm in itertools.permutations(range(8)):
                hamming_codes.add(frozenset(sum(1 << perm[i] for i in range(8) if x >> i & 1) for x in H8))
        codes = pair_codes | hamming_codes
        assert not pair_codes & hamming_codes
        assert len(codes) == math.prod((1 << i)+1 for i in range(1, n//2))
        for code in codes:
            assert len(code) == 1 << (n//2)
            assert all((a & b).bit_count() % 2 == 0 for a in code for b in code)
        expect = {'pairs': len(pair_codes)}
        if hamming_codes:
            expect['H8'] = len(hamming_codes)
        assert expect == data['self_dual'][str(n)]
    # Independent reconstruction of all even-multiplicity length-16 profiles.
    for d in (3, 4):
        profiles = set()
        for functional in range(1, 1 << d):
            profiles.add(tuple((4 if d == 3 else 2) if (functional & x).bit_count() % 2 else 0
                               for x in range(1 << d)))
        if d == 3:
            profiles.add((2,)*8)
        for mult in profiles:
            assert sum(mult) == 16
            assert all(sum(mult[x] for x in range(1 << d) if (x & t).bit_count() % 2) in (8, 16)
                       for t in range(1, 1 << d))
        assert profiles == {tuple(v) for v in data['even_multiplicity_profiles'][str(d)]}
    for name, rows in {'H8': (255, 170, 204, 240), 'homogeneous': (170, 204, 240),
                       'even_four': (3, 5, 9)}.items():
        code = vectors(rows)
        n = 4 if name == 'even_four' else 8
        annihilator = [v for v in range(1 << n)
                       if all((v & a & b).bit_count() % 2 == 0 for a in code for b in code)]
        assert annihilator == data['product_codes'][name]['annihilator']
    # Solve the degree-3 moment constraints by row-space orthogonality.
    moment_rows = [sum(1 << (x-1) for x in range(1, 16) if x & monomial == monomial)
                   for monomial in range(1, 16) if monomial.bit_count() <= 3]
    assert len(vectors(moment_rows)) == 1 << 14
    assert all(m.bit_count() % 2 == 0 for m in moment_rows)
    assert data['odd_support_dimension_four'] == [0, (1 << 15)-1]
    assert data['phase_rank_seven_lengths'] == [3*12+8, 14+2*12, 3*8+12, 4*8]
    assert data['phase_rank_eight_length'] == 4*12
    assert data['equidistant_sum'] == 2*15 and data['required_divisor'] == 8
    assert 30 % 8 != 0 and 12 % 8 != 0


def main():
    assert os.environ.get('CONDA_DEFAULT_ENV') == 'instrMCPdev'
    source = OUT / 'unimodular_certificate.json'
    data = json.loads(source.read_text())
    proof = ROOT / data['proof_path']
    assert hashlib.sha256(proof.read_bytes()).hexdigest() == data['proof_sha256']
    assert not data['KILL'] and not data['full_exclusion'] and not data['normal_form_proved']
    gl = general_linear()
    for odd in (0, 1):
        remaining = expected_forms(odd)
        gs = [g for g in gl if not odd or g[0] == 1]
        perms = [tuple(lin(g, v) for v in range(16)) for g in gs]
        for rec in [r for r in data['matrix_cases'] if r['odd'] == odd]:
            Q = rec['Q']
            orbit = {tuple(Q[v] for v in p) for p in perms}
            assert len(orbit) == rec['orbit_size'] and orbit <= remaining
            remaining -= orbit
        assert not remaining
    projections = projection_masks()
    count = 0
    for i, rec in enumerate(data['matrix_cases']):
        count += check_case(rec, projections)
        print(f'verified norm orbit {i+1}/16', flush=True)
    check_small(data['finite_support'])
    result = {'passed': True, 'round': 11, 'producer_imported': False,
              'conda_environment': os.environ['CONDA_DEFAULT_ENV'],
              'proof_sha256': data['proof_sha256'],
              'certificate_sha256': hashlib.sha256(source.read_bytes()).hexdigest(),
              'verifier_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              'norm_forms': 1536, 'norm_orbits': 16, 'elementary_subgroups': count,
              'ordered_projection_decompositions': len(projections),
              'full_exclusion': False, 'KILL': False, 'normal_form_proved': False,
              'new_subcase_theorem': data['theorem'],
              'scope': 'Finite lemmas independently verified; universal lattice and phase proof is written, not Lean-compiled.',
              'status_line': 'tuples_closed=12/15'}
    (OUT / 'verification.json').write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps(result))


if __name__ == '__main__':
    main()
