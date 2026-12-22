"""Integer word certificates only. No quantum matrix or eigensolver.
Enumerate all circular noncrossing pairings with a marked region.
The update counts loops closed by gluing one short arc."""
import budget, json
from pathlib import Path
from itertools import combinations
from math import comb
import numpy as np
from collections import Counter
dst=Path('results/r10')
n=18; m=n//2
scale=10**7; q=6180339
assert q*q+q*scale < scale**2 < (q+1)**2+(q+1)*scale
def disk(w):
    ans=[-1]*n
    for i,x in enumerate(w):
        if x:
            j=(i+1)%n; bal=1
            while True:
                bal+=2*w[j]-1
                if not bal:break
                j=(j+1)%n
            assert ans[i]==ans[j]==-1
            ans[i]=j;ans[j]=i
    return tuple(ans)
def target(w,p,i):
    j=(i+1)%n
    if (w[i],w[j])==(1,0):return w,0
    t=list(w)
    t[i],t[j]=1,0
    if w[i]==w[j]==1:t[p[j]]=1
    if w[i]==w[j]==0:t[p[i]]=0
    return tuple(t),2 if p[i]==j else 1
def setup():
    ann={}
    d={}
    for up in combinations(range(n),m):
        w=tuple(int(i in up) for i in range(n))
        p=disk(w)
        ann[w]=p
        if p not in d:d[p]=len(d)
    assert len(d)==4862 and len(ann)==48620
    rot=lambda w:min(w[k:]+w[:k] for k in range(n))
    reps=sorted({rot(w) for w in ann})
    lookup={w:i for i,w in enumerate(reps)}
    A=[]
    for w in reps:
        te=[target(w,ann[w],i) for i in range(n)]
        A.append([(lookup[rot(y)],k) for y,k in te])
    D=[]
    for p in d:
        te=[]
        for i in range(n):
            j=(i+1)%n
            if p[i]==j:te.append((d[p],0)); continue
            t=list(p);t[p[i]],t[p[j]]=p[j],p[i];t[i],t[j]=j,i
            te.append((d[tuple(t)],1))
        D.append(te)
    for w,te in zip(reps,A):
        for i,(j,k) in enumerate(te):
            y,kk=target(w,ann[w],i)
            assert kk==k and D[d[ann[w]]][i]==(d[ann[y]],int(k==1))
    print('pointed disk, rotation classes, disk',len(ann),len(A),len(d),flush=True)
    conv=lambda l: np.array(l,dtype=np.int64).transpose((2,0,1))
    return reps,conv(A),list(d),conv(D)
def coef(upper):
    return np.array([scale,q+upper,scale-q-1+upper],dtype=np.int64)
B=20_000_000_000
assert n*B*scale<2**63
def apply(A,h,up):
    assert h.dtype==np.int64 and 0<=int(h.min()) and int(h.max())<=B
    return (coef(up)[A[1]]*h[A[0]]).sum(axis=1,dtype=np.int64)
def cert(A,steps):
    h=np.full(A.shape[1],B,dtype=np.int64)
    for _ in range(steps):
        y=apply(A,h,1)
        denom=(int(y.max())+B-1)//B
        h=y//denom
    assert min(h)>0
    l=int((apply(A,h,0)//h).min())
    u=int(((apply(A,h,1)+h-1)//h).max())
    print('h range and ratios / 10^7',min(h),max(h),l,u,flush=True)
    return h,l,u
def orbit(p):
    return {(tuple((k+sgn*p[(sgn*(i-k))%n])%n for i in range(n))) for sgn in (1,-1) for k in range(n)}
def run():
    reps,A,d,D=setup()
    ah,_,nonvac=cert(A,540)
    h,lo,hi=cert(D,540)
    assert lo>nonvac
    assert hi>scale
    # Lower columns for (D^T/hi)^r applied to selected coordinate vectors.
    index={x:i for i,x in enumerate(d)}
    mass=0; targets=[]
    r=160
    remaining=set(d)
    groups=[]
    while remaining:
        p=min(remaining); o=orbit(p)
        remaining.difference_update(o)
        groups.append((sum(int(h[index[z]]) for z in o),p))
    print('disk dihedral orbits',len(groups),flush=True)
    for w,p in sorted(groups,reverse=True)[:80]:
        z=np.zeros(len(d),dtype=np.int64); z[index[p]]=B
        for _ in range(r):z=apply(D,z,0)//hi
        # alpha <= min z_i / h_i
        a=int(((z*10**7)//h).min())
        mass+=a*w
        targets.append((p,a,w))
        mg=mass//B
        print('targets, reachable common mass (millionths)',len(targets),mg//10,flush=True)
        if mg>=4_400_000:break
    # gap >= lo - hi*(1-mass/B/1e7)^(1/r)
    def good(gap):
        return (lo-gap)**r*(B*scale)>=hi**r*(B*scale-mass) and lo-gap>=nonvac
    assert good(1000)
    g=max(i*1000 for i in range(1001) if good(1000*i))
    print('certified uniform gap / 10^7',g,'common mass numerator',mass,'denominator',B*scale)
    data=dict(den=scale,disk_lower=lo,disk_upper=hi,annulus_upper=nonvac,
              annulus={''.join(map(str,z)):int(v) for z,v in zip(reps,ah)},
              disk=[[p,int(v)] for p,v in zip(d,h)],common=targets,base=B,rounds=r,gap=g)
    (dst/'c138_gap.json').write_text(json.dumps(data,separators=(',',':'))+'\n')
if __name__=='__main__':run()
