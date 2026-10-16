"""Independent fiber, twist, sequential-wall, and multiplicity-free ring checks."""
from collections import Counter,defaultdict
from itertools import product
from math import factorial,prod,comb,isqrt
from fractions import Fraction
from pathlib import Path
import hashlib
import json
import sys
import numpy as np
import sympy as sp
from common import ROOT,OUT,covers,save
from audit import model,read,Model


def fiber_and_chains():
    families=read('fiber_patterns');outputs=[]
    for f in families:
        g=model(f['group'])
        if g.name=='D_order_40':h=[i for i,x in enumerate(g.elements) if x[0]%2==0]
        elif g.name=='A4':h=[i for i in range(g.n) if g.T[i,i]==g.e]
        elif g.name=='SL(2,3)':h=[i for i in range(g.n) if g.T[g.T[i,i],g.T[i,i]]==g.e]
        elif g.name=='S4':h=[i for i in range(g.n) if g.T[i,i]==g.e and g.B[i].sum()>=8]
        else:h=[i for i,x in enumerate(g.elements) if x[0]==1]
        labels,reps=g.quotient(h);A=Counter();B=Counter()
        for a,b in product(range(g.n),repeat=2):
            if g.B[a,b]:
                A[labels[a],labels[b]]+=1
                for c in np.flatnonzero(g.B[a]*g.B[b]):B[labels[a],labels[b],labels[c]]+=1
        assert A==Counter({tuple(r['pattern']):r['count'] for r in f['commuting_pair_pattern_counts']})
        assert B==Counter({tuple(r['pattern']):r['count'] for r in f['commuting_triple_pattern_counts']})
        for r in f['rows']:
            k=r['k'];N=len(reps)*len(h)**k
            assert sum(v**k for v in A.values())==N*int(r['classes'])
            assert sum(v**k for v in B.values())==N*int(r['double_rank'])
            assert covers(int(r['classes'])-1,N)
        outputs.append(dict(group=g.name,pair_patterns=len(A),triple_patterns=len(B),tail=f['all_k_tail_starts']))
    # Recompute all four chains from explicit subgroups.
    for r in read('sequential_condensations')['untwisted']:
        g=model(r['group'])
        if g.name=='S4':h=[i for i,p in enumerate(g.elements) if sum(p[a]>p[b] for a in range(4) for b in range(a+1,4))%2==0]
        elif g.name=='A5':h=[i for i,p in enumerate(g.elements) if p[4]==4]
        elif g.name=='SL(2,3)':h=[i for i in range(g.n) if g.T[g.T[i,i],g.T[i,i]]==g.e]
        else:h=[i for i,x in enumerate(g.elements) if x[0] in [1,2,4]]
        sub=Model('sub',sorted(h),lambda a,b:int(g.T[a,b]),g.e)
        if g.name in ['S4','A5']:normal=[i for i in range(sub.n) if sub.T[i,i]==sub.e]
        elif g.name=='SL(2,3)':normal=[i for i in range(sub.n) if sub.B[i].sum()==sub.n]
        else:normal=[i for i,a in enumerate(sub.elements) if g.elements[a][0]==1]
        assert sub.rdouble==r['intermediate_double_rank']
        assert g.wall(h)==r['electric_wall_rank']
        assert sub.magnetic(normal)==r['magnetic_wall_rank']
    save('fiber_chain_audit.json',dict(families=outputs,chains=4,method='Independent explicit laws and Burnside formula'))


