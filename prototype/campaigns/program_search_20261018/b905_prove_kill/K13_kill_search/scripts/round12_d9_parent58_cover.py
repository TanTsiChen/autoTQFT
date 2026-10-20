"""Ordered dual-plane cover of the intrinsic rank-13 subimage in (58,0).

Excluding its rank-11 subspaces would exclude every rank-19 subimage
of the rank-21 parent, by intersection with its eight-dimensional root part.
"""
from pathlib import Path
import ast
import hashlib
import json
import os
import subprocess

from algebra import affine_solve, nullspace, pack, parity, rank, span
from round10_d9_mixed import Engine, ROOT, peak_bytes
from round11_d9_normalizer import Normalizer


def main():
    assert Path(os.environ.get('CONDA_PREFIX', '')).name == 'instrMCPdev'
    names = ['results/round9_d9_full_images.json', 'results/round11_d9_class58.json',
             'results/round8_d9_frame.json', 'results/round6_bw40_d9.json']
    full, old, frame, _ = [json.loads((ROOT/n).read_text()) for n in names]
    parent = next(r for r in full['records'] if (r['class_index'], r['section_index']) == (58, 0))
    normalizer = Normalizer(Engine(), parent)
    roots = frame['D9_root_axes']
    patterns = [pack((g['sign_mask'] >> j) & 1 for j in roots) for g in normalizer.original]
    basis = nullspace([pack(((m >> i) & 1) ^ (m & 1) for m in patterns) for i in range(1, 9)], 21)
    assert len(basis) == 13 and basis[0] == 1
    def coordinates(x):
        sol = affine_solve([(pack((w >> j) & 1 for w in basis), (x >> j) & 1) for j in range(21)], 13)
        assert sol['consistent'] and not sol['kernel']
        return sol['particular']
    actions = []; indices = []
    for index, g in enumerate(old['normalizers']):
        action = []
        for word in basis:
            x = 0
            for i, v in enumerate(g['image_action']):
                if word >> i & 1:
                    x ^= v
            action.append(coordinates(x))
        if action == [1 << i for i in range(13)] or action in actions:
            continue
        actions.append(action); indices.append(index)
    script = ROOT/'results/round12_d9_parent58_cover.g'
    lines = ['SizeScreen([1000000,1000000]);;']
    for i, action in enumerate(actions):
        permutation = [pack(parity(x & row) for row in action)+1 for x in range(8192)]
        lines.append(f'p{i}:=PermList({permutation});;')
    lines += ['G:=Group('+','.join(f'p{i}' for i in range(len(actions)))+');;',
              'epi:=EpimorphismFromFreeGroup(G);;', 'orbs:=OrbitsDomain(G,[1..8192]);;', 'out:=[];;',
              'for orb in orbs do', 'x:=Minimum(orb);;', 'H:=Stabilizer(G,x);;',
              'oo:=OrbitsDomain(H,[1..8192]);;',
              'Add(out,[x-1,Length(orb),Size(H),',
              'List(GeneratorsOfGroup(H),g->[List([0..12],i->(2^i+1)^g-1),',
              'LetterRepAssocWord(PreImagesRepresentative(epi,g))]),',
              'List(oo,o->[Minimum(o)-1,Length(o)])]);',
              'od;', 'Print(out,"\\n");', 'QUIT;']
    script.write_text('\n'.join(lines)+'\n')
    env = dict(os.environ); prefix = os.environ['CONDA_PREFIX']
    env['DYLD_LIBRARY_PATH'] = prefix+'/lib:'+prefix+'/lib/python3.11/site-packages/symengine.dylibs'
    gap = ROOT.parent/'K1/gap'; raw = ROOT/'results/round12_d9_parent58_cover.gapdata'
    with raw.open('w') as stream:
        subprocess.run([str(gap/'bin/gap'), '-A', '-l', str(gap/'share/gap'), '-q',
                        '-o', '256m', '-K', '3g', str(script)], stdout=stream, env=env, check=True)
    records = ast.literal_eval(raw.read_text())
    assert sum(r[1] for r in records) == 8192
    first = [dict(representative=x, orbit_size=n, stabilizer_order=h,
                  stabilizer_generators=[dict(columns=cols, word=word) for cols, word in gs],
                  second_orbits=[dict(representative=y, orbit_size=m) for y, m in oo])
             for x, n, h, gs, oo in records]
    count = sum(1 for r in first for s in r['second_orbits']
                if rank([r['representative'], s['representative']]) == 2)
    out = dict(status='COMPLETE_ORDERED_DUAL_PLANE_COVER', parent_image_word_basis=basis,
               normalizer_indices=indices, dual_action_rows=actions, first_orbits=first,
               independent_ordered_pair_representatives=count,
               rank11_subspaces_covered=((8192-1)*(8192-2))//6,
               full_branch_closed=False, maximum_resident_set_bytes=peak_bytes(),
               source_sha256={n: hashlib.sha256((ROOT/n).read_bytes()).hexdigest()
                              for n in names+[str(raw.relative_to(ROOT))]})
    (ROOT/'results/round12_d9_parent58_cover.json').write_text(json.dumps(out, indent=2)+'\n')
    print('first orbits', len(first), 'ordered independent pairs', count, flush=True)


if __name__ == '__main__':
    main()
