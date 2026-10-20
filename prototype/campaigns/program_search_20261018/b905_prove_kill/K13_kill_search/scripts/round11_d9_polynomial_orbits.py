"""Ordered symmetric-pencil cover for codimension-two polynomial sign images.

This is a cover, with deliberate repetitions under GL(2,2) on the pencil.
The saved stabilizer generators permit a second orbit computation without GAP.
"""
from itertools import combinations
from pathlib import Path
import ast
import hashlib
import json
import os
import subprocess

from algebra import pack, span
from round10_d9_mixed import ROOT, peak_bytes


def actions():
    pairs = list(combinations(range(5), 2))
    maps = [[1 << ((i+1) % 5) for i in range(5)], [3, 2, 4, 8, 16]]
    result = []
    for rows in maps:
        # Dual Boolean-polynomial action: symmetric bilinear congruence.
        primal = rows[:]
        for i, j in pairs:
            value = rows[i] & rows[j]
            for k, (a, b) in enumerate(pairs, 5):
                if (((rows[i] >> a) & 1)*((rows[j] >> b) & 1)
                        ^ ((rows[i] >> b) & 1)*((rows[j] >> a) & 1)):
                    value ^= 1 << k
            primal.append(value)
        dual = [pack((row >> i) & 1 for row in primal) for i in range(15)]
        result.append(dual)
    return result


def main():
    assert Path(os.environ.get('CONDA_PREFIX', '')).name == 'instrMCPdev'
    generators = actions()
    permutations = [span(g) for g in generators]
    gap_input = ROOT/'results/round11_d9_polynomial_orbits.g'
    lines = ['SizeScreen([1000000,1000000]);;']
    for i, permutation in enumerate(permutations):
        lines.append('p%d:=PermList(%s);;' % (i, str([x+1 for x in permutation])))
    lines += ['G:=Group(p0,p1);;', 'Assert(0,Size(G)=9999360);;',
              'orbs:=OrbitsDomain(G,[1..32768]);;', 'out:=[];;',
              'for orb in orbs do', '  x:=Minimum(orb);;',
              '  H:=Stabilizer(G,x);;',
              '  oo:=OrbitsDomain(H,[1..32768]);;',
              '  Add(out,[x-1,Length(orb),Size(H),',
              '    List(GeneratorsOfGroup(H),g->List([0..14],i->(2^i+1)^g-1)),',
              '    List(oo,o->[Minimum(o)-1,Length(o)])]);', 'od;',
              'Print(out,"\\n");', 'QUIT;']
    gap_input.write_text('\n'.join(lines)+'\n')
    env = dict(os.environ)
    prefix = os.environ['CONDA_PREFIX']
    env['DYLD_LIBRARY_PATH'] = prefix+'/lib:'+prefix+'/lib/python3.11/site-packages/symengine.dylibs'
    gap = ROOT.parent/'K1/gap'
    raw = ROOT/'results/round11_d9_polynomial_orbits.gapdata'
    with raw.open('w') as output:
        subprocess.run([str(gap/'bin/gap'), '-A', '-l', str(gap/'share/gap'),
                        '-q', '-o', '256m', '-K', '3g', str(gap_input)],
                       env=env, stdout=output, check=True)
    records = ast.literal_eval(raw.read_text())
    assert len(records) == 8 and sum(r[1] for r in records) == 32768
    out = dict(status='ORDERED_SYMMETRIC_PENCIL_COVER', generators=generators,
               first_form_orbits=[dict(representative=x, orbit_size=n, stabilizer_order=h,
                    stabilizer_generators=gs, second_form_orbits=[dict(representative=y,orbit_size=m)
                        for y,m in oo]) for x,n,h,gs,oo in records],
               ordered_matrix_pair_orbits=sum(len(r[4]) for r in records),
               ordered_matrix_pairs_covered=32768**2, full_branch_closed=False,
               maximum_resident_set_bytes=peak_bytes(),
               source_sha256={str(raw.relative_to(ROOT)):hashlib.sha256(raw.read_bytes()).hexdigest()})
    (ROOT/'results/round11_d9_polynomial_orbits.json').write_text(json.dumps(out,indent=2)+'\n')
    print(out['status'],out['ordered_matrix_pair_orbits'],flush=True)


if __name__ == '__main__':
    main()
