"""Every codimension-two candidate in parent (1,0), with exact kernel bounds."""
from collections import Counter, deque
from itertools import combinations
from pathlib import Path
import hashlib
import json
import os
import subprocess

from algebra import echelon, nullspace, pack, parity, rank, span
from round10_d9_mixed import Engine, ROOT, peak_bytes
from round11_d9_image import binary_lift, word_generators
from round12_d9_module import difference_tensors, filtration, tensor_spectrum
from round12_d9_sign_screen import kernel_bound


def canonical(rows):
    rows = echelon(rows)
    for i in range(len(rows)):
        for j in range(i):
            if rows[i] >> (rows[j].bit_length()-1) & 1:
                rows[i] ^= rows[j]
    return tuple(rows)


def main():
    assert Path(os.environ.get('CONDA_PREFIX', '')).name == 'instrMCPdev'
    names = ['results/round9_d9_full_images.json', 'results/round11_d9_rank20.json',
             'results/round6_bw40_d9.json']
    full, old, _ = [json.loads((ROOT/n).read_text()) for n in names]
    parent = next(r for r in full['records'] if (r['class_index'], r['section_index']) == (1, 0))
    e = Engine()
    matrices = [-e.identity]+[e.matrix(g) for g in parent['nonnegation_generators']]
    aa, layers = filtration(e, matrices)
    spectra = {}
    higher = []
    exceptional_supports = set()
    for degree in range(2, len(layers)-1):
        top, tensors = difference_tensors(aa, layers, degree)
        spectra[degree] = tensor_spectrum(tensors)
        higher.append(dict(degree=degree, complement=top, tensors=tensors))
        if degree == 3:
            assert min(spectra[degree]) > 2
        else:
            for word in range(1, 1 << len(top)):
                value = [0]*len(tensors[0])
                for i, tensor in enumerate(tensors):
                    if word >> i & 1:
                        value = [x ^ y for x, y in zip(value, tensor)]
                support = canonical(value)
                assert len(support) >= 2
                if len(support) == 2:
                    exceptional_supports.add(support)
    top, tensors = difference_tensors(aa, layers, 1)
    inp = ROOT/'results/round12_d9_rank19_tensor_input.txt'
    inp.write_text(f'{len(top)} {len(tensors[0])} 21\n'+
                   '\n'.join(' '.join(map(str, t)) for t in tensors)+'\n')
    binary = ROOT/'results/round12_lowrank_tensors'
    subprocess.run(['c++', '-O3', '-std=c++17', str(ROOT/'scripts/round12_lowrank_tensors.cpp'), '-o', str(binary)], check=True)
    raw = ROOT/'results/round12_d9_rank19_tensor_supports.json'
    with raw.open('w') as stream:
        subprocess.run([str(binary), str(inp)], stdout=stream, check=True)
    scan = json.loads(raw.read_text())
    assert sum(scan['histogram']) == (1 << len(top))-1
    rank_one = {a: count for a, b, count in scan['supports'] if b == 0}
    candidates = set(exceptional_supports)
    tensor_dimensions = Counter()
    for a, b, count in scan['supports']:
        if not b:
            continue
        total = count+sum(rank_one.get(x, 0) for x in (a, b, a ^ b))
        assert (total+1) & total == 0
        tensor_dimensions[(total+1).bit_length()-1] += 1
        if total >= 3:
            candidates.add((a, b))
    # A two-space supported entirely by rank-one tensors might never occur
    # among rank-two supports. Enumerate all pairs of the 382 rank-one supports.
    for a, b in combinations(rank_one, 2):
        if sum(rank_one.get(x, 0) for x in (a, b, a ^ b)) >= 3:
            candidates.add(canonical([a, b]))
    print('First tensor histogram', scan['histogram'], flush=True)
    print('Higher spectra', spectra, 'candidate dual planes', len(candidates), flush=True)
    normalizers = old['normalizers']
    actions = [g['image_action'] for g in normalizers]
    def act(w, action):
        return canonical([pack(parity(x & row) for row in action) for x in w])
    visited = set()
    orbits = []
    for start in sorted(candidates):
        if start in visited:
            continue
        queue = deque([start]); visited.add(start)
        size = 0
        while queue:
            w = queue.popleft(); size += 1
            for action in actions:
                nxt = act(w, action)
                assert nxt in candidates
                if nxt not in visited:
                    visited.add(nxt); queue.append(nxt)
        basis = nullspace(start, 21)
        generators = word_generators(parent, basis)
        ms = [e.matrix(g) for g in generators]
        bound = kernel_bound(e, ms)
        record = dict(orbit_index=len(orbits), dual_basis=start, orbit_size=size,
                      image_word_basis=basis, **bound)
        if bound['kernel_upper_bound'] <= 6:
            record['status'] = 'KERNEL_BOUND'
        else:
            assert len(bound['fixed_basis']) == 7, (start, len(bound['fixed_basis']))
            assert not any(x & 1 for x in start)
            lift = binary_lift(e, generators)
            record['lift'] = lift
            if not lift['consistent']:
                record['status'] = 'NO_ELEMENTARY_LIFT'
            else:
                from algebra import affine_solve
                prep = e.prepare(lift)
                sol = affine_solve(prep['equations'], len(prep['quotient']), certificate=True)
                record.update(effective_phase_basis=[str(x) for x in prep['quotient']],
                              discarded_phase_basis=[str(x) for x in prep['discarded']],
                              projected_polar_obstructions=prep['polar_nonzero'],
                              mixed_consistent=sol['consistent'])
                if not sol['consistent']:
                    record['mixed_contradiction'] = [dict(origin=prep['origins'][i],
                       coefficient=str(prep['equations'][i][0]), rhs=prep['equations'][i][1])
                       for i in sol['contradiction_rows']]
                    record['status'] = 'MIXED_CONTRADICTION'
                elif prep['polar_nonzero']:
                    record['status'] = 'MIXED_POLAR'
                else:
                    record['status'] = 'REQUIRES_CUBIC_ANOMALY'
                    record['mixed_solution'] = sol
        orbits.append(record)
        print('orbit', len(orbits), 'mass', size, 'f', len(bound['fixed_basis']),
              'k<=', bound['kernel_upper_bound'], record['status'], flush=True)
    assert visited == candidates
    output = dict(status='COMPLETE_PARENT1_CODIMENSION_TWO_KERNEL_COVER',
                  class_index=1, section_index=0, image_rank=19, required_kernel_rank=7,
                  augmentation_filtration=layers, first_complement=top, first_tensors=tensors,
                  higher_tensors=higher, higher_tensor_spectra=spectra,
                  exceptional_second_supports=sorted(exceptional_supports),
                  candidate_dual_planes=sorted(candidates), orbits=orbits,
                  all_candidates_excluded=all(r['status'] != 'REQUIRES_CUBIC_ANOMALY' for r in orbits),
                  full_branch_closed=False, maximum_resident_set_bytes=peak_bytes(),
                  source_sha256={n: hashlib.sha256((ROOT/n).read_bytes()).hexdigest()
                                 for n in names+[str(raw.relative_to(ROOT)), str(inp.relative_to(ROOT))]})
    (ROOT/'results/round12_d9_rank19.json').write_text(json.dumps(output, indent=2)+'\n')
    print('Orbit status counts', dict(Counter(r['status'] for r in orbits)), flush=True)


if __name__ == '__main__':
    main()
