"""Finite-group stress corpus for symmetry phases, using integer group tables.

Not a SmallGroups census. Isomorphic presentations may recur. Character tables
are unnecessary for the Hopf fiber-functor witnesses; class/orbit counts are
computed independently. All-group claims have structural proofs in the report.
"""
from collections import Counter
from itertools import product, permutations
from functools import lru_cache
from math import factorial
import json
import numpy as np
import sympy as sp

from symmetry_exact import save, OUT


class Group:
    def __init__(self, name, elements, mul, identity, family):
        self.name, self.family = name, family
        self.elements = [identity] + [g for g in elements if g != identity]
        self.index = {g:i for i,g in enumerate(self.elements)}
        self.n = len(self.elements)
        self.T = np.array([[self.index[mul(a,b)] for b in self.elements]
                           for a in self.elements],dtype=np.int64)
        self.inv = np.array([int(np.flatnonzero(self.T[i] == 0)[0])
                             for i in range(self.n)],dtype=np.int64)
        assert np.array_equal(self.T[0],np.arange(self.n))
        assert np.array_equal(self.T[:,0],np.arange(self.n))
        assert np.all(self.T[self.inv,np.arange(self.n)]==0)
        self.associativity_grade = 'CONSTRUCTOR'
        if self.n <= 60:
            for a in range(self.n):
                left = self.T[self.T[a,:,None],np.arange(self.n)[None,:]]
                right = self.T[a,self.T]
                assert np.array_equal(left,right)
            self.associativity_grade = 'ALL_TRIPLES'
        self.whole = frozenset(range(self.n))
        self._classes = {}

    def classes(self, subset=None):
        H = self.whole if subset is None else frozenset(subset)
        if H in self._classes:
            return self._classes[H]
        hs=np.array(sorted(H),dtype=np.int64)
        todo=set(H); out=[]
        while todo:
            g=min(todo)
            orb=frozenset(int(x) for x in self.T[self.T[hs,g],self.inv[hs]])
            assert orb <= H
            todo-=orb;out.append(orb)
        self._classes[H]=out
        return out

    def centralizer(self,g,H=None):
        H=self.whole if H is None else H
        return frozenset(h for h in H if self.T[g,h]==self.T[h,g])

    def double_rank(self,H=None):
        H=self.whole if H is None else frozenset(H)
        return sum(len(self.classes(self.centralizer(min(cl),H))) for cl in self.classes(H))

    def generated(self,gens):
        gens=list(gens);seen={0};todo=[0]
        while todo:
            a=todo.pop()
            for b in gens:
                c=int(self.T[a,b])
                if c not in seen: seen.add(c);todo.append(c)
        return frozenset(seen)

    def subgroups(self):
        seen={frozenset([0])};todo=[frozenset([0])]
        while todo:
            H=todo.pop()
            for a in range(self.n):
                if a not in H:
                    K=self.generated([*H,a])
                    if K not in seen:seen.add(K);todo.append(K)
        return sorted(seen,key=lambda H:(len(H),sorted(H)))

    def normal(self,N,H=None):
        H=self.whole if H is None else H
        return all(int(self.T[self.T[h,n],self.inv[h]]) in N for h in H for n in N)

    def wall_rank(self,H):
        hs=np.array(sorted(H),dtype=np.int64)
        todo=set(self.whole);rank=0;orbits=[]
        while todo:
            g=min(todo)
            orb=frozenset(int(x) for x in self.T[self.T[hs,g],self.inv[hs]])
            todo-=orb
            stab=self.centralizer(g,H)
            k=len(self.classes(stab));rank+=k
            assert len(orb)*len(stab)==len(H)
            orbits.append(dict(representative=g,orbit_size=len(orb),stabilizer_order=len(stab),stabilizer_classes=k))
        return rank,orbits

    def quotient(self,H,N):
        assert N <= H and self.normal(N,H)
        todo=set(H);cosets=[]
        while todo:
            a=min(todo);cl=frozenset(int(self.T[a,n]) for n in N)
            todo-=cl;cosets.append(cl)
        pos={g:i for i,C in enumerate(cosets) for g in C}
        reps=[min(C) for C in cosets]
        mul=lambda a,b:pos[int(self.T[reps[a],reps[b]])]
        return Group('quotient',list(range(len(cosets))),mul,pos[0],'quotient')

    def record(self):
        classes=self.classes()
        return dict(name=self.name,family=self.family,order=self.n,
            class_sizes=sorted(map(len,classes)),Rep_rank=len(classes),
            double_rank=self.double_rank(),FPdim_Rep=self.n,FPdim_double=self.n*self.n,
            vmin_Vec=1,vmin_Rep=1,vmin_double=1,
            minimum_grade='EXPLICIT_HOPF_FIBER_FUNCTOR',
            associativity=self.associativity_grade)


