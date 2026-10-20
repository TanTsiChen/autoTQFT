"""Full-kernel mixed equations for the three remaining parent-58 graphs."""
from itertools import combinations
from pathlib import Path
import hashlib
import json
import os

import numpy as np

from algebra import affine_solve, bits
from round10_d9_eighth_phases import eliminate
from round10_d9_mixed import Engine, ROOT, peak_bytes


def main():
    assert Path(os.environ.get('CONDA_PREFIX', '')).name == 'instrMCPdev'
    name = 'results/round12_d9_parent58_extensions.json'
    source = json.loads((ROOT/name).read_text()); e = Engine(); records = []
    for original in source['records']:
        if not original['status'].endswith('LIFT_SURVIVOR'):
            continue
        rec = dict(original); rec['extension_index'] = rec['orbit_index']; rec['orbit_index'] = len(records)
        rec['orbit_size'] = 1
        if len(rec['fixed_basis']) > 7:
            rec['status'] = 'REQUIRES_KERNEL_HYPERPLANE_ENUMERATION'
            records.append(rec); print(rec['orbit_index'], rec['status'], flush=True)
            continue
        assert len(rec['fixed_basis']) == 7
        if original['status'] == 'BINARY_LIFT_SURVIVOR':
            prep = e.prepare(rec['lift'])
            mixed = affine_solve(prep['equations'], len(prep['quotient']), certificate=True)
            rec.update(effective_phase_basis=[str(x) for x in prep['quotient']],
                       discarded_phase_basis=[str(x) for x in prep['discarded']],
                       projected_polar_obstructions=prep['polar_nonzero'], mixed_consistent=mixed['consistent'])
            assert not prep['polar_nonzero']
            if mixed['consistent']:
                rec.update(status='REQUIRES_CUBIC_ANOMALY', mixed_solution=mixed)
            else:
                rec['status'] = 'MIXED_CONTRADICTION'
                rec['mixed_contradiction'] = [dict(origin=prep['origins'][i],
                   coefficient=str(prep['equations'][i][0]), rhs=prep['equations'][i][1])
                   for i in mixed['contradiction_rows']]
        else:
            ms = [e.matrix(g) for g in rec['generators']]; n = 40*len(ms)
            v = np.array([bits(x, 40) for x in rec['fixed_basis']], dtype=np.int64)
            blocks = []; origins = []
            for i, s in enumerate(ms):
                block = np.zeros((40, n+1), dtype=np.int16)
                block[:, 40*i:40*(i+1)] = e.identity+s; block[:, -1] = 4*e.correction(s, s)
                blocks.append(block); origins.extend(['square', i, k] for k in range(40))
                for j, t in enumerate(ms[:i]):
                    block = np.zeros((40, n+1), dtype=np.int16)
                    block[:, 40*i:40*(i+1)] = t-e.identity
                    block[:, 40*j:40*(j+1)] = e.identity-s
                    block[:, -1] = 4*(e.correction(s, t)^e.correction(t, s))
                    blocks.append(block); origins.extend(['commutator', i, j, k] for k in range(40))
            for degree in (1, 2):
                for inds in combinations(range(len(ms)), degree):
                    i = inds[0]
                    phase = np.zeros((40, n), dtype=np.int64)
                    phase[:, 40*i:40*(i+1)] = e.identity
                    constant = np.zeros(40, dtype=np.int64); s = ms[i]
                    if degree == 2:
                        j = inds[1]
                        phase[:, 40*j:40*(j+1)] = s
                        constant = 4*e.correction(ms[j], s)
                        s = s @ ms[j]
                    numerator = v @ (e.identity+s); assert not np.any(numerator % 2)
                    w = numerator//2; gram = w @ e.gram @ w.T
                    assert not np.any(gram % 2)
                    block = np.zeros((7, n+1), dtype=np.int64)
                    block[:, :-1] = w @ phase
                    block[:, -1] = 4*(np.diag(gram)//2+e.correction(s, w))-w @ constant
                    blocks.append(block); origins.extend(['mixed', list(inds), k] for k in range(7))
            matrix = np.concatenate(blocks) % 8; sol = eliminate(matrix)
            rec['mixed_consistent'] = sol['consistent']
            if sol['consistent']:
                rec['status'] = 'GENERAL_PHASE_MIXED_SURVIVOR'
            else:
                chosen = sol['selected_original_rows']; cert = eliminate(matrix[chosen], trace=True)
                assert not cert['consistent']
                rec['status'] = 'EIGHTH_MIXED_CONTRADICTION'
                rec['mixed_contradiction'] = [dict(origin=origins[k], multiplier=int(w))
                                               for k, w in zip(chosen, cert['combination']) if w]
        records.append(rec); print(rec['orbit_index'], rec['status'], flush=True)
    out = dict(status='COMPLETE_THREE_GRAPH_MIXED_TESTS', orbits=records, full_branch_closed=False,
               maximum_resident_set_bytes=peak_bytes(),
               source_sha256={n: hashlib.sha256((ROOT/n).read_bytes()).hexdigest()
                              for n in [name, 'results/round6_bw40_d9.json']})
    (ROOT/'results/round12_d9_parent58_phases.json').write_text(json.dumps(out, indent=2)+'\n')


if __name__ == '__main__':
    main()
