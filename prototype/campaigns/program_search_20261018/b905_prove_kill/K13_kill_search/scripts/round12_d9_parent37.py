"""Hereditary rank-19 kernel reduction for every hyperplane of parent (37,0)."""
from collections import Counter, deque
from itertools import product
from pathlib import Path
import hashlib
import json
import os

import numpy as np

from algebra import affine_solve, bits, echelon, nullspace, pack, parity, rank, span
from round10_d9_mixed import Engine, ROOT, peak_bytes
from round11_d9_image import binary_lift, multiply, word_generators
from round11_d9_normalizer import Normalizer, inverse
from round12_d9_sign_screen import kernel_bound


def main():
    assert Path(os.environ.get('CONDA_PREFIX', '')).name == 'instrMCPdev'
    names = ['results/round9_d9_full_images.json', 'results/round11_d9_class58.json',
             'results/round11_d9_rank20.json', 'results/round6_bw40_d9.json',
             'results/round8_d9_frame.json']
    full, class58, class1, _, frame = [json.loads((ROOT/n).read_text()) for n in names]
    parent = next(r for r in full['records'] if (r['class_index'], r['section_index']) == (37, 0))
    e = Engine(); normalizer = Normalizer(e, parent)
    matrices = [-e.identity]+[e.matrix(g) for g in parent['nonnegation_generators']]
    fixed = nullspace([pack(s[:, j]) ^ (1 << j) for s in matrices for j in range(40)], 40)
    assert len(fixed) == 6
    spaces = []; candidates = set()
    for u in span(fixed)[1:]:
        perp = np.array([bits(x, 40) for x in nullspace([u], 40)], dtype=np.int64)
        domain = nullspace([pack(row) for s in matrices for row in perp @ (s-e.identity).T], 40)
        j = (u & -u).bit_length()-1
        dual = echelon([pack(parity(pack((s-e.identity)[:, j]) & v) for s in matrices) for v in domain])
        assert len(dual) == len(domain)-6
        spaces.append(dict(fixed_vector=u, domain=domain, dual_basis=dual))
        candidates.update(span(dual)[1:])
    assert len(candidates) == 318
    active = [s['dual_basis'] for s in spaces if s['dual_basis']]
    assert sorted(map(len, active)) == [6, 8] and rank(sum(active, [])) == 14
    normalizers = []; used = set()
    for saved in class58['normalizers']+class1['normalizers']:
        g = saved['isometry']; key = (g['sign_mask'], tuple(g['permutation']))
        if key in used:
            continue
        used.add(key)
        try:
            action = [normalizer.coordinates(multiply(multiply(inverse(g), s), g))
                      for s in normalizer.original]
        except (KeyError, AssertionError):
            continue
        assert rank(action) == 20
        normalizers.append(dict(isometry=g, image_action=action))
    # Stabilizer of the two-dimensional common image in F_2^5. Only actual
    # signed integral normalizers are retained; completeness is unnecessary.
    labels = frame['coordinate_labels_F2_5']; places = {labels[i]: i for i in range(32)}
    common = echelon([labels[g['permutation'][i]] ^ labels[i]
                      for _, g in normalizer.permgens for i in range(32)])
    assert len(common) == 2
    adapted = list(common)
    for i in range(5):
        if rank(adapted+[1 << i]) > len(adapted):
            adapted.append(1 << i)
    values = span(adapted); coordinates = {x: i for i, x in enumerate(values)}
    gl2 = [span(rows) for rows in product(range(1, 4), repeat=2) if rank(rows) == 2]
    gl3 = [span(rows) for rows in product(range(1, 8), repeat=3) if rank(rows) == 3]
    changes = [[a[y & 3] | (b[y >> 2] << 2) for y in range(32)] for a in gl2 for b in gl3]
    changes += [[y ^ (((y >> j) & 1) << i) for y in range(32)] for i in range(2) for j in range(2, 5)]
    for change in changes:
        mapping = [values[change[coordinates[x]]] for x in range(32)]
        p = [places[mapping[labels[i]]] if i < 32 else i for i in range(40)]
        ip = [p.index(i) for i in range(40)]
        if not all(tuple(p[g['permutation'][ip[i]]] for i in range(40)) in normalizer.sections
                   for _, g in normalizer.permgens):
            continue
        try:
            saved = normalizer.lift(p)
        except AssertionError:
            continue
        g = saved['isometry']; key = (g['sign_mask'], tuple(g['permutation']))
        if key not in used:
            used.add(key); normalizers.append(saved)
    visited = set(); orbits = []
    for phi in sorted(candidates):
        if phi in visited:
            continue
        queue = deque([phi]); visited.add(phi); size = 0
        while queue:
            x = queue.popleft(); size += 1
            for g in normalizers:
                y = pack(parity(x & row) for row in g['image_action'])
                assert y in candidates
                if y not in visited:
                    visited.add(y); queue.append(y)
        basis = nullspace([phi], 20); generators = word_generators(parent, basis)
        ms = [e.matrix(g) for g in generators]
        bound = kernel_bound(e, ms)
        record = dict(orbit_index=len(orbits), representative=phi, orbit_size=size,
                      image_word_basis=basis, **bound)
        assert len(bound['fixed_basis']) == 7
        if bound['kernel_upper_bound'] <= 6:
            record['status'] = 'KERNEL_BOUND'
        else:
            assert phi & 1 == 0
            lift = binary_lift(e, generators); record['lift'] = lift
            if not lift['consistent']:
                record['status'] = 'NO_ELEMENTARY_LIFT'
            else:
                prep = e.prepare(lift)
                mixed = affine_solve(prep['equations'], len(prep['quotient']), certificate=True)
                record.update(effective_phase_basis=[str(x) for x in prep['quotient']],
                              discarded_phase_basis=[str(x) for x in prep['discarded']],
                              projected_polar_obstructions=prep['polar_nonzero'],
                              mixed_consistent=mixed['consistent'])
                if prep['polar_nonzero']:
                    record['status'] = 'MIXED_POLAR'
                elif not mixed['consistent']:
                    record['status'] = 'MIXED_CONTRADICTION'
                    record['mixed_contradiction'] = [dict(origin=prep['origins'][i],
                       coefficient=str(prep['equations'][i][0]), rhs=prep['equations'][i][1])
                       for i in mixed['contradiction_rows']]
                else:
                    record['status'] = 'REQUIRES_CUBIC_ANOMALY'; record['mixed_solution'] = mixed
        orbits.append(record)
        print('orbit', len(orbits), 'mass', size, record['status'], flush=True)
    assert visited == candidates
    output = dict(status='COMPLETE_PARENT37_HYPERPLANE_KERNEL_COVER', class_index=37, section_index=0,
                  fixed_torus_basis=fixed, tensor_spaces=spaces, normalizers=normalizers,
                  candidate_hyperplanes=sorted(candidates), orbits=orbits,
                  all_candidates_excluded=all(r['status'] != 'REQUIRES_CUBIC_ANOMALY' for r in orbits),
                  full_branch_closed=False, maximum_resident_set_bytes=peak_bytes(),
                  source_sha256={n: hashlib.sha256((ROOT/n).read_bytes()).hexdigest() for n in names})
    (ROOT/'results/round12_d9_parent37.json').write_text(json.dumps(output, indent=2)+'\n')
    print('normalizers', len(normalizers), 'statuses', dict(Counter(r['status'] for r in orbits)), flush=True)


if __name__ == '__main__':
    main()
