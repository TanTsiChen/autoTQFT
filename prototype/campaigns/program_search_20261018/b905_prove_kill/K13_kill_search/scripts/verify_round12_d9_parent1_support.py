"""Independent vectorized span traversal of the high-Fourier support cover."""
from itertools import combinations
from pathlib import Path
import hashlib
import json
import os
import resource
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]


def span(rows):
    values = [0]
    for x in rows: values += [v ^ x for v in values]
    return values


def spans(rows):
    out = np.zeros((len(rows), 1 << rows.shape[1]), dtype=np.uint16)
    for i in range(rows.shape[1]):
        step = 1 << i
        out[:, step:2*step] = out[:, :step] ^ rows[:, i, None]
    return out


def main():
    assert Path(os.environ.get('CONDA_PREFIX', '')).name == 'instrMCPdev'
    name = 'results/round12_d9_parent1_support.json'
    saved = json.loads((ROOT/name).read_text())
    for p, digest in saved['source_sha256'].items():
        assert hashlib.sha256((ROOT/p).read_bytes()).hexdigest() == digest
    sign = json.loads((ROOT/'results/round12_d9_sign_transfer.json').read_text())
    section = json.loads((ROOT/'results/round9_d9_sections.json').read_text())['records'][1]
    polynomial = sign['polynomial_basis']
    columns = [sum(((s >> i) & 1) << j for j, s in enumerate(polynomial)) for i in range(40)]
    equations = [columns[i] ^ columns[p[i]] for p in section['permutations'] for i in range(40)]
    pivots = {}
    for row in equations:
        while row:
            i = row.bit_length()-1
            if i not in pivots: pivots[i] = row; break
            row ^= pivots[i]
    assert len(pivots) == 4
    basis = saved['invariant_polynomial_basis']
    words = span(basis)
    assert len(basis) == 12 and len(set(words)) == 4096
    assert all((w & row).bit_count() % 2 == 0 for w in basis for row in equations)
    bad = set(sign['bad_polynomials'])
    support = [i for i, w in enumerate(words) if w in bad]
    assert len(support) == 187
    # Direct sums; the producer uses a Walsh transform.
    f = np.array([187-2*sum((u & v).bit_count() & 1 for v in support) for u in range(4096)], dtype=np.int64)
    assert list(map(int, f)) == saved['fourier_coefficients']
    high = np.flatnonzero(f[1:] > 27)+1
    assert len(high) == saved['cover']['high_points'] == 124
    low_upper = sum(sorted(map(int, f[1:]), reverse=True)[:6])+9*27
    assert low_upper == saved['low_case_nonconstant_sum_upper'] == 833
    total = maximum = 0
    # Each batch fixes the smallest high basis vector. Rank is tested by
    # counting zero preimages in its full 16-point span, not scalar pivots.
    for i, a in enumerate(high[:-3]):
        tail = high[i+1:]
        triples = np.fromiter((int(x) for row in combinations(tail, 3) for x in row), dtype=np.uint16).reshape(-1, 3)
        rows = np.column_stack((np.full(len(triples), a, dtype=np.uint16), triples))
        points = spans(rows)
        good = np.sum(points == 0, axis=1) == 1
        values = f[points[good]].sum(axis=1)-187
        total += int(np.sum(good))
        if len(values): maximum = max(maximum, int(np.max(values)))
    assert total == saved['cover']['tested_high_four_bases']
    triples = np.fromiter((int(x) for row in combinations(high, 3) for x in row), dtype=np.uint16).reshape(-1, 3)
    points = spans(triples)
    good = (np.sum(points == 0, axis=1) == 1) & np.all(f[points[:, 1:]] > 27, axis=1)
    planes = np.unique(np.sort(points[good, 1:], axis=1), axis=0)
    assert len(planes) == saved['cover']['all_high_three_spaces'] == 212
    extensions = 0
    for plane in planes:
        a, b = map(int, plane[:2])
        c = next(int(x) for x in plane if x not in (a, b, a ^ b))
        rows = np.column_stack((np.tile(np.array([a,b,c], dtype=np.uint16), (4096,1)), np.arange(4096,dtype=np.uint16)))
        points = spans(rows)
        good = np.sum(points == 0, axis=1) == 1
        extensions += int(np.sum(good))
        maximum = max(maximum, int(np.max(f[points[good]].sum(axis=1)-187)))
    assert extensions == saved['cover']['tested_extensions']
    assert maximum == saved['cover']['maximum_nonconstant_sum'] == 757
    witness = saved['cover']['maximizing_basis']
    assert len(set(span(witness))) == 16 and sum(int(f[x]) for x in span(witness))-187 == maximum
    upper = (187+max(maximum, low_upper))//16
    assert upper == saved['uniform_bad_polynomial_count_upper'] == 63 < 64
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    if sys.platform != 'darwin': peak *= 1024
    assert peak < 4*1024**3
    out = dict(status='PASS_PARENT1_ALL_INVARIANT_EIGHT_SPACES_HAVE_BAD_SUPPORT_AT_MOST_63',
               full_branch_closed=False, class_index=1,
               invariant_polynomial_basis=basis, invariant_polynomial_dimension=12,
               polynomial_subspace_dimension=8, uniform_bad_polynomial_count_upper=63,
               nonzero_mixed_support_minimum=64, resulting_image_rank_threshold=17,
               direct_fourier_sums=4096, covered_high_point_bases_and_extensions=total+extensions,
               all_high_three_spaces=212, maximum_resident_set_bytes=peak,
               source_sha256={p: hashlib.sha256((ROOT/p).read_bytes()).hexdigest()
                              for p in [name]+list(saved['source_sha256'])})
    (ROOT/'results/round12_d9_parent1_support_verification.json').write_text(json.dumps(out, indent=2)+'\n')
    print(out['status'], total+extensions, 'independently checked candidate bases/extensions', flush=True)


if __name__ == '__main__':
    main()
