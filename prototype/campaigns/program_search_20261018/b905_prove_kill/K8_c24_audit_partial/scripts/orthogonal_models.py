"""Exact real matrices for projective elementary orthogonal groups.

Constructed from real Clifford/Pauli representations, independently of inputs.
The spin square uses trace for involutions and a recursive exact Pfaffian
for complex structures. Both determinant orientations are covered downstream.
"""
from common import *
import numpy as np
from itertools import product

I2=np.eye(2,dtype=np.int64)
X=np.array([[0,1],[1,0]],dtype=np.int64)
Z=np.diag([1,-1]).astype(np.int64)
J=np.array([[0,-1],[1,0]],dtype=np.int64)
LI=np.array([[0,-1,0,0],[1,0,0,0],[0,0,0,-1],[0,0,1,0]],dtype=np.int64)
LJ=np.array([[0,0,-1,0],[0,0,0,1],[1,0,0,0],[0,-1,0,0]],dtype=np.int64)

def tensor(parts):
    a=np.array([[1]],dtype=np.int64)
    for b in parts:a=np.kron(a,b)
    return a

def pfaff(a):
    n=len(a)
    if not n:return 1
    out=0
    for j in range(1,n):
        if a[0,j]:
            keep=[k for k in range(1,n) if k!=j]
            out+=(-1)**(j+1)*int(a[0,j])*pfaff(a[np.ix_(keep,keep)])
    return out

def quadratic_info(f):
    n=len(f).bit_length()-1
    polar=[sum((f[(1<<i)^(1<<j)]^f[1<<i]^f[1<<j])<<j for j in range(n)) for i in range(n)]
    rank=len(basis(polar));assert rank%2==0
    radical=[x for x in range(1<<n) if all(not parity(x&r) for r in polar)]
    defective=any(f[x] for x in radical)
    gauss=sum(1-2*a for a in f)
    index=n-rank//2-int(defective or gauss<0)
    replaceable=rank==0 or (rank==2 and not defective and gauss>0)
    return {'polar_rank':rank,'radical_dimension':n-rank,'defective':defective,
            'gauss_sum':gauss,'singular_index':index,'replaceable':replaceable}

def matrices(kind,s,n):
    if kind=='R' and s==0:
        return [np.diag([-1 if k in (i,n-1) else 1 for k in range(n)]).astype(np.int64)
                for i in range(n-2)]
    if kind=='R':
        base=[];d=2**s
        for i in range(s):
            for a in [X,Z]:base.append(tensor([a if j==i else I2 for j in range(s)]))
    elif kind=='H':
        d=2**(s+1)
        base=[np.kron(a,np.eye(2**(s-1),dtype=np.int64)) for a in [LI,LJ]]
        for i in range(s-1):
            for a in [X,Z]:base.append(tensor([np.eye(4,dtype=np.int64)]+[a if j==i else I2 for j in range(s-1)]))
    else:
        d=2**(s+1);base=[np.kron(J,np.eye(2**s,dtype=np.int64))]
        for i in range(s):
            for a in [X,Z]:base.append(tensor([I2]+[a if j==i else I2 for j in range(s)]))
    assert n%d==0
    m=n//d
    ans=[np.kron(np.eye(m,dtype=np.int64),a) for a in base]
    ans += [np.diag([-1 if k//d==i else 1 for k in range(n)]).astype(np.int64) for i in range(m-1)]
    return ans

def model(kind,s,n):
    gens=matrices(kind,s,n);r=len(gens);eye=np.eye(n,dtype=np.int64)
    values=[eye]
    for g in gens:
        perm=list(np.argmax(np.abs(g),axis=1))
        assert np.all(np.sum(np.abs(g),axis=1)==1) and len(set(perm))==n
        inversions=sum(perm[i]>perm[j] for i in range(n) for j in range(i+1,n))
        determinant=(-1)**inversions*int(np.prod([g[i,perm[i]] for i in range(n)]))
        assert determinant==1
        values += [a@g for a in values]
    q=[];seen=set()
    for a in values:
        key=tuple(a.ravel());neg=tuple((-a).ravel())
        assert key not in seen and neg not in seen
        seen.add(key)
        sq=a@a
        if np.array_equal(sq,eye):
            w=(n-int(np.trace(a)))//2
            assert w%2==0
            q.append((w//2)%2)
        else:
            assert np.array_equal(sq,-eye) and np.array_equal(a.T,-a)
            pf=pfaff(a);assert abs(pf)==1
            q.append(2+(pf==-1))
    # Check all quadratic map values against coefficients, and all commutators.
    for a in range(1<<r):
        val=0
        active=[i for i in range(r) if a>>i&1]
        for i in active:val^=q[1<<i]
        for ii,i in enumerate(active):
            for j in active[ii+1:]:val^=q[(1<<i)^(1<<j)]^q[1<<i]^q[1<<j]
        assert q[a]==val
    scalar=[[int(bool(q[x]&bit)) for x in range(1<<r)] for bit in [1,2]]
    scalar.append([a^b for a,b in zip(*scalar)])
    info=[quadratic_info(f) for f in scalar]
    return {'kind':kind,'s':s,'rank':r,'q':q,'scalar_forms':info,
            'replaceable_characters':[i for i,a in enumerate(info) if a['replaceable']]}

def all_models(n):
    rows=[]
    for kind in ['R','H','C']:
        for s in range(0 if kind!='H' else 1,7):
            d=2**(s+(kind!='R'))
            if n%d:continue
            rows.append(model(kind,s,n))
    return rows

if __name__=='__main__':
    # Dimension sixteen is spot-checked separately without the 14-variable
    # diagonal case's exhaustive factor search.
    rows=all_models(8)
    assert len(rows)==9 and all(r['replaceable_characters'] for r in rows)
    save('so8_models.json',rows)
    print('SO8: nine exact projective covers, all triality replacement checks pass.')
