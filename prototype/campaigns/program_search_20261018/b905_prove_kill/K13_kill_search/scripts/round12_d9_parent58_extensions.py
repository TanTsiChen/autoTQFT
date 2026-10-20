"""All root graphs over the three surviving rank-11 core image orbits."""
from itertools import product
from pathlib import Path
import hashlib
import json
import math
import os

import numpy as np

from algebra import affine_solve, nullspace, pack, rank
from round10_d9_eighth_phases import eliminate
from round10_d9_mixed import Engine, ROOT, peak_bytes
from round11_d9_image import binary_lift, word_generators
from round11_d9_normalizer import Normalizer
from round12_d9_sign_screen import kernel_bound


def main():
    assert Path(os.environ.get('CONDA_PREFIX', '')).name == 'instrMCPdev'
    names = ['results/round12_d9_parent58_lifts.json', 'results/round12_d9_parent58_cover.json',
             'results/round9_d9_full_images.json', 'results/round8_d9_frame.json',
             'results/round6_bw40_d9.json']
    lifts, cover, full, frame, _ = [json.loads((ROOT/n).read_text()) for n in names]
    assert lifts['complete']
    survivors = [r for r in lifts['orbits'] if r['consistent']]
    assert len(survivors) == 3 and sum(r['orbit_size'] for r in survivors) == 532
    parent = next(r for r in full['records'] if (r['class_index'], r['section_index']) == (58, 0))
    e = Engine(); n = Normalizer(e, parent); roots = frame['D9_root_axes']
    rb = [n.coordinates(dict(sign_mask=(1 << roots[0]) | (1 << j), permutation=list(range(40))))
          for j in roots[1:]]
    cb = cover['parent_image_word_basis']; assert rank(cb+rb) == 21
    root_pairs = []
    for n00 in range(10):
        for n01 in range(10-n00):
            for n10 in range(10-n00-n01):
                n11 = 9-n00-n01-n10
                if (n10+n11) % 2 or (n01+n11) % 2:
                    continue
                colors = [0]*n00+[1]*n01+[2]*n10+[3]*n11
                v = pack((c >> 1) & 1 for c in colors); w = pack(c & 1 for c in colors)
                mass = math.factorial(9)
                for number in (n00, n01, n10, n11):
                    mass //= math.factorial(number)
                # Evaluate the even nine-vector on the eight root-pair signs.
                values = [pack(((x >> i) & 1) ^ (x & 1) for i in range(1, 9)) for x in (v, w)]
                root_pairs.append(dict(counts=[n00, n01, n10, n11], even_vectors=[v, w],
                                       dual_values=values, orbit_size=mass))
    assert sum(r['orbit_size'] for r in root_pairs) == 2**16
    records = []
    for core in survivors:
        for pair_index, pair in enumerate(root_pairs):
            dual = []
            for x, y in zip(core['dual_basis'], pair['dual_values']):
                rhs = [(x >> i) & 1 for i in range(13)]+[(y >> i) & 1 for i in range(8)]
                sol = affine_solve(list(zip(cb+rb, rhs)), 21)
                assert sol['consistent'] and not sol['kernel']; dual.append(sol['particular'])
            basis = nullspace(dual, 21); generators = word_generators(parent, basis)
            ms = [e.matrix(g) for g in generators]; bound = kernel_bound(e, ms)
            record = dict(orbit_index=len(records), core_orbit_index=core['orbit_index'],
                          root_pair_index=pair_index, dual_basis=dual, image_word_basis=basis,
                          generators=generators, **bound)
            if bound['kernel_upper_bound'] <= 6:
                record['status'] = 'KERNEL_BOUND'
            elif not any(x & 1 for x in dual):
                lift = binary_lift(e, generators); record['lift'] = lift
                if not lift['consistent']:
                    record['status'] = 'NO_ELEMENTARY_LIFT'; record['phase_modulus'] = 2
                else:
                    record['status'] = 'BINARY_LIFT_SURVIVOR'
            else:
                dimension = 40*len(ms); blocks = []; origins = []
                for i, s in enumerate(ms):
                    block = np.zeros((40, dimension+1), dtype=np.int16)
                    block[:, 40*i:40*(i+1)] = e.identity+s; block[:, -1] = 4*e.correction(s, s)
                    blocks.append(block); origins.extend(['square', i, k] for k in range(40))
                    for j, t in enumerate(ms[:i]):
                        block = np.zeros((40, dimension+1), dtype=np.int16)
                        block[:, 40*i:40*(i+1)] = t-e.identity
                        block[:, 40*j:40*(j+1)] = e.identity-s
                        block[:, -1] = 4*(e.correction(s, t)^e.correction(t, s))
                        blocks.append(block); origins.extend(['commutator', i, j, k] for k in range(40))
                matrix = np.concatenate(blocks) % 8; sol = eliminate(matrix)
                record.update(phase_modulus=8, consistent=sol['consistent'])
                if sol['consistent']:
                    record['status'] = 'EIGHTH_LIFT_SURVIVOR'
                else:
                    selected = sol['selected_original_rows']; cert = eliminate(matrix[selected], trace=True)
                    assert not cert['consistent']
                    record['contradiction'] = [dict(origin=origins[k], multiplier=int(w))
                                               for k, w in zip(selected, cert['combination']) if w]
                    record['status'] = 'NO_ELEMENTARY_LIFT'
            records.append(record)
            if len(records) % 10 == 0 or record['status'].endswith('SURVIVOR'):
                print('root graphs', len(records), '/', len(survivors)*len(root_pairs),
                      record['status'], 'f', len(bound['fixed_basis']), flush=True)
    from collections import Counter
    out = dict(status='COMPLETE_ROOT_GRAPH_COVER', surviving_core_orbits=[r['orbit_index'] for r in survivors],
               surviving_core_images=532, root_pair_orbits=root_pairs, root_word_basis=rb,
               records=records, all_candidates_excluded=all(r['status'] in ('KERNEL_BOUND', 'NO_ELEMENTARY_LIFT') for r in records),
               full_branch_closed=False, maximum_resident_set_bytes=peak_bytes(),
               source_sha256={n: hashlib.sha256((ROOT/n).read_bytes()).hexdigest() for n in names})
    (ROOT/'results/round12_d9_parent58_extensions.json').write_text(json.dumps(out, indent=2)+'\n')
    print('statuses', dict(Counter(r['status'] for r in records)), flush=True)


if __name__ == '__main__':
    main()
