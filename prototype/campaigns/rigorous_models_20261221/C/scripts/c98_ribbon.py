"""Second reader restricted to N and R. Rebuild all twists and the normalized S."""
import budget,json
from pathlib import Path
from itertools import product
from collections import defaultdict
from flint import fmpq_poly as P, fmpq
folder=Path('results/r7')
data=json.loads((folder/'c98_modules.json').read_bytes())
phi=json.loads((folder/'c98_to_c83.json').read_bytes())
orb=json.loads(Path('results/r6/c83_modular.json').read_bytes())
x=P([0,1]);f=x**48-x**24+1
def root(h):return x**(h%144)%f
def parse(lit):return sum((x**e*fmpq(p,q) for e,p,q in lit),P(0))
field=list(map(parse,data['field']))
r={(a,b,c,i,j):field[v] for a,b,c,i,j,v in data['R']}
N=defaultdict(dict)
for a,b,c,n in data['N']:N[a,b][c]=n
I=range(35)
assert len(N)==35**2 and all(N[0,a]==N[a,0]=={a:1} for a in I)
sq=root(18)+root(-18)
d=[(P(n) if n*n==v else n*sq) for v in data['dim2'] for n in range(1,7) if n*n==v or 2*n*n==v]
assert len(d)==35 and sum(u*u%f for u in d)==576
theta=[]
for a in I:
    trace=sum(d[c]*r[a,a,c,i,i] for c,n in N[a,a].items() for i in range(n))%f
    assert trace==(root(data['twist'][a])*d[a])%f
    theta.append(trace*d[a]%f/data['dim2'][a])
assert sum(theta[i]*data['dim2'][i] for i in I)==24*root(27)
def ref(i,j):
    row=orb['S_z144'][orb['labels'].index(phi[i])][orb['labels'].index(phi[j])]
    return P([fmpq(a,b) for a,b in row])
for a,b in product(I,repeat=2):
    aa,=[c for c in I if N[a,c].get(0)]
    assert N[a,b]==N[b,a] and sum(d[c]*n for c,n in N[a,b].items())==d[a]*d[b]%f
    tr=P(0)
    for c,n in N[a,b].items():
        for i,k in product(range(n),repeat=2):
            v=sum(r[a,b,c,i,j]*r[b,a,c,j,k] for j in range(n))%f
            assert v*theta[a]*theta[b]%f==theta[c]*int(i==k)
            if i==k:tr+=v*d[c]
    assert tr%f==24*ref(aa,b)
print('All N/R balancing blocks and quantum traces. All 1225 normalized S entries and Gauss sum 24 zeta^27 match.')
print('V=3, outputs',N[3,3],'V-output braid',[[str(r[3,3,3,i,j]) for j in range(2)] for i in range(2)])
