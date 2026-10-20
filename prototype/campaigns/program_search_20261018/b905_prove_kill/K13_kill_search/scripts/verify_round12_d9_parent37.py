"""Independent fixed-residue, normalizer, and phase audit for parent (37,0)."""
from collections import Counter, deque
from pathlib import Path
import hashlib
import json
import os
import resource
import sys

import numpy as np
import sympy as sp

from verify_round9_d9 import kernel, pack, rank, same_space, words

ROOT = Path(__file__).resolve().parents[1]


def main():
    assert Path(os.environ.get('CONDA_PREFIX', '')).name == 'instrMCPdev'
    names = ['results/round12_d9_parent37.json', 'results/round9_d9_full_images.json',
             'results/round6_bw40_d9.json']
    data, full, source = [json.loads((ROOT/n).read_text()) for n in names]
    for n, digest in data['source_sha256'].items():
        assert hashlib.sha256((ROOT/n).read_bytes()).hexdigest() == digest
    parent = next(r for r in full['records'] if (r['class_index'], r['section_index']) == (37, 0))
    b = sp.Matrix(source['neighbour_basis']); a = b*sp.Matrix(source['frame_basis']).inv()
    z = np.array((4*a).tolist(), dtype=np.int64); qi = np.array(a.inv().tolist(), dtype=np.int64)
    gram = np.array((b*b.T/8).tolist(), dtype=np.int64); identity = np.eye(40, dtype=np.int64)
    def model(g):
        numerator = z.copy()
        for j in range(40):
            if g['sign_mask'] >> j & 1:
                numerator[:, j] *= -1
        numerator = numerator @ qi[g['permutation']]
        assert not np.any(numerator % 4)
        s = numerator//4; assert np.array_equal(s @ gram @ s.T, gram)
        return s
    ss = [-identity]+[model(g) for g in parent['nonnegation_generators']]
    fixed = kernel([pack(s[:, j]) ^ (1 << j) for s in ss for j in range(40)], 40)
    same_space(fixed, data['fixed_torus_basis']); assert len(fixed) == 6
    candidates = set(); values = set(); active = []
    for rec in data['tensor_spaces']:
        u = rec['fixed_vector']; assert u and u in words(fixed) and u not in values; values.add(u)
        # Solve delta(v)=phi*u simultaneously in 40+20 unknowns.
        equations = []
        for i, s in enumerate(ss):
            for j in range(40):
                row = pack((s-identity)[:, j])
                if u >> j & 1:
                    row ^= 1 << (40+i)
                equations.append(row)
        solution = kernel(equations, 60)
        domain = [x & ((1 << 40)-1) for x in solution]
        dual = [x >> 40 for x in solution]
        same_space(domain, rec['domain']); same_space(dual, rec['dual_basis'])
        assert rank(domain) == 6+rank(dual)
        candidates.update(set(words(rec['dual_basis']))-{0})
        if rank(dual):
            active.append(rec['dual_basis'])
    assert len(values) == 63 and sorted(map(len, active)) == [6, 8]
    assert rank(sum(active, [])) == 14
    assert candidates == set(data['candidate_hyperplanes']) and len(candidates) == 318
    def matrix_word(word):
        s = identity.copy()
        for i, t in enumerate(ss):
            if word >> i & 1:
                s = s @ t
        return s
    actions = []
    for rec in data['normalizers']:
        g = model(rec['isometry']); rational_inverse = sp.Matrix(g).inv()
        assert all(x.q == 1 for x in rational_inverse)
        inv = np.array(rational_inverse.tolist(), dtype=np.int64)
        action = rec['image_action']; assert rank(action) == 20
        for s, word in zip(ss, action):
            assert np.array_equal(inv @ s @ g, matrix_word(word))
        actions.append(action)
    seen = set(); counts = Counter(); phase_names = []
    for rec in data['orbits']:
        phi = rec['representative']; assert phi in candidates and phi not in seen
        queue = deque([phi]); seen.add(phi); mass = 0
        while queue:
            x = queue.popleft(); mass += 1
            for action in actions:
                y = pack((x & row).bit_count() % 2 for row in action)
                assert y in candidates
                if y not in seen:
                    seen.add(y); queue.append(y)
        assert mass == rec['orbit_size']
        basis = rec['image_word_basis']; same_space(basis, kernel([phi], 20)); assert len(basis) == 19
        ms = [matrix_word(x) for x in basis]
        f = kernel([pack(s[:, j]) ^ (1 << j) for s in ms for j in range(40)], 40)
        same_space(f, rec['fixed_basis']); assert len(f) == 7
        v = np.array([[(x >> i) & 1 for i in range(40)] for x in f], dtype=np.int64)
        g = v @ gram @ v.T
        if rec['status'] == 'KERNEL_BOUND':
            # Both producer exclusions are witnessed by a nonzero quadratic
            # form on the required seven-dimensional whole kernel.
            assert np.any(g % 2) or np.any(np.diag(g) % 4)
            counts['toral'] += mass
        else:
            assert rec['status'] == 'REQUIRES_CUBIC_ANOMALY'
            lift = rec['lift']; lm = [-identity]+[model(g) for g in lift['nonnegation_generators']]
            assert all(np.array_equal(s, t) for s, t in zip(ms, lm))
            n = f"results/round12_d9_parent37_verification_{rec['orbit_index']}.json"
            if (ROOT/n).exists():
                check = json.loads((ROOT/n).read_text()); assert check['status'].startswith('PASS')
                for filename, digest in check['source_sha256'].items():
                    assert hashlib.sha256((ROOT/filename).read_bytes()).hexdigest() == digest
                phase_names.append(n); counts['phase'] += mass
    assert seen == candidates and len(data['orbits']) == 12
    complete = len(phase_names) == 10
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    if sys.platform != 'darwin':
        peak *= 1024
    out = dict(status='PASS_ALL_PARENT37_RANK19_IMAGES_EXCLUDED' if complete else 'PASS_PARENT37_KERNEL_REDUCTION_ONLY',
               parent37_rank19_excluded=complete, hyperplanes_covered=2**20-1,
               candidate_images=318, candidate_orbits=12, excluded_by_toral_form=counts['toral'],
               phase_orbits_verified=len(phase_names), excluded_by_phase=counts['phase'],
               maximum_resident_set_bytes=peak, full_branch_closed=False,
               source_sha256={n: hashlib.sha256((ROOT/n).read_bytes()).hexdigest() for n in names+phase_names})
    (ROOT/'results/round12_d9_parent37_verification.json').write_text(json.dumps(out, indent=2)+'\n')
    print(out['status'], flush=True)


if __name__ == '__main__':
    main()
