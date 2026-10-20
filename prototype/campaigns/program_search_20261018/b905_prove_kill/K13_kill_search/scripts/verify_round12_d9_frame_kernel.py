"""Replay frame-kernel bounds directly on the actual 40 frame residues."""
from pathlib import Path
from collections import Counter
import hashlib
import json
import os

import sympy as sp

ROOT = Path(__file__).resolve().parents[1]


def span(basis):
    values = [0]
    for x in basis:
        values += [v ^ x for v in values]
    return values


def main():
    assert Path(os.environ.get('CONDA_PREFIX', '')).name == 'instrMCPdev'
    name = 'results/round12_d9_frame_kernel.json'
    saved = json.loads((ROOT/name).read_text())
    for path, digest in saved['source_sha256'].items():
        assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest() == digest
    sections = json.loads((ROOT/'results/round9_d9_sections.json').read_text())['records']
    sign = json.loads((ROOT/'results/round12_d9_sign_transfer.json').read_text())
    polynomial = sign['polynomial_basis']
    bad = set(sign['bad_polynomials'])
    support1 = json.loads((ROOT/'results/round12_d9_parent1_support_verification.json').read_text())
    assert support1['status']=='PASS_PARENT1_ALL_INVARIANT_EIGHT_SPACES_HAVE_BAD_SUPPORT_AT_MOST_63'
    evaluation_columns = [sum(((x >> i) & 1) << j for j, x in enumerate(polynomial)) for i in range(40)]
    lattice = json.loads((ROOT/'results/round6_bw40_d9.json').read_text())
    frame_rows = sp.Matrix(lattice['frame_basis'])*sp.Matrix(lattice['neighbour_basis']).inv()
    assert all(x.q == 1 for x in frame_rows)
    actual = [sum((int(x) & 1) << j for j, x in enumerate(row)) for row in frame_rows.tolist()]
    places = []
    space = {0}
    for i, word in enumerate(actual):
        if word not in space:
            places.append(i)
            space |= {x ^ word for x in space}
    assert len(places) == 6 and len(space) == 64
    fixed_rows = span([actual[i] for i in places])
    records = []
    for rec, section in zip(saved['records'], sections):
        assert rec['class_index'] == section['class_index']
        q = section['permutation_rank']
        permutations = section['permutations']
        assert len(permutations) == q == rec['permutation_rank']
        identity = tuple(range(40))
        group = {identity}
        for p in permutations:
            assert sorted(p) == list(identity)
            assert all(p[p[i]] == i for i in range(40))
            assert all(p[t[i]] == t[p[i]] for t in permutations for i in range(40))
            group |= {tuple(p[g[i]] for i in range(40)) for g in group}
        assert len(group) == 2**q
        maps = [dict(zip(fixed_rows, span([actual[p[i]] for i in places]))) for p in permutations]
        assert all(set(m.values()) == space for m in maps)
        moving = {0}
        for m in maps:
            for x in fixed_rows:
                y = x ^ m[x]
                moving |= {v ^ y for v in moving}
        fixed = {x for x in space if all(m[x] == x for m in maps)}
        common = moving & fixed
        d, f, j = (len(s).bit_length()-1 for s in (moving, fixed, common))
        assert (d, f, j) == (rec['moving_frame_dimension'], rec['fixed_frame_dimension'], rec['moving_fixed_frame_dimension'])
        assert rec['rank_upper_constant'] == 25+q-d
        required = max(0, 1-q+d)
        assert rec['required_kernel_moving_intersection_at_rank26'] == required
        assert rec['possible_kernel_moving_intersection_ranks'] == list(range(required, j+1))
        assert rec['exact_projection_class_excluded_at_rank26'] == (required > j)
        # Independent invariant equations: equate evaluation columns along
        # the actual coordinate orbits, instead of acting on coefficients.
        equations = [evaluation_columns[i] ^ evaluation_columns[p[i]] for p in permutations for i in range(40)]
        pivots = {}
        for row in equations:
            while row:
                pivot = row.bit_length()-1
                if pivot not in pivots:
                    pivots[pivot] = row
                    break
                row ^= pivots[pivot]
        invariant = rec['invariant_polynomial_basis']
        words = span(invariant)
        a = 16-len(pivots)
        assert len(invariant) == rec['invariant_polynomial_dimension'] == a
        assert len(set(words)) == 2**a
        assert all((word & row).bit_count() % 2 == 0 for word in invariant for row in equations)
        positions = [k for k, word in enumerate(words) if word in bad]
        count = len(positions)
        assert count == rec['invariant_bad_polynomial_count']
        spectrum = [count-2*sum((u & k).bit_count() & 1 for k in positions) for u in range(1, 2**a)]
        assert Counter(spectrum) == Counter({int(k): v for k, v in rec['invariant_nonzero_fourier_histogram'].items()})
        ordered = sorted(spectrum, reverse=True)
        supplementary = rec['supplementary_bad_polynomial_bounds']
        assert supplementary == ({'8':63} if rec['class_index']==1 else {})
        if rec['class_index']==1: assert invariant == support1['invariant_polynomial_basis']
        found = None
        assert len(rec['invariant_polynomial_subspace_bounds']) == max(0, a-1)
        for bound, p in zip(rec['invariant_polynomial_subspace_bounds'], range(2, a+1)):
            den = 2**(a-p)
            num = count+sum(ordered[:den-1])
            assert bound == dict(polynomial_rank=p, numerator_upper=num, denominator=den, bad_count_upper=num//den)
            effective = min(num//den, supplementary.get(str(p),num//den))
            if effective < 2**(p-2) and found is None: found = p
            if found is not None: assert effective < 2**(p-2)
        assert found == rec['polynomial_rank_threshold_for_direct_frame_enlargement']
        threshold = q+8+found if found is not None and f <= 6-q else None
        assert threshold == rec['image_rank_threshold_excluded_by_direct_frame_enlargement']
        assert rec['direct_enlargement_action_rank_upper'] == 19+q+f
        # Enumerate all feasible intersection dimensions to check the rank
        # accounting, including the overlap already inside the given action.
        for e in range(j+1):
            for h in range(e, min(f, 6-d+e)+1):
                m = 6-d-h+e
                assert 0 <= m <= 6-h
                transported = 26-q-m+6-h
                assert transported == 26-q+d-e
                assert (transported <= 25) == (e >= d-q+1)
        records.append(dict(class_index=rec['class_index'], permutation_rank=q,
                            moving_frame_dimension=d, fixed_frame_dimension=f,
                            moving_fixed_frame_dimension=j,
                            possible_kernel_moving_intersection_ranks=rec['possible_kernel_moving_intersection_ranks'],
                            invariant_polynomial_dimension=a, invariant_bad_polynomial_count=count,
                            polynomial_rank_threshold_for_direct_frame_enlargement=found,
                            image_rank_threshold_excluded_by_direct_frame_enlargement=threshold,
                            direct_enlargement_action_rank_upper=19+q+f))
    assert len(records) == len(sections) == 59
    closed = [r['class_index'] for r in records if not r['possible_kernel_moving_intersection_ranks']]
    assert closed == saved['exact_projection_classes_excluded_at_rank26'] == [0, 12]
    out = dict(status='PASS_FRAME_KERNEL_BOUNDS_ALL_59_CLASSES', full_branch_closed=False,
               formula='r <= 25 + q - d + e', kernel_formula='k <= 25 + q - d + e - b',
               exact_projection_classes_excluded_at_rank26=closed,
               permutation_classes_verified=59, records=records,
               invariant_support_classes_verified=59,
               source_sha256={path: hashlib.sha256((ROOT/path).read_bytes()).hexdigest()
                              for path in [name, 'results/round9_d9_sections.json',
                                           'results/round6_bw40_d9.json',
                                           'results/round12_d9_sign_transfer.json',
                                           'results/round12_d9_parent1_support_verification.json',
                                           'results/round12_d9_sign_transfer_verification.json']})
    (ROOT/'results/round12_d9_frame_kernel_verification.json').write_text(json.dumps(out, indent=2)+'\n')
    print(out['status'], 'whole exact quotient classes closed', closed, flush=True)


if __name__ == '__main__':
    main()