def partitions(n,minimum=1):
    if n==0:yield ()
    for i in range(minimum,n+1):
        for rest in partitions(n-i,i):yield (i,)+rest


def abelian_factors(n):
    choices=[]
    for p,e in sp.factorint(n).items():
        choices.append([tuple(int(p)**a for a in part) for part in partitions(int(e))])
    for selected in product(*choices):yield tuple(x for part in selected for x in part)


def abelian(factors):
    els=list(product(*(range(d) for d in factors)))
    return Group('Abelian('+','.join(map(str,factors))+')',els,
        lambda a,b:tuple((x+y)%d for x,y,d in zip(a,b,factors)),(0,)*len(factors),'abelian')


def dihedral(n):
    return Group(f'Dih({n})',product(range(n),range(2)),
        lambda a,b:((a[0]+(-1)**a[1]*b[0])%n,(a[1]+b[1])%2),(0,0),'dihedral')


def dicyclic(n):
    return Group(f'Dic({n})',product(range(2*n),range(2)),
        lambda a,b:((a[0]+(-1)**a[1]*b[0]+n*a[1]*b[1])%(2*n),(a[1]+b[1])%2),(0,0),'dicyclic')


def metacyclic(n,m,u):
    return Group(f'C{n}:C{m}[{u}]',product(range(n),range(m)),
        lambda a,b:((a[0]+pow(u,a[1],n)*b[0])%n,(a[1]+b[1])%m),(0,0),'split_metacyclic')


def parity(a):return sum(a[i]>a[j] for i in range(len(a)) for j in range(i+1,len(a)))%2


def symmetric(n,alternating=False):
    els=[p for p in permutations(range(n)) if not alternating or parity(p)==0]
    return Group(('A' if alternating else 'S')+str(n),els,
                 lambda a,b:tuple(a[b[i]] for i in range(n)),tuple(range(n)),
                 'alternating' if alternating else 'symmetric')


def sl2(p,projective=False):
    norm=lambda a:min(a,tuple(-x%p for x in a)) if projective else a
    els=sorted({norm((a,b,c,d)) for a,b,c,d in product(range(p),repeat=4) if (a*d-b*c)%p==1})
    def mul(A,B):
        a,b,c,d=A;e,f,g,h=B
        return norm(((a*e+b*g)%p,(a*f+b*h)%p,(c*e+d*g)%p,(c*f+d*h)%p))
    return Group(('PSL' if projective else 'SL')+f'(2,{p})',els,mul,norm((1,0,0,1)),'matrix')


def field_tables(p,d,modulus):
    q=p**d
    def digits(x):
        r=[]
        for _ in range(d):r.append(x%p);x//=p
        return r
    vs=[digits(x) for x in range(q)]
    encode=lambda a:sum((x%p)*p**i for i,x in enumerate(a))
    add=[[encode([x+y for x,y in zip(vs[a],vs[b])]) for b in range(q)] for a in range(q)]
    def mul(a,b):
        out=[0]*(2*d-1)
        for i,x in enumerate(vs[a]):
            for j,y in enumerate(vs[b]):out[i+j]=(out[i+j]+x*y)%p
        for i in range(2*d-2,d-1,-1):
            v=out[i]
            for j in range(d):out[i-d+j]=(out[i-d+j]-v*modulus[j])%p
        return encode(out[:d])
    times=[[mul(a,b) for b in range(q)] for a in range(q)]
    assert all(len(set(times[a]))==q for a in range(1,q))
    return add,times


def affine(p,d=1,modulus=None):
    q=p**d
    if d==1:
        add=[[ (a+b)%p for b in range(p)] for a in range(p)]
        times=[[ a*b%p for b in range(p)] for a in range(p)]
    else:add,times=field_tables(p,d,modulus)
    return Group(f'AGL(1,{q})',product(range(1,q),range(q)),
        lambda a,b:(times[a[0]][b[0]],add[times[a[0]][b[1]]][a[1]]),(1,0),'affine')


