"""Independent integer/Burnside audit of the input gauntlet.

Group laws are specified independently; ranks are counted using commuting
triples and Burnside, rather than the input's centralizer orbit algorithm.
No module imported from inputs writes files or runs its entry point.
"""
from collections import Counter
from fractions import Fraction
from itertools import product, permutations
from math import factorial, gcd, comb, prod
import json
import re
import sys
import numpy as np
import sympy as sp
from common import ROOT, OUT, covers, save

SOURCE = ROOT / 'inputs' / 'A_results'
def read(name):
    return json.loads((SOURCE / (name + '.json')).read_text())


class Model:
    def __init__(self, name, elements, multiply, unit):
        self.name, self.elements = name, list(elements)
        self.lookup = {a:i for i,a in enumerate(self.elements)}
        self.e = self.lookup[unit]
        self.n = len(self.elements)
        self.T = np.array([[self.lookup[multiply(a,b)] for b in self.elements]
                           for a in self.elements], dtype=np.int32)
        self.B = (self.T == self.T.T).astype(np.int64)
        self.pair_fixed = self.B @ self.B.T
        self.k = int(self.B.sum()) // self.n
        self.rdouble = int((self.B * self.pair_fixed).sum()) // self.n
        assert self.B.sum() % self.n == 0
        assert (self.B * self.pair_fixed).sum() % self.n == 0
        assert np.array_equal(self.T[self.e], np.arange(self.n))
        assert np.array_equal(self.T[:, self.e], np.arange(self.n))
        self.inv = [int(np.flatnonzero(self.T[a] == self.e)[0]) for a in range(self.n)]
        assert all(self.T[b,a] == self.e for a,b in enumerate(self.inv))
        for a in range(self.n):
            assert np.array_equal(self.T[self.T[a]], self.T[a,self.T])

    def wall(self, h):
        idx = np.ix_(h,h)
        s = int((self.B[idx] * self.pair_fixed[idx]).sum())
        assert s % len(h) == 0
        return s // len(h)

    def quotient(self, h):
        labels = [-1] * self.n
        representatives = []
        for a in range(self.n):
            if labels[a] == -1:
                label = len(representatives)
                representatives.append(a)
                for b in h:
                    labels[self.T[a,b]] = label
        return labels, representatives

    def magnetic(self, h):
        labels, reps = self.quotient(h)
        fixed = np.array([[labels[self.T[self.T[a,x],self.inv[a]]] == labels[x]
                           for x in reps] for a in range(self.n)], dtype=np.int64)
        s = int((self.B * (fixed @ fixed.T)).sum())
        assert s % self.n == 0
        return s // self.n


def model(name):
    if name.startswith('Dic'):
        m = int(re.search(r'Dic(\d+)', name)[1]); n = 2*m
        return Model(name, product(range(n),range(2)),
                     lambda a,b:((a[0]+(-1)**a[1]*b[0]+m*a[1]*b[1])%n,
                                 (a[1]+b[1])%2), (0,0))
    if name.startswith('D_order_'):
        m=int(name.split('_')[-1])//2
        return Model(name, product(range(m),range(2)),
                     lambda a,b:((a[0]+(-1)**a[1]*b[0])%m,(a[1]+b[1])%2), (0,0))
    if name.startswith('C'):
        mods=list(map(int,re.findall(r'C(\d+)',name)))
        if len(mods)==1:
            n=mods[0]
            return Model(name, range(n), lambda a,b:(a+b)%n, 0)
        return Model(name, product(*(range(n) for n in mods)),
                     lambda a,b:tuple((x+y)%n for x,y,n in zip(a,b,mods)), (0,)*len(mods))
    if re.fullmatch('[SA]\\d+',name):
        n=int(name[1:]); els=list(permutations(range(n)))
        if name[0]=='A':
            els=[p for p in els if sum(p[i]>p[j] for i in range(n) for j in range(i+1,n))%2==0]
        return Model(name, els, lambda a,b:tuple(a[b[i]] for i in range(n)), tuple(range(n)))
    if name.startswith(('SL','PSL')):
        p=int(name.split(',')[1][:-1])
        def canonical(a):
            return min(a,tuple(-x%p for x in a)) if name.startswith('P') else a
        els=sorted({canonical(a) for a in product(range(p),repeat=4) if (a[0]*a[3]-a[1]*a[2])%p==1})
        def multiply(a,b):
            return canonical(tuple(sum(a[2*i+k]*b[2*k+j] for k in range(2))%p for i in range(2) for j in range(2)))
        return Model(name, els, multiply, canonical((1,0,0,1)))
    if name.startswith('AGL'):
        q=int(name.split(',')[1][:-1])
        if q in [4,8]:
            polynomial={4:7,8:11}[q]
            def mul(a,b):
                v=0
                while b:
                    if b&1:v^=a
                    b>>=1;a<<=1
                    if a&q:a^=polynomial
                return v
            add=lambda a,b:a^b
        else:
            mul=lambda a,b:a*b%q
            add=lambda a,b:(a+b)%q
        return Model(name, product(range(1,q),range(q)),
                     lambda a,b:(mul(a[0],b[0]),add(a[1],mul(a[0],b[1]))), (1,0))
    raise ValueError(name)


