"""Reconstruct the missing final A3^8 component certificate independently.

Uses necessary parity/commutator equations, scalar Witt bounds, central
saturation, and the full quadratic derivative replacement for rank-one images.
The D6^4 central-neighbor exclusion remains an explicitly named prerequisite.
"""
from common import *
from itertools import product
from collections import Counter
from functools import lru_cache

def main():
    block=[[2,1,1,1],[3,2,1,3],[3,3,2,1],[3,1,3,2]]
    generators=[tuple([int(i==j) for j in range(4)]+block[i]) for i in range(4)]
    C={tuple(sum(a*g[j] for a,g in zip(coeff,generators))%4 for j in range(8))
       for coeff in product(range(4),repeat=4)}
    assert len(C)==256
    assert min(sum(0 if a==0 else 4 if a==2 else 3 for a in c) for c in C if any(c))==16
    H={sum((a%2)<<i for i,a in enumerate(c)) for c in C};hb=basis(H)
    assert len(H)==16 and all(not parity(a&b) for a in H for b in H)
    affinebasis=basis([255]+list(hb))
    linear=[];seen=basis([255])
    for h in hb:
        if len(basis([255]+linear+[h]))>1+len(linear):linear.append(h)
    assert len(linear)==3
    labels=[sum(((v>>i)&1)<<j for j,v in enumerate(linear)) for i in range(8)]
    assert set(labels)==set(range(8))
    ix={x:i for i,x in enumerate(labels)}
    pg=[]
    for k in range(3):pg.append(tuple(ix[x^(1<<k)] for x in labels))
    for i in range(3):
        for j in range(i+1,3):pg.append(tuple(ix[x^(((x>>j)&1)<<i)] for x in labels))
    P=permutation_closure(pg,8);assert len(P)==64
    lifts=[]
    for p in P:
        for sign in product([1,-1],repeat=8):
            def act(c):
                out=[0]*8
                for i,a in enumerate(c):out[p[i]]=sign[i]*a%4
                return tuple(out)
            if any(act(g) not in C for g in generators):continue
            q=[0]*16
            for i in range(8):q[i]=p[i]+(8 if sign[i]<0 else 0);q[i+8]=p[i]+(0 if sign[i]<0 else 8)
            lifts.append(tuple(q))
    identity=tuple(range(16));G=[identity]+sorted(set(lifts)-{identity})
    assert len(G)==128
    subgroups=elementary_subgroups(G)
    assert Counter(len(gs) for _,gs in subgroups)=={0:1,1:35,2:89,3:34,4:2}
    cocodes=sorted(span(basis(reduce(1<<i,hb) for i in range(8))))
    profiles=[(2,0,0),(3,0,1),(3,2,0),(4,4,0)] # dim, polar rank, square parity

    @lru_cache(None)
    def bounds(masks,K,rank,forbidden):
        n=len(masks)
        checks=basis(sum(parity(h&m)<<j for j,m in enumerate(masks)) for h in hb)
        checkswords=span(checks)
        centralrow=sum(parity(K&m)<<j for j,m in enumerate(masks)) if K else 0
        worst=-1;worst_profile=None;tuples=0
        for pp in product(range(4),repeat=n):
            p=[profiles[i] for i in pp];active=[j for j,v in enumerate(p) if v[1]]
            tor=[j for j,v in enumerate(p) if v[2]]
            cchecks=basis(sum(((h>>j)&1)<<i for i,j in enumerate(active)) for h in checks)
            forms=[reduce(1<<i,cchecks) for i in range(len(active))]
            if 0 in forms:continue # local projections must be surjective
            lchecks=basis(sum(((h>>j)&1)<<i for i,j in enumerate(tor)) for h in list(checks)+[centralrow])
            if any(reduce(1<<i,lchecks)==0 for i in range(len(tor))):continue
            dimparity=len(tor)-len(lchecks)
            R=sum(v[0] for v in p)-len(lchecks)
            scalar=R-max(sum(p[j][1]//2 for j in range(n) if h>>j&1) for h in checkswords)
            commonrad=sum(v[0]-v[1] for v in p)-len(lchecks)
            chosen=[];cost=0
            for form,j in sorted(zip(forms,active),key=lambda a:p[a[1]][1]):
                if len(basis(chosen+[form]))>len(chosen):chosen.append(form);cost+=p[j][1]//2
            k=int(bool(K))
            upper=rank+min(k+scalar,k+commonrad+2*cost,12+cost,15,k+11+dimparity)
            if rank==1 and upper>15:
                for z in forbidden:
                    zrow=sum(parity(z&m)<<i for i,m in enumerate(masks))
                    restriction=sum(((zrow>>j)&1)<<i for i,j in enumerate(tor))
                    if reduce(restriction,lchecks)==0:
                        upper=15;break
            tuples+=1
            if upper>worst:worst=upper;worst_profile=pp
        return worst,worst_profile,tuples

    rows=[]
    for _,gs in subgroups:
        if not gs:rows.append({'rank':0,'bound':15,'reason':'connected sign-code bound'});continue
        perms=[tuple(G[g][i]%8 for i in range(8)) for g in gs]
        oo=orbits(perms,8);masks=tuple(sum(1<<i for i in o) for o in oo)
        fixed=[d for d in cocodes if all(reduce(permute(d,p)^d,hb)==0 for p in perms)]
        allowed=[0]+[d for d in fixed if parity(d)]
        forbidden=tuple(d for d in fixed if d and not parity(d))
        tests=[]
        for K in allowed:
            ub,prof,tuples=bounds(masks,K,len(gs),forbidden)
            assert ub<=15,(gs,masks,K,ub,prof)
            tests.append({'central_representative':K,'bound':ub,'maximizer':prof,'feasible_profile_tuples':tuples})
        rows.append({'rank':len(gs),'generators':gs,'orbits':oo,'central_alternatives':tests,'bound':max(t['bound'] for t in tests)})
    save('a3_dependency.json',{'octacode_generators':generators,'cover_order':128,'actual_images':len(rows),
                             'all_image_bounds':rows,'max_bound':max(r['bound'] for r in rows),
                             'dependency':'D6^4 central neighbors; connected code bound; full quadratic anomaly derivative'})
    print('A3: independently rebuilt all 161 images and final bound 15; D6^4 dependency explicit.',flush=True)

if __name__=='__main__':main()
