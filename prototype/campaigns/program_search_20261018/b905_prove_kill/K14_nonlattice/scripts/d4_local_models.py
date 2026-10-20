"""Complete classical projective orthogonal profiles in dimension eight.

Adapted locally from the supplied K6 scripts/no25_profiles.py. This file
does not import or write to the read-only K6 workspace.

The representation-theoretic covering is explained in K6_REPORT.tex.
All finite quadratic maps, their transforms, and embeddings are checked.
"""
from itertools import product
import json
from pathlib import Path
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
I2=np.eye(2,dtype=int)
X=np.array([[0,1],[1,0]],dtype=int)
Z=np.diag([1,-1])
J=np.array([[0,1],[-1,0]],dtype=int)
QI=np.array([[0,-1,0,0],[1,0,0,0],[0,0,0,-1],[0,0,1,0]])
QJ=np.array([[0,0,-1,0],[0,0,0,1],[1,0,0,0],[0,-1,0,0]])


def kron(parts):
    out=np.array([[1]])
    for p in parts:out=np.kron(out,p)
    return out


def pfaffian(a):
    if not len(a):return 1
    return sum((-1)**(j+1)*int(a[0,j])*pfaffian(np.delete(np.delete(a,[0,j],axis=0),[0,j],axis=1))
               for j in range(1,len(a)))


def generators(kind,s):
    if kind=='real' and s==0:
        return [np.diag([-1 if i in (0,j) else 1 for i in range(8)]) for j in range(1,7)]
    if kind=='real':
        parts=[I2]*s; m=8//2**s
        gens=[kron(parts[:i]+[p]+parts[i+1:]+[np.eye(m,dtype=int)]) for i in range(s) for p in (X,Z)]
        irreducible=2**s
    elif kind=='complex':
        parts=[I2]*s; m=8//2**(s+1)
        gens=[kron(parts[:i]+[p]+parts[i+1:]+[I2,np.eye(m,dtype=int)]) for i in range(s) for p in (X,Z)]
        gens.append(kron([np.eye(2**s,dtype=int),J,np.eye(m,dtype=int)]))
        irreducible=2**(s+1)
    else:
        parts=[I2]*(s-1); m=8//2**(s+1)
        gens=[kron([p]+parts+[np.eye(m,dtype=int)]) for p in (QI,QJ)]
        gens += [kron([np.eye(4,dtype=int)]+parts[:i]+[p]+parts[i+1:]+[np.eye(m,dtype=int)])
                 for i in range(s-1) for p in (X,Z)]
        irreducible=2**(s+1)
    gens += [kron([np.eye(irreducible,dtype=int),np.diag([-1 if i==j else 1 for i in range(m)])])
             for j in range(m-1)]
    return gens


def quadratic_map(gs):
    I=np.eye(8,dtype=int)
    mats=[I]
    for g in gs:
        assert np.array_equal(g.T@g,I)
        # Exact determinant of a signed permutation matrix.
        perm=[int(np.flatnonzero(g[i])[0]) for i in range(8)]
        assert all(np.count_nonzero(g[i])==1 for i in range(8))
        inversions=sum(perm[i]>perm[j] for i in range(8) for j in range(i+1,8))
        det=(-1)**inversions
        for i in range(8):det*=int(g[i,perm[i]])
        assert det==1
        mats += [a@g for a in mats]
    assert len({min(tuple(a.flat),tuple((-a).flat)) for a in mats})==len(mats)
    q=[]
    for a in mats:
        if np.array_equal(a@a,I):
            w=(8-int(np.trace(a)))//2
            assert w%2==0
            q.append((w//2)%2)
        else:
            assert np.array_equal(a@a,-I) and np.array_equal(a.T,-a)
            pf=pfaffian(a)
            assert pf in (-1,1)
            q.append(2+int(pf==-1))
    n=len(gs)
    b=[[q[(1<<i)^(1<<j)]^q[1<<i]^q[1<<j] for j in range(n)] for i in range(n)]
    for x in range(1<<n):
        ans=0
        for i in range(n):
            if x>>i&1:
                ans ^= q[1<<i]
                for j in range(i):
                    if x>>j&1: ans ^= b[i][j]
        assert ans==q[x]
    return q


def embed(q,target):
    n=(len(q)-1).bit_length()
    nt=(len(target)-1).bit_length()
    if n>nt:return None
    candidates=[[x for x in range(1,len(target)) if target[x]==q[1<<i]] for i in range(n)]
    def rec(images,mapped):
        i=len(images)
        if i==n:return images
        for x in candidates[i]:
            if x in mapped:continue
            if all(target[x^y]==q[(1<<i)^j] for j,y in enumerate(mapped)):
                got=rec(images+[x],mapped+[x^y for y in mapped])
                if got is not None:return got
        return None
    return rec([],[0])


def scheme(q):
    size=len(q)
    h=np.array([[1-2*((x&y).bit_count()%2) for y in range(size)] for x in range(size)],dtype=np.int64)
    def partition(keys):
        groups={}
        for i,k in enumerate(keys):groups.setdefault(k,[]).append(i)
        return sorted(groups.values(),key=lambda g:g[0])
    primal=partition([(x==0,q[x]) for x in range(size)])
    while True:
        signatures=np.array([h[:,cell].sum(axis=1) for cell in primal]).T
        dual=partition([tuple(x) for x in signatures])
        signatures=np.array([h[:,cell].sum(axis=1) for cell in dual]).T
        refined=partition([tuple(x) for x in signatures])
        assert all(len({q[x] for x in c})==1 for c in refined)
        if refined==primal:break
        primal=refined
    p=[[int(h[x,cell].sum()) for cell in dual] for x,*_ in primal]
    assert all(all(np.array_equal(signatures[x],signatures[c[0]]) for x in c) for c in primal)
    return dict(primal_cells=primal,dual_cells=dual,character_sums=p,
                quadratic_values=[q[c[0]] for c in primal])


def main():
    rows=[]
    for kind,ss in [('real',range(4)),('complex',range(3)),('quaternionic',range(1,3))]:
        for s in ss:
            q=quadratic_map(generators(kind,s))
            for a,b in product(range(1,4),repeat=2):
                if a==b:continue
                transformed=[(a if x&1 else 0)^(b if x&2 else 0) for x in q]
                rows.append(dict(profile=f'{kind}_{s}',center_images=[a,b],q=transformed))
    # Retain maximal models under explicit quadratic-space embeddings.
    maximal=[]
    for row in sorted(rows,key=lambda x:-len(x['q'])):
        hit=next(((i,emb) for i,m in enumerate(maximal) if (emb:=embed(row['q'],m['q'])) is not None),None)
        if hit is None:
            maximal.append(dict(row,scheme=scheme(row['q'])))
    covers=[]
    for row in rows:
        i,emb=next((i,emb) for i,m in enumerate(maximal) if (emb:=embed(row['q'],m['q'])) is not None)
        mapped=[0]
        for x in emb:mapped += [y^x for y in mapped]
        assert len(set(mapped))==len(row['q'])
        assert all(maximal[i]['q'][x]==v for x,v in zip(mapped,row['q']))
        covers.append(dict(profile=row['profile'],center_images=row['center_images'],
                           maximal_model=i,basis_images=emb))
    out=dict(profiles=rows,maximal_models=maximal,covering_embeddings=covers)
    (ROOT/'results/round3_native_profiles.json').write_text(json.dumps(out,indent=2)+'\n')
    print([(m['profile'],m['center_images'],(len(m['q'])-1).bit_length(),len(m['scheme']['primal_cells'])) for m in maximal])


if __name__=='__main__':main()
