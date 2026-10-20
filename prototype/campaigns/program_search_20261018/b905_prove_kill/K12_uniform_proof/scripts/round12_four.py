"""Explore the two determinant-four sides after both are refined."""
import os
import itertools as it
import json
from pathlib import Path
from collections import Counter
from functools import reduce,lru_cache
import round12_binary as f

V=range(16);c=4;d=8;a=int(os.environ.get('ROUND12_FOUR_A','1'))
sp=f.spaces
ps=[K for K in sp if d in f.span(K) and c not in f.span(K)]
qs=[K for K in sp if c in f.span(K) and d not in f.span(K)]
pp=[(K,L) for K in ps for L in ps if f.span(K)&f.span(L)=={0,d}]
qq=[(K,L) for K in qs for L in qs if f.span(K)&f.span(L)=={0,c}]
todo={p+q for p in pp for q in qq}
gs=[g for g in it.permutations(range(1,16),4) if len(f.span(g))==16 and f.change(g,a)==a and {f.change(g,c),f.change(g,d)}=={c,d}]
reps=[]
while todo:
    ks=min(todo);orb=set()
    for g in gs:
        k=tuple(f.basis(f.change(g,x) for x in K) for K in ks)
        if f.change(g,c)==d:k=k[2:]+k[:2]
        for p in (k[:2],tuple(reversed(k[:2]))):
            for q in (k[2:],tuple(reversed(k[2:]))):orb.add(p+q)
    assert orb<=todo
    reps.append((ks,len(orb)));todo-=orb

@lru_cache(None)
def geometry(Ks):
    Rs=[f.basis(x for x in V if all(not f.parity(x&k) for k in K)) for K in Ks]
    ds=list(map(len,Rs));offsets=list(it.accumulate((0,)+tuple(ds)))[:-1];n=sum(ds)
    Y=f.basis(x for x in range(1<<n) if reduce(int.__xor__,(Rs[i][j] for i in range(4) for j in range(ds[i]) if x>>(offsets[i]+j)&1),0)==0)
    mats=[f.sym(s) for s in ds];units=[]
    for i in range(4):
        for j in range(ds[i]*(ds[i]+1)//2):units.append(tuple(mats[k][1<<j if k==i else 0] for k in range(4)))
    def ev(A,u,v):return sum(f.parity(f.dotmap(A[i],u>>offsets[i]&((1<<ds[i])-1))&(v>>offsets[i])) for i in range(4))%2
    equations=[sum(ev(A,u,v)<<j for j,A in enumerate(units)) for i,u in enumerate(Y) for v in Y[i:]]
    sol=f.nullspace_fast(f.basis(equations),len(units));out=[];cut=[]
    for code in sorted(f.span(sol)):
        A=[];off=0
        for s,ms in zip(ds,mats):
            w=s*(s+1)//2;A.append(ms[code>>off&((1<<w)-1)]);off+=w
        A=tuple(A);out.append(A)
        cut.append(len(f.basis(sum(f.dotmap(Ai,u>>o&((1<<s)-1))<<o for Ai,s,o in zip(A,ds,offsets)) for u in Y)))
    return Rs,ds,out,cut

@lru_cache(None)
def legal_local(A,H,Q,aa):
    if any(f.mul(f.mul(A,H),A)):return False
    if len(f.basis(A))%2 and aa in f.span(A):return False
    diag=sum((A[i]>>i&1)<<i for i in range(len(A)))
    return all(Q[f.dotmap(A,u)]==2*f.parity(diag&u) for u in range(1<<len(A)))

def main():
    print('characteristic',a,'quadruples',len(pp)*len(qq),'orbits',len(reps),flush=True)
    records=[]
    for ks,osize in reps:
        Rs,ds,matrices,cuts=geometry(ks);lookup={A:i for i,A in enumerate(matrices)};aa=[f.dotmap(R,a) for R in Rs]
        expanded=[{tuple(Q[f.dotmap(R,x)] for x in V):(H,Q) for H,Q in f.norms(s,p)} for s,p,R in zip(ds,aa,Rs)]
        halves=[]
        for first in (0,2):
            sums={}
            for x,F in expanded[first].items():
                for y,G in expanded[first+1].items():sums.setdefault(tuple((xx+yy)%4 for xx,yy in zip(x,y)),[]).append((F,G))
            halves.append(sums)
        hist=Counter();examples={};nc=0
        for norm,firsts in halves[0].items():
          for F01 in firsts:
           for F23 in halves[1].get(tuple(-x%4 for x in norm),[]):
            forms=F01+F23;nc+=1;Hs=[F[0] for F in forms]
            legal=[i for i,A in enumerate(matrices) if cuts[i]<=2 and all(legal_local(Ai,H,Q,p) for Ai,(H,Q),p in zip(A,forms,aa))]
            prod={}
            for i in legal:
             for j in legal:
                p=[f.mul(f.mul(A,H),B) for A,H,B in zip(matrices[i],Hs,matrices[j])]
                if p!=[f.mul(f.mul(B,H),A) for A,H,B in zip(matrices[i],Hs,matrices[j])]:continue
                product=tuple(tuple(x^y^z for x,y,z in zip(A,B,P)) for A,B,P in zip(matrices[i],matrices[j],p))
                if product in lookup and lookup[product] in legal:prod[i,j]=lookup[product]
            groups={frozenset((0,))};queue=list(groups)
            while queue:
                G=queue.pop()
                for i in set(legal)-G:
                    vals=[prod.get((i,j),-1) for j in G]
                    if -1 in vals:continue
                    GG=G|frozenset(vals)
                    if GG not in groups:groups.add(GG);queue.append(GG)
            for G in groups:
                q=len(G).bit_length()-1;W=[f.span(r for i in G for r in matrices[i][j]) for j in range(4)]
                D=f.span(x for x in V if all(f.dotmap(R,x) in w for R,w in zip(Rs,W)))
                sizes=tuple(len(w).bit_length()-1 for w in W);chars=tuple(p in w for p,w in zip(aa,W));dd=len(D).bit_length()-1
                key=str((q,dd,sum(sizes),all(chars)))
                hist[key]+=1
                if key not in examples:examples[key]={'Q':[F[1] for F in forms],'matrices':[matrices[i] for i in G],'support_sizes':sizes,'characteristic_contained':chars}
        record={'kernels':ks,'orbit_size':osize,'matrix_space_dim':len(matrices).bit_length()-1,'norm_cases':nc,'histogram':dict(hist),'examples':examples};records.append(record)
        print(json.dumps({k:v for k,v in record.items() if k!='examples'}),flush=True)
    Path(f'results/round12/four_a{a}.json').write_text(json.dumps(records,indent=2)+'\n')

if __name__=='__main__':main()