def extraspecial(p,m,minus=False):
    assert not minus or p==2
    def mul(a,b):
        vec=tuple((x+y)%p for x,y in zip(a[:-1],b[:-1]))
        central=a[-1]+b[-1]+sum(a[i]*b[m+i] for i in range(m))
        if minus:central+=a[0]*b[0]+a[m]*b[m]
        return vec+(central%p,)
    return Group(f'Extra({p},{m},{"-" if minus else "+"})',product(range(p),repeat=2*m+1),
                 mul,(0,)*(2*m+1),'extraspecial')


def build_groups():
    for n in range(1,61):
        for f in abelian_factors(n):yield abelian(f)
    for n in range(3,31):yield dihedral(n)
    for n in range(2,16):yield dicyclic(n)
    for n in range(2,31):
        for m in range(2,60//n+1):
            for u in range(2,n):
                if sp.gcd(n,u)==1 and pow(u,m,n)==1:yield metacyclic(n,m,u)
    for n in range(2,7):yield symmetric(n)
    for n in (4,5):yield symmetric(n,True)
    yield sl2(3)
    yield sl2(7,True)
    for p in (2,3,5,7,11,13,17):yield affine(p)
    for p,d,modulus in [(2,2,[1,1]),(2,3,[1,1,0]),(3,2,[1,0]),(2,4,[1,1,0,0])]:
        yield affine(p,d,modulus)
    for p,m,minus in [(2,1,False),(2,1,True),(2,2,False),(2,2,True),(3,1,False),(3,2,False),(5,1,False)]:
        yield extraspecial(p,m,minus)


def hook_degree(part):
    # part is in decreasing order.
    hooks=1
    for i,row in enumerate(part):
        for j in range(row):hooks*=row-j+sum(r>j for r in part[i+1:])
    return factorial(sum(part))//hooks


def run():
    records=[];walls=[];electric=[];magnetic=[];sequences=[]
    selected={'S3','S4','A4','A5','SL(2,3)','Dih(4)','Dic(2)','Abelian(4)','Abelian(2,2)'}
    for G in build_groups():
        rec=G.record();records.append(rec)
        Hs=[]
        if G.name in selected:
            Hs=G.subgroups()
            for H in Hs:
                rank,orbits=G.wall_rank(H)
                walls.append(dict(G=G.name,H=sorted(H),H_order=len(H),rank=rank,
                    FPdim=G.n*len(H),vmin=1,grade='SMASH_PRODUCT_HOPF',orbits=orbits))
                electric.append(dict(G=G.name,H_order=len(H),cost=G.n//len(H),
                    child_double_rank=G.double_rank(H),child_FPdim=len(H)**2,child_vmin=1))
                assert G.n**2==(G.n//len(H))**2 * len(H)**2
                if G.normal(H):
                    QG=G.quotient(G.whole,H)
                    magnetic.append(dict(G=G.name,N_order=len(H),cost=len(H),
                        quotient_order=QG.n,child_double_rank=QG.double_rank(),child_vmin=1))
                for N in Hs:
                    if N<=H and G.normal(N,H):
                        QH=G.quotient(H,N)
                        cost=(G.n//len(H))*len(N)
                        assert cost*QH.n==G.n
                        sequences.append(dict(G=G.name,H_order=len(H),N_order=len(N),
                            total_cost=cost,quotient_order=QH.n,
                            child_double_rank=QH.double_rank(),child_vmin=1))
            rec['enumerated_subgroups']=len(Hs)
        # Doubly transitive natural point stabilizers in S_n and AGL(1,q).
        H=None
        if G.family=='symmetric':
            H=frozenset(i for i,p in enumerate(G.elements) if p[-1]==len(p)-1)
        elif G.family=='affine':
            H=frozenset(i for i,(a,b) in enumerate(G.elements) if b==0)
        if H is not None:
            rank,orbits=G.wall_rank(H)
            # H double cosets, equivalently the rank of the transitive coset action.
            todo=set(G.whole);dc=[]
            while todo:
                a=min(todo)
                orb={int(G.T[G.T[h,a],k]) for h in H for k in H}
                todo-=orb;dc.append(orb)
            assert len(dc)==2
            walls.append(dict(G=G.name,H_order=len(H),rank=rank,FPdim=G.n*len(H),
                vmin=1,grade='SMASH_PRODUCT_HOPF',coset_action_rank=2,
                point_stabilizer=True,orbits=orbits))
    counts=Counter(x['family'] for x in records)
    assert counts['abelian']==102
    D8=next(x for x in records if x['name']=='Dih(4)')
    assert (D8['order'],D8['Rep_rank'])==(8,5)
    assert next(x for x in records if x['name']=='A5')['double_rank']==22
    assert next(x for x in records if x['name']=='SL(2,3)')['Rep_rank']==7
    assert next(x for x in records if x['name']=='PSL(2,7)')['Rep_rank']==6
    symmetric_degrees=[]
    for n in range(2,21):
        ds=sorted(hook_degree(tuple(reversed(p))) for p in partitions(n))
        assert sum(d*d for d in ds)==factorial(n)
        symmetric_degrees.append(dict(n=n,order=factorial(n),degrees=ds,max_degree=max(ds),
            Fib_product_two_vacuum_witness=True))
    # Character-table metadata are labelled as inputs, not recomputed tables.
    m11_degrees=[1,10,10,10,11,16,16,44,45,55]
    assert sum(d*d for d in m11_degrees)==7920
    extremes=dict(M11=dict(order=7920,degrees=m11_degrees,k=10,
                   provenance='Standard ATLAS degree list; sum of squares checked; character values not retrieved.',
                   vmin_Rep=1,vmin_double=1),
        Lie_type=dict(family='PSL(2,q), q odd prime power',order='q*(q^2-1)/2',classes='(q+5)/2',
                      scope='Known formula; explicit table construction here only q=7.',vmin_Rep=1,vmin_double=1),
        extraspecial_all_p_m=dict(order='p^(2m+1)',degrees='1 repeated p^(2m), p^m repeated p-1',
            Fib_product_min_vacua=2,max_dimension='p^m*phi',ratio_to_vacua='p^m*phi/2 -> infinity'),
        arbitrary_sporadic_and_Lie_groups=dict(vmin_Rep=1,vmin_double=1,
            reason='Ordinary group and double Hopf forgetful functors; no group-size restriction.',
            limitation='No claim to have reconstructed all character tables.'))
    save('group_corpus.json',dict(records=records,family_counts=dict(counts),
          presentations=len(records),all_groups_order_le_60_exhausted=False,
          methodology='Exact tables; all associativity triples for orders <=60; known constructors above that size.'))
    save('group_walls.json',dict(records=walls,
        all_group_certificate='(Vec_G)^H is Rep(Fun(G) smash C[H]) for conjugation. Its Hopf forgetful functor supplies a rank-one module.',
        limitation='Untwisted walls only; orbit/stabilizer ranks, not full wall fusion tensors.'))
    save('group_condensations.json',dict(electric=electric,magnetic=magnetic,sequential=sequences,
        scope='All subgroups of the nine named groups; N normal in H for every sequential record. Untwisted only.',
        all_group_certificate='Children are D(H), D(G/N), and D(H/N); all admit Hopf fiber functors.'))
    save('group_extremes.json',dict(symmetric_degrees=symmetric_degrees,extremes=extremes,
        all_k_certificate='Untwisted direct products and arbitrary finite fiber-product groups remain finite groups; all Hopf witnesses persist for every k.'))
    # Independent Morita check: enumerate phases of Vec_(C4^m), whose dual is
    # the hyperbolically twisted Vec_(C2^(2m)). Count H^2 for every subgroup.
    hyperbolic=json.loads((OUT/'pointed_phases.json').read_text())['hyperbolic']
    morita=[]
    for m in (1,2,3):
        G=abelian((4,)*m)
        hist=Counter();subgroups=G.subgroups()
        for H in subgroups:
            L=len(H).bit_length()-1
            T=int(sum(G.T[h,h]==0 for h in H)).bit_length()-1
            b=L-T;a=2*T-L
            assert a>=0 and b>=0 and 2**(a+2*b)==len(H)
            invariants=[2]*a+[4]*b
            schur=1
            for d,e in combinations_local(invariants):schur*=int(sp.gcd(d,e))
            hist[G.n//len(H)]+=schur
        other={int(k):v for k,v in hyperbolic[m-1]['phase_rank_histogram'].items()}
        assert sum(hist.values())==sum(other.values())
        morita.append(dict(m=m,untwisted_group_order=4**m,subgroups=len(subgroups),
            untwisted_phase_rank_histogram=dict(sorted(hist.items())),
            twisted_phase_rank_histogram=other,total_phases=sum(hist.values()),
            min_vacua_pair=[min(hist),min(other)]))
    save('morita_phase_counts.json',dict(records=morita,
        grade='Independent subgroup enumeration and abelian Schur-multiplier formula; duality is a cited construction.'))
    print('Group certificates: PASS',len(records),'presentations;',len(walls),'walls;',len(sequences),'sequences')


def combinations_local(values):
    return ((values[i],values[j]) for i in range(len(values)) for j in range(i+1,len(values)))


if __name__=='__main__':run()
