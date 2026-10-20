"""Exact three-leaf lemma for defect-four index-eight cuts.

This is a finite matrix certificate, not a search for lattice VOA actions.
Run separately with --characteristic 1 and 2; the verifier checks both.
"""
import argparse
import hashlib
import itertools as it
import json
import os
from collections import Counter
from pathlib import Path
assert os.environ.get('CONDA_DEFAULT_ENV') == 'instrMCPdev'

def parity(x): return x.bit_count() & 1
def span(rows):
    out = {0}
    for r in rows: out |= {x ^ r for x in list(out)}
    return out
def basis(rows):
    p = {}
    for v in rows:
        for i in sorted(p, reverse=True):
            if v >> i & 1: v ^= p[i]
        if v:
            i = v.bit_length() - 1
            for j in p:
                if p[j] >> i & 1: p[j] ^= v
            p[i] = v
    return tuple(p[i] for i in sorted(p, reverse=True))
def dotmap(rows, x): return sum(parity(r & x) << i for i, r in enumerate(rows))
def transpose(rows, n): return tuple(sum((r >> j & 1) << i for i, r in enumerate(rows)) for j in range(n))
def mul(A, B):
    return tuple(__import__('functools').reduce(int.__xor__, (B[j] for j in range(len(B)) if r >> j & 1), 0) for r in A)
def sym(n):
    pairs = list(it.combinations_with_replacement(range(n), 2))
    return [tuple(sum(((v >> pairs.index((min(i,j),max(i,j)))) & 1) << j for j in range(n)) for i in range(n)) for v in range(1 << len(pairs))]
def nullspace(eqs,n):
    piv=basis(eqs)
    return basis(x for x in range(1<<n) if all(not parity(x&r) for r in piv)) if n<16 else nullspace_fast(piv,n)
def nullspace_fast(piv,n):
    ps={v.bit_length()-1:v for v in piv}
    out=[]
    for j in range(n):
        if j in ps: continue
        x=1<<j
        for k,r in sorted(ps.items()):
            if parity(x&r): x^=1<<k
        out.append(x)
    return basis(out)

parser=argparse.ArgumentParser()
parser.add_argument('--characteristic',type=int,choices=(1,2),required=True)
args=parser.parse_args()
V=range(16); a=args.characteristic; c=2
GENERAL=True
spaces={basis(s) for d in range(5) for s in it.combinations(range(1,16),d) if len(span(s))==1<<d}
ks=sorted(K for K in spaces if (2 not in span(K) if GENERAL else span(K)&{1,2,3}==set()))
pairs=[(K,L) for K in ks for L in ks if span(K)&span(L)=={0}]
changes=([(1,2,x,y) for x in V for y in V if len(span((1,2,x,y)))==16] if a==1 else [(w,2,x,y) for w in V for x in V for y in V if len(span((w,2,x,y)))==16])
def change(g,x): return __import__('functools').reduce(int.__xor__,(g[j] for j in range(4) if x>>j&1),0)
todo=set(pairs); reps=[]
while todo:
    K,L=min(todo)
    orbit={(basis(change(g,x) for x in K),basis(change(g,x) for x in L)) for g in changes}
    assert orbit<=todo
    reps.append((K,L,len(orbit)))
    todo-=orbit

