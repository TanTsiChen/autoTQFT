"""Export independently checkable permutations and Golay matrices for GAP."""
import sys, json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'pydeps'))
from mmgroup import mat24
perms=[list(mat24.m24num_to_perm(n)) for n in [1,123456789,905]]
code=[mat24.gcode_to_vect(1<<i) for i in range(12)]
lines=['# Generated from mmgroup 1.0.8; GAP independently checks the group order.']
lines += ['mgens := ['+','.join('PermList('+str([v+1 for v in p])+')' for p in perms)+'];;']
lines += ['M := Group(mgens);;','Assert(0,Size(M)=244823040);;']
lines += ['codebasis := '+str(code)+';;']
lines += ['cocodegens := ['+','.join('PermList('+str([int(mat24.op_cocode_perm(i,p))+1 for i in range(4096)])+')' for p in perms)+'];;']
(ROOT/'results/mathieu_input.g').write_text('\n'.join(lines)+'\n')
(ROOT/'results/mathieu_generators.json').write_text(json.dumps({'permutations_zero_based':perms,'golay_basis':code},indent=2)+'\n')
