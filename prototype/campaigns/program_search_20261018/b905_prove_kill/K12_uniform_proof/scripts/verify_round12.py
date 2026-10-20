#!/usr/bin/env python
"""Independent coverage verifier; imports neither round-twelve producer."""
import hashlib
import itertools
import json
import os
from collections import Counter
from functools import lru_cache
from pathlib import Path

assert os.environ.get('CONDA_DEFAULT_ENV') == 'instrMCPdev'
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results/round12'

def bit(x): return x.bit_count()%2
def space(rows):
    values={0}
    for row in rows: values.update(v^row for v in tuple(values))
    return frozenset(values)
def rk(rows):
    piv={}
    for row in rows:
        while row:
            low=(row&-row).bit_length()-1
            if low in piv: row^=piv[low]
            else: piv[low]=row;break
    return len(piv)
def rows_for(values):
    # Reconstruct the producer's documented high-pivot RREF, independently
    # by listing the unique vector for each leading bit in the subspace.
    vals=set(values); out=[]
    while len(vals)>1:
        k=max(vals).bit_length()-1
        row=min(v for v in vals if v>>k&1)
        out.append(row)
        vals={v for v in vals if not v>>k&1}
    return tuple(out)
def mv(A,x): return sum(bit(row&x)<<i for i,row in enumerate(A))
def transpose(A,n): return tuple(sum((row>>j&1)<<i for i,row in enumerate(A)) for j in range(n))
def multiply(A,B,n):
    BT=transpose(B,n)
    return tuple(sum(bit(row&col)<<j for j,col in enumerate(BT)) for row in A)
def xor(A,B): return tuple(a^b for a,b in zip(A,B))
def all_spaces(n):
    out={frozenset((0,))};queue=list(out)
    while queue:
        S=queue.pop()
        for v in range(1,1<<n):
            if v in S:continue
            T=S|frozenset(x^v for x in S)
            if T not in out:out.add(T);queue.append(T)
    return out