def geometry(Ks):
    Rs=[basis(x for x in V if all(not parity(x&k) for k in K)) for K in Ks]
    ds=[len(R) for R in Rs]; offsets=[0,ds[0],ds[0]+ds[1]]; d=sum(ds)
    Y=basis(x for x in range(1<<d) if __import__('functools').reduce(int.__xor__,(Rs[i][j] for i in range(3) for j in range(ds[i]) if x>>(offsets[i]+j)&1),0)==0)
    localm=[sym(n) for n in ds]
    units=[]
    for i in range(3):
        for k in range(ds[i]*(ds[i]+1)//2):
            units.append(tuple(localm[j][(1<<k) if j==i else 0] for j in range(3)))
    def evaluate(A,u,v):
        return sum(parity(dotmap(A[i],(u>>offsets[i])&((1<<ds[i])-1)) & (v>>offsets[i])) for i in range(3))&1
    eqs=[sum(evaluate(A,u,v)<<k for k,A in enumerate(units)) for i,u in enumerate(Y) for v in Y[i:]]
    solbasis=nullspace_fast(basis(eqs),len(units))
    def unpack(x):
        out=[]; off=0
        for n,ms in zip(ds,localm):
            size=n*(n+1)//2;out.append(ms[(x>>off)&((1<<size)-1)]);off+=size
        return tuple(out)
    matrices=[unpack(x) for x in sorted(span(solbasis))]
    ranks=[sum(len(basis(Ai)) for Ai in A) for A in matrices]
    cuts=[]
    for A in matrices:
        images=[sum(dotmap(A[i],(u>>offsets[i])&((1<<ds[i])-1))<<offsets[i] for i in range(3)) for u in Y]
        cuts.append(len(basis(images)))
    return Rs,ds,matrices,cuts

def norms(n,aa,cc=None):
    out=[]
    for H in sym(n):
        if any(((H[i]>>i)&1)!=parity(H[i]&aa) for i in range(n)):continue
        for b in range(1<<n):
            qs=[((H[i]>>i)&1)+2*((b>>i)&1) for i in range(n)]
            Q=tuple((sum(qs[i]*(x>>i&1) for i in range(n))+2*sum((H[i]>>j&1)*(x>>i&1)*(x>>j&1) for i in range(n) for j in range(i+1,n)))%4 for x in range(1<<n))
            if Q[aa] or (cc is not None and Q[cc]!=2):continue
            out.append((H,Q))
    return out

def main():
    print('kernel pairs',len(pairs),'orbits',len(reps),flush=True)
    records=[]
    for K,L,orbit in reps:
        Rs,ds,matrices,cuts=geometry(((c,),K,L))
        ids={A:i for i,A in enumerate(matrices)}
        aa=[dotmap(R,a) for R in Rs];cc=[dotmap(R,c) for R in Rs]
        internal=tuple(tuple(v if v>>j&1 else 0 for j in range(n)) for v,n in zip(cc,ds))
        eps=ids[internal]
        ns=[norms(n,av,cv if i and not GENERAL else None) for i,(n,av,cv) in enumerate(zip(ds,aa,cc))]
        expanded=[{tuple(Q[dotmap(R,x)] for x in V):(H,Q) for H,Q in ni} for R,ni in zip(Rs,ns)]
        hist=Counter();examples={};nc=0;cases=[]
        for q0,n0 in expanded[0].items():
          for q1,n1 in expanded[1].items():
            q2=tuple((-u-v)%4 for u,v in zip(q0,q1))
            if q2 not in expanded[2]:continue
            nc+=1;forms=(n0,n1,expanded[2][q2]);Hs=[f[0] for f in forms]
            legal=[]
            for z,A in enumerate(matrices):
                if cuts[z]>=4:continue
                okay=True
                for Ai,(H,Q),p in zip(A,forms,aa):
                    if any(mul(mul(Ai,H),Ai)):okay=False;break
                    if len(basis(Ai))%2 and p in span(Ai):okay=False;break
                    if any(Q[dotmap(Ai,u)]!=2*parity(sum((Ai[i]>>i&1)<<i for i in range(len(Ai)))&u) for u in range(1<<len(Ai))):okay=False;break
                if okay:legal.append(z)
            if not GENERAL: assert eps in legal
            prod={}
            for i in legal:
              for j in legal:
                p=[mul(mul(Ai,H),Aj) for Ai,H,Aj in zip(matrices[i],Hs,matrices[j])]
                if p!=[mul(mul(Aj,H),Ai) for Ai,H,Aj in zip(matrices[i],Hs,matrices[j])]:continue
                A=tuple(tuple(x^y^z for x,y,z in zip(Ai,Aj,Pi)) for Ai,Aj,Pi in zip(matrices[i],matrices[j],p))
                if A in ids and ids[A] in legal:prod[i,j]=ids[A]
            groups={frozenset((0,)) if GENERAL else frozenset((0,eps))};queue=list(groups)
            while queue:
                G=queue.pop()
                for z in set(legal)-G:
                    vals=[prod.get((z,x),-1) for x in G]
                    if -1 in vals:continue
                    GG=G|frozenset(vals)
                    if GG not in groups:groups.add(GG);queue.append(GG)
            for G in groups:
                q=len(G).bit_length()-1
                support=[basis(r for g in G for r in matrices[g][i]) for i in range(3)]
                D=basis(x for x in V if all(dotmap(R,x) in span(w) for R,w in zip(Rs,support)))
                typ=(q,tuple(len(w) for w in support),tuple(p in span(w) for p,w in zip(aa,support)),len(D),eps in G)
                hist[str(typ)]+=1
                if str(typ) not in examples:examples[str(typ)]={'Q':[list(f[1]) for f in forms],'matrices':[matrices[g] for g in G]}
                sw=sum(len(w) for w in support);ac=all(p in span(w) for p,w in zip(aa,support));d=len(D)
                assert q<=3
                assert q<=1 or (ac and sw<=(9 if q==2 else 7)) or (q==2 and ((d>=2 and sw<=4) or (d>=3 and sw<=6))) or (q==3 and d>=3 and sw<=6)
            cases.append({'norms':[list(f[1]) for f in forms], 'legal':legal, 'groups':sorted([sorted(g) for g in groups],key=lambda g:(len(g),g))})
        rec={'kernels':[list(K),list(L)],'orbit_size':orbit,'matrix_space_dimension':(len(matrices)).bit_length()-1,'norm_cases':nc,'histogram':dict(hist),'examples':examples,'matrices':matrices,'constraint_ranks':cuts,'cases':cases}
        records.append(rec)
        print(json.dumps({k:rec[k] for k in ('kernels','orbit_size','matrix_space_dimension','norm_cases')}),flush=True)
    root=Path(__file__).resolve().parents[1];out=root/'results/round12'
    proof=out/'index_eight_certificate.tex'
    payload={'round':12,'characteristic':a,'constraint':c,'kernel_pairs':len(pairs),'kernel_orbits':len(reps),'norm_cases':sum(r['norm_cases'] for r in records),'groups':sum(len(ca['groups']) for r in records for ca in r['cases']),'proof_sha256':hashlib.sha256(proof.read_bytes()).hexdigest(),'records':records,'KILL':False,'full_tuple_exclusion':False,'status_line':'tuples_closed=12/15'}
    (out/f'index_eight_a{a}.json').write_text(json.dumps(payload,separators=(',',':'))+'\n')

if __name__=='__main__':main()
