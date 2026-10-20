"""Independent module, kernel, orbit coverage, and phase-certificate audit."""
from collections import Counter, deque
from itertools import combinations
from pathlib import Path
import hashlib
import json
import os
import resource
import subprocess
import sys

import numpy as np
import sympy as sp

from verify_round9_d9 import kernel, lowbasis, pack, rank, same_space, words

ROOT = Path(__file__).resolve().parents[1]


def act(x, rows):
    value = 0
    for i, row in enumerate(rows):
        if x >> i & 1:
            value ^= row
    return value


def canonical(rows):
    rows = lowbasis(rows)
    if not rows:
        return ()
    if len(rows) == 1:
        return (rows[0],)
    assert len(rows) == 2
    nonzero = sorted([rows[0], rows[1], rows[0] ^ rows[1]])
    return tuple(nonzero[:2])


def main():
    assert Path(os.environ.get('CONDA_PREFIX', '')).name == 'instrMCPdev'
    names = ['results/round12_d9_rank19.json', 'results/round11_d9_rank20.json',
             'results/round9_d9_full_images.json', 'results/round6_bw40_d9.json']
    data, old, full, source = [json.loads((ROOT/n).read_text()) for n in names]
    for saved in (data, old):
        for n, digest in saved['source_sha256'].items():
            assert hashlib.sha256((ROOT/n).read_bytes()).hexdigest() == digest
    parent = next(r for r in full['records'] if (r['class_index'], r['section_index']) == (1, 0))
    basis = sp.Matrix(source['neighbour_basis']); frame = sp.Matrix(source['frame_basis'])
    a = basis*frame.inv(); z = np.array((4*a).tolist(), dtype=np.int64)
    qi = np.array(a.inv().tolist(), dtype=np.int64)
    gram = np.array((basis*basis.T/8).tolist(), dtype=np.int64)
    identity = np.eye(40, dtype=np.int64)
    def model(g):
        numerator = z.copy()
        for j in range(40):
            if g['sign_mask'] >> j & 1:
                numerator[:, j] *= -1
        numerator = numerator @ qi[g['permutation']]
        assert not np.any(numerator % 4)
        s = numerator//4
        assert np.array_equal(s @ gram @ s.T, gram)
        return s
    matrices = [-identity]+[model(g) for g in parent['nonnegation_generators']]
    delta = [[pack(row) for row in s-identity] for s in matrices]
    layers = [[]]
    while len(layers[-1]) < 40:
        annihilator = kernel(layers[-1], 40)
        equations = [pack((row & v).bit_count() % 2 for row in d)
                     for d in delta for v in annihilator]
        layers.append(kernel(equations, 40))
    assert list(map(len, layers)) == [0, 5, 28, 39, 40]
    for actual, saved in zip(layers, data['augmentation_filtration']):
        same_space(actual, saved)
    fixed = data['augmentation_filtration'][1]
    fixed_coordinates = {act(w, fixed): w for w in range(1 << len(fixed))}
    all_tensors = [dict(degree=1, complement=data['first_complement'], tensors=data['first_tensors'])]+data['higher_tensors']
    minimal = set()
    for record in all_tensors:
        degree = record['degree']; top = record['complement']
        same_space(layers[degree]+top, layers[degree+1])
        assert len(top)+len(layers[degree]) == len(layers[degree+1])
        contractions = list(combinations(range(21), degree-1))
        tensors = []
        for v in top:
            columns = []
            for rest in contractions:
                values = []
                for i in range(21):
                    x = act(v, delta[i])
                    for j in rest:
                        x = act(x, delta[j])
                    values.append(fixed_coordinates[x])
                columns += [pack((x >> k) & 1 for x in values) for k in range(5)]
            tensors.append(columns)
        assert tensors == record['tensors']
        if degree >= 2:
            histogram = Counter()
            for w in range(1, 1 << len(top)):
                tensor = [0]*len(tensors[0])
                for i, t in enumerate(tensors):
                    if w >> i & 1:
                        tensor = [x ^ y for x, y in zip(tensor, t)]
                n = rank(tensor); histogram[n] += 1
                if degree == 2 and n == 2:
                    minimal.add(canonical(tensor))
            assert dict(histogram) == {int(k): v for k, v in data['higher_tensor_spectra'][str(degree)].items()}
            assert min(histogram) >= (2 if degree == 2 else 3)
    assert minimal == {tuple(w) for w in data['exceptional_second_supports']}
    check_input = ROOT/'results/round12_d9_rank19_replay_input.txt'
    tensors = all_tensors[0]['tensors']
    check_input.write_text(f'{len(tensors)} 5 21\n'+'\n'.join(' '.join(map(str, t)) for t in tensors)+'\n')
    binary = ROOT/'results/check_round12_tensors'
    subprocess.run(['c++', '-O3', '-std=c++17', str(ROOT/'scripts/check_round12_tensors.cpp'), '-o', str(binary)], check=True)
    result = subprocess.run([str(binary), str(check_input)], check=True, capture_output=True, text=True)
    replay = json.loads(result.stdout)
    scan = json.loads((ROOT/'results/round12_d9_rank19_tensor_supports.json').read_text())
    assert replay == scan
    assert sum(scan['histogram']) == (1 << 23)-1
    rank_one = {a: count for a, b, count in scan['supports'] if b == 0}
    candidates = set(minimal)
    for a, b, count in scan['supports']:
        if b and count+sum(rank_one.get(x, 0) for x in (a, b, a ^ b)) >= 3:
            candidates.add((a, b))
    for a, b in combinations(rank_one, 2):
        if sum(rank_one.get(x, 0) for x in (a, b, a ^ b)) >= 3:
            candidates.add(canonical([a, b]))
    assert candidates == {tuple(w) for w in data['candidate_dual_planes']}
    assert len(candidates) == 45847
    def matrix_word(word):
        s = identity.copy()
        for i, t in enumerate(matrices):
            if word >> i & 1:
                s = s @ t
        return s
    actions = []
    for saved in old['normalizers']:
        s = model(saved['isometry']); inv = np.array(sp.Matrix(s).inv().tolist(), dtype=np.int64)
        assert np.array_equal(inv @ s, identity)
        action = saved['image_action']; assert rank(action) == 21
        for t, word in zip(matrices, action):
            assert np.array_equal(inv @ t @ s, matrix_word(word))
        actions.append(action)
    seen = set(); bounds = Counter(); phase_names = []
    for record in data['orbits']:
        start = tuple(record['dual_basis']); assert start in candidates and start not in seen
        queue = deque([start]); seen.add(start); mass = 0
        while queue:
            w = queue.popleft(); mass += 1
            for action in actions:
                nxt = canonical([pack((x & row).bit_count() % 2 for row in action) for x in w])
                assert nxt in candidates
                if nxt not in seen:
                    seen.add(nxt); queue.append(nxt)
        assert mass == record['orbit_size']
        b = record['image_word_basis']; same_space(b, kernel(start, 21)); assert len(b) == 19
        ss = [matrix_word(w) for w in b]
        f = kernel([pack(s[:, j]) ^ (1 << j) for s in ss for j in range(40)], 40)
        same_space(f, record['fixed_basis']); assert len(f) == 7
        v = np.array([[(x >> i) & 1 for i in range(40)] for x in f], dtype=np.int64)
        g = v @ gram @ v.T
        polar_rank = rank([pack(row) for row in g]); rad = kernel([pack(row) for row in g], len(f))
        # Count all toral quadratic values independently of symplectic/Arf elimination.
        zeros = 0
        for word in range(1 << len(f)):
            x = np.array([(word >> i) & 1 for i in range(len(f))], dtype=np.int64)
            zeros += int((int(x @ g @ x)//2) % 2 == 0)
        rdim = len(f)-polar_rank; planes = polar_rank//2
        if zeros == (1 << len(f))-0:
            upper = len(f)
        elif zeros == (1 << (len(f)-1)):
            upper = planes+rdim-1
        else:
            upper = planes+rdim-int(zeros < (1 << (len(f)-1)))
        witness = record['witness']
        if witness['kind'] != 'toral':
            s = ss[witness['generator_index']]
            numerator = v @ (identity+s) @ gram @ v.T
            assert not np.any(numerator % 2)
            p = numerator//2; assert not np.any(np.diag(p) % 2)
            pr = rank([pack(row) for row in p])
            rr = np.array([[(x >> i) & 1 for i in range(len(f))] for x in rad], dtype=np.int64).reshape(-1, len(f))
            rpr = rank([pack(row) for row in rr @ p @ rr.T])
            assert (pr, rpr) == (witness['polar_rank'], witness['radical_polar_rank'])
            upper = min(upper, len(f)-pr//2 if witness['kind'] == 'mixed' else len(f)-(polar_rank+rpr)//2)
        assert upper == record['kernel_upper_bound']
        if record['status'] == 'KERNEL_BOUND':
            assert upper <= 6; bounds[upper] += mass
        else:
            assert record['status'] == 'REQUIRES_CUBIC_ANOMALY'
            lift = record['lift']; ls = [-identity]+[model(g) for g in lift['nonnegation_generators']]
            assert all(np.array_equal(s, t) for s, t in zip(ss, ls))
            n = f"results/round12_d9_rank19_verification_{record['orbit_index']}.json"
            if (ROOT/n).exists():
                check = json.loads((ROOT/n).read_text()); assert check['status'].startswith('PASS')
                for filename, digest in check['source_sha256'].items():
                    assert hashlib.sha256((ROOT/filename).read_bytes()).hexdigest() == digest
                phase_names.append(n)
    assert seen == candidates
    complete = len(phase_names) == 40
    peak = max(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss, resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss)
    if sys.platform != 'darwin':
        peak *= 1024
    assert peak < 3*1024**3
    out = dict(status='PASS_ALL_PARENT1_RANK19_IMAGES_EXCLUDED' if complete else 'PASS_PARENT1_RANK19_KERNEL_REDUCTION_ONLY',
               parent1_rank19_excluded=complete, codimension_two_images_covered=((2**21-1)*(2**21-2))//6,
               first_tensors_verified=2**23-1, candidate_images=45847, candidate_orbits=66,
               kernel_bound_orbits=26, kernel_bound_image_counts=dict(bounds),
               phase_orbits_verified=len(phase_names), full_branch_closed=False,
               maximum_resident_set_bytes=peak,
               source_sha256={n: hashlib.sha256((ROOT/n).read_bytes()).hexdigest() for n in names+phase_names})
    (ROOT/'results/round12_d9_rank19_verification.json').write_text(json.dumps(out, indent=2)+'\n')
    print(out['status'], 'phase orbits', len(phase_names), flush=True)


if __name__ == '__main__':
    main()
