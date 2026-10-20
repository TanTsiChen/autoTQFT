"""Complete elementary lift test of rank-11 subspaces in the rank-13 core."""
from pathlib import Path
import argparse
import hashlib
import json
import os
import subprocess

import numpy as np

from algebra import nullspace
from round10_d9_eighth_phases import eliminate
from round10_d9_mixed import Engine, ROOT, peak_bytes
from round11_d9_image import binary_lift, word_generators


def main():
    assert Path(os.environ.get('CONDA_PREFIX', '')).name == 'instrMCPdev'
    parser = argparse.ArgumentParser(); parser.add_argument('--resume', action='store_true'); args = parser.parse_args()
    names = ['results/round12_d9_parent58_cover.json', 'results/round9_d9_full_images.json',
             'results/round6_bw40_d9.json']
    cover, full, _ = [json.loads((ROOT/n).read_text()) for n in names]
    parent = next(r for r in full['records'] if (r['class_index'], r['section_index']) == (58, 0))
    inp = ROOT/'results/round12_d9_parent58_plane_action.txt'
    actions = cover['dual_action_rows']
    inp.write_text(f'13 {len(actions)}\n'+'\n'.join(' '.join(map(str, x)) for x in actions)+'\n')
    binary = ROOT/'results/round12_plane_orbits'
    subprocess.run(['c++', '-O3', '-std=c++17', str(ROOT/'scripts/round12_plane_orbits.cpp'), '-o', str(binary)], check=True)
    raw = ROOT/'results/round12_d9_parent58_plane_orbits.json'
    with raw.open('w') as stream:
        subprocess.run([str(binary), str(inp)], check=True, stdout=stream)
    orbits = json.loads(raw.read_text()); assert sum(r['orbit_size'] for r in orbits) == 11180715
    print('rank-11 core plane orbits', len(orbits), flush=True)
    output = ROOT/'results/round12_d9_parent58_lifts.json'
    records = []
    if args.resume and output.exists():
        saved = json.loads(output.read_text())
        for n, digest in saved['source_sha256'].items():
            assert hashlib.sha256((ROOT/n).read_bytes()).hexdigest() == digest
        records = saved['orbits']
    e = Engine()
    def save(complete):
        out = dict(status='COMPLETE_RANK11_CORE_LIFT_TESTS' if complete else 'IN_PROGRESS',
                   complete=complete, all_images_excluded=all(not r['consistent'] for r in records),
                   orbits=records, full_branch_closed=False, maximum_resident_set_bytes=peak_bytes(),
                   source_sha256={n: hashlib.sha256((ROOT/n).read_bytes()).hexdigest()
                                  for n in names+[str(raw.relative_to(ROOT))]})
        output.write_text(json.dumps(out, indent=2)+'\n')
    for index, orbit in enumerate(orbits):
        if index < len(records):
            continue
        core_basis = nullspace(orbit['dual_basis'], 13); words = []
        for x in core_basis:
            y = 0
            for i, v in enumerate(cover['parent_image_word_basis']):
                if x >> i & 1:
                    y ^= v
            words.append(y)
        generators = word_generators(parent, words)
        record = dict(orbit_index=index, **orbit, image_word_basis=words, generators=generators)
        if not any(x & 1 for x in orbit['dual_basis']):
            lift = binary_lift(e, generators)
            record.update(phase_modulus=2, consistent=lift['consistent'], lift=lift)
        else:
            ms = [e.matrix(g) for g in generators]; dimension = 40*len(ms); blocks = []; origins = []
            for i, s in enumerate(ms):
                block = np.zeros((40, dimension+1), dtype=np.int16)
                block[:, 40*i:40*(i+1)] = e.identity+s
                block[:, -1] = 4*e.correction(s, s)
                blocks.append(block); origins.extend(['square', i, k] for k in range(40))
                for j, t in enumerate(ms[:i]):
                    block = np.zeros((40, dimension+1), dtype=np.int16)
                    block[:, 40*i:40*(i+1)] = t-e.identity
                    block[:, 40*j:40*(j+1)] = e.identity-s
                    block[:, -1] = 4*(e.correction(s, t)^e.correction(t, s))
                    blocks.append(block); origins.extend(['commutator', i, j, k] for k in range(40))
            matrix = np.concatenate(blocks) % 8; sol = eliminate(matrix)
            record.update(phase_modulus=8, consistent=sol['consistent'])
            if not sol['consistent']:
                chosen = sol['selected_original_rows']; cert = eliminate(matrix[chosen], trace=True)
                assert not cert['consistent']
                record['contradiction'] = [dict(origin=origins[k], multiplier=int(w))
                                           for k, w in zip(chosen, cert['combination']) if w]
        records.append(record)
        if len(records) % 10 == 0 or record['consistent']:
            save(False)
            print('tested', len(records), '/', len(orbits), 'consistent', sum(r['consistent'] for r in records), flush=True)
        assert peak_bytes() < 3*1024**3
    save(True)
    print('complete; consistent', sum(r['consistent'] for r in records), flush=True)


if __name__ == '__main__':
    main()
