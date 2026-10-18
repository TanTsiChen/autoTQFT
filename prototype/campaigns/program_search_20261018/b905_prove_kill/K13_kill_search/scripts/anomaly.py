"""Exact cubic anomaly of a finite elementary lattice-normalizer group.

The degree-three bound is the standard H^3((Z/2)^r,U(1)) cyclic-restriction
description supplied in K7. It allows coefficient verification without
claiming an exponential loop over all group elements.
"""
from itertools import combinations
from math import lcm
import numpy as np
import sympy as sp
from algebra import bits,pack,parity,rank,echelon,nullspace,affine_solve,span


def evaluate(poly,x):
    return sum((x&m)==m for m in poly)&1


def change_basis(poly,basis):
    out=[]
    for degree in range(1,4):
        for inds in combinations(range(len(basis)),degree):
            mask=sum(1<<i for i in inds)
            v=0
            for i in inds:v^=basis[i]
            value=evaluate(poly,v)^evaluate(out,mask)
            if value:out.append(mask)
    return out


def exact_polynomial(L,masks,phases,toral):
    n,b,f=L.n,len(masks),len(toral)
    generators=[L.sign(x) for x in masks]
    I=sp.eye(n)
    G=np.array(L.G.tolist(),dtype=np.int64)
    V=np.array([bits(x,n) for x in toral],dtype=np.int64)
    phase_toral=(V@G)%2
    cache={}
    elements={0:(I,[0]*n)}
    def elt(word):
        if word in elements:return elements[word]
        low=word&-word;j=low.bit_length()-1
        S,t=elt(word^low);T,u=generators[j],phases[j]
        phase=[(u[i]+sum(int(T[i,k])*t[k] for k in range(n))+L.F(S,T[i,:]))%2 for i in range(n)]
        elements[word]=(T*S,phase)
        return elements[word]
    def prep(word):
        if word in cache:return cache[word]
        S,t=elt(word)
        U=L.fixed_rows(S)
        if U.rows:
            H=U*L.G*U.T;inv=H.inv();den=lcm(*[int(x.q) for x in inv])
            num=np.array((inv*den).tolist(),dtype=np.int64)
            u=np.array(U.tolist(),dtype=np.int64)
            char=np.array([(sum(int(U[i,j])*t[j] for j in range(n))+L.F(S,U[i,:]))%2 for i in range(U.rows)],dtype=np.int64)
            variation=(phase_toral@u.T)%2
        else:den=1;num=np.zeros((0,0),dtype=np.int64);char=np.zeros(0,dtype=np.int64);variation=np.zeros((f,0),dtype=np.int64)
        cache[word]=(n-U.rows,den,num,char,variation)
        return cache[word]
    def value(mask):
        tw=mask&((1<<f)-1);iw=mask>>f
        minus,den,H,char,var=prep(iw)
        x=char.copy()
        while tw:
            low=tw&-tw;x^=var[low.bit_length()-1];tw^=low
        numerator=minus*den+2*int(x@H@x)
        assert numerator%(4*den)==0,(L.name,mask,numerator,den)
        return (numerator//(4*den))&1
    poly=[];evaluations=0
    for degree in range(1,4):
        for inds in combinations(range(f+b),degree):
            m=sum(1<<i for i in inds)
            a=value(m)^evaluate(poly,m)
            if a:poly.append(m)
            evaluations+=1
    return poly,{'variables':f+b,'fixed_lattices':len(cache),'exact_type_evaluations':evaluations}


def split_cubic(poly,n):
    """Centroid decomposition of the third polarization; exact, with checks."""
    cubic=[x for x in poly if x.bit_count()==3]
    contractions=[]
    for i,j in combinations(range(n),2):
        ij=(1<<i)|(1<<j)
        row=0
        for m in cubic:
            if m&ij==ij:row^=m^ij
        contractions.append(row)
    rad=nullspace(contractions,n)
    free_radical=all(evaluate(poly,x)==0 and all(
        evaluate(poly,x^(1<<i))^evaluate(poly,x)^evaluate(poly,1<<i)==0 for i in range(n)) for x in rad)
    out={'cubic_radical_dimension':len(rad),'radical_basis':rad,'radical_free':free_radical}
    if not free_radical:return out
    basis=list(rad);quot=[]
    for i in range(n):
        if rank(basis+[1<<i])>len(basis):basis.append(1<<i);quot.append(1<<i)
    p=change_basis(poly,quot);q=len(quot)
    pc=[x for x in p if x.bit_count()==3]
    # Tpair[j][k] has coefficient T(e_p,e_j,e_k) in bit p.
    Tpair=[[0]*q for _ in range(q)]
    for m in pc:
        a,b,c=[i for i in range(q) if m>>i&1]
        for j,k,v in [(a,b,c),(a,c,b),(b,c,a)]:Tpair[j][k]=Tpair[k][j]=1<<v ^ Tpair[j][k]
    equations=[]
    for i in range(q):
        for j in range(i+1,q):
            for k in range(q):
                row=0
                for a in range(q):
                    if Tpair[j][k]>>a&1:row^=1<<(a*q+i)
                    if Tpair[i][k]>>a&1:row^=1<<(a*q+j)
                if row:equations.append(row)
    cent=nullspace(equations,q*q)
    out['centroid_dimension']=len(cent)
    def action(A,v):
        return sum(parity((A>>(a*q))&v&((1<<q)-1))<<a for a in range(q))
    idempotent=all(all(action(A,action(A,1<<j))==action(A,1<<j) for j in range(q)) for A in cent)
    out['centroid_basis_idempotent']=idempotent
    if not idempotent:return out
    parts=[[1<<i for i in range(q)]]
    for A in cent:
        new=[]
        for block in parts:
            for imgs in [[action(A,v) for v in block],[v^action(A,v) for v in block]]:
                eb=echelon(imgs)
                if eb:new.append(eb)
        parts=new
    out['block_dimensions']=[len(v) for v in parts]
    if any(len(v)!=3 for v in parts):return out
    cross=all(evaluate(p,x^y)^evaluate(p,x)^evaluate(p,y)==0
              for i,block in enumerate(parts) for other in parts[:i] for x in block for y in other)
    weights=[sum(evaluate(p,x) for x in span(block)) for block in parts]
    out.update({'cross_quadratic_zero':cross,'local_anomaly_one_counts':weights,
                'quotient_basis':quot,'centroid_basis':cent,'quotient_blocks':parts})
    if cross and all(w==7 for w in weights) and len(rad)==len(parts):
        out['H8_code_model']=True
        out['all_subgroup_rank_upper']=(5*len(parts))//2
        # An explicit equality subspace: pair equal local triples, all radicals.
        if len(parts)%2==0:
            witness=list(rad)
            def ambient(v):
                x=0
                for i,a in enumerate(quot):
                    if v>>i&1:x^=a
                return x
            for i in range(0,len(parts),2):
                witness += [ambient(x^y) for x,y in zip(parts[i],parts[i+1])]
            assert rank(witness)==len(witness)
            assert not change_basis(poly,witness)
            out['zero_subspace_basis']=witness
            out['attained_rank']=len(witness)
    return out
