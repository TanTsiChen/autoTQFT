"""Complete fixed-quotient bound for the Baby Monster, using K4's covering.

The Sylow reduction and the uniform dodecad argument are in K13_REPORT.tex.
Both quadratic algorithms are replayed on every compatible image/point pair.
"""
from pathlib import Path
from collections import Counter
from itertools import combinations, product
import hashlib
import json
import os
import re
import subprocess
import sympy as sp

ROOT = Path(__file__).resolve().parents[1]


def action(v, matrix):
    out = 0
    for i, row in enumerate(matrix):
        if (v >> i) & 1:
            out ^= row
    return out


def main():
    assert Path(os.environ.get('CONDA_PREFIX', '')).name == 'instrMCPdev'
    folder = ROOT/'results/round4_baby'
    folder.mkdir(parents=True, exist_ok=True)
    k4 = ROOT.parent/'K4/results'
    model = json.loads((k4/'leech_model.json').read_text())
    mathieu = json.loads((k4/'mathieu.json').read_text())
    ambient = [0]*24
    ambient[5] = ambient[13] = 4
    coordinates = sp.Matrix([ambient])*sp.Matrix(model['lattice_basis']).inv()
    assert all(x.q == 1 for x in coordinates)
    gram = sp.Matrix(model['gram'])
    assert (coordinates*gram*coordinates.T)[0] == 4
    point = sum((int(x) % 2) << i for i, x in enumerate(coordinates))
    generators = [model['signs'][1 << i] for i in range(11)]
    generators += [model['permutations'][i] for i in mathieu['s_generators']]
    orbit = {point}
    queue = [point]
    for x in queue:
        for g in generators:
            y = action(x, g)
            if y not in orbit:
                orbit.add(y)
                queue.append(y)
    assert sorted(orbit) == [1318, 1319, 1336, 1337, 2304, 2305, 2334, 2335]
    signs = json.loads((k4/'signs_verified.json').read_text())
    hspace = {0}
    for v in signs['H_basis']:
        hspace |= {x ^ v for x in hspace}
    assert len(hspace) == 4096 and orbit <= hspace and signs['central_line'] not in orbit
    # Trace of the corresponding noncentral Q involution on moonshine weight 2.
    # Enumerate the three standard types of Leech norm-four vectors.
    golay = set(model['sign_words'])
    golay |= {x ^ ((1 << 24)-1) for x in golay}
    assert len(golay) == 4096
    shell = Counter()
    for i, j in combinations(range(24), 2):
        for a, b in product((-4, 4), repeat=2):
            shell[(a*int(i in (5, 13))+b*int(j in (5, 13)))//2] += 1
    for word in golay:
        if word.bit_count() != 8:
            continue
        support = [i for i in range(24) if (word >> i) & 1]
        for signs_word in range(256):
            if signs_word.bit_count() % 2:
                continue
            pairing = sum((1-2*((signs_word >> j) & 1)) for j, i in enumerate(support) if i in (5, 13))
            shell[pairing] += 1
    for special in range(24):
        for word in golay:
            pairing = sum((-3 if i == special else 1)*(1-2*((word >> i) & 1)) for i in (5, 13))//2
            shell[pairing] += 1
    assert sum(shell.values()) == 196560
    trace = 300+sum((-1 if pairing % 2 else 1)*count for pairing, count in shell.items())//2
    assert trace == 4372
    atlas = ROOT/'results/sources/orbifold/atlas_baby_round4.html'
    html = atlas.read_text(encoding='latin-1')
    assert re.search(r'Order = .*2<SUP>41</SUP>', html)
    source = (ROOT/'scripts/probe_baby_bound.cpp').read_text()
    scans = []
    for name in ('symplectic', 'direct_values'):
        include = ROOT/'results/round4_conway'/name/'evaluate.cpp'
        code = source.replace('../results/round4_conway/symplectic/evaluate.cpp', str(include))
        path = folder/f'{name}.cpp'
        path.write_text(code)
        exe = folder/name
        subprocess.run(['c++', '-O3', '-std=c++17', str(path), '-o', str(exe)], check=True, cwd=ROOT)
        subprocess.run([str(exe)], check=True, cwd=ROOT)
        scan = json.loads((ROOT/'results/baby_probe.json').read_text())
        assert scan['K4_parameters'] == 2040404
        assert scan['compatible_point_parameters'] == 2403912
        assert scan['pure_octad_spaces'] == 183679 and scan['pure_compatible_points'] == 303080
        assert scan['maximum'] == scan['pure_maximum'] == 14
        (folder/f'{name}.json').write_text(json.dumps(scan, indent=2)+'\n')
        scans.append(scan)
    assert scans[0] == scans[1]
    monster_path = ROOT.parent/'K1/results/monster_rank15.json'
    monster = json.loads(monster_path.read_text())
    assert monster['rank'] == 15 and monster['character_counts']['4371'] > 0
    out = {'status': 'PASS', 'maximal_elementary_rank': 14,
           'norm_four_vector_scaled_by_sqrt8': ambient, 'mod_two_point': point,
           'sylow_orbit': sorted(orbit), 'Co1_sylow_order_log2': 21,
           'point_stabilizer_order_log2': 18, 'Baby_order_log2_2part': 41,
           'normal_extraspecial_order_log2': 23,
           'Leech_shell_pairing_counts': dict(sorted(shell.items())),
           'Moonshine_weight_two_trace_of_lift': trace,
           'mixed_compatible_parameters': 2403912, 'pure_octad_compatible_parameters': 303080,
           'mixed_upper_bound': 14, 'pure_octad_upper_bound': 14,
           'dodecad_upper_bound': 14,
           'lower_bound': 'Quotient of the certified Monster rank-15 group by one of its 2A elements',
           'algorithms': ['Symplectic elimination', 'Complete restricted quadratic-value enumeration'],
           'dependencies': ['K4 complete Conway covering and sign-plane theorem',
                            'Monster 2A centralizer is 2.B; the lift is identified by its computed weight-two trace 4372',
                            'Action on the extraspecial quotient is v-perp/<v>',
                            'ATLAS Baby Monster order has 2-part 2^41'],
           'source_sha256': {str(p): hashlib.sha256(p.read_bytes()).hexdigest()
                             for p in [atlas, monster_path, ROOT/'scripts/probe_baby_bound.cpp',
                                       k4/'leech_model.json', k4/'mathieu.json', k4/'signs_verified.json']}}
    (ROOT/'results/baby_rank14.json').write_text(json.dumps(out, indent=2)+'\n')
    print(json.dumps({k: v for k, v in out.items() if k != 'source_sha256'}, indent=2))


if __name__ == '__main__':
    main()
