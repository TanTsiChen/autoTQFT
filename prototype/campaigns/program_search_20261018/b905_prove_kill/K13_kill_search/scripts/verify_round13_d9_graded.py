"""Independent graded replay: actual frame and Gauss sums, no Witt reducer."""
from pathlib import Path
from itertools import product
import hashlib
import json
import os

import sympy as sp

ROOT = Path(__file__).resolve().parents[1]


def echelon(rows):
    pivots = {}
    for x in rows:
        while x:
            j = (x & -x).bit_length()-1
            if j not in pivots:
                pivots[j] = x
                break
            x ^= pivots[j]
    return [pivots[j] for j in sorted(pivots)]


def span(rows):
    out = [0]
    for x in rows:
        out += [y ^ x for y in out]
    return out


def gauss_sum(rows):
    # Meet in the middle: sum the first half exactly for every polar
    # character, then pair it with all words in the second half.
    split = len(rows)//2
    left, right = span(rows[:split]), span(rows[split:])
    table = [1 if (x.bit_count()//2) % 2 == 0 else -1 for x in left]
    step = 1
    while step < len(table):
        for start in range(0, len(table), 2*step):
            for j in range(start, start+step):
                a, b = table[j], table[j+step]
                table[j], table[j+step] = a+b, a-b
        step *= 2
    result = 0
    for y in right:
        character = sum(((x & y).bit_count() & 1) << j for j, x in enumerate(rows[:split]))
        result += (-1 if (y.bit_count()//2) & 1 else 1)*table[character]
    return result


def main():
    assert Path(os.environ.get('CONDA_PREFIX', '')).name == 'instrMCPdev'
    path = 'results/round13_d9_graded.json'
    saved = json.loads((ROOT/path).read_text())
    for name, digest in saved['source_sha256'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest() == digest
    source = json.loads((ROOT/'results/round6_bw40_d9.json').read_text())
    physical = 2*sp.Matrix(source['neighbour_basis'])*sp.Matrix(source['frame_basis']).inv()
    twice = 2*physical
    assert all(x.q == 1 for x in twice)
    affine = echelon(sum((int(x) & 1) << j for j, x in enumerate(row)) for row in twice.tolist())
    assert len(affine) == 6
    affine_words = set(span(affine))
    sections = json.loads((ROOT/'results/round9_d9_sections.json').read_text())['records']
    out_rows = []
    for row, section in zip(saved['records'], sections):
        fixed = row['fixed_middle_preimage_basis']
        assert len(echelon(fixed)) == len(fixed)
        # The common kernel equations are obtained by quotient reduction,
        # rather than by the producer's perpendicular fixed-vector test.
        a_piv = {((x & -x).bit_length()-1): x for x in affine}
        def reduce_a(x):
            for j, v in sorted(a_piv.items()):
                if x >> j & 1:
                    x ^= v
            return x
        constraints = list(affine)
        for p in section['permutations']:
            columns = [reduce_a((1 << i) ^ (1 << p[i])) for i in range(40)]
            constraints += [sum(((v >> j) & 1) << i for i, v in enumerate(columns))
                            for j in range(40)]
        assert len(fixed) == 40-len(echelon(constraints))
        assert all(not ((x & y).bit_count() & 1) for x in fixed for y in affine)
        assert all(reduce_a(x ^ sum(((x >> p[i]) & 1) << i for i in range(40))) == 0
                   for x in fixed for p in section['permutations'])
        assert len(echelon(fixed+affine)) == len(fixed)
        polar = [sum(((x & y).bit_count() & 1) << j for j, y in enumerate(fixed)) for x in fixed]
        pr = len(echelon(polar))
        dim = len(fixed)
        g = gauss_sum(fixed)
        if g == 0:
            witt = dim-pr//2-1
            odd, arf = True, None
        else:
            assert abs(g) == 1 << (dim-pr//2)
            odd, arf = False, int(g < 0)
            witt = dim-pr//2-arf
        assert row['preimage_quadratic_form'] == dict(dimension=dim, polar_rank=pr,
            radical_dimension=dim-pr, radical_odd=odd, arf=arf, witt_index=witt)
        w = witt-6
        assert row['fixed_middle_witt_index'] == w
        d, j = row['moving_frame_dimension'], row['moving_fixed_frame_dimension']
        assert row['kernel_bound_constant'] == w+6-d
        assert row['uniform_kernel_upper_bound'] == w+6-d+j
        assert row['rank26_image_rank_lower_bound'] == 26-(w+6-d+j)
        out_rows.append(dict(class_index=row['class_index'], fixed_middle_witt_index=w,
                             gauss_sum=g, **{k: row[k] for k in ('kernel_bound_constant',
                                 'uniform_kernel_upper_bound', 'rank26_image_rank_lower_bound')}))
    out = dict(status='PASS_GRADED_KERNEL_BOUND_ALL_59_CLASSES',
               full_branch_closed=False, permutation_classes_verified=59,
               kernel_formula=saved['kernel_formula'], records=out_rows,
               source_sha256={n: hashlib.sha256((ROOT/n).read_bytes()).hexdigest() for n in
                   [path, 'results/round6_bw40_d9.json', 'results/round9_d9_sections.json']})
    (ROOT/'results/round13_d9_graded_verification.json').write_text(json.dumps(out, indent=2)+'\n')
    print(out['status'])


if __name__ == '__main__':
    main()
