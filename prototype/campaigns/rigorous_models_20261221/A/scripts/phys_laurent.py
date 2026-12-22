"""Independent trace certificate. No imports from the rooted-walk generator.
Use a different magnetic cell, construct its Laurent determinant by Newton
identities, then use its finite recurrence to recover all further traces."""
from collections import defaultdict
from fractions import Fraction as Q
from itertools import product
from math import comb
import json
from pathlib import Path
import measure
measure.begin()
zero=(0,0)

def addmul(target, a, b, sign=1):
    for (x,y),t in a.items():
        for (u,v),s in b.items():target[x+u,y+v]+=sign*t*s
def nonzero(a):
    return {k:v for k,v in a.items() if v}
def integral_divide(a,d):
    assert all(t%d==0 for t in a.values())
    return {k:t//d for k,t in a.items() if t}

def trace_sequence(marked,order):
    # The generator is 2A. This time choose vertical signs +1 everywhere,
    # horizontal signs depending on y modulo four and x modulo two.
    w,h=(2,4) if marked else (1,1)
    cell=list(product(range(w),range(h),range(2)))
    r=len(cell)
    edges=defaultdict(list)
    for x,y in product(range(w),range(h)):
        ux=(-1)**((1-x%2)*((y+1)//2)) if marked else 1
        for dx,dy,block in [(0,0,((0,2),(0,0))),
                            (1,0,((0,2*ux),(0,0))),
                            (0,1,((1,1),(-1,-1)))]:
            a,x1=divmod(x+dx,w)
            b,y1=divmod(y+dy,h)
            for i,j in product(range(2),repeat=2):
                if not (v:=block[i][j]):continue
                p=cell.index((x,y,i))
                q=cell.index((x1,y1,j))
                edges[p].append((q,a,b,v))
                edges[q].append((p,-a,-b,-v))
    # A sparse row of the Laurent matrix is indexed by source, destination and winding.
    t=[{zero:r}]
    power={(i,i,0,0):1 for i in range(r)}
    for n in range(1,r+1):
        next_power=defaultdict(int)
        for (i,k,x,y),u in power.items():
            if u:
                for j,a,b,v in edges[k]:
                    next_power[i,j,x+a,y+b]+=u*v
        power=next_power
        tr=defaultdict(int)
        for (i,j,x,y),v in power.items():
            if i==j:tr[x,y]+=v
        t.append(nonzero(tr))
    det=[{zero:1}]
    for n in range(1,r+1):
        p=defaultdict(int)
        for k in range(1,n+1):addmul(p,det[n-k],t[k],-1)
        det.append(integral_divide(p,n))
    print('cell',w,h,'degree',r,'Laurent terms of det(I-t 2A)',sum(map(len,det)))
    for n in range(r+1,2*order+1):
        p=defaultdict(int)
        for k in range(1,r+1):addmul(p,det[k],t[n-k],-1)
        t.append(nonzero(p))
    assert all(not t[n].get(zero,0) for n in range(1,len(t),2))
    result=[Q((-1)**k*t[2*k].get(zero,0),r) for k in range(order+1)]
    assert all(v.denominator==1 for v in result)
    return result

data=json.loads(Path('results/phys_moments.json').read_text())
K=data['order']
assert K==32
moments={}
for background in ('flat','marked'):
    moments[background]=trace_sequence(background=='marked',K)
    assert moments[background]==data[background]
    print(background,'all',K+1,'integer traces match')
# Compute the upper polynomial directly in powers of 4B by rational convolution.
coeff=[Q(3)]; v=[Q(1)]
weight=Q(1,2); tail=Q(1)
for j in range(1,K+1):
    v=[a-b/36 for a,b in zip(v+[Q(0)],[Q(0)]+v)]
    coeff=[a-3*weight*b for a,b in zip(coeff+[Q(0)],v)]
    tail-=weight
    weight*=Q(2*j-1,2*j+2)
assert tail==Q(comb(2*K,K),4**K)
gap=sum(a*(b-c) for a,b,c in zip(coeff,moments['flat'],moments['marked']))-3*tail*Q(8,9)**(K+1)
assert gap==Q(data['per_site']) and gap>Q(40399,10**6)>Q(1,25)
print('exact periodic comparison',gap,'> 40399/1000000')
# Stated widths and curvature margins, including the detuned case.
for L,decay in [(84,Q(4,5)),(120,Q(5,6))]:
    assert 24*L*L*decay**L<Q(1,500)
    assert (L+1)**2*decay<L**2
assert (2+Q(101,100)**2)**3<36
assert 1-Q(99,100)**2/5<Q(5,6) and Q(301,100)**2/5-1<Q(5,6)
assert Q(99,100)**2/16>Q(3,50)
print('both size thresholds and the curvature margin pass')