def group_audit():
    gs,ws,ms = read('groups'),read('electric_walls'),read('magnetic_walls')
    results=[]
    for row in gs:
        g=model(row['name'])
        assert (g.n,g.k,g.rdouble)==(row['order'],row['classes'],row['double_rank'])
        size_counts=Counter(g.n//int(x) for x in g.B.sum(axis=1))
        sizes=sorted(s for s,m in size_counts.items() for _ in range(m//s))
        assert sizes==row['class_sizes']
        for w in (a for a in ws if a['group']==g.name):
            assert g.wall(w['subgroup'])==w['rank']
            assert g.n*len(w['subgroup'])==w['dimension']
            assert covers(w['rank']-1,w['dimension'])
        for m in (a for a in ms if a['group']==g.name):
            assert g.magnetic(m['normal'])==m['rank']
            assert g.n**2//len(m['normal'])==m['dimension']
            assert covers(m['rank']-1,m['dimension'])
        results.append(dict(name=g.name,order=g.n,classes=g.k,double_rank=g.rdouble))
    save('gauntlet_groups.json',dict(method='Independent group laws and Burnside commuting-triple counts',
         groups=results,electric_records=len(ws),magnetic_records=len(ms)))
    print('Gauntlet groups:',len(gs),len(ws),len(ms),flush=True)


def arithmetic_audit():
    # Different DP ordering from the input: unbounded coin change by divisor.
    b={1:1}
    for n in range(2,61):
        dist=[0]+[n]* (n-1)
        for d in sp.divisors(n)[:-1]:
            for x in range(d,n):dist[x]=min(dist[x],dist[x-d]+1)
        b[n]=dist[n-1]+1
    data=read('all_orders_through_60_bounds')
    assert b=={int(n):x for n,x in data['class_number_lower_bounds'].items()}
    for a in data['electric_and_twisted_wall_bounds']:
        n,h=a['order'],a['subgroup_order']
        r=b[h]+max(b[n]-1,(n+h-2)//h)
        assert a['wall_rank_lower']==r and covers(r-1,n*h)
    for a in data['untwisted_magnetic_wall_bounds']:
        n,q=a['order'],a['quotient_order'];r=b[n]+b[q]-1
        assert a['rank_lower']==r and covers(r-1,n*q)
    assert len(data['electric_and_twisted_wall_bounds'])==261
    # Expand the product directly, rather than logarithmic differentiation.
    limit=200;p=[1]+[0]*limit; r=[1]+[0]*limit
    for j in range(1,limit+1):
        for i in range(j,limit+1):p[i]+=p[i-j]
        sigma=sum(sp.divisors(j))
        for _ in range(sigma):
            for i in range(j,limit+1):r[i]+=r[i-j]
    assert r[1:8]==[1,4,8,21,39,92,170] and r[20]==408201
    assert p[20]==627
    for n in range(1,152):
        value=1; exponent=0
        while value<factorial(n):value*=3;exponent+=1
        assert p[n]-1>=exponent
    # Near-group thresholds without radical numerical comparisons:
    c=(5+sp.sqrt(5))/2
    thresholds=[]
    for n in range(1,9):
        for k in range(1,100):
            d=(k*n+sp.sqrt(k*k*n*n+4*n))/2
            if (sp.expand(n+d*d-c**n)).is_positive:
                thresholds.append(k);break
    assert thresholds==[2,2,3,4,5,8,13,22]
    assert sp.expand(c**3)==25+10*sp.sqrt(5)
    assert sp.expand(c**6)==1125+500*sp.sqrt(5)
    save('gauntlet_arithmetic.json',dict(order_divisor_pairs=261,class_lower_bounds=b,
        symmetric_double_ranks=r[:41],symmetric_ranks=p[:41],near_group_thresholds=thresholds,
        sine_bound_rank3='sin(pi/7)>=3/7 implies D<=343/36<c^2',
        analytic_family_proofs='Detailed separately in A419_DECISION.tex'))
    print('Arithmetic and symmetric product expansion passed',flush=True)


def ring_audit():
    # Character columns are the algebra homomorphisms. Build products by
    # inverting this matrix, independently of the input's class weights.
    a=(-1+sp.sqrt(-7))/2; b=sp.conjugate(a)
    rows=[[1,1,1,1,1,1],[3,-1,0,1,a,b],[3,-1,0,1,b,a],
          [6,2,0,0,-1,-1],[7,-1,1,-1,0,0],[8,0,-1,0,1,1]]
    chars=sp.Matrix(rows).T; ci=chars.inv(); dims=[1,3,3,6,7,8,84]
    N=np.zeros((7,7,7),dtype=object)
    for i,j in product(range(6),repeat=2):
        v=ci*chars[:,i].multiply_elementwise(chars[:,j])
        for k,x in enumerate(v):
            x=sp.simplify(x);assert x.is_Integer and x>=0; N[i,j,k]=int(x)
    for i in range(6):N[i,6,6]=N[6,i,6]=N[6,6,i]=dims[i]
    N[6,6,6]=82
    for i,j,k in product(range(7),repeat=3):
        assert np.array_equal(N[i,j]@N[:,k], N[j,k]@N[i])
    dual=[0,2,1,3,4,5,6]
    assert np.array_equal(N[0],np.eye(7,dtype=int))
    for i,j in product(range(7),repeat=2):
        assert N[i,j,0]==(dual[i]==j)
        assert sum(N[i,j,k]*dims[k] for k in range(7))==dims[i]*dims[j]
    ev=[dims,dims[:6]+[-2]]+[list(chars[i,:])+[0] for i in range(1,6)]
    for f in ev:
        for i,j in product(range(7),repeat=2):
            assert sp.simplify(f[i]*f[j]-sum(N[i,j,k]*f[k] for k in range(7)))==0
    fs=[sp.simplify(sum(f[i]*f[dual[i]] for i in range(7))) for f in ev]
    assert fs==[7224,172,8,3,4,7,7]
    schur=[sp.simplify(sum(sp.sympify(f[i])*g[i]*h[i]/dims[i] for i in range(7))) for f,g,h in product(ev,repeat=3)]
    assert all(x.is_nonnegative for x in schur)
    assert N.tolist()==read('schur_frobenius_ring')['fusion_tensor']
    assert all(7224%d==0 for d in dims+fs)
    assert not covers(6,7224)
    save('ring_independent.json',dict(rank=7,dimension=7224,dimensions=dims,
         formal_codegrees=list(map(int,fs)),schur_triples=343,schur_values=sorted(set(map(str,schur))),
         fusion_tensor=N.tolist(),method='Invert exact character-evaluation matrix; associativity and character tests',
         categorification='Not established by these tests'))
    print('Rank-seven ring independently checked',flush=True)


if __name__=='__main__':
    assert '<local-python-env>' in sys.executable
    arithmetic_audit()
    ring_audit()
    group_audit()
