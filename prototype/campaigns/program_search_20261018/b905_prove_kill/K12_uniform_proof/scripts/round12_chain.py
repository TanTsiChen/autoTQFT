"""Odd index-four (1,16), followed by two index-two refinements."""
import itertools as it
import json
from pathlib import Path
from collections import Counter
from functools import lru_cache
import round12_binary as f
from round12_four import geometry

V=range(16);a=1;c=4;d=8;I=f.span((c,d))
middle=[K for K in f.spaces if f.span(K)&I=={0,d}]
last=[K for K in f.spaces if d not in f.span(K)]
tuples=[]
for K in middle:
 for L in last:
  for M in last:
   inter=f.span(L)&f.span(M)
   if inter&I=={0} and inter&f.span(K)=={0}:tuples.append((f.basis((c,d)),K,L,M))
gs=[g for g in it.permutations(range(1,16),4) if len(f.span(g))==16 and g[0]==1 and f.change(g,d)==d and f.span(f.change(g,v) for v in I)==I]
todo=set(tuples);reps=[]
while todo:
    ks=min(todo);orb=set()
    for g in gs:
        k=tuple(f.basis(f.change(g,x) for x in K) for K in ks)
        orb.add(k);orb.add(k[:2]+tuple(reversed(k[2:])))
    assert orb<=todo
    reps.append((ks,len(orb)));todo-=orb

@lru_cache(None)
def norms(n,aa,allow2):
    out=[]
    for H in f.sym(n):
        if any((H[i]>>i&1)!=f.parity(H[i]&aa) for i in range(n)):continue
        for b in range(1<<n):
            qq=[(H[i]>>i&1)+2*(b>>i&1) for i in range(n)]
            Q=tuple((sum(qq[i]*(x>>i&1) for i in range(n))+2*sum((H[i]>>j&1)*(x>>i&1)*(x>>j&1) for i in range(n) for j in range(i+1,n)))%4 for x in range(1<<n))
            if Q[aa] not in ((0,2) if allow2 else (0,)):continue
            out.append((H,Q))
    return out
@lru_cache(None)
def legal_local(A,H,Q,aa,even_negative):
    if any(f.mul(f.mul(A,H),A)):return False
    if even_negative and len(f.basis(A))%2 and aa in f.span(A):return False
    diag=sum((A[i]>>i&1)<<i for i in range(len(A)))
    return all(Q[f.dotmap(A,u)]==2*f.parity(diag&u) for u in range(1<<len(A)))

def main():
    print('kernel tuples',len(tuples),'orbits',len(reps),flush=True);records=[]
    for ks,osize in reps:
        Rs,ds,matrices,cuts=geometry(ks);lookup={A:i for i,A in enumerate(matrices)};aa=[f.dotmap(R,a) for R in Rs]
        expanded=[{tuple(Q[f.dotmap(R,x)] for x in V):(H,Q) for H,Q in norms(s,p,i>=2)} for i,(s,p,R) in enumerate(zip(ds,aa,Rs))]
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
            legal=[]
            for i,A in enumerate(matrices):
                if cuts[i]>2 or not all(legal_local(Ai,H,Q,p,j<2) for j,(Ai,(H,Q),p) in enumerate(zip(A,forms,aa))):continue
                if aa[2] in f.span(A[2]) and aa[3] in f.span(A[3]) and (len(f.basis(A[2]))+len(f.basis(A[3])))%2:continue
                legal.append(i)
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
    Path('results/round12/chain.json').write_text(json.dumps(records,indent=2)+'\n')

if __name__=='__main__':main()
