#!/usr/bin/env python
"""Exact witnesses for round B7. Run in conda environment instrMCPdev.

Group arithmetic and invariant comparisons use integers/Fractions. SymPy is
used for the small algebraic certificates. This is not an F-symbol solver or
an exhaustive SmallGroups census. See results/coverage.json.
"""
from __future__ import annotations

import hashlib
import itertools as it
import json
import math
from collections import Counter, deque
from fractions import Fraction
from pathlib import Path

import numpy as np
import sympy as sp

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results"
OUT.mkdir(exist_ok=True)


def save(name, data):
    (OUT / name).write_text(json.dumps(data, indent=2, sort_keys=True) + "\n")


class Group:
    def __init__(self, name, elements, multiply):
        self.name = name
        self.elements = list(elements)
        self.n = len(self.elements)
        ix = {x: i for i, x in enumerate(self.elements)}
        self.table = np.array([[ix[multiply(x, y)] for y in self.elements]
                               for x in self.elements], dtype=np.int32)
        ids = np.arange(self.n)
        identities = [i for i in range(self.n)
                      if np.array_equal(self.table[i], ids)
                      and np.array_equal(self.table[:, i], ids)]
        assert len(identities) == 1
        self.e = identities[0]
        self.inv = np.array([int(np.flatnonzero(row == self.e)[0])
                             for row in self.table])
        assert all(self.table[self.inv[x], x] == self.e for x in ids)
        self.conj = self.table[self.table, self.inv[:, None]]
        self.commuting = self.table == self.table.T
        self.orders = []
        for x in ids:
            y, o = self.e, 0
            while True:
                y = int(self.table[y, x]); o += 1
                if y == self.e:
                    break
                assert o <= self.n
            self.orders.append(o)
        self.reps = []
        remaining = set(map(int, ids))
        while remaining:
            x = min(remaining)
            self.reps.append(x)
            remaining.difference_update(map(int, self.conj[:, x]))

    def power(self, x, p):
        p %= self.orders[x]
        v = self.e
        for _ in range(p):
            v = int(self.table[v, x])
        return v

    def roots(self, p):
        return sum(p % o == 0 for o in self.orders)

    def double_dimensions(self):
        # Only the double rank is needed in the large corpus; no character
        # degrees are inferred from class sizes alone.
        rank = 0
        for x in self.reps:
            c = np.flatnonzero(self.commuting[x])
            pairs = int(self.commuting[np.ix_(c, c)].sum())
            assert pairs % len(c) == 0
            rank += pairs // len(c)
        return rank

    def torus_bundle(self, A, sectors=None):
        """A acts by columns: x -> x^a y^c, y -> x^b y^d.

        Return raw Hom count, then divide by |G| for DW. sectors is an
        optional homomorphism G -> C2, used to construct all-k fiber products.
        """
        a, b, c, d = map(int, A)
        assert a*d-b*c == 1
        powers = {p: [self.power(x, p) for x in range(self.n)]
                  for p in {a, b, c, d}}
        count = 0
        bins = Counter()
        for x, y in zip(*np.nonzero(self.commuting)):
            u = self.table[powers[a][x], powers[c][y]]
            v = self.table[powers[b][x], powers[d][y]]
            ts = np.flatnonzero((self.conj[:, x] == u)
                                & (self.conj[:, y] == v))
            count += len(ts)
            if sectors is not None:
                for t in ts:
                    bins[(sectors[x], sectors[y], sectors[t])] += 1
        assert count % self.n == 0
        return count, bins

    def seifert_star(self, b, arms):
        """Star surgery presentation: x_i^a_i h=1, h^b prod x_i=1,
        and [h,x_i]=1. Dynamic convolution, not floating-point RT.
        """
        count = 0
        for h in range(self.n):
            coeff = {self.e: 1}
            for a in arms:
                roots = [x for x in range(self.n) if self.commuting[h, x]
                         and self.power(x, a) == self.inv[h]]
                nxt = Counter()
                for u, n in coeff.items():
                    for x in roots:
                        nxt[int(self.table[u, x])] += n
                coeff = nxt
            count += coeff.get(self.power(h, -b), 0)
        return count

    def verify_associativity(self):
        # Exact table identity for every triple, vectorized one first input
        # at a time. This checks even the finite-field and quotient factories.
        for a in range(self.n):
            assert np.array_equal(self.table[self.table[a, :, None], :],
                                  self.table[a, self.table][:, None, :])


