#!/usr/bin/env python
"""Independent recomputation of the index-four refinement certificates."""
import hashlib
import itertools as it
import json
import os
from collections import Counter
from functools import lru_cache
from pathlib import Path
import verify_round12 as v

assert os.environ.get('CONDA_DEFAULT_ENV')=='instrMCPdev'
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'results/round12'
ALL=v.all_spaces(4);I=frozenset((0,4,8,12))

def transform(g,x):
    ans=0
    for j in range(4):
        if x>>j&1:ans^=g[j]
    return ans

def geometry(spaces):
    Rs=[v.rows_for(x for x in range(16) if all(not v.bit(x&k) for k in S)) for S in spaces]
    ns=list(map(len,Rs));offsets=[];total=0
    for n in ns:offsets.append(total);total+=n
    Y=[]
    for x in range(1<<total):
        s=0
        for R,o in zip(Rs,offsets):
            for j,r in enumerate(R):
                if x>>(o+j)&1:s^=r
        if s==0:Y.append(x)
    Yb=v.rows_for(Y)
    entries=[(i,j,k) for i,n in enumerate(ns) for j in range(n) for k in range(j,n)]
    equations=[]
    for pos,x in enumerate(Yb):
      for y in Yb[pos:]:
        row=0
        for z,(i,j,k) in enumerate(entries):
            xj=x>>(offsets[i]+j)&1;xk=x>>(offsets[i]+k)&1
            yj=y>>(offsets[i]+j)&1;yk=y>>(offsets[i]+k)&1
            if (xj*yk if j==k else (xj*yk)^(xk*yj)):row|=1<<z
        equations.append(row)
    piv={}
    for row in equations:
        for j,p in sorted(piv.items()):
            if row>>j&1:row^=p
        if not row:continue
        j=(row&-row).bit_length()-1
        for k in piv:
            if piv[k]>>j&1:piv[k]^=row
        piv[j]=row
    free=[]
    for j in range(len(entries)):
        if j in piv:continue
        x=1<<j
        for k,row in piv.items():
            if row>>j&1:x|=1<<k
        free.append(x)
    matrices=[];cuts=[]
    for code in sorted(v.space(free)):
        A=[[0]*n for n in ns]
        for z,(i,j,k) in enumerate(entries):
            if code>>z&1:A[i][j]|=1<<k;A[i][k]|=1<<j
        A=tuple(tuple(row) for row in A);matrices.append(A)
        images=[sum(v.mv(Ai,(y>>o)&((1<<n)-1))<<o for Ai,o,n in zip(A,offsets,ns)) for y in Yb]
        cuts.append(v.rk(images))
    assert len(matrices)==1<<(len(entries)-v.rk(equations))
    return Rs,ns,matrices,cuts

