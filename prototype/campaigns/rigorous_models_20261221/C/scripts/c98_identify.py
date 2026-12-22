"""Find the based ring isomorphism with the old cyclic-orbifold modular data."""
import budget,json
from pathlib import Path
from collections import defaultdict,Counter
from itertools import product
out=Path('results/r7')
a=json.loads((out/'c98_modules.json').read_bytes())
b=json.loads(Path('results/r6/c83_modular.json').read_bytes())
lab=b['labels']
idx=range(35)
N=defaultdict(dict);ref=defaultdict(dict)
for i,j,k,n in a['N']:N[i,j][k]=n
for i,j,k,n in b['N']:ref[i,j][k]=n
allowed={i:[s for s,t,d in zip(lab,b['twist_z144'],b['dims_squared']) if
        (s==lab[0])==(i==0) and a['dim2'][i]==d and a['twist'][i]==t] for i in idx}
def solve(m):
    for i,j in product(m,repeat=2):
        if len(ref[m[i],m[j]])!=len(N[i,j]):return
        for k,n in N[i,j].items():
            if k in m and ref[m[i],m[j]].get(m[k],0)!=n:return
    if len(m)==35:yield [m[i] for i in idx];return
    i=min(set(idx)-m.keys(),key=lambda k:(len(allowed[k]),k))
    for v in allowed[i]:
        if v not in m.values():yield from solve({**m,i:v})
phi=next(solve({}))
assert len(set(phi))==35 and all(ref[phi[i],phi[j]]=={phi[k]:n for k,n in N[i,j].items()} for i,j in product(idx,repeat=2))
print('isomorphism preserving N, unit, twist and hence normalized S',phi)
for v in ('OIIs','OIpp','OIss','OIIp','Opps'):print(v,ref[v,v])
assert ref['OIIs','OIIs']=={'D0I0':1,'D0I1':1,'D0I2':1,'OIIp':1,'OIss':2}
# Condensation of electric C3. Centralizing objects at zero triality.
s=lambda i:a['twist'][i]
loc={i for i in idx if all((s(i)+s(1)-s(k))%144==0 for k in N[1,i])}
assert len(loc)==17 and loc==set(range(17))
assert all(N[1,i]=={i:1} for i in range(11,17))
assert sum(a['dim2'][i] for i in loc)==192
print('charge centralizer and C3-fixed objects', sorted(loc),sorted(i for i in loc if N[1,i]=={i:1}))
print('dimension-4 cubed spins',sorted({s(i)*3%144 for i in idx if a['dim2'][i]==16}))
sub=[(len(t['objects']),len(t['center'])) for t in b['subcats']]
assert [r for r,c in sorted(sub) if c==1]==[1,35]
print('transported closure and center ranks',sorted(sub))
(out/'c98_to_c83.json').write_text(json.dumps(phi)+'\n')
