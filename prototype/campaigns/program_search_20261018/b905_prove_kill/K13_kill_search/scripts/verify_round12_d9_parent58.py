"""Independent ordered-pair cover, root-graph cover, and lift contradictions.

The plane producer is not called. GAP stabilizer words are replayed in
actual signed normalizers, and ordered pairs cover every dual plane.
"""
from collections import Counter, deque
from itertools import permutations
from pathlib import Path
import hashlib
import json
import math
import os
import resource
import sys

import numpy as np
import sympy as sp

from verify_round9_d9 import kernel, pack, rank, same_space, words

ROOT = Path(__file__).resolve().parents[1]


def table(columns):
    values = [0]
    for x in columns:
        values += [v ^ x for v in values]
    return values


def main():
    assert Path(os.environ.get('CONDA_PREFIX', '')).name == 'instrMCPdev'
    names = ['results/round12_d9_parent58_cover.json', 'results/round12_d9_parent58_lifts.json',
             'results/round12_d9_parent58_extensions.json', 'results/round12_d9_conjugacy.json',
             'results/round11_d9_class58.json', 'results/round9_d9_full_images.json',
             'results/round6_bw40_d9.json', 'results/round8_d9_frame.json']
    cover, lifts, extensions, conjugacy, old, full, source, frame = [json.loads((ROOT/n).read_text()) for n in names]
    for data in (cover, lifts, extensions, conjugacy, old):
        for n, digest in data['source_sha256'].items():
            assert hashlib.sha256((ROOT/n).read_bytes()).hexdigest() == digest
    assert lifts['complete']
    parent = next(r for r in full['records'] if (r['class_index'], r['section_index']) == (58, 0))
    b = sp.Matrix(source['neighbour_basis']); a = b*sp.Matrix(source['frame_basis']).inv()
    z = np.array((4*a).tolist(), dtype=np.int64); qi = np.array(a.inv().tolist(), dtype=np.int64)
    gram = np.array((b*b.T/8).tolist(), dtype=np.int64); identity = np.eye(40, dtype=np.int64)
    cocycle = np.tril(gram, -1)+np.diag(np.diag(gram)//2)
    matrix_cache = {}
    def model(g):
        key = (g['sign_mask'], tuple(g['permutation']))
        if key in matrix_cache:
            return matrix_cache[key]
        numerator = z.copy()
        for j in range(40):
            if g['sign_mask'] >> j & 1:
                numerator[:, j] *= -1
        numerator = numerator @ qi[g['permutation']]
        assert not np.any(numerator % 4)
        s = numerator//4
        assert np.array_equal(s @ gram @ s.T, gram)
        matrix_cache[key] = s
        return s
    def correction(s, rows):
        d = (cocycle-s @ cocycle @ s.T) % 2
        out = np.zeros(len(rows), dtype=np.int64)
        for i in range(40):
            for j in range(i+1, 40):
                if d[i, j]:
                    out ^= (rows[:, i] & rows[:, j]) & 1
        return out
    original = [dict(sign_mask=(1 << 40)-1, permutation=list(range(40)))]+parent['nonnegation_generators']
    ss = [-identity]+[model(g) for g in parent['nonnegation_generators']]
    def word_matrix(word, matrices=ss):
        s = identity.copy()
        for i, t in enumerate(matrices):
            if word >> i & 1:
                s = s @ t
        return s
    cb = cover['parent_image_word_basis']; rb = extensions['root_word_basis']
    assert len(cb) == rank(cb) == 13 and rank(cb+rb) == 21
    roots = frame['D9_root_axes']
    for word in cb:
        signs = 0; p = list(range(40))
        for i, g in enumerate(original):
            if word >> i & 1:
                signs ^= pack((g['sign_mask'] >> p[j]) & 1 for j in range(40))
                p = [g['permutation'][j] for j in p]
        assert len({(signs >> i) & 1 for i in roots}) == 1
    for word, j in zip(rb, roots[1:]):
        target = model(dict(sign_mask=(1 << roots[0]) | (1 << j), permutation=list(range(40))))
        assert np.array_equal(word_matrix(word), target)
    def linear(word, rows):
        value = 0
        for i, row in enumerate(rows):
            if word >> i & 1:
                value ^= row
        return value
    all_actions = []
    for saved in old['normalizers']:
        g = model(saved['isometry']); inv = np.array(sp.Matrix(g).inv().tolist(), dtype=np.int64)
        action = saved['image_action']
        for s, word in zip(ss, action):
            assert np.array_equal(inv @ s @ g, word_matrix(word))
        all_actions.append(action)
    generators = []
    for index, rows in zip(cover['normalizer_indices'], cover['dual_action_rows']):
        action = all_actions[index]
        for x, y in zip(cb, rows):
            assert linear(x, action) == linear(y, cb)
        assert all(linear(x, action) == x for x in rb)
        columns = [pack((row >> j) & 1 for row in rows) for j in range(13)]
        generators.append(table(columns))
    inverses = []
    for g in generators:
        inv = [0]*8192
        for x, y in enumerate(g):
            inv[y] = x
        assert len(set(g)) == 8192
        inverses.append(inv)
    first_index = [-1]*8192; back = [None]*8192; second_indices = []
    keys = []; masses = {}; representatives = {}
    for i, first in enumerate(cover['first_orbits']):
        x = first['representative']; assert first_index[x] == -1
        queue = deque([x]); first_index[x] = i; mass = 0
        while queue:
            v = queue.popleft(); mass += 1
            for gi, g in enumerate(generators):
                y = g[v]
                if first_index[y] == -1:
                    first_index[y] = i; back[y] = (v, gi); queue.append(y)
                else:
                    assert first_index[y] == i
        assert mass == first['orbit_size']
        stabilizer = []
        for saved in first['stabilizer_generators']:
            columns = []
            for j in range(13):
                v = 1 << j
                for letter in saved['word']:
                    v = (generators if letter > 0 else inverses)[abs(letter)-1][v]
                columns.append(v)
            assert columns == saved['columns']
            g = table(columns); assert g[x] == x; stabilizer.append(g)
        index = [-1]*8192
        for j, second in enumerate(first['second_orbits']):
            y = second['representative']; assert index[y] == -1
            queue = deque([y]); index[y] = j; mass2 = 0
            while queue:
                v = queue.popleft(); mass2 += 1
                for g in stabilizer:
                    w = g[v]
                    if index[w] == -1:
                        index[w] = j; queue.append(w)
                    else:
                        assert index[w] == j
            assert mass2 == second['orbit_size']
            if x and y and x != y:
                key = (i, j); keys.append(key); masses[key] = mass*mass2; representatives[key] = (x, y)
        assert min(index) >= 0; second_indices.append(index)
    assert min(first_index) >= 0 and len(keys) == 2744
    def normalize(x, y):
        i = first_index[x]
        while back[x] is not None:
            oldx, gi = back[x]; x = inverses[gi][x]; y = inverses[gi][y]; assert x == oldx
        return i, second_indices[i][y]
    parents = {key: key for key in keys}
    def find(x):
        while parents[x] != x:
            parents[x] = parents[parents[x]]; x = parents[x]
        return x
    for key in keys:
        x, y = representatives[key]
        for u, v in permutations((x, y, x ^ y), 2):
            other = normalize(u, v); ra, rb0 = find(key), find(other)
            if ra != rb0:
                parents[ra] = rb0
    components = Counter()
    for key in keys:
        components[find(key)] += masses[key]
    assert len(components) == 560 and sum(components.values()) == (8192-1)*(8192-2)
    seen = set(); contradiction_rows = Counter(); remaining = []
    def check_contradiction(record):
        modulus = record['phase_modulus']; ms = [model(g) for g in record['generators']]
        if modulus == 2:
            assert np.array_equal(ms[0], -identity); ms = ms[1:]
            cert = record['lift']['contradiction']
        else:
            cert = record['contradiction']
        corrections = {}
        def cv(i, j):
            if (i, j) not in corrections:
                corrections[i, j] = correction(ms[i], ms[j])
            return corrections[i, j]
        total = np.zeros(40*len(ms), dtype=np.int64); rhs = 0
        for saved in cert:
            origin = saved['origin']; i = origin[1]; k = origin[-1]; s = ms[i]
            row = np.zeros(len(total), dtype=np.int64)
            if origin[0] == 'square':
                row[40*i:40*(i+1)] = (identity+s)[k]
                value = int(cv(i, i)[k])
            else:
                j = origin[2]; t = ms[j]
                row[40*i:40*(i+1)] = (t-identity)[k]
                row[40*j:40*(j+1)] = (identity-s)[k]
                value = int(cv(i, j)[k] ^ cv(j, i)[k])
            if modulus == 2:
                assert pack(row) == int(saved['coefficient']) and value == saved['rhs']
                coefficient = 1
            else:
                coefficient = saved['multiplier']; assert 0 < coefficient < 8; value *= 4
            total = (total+coefficient*row) % modulus; rhs = (rhs+coefficient*value) % modulus
            contradiction_rows[modulus] += 1
        assert not np.any(total) and rhs == modulus//2
    for rec in lifts['orbits']:
        key = find(normalize(*rec['dual_basis'])); assert key not in seen; seen.add(key)
        assert components[key] == 6*rec['orbit_size']
        core = kernel(rec['dual_basis'], 13); expected = [linear(x, cb) for x in core]
        same_space(expected, rec['image_word_basis']); assert len(expected) == 11
        for word, g in zip(rec['image_word_basis'], rec['generators']):
            assert np.array_equal(word_matrix(word), model(g))
        if rec['consistent']:
            remaining.append(rec)
        else:
            check_contradiction(rec)
    assert seen == set(components) and [r['orbit_index'] for r in remaining] == [246, 333, 524]
    print('All 560 core representatives and ordered-pair coverage verified', flush=True)
    assert sum(r['orbit_size'] for r in remaining) == 532 < 2**12-1
    # Independent root-pair inventory, using all 256^2 pairs of even nine-vectors.
    even = [x for x in range(512) if x.bit_count() % 2 == 0]; histogram = Counter()
    for v in even:
        for w in even:
            colors = [2*((v >> i) & 1)+((w >> i) & 1) for i in range(9)]
            histogram[tuple(colors.count(j) for j in range(4))] += 1
    pair_records = extensions['root_pair_orbits']; assert len(pair_records) == len(histogram) == 55
    for pair in pair_records:
        counts = tuple(pair['counts']); assert histogram.pop(counts) == pair['orbit_size']
        v, w = pair['even_vectors']; assert v in even and w in even
        colors = [2*((v >> i) & 1)+((w >> i) & 1) for i in range(9)]
        assert tuple(colors.count(j) for j in range(4)) == counts
        values = [pack(((x >> i) & 1) ^ (x & 1) for i in range(1, 9)) for x in (v, w)]
        assert values == pair['dual_values']
    assert not histogram
    # The saved nine-cycle and transposition act trivially on the core and
    # generate all root permutations, so color multiplicities are actual orbits.
    for index in (4, 5):
        action = all_actions[index]; assert all(linear(x, action) == x for x in cb)
        p = old['normalizers'][index]['isometry']['permutation']
        assert sorted(p[j] for j in roots) == sorted(roots)
    remaining_graphs = []
    core_by_index = {r['orbit_index']: r for r in remaining}; graph_keys = set()
    for rec in extensions['records']:
        key = (rec['core_orbit_index'], rec['root_pair_index']); assert key not in graph_keys; graph_keys.add(key)
        core = core_by_index[key[0]]; pair = pair_records[key[1]]
        for phi, x, y in zip(rec['dual_basis'], core['dual_basis'], pair['dual_values']):
            assert pack((phi & row).bit_count() % 2 for row in cb) == x
            assert pack((phi & row).bit_count() % 2 for row in rb) == y
        same_space(rec['image_word_basis'], kernel(rec['dual_basis'], 21)); assert len(rec['image_word_basis']) == 19
        for word, g in zip(rec['image_word_basis'], rec['generators']):
            assert np.array_equal(word_matrix(word), model(g))
        if rec['status'] == 'NO_ELEMENTARY_LIFT':
            check_contradiction(rec)
        else:
            assert rec['status'].endswith('LIFT_SURVIVOR'); remaining_graphs.append(rec['orbit_index'])
    assert len(graph_keys) == 165 and remaining_graphs == [54, 109, 164]
    print('All 165 root graphs and lift exclusions verified', flush=True)
    destinations = []
    for rec in conjugacy['records']:
        original_graph = extensions['records'][rec['extension_index']]
        target = next(r for r in full['records'] if (r['class_index'], r['section_index']) ==
                      (rec['containing_class'], rec['containing_section']))
        tm = [-identity]+[model(g) for g in target['nonnegation_generators']]
        g = model(rec['conjugator']); inv = np.array(sp.Matrix(g).inv().tolist(), dtype=np.int64)
        assert rank(rec['image_generator_words']) == 19
        for source_generator, word in zip(original_graph['generators'], rec['image_generator_words']):
            assert np.array_equal(inv @ model(source_generator) @ g, word_matrix(word, tm))
        destinations.append([rec['extension_index'], rec['containing_class'], rec['containing_image_rank']])
    assert destinations == [[54, 40, 19], [109, 37, 20], [164, 54, 20]]
    # Independently reconstruct the two other parent inclusions.
    lookup = {word_matrix(0).tobytes(): 0}
    for i in range(21):
        lookup[word_matrix(1 << i).tobytes()] = 1 << i
        for j in range(i):
            lookup[word_matrix((1 << i) | (1 << j)).tobytes()] = (1 << i) | (1 << j)
    inclusions = {}
    for ci in (54, 55):
        r = next(r for r in full['records'] if (r['class_index'], r['section_index']) == (ci, 0))
        values = [1]+[lookup[model(g).tobytes()] for g in r['nonnegation_generators']]
        assert rank(values) == 20; inclusions[str(ci)] = values
    phase_name = 'results/round12_d9_general_phase_verification.json'
    phase_complete = (ROOT/phase_name).exists()
    if phase_complete:
        checked = json.loads((ROOT/phase_name).read_text()); assert checked['status'].startswith('PASS')
        for n, digest in checked['source_sha256'].items():
            assert hashlib.sha256((ROOT/n).read_bytes()).hexdigest() == digest
        names.append(phase_name)
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    if sys.platform != 'darwin': peak *= 1024
    out = dict(status='PASS_PARENT58_COVER_AND_LIFT_REDUCTION', core_rank11_subspaces_covered=11180715,
               ordered_pair_representatives=2744, plane_representatives=560, core_lift_exclusions=557,
               remaining_core_images=532, root_graph_representatives=165, root_graph_lift_exclusions=162,
               verified_conjugate_destinations=destinations, parent_inclusions=inclusions,
               contradiction_rows={str(k): v for k, v in contradiction_rows.items()},
               last_general_phase_excluded=phase_complete, full_branch_closed=False,
               maximum_resident_set_bytes=peak,
               source_sha256={n: hashlib.sha256((ROOT/n).read_bytes()).hexdigest() for n in names})
    (ROOT/'results/round12_d9_parent58_verification.json').write_text(json.dumps(out, indent=2)+'\n')
    print(out['status'], 'last general phase excluded', phase_complete, flush=True)


if __name__ == '__main__':
    main()