def abelian(factors):
    factors = tuple(factors)
    return Group(" x ".join(f"C{n}" for n in factors) or "1",
                 it.product(*(range(n) for n in factors)),
                 lambda x, y: tuple((a+b) % n for a, b, n in zip(x, y, factors)))


def dihedral(m):
    return Group(f"Dih({2*m})", it.product(range(m), range(2)),
                 lambda x, y: ((x[0]+(-1)**x[1]*y[0]) % m, (x[1]+y[1]) % 2))


def dicyclic(m):
    return Group(f"Dic({4*m})", it.product(range(2*m), range(2)),
                 lambda x, y: ((x[0]+(-1)**x[1]*y[0]+m*x[1]*y[1]) % (2*m),
                               (x[1]+y[1]) % 2))


def perm_sign(p):
    return (-1)**sum(p[i] > p[j] for i in range(len(p)) for j in range(i+1, len(p)))


def symmetric(n, alternating=False):
    ps = [p for p in it.permutations(range(n)) if not alternating or perm_sign(p) == 1]
    return Group(("A" if alternating else "S") + str(n), ps,
                 lambda x, y: tuple(x[y[i]] for i in range(n)))


def sl2(p, projective=False):
    def canon(x):
        return min(x, tuple(-a % p for a in x)) if projective else x
    els = sorted({canon(x) for x in it.product(range(p), repeat=4)
                  if (x[0]*x[3]-x[1]*x[2]) % p == 1})
    def mul(x, y):
        a,b,c,d=x; e,f,g,h=y
        return canon(((a*e+b*g)%p, (a*f+b*h)%p, (c*e+d*g)%p, (c*f+d*h)%p))
    return Group(f"{'PSL' if projective else 'SL'}(2,{p})", els, mul)


