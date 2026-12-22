"""Conjugate every F,R entry at the original embedding and verify the new spec."""
import budget
import json,runpy
from pathlib import Path
root=Path('results/r4')
d=json.loads((root/'c57_nfr.json').read_bytes())
assert d['coefficient_field']['coeffs']==[1]+[0]*31+[1]
def conjugate(v):
    if 'rat' in v:return v
    # z^(-k) = -z^(32-k) for 0 < k < 32.
    c=v['coordinates']
    b=[c[0]]+[[0,1]]*(32-len(c))+[[-p,q] for p,q in reversed(c[1:])]
    while len(b)>1 and b[-1][0]==0:b.pop()
    return {'coordinates':b}
for part in ('F','R'):
    original=d[part]
    d[part]={key:conjugate(x) for key,x in original.items()}
    assert d[part]!=original
    assert all(conjugate(d[part][k])==v for k,v in original.items())
d['cat']='C57 negative chirality'
(root/'c57_mirror_nfr.json').write_text(json.dumps(d,separators=(',',':'))+'\n')
runpy.run_path('scripts/c57_verify.py',init_globals={'conjugate_input':True})
