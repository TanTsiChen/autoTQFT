"""Additional exceptional-boundary tests for the multiplicity card.

G2 modular data are derived from its twelve Weyl transformations, followed by
exact Verlinde arithmetic. The NG(3,3) and E5 rings use their established
presentations; the induction map is independently checked when reconstructed.
"""
from itertools import product
from pathlib import Path
from fractions import Fraction
import json
import numpy as np
import sympy as sp
from exact import Cyclotomic, audit_fusion, su3_fusion, su3_data
from build_data import save, sparse


def g2_weyl():
    ident=(1,0,0,1)
    generators=[(-1,0,1,1),(1,3,0,-1)]
    def mul(a,b):
        return (a[0]*b[0]+a[1]*b[2],a[0]*b[1]+a[1]*b[3],
                a[2]*b[0]+a[3]*b[2],a[2]*b[1]+a[3]*b[3])
    out={ident:1};todo=[ident]
    while todo:
        a=todo.pop()
        for g in generators:
            b=mul(g,a)
            if b not in out:out[b]=-out[a];todo.append(b)
    assert len(out)==12
    return out


def g2_data(k):
    labels=[(a,b) for a in range(k+1) for b in range(k//2+1) if a+2*b<=k]
    field=Cyclotomic(3*(k+4));r=len(labels);weyl=g2_weyl()
    def inner3(a,b,c,d):return 2*a*c+3*a*d+3*b*c+6*b*d
    s=[]
    for a,b in labels:
        row=[]
        for c,d in labels:
            val=field.zero
            for w,sign in weyl.items():
                x=w[0]*(a+1)+w[1]*(b+1);y=w[2]*(a+1)+w[3]*(b+1)
                val=field.add(val,field.scale(field.z(-inner3(x,y,c+1,d+1)),sign))
            row.append(val)
        s.append(row)
    norm=field.sum(field.mul(x,x) for x in s[0])
    assert norm==field.scalar(3*(k+4)**2)
    for i,j in product(range(r),repeat=2):
        assert field.sum(field.mul(s[i][t],s[j][t]) for t in range(r))==(norm if i==j else field.zero)
    n=np.zeros((r,r,r),dtype=np.int64)
    ratios=[[field.div(x,s[0][t]) for t,x in enumerate(row)] for row in s]
    for i,j,l in product(range(r),repeat=3):
        x=field.div(field.sum(field.mul(field.mul(s[i][t],s[j][t]),ratios[l][t])
                              for t in range(r)),norm)
        assert not any(x[1:]) and Fraction(x[0]).denominator==1 and x[0]>=0
        n[i,j,l]=int(x[0])
    audit_fusion(n)
    dims=[field.div(x,s[0][0]) for x in s[0]]
    twists=[Fraction(a*a+3*a*b+3*b*b+5*a+9*b,3*(k+4))%1 for a,b in labels]
    return labels,n,field,dims,twists


def gram_factor_forced(n,algebra):
    """Peel uniquely forced columns; a nonempty remainder is explicitly partial."""
    r=len(n);gram=np.einsum('a,iaj->ij',algebra,n)
    b=[np.array(algebra,dtype=np.int64)]
    rem=gram-np.outer(b[0],b[0])
    while any(rem[i,i]==1 for i in range(r)):
        i=next(i for i in range(r) if rem[i,i]==1)
        v=rem[i].copy()
        b.append(v);rem-=np.outer(v,v)
        assert rem.min()>=0
    return np.array(b,dtype=np.int64).T,rem,gram


def near_group3():
    n=np.zeros((4,4,4),dtype=np.int64)
    for a,b in product(range(3),repeat=2):n[a,b,(a+b)%3]=1
    for a in range(3):n[a,3,3]=n[3,a,3]=n[3,3,a]=1
    n[3,3,3]=3;audit_fusion(n)
    return n


def e5_ring():
    # E5: 1_i 1_j=1_(i+j), 1_i 2_j=2_(i+j),
    # 2_i 2_j=1_(i+j-3)+2_(i+j)+2_(i+j-3), indices mod 6.
    n=np.zeros((12,12,12),dtype=np.int64)
    for i,j in product(range(6),repeat=2):
        n[i,j,(i+j)%6]=1
        n[i,6+j,6+(i+j)%6]=n[6+j,i,6+(i+j)%6]=1
        n[6+i,6+j,(i+j-3)%6]+=1
        n[6+i,6+j,6+(i+j)%6]+=1
        n[6+i,6+j,6+(i+j-3)%6]+=1
    audit_fusion(n)
    return n


def g2_level4_boundary():
    """Four local invertibles C4 and a two-element orbit of nonlocal simples.

    x,y are self-dual free inductions; p exchanges them, p^2 fixes them.
    x^2=y^2=1+p^2+2x+2y and xy=p+p^3+2x+2y.
    """
    n=np.zeros((6,6,6),dtype=np.int64)
    for i,j in product(range(4),repeat=2):n[i,j,(i+j)%4]=1
    for i,a in product(range(4),range(2)):
        n[i,4+a,4+(a+i)%2]=n[4+a,i,4+(a+i)%2]=1
    for a,b in product(range(2),repeat=2):
        for i in range(4):n[4+a,4+b,i]=int(i%2==(a+b)%2)
        n[4+a,4+b,4]=n[4+a,4+b,5]=2
    audit_fusion(n)
    return n


def reconstruct_full_rank_boundary(parent,b):
    """If induction spans K0(D) over Q, the ring is forced by its tensor property."""
    bm=sp.Matrix(b)
    rank=bm.rank()
    if rank!=b.shape[1]:return None
    # Choose independent rows and invert the resulting square restriction matrix.
    pivots=list(bm.T.rref()[1]);inv=bm[pivots,:].inv();r=b.shape[1]
    result=np.zeros((r,r,r),dtype=np.int64)
    for a,c in product(range(r),repeat=2):
        vec=sp.zeros(1,r)
        for i,j in product(range(r),repeat=2):
            if inv[a,i] and inv[c,j]:
                image=sp.Matrix(1,len(parent),list(parent[pivots[i],pivots[j]]))*bm
                vec+=inv[a,i]*inv[c,j]*image
        assert all(x.q==1 and x>=0 for x in vec)
        result[a,c]=list(map(int,vec))
    audit_fusion(result)
    for i,j in product(range(len(parent)),repeat=2):
        lhs=np.einsum('a,b,abc->c',b[i],b[j],result)
        assert np.array_equal(lhs,parent[i,j]@b)
    return result


def main():
    rows=[]
    for k in [3,4]:
        print('G2',k,flush=True)
        labels,n,f,d,h=g2_data(k)
        boson=(1,1) if k==3 else (3,0)
        algebra=[int(x in [(0,0),boson]) for x in labels]
        assert all(h[i]==0 for i,x in enumerate(algebra) if x)
        b,rem,gram=gram_factor_forced(n,algebra)
        row={'family':'G2','level':k,'labels':labels,'fusion':sparse(n),
             'parent_M':int(n.max()),'algebra':algebra,'algebra_length':2,
             'twists':[str(x) for x in h],'dimensions':[f.text(x) for x in d],
             'cyclotomic_order':f.order,'induction_forced_columns':b.tolist(),
             'induction_gram':gram.tolist(),'induction_unresolved_gram':rem.tolist()}
        dimA=f.sum(f.scale(x,a) for x,a in zip(d,algebra))
        total=f.sum(f.mul(x,x) for x in d)
        assert total==f.scale(f.mul(dimA,dimA),3 if k==3 else 4)
        row['dim_A']=f.text(dimA);row['dimension_identity_checked']=True
        if k==3:
            child=near_group3()
            # The remaining two invertibles have identical restriction columns.
            # At level 3 every nonzero entry in the remainder is 2.
            assert set(rem.flatten())<={0,2}
            v=np.array([int(rem[i,i]==2) for i in range(len(n))],dtype=np.int64)
            assert np.array_equal(rem,2*np.outer(v,v))
            # forced columns are unit, rho; reorder to 1,g,g^2,rho.
            assert b.shape[1]==2
            b=np.column_stack([b[:,0],v,v,b[:,1]])
            assert np.array_equal(b@b.T,gram)
            for i,j in product(range(len(n)),repeat=2):
                assert np.array_equal(np.einsum('a,b,abc->c',b[i],b[j],child),n[i,j]@b)
            row.update(boundary_M=3,boundary_fusion=sparse(child),induction=b.tolist(),
                       boundary_source='standard NG(C3,3) ring, induction independently checked',
                       induction_homomorphism_checked=True)
        else:
            child=g2_level4_boundary()
            assert set(rem.flatten())<={0,2}
            v=np.array([int(rem[i,i]==2) for i in range(len(n))],dtype=np.int64)
            assert np.array_equal(rem,2*np.outer(v,v)) and b.shape[1]==4
            # Columns are 1,p,p^2,p^3,x,y. The two identical columns are p,p^3.
            b=np.column_stack([b[:,0],v,b[:,2],v,b[:,3],b[:,1]])
            assert np.array_equal(b@b.T,gram)
            for i,j in product(range(len(n)),repeat=2):
                assert np.array_equal(np.einsum('a,b,abc->c',b[i],b[j],child),n[i,j]@b)
            row.update(boundary_M=int(child.max()),boundary_fusion=sparse(child),
                       induction=b.tolist(),induction_homomorphism_checked=True,
                       boundary_source='C4 local sector plus free-induction and rigidity resolution')
        rows.append(row)
    print('SU3 E5',flush=True)
    labels,n=su3_fusion(5)
    algebra=[int(x in [(0,0),(2,2)]) for x in labels]
    b,rem,gram=gram_factor_forced(n,algebra)
    row={'family':'SU3','level':5,'parent_M':int(n.max()),'algebra_length':2,
         'algebra':algebra,'labels':labels,'induction_unresolved_gram':rem.tolist()}
    if not rem.any():
        child=reconstruct_full_rank_boundary(n,b)
        if child is not None:
            row.update(boundary_M=int(child.max()),boundary_fusion=sparse(child),
                       induction=b.tolist(),induction_homomorphism_checked=True,
                       boundary_source='forced full-rank induction reconstruction')
    # A separately supplied E5 presentation is checked as a ring; it is not used
    # as an identification unless the full-rank reconstruction above succeeds.
    known=e5_ring();row['E5_presentation_M']=int(known.max())
    rows.append(row)
    save('exceptional_boundaries.json',rows)
    print([(x['family'],x['level'],x['parent_M'],x.get('boundary_M')) for x in rows])


if __name__=='__main__':main()
