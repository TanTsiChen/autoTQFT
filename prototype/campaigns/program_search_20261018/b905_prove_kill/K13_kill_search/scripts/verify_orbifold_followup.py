"""Independent arithmetic checks; no imports from the producer.

Group identifications and the algebraic-group lemma remain mathematical
proofs in the report. A PASS here does not certify unresolved automorphisms.
"""
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations, combinations_with_replacement, product
from math import comb, isqrt
from pathlib import Path
import hashlib
import json
import os
import sympy as sp

ROOT = Path(__file__).resolve().parents[1]


def conv(a, b, cutoff):
    result = defaultdict(int)
    for n in range(cutoff+1):
        for i in range(n+1):
            result[n] += a.get(i, 0)*b.get(n-i, 0)
    return {i: x for i, x in result.items() if x}


def partitions(colours, cutoff):
    result = {0: 1}
    sigma = {n: sum(d for d in range(1, n+1) if n % d == 0)
             for n in range(1, cutoff+1)}
    for n in range(1, cutoff+1):
        numerator = colours*sum(sigma[k]*result[n-k] for k in range(1, n+1))
        assert numerator % n == 0
        result[n] = numerator//n
    return result


def coset_theta(shift, character=None, cutoff=12):
    """Coordinate generating functions, with residues for both constraints."""
    total = Counter()
    for parity in (0, 1):
        dp = {(0, 0, 0): 1}
        for i in range(8):
            nxt = Counter()
            for (norm, residue, phase), count in dp.items():
                for y in range(-isqrt(2*cutoff), isqrt(2*cutoff)+1):
                    x = y-shift[i]
                    if x % 2 != parity or norm+y*y > 2*cutoff:
                        continue
                    nxt[(norm+y*y, (residue+x) % 4,
                         (phase+(character[i]*x if character else 0)) % 4)] += count
            dp = nxt
        for (norm, residue, phase), count in dp.items():
            if residue == 0:
                assert norm % 2 == 0 and phase % 2 == 0
                total[norm//2] += count*(1 if phase == 0 else -1)
    oscillators = {4*n: a for n, a in partitions(8, cutoff//4).items()}
    return conv(total, oscillators, cutoff)


def eta_plus_power(exponent, cutoff):
    """Product (1+x^n)^exponent, using exact binomial coefficients."""
    ans = {0: 1}
    for n in range(1, cutoff+1):
        if exponent < 0:
            factor = {k*n: (-1)**k*comb(-exponent+k-1, k)
                      for k in range(cutoff//n+1)}
        else:
            factor = {k*n: comb(exponent, k)
                      for k in range(min(exponent, cutoff//n)+1)}
        ans = conv(ans, factor, cutoff)
    return ans


def check_characters(data):
    zero, alpha, twice = [0]*8, [1, -1]+[0]*6, [2]+[0]*7
    e8 = coset_theta(zero)
    traces = {'I': e8, 'A': coset_theta(zero, alpha), 'B': coset_theta(zero, twice)}
    twists = {'I': e8, 'A': coset_theta(alpha), 'B': coset_theta(twice)}
    actual = data['mixed']
    for key, series in [('e8_trace', traces), ('e8_twisted', twists)]:
        for label, values in series.items():
            assert {int(i): a for i, a in actual[key][label].items() if a} == values
    # Independently obtain J = E4^3/Delta - 744, through seed weight 5.
    e4 = {0: 1, **{n: 240*sum(d**3 for d in range(1, n+1) if n % d == 0)
                  for n in range(1, 6)}}
    seed = conv(conv(conv(e4, e4, 5), e4, 5), partitions(24, 5), 5)
    seed[1] -= 744
    assert [seed[i] for i in range(4)] == [1, 0, 196884, 21493760]
    fixed = {n: (sum(seed[i]*seed[n-i] for i in range(n+1))+
                 (seed[n//2] if n % 2 == 0 else 0))//2 for n in range(4)}
    integral = {n: seed.get(2*n-3, 0) for n in range(4)}
    assert (fixed[1]+integral[1], fixed[2]+integral[2]) == (0, 196884)
    assert fixed[3]+integral[3] == 42987520
    assert next(n for n in range(1, 4) if
                (sum(seed[i]*seed[n-i] for i in range(n+1))-
                 (seed[n//2] if n % 2 == 0 else 0))//2) == 2
    assert next(n for n in range(4) if integral[n]) == 3
    # S-transforms of Monster 2A/2B eta quotients, x=q^(1/2).
    positive, negative = eta_plus_power(24, 6), eta_plus_power(-24, 6)
    b = {4: 24, **{6+2*i: 4096*a for i, a in positive.items() if 6+2*i <= 8}}
    a = Counter(b)
    for i, value in negative.items():
        if 2+2*i <= 8:
            a[2+2*i] += value
    moons = {'I': {4*i: n for i, n in seed.items() if i <= 2 and n},
             '2A': {i: x for i, x in a.items() if x}, '2B': b}
    for h, values in moons.items():
        assert {int(i): n for i, n in actual['moonshine_twisted'][h].items()} == values
    mon_trace = {'I': 196884, '2A': 4372, '2B': 276}
    # Class count is derived from the wreath-product conjugacy rule.
    # Sort order only affects the display, not the class.
    inner = {''.join(sorted(t)) for t in combinations_with_replacement('IAB', 3)
             if t.count('A') % 2 == 0}
    saved = actual['e8_cubed_classes']
    assert {''.join(sorted(k)) for k in saved if not k.startswith('S')} == inner
    assert {k for k in saved if k.startswith('S')} == {'SI', 'SB'}
    rowmap = {(r['moonshine_class'], r['e8_class']): r for r in actual['classes']}
    for label in saved:
        if label.startswith('S'):
            tr = conv({2*i: n for i, n in e8.items()}, traces[label[1]], 8)
            tw = conv({2+i//2: n for i, n in e8.items()}, twists[label[1]], 8)
        else:
            tr, tw = {0: 1}, {0: 1}
            for part in label:
                tr, tw = conv(tr, traces[part], 8), conv(tw, twists[part], 8)
        assert {int(i): n for i, n in saved[label]['trace'].items() if n} == tr
        assert {int(i): n for i, n in saved[label]['twisted'].items() if n} == tw
        for h in moons:
            if (h, label) == ('I', 'III'):
                continue
            r = rowmap[h, label]
            for index in (1, 2):
                untwisted = ((744+tr.get(4, 0))//2 if index == 1 else
                             (393768+mon_trace[h]+tr.get(8, 0))//2)
                addition = conv(moons[h], tw, 8).get(index*4, 0)
                word = 'one' if index == 1 else 'two'
                assert r['untwisted_weight_'+word] == untwisted
                assert r['twisted_weight_'+word] == addition
                assert r['orbifold_weight_'+word] == untwisted+addition
    assert len(rowmap) == 23 and actual['excluded_classes'] == 8
    assert actual['unresolved_classes'] == 15
    assert sum(r['status'] == 'excluded' for r in rowmap.values()) == 8
    assert {key for key, r in rowmap.items() if r['status'] == 'excluded'} == (
        {('I', k) for k in saved if k != 'III'} | {('2A', 'III')})
    return {'mixed_classes': 23, 'independent_method': 'Residue generating functions and eta S-transforms',
            'swap_dimensions': {'1': 0, '2': 196884, '3': 42987520}}


def check_neighbour(data):
    item = data['rank_increasing_neighbour']
    original, fixed, other, frame = [sp.Matrix(item[key]) for key in
                                    ('original_basis', 'fixed_basis', 'neighbour_basis', 'orthonormal_frame')]
    for matrix, determinant in zip((original, fixed, other), (1, 4, 1)):
        gram = matrix*matrix.T
        assert gram.det() == determinant
        assert all(x.q == 1 for x in gram)
        assert all(gram[i, i] % 2 == 0 for i in range(24))
        assert matrix*sp.ones(25, 1) == sp.zeros(24, 1)
    assert frame*frame.T == sp.eye(24)
    original_inverse = (original*frame.T).inv()
    neighbour_inverse = (other*frame.T).inv()
    roots = []
    for i, j in combinations(range(24), 2):
        for a, b in product((-1, 1), repeat=2):
            row = sp.zeros(1, 24)
            row[i], row[j] = a, b
            assert all(x.q == 1 for x in row*neighbour_inverse)
            roots.append(row)
    assert len(roots) == 1104
    spinor = sp.ones(1, 24)/2
    assert all(x.q == 1 for x in spinor*neighbour_inverse)
    # Every index-five A24 glue coset has minimum >=4, so original roots
    # are exactly those of A24. The stated minima are exact A_n formulas.
    glue_minima = [Fraction(k*(25-k), 25) for k in (5, 10, 15, 20)]
    assert glue_minima == [4, 6, 6, 4]
    assert item['v_norm'] == 24
    assert all(x.q == 1 for x in (2*spinor)*original_inverse)
    assert any(x.q != 1 for x in spinor*original_inverse)
    return {'original_determinant': 1, 'fixed_determinant': 4,
            'neighbour_determinant': 1, 'd24_roots_embedded': 1104,
            'a24_nontrivial_glue_minima': [int(x) for x in glue_minima]}


def shifted_d24_weight(k, central):
    # Independent exact closest vector calculation over the two D24^+ cosets.
    h2 = [int(i < k//2)+2*central*int(i == 0) for i in range(24)]
    answers = []
    for sector in (0, 1):
        dp = {0: 0}
        for component in h2:
            options = {}
            for parity in (0, 1):
                # z=parity+2m, minimizing (2z+sector+h2)^2.
                floor = (-2*parity-sector-component)//4
                options[parity] = min((4*m+2*parity+sector+component)**2
                                      for m in (floor, floor+1))
            dp = {r: min(value+options[r ^ p] for p, value in dp.items())
                  for r in (0, 1)}
        answers.append(Fraction(dp[0], 8))
    return min(answers)


def check_d24_witness(data):
    item = data['d24_rank15_witness']
    # Enumerate evaluation vectors of all affine functions on F2^4.
    blockwords = [sum(((affine & 16).bit_count() ^ ((affine & 15) & x).bit_count()) % 2 << x
                      for x in range(16)) for affine in range(32)]
    independent_basis = [blockwords[a] << (16*b)
                         for b in range(3) for a in (16, 1, 2, 4, 8)]
    assert independent_basis == item['code_basis']
    assert independent_basis[:10]+independent_basis[11:] == item['complement_basis']
    # Third block constant term is fixed to zero: this is a complement
    # to the full length-48 all-one vector, as used in the saved witness.
    third = blockwords[:16]
    histogram = Counter()
    weight_table = {}
    for a, b, c in product(blockwords, blockwords, third):
        k = a.bit_count()+b.bit_count()+c.bit_count()
        assert k % 8 == 0
        for central in (0, 1):
            key = k, central
            if key not in weight_table:
                weight_table[key] = shifted_d24_weight(k, central)
            rho = weight_table[key]
            assert (2*rho).denominator == 1
            histogram[str(rho)] += 1
    assert dict(histogram) == item['ground_weight_counts']
    assert sum(histogram.values()) == 2**15
    return {'elements_certified': 2**15,
            'independent_method': 'Exact closest vectors in integer and half-integer D24^+ sectors',
            'ground_weight_counts': dict(histogram)}


def main():
    assert Path(os.environ.get('CONDA_PREFIX', '')).name == 'instrMCPdev'
    source = ROOT/'results/orbifold_followup.json'
    data = json.loads(source.read_text())
    out = {'characters': check_characters(data), 'neighbour': check_neighbour(data),
           'd24_witness': check_d24_witness(data)}
    manifest = json.loads((ROOT/'results/sources/orbifold/manifest.json').read_text())
    count = 0
    for row in manifest:
        if 'file' not in row:
            continue
        raw = (ROOT/row['file']).read_bytes()
        assert len(raw) == row['bytes'] and hashlib.sha256(raw).hexdigest() == row['sha256']
        count += 1
    out.update(status='PASS', environment=os.environ['CONDA_PREFIX'], source_files_verified=count,
               artifact_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
               unresolved_route_families=1,
               scope='Arithmetic verification only. Group proofs and literature dependencies '
                     'are in K13_REPORT.tex; 15 mixed classes remain unresolved.')
    (ROOT/'results/orbifold_followup_verification.json').write_text(json.dumps(out, indent=2)+'\n')
    print(json.dumps(out, indent=2))


if __name__ == '__main__':
    main()
