"""Cyclic central-kernel bounds for every D9 frame sign, with orbit masses.

These are hereditary necessary conditions, not full-action certificates.
"""
from collections import Counter, deque
from itertools import combinations
from pathlib import Path
import hashlib
import json
import math
import os

import numpy as np

from algebra import bits, echelon, nullspace, pack, quadratic_index, rank, span
from round10_d9_mixed import Engine, ROOT, peak_bytes


def polynomial_model(frame):
    labels = frame['coordinate_labels_F2_5']
    basis = [(1 << 40)-1]
    basis += [pack((x >> i) & 1 for x in labels) for i in range(5)]
    basis += [pack(((x >> i) & 1)*((x >> j) & 1) for x in labels)
              for i, j in combinations(range(5), 2)]
    values = span(basis)
    reverse = {x: i for i, x in enumerate(values)}
    places = {labels[i]: i for i in range(32)}
    permutations = []
    for mapping in [lambda x: ((x << 1) & 31) | (x >> 4),
                    lambda x: x ^ (((x >> 1) & 1) << 0)]:
        permutations.append([places[mapping(labels[i])] if i < 32 else i
                             for i in range(40)])
    actions = [[reverse[pack((s >> p[i]) & 1 for i in range(40))]
                for s in basis] for p in permutations]
    return basis, values, permutations, actions


def kernel_bound(engine, matrices):
    fixed = nullspace([pack(s[:, j]) ^ (1 << j)
                       for s in matrices for j in range(40)], 40)
    v = np.array([bits(x, 40) for x in fixed], dtype=np.int64).reshape(-1, 40)
    gram = v @ engine.gram @ v.T
    qi = quadratic_index(gram)
    bound = min(20, qi['witt_index'])
    rad = nullspace([pack(row) for row in gram], len(fixed))
    rr = np.array([bits(x, len(fixed)) for x in rad], dtype=np.int64).reshape(-1, len(fixed))
    witness = {'kind': 'toral', 'index': qi}
    for i, s in enumerate(matrices):
        numerator = v @ (engine.identity+s)
        assert not np.any(numerator % 2)
        w = numerator//2
        polar = w @ engine.gram @ w.T
        assert not np.any(np.diag(polar) % 2)
        pr = rank([pack(row) for row in polar])
        rpr = rank([pack(row) for row in rr @ polar @ rr.T])
        for kind, candidate in [('mixed', len(fixed)-pr//2),
                                ('radical_mixed', len(fixed)-(qi['polar_rank']+rpr)//2)]:
            if candidate < bound:
                bound = candidate
                witness = dict(kind=kind, generator_index=i, polar_rank=pr,
                               radical_polar_rank=rpr, toral_index=qi)
    return dict(fixed_basis=fixed, kernel_upper_bound=bound, witness=witness)


def main():
    assert Path(os.environ.get('CONDA_PREFIX', '')).name == 'instrMCPdev'
    names = ['results/round8_d9_frame.json', 'results/round6_bw40_d9.json']
    frame = json.loads((ROOT/names[0]).read_text())
    basis, values, permutations, actions = polynomial_model(frame)
    tables = [span(a) for a in actions]
    seen = bytearray(1 << 16)
    orbits = []
    for x in range(1 << 16):
        if seen[x]:
            continue
        seen[x] = 1
        queue = deque([x])
        size = 0
        while queue:
            y = queue.popleft()
            size += 1
            for table in tables:
                z = table[y]
                if not seen[z]:
                    seen[z] = 1
                    queue.append(z)
        orbits.append(dict(representative=x, size=size))
    e = Engine()
    roots = frame['D9_root_axes']
    records = []
    histogram = Counter()
    for orbit in orbits:
        x = orbit['representative']
        constant = x & 1
        for weight in range(constant, 10, 2):
            mask = values[x]
            for i in roots:
                mask &= ~(1 << i)
            mask |= sum(1 << i for i in roots[:weight])
            s = e.matrix(dict(sign_mask=mask, permutation=list(range(40))))
            bound = kernel_bound(e, [s])
            mass = orbit['size']*math.comb(9, weight)
            rec = dict(polynomial=x, polynomial_orbit_size=orbit['size'],
                       root_weight=weight, sign_mask=mask, orbit_size=mass, **bound)
            histogram[bound['kernel_upper_bound']] += mass
            records.append(rec)
    assert sum(histogram.values()) == 1 << 24
    output = dict(status='CYCLIC_NECESSARY_BOUNDS_ONLY', full_branch_closed=False,
                  polynomial_basis=basis, coordinate_permutations=permutations,
                  polynomial_actions=actions, polynomial_orbits=orbits,
                  sign_orbits=records, counts_by_kernel_bound=dict(sorted(histogram.items())),
                  maximum_resident_set_bytes=peak_bytes(),
                  source_sha256={n: hashlib.sha256((ROOT/n).read_bytes()).hexdigest() for n in names})
    (ROOT/'results/round12_d9_sign_screen.json').write_text(json.dumps(output, indent=2)+'\n')
    print('Polynomial orbits:', len(orbits), 'sign orbits:', len(records))
    print('Cyclic bounds:', dict(sorted(histogram.items())))
    for k in range(5, 20):
        print('kernel', k, 'permitted signs', sum(n for b, n in histogram.items() if b >= k))


if __name__ == '__main__':
    main()
