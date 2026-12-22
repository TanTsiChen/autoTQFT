"""Reader for the integer supersolutions. No imports from the constructor.
An annular matching is a set of oriented arcs, lifted to Z for reconnection.
Cap columns are bounded by exact rational inequalities, without a spin matrix."""
import budget, json
from pathlib import Path
from itertools import combinations
from math import comb
from functools import lru_cache
import numpy as np
folder=Path('results/r10')
C=json.loads((folder/'c138_gap.json').read_text())
D=C['den']; u=6180340; v=u-1
assert D==10**7 and v*(v+D)<D*D<u*(u+D)
def gen(n):
    for up in combinations(range(n),n//2):
        p=[0]*n; stack=[]
        for i in range(n):
            if i in up:stack.append(i)
            elif not stack:break
            else:
                j=stack.pop();p[j]=i;p[i]=j
        else:
            assert not stack
            yield tuple(p)
def impose(p,i):
    j=(i+1)%len(p);a=p[i];b=p[j]
    if a==j:return p,D
    t=list(p)
    t[i],t[j]=j,i
    t[a],t[b]=b,a
    return tuple(t),u
opens=json.loads((folder/'c138_open.json').read_text())
# generate in Catalan recursion order by sorting the nested index words
@lru_cache(None)
def order(p):
    if not p:return ()
    k=p[0]
    return (k,order(tuple(x-1 for x in p[1:k])),order(tuple(x-k-1 for x in p[k+1:])))
assert len(opens)==18
for r,(z,values) in enumerate(opens):
    n=r+1+(r+1)%2
    m=sorted(gen(n),key=order); assert len(m)==len(values) and min(values)>0
    h=dict(zip(m,values))
    for p in m:
        assert sum(w*h[y] for y,w in (impose(p,i) for i in range(r)))<=z*h[p]
    loss=(18*D-C['disk_lower'])*(r+1)-18*(r*D-z)
    assert (4 if r==0 else 2)*loss<=18*D
print('open lengths',len(opens),'sum of word counts',sum(len(x[1]) for x in opens))
n=18; d=list(gen(n))
h={tuple(p):k for p,k in C['disk']}
assert set(h)==set(d) and len(d)==4862 and min(h.values())>0
a,b=C['disk_lower'],C['disk_upper']
ind={p:i for i,p in enumerate(d)}
diagonal=[]; others=[]
for p in d:
    heights=[]; t=0
    for i in range(n):
        y,w=impose(p,i)
        if y==p:t+=1
        else:heights.append(ind[y])
    row=sum(h[d[z]] for z in heights)
    assert a*h[p]<=D*t*h[p]+v*row and D*t*h[p]+u*row<=b*h[p]
    diagonal.append(t)
    others.append(heights+[len(d)]*t)
print('disk rational enclosure',a,b,'/',D)
# Enumerate each annular picture by a radial cut through its marked region.
def rot(p,k):return tuple((p[(i-k)%n]+k)%n for i in range(n))
marked={}
for p in d:
    word=''.join('1' if i<j else '0' for i,j in enumerate(p))
    for k in range(n):
        s=word[k:]+word[:k]
        t=rot(p,-k)
        if s in marked:assert marked[s]==t
        else:marked[s]=t
assert len(marked)==comb(n,n//2)
@lru_cache(None)
def canon(s):return min(s[i:]+s[:i] for i in range(n))
H=C['annulus']
assert set(H)==set(map(canon,marked)) and min(H.values())>0
for s,y in H.items():
    p=marked[s]
    def shift(i):
        k=(p[i]-i)%n
        return k if s[i]=='1' else k-n
    z=0
    for i in range(n):
        j=(i+1)%n
        l=list(s);l[i],l[j]='1','0'
        if p[i]==j:
            w=D if shift(i)==1 else D-v
        else:
            w=u
            delta=1-shift(i)+shift(j)
            assert 0<abs(delta)<n
            l[p[i]],l[p[j]]='10' if delta>0 else '01'
        end=''.join(l)
        assert marked[end]==impose(p,i)[0]
        z+=w*H[canon(end)]
    assert z<=C['annulus_upper']*y
print('annular upper',C['annulus_upper'],'/',D,'checked rotations',len(H),'states',len(marked))
# Read rank-one lower bound by sparse, separately accumulated diagonal and
# reconnecting terms. Test batches of 4 reversed target columns at once.
W=C['base']; r=C['rounds']; common=C['common'];seen=set()
assert (W,r)==(20000000000,160) and 2*n*W*D<2**63
diag=np.array(diagonal,dtype=np.int64)[:,None]*D
idx=np.array(others,dtype=np.int64)
hh=np.array([h[p] for p in d],dtype=np.int64)
assert W*int(hh.max())<2**80
mass=0
for offset in range(0,len(common),4):
    batch=common[offset:offset+4]; z=np.zeros((len(d)+1,len(batch)),dtype=np.int64)
    for j,(p,k,weight) in enumerate(batch):
        z[ind[tuple(p)],j]=W
    for _ in range(r):
        assert 0<=int(z.min())<=int(z.max())<=W
        z[:-1]=(diag*z[:-1]+v*z[idx].sum(axis=1,dtype=np.int64))//b
    for j,(p,k,weight) in enumerate(batch):
        assert 0<=k<=D and D*max(W,int(hh.max()))<2**63
        assert np.all(z[:-1,j]*D>=k*hh)
        mirror=tuple(n-1-x for x in p[::-1])
        orbit={rot(f,t) for f in (p,mirror) for t in range(n)}
        assert not seen.intersection(orbit)
        assert weight==sum(h[y] for y in orbit)
        # rotated columns are bounded by the SAME vector, not just its sum
        if not seen:
            for f in d:
                assert h[f]==h[rot(f,1)]==h[tuple(n-1-x for x in f[::-1])]
        seen.update(orbit);mass+=k*weight
gap=C['gap']
assert 0<mass<W*D and (a-gap)**r*W*D>=b**r*(W*D-mass)
assert C['annulus_upper']<=a-gap and gap>=450000
print('orbit targets, distinct columns, mass',len(common),len(seen),mass,'/',W*D)
print('verified gap',gap,'/',D,'guards leave at least J/2')