def affine(q):
    # Polynomial bases for F4, F8, F9; otherwise q is prime.
    spec = {4:(2,2,[1,1]), 8:(2,3,[1,1,0]), 9:(3,2,[1,0])}
    if q in spec:
        p,m,poly = spec[q]
    else:
        assert sp.isprime(q)
        p,m,poly=q,1,[0]
    def digits(a): return [(a//p**i)%p for i in range(m)]
    def add(a,b): return sum(((x+y)%p)*p**i for i,(x,y) in enumerate(zip(digits(a),digits(b))))
    def mul(a,b):
        aa,bb=digits(a),digits(b); c=[0]*(2*m-1)
        for i in range(m):
            for j in range(m): c[i+j]=(c[i+j]+aa[i]*bb[j])%p
        for j in range(2*m-2,m-1,-1):
            for i in range(m): c[j-m+i]=(c[j-m+i]-c[j]*poly[i])%p
        return sum(c[i]*p**i for i in range(m))
    assert all(len({mul(a,b) for b in range(q)}) == q for a in range(1,q))
    return Group(f"AGL(1,{q})", it.product(range(1,q),range(q)),
                 lambda x,y:(mul(x[0],y[0]), add(mul(x[0],y[1]),x[1])))


def frobenius(p, q, multiplier):
    assert pow(multiplier,q,p)==1
    assert all(pow(multiplier,j,p)!=1 for j in range(1,q))
    return Group(f"C{p}:C{q}", it.product(range(p),range(q)),
                 lambda x,y:((x[0]+pow(multiplier,x[1],p)*y[0])%p,(x[1]+y[1])%q))


def extraspecial(p,m):
    els = list(it.product(range(p),repeat=2*m+1))
    def mul(x,y):
        return tuple((x[i]+y[i])%p for i in range(2*m)) + (
            (x[-1]+y[-1]+sum(x[i]*y[m+i] for i in range(m)))%p,)
    return Group(f"Heis({p},{m})",els,mul)


def direct_product(g,h,name=None):
    return Group(name or f"({g.name}) x ({h.name})", it.product(range(g.n),range(h.n)),
                 lambda x,y:(int(g.table[x[0],y[0]]),int(h.table[x[1],y[1]])))


def quotient(g, normal):
    normal=set(normal)
    remaining=set(range(g.n)); cosets=[]; loc={}
    while remaining:
        x=min(remaining); coset=frozenset(int(g.table[x,n]) for n in normal)
        assert len(coset)==len(normal)
        for y in coset:loc[y]=len(cosets)
        cosets.append(coset); remaining-=coset
    for x in range(g.n):
        assert set(map(int,g.conj[x,list(normal)])) == normal
    reps=list(map(min,cosets))
    return Group(f"{g.name}/N{len(normal)}",range(len(cosets)),
                 lambda a,b:loc[int(g.table[reps[a],reps[b]])])


def integer_partitions(n,low=1):
    if n==0:yield ()
    for a in range(low,n+1):
        for rest in integer_partitions(n-a,a):yield (a,)+rest


def group_factories():
    yield lambda: abelian(())
    for n in range(2,61):
        parts=[[tuple(int(p)**a for a in part) for part in integer_partitions(int(e))]
               for p,e in sp.factorint(n).items()]
        for selection in it.product(*parts):
            f=tuple(sorted(it.chain.from_iterable(selection)))
            yield lambda f=f:abelian(f)
    for m in range(3,31):yield lambda m=m:dihedral(m)
    for m in range(2,16):yield lambda m=m:dicyclic(m)
    for n in range(3,7):yield lambda n=n:symmetric(n)
    for n in (4,5):yield lambda n=n:symmetric(n,True)
    yield lambda:sl2(3)
    yield lambda:sl2(7,True)
    for q in (2,3,4,5,7,8,9,11,13):yield lambda q=q:affine(q)
    yield lambda:frobenius(11,5,3)
    for p,m in ((2,1),(2,2),(3,1),(3,2),(5,1)):
        yield lambda p=p,m=m:extraspecial(p,m)


def genus2_separating_twist(g):
    T=g.table; inv=g.inv
    def comm(a,b):return int(T[T[T[a,b],inv[a]],inv[b]])
    flats=[]
    for a,b,c,d in it.product(range(g.n),repeat=4):
        if T[comm(a,b),comm(c,d)]==g.e:flats.append((a,b,c,d))
    remaining=set(flats); reps=[]; orbit_of={}
    while remaining:
        v=min(remaining)
        orbit={tuple(map(int,g.conj[t,list(v)])) for t in range(g.n)}
        for w in orbit:orbit_of[w]=len(reps)
        reps.append(v);remaining-=orbit
    perm=[]; witness=None
    for i,(a,b,c,d) in enumerate(reps):
        h=comm(a,b)
        v=(int(g.conj[h,a]),int(g.conj[h,b]),c,d)
        perm.append(orbit_of[v])
        if perm[-1]!=i and witness is None:
            witness={"flat_tuple":[g.elements[x] for x in (a,b,c,d)],
                     "image_tuple":[g.elements[x] for x in v]}
    assert sorted(perm)==list(range(len(reps)))
    seen=set(); cycles=Counter()
    for i in range(len(reps)):
        if i in seen:continue
        x=i;l=0
        while x not in seen:seen.add(x);l+=1;x=perm[x]
        cycles[l]+=1
    mapping_torus_homs=0
    for a,b,c,d in flats:
        h=comm(a,b)
        image=(int(g.conj[h,a]),int(g.conj[h,b]),c,d)
        for t in range(g.n):
            if tuple(map(int,g.conj[t,[a,b,c,d]]))==image:mapping_torus_homs+=1
    assert mapping_torus_homs == g.n*cycles[1]
    return {"flat_homomorphisms":len(flats),"dimension":len(reps),
            "cycle_histogram":dict(cycles),"trace":cycles[1],
            "mapping_torus_raw_hom":mapping_torus_homs,"witness":witness}


def compose(p,q):return tuple(p[q[i]] for i in range(len(p)))


def closure(gens):
    identity=tuple(range(len(gens[0]))); seen={identity}; todo=deque([identity])
    while todo:
        x=todo.popleft()
        for g in gens:
            y=compose(g,x)
            if y not in seen:seen.add(y);todo.append(y)
    return seen


def symplectic_f2():
    vecs=list(it.product(range(2),repeat=4)); ix={v:i for i,v in enumerate(vecs)}
    def dot(v,w):return sum(v[i]*w[i] for i in range(4))%2
    def pairing(v,w):return (v[0]*w[1]+v[1]*w[0]+v[2]*w[3]+v[3]*w[2])%2
    generators=[]
    for a in vecs[1:]:
        generators.append(tuple(ix[tuple((v[i]+pairing(v,a)*a[i])%2 for i in range(4))]
                                for v in vecs))
    group=closure(generators)
    assert len(group)==720
    forms=[]
    for l in vecs:
        q=tuple((v[0]*v[1]+v[2]*v[3]+dot(l,v))%2 for v in vecs)
        if sum((-1)**x for x in q)==-4:forms.append(q)
    assert len(forms)==6
    forms_index={q:i for i,q in enumerate(forms)}
    perms6=[tuple(forms_index[tuple(q[p[i]] for i in range(16))] for q in forms)
            for p in generators]
    assert len(closure(perms6))==720
    return {"dimension_D_C2_genus2":16,"order_Sp4_F2":720,
            "odd_quadratic_forms":6,"image_on_six_forms_order":720,
            "identification":"S6; derived subgroup A6 is nonabelian simple"}


def main():
    manifest={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest()
              for p in sorted((ROOT/'inputs').rglob('*')) if p.is_file()}
    manifest_path=OUT/'input_manifest.json'
    if manifest_path.exists():
        assert json.loads(manifest_path.read_text())==manifest, 'Read-only input changed'
    else:
        save('input_manifest.json',manifest)
    # Read complete supplied guesses, not just the headings, into an audit index.
    ledger=[]
    import re
    for p in sorted((ROOT/'inputs'/'lessons').glob('round*_CARDS.md')):
        text=p.read_text()
        for block in re.split(r'(?=^## )',text,flags=re.M):
            if '**GUESS.**' not in block:continue
            heading=block.splitlines()[0]
            guess=block.split('**GUESS.**',1)[1].split('\n\n',1)[0].strip()
            ledger.append({'source':p.name,'heading':heading,'guess':guess})
    save('prior_card_index.json',ledger)
    records=[]
    for factory in group_factories():
        g=factory()
        if g.n<=168:g.verify_associativity()
        record={'name':g.name,'order':g.n,'class_count':len(g.reps),
                'element_orders':dict(Counter(g.orders)),
                'double_rank':g.double_dimensions(),
                'lens_raw_hom_p_1_through_60':[g.roots(p) for p in range(1,61)],
                'associativity':'all triples' if g.n<=168 else 'construction; not table replay'}
        if g.name.startswith(('S','A','PSL','C11:')) or g.name in ('C2','Dic(8)','Heis(2,2)'):
            record['torus_bundles']={name:g.torus_bundle(A)[0]//g.n for name,A in {
                'order3':(0,-1,1,-1),'hyperbolic_trace3':(2,1,1,1),
                'Dehn_twist':(1,1,0,1),'order6':(0,-1,1,1)}.items()}
            record['star_0_8_6_6_raw_hom']=g.seifert_star(0,(8,6,6))
        records.append(record)
    save('groups.json',records)
    print(f'Group records: {len(records)}; <=60: {sum(r["order"]<=60 for r in records)}',flush=True)

    s3=symmetric(3); a5=symmetric(5,True); c2=abelian((2,)); q8=dicyclic(2)
    # Binary icosahedral presentation x^2=y^3=z^5=xyz; z=y^-1 x.
    poincare=0
    for x,y in it.product(range(a5.n),repeat=2):
        z=int(a5.table[a5.inv[y],x]); h=a5.power(x,2)
        if a5.power(y,3)==h and a5.power(z,5)==h:poincare+=1
    assert poincare==121
    c4c4=abelian((4,4)); q8c2=direct_product(q8,c2,'Q8 x C2')
    assert all(c4c4.roots(p)==q8c2.roots(p) for p in range(1,65))
    assert (c4c4.double_dimensions(),q8c2.double_dimensions())==(256,88)
    f55=frobenius(11,5,3)
    raw_hyp=f55.torus_bundle((2,1,1,1))[0]
    assert raw_hyp==275
    dih10=dihedral(5)
    assert dih10.torus_bundle((2,1,1,1))[0]==30
    q8q8=direct_product(q8,q8,'Q8 x Q8')
    minus=next(x for x in range(q8.n) if x!=q8.e and all(q8.commuting[x]))
    diagonal=[q8q8.elements.index((q8.e,q8.e)),q8q8.elements.index((minus,minus))]
    child=quotient(q8q8,diagonal)
    assert (q8q8.roots(2),child.roots(2),child.n)==(4,20,32)
    save('group_witnesses.json',{
        'B701':{'G':'A5','manifold':'Poincare sphere','H1_order':1,'H1_min_generators':0,
                 'D':60,'proposed_bound_on_W':1,'raw_hom':poincare,'Z':str(Fraction(poincare,60))},
        'B703':{'groups':['C4 x C4','Q8 x C2'],'order':16,'element_order_histogram':dict(Counter(c4c4.orders)),
                'double_ranks':[256,88],'lens_equality':'all p: orders 1,2,4 have counts 1,3,12'},
        'B704':{'G':'Dih(10)','A':[2,1,1,1],'det_A_minus_I':-1,'raw_hom':30,'Z':3,
                 'supplement':{'G':'C11:C5','raw_hom':raw_hyp,'Z':5}},
        'B706_B717':{'G':'C2','A':[0,-1,1,-1],'Z_A':c2.torus_bundle((0,-1,1,-1))[0]//2,
                     'Z_A_cubed':c2.double_dimensions(),'twist_order':2,'mapping_class_image_order':3},
        'B713':{'G':'C2','M':'L(2,1)','heegaard_genus':1,'D':2,'Z':1},
        'B716':{'parent_G':'Q8 x Q8','kernel':'diagonal C2','kernel_order':2,
                 'child_group_order':32,'M':'L(2,1)','W_parent':4,'W_child':20,
                 'all_k_parent_roots':'2^k','all_k_child_roots':'(2^k+6^k)/2',
                 'all_k_ratio':'(1+3^k)/2'},
    })
    sep=genus2_separating_twist(s3)
    assert sep['dimension']==116 and sep['trace']<116
    save('mapping_class.json',{'B710':sep,'B712':symplectic_f2()})
    print('Genus-two S3 separating twist:',sep['cycle_histogram'],flush=True)

    # High-power fiber products over a common parity, not direct products.
    parity=[int(perm_sign(p)==-1) for p in s3.elements]
    fdata={}
    for label,A in [('A',(0,-1,1,-1)),('A_cubed',(1,0,0,1)),('Dehn_twist',(1,1,0,1))]:
        raw,bins=s3.torus_bundle(A,parity)
        values={''.join(map(str,k)):v for k,v in sorted(bins.items())}
        fdata[label]={'sectors':values,'nonzero_sector_histogram':dict(Counter(values.values())),
                      'Z_at_k':{str(k):str(Fraction(sum(v**k for v in values.values()),2*3**k))
                                for k in (1,2,5,25,100)},
                      'all_k_formula':'sum(sector_count^k)/(2*3^k)',
                      'dominant_sector_count':max(values.values())}
    save('products_fibers.json',{
        'fiber_group':'G_k = S3 x_C2 ... x_C2 S3; |G_k|=2*3^k',
        'fiber_torus_bundles':fdata,
        'direct_product_cover_failure':{'G':'C2^k','Z_A':'1','Z_A_cubed':'4^k'},
        'diagonal_magnetic_failure':{'G':'Q8^k','N':'diagonal central C2',
            'M':'RP3','W_child_over_W_parent':'(1+3^k)/2','algebra_dimension':2,
            'asymptotic_ratio':'3^k/2'},
        'connected_sum_magnetic_failure':{'G':'Q8','G_over_N':'C2^2',
            'M':'connected sum of m copies of RP3','W_parent':'2^m','W_child':'4^m','ratio':'2^m'},
    })

    # Exact algebraic witnesses. No rounded comparison is used for a verdict.
    sqrt5=sp.sqrt(5); phi=(1+sqrt5)/2; Dfib2=phi+2
    t=sp.exp(4*sp.pi*sp.I/5)
    S=sp.Matrix([[1,phi],[phi,-1]])/sp.sqrt(Dfib2); T=sp.diag(1,t)
    assert sp.simplify(S*S)==sp.eye(2)
    lens={}
    for label,mat in [('L(5,1)',S*T**5*S),('L(5,2)',S*T**3*S*T**2*S)]:
        norm=sp.simplify(sp.expand_complex(mat[0,0]*sp.conjugate(mat[0,0])))
        lens[label]=str(norm)
    assert lens=={'L(5,1)':'1','L(5,2)':'0'}
    z8=(1+sp.I)/sp.sqrt(2)
    ising_amplitude=(1-z8)**2/2
    ising_tv=sp.simplify(sp.expand_complex(ising_amplitude*sp.conjugate(ising_amplitude)))
    assert ising_tv==(3-2*sp.sqrt(2))/2
    assert sp.simplify(sp.Rational(1,4)-ising_tv).is_positive
    # Independently evaluate the full star-surgery matrix formula.
    Si=sp.Matrix([[1,sp.sqrt(2),1],[sp.sqrt(2),0,-sp.sqrt(2)],[1,-sp.sqrt(2),1]])/2
    ti=sp.exp(3*sp.pi*sp.I/8); Ti=sp.diag(1,ti,-1)
    leaves=[Si*Ti**a*Si for a in (8,6,6)]
    zi=sum(Si[0,j]**(-1)*sp.prod(L[j,0] for L in leaves) for j in range(3))
    assert sp.simplify(sp.expand_complex(zi-sp.conjugate(ising_amplitude)))==0 or sp.simplify(sp.expand_complex(zi-ising_amplitude))==0
    rp3=(Si*Ti**2*Si)[0,0]
    rp3_tv=sp.simplify(sp.expand_complex(rp3*sp.conjugate(rp3)))
    assert rp3_tv==(2-sp.sqrt(2))/4
    family=[]
    L8=Si*Ti**8*Si; L6=Si*Ti**6*Si
    for r in range(2,9):
        amplitude=sum(Si[0,j]**(2-r)*L8[j,0]*L6[j,0]**(r-1) for j in range(3))
        expected=(1-z8)**(r-1)/2
        assert sp.simplify(sp.expand_complex(amplitude-expected))==0
        family.append({'leaf_count':r,'H1_order':2*(4*r-1)*6**(r-2),
                       'TV':str(sp.expand((2-sp.sqrt(2))**(r-1)/4))})
    # Inflate a primitive C5 cocycle to C11:C5. Lens phases are zeta5^(a^2).
    sector_roots=Counter(f55.elements[x][1] for x in range(f55.n) if 5 % f55.orders[x]==0)
    assert dict(sector_roots)=={0:1,1:11,2:11,3:11,4:11}
    cocycle=lambda a,b,c: a*((b+c)//5)%5
    for a,b,c,d in it.product(range(5),repeat=4):
        assert (cocycle(b,c,d)-cocycle((a+b)%5,c,d)+cocycle(a,(b+c)%5,d)
                -cocycle(a,b,(c+d)%5)+cocycle(a,b,c))%5==0
    lens_phases=[sum(cocycle(a,(j*a)%5,a) for j in range(5))%5 for a in range(5)]
    assert lens_phases==[a*a%5 for a in range(5)]
    W=11*sqrt5-10; Wsigma=-11*sqrt5-10
    assert sp.simplify(Wsigma**2-W**2)==440*sqrt5
    # Double-semion torus-bundle trace from the actual four twists.
    ds_twists=[1,1,sp.I,-sp.I]
    ds_trace=[sp.simplify(sum(t**n for t in ds_twists)) for n in range(1,9)]
    assert ds_trace[:4]==[2,0,2,4]
    primitive={str(n):str(sp.simplify(sum(sp.mobius(n//d)*ds_trace[d-1]
                                        for d in sp.divisors(n))/n)) for n in range(1,9)}
    assert primitive['2']=='-1'
    save('algebraic_witnesses.json',{
        'B702':{'theory':'Fib; squared norm equals TV(Fib)','lens_absolute_squares':lens,
                 'surgery_chains':{'L(5,1)':[5],'L(5,2)':[3,2]},'phase_note':'signature anomaly drops out of norms'},
        'B705_B707':{'theory':'Z(Vec_C2^omega_nontrivial), double semion',
                     'twists':['1','1','i','-i'],'Dehn_twist_mapping_torus_Z_powers':list(map(str,ds_trace)),
                     'primitive_Mobius_counts':primitive},
        'B708':{'theory':'D^omega(C11:C5), omega inflated from primitive C5 class',
                 'M':'L(5,1)','D':55,'root_sectors':dict(sector_roots),'W':str(W),
                 'Galois_zeta5_to_zeta5_squared_W':str(Wsigma),'squared_magnitude_gap':str(440*sqrt5),
                 'normalized_cocycle_exponent':'a*floor((b+c)/5) modulo 5',
                 'cocycle_equation_checks':625,'lens_sector_phase_exponents':lens_phases},
        'B709':{'theory':'Z(SU(2)_2)','fusion_global_dimension':4,'center_D':4,
                 'surgery_star':{'central_framing':0,'leaf_framings':[8,6,6]},
                 'H1_order':132,'Z':str(ising_tv),'Z_S3':'1/4','W':str(4*ising_tv),
                 'minimal_polynomial_Z':'4*x^2-12*x+1','product_k_W':'(6-4*sqrt(2))^k',
                 'smaller_lens_witness':{'M':'RP3','TV':str(rp3_tv),'W':'2-sqrt(2)'},
                 'fixed_theory_Seifert_family':{'star':'central 0, one leaf 8, r-1 leaves 6',
                    'TV':'(2-sqrt(2))^(r-1)/4','all_r_limit':'0 through strictly positive values',
                    'H1_order':'2*(4*r-1)*6^(r-2), r>=2','matrix_checks':family}},
    })

    dims=[1,1,2,2,2,2,3,3]
    weights=[Fraction(36,d*d) for d in dims]; total=sum(weights)
    assert total==116
    probs=[w/total for w in weights]
    pairs=list(it.product(range(3),repeat=2))
    neg=lambda v:tuple(-a%3 for a in v)
    neg_fixed=sum(neg(v)==v for v in pairs)
    assert neg_fixed==1
    save('physical_witnesses.json',{
        'B711':{'theory':'pointed modular C(Z3,q(a)=exp(2*pi*i*a^2/3))',
                 'genus':2,'dimension':9,'central_parity_trace':1,'even_odd_dimensions':[5,4],
                 'reason':'Weil Fourier, quadratic-phase, and linear-change generators commute with x -> -x'},
        'B714':{'theory':'D(C3)','surface':'T2','dimension':9,'Aut_C3_orbit_count':5,
                 'fixed_basis_vectors':neg_fixed,'accessible_subspace_upper_bound':5,
                 'reason':'uncolored DW cobordism vectors are invariant under reindexing all flat bundles by Aut(G)'},
        'B715':{'theory':'D(S3)','M':'pair of pants x S1','bipartition':'one torus versus two tori',
                 'simple_dimensions':dims,'unnormalized_Schmidt_weights':list(map(str,weights)),
                 'Schmidt_probabilities':list(map(str,probs)),
                 'purity':str(sum(p*p for p in probs)),'flat_purity':'1/8'},
    })
    save('coverage.json',{
        'group_records':len(records),'group_records_order_at_most_60':sum(r['order']<=60 for r in records),
        'unique_isomorphism_types':'not counted; named presentations can be isomorphic',
        'all_abelian_groups_order_at_most_60':True,
        'all_groups_order_at_most_60':False,
        'named_families':['S_n, n<=6 (S1,S2 supplied by abelian records)','A4,A5','SL(2,3)','PSL(2,7)',
                          'dihedral orders 6..60','dicyclic orders 8..60',
                          'AGL(1,q), q=2,3,4,5,7,8,9,11,13','extraspecial orders 8,27,32,125,243','C11:C5'],
        'twists':'exact double semion and inflated C5 cocycle on C11:C5; not all cocycles',
        'condensations':'magnetic central C2 quotient of Q8^k, explicit k=1,2 and all-k proof; electric subgroup inclusion proof',
        'walls':'TV of (Vec_G)^H uses its Morita center, Z(Vec_G) x Z(Rep(H)); no independent wall fusion table reconstructed',
        'sporadic_groups':'not enumerated; no surviving card requiring clearance',
        'exotics':'not tested; no surviving card requiring clearance',
        'high_power_tests':'symbolic direct products, common-parity fiber products, diagonal magnetic quotients, and connected sums',
        'survivors':0,
        'scope_warning':'coverage is a refutation corpus, not a completed gauntlet for any new conjecture',
        'prior_guess_count':len(ledger),
    })
    binding={
        'B701':('group_witnesses.json','B701'),
        'B702':('algebraic_witnesses.json','B702'),
        'B703':('group_witnesses.json','B703'),
        'B704':('group_witnesses.json','B704'),
        'B705':('algebraic_witnesses.json','B705_B707'),
        'B706':('group_witnesses.json','B706_B717'),
        'B707':('algebraic_witnesses.json','B705_B707'),
        'B708':('algebraic_witnesses.json','B708'),
        'B709':('algebraic_witnesses.json','B709'),
        'B710':('mapping_class.json','B710'),
        'B711':('physical_witnesses.json','B711'),
        'B712':('mapping_class.json','B712'),
        'B713':('group_witnesses.json','B713'),
        'B714':('physical_witnesses.json','B714'),
        'B715':('physical_witnesses.json','B715'),
        'B716':('group_witnesses.json','B716'),
        'B717':('group_witnesses.json','B706_B717'),
    }
    cards=[]
    for block in re.split(r'(?=^## )',(ROOT/'CARDS.md').read_text(),flags=re.M):
        match=re.match(r'## (B7\d\d) — (.+) — (REFUTED)\n',block)
        if not match:continue
        ident,title,verdict=match.groups(); path,key=binding[ident]
        witness=json.loads((OUT/path).read_text())[key]
        cards.append({'id':ident,'title':title,'verdict':verdict,
                      'guess':block.split('**GUESS.**',1)[1].split('**Smallest',1)[0].strip(),
                      'evidence_file':path,'evidence_key':key,'witness':witness,
                      'evidence_level':'realized category','novelty_claim':False})
    assert len(cards)==17 and {c['id'] for c in cards}==set(binding)
    save('cards.json',cards)
    save('validation.json',{'status':'PASS','exact_arithmetic':True,
        'environment':'instrMCPdev','python':__import__('sys').version.split()[0],
        'sympy':sp.__version__,'tests':'all assertions in manifold_corpus.py',
        'no_F_symbol_reconstruction':True,'input_manifest_unchanged':True})
    print('All exact certificates passed.',flush=True)


if __name__=='__main__':main()