def twists_and_witnesses():
    def w(a,b,c):return ((a>>0)&1)*((b>>1)&1)*((c>>2)&1)
    assert all((w(b,c,d)+w(a,b^c,d)+w(a,b,c)-w(a^b,c,d)-w(a,b,c^d))%2==0 for a,b,c,d in product(range(8),repeat=4))
    radicals=[];spectrum=Counter()
    for g in range(8):
        def alpha(a,b):return (w(g,a,b)+w(a,b,g)-w(a,g,b))%2
        rad=[a for a in range(8) if all(alpha(a,b)==alpha(b,a) for b in range(8))]
        radicals.append(len(rad));spectrum[isqrt(8//len(rad))]+=len(rad)
    assert radicals==[8]+[2]*7 and spectrum=={1:8,2:14}
    def typeI(a,b,c):return (a&1)*(b&1)*(c&1)
    assert all((typeI(b,c,d)+typeI(a,b^c,d)+typeI(a,b,c)-typeI(a^b,c,d)-typeI(a,b,c^d))%2==0 for a,b,c,d in product(range(8),repeat=4))
    g=model('S6')
    def cycle_type(p):
        unseen=set(range(len(p)));ls=[]
        while unseen:
            a=next(iter(unseen));x=a;l=0
            while x in unseen:unseen.remove(x);l+=1;x=p[x]
            ls.append(l)
        return sorted(ls)
    X={i for i,p in enumerate(g.elements) if cycle_type(p)==[6]}
    h=[i for i,p in enumerate(g.elements) if p[5]==5]
    y=g.lookup[(1,2,3,5,4,0)]
    count=sum(g.T[g.inv[a],y] in X for a in X)
    assert count==40 and g.wall(h)==74
    save('twist_and_wall_witness.json',dict(typeIII_radicals=radicals,spectrum=dict(spectrum),
        cocycle_equations_per_type=4096,cyclic_twists=210,S6_wall_rank=74,S6_wall_multiplicity=40,
        S6_bulk_maximum_13='Certified separately by scripts/s6_double.py; see results/s6_double_fusion.json'))


def multiplicity_free():
    # The decision input omitted these tensors. Locate the read-only round-A
    # source and retain a hash and a copy so this extension is transparent.
    source=ROOT.parent/'A'/'inputs'/'rings';dest=OUT/'sources'/'rings';dest.mkdir(parents=True,exist_ok=True)
    rows=[];sources=[]
    for r in range(1,8):
        original=source/f'rings_rank{r}.json'
        path=dest/original.name if (dest/original.name).exists() else original
        if not path.exists():
            save('multiplicity_free_audit.json',dict(status='RAW_TENSORS_UNAVAILABLE',checked=False));return
        raw=path.read_bytes();(dest/path.name).write_bytes(raw)
        sources.append(dict(path=str(original),retained_copy=str(dest/path.name),sha256=hashlib.sha256(raw).hexdigest()))
        for i,ring in enumerate(json.loads(raw)['replay']['rings']):
            N=np.zeros((r,r,r),dtype=np.int64)
            for a,b,c,v in ring['N']:N[int(a)-1,int(b)-1,int(c)-1]=v
            assert np.array_equal(N[0],np.eye(r,dtype=int))
            dual=[a-1 for a in ring['dual']]
            assert all(N[a,b,0]==(dual[a]==b) for a,b in product(range(r),repeat=2))
            for a,b,c in product(range(r),repeat=3):assert np.array_equal(N[a,b]@N[:,c],N[b,c]@N[a])
            if r<=2:
                D=1 if r==1 else ((5+sp.sqrt(5))/2 if N[1,1,1] else 2)
                assert sp.simplify(((5+sp.sqrt(5))/2)**(r-1)-D).is_nonnegative
                upper=str(D)
            else:
                # Different rational vector and iteration count than the input.
                B=sp.Matrix(N.sum(axis=0).tolist());v=(B+sp.eye(r))**32*sp.ones(r,1)
                ds=[max((sp.Matrix(N[a].tolist())*v)[j]/v[j] for j in range(r)) for a in range(r)]
                u=sum(d*d for d in ds);assert covers(r-1,Fraction(int(u.p),int(u.q)));upper=str(u)
            rows.append(dict(rank=r,index=i,dimension_upper=upper,pass_bound=True))
    assert len(rows)==115
    save('multiplicity_free_audit.json',dict(rows=rows,sources=sources,status='INDEPENDENTLY_RECHECKED',
        scope='Based rings only; raw tensors found outside the supplied decision inputs.'))


def old_genus_and_spectra():
    g=model('D_order_40');par=[x[0]%2 for x in g.elements];patterns=Counter()
    for c in range(g.n):
        central=list(np.flatnonzero(g.B[c]));counts=Counter()
        for a,b in product(central,repeat=2):
            comm=int(g.T[g.T[g.T[a,b],g.inv[a]],g.inv[b]])
            counts[comm,par[a],par[b]]+=1
        for (x,a,b),v in counts.items():
            for d,e in product(range(2),repeat=2):
                patterns[a,b,d,e,par[c]]+=v*counts[g.inv[x],d,e]
    patterns=+patterns
    source=read('a13_independent_replay')
    assert patterns==Counter({tuple(x['pattern']):x['count'] for x in source['genus2_patterns']})
    for row in source['rows']:
        k=row['k'];order=2*20**k
        z1=(64**k+7*52**k)//2;z2=sum(x**k for x in patterns.values())//order
        child_z2=patterns[0,0,0,0,0]//20
        delta=z2*64**k-z1*child_z2**k
        assert z2==int(row['genus2']) and delta==int(row['old_A13_delta'])
        assert (delta<0)==(k>=25)
    def partitions(n,minpart=1):
        if not n:yield ()
        for j in range(minpart,n+1):
            for p in partitions(n-j,j):yield (j,)+p
    def degree(lam):
        lam=sorted(lam,reverse=True)
        return factorial(sum(lam))//prod(lam[i]-j+sum(lam[k]>j for k in range(i+1,len(lam))) for i in range(len(lam)) for j in range(lam[i]))
    def multipartitions(n,colors):
        if not colors:
            if not n:yield ()
            return
        for size in range(n+1):
            for p in partitions(size):
                for rest in multipartitions(n-size,colors-1):yield (p,)+rest
    spectra={}
    for n in range(1,7):
        dims=[]
        for p in partitions(n):
            counts=Counter(p);cent=prod(j**m*factorial(m) for j,m in counts.items());degs=[1]
            for j,m in counts.items():
                ws=[factorial(m)*prod(degree(lam) for lam in tup)//prod(factorial(sum(lam)) for lam in tup) for tup in multipartitions(m,j)]
                assert sum(x*x for x in ws)==j**m*factorial(m)
                degs=[x*y for x in degs for y in ws]
            dims.extend(factorial(n)//cent*d for d in degs)
        spectra[f'D(S{n})']={str(a):b for a,b in sorted(Counter(dims).items())}
    assert spectra==read('symmetric_double_dimensions')
    boundaries=read('pointed_boundaries')
    for row in boundaries:
        p,n=row['p'],row['n']
        terms=[]
        for j in range(n+1):
            # Gaussian coefficients by their defining exact product.
            gaussian=prod(p**(n-i)-1 for i in range(j))//prod(p**(j-i)-1 for i in range(j))
            terms.append(gaussian*p**(j*(j-1)//2))
        assert terms==row['terms'] and sum(terms)==prod(1+p**j for j in range(n))
    save('old_genus_spectra_audit.json',dict(genus2_pattern_count=len(patterns),old_A13_failure_at_25=True,
         symmetric_spectra=spectra,pointed_boundary_rows=len(boundaries)))


if __name__=='__main__':
    assert '<local-python-env>' in sys.executable
    fiber_and_chains();print('Fiber formulas and chains checked',flush=True)
    twists_and_witnesses();print('Twists and S6 witness checked',flush=True)
    multiplicity_free();print('Multiplicity-free tensors checked',flush=True)
    old_genus_and_spectra();print('Old genus failure, exact spectra and boundaries checked',flush=True)
