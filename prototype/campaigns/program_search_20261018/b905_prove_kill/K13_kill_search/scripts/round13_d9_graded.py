"""Sign-independent toral bounds on the middle layer of the D9 frame.

The middle quadratic space is A-perp/A, with q(x)=wt(x)/2 modulo 2.
Every section with exact permutation image Q has this same graded action.
No containing-image exclusion is used for a proper subimage.
"""
from pathlib import Path
import hashlib
import json
import os

from algebra import nullspace, quadratic_index
from round9_d9_sections import pull

ROOT = Path(__file__).resolve().parents[1]


def main():
    assert Path(os.environ.get('CONDA_PREFIX', '')).name == 'instrMCPdev'
    names = ['results/round12_d9_sign_transfer.json',
             'results/round12_d9_frame_kernel_verification.json',
             'results/round9_d9_sections.json']
    sign, frame, sections = [json.loads((ROOT/n).read_text()) for n in names]
    affine = sign['residue_code_basis']
    perpendicular = nullspace(affine, 40)
    records = []
    for row, section in zip(frame['records'], sections['records']):
        equations = affine + [x ^ pull(x, p) for p in section['permutations']
                              for x in perpendicular]
        fixed = nullspace(equations, 40)
        gram = [[(x & y).bit_count() for y in fixed] for x in fixed]
        form = quadratic_index(gram)
        w = form['witt_index'] - 6
        d = row['moving_frame_dimension']
        j = row['moving_fixed_frame_dimension']
        bound = w + 6 - d + j
        records.append(dict(class_index=row['class_index'],
                            permutation_rank=row['permutation_rank'],
                            fixed_middle_preimage_basis=fixed,
                            fixed_middle_dimension=len(fixed)-6,
                            preimage_quadratic_form=form,
                            fixed_middle_witt_index=w,
                            moving_frame_dimension=d,
                            moving_fixed_frame_dimension=j,
                            kernel_bound_constant=w+6-d,
                            uniform_kernel_upper_bound=bound,
                            rank26_image_rank_lower_bound=26-bound))
    out = dict(status='GRADED_KERNEL_BOUND_ALL_59_CLASSES',
               full_branch_closed=False,
               kernel_formula='k <= w_Q + 6 - d + e',
               combined_kernel_formula='k <= min(25 + q - b, w_Q + 6) - d + e',
               records=records,
               source_sha256={n: hashlib.sha256((ROOT/n).read_bytes()).hexdigest()
                              for n in names})
    (ROOT/'results/round13_d9_graded.json').write_text(json.dumps(out, indent=2)+'\n')
    print(out['status'])
    print('Image lower bounds:', {r['class_index']: r['rank26_image_rank_lower_bound']
                                 for r in records if r['rank26_image_rank_lower_bound'] > 7})


if __name__ == '__main__':
    main()