@lru_cache(None)
def norms(n,p,allow2):
    if not allow2:return v.norm_tables(n,p)
    pairs=list(it.combinations(range(n),2));out={}
    for diag in it.product(range(4),repeat=n):
      for bits in range(1<<len(pairs)):
        Q=tuple((sum(diag[j] for j in range(n) if x>>j&1)+2*sum((bits>>j&1) for j,(s,t) in enumerate(pairs) if x>>s&1 and x>>t&1))%4 for x in range(1<<n))
        if Q[p]%2:continue
        H=tuple(sum(((Q[(1<<i)^(1<<j)]-Q[1<<i]-Q[1<<j])//2%2)<<j for j in range(n)) for i in range(n))
        if all((H[i]>>i&1)==v.bit(H[i]&p) for i in range(n)):out[Q]=H
    return out

@lru_cache(None)
def legal_local(A,H,Q,p,even_negative):
    n=len(A)
    if even_negative and v.rk(A)%2 and p in v.space(A):return False
    AH=v.multiply(A,H,n)
    T=tuple((1<<j)^AH[j]^(A[j]<<n) for j in range(n))+tuple(1<<(n+j) for j in range(n))
    for x in range(1<<(2*n)):
        y=v.mv(T,x)
        if v.mv(T,y)!=x:return False
        xx,xy=x&((1<<n)-1),x>>n;yx,yy=y&((1<<n)-1),y>>n
        if (Q[xx]+2*v.bit(xx&xy)-Q[yx]-2*v.bit(yx&yy))%4:return False
    return True

def all_groups(matrices,legal,Hs,ns):
    lookup={A:i for i,A in enumerate(matrices)};products={}
    for x in legal:
      for y in legal:
        parts=[]
        for A,B,H,n in zip(matrices[x],matrices[y],Hs,ns):
            AB=v.multiply(v.multiply(A,H,n),B,n);BA=v.multiply(v.multiply(B,H,n),A,n)
            if AB!=BA:break
            parts.append(v.xor(v.xor(A,B),AB))
        else:
            z=lookup.get(tuple(parts))
            if z in legal:products[x,y]=z
    found={frozenset((0,))};level=list(found)
    while level:
        following=[]
        for G in level:
            for x in legal-G:
                T=frozenset(products.get((x,g),-1) for g in G)
                if -1 in T:continue
                H=G|T
                if H not in found:found.add(H);following.append(H)
        level=following
    return found

def kernel_inventory(kind,a):
    if kind=='plane':
        ks=[S for S in ALL if S&I=={0}]
        expected={(I,K,L) for K in ks for L in ks if K&L=={0}}
    elif kind=='four':
        p=[S for S in ALL if 8 in S and 4 not in S];q=[S for S in ALL if 4 in S and 8 not in S]
        expected={(K,L,M,N) for K in p for L in p if K&L=={0,8} for M in q for N in q if M&N=={0,4}}
    else:
        middle=[S for S in ALL if S&I=={0,8}];last=[S for S in ALL if 8 not in S]
        expected={(I,K,L,M) for K in middle for L in last for M in last if L&M&I=={0} and L&M&K=={0}}
    gs=[]
    for g in it.permutations(range(1,16),4):
        if v.rk(g)!=4 or transform(g,a)!=a:continue
        if kind=='plane' and frozenset(transform(g,x) for x in I)!=I:continue
        if kind=='four' and {transform(g,4),transform(g,8)}!={4,8}:continue
        if kind=='chain' and (transform(g,8)!=8 or frozenset(transform(g,x) for x in I)!=I):continue
        gs.append(g)
    return expected,gs

def verify(kind,a):
    path=OUT/('chain.json' if kind=='chain' else f'{kind}_a{a}.json')
    records=json.loads(path.read_text());expected,gs=kernel_inventory(kind,a);covered=set();total=Counter();norm_count=0
    for ir,record in enumerate(records):
        if kind=='plane':spaces=(I,)+tuple(v.space(K) for K in record['kernels'])
        else:spaces=tuple(v.space(K) for K in record['kernels'])
        orbit=set()
        for g in gs:
            z=tuple(frozenset(transform(g,x) for x in S) for S in spaces)
            if kind=='plane':orbit.add(z)
            elif kind=='chain':orbit.add(z);orbit.add(z[:2]+tuple(reversed(z[2:])))
            else:
                if transform(g,4)==8:z=z[2:]+z[:2]
                for p in (z[:2],tuple(reversed(z[:2]))):
                    for q in (z[2:],tuple(reversed(z[2:]))):orbit.add(p+q)
        assert not covered&orbit and orbit<=expected and len(orbit)==record['orbit_size'];covered|=orbit
        Rs,ns,matrices,cuts=geometry(spaces)
        claimed=record.get('matrix_space_dim',record.get('matrix_space_dimension'))
        assert len(matrices)==1<<claimed
        aa=[v.mv(R,a) for R in Rs]
        choices=[norms(n,p,kind=='chain' and j>=2) for j,(n,p) in enumerate(zip(ns,aa))]
        expanded=[{tuple(Q[v.mv(R,x)] for x in range(16)):(Q,H) for Q,H in options.items()} for R,options in zip(Rs,choices)]
        assignments=[]
        if len(ns)==3:
            for x,F in expanded[0].items():
              for y,G in expanded[1].items():
                z=tuple((-s-t)%4 for s,t in zip(x,y))
                if z in expanded[2]:assignments.append((F,G,expanded[2][z]))
        else:
            buckets={}
            for x,F in expanded[2].items():
              for y,G in expanded[3].items():buckets.setdefault(tuple((-s-t)%4 for s,t in zip(x,y)),[]).append((F,G))
            for x,F in expanded[0].items():
              for y,G in expanded[1].items():
                assignments.extend((F,G)+tail for tail in buckets.get(tuple((s+t)%4 for s,t in zip(x,y)),()))
        assert len(assignments)==record['norm_cases'];norm_count+=len(assignments);hist=Counter()
        for forms in assignments:
            Hs=[f[1] for f in forms];legal=set()
            for j,A in enumerate(matrices):
                if cuts[j]>2:continue
                if not all(legal_local(Ai,H,Q,p,kind!='chain' or i<2) for i,(Ai,(Q,H),p) in enumerate(zip(A,forms,aa))):continue
                if kind=='chain' and aa[2] in v.space(A[2]) and aa[3] in v.space(A[3]) and (v.rk(A[2])+v.rk(A[3]))%2:continue
                legal.add(j)
            for G in all_groups(matrices,legal,Hs,ns):
                q=len(G).bit_length()-1;Ws=[v.space(row for g in G for row in matrices[g][i]) for i in range(len(ns))]
                h=sum(len(W).bit_length()-1 for W in Ws)
                D={x for x in range(16) if all(v.mv(R,x) in W for R,W in zip(Rs,Ws))};dd=len(D).bit_length()-1;ac=a in D
                key=(q,dd,h,ac);hist[str(key)]+=1
                if q==4:
                    assert kind=='chain' and (dd,h,ac)==(4,6,True)
                    assert [len(W).bit_length()-1 for W in Ws]==[2,2,1,1]
                    assert [Q[p] for (Q,H),p in zip(forms,aa)]==[0,0,2,2]
                else:
                    assert q<=3
                    if q==2:assert (ac and h<=9) or (not ac and ((dd>=2 and h<=4) or (dd>=3 and h<=6)))
                    if q==3:assert (ac and h<=7) or (not ac and dd>=3 and h<=6)
        if kind=='plane':
            import ast
            claimed_hist=Counter()
            for key,count in record['histogram'].items():
                q,ws,cs,dd,eps=ast.literal_eval(key);claimed_hist[str((q,dd,sum(ws),all(cs)))]+=count
        else:claimed_hist=Counter(record['histogram'])
        assert hist==claimed_hist,(kind,a,ir,hist,claimed_hist)
        total.update(hist)
        if ir%100==0:print(kind,a,ir+1,'/',len(records),flush=True)
    assert covered==expected
    return {'family':kind,'characteristic':a,'kernel_configurations':len(expected),'kernel_orbits':len(records),'norm_assignments':norm_count,'elementary_groups':sum(total.values()),'support_histogram':dict(total),'sha256':hashlib.sha256(path.read_bytes()).hexdigest()}

def short_codes():
    def matchings(items):
        if not items:yield ();return
        x=items[0]
        for y in items[1:]:
            for rest in matchings(tuple(z for z in items[1:] if z!=y)):yield ((1<<x)|(1<<y),)+rest
    codes=set()
    for pairs in matchings(tuple(range(12))):codes.add(v.space(pairs[0]^p for p in pairs[1:]))
    assert len(codes)==10395
    h8=set()
    for perm in it.permutations(range(8)):
        gens=[sum((g>>j&1)<<perm[j] for j in range(8)) for g in (255,15,51,85)]
        h8.add(v.space(gens))
    assert len(h8)==30
    others=set()
    for rep in it.combinations(range(12),4):
        selected=set(rep);outside=[j for j in range(12) if j not in selected];z=sum(1<<j for j in rep)
        for H in h8:
            words={sum((x>>i&1)<<j for i,j in enumerate(outside)) for x in H}
            others.add(frozenset(words|{x^z for x in words}))
    assert len(others)==14850 and not codes&others
    for family in (codes,others):
        for C in family:assert len(C)==32 and all(x.bit_count()%4==0 for x in C) and 4095 in C
    assert len(codes)+len(others)==5*9*17*33
    assert sum((-1)**(x.bit_count()//2) for x in range(4096) if x.bit_count()%2==0)==-64
    return {'pair_codes':len(codes),'h8_plus_repetition':len(others),'total':len(codes)+len(others),'coverage':'minus-type orthogonal ten-space maximal singular count'}

def main():
    results=[verify(kind,a) for kind,a in [('plane',1),('plane',4),('four',1),('four',4),('four',12),('chain',1)]]
    data={'round':12,'passed':True,'producer_imported':False,'conda_environment':os.environ['CONDA_DEFAULT_ENV'],'proof_sha256':hashlib.sha256((OUT/'index_four_certificate.tex').read_bytes()).hexdigest(),'verifier_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'refinements':results,'short_codes':short_codes(),'KILL':False,'scope':'Complete independent finite recomputation; the universal phase and lattice arguments are written proofs.'}
    (OUT/'refinement_verification.json').write_text(json.dumps(data,indent=2)+'\n');print(json.dumps(data,indent=2))

if __name__=='__main__':main()
