"""A uniform <1/4 support bound for every invariant eight-space of class 1."""
from pathlib import Path
import hashlib
import json
import os
import subprocess
import tempfile

import numpy as np

from algebra import nullspace, pack, span
from round10_d9_mixed import ROOT, peak_bytes


def main():
    assert Path(os.environ.get('CONDA_PREFIX', '')).name == 'instrMCPdev'
    names = ['results/round9_d9_sections.json', 'results/round12_d9_sign_transfer.json',
             'scripts/round12_d9_parent1_support.cpp']
    section = json.loads((ROOT/names[0]).read_text())['records'][1]
    sign = json.loads((ROOT/names[1]).read_text())
    polynomial = sign['polynomial_basis']
    reverse = {x: i for i, x in enumerate(span(polynomial))}
    equations = []
    for p in section['permutations']:
        columns = [reverse[sum(((s >> p[j]) & 1) << j for j in range(40))] ^ (1 << k)
                   for k, s in enumerate(polynomial)]
        equations.extend(pack((x >> j) & 1 for x in columns) for j in range(16))
    invariant = nullspace(equations, 16)
    assert len(invariant) == 12
    bad = set(sign['bad_polynomials'])
    f = np.array([int(x in bad) for x in span(invariant)], dtype=np.int64)
    assert sum(f) == 187
    for j in range(12):
        step = 1 << j
        blocks = f.reshape(-1, 2*step)
        left, right = blocks[:, :step].copy(), blocks[:, step:].copy()
        blocks[:, :step], blocks[:, step:] = left+right, left-right
    ordered = sorted(map(int, f[1:]), reverse=True)
    low_case = sum(ordered[:6])+9*27
    assert low_case == 833
    with tempfile.TemporaryDirectory(prefix='k13-parent1-support-') as directory:
        work = Path(directory)
        weights = work/'weights.txt'
        weights.write_text(' '.join(map(str, f))+'\n')
        executable = work/'scan'
        subprocess.run(['c++', '-O3', '-std=c++17', str(ROOT/names[2]), '-o', str(executable)], check=True)
        scan = json.loads(subprocess.check_output([str(executable), str(weights)], text=True))
    assert scan['maximum_nonconstant_sum'] == 757
    upper = (187+max(low_case, scan['maximum_nonconstant_sum']))//16
    assert upper == 63 < 64
    out = dict(status='PARENT1_INVARIANT_EIGHT_SPACE_SUPPORT_CERTIFICATE',
               class_index=1, invariant_polynomial_basis=invariant,
               fourier_coefficients=list(map(int, f)), high_cutoff=27,
               low_case_high_point_count_at_most=6, low_case_nonconstant_sum_upper=low_case,
               cover=scan, uniform_bad_polynomial_count_upper=upper,
               nonzero_mixed_support_minimum=64, resulting_image_rank_threshold=17,
               full_branch_closed=False, maximum_resident_set_bytes=peak_bytes(),
               source_sha256={n: hashlib.sha256((ROOT/n).read_bytes()).hexdigest() for n in names})
    (ROOT/'results/round12_d9_parent1_support.json').write_text(json.dumps(out, indent=2)+'\n')
    print('Parent 1 invariant eight-spaces: bad support <=63<64;', scan, flush=True)


if __name__ == '__main__':
    main()