@lru_cache(None)
def norm_tables(n,p):
    # Enumerate all Z/4 quadratic functions by their diagonal and off-diagonal
    # coefficients; no producer Gram enumeration is reused.
    pairs=list(itertools.combinations(range(n),2));out={}
    for diagonal in itertools.product(range(4),repeat=n):
      for off in range(1<<len(pairs)):
        Q=tuple((sum(diagonal[i] for i in range(n) if x>>i&1)+2*sum((off>>j&1) for j,(i,k) in enumerate(pairs) if x>>i&1 and x>>k&1))%4 for x in range(1<<n))
        if Q[p]:continue
        H=tuple(sum(((Q[(1<<i)^(1<<j)]-Q[1<<i]-Q[1<<j])//2%2)<<j for j in range(n)) for i in range(n))
        if all((H[i]>>i&1)==bit(H[i]&p) for i in range(n)):out[Q]=H
    return out

@lru_cache(None)
def local_test(A,Q,p):
    n=len(A);H=norm_tables(n,p)[Q]
    if rk(A)%2 and p in space(A):return False
    # Use genuine transformations of a 2n-dimensional auxiliary module.
    # Gram [[H,I],[I,0]], norm Q(x)+2 x.y. It is only a norm-law checker.
    A_H=multiply(A,H,n)
    T=tuple((1<<i)^A_H[i]^(A[i]<<n) for i in range(n))+tuple(1<<(n+i) for i in range(n))
    for v in range(1<<(2*n)):
        w=mv(T,v)
        if mv(T,w)!=v:return False
        x,y=v&((1<<n)-1),v>>n
        xx,yy=w&((1<<n)-1),w>>n
        if (Q[x]+2*bit(x&y)-Q[xx]-2*bit(xx&yy))%4:return False
    return True

def verify_file(a):
    path=OUT/f'index_eight_a{a}.json';payload=json.loads(path.read_text())
    assert payload['proof_sha256']==hashlib.sha256((OUT/'index_eight_certificate.tex').read_bytes()).hexdigest()
    assert not payload['KILL'] and not payload['full_tuple_exclusion']
    subspaces=all_spaces(4)
    pairs={(K,L) for K in subspaces for L in subspaces if 2 not in K and 2 not in L and K&L=={0}}
    assert len(pairs)==1347
    changes=[]
    for cols in itertools.product(range(1,16),repeat=3):
        g=(cols[0],2,cols[1],cols[2])
        if rk(g)==4 and (a==2 or g[0]==1):changes.append(g)
    assert len(changes)==(96 if a==1 else 1344)
    seen=set();norm_count=group_count=tuple_count=0;hist=Counter()
    for record in payload['records']:
        K,L=(space(s) for s in record['kernels'])
        orbit=set()
        for g in changes:
            def change(v):
                ans=0
                for j in range(4):
                    if v>>j&1:ans^=g[j]
                return ans
            orbit.add((frozenset(change(v) for v in K),frozenset(change(v) for v in L)))
        assert len(orbit)==record['orbit_size'] and not seen&orbit and orbit<=pairs
        seen|=orbit
        Ks=(frozenset((0,2)),K,L)
        Rs=[rows_for(v for v in range(16) if all(not bit(v&k) for k in S)) for S in Ks]
        ns=list(map(len,Rs));offsets=[0,ns[0],ns[0]+ns[1]];total=sum(ns)
        Y=[]
        for v in range(1<<total):
            image=0
            for i,R in enumerate(Rs):
                for j,r in enumerate(R):
                    if v>>(offsets[i]+j)&1:image^=r
            if image==0:Y.append(v)
        Ybasis=rows_for(Y)
        matrices=[tuple(tuple(r) for r in m) for m in record['matrices']]
        assert len(set(matrices))==len(matrices)
        all_entries=[(i,j,k) for i,n in enumerate(ns) for j in range(n) for k in range(j,n)]
        equations=[]
        for ix,u in enumerate(Ybasis):
          for v in Ybasis[ix:]:
            eq=0
            for j,(i,s,t) in enumerate(all_entries):
                us=u>>(offsets[i]+s)&1;ut=u>>(offsets[i]+t)&1
                vs=v>>(offsets[i]+s)&1;vt=v>>(offsets[i]+t)&1
                if ((us*vt) if s==t else (us*vt)^(ut*vs)):eq|=1<<j
            equations.append(eq)
        dimension=len(all_entries)-rk(equations)
        assert len(matrices)==1<<dimension and dimension==record['matrix_space_dimension']
        image_ranks=[]
        for A in matrices:
            assert all(Ai==transpose(Ai,n) for Ai,n in zip(A,ns))
            code=sum((A[i][j]>>k&1)<<z for z,(i,j,k) in enumerate(all_entries))
            assert all(not bit(code&e) for e in equations)
            images=[sum(mv(Ai,(v>>o)&((1<<n)-1))<<o for Ai,n,o in zip(A,ns,offsets)) for v in Ybasis]
            image_ranks.append(rk(images))
        assert image_ranks==record['constraint_ranks']
        aa=[mv(R,a) for R in Rs]
        norms=[norm_tables(n,p) for n,p in zip(ns,aa)]
        expanded=[{tuple(Q[mv(R,v)] for v in range(16)):Q for Q in choices} for R,choices in zip(Rs,norms)]
        expected_norms=set()
        for f,Q0 in expanded[0].items():
          for g,Q1 in expanded[1].items():
            h=tuple((-x-y)%4 for x,y in zip(f,g))
            if h in expanded[2]:expected_norms.add((Q0,Q1,expanded[2][h]))
        recorded_norms={tuple(tuple(Q) for Q in ca['norms']) for ca in record['cases']}
        assert recorded_norms==expected_norms and len(recorded_norms)==len(record['cases'])==record['norm_cases']
        norm_count+=len(recorded_norms)
        lookup={A:i for i,A in enumerate(matrices)}
        for case in record['cases']:
            Qs=tuple(tuple(Q) for Q in case['norms']);Hs=[N[Q] for N,Q in zip(norms,Qs)]
            legal={j for j,A in enumerate(matrices) if image_ranks[j]<4 and all(local_test(Ai,Q,p) for Ai,Q,p in zip(A,Qs,aa))}
            assert legal==set(case['legal']);tuple_count+=len(legal)
            products={}
            for x in legal:
              for y in legal:
                As=[]
                for A,B,H,n in zip(matrices[x],matrices[y],Hs,ns):
                    AB=multiply(multiply(A,H,n),B,n)
                    BA=multiply(multiply(B,H,n),A,n)
                    if AB!=BA:break
                    As.append(xor(xor(A,B),AB))
                else:
                    j=lookup.get(tuple(As))
                    if j in legal:products[x,y]=j
            groups={frozenset(g) for g in case['groups']}
            assert len(groups)==len(case['groups']) and frozenset((0,)) in groups
            for G in groups:
                assert G<=legal and len(G)&(len(G)-1)==0
                assert all(products.get((x,y),-1) in G for x in G for y in G)
                for x in legal-G:
                    coset={products.get((x,y),-1) for y in G}
                    if -1 not in coset:assert G|coset in groups
                q=len(G).bit_length()-1
                Ws=[space(row for g in G for row in matrices[g][i]) for i in range(3)]
                h=sum(len(W).bit_length()-1 for W in Ws)
                D={v for v in range(16) if all(mv(R,v) in W for R,W in zip(Rs,Ws))}
                d=len(D).bit_length()-1;ac=a in D
                assert q<=3
                if q==2:
                    assert (ac and h<=9) or (not ac and ((d>=2 and h<=4) or (d>=3 and h<=6)))
                if q==3:assert (ac and h<=7) or (not ac and d>=3 and h<=6)
                hist[str((q,d,h,ac))]+=1
            group_count+=len(groups)
    assert seen==pairs and norm_count==payload['norm_cases'] and group_count==payload['groups']
    return {'characteristic':a,'kernel_pairs':len(pairs),'kernel_orbits':len(payload['records']),'norm_assignments':norm_count,'elementary_groups':group_count,'admissible_matrix_tuples':tuple_count,'support_histogram':dict(hist),'sha256':hashlib.sha256(path.read_bytes()).hexdigest()}

def main():
    results=[verify_file(a) for a in (1,2)]
    # Independently inspect the small exceptional-code claims used in the proof.
    code=space((255,15,51,85));products=space(x&y for x in code for y in code)
    ann={x for x in range(256) if all(not bit(x&y) for y in products)}
    assert ann=={0,255}
    for n in range(1,4):assert not any(v.bit_count()%4==0 for v in range(1,1<<n))
    old=json.loads((ROOT/'results/round11/verification.json').read_text())
    assert old['passed'] and old['proof_sha256']==hashlib.sha256((ROOT/'results/round11/unimodular_certificate.tex').read_bytes()).hexdigest()
    report={'round':12,'passed':True,'producer_imported':False,'conda_environment':os.environ['CONDA_DEFAULT_ENV'],'proof_sha256':hashlib.sha256((OUT/'index_eight_certificate.tex').read_bytes()).hexdigest(),'verifier_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'cases':results,'scope':'Independent finite coverage and support lemma; universal lattice/phase argument is the written proof.','new_closed_cut_family':'defect-four index-eight (1,4), both parities','KILL':False,'full_tuple_exclusion':False,'status_line':'tuples_closed=12/15'}
    (OUT/'verification.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))

if __name__=='__main__':main()
