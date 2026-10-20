"""Independent finite checks for one round-7 two-A upper certificate."""
import hashlib
import json
import os
from pathlib import Path
import sys
from fractions import Fraction
from itertools import combinations
from collections import Counter

from verify_round6_e8_mixed_higha import glue_checks, rank, generated

ROOT = Path(__file__).resolve().parents[1]


def check_odd(cert):
    b, u, record = cert['b'], cert['spectators'], cert['odd_B_checks']
    # A different OR parametrization: complements of codimension <= 2 kernels.
    points = set(range(16))
    kernels = {frozenset(points)}
    hyperplanes = [frozenset(x for x in points if not ((x & a).bit_count() % 2))
                   for a in range(1, 16)]
    kernels.update(hyperplanes)
    kernels.update(x & y for x, y in combinations(hyperplanes, 2))
    counts = Counter(4-rank(x & y) for x in kernels for y in kernels if x != y)
    assert len(kernels) == record['OR_functions'] == 51
    assert {str(k): v for k, v in counts.items()} == record['support_rank_histogram']
    assert sum(counts.values()) == record['unequal_OR_pairs'] == 2550
    for x in kernels:
        for y in kernels:
            if len(x & y) == 1:
                assert len(x) == len(y) == 4

    # Quaternion units are (sign, axis); axes 0,1,2,3 are 1,i,j,k.
    def multiply(x, y):
        sx, a = x
        sy, c = y
        sign = sx ^ sy
        if a == 0: return sign, c
        if c == 0: return sign, a
        if a == c: return sign ^ 1, 0
        return sign ^ int((a, c) not in ((1, 2), (2, 3), (3, 1))), a ^ c

    units = [(s, a) for s in (0, 1) for a in range(4)]
    pairs = [(x, y) for x in units for y in units if x[1] == y[1]]
    def word(pair):
        x, y = pair
        axis = x[1]
        relative = x[0] ^ y[0]
        return sum((relative ^ ((axis & point).bit_count() % 2)) << point for point in range(4))

    images = Counter(word(pair) for pair in pairs)
    assert len(pairs) == 16 and set(images.values()) == {2}
    assert sorted(images) == record['even_four_words']
    for x in pairs:
        for y in pairs:
            z = multiply(x[0], y[0]), multiply(x[1], y[1])
            assert word(z) == word(x) ^ word(y)
    for level in (1, 3):
        for pair in pairs:
            weights = [Fraction(level, 4) if x[1] else Fraction(level*x[0]) for x in pair]
            assert (sum(weights) - Fraction(level*word(pair).bit_count(), 4)) % 2 == 0
    words = sorted(images)
    q = lambda w: (w.bit_count()//2) % 2
    polar = [[q(x ^ y) ^ q(x) ^ q(y) for y in (3, 5, 9)] for x in (3, 5, 9)]
    assert rank(sum(v << j for j, v in enumerate(row)) for row in polar) == 2
    assert [x for x in words if all((q(x^y)^q(x)^q(y)) == 0 for y in words)] == [0, 15]
    assert all(q(x) == 0 for x in (0, 15))
    for w in words:
        assert (3*w.bit_count()-w.bit_count())//4 % 2 == q(w)
    # The original and pointwise cover kernels are reconstructed directly.
    central = []
    pointwise = []
    for T in (0, 1):
        for v in range(4):
            for X in range(1 << b):
                if (v.bit_count()+X.bit_count()) % 2:
                    continue
                exceptional = v ^ (3*T)
                central.append((T, v, X))
                if exceptional == 0:
                    assert v == 3*T and X.bit_count() % 2 == 0
                    pointwise.append((T, v, X))
    assert len(central) == 1 << (b+2) and len(pointwise) == 1 << b
    central_images = {X | ((v.bit_count()%2) << b) for T, v, X in central}
    assert len(central_images) == 1 << b
    assert sum(X == 0 and v.bit_count()%2 == 0 for T, v, X in central) == 4
    assert record['maximum_code_map_kernel_rank'] - record['cover_rank'] == 2
    N = 16*(b+u)+24
    upper = (5*N)//16+1
    assert record['code_length_after'] == N
    assert record['code_length_before'] == N+8
    assert upper == record['compressed_code_upper']
    assert upper+2 == record['group_upper'] == cert['full_rank_exact']
    Nsmall = 16*(b+u)+4
    assert (5*Nsmall-8)//16+1 == record['pointwise_rank_upper']
    return dict(OR_pairs=2550, quaternion_products=256, rational_pair_weights=32,
                even_four_polar_rank=2, central_kernel_order=len(central),
                pointwise_kernel_order=len(pointwise), compressed_code_upper=upper)


def main():
    assert Path(os.environ.get('CONDA_PREFIX', '')).name == 'instrMCPdev'
    path = ROOT / sys.argv[1]
    cert = json.loads(path.read_text())
    for name, digest in cert['source_sha256'].items():
        assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == digest, name
    b, u = cert['b'], cert['spectators']
    assert b >= 2
    assert cert['c'] == 8 * (2 + b + u)
    assert cert['full_rank_exact'] == 5 * (2 + b + u)
    glue = glue_checks([cert['glue']])
    expected = set()
    for fA in (0, 2):
        qA = 1 - fA // 2
        for fB in range(b, -1, -2):
            pairs = (b - fB) // 2
            for p in range(int(bool(qA + pairs)), qA + pairs + 1):
                if pairs:
                    upper = 9*fA//2 + 7*qA + 5*fB + 8*pairs + p + 2 + qA
                elif qA:
                    # Paired A squares cancel, so (1+b)nu = 0 on E0.
                    upper = (8 if b % 2 else 7) + 5*b + p + 1
                else:
                    upper = 5 * (b + 2)  # Exact E8^2 N_b inverse neighbour.
                assert upper <= 5 * (b + 2)
                expected.add((bool(qA), pairs, p, upper))
    actual = {(r['A_swap'], r['B_pairs'], r['permutation_rank'], r['core_upper_bound'])
              for r in cert['component_profiles']}
    assert actual == expected and len(actual) == len(cert['component_profiles'])
    lower = json.loads((ROOT / 'results/neighbours_round5.json').read_text())
    matches = [r for r in lower['E8_all_involution_classes'] if r['c'] == cert['c']
        and r['swaps'] == 0 and r['A_type_one'] == 2 and r['B_type_zero'] == b
        and r['identity_factors'] == u]
    assert len(matches) == 1
    # The round-five theorem supplies the faithful adapted equality action;
    # this check identifies the precise source class, not a new proof of it.
    out = dict(status='PASS', class_id=cert['class_id'], full_rank_exact=cert['full_rank_exact'],
        rational_glue=glue, component_profiles=len(expected),
        certificate_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
        scope='Independent finite arithmetic; named group, code, transport inputs retained')
    if b % 2:
        out['odd_B_checks'] = check_odd(cert)
    path.with_name(path.stem + '_verification.json').write_text(json.dumps(out, indent=2) + '\n')
    print(f'PASS {cert["class_id"]}: exact rank {cert["full_rank_exact"]}; {len(expected)} component profiles')


if __name__ == '__main__':
    main()
