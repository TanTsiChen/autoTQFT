"""Frame-transfer kernel constraints for all 59 exact permutation images."""
from pathlib import Path
import ast
from collections import Counter
import hashlib
import json
import os

import numpy as np

from algebra import echelon, nullspace, pack, span
from round10_d9_mixed import ROOT, peak_bytes


def main():
    assert Path(os.environ.get('CONDA_PREFIX', '')).name == 'instrMCPdev'
    names = ['results/round8_d9_gl5_elementary.gapdata',
             'results/round9_d9_sections.json', 'results/round8_d9_frame.json',
             'results/round12_d9_sign_transfer.json',
             'results/round12_d9_parent1_support_verification.json',
             'results/round12_d9_sign_transfer_verification.json']
    old = json.loads((ROOT/names[-1]).read_text())
    assert old['all_sign_images_excluded_at_action_rank26']
    classes = ast.literal_eval((ROOT/names[0]).read_text())
    sections = json.loads((ROOT/names[1]).read_text())['records']
    sign_data = json.loads((ROOT/'results/round12_d9_sign_transfer.json').read_text())
    polynomial = sign_data['polynomial_basis']
    evaluations = span(polynomial)
    reverse = {value: i for i, value in enumerate(evaluations)}
    bad = set(sign_data['bad_polynomials'])
    parent1_support = json.loads((ROOT/'results/round12_d9_parent1_support_verification.json').read_text())
    assert parent1_support['uniform_bad_polynomial_count_upper'] == 63
    records = []
    for i, (q, _, _, _, generators) in enumerate(classes):
        differences = [[g[(1 << j)-1] ^ (1 << j) for j in range(5)] for g in generators]
        moving = echelon(x for matrix in differences for x in matrix)
        fixed = nullspace([pack((matrix[j] >> k) & 1 for j in range(5))
                           for matrix in differences for k in range(5)], 5)
        common = nullspace(nullspace(moving, 5)+nullspace(fixed, 5), 5)
        d, j = len(moving), len(common)
        needed = max(0, d-q+1)
        equations = []
        for permutation in sections[i]['permutations']:
            differences_poly = [reverse[sum(((s >> permutation[j]) & 1) << j for j in range(40))] ^ (1 << k)
                                for k, s in enumerate(polynomial)]
            equations.extend(pack((x >> j) & 1 for x in differences_poly) for j in range(16))
        invariant = nullspace(equations, 16)
        words = span(invariant)
        a = len(invariant)
        spectrum = np.array([int(x in bad) for x in words], dtype=np.int64)
        bad_count = int(sum(spectrum))
        for level in range(a):
            step = 1 << level
            blocks = spectrum.reshape(-1, 2*step)
            left, right = blocks[:, :step].copy(), blocks[:, step:].copy()
            blocks[:, :step], blocks[:, step:] = left+right, left-right
        ordered = sorted(map(int, spectrum[1:]), reverse=True)
        support_bounds = []
        for p in range(2, a+1):
            denominator = 1 << (a-p)
            numerator = bad_count+sum(ordered[:denominator-1])
            support_bounds.append(dict(polynomial_rank=p, numerator_upper=numerator,
                                       denominator=denominator, bad_count_upper=numerator//denominator))
        supplementary = {}
        if i == 1:
            assert invariant == parent1_support['invariant_polynomial_basis']
            supplementary['8'] = 63
        effective = lambda r: min(r['bad_count_upper'], supplementary.get(str(r['polynomial_rank']), r['bad_count_upper']))
        threshold = next((r['polynomial_rank'] for r in support_bounds
                          if effective(r) < 1 << (r['polynomial_rank']-2)), None)
        if threshold is not None:
            assert all(effective(r) < 1 << (r['polynomial_rank']-2)
                       for r in support_bounds if r['polynomial_rank'] >= threshold)
        image_threshold = q+8+threshold if threshold is not None and len(fixed)+1 <= 6-q else None
        records.append(dict(class_index=i, permutation_rank=q,
                            moving_natural_basis=moving, fixed_natural_basis=fixed,
                            moving_fixed_natural_basis=common,
                            moving_frame_dimension=d, fixed_frame_dimension=len(fixed)+1,
                            moving_fixed_frame_dimension=j,
                            rank_upper_constant=25+q-d,
                            required_kernel_moving_intersection_at_rank26=needed,
                            possible_kernel_moving_intersection_ranks=list(range(needed, j+1)),
                            exact_projection_class_excluded_at_rank26=needed > j,
                            invariant_polynomial_basis=invariant, invariant_polynomial_dimension=a,
                            invariant_bad_polynomial_count=bad_count,
                            invariant_nonzero_fourier_histogram=dict(sorted(Counter(map(int, spectrum[1:])).items())),
                            invariant_polynomial_subspace_bounds=support_bounds,
                            supplementary_bad_polynomial_bounds=supplementary,
                            polynomial_rank_threshold_for_direct_frame_enlargement=threshold,
                            image_rank_threshold_excluded_by_direct_frame_enlargement=image_threshold,
                            direct_enlargement_action_rank_upper=25+q-6+(len(fixed)+1)))
    closed = [r['class_index'] for r in records if r['exact_projection_class_excluded_at_rank26']]
    assert closed == [0, 12]
    out = dict(status='FRAME_KERNEL_BOUND_FOR_ALL_59_PERMUTATION_CLASSES',
               full_branch_closed=False, formula='r <= 25 + q - d + e',
               kernel_formula='k <= 25 + q - d + e - b',
               records=records, exact_projection_classes_excluded_at_rank26=closed,
               scope='The quotient class is the exact GL(5,2) image, not merely a containing permutation group.',
               maximum_resident_set_bytes=peak_bytes(),
               source_sha256={n: hashlib.sha256((ROOT/n).read_bytes()).hexdigest() for n in names})
    (ROOT/'results/round12_d9_frame_kernel.json').write_text(json.dumps(out, indent=2)+'\n')
    print(out['formula'], 'exact projection classes excluded:', closed, flush=True)
    print('New large-image thresholds:', {r['class_index']: r['image_rank_threshold_excluded_by_direct_frame_enlargement']
        for r in records if r['class_index'] and r['image_rank_threshold_excluded_by_direct_frame_enlargement'] is not None
        and r['image_rank_threshold_excluded_by_direct_frame_enlargement'] <= 18}, flush=True)


if __name__ == '__main__':
    main()
