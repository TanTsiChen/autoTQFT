"""Fiber-product certificates, sequential condensations, and rank-law audits."""
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import product
from math import prod
import json
import sympy as sp
from exact_groups import Group, symmetric, dihedral, sl2, agl_prime
from search import save, class_lower, power_covers, fibonacci_power_covers


def normal_quotient_labels(g, normal):
    assert g.normal(normal)
    labels={}
    for a in range(g.n):
        if a not in labels:
            new=max(labels.values(),default=-1)+1
            for x in g.T[a,list(normal)]:
                labels[int(x)]=new
    return labels


def triple_patterns(g, normal):
    labels=normal_quotient_labels(g,normal)
    counts=Counter()
    for c in range(g.n):
        central=g.centralizer(c)
        for a in central:
            for b in central:
                if g.T[a,b]==g.T[b,a]:
                    counts[labels[a],labels[b],labels[c]]+=1
    return counts


def fiber_family(g, normal):
    h=len(normal)
    q=g.n//h
    t=len(g.classes(normal))
    patterns=triple_patterns(g,normal)
    pair_patterns=Counter()
    # Number of conjugacy classes of Q, by explicit conjugation on cosets.
    labels=normal_quotient_labels(g,normal)
    for a,b in product(range(g.n),repeat=2):
        if g.T[a,b]==g.T[b,a]:
            pair_patterns[labels[a],labels[b]]+=1
    rem=set(labels.values()); kq=0
    while rem:
        a=next(a for a in range(g.n) if labels[a]==min(rem))
        rem-={labels[int(g.conj[x,a])] for x in range(g.n)}
        kq+=1
    rows=[]
    for k in list(range(1,31))+[50,100]:
        numerator=sum(v**k for v in patterns.values())
        order=q*h**k
        assert numerator%order==0
        rank=numerator//order
        assert fibonacci_power_covers(rank-1,order*order)
        cp=sum(v**k for v in pair_patterns.values())
        assert cp%order==0
        classes=cp//order
        assert fibonacci_power_covers(classes-1,order)
        electric_lower=t**k+classes-1
        magnetic_lower=classes+kq-1
        assert fibonacci_power_covers(electric_lower-1,q*h**(2*k))
        assert fibonacci_power_covers(magnetic_lower-1,order*q)
        rows.append(dict(k=k,order=str(order),classes=str(classes),double_rank=str(rank),
                         electric_kernel_wall_rank_lower=str(electric_lower),
                         magnetic_kernel_wall_rank_lower=str(magnetic_lower),pass_bound=True))
    tail=None
    for k in range(1,51):
        lower_classes=(t**k+q-1)//q+kq-1
        exponent=2*lower_classes-2
        step=2*(t-1)*(t**k//q)
        if (power_covers(3,exponent,q*q*h**(2*k)) and
                power_covers(3,step,h*h)):
            tail=k
            break
    assert tail is not None
    # The class lower bound can be weak for small k; the exact pattern
    # certificate supplies the complete prefix before this tail.
    return dict(group=g.name,kernel_order=h,quotient_order=q,
                kernel_classes=t,quotient_classes=kq,
                commuting_pair_pattern_counts=[dict(pattern=k,count=v)
                                                for k,v in sorted(pair_patterns.items())],
                commuting_triple_pattern_counts=[dict(pattern=k,count=v)
                                                for k,v in sorted(patterns.items())],
                rows=rows,all_k_tail_starts=tail,
                proof='k(G_k)>=ceil(k(H)^k/|Q|)+k(Q)-1; '
                      'the exponent increments dominate 2 log_3 |H| from the recorded cutoff.')


def a13_replay():
    g=dihedral(20)
    normal=frozenset(i for i,(a,b) in enumerate(g.elements) if a%2==0)
    labels={i:a%2 for i,(a,b) in enumerate(g.elements)}
    n1=Counter();n2=Counter()
    for c in range(g.n):
        pairs=defaultdict(Counter)
        central=g.centralizer(c)
        for a in central:
            for b in central:
                comm=int(g.T[g.T[g.T[a,b],g.inv[a]],g.inv[b]])
                pa,pb=labels[a],labels[b]
                pairs[comm][pa,pb]+=1
                if comm==g.e:
                    n1[pa,pb,labels[c]]+=1
        for x,counts in pairs.items():
            for (a,b),v in counts.items():
                for (d,e),w in pairs[int(g.inv[x])].items():
                    n2[a,b,d,e,labels[c]]+=v*w
    assert n1[0,0,0]//20==64
    rows=[]
    for k in [1,2,24,25,50,100]:
        order=2*20**k
        z1=Fraction(sum(v**k for v in n1.values()),order)
        z2=Fraction(sum(v**k for v in n2.values()),order)
        assert z1.denominator==z2.denominator==1
        assert z1==(64**k+7*52**k)//2
        child_z1=64**k
        child_z2=Fraction(n2[0,0,0,0,0],20)**k
        delta=z2*child_z1-z1*child_z2
        assert (delta<0)==(k>=25)
        rows.append(dict(k=k,rank=str(z1),genus2=str(z2),old_A13_delta=str(delta),
                         old_A13_pass=delta>=0,new_rank_dimension_pass=
                         fibonacci_power_covers(z1.numerator-1,order*order)))
    save('a13_independent_replay.json',dict(rows=rows,
         genus1_patterns=[dict(pattern=k,count=v) for k,v in sorted(n1.items())],
         genus2_patterns=[dict(pattern=k,count=v) for k,v in sorted(n2.items())]))
    return g,normal


def restrict(g, h):
    return Group('subgroup_of_'+g.name,sorted(h),lambda a,b:int(g.T[a,b]),g.e)


def subgroup_double_rank(g, h):
    return sum(len(g.classes(g.centralizer(min(cl),h))) for cl in g.classes(h))


def chains():
    cases=[]
    for g in [symmetric(4),symmetric(5,True)]:
        if g.n==24:
            h=frozenset(i for i,p in enumerate(g.elements)
                        if sum(p[a]>p[b] for a in range(4) for b in range(a+1,4))%2==0)
        else:
            h=frozenset(i for i,p in enumerate(g.elements) if p[-1]==4)
        n=frozenset(a for a in h if g.T[a,a]==g.e)
        cases.append((g,h,n))
    g=sl2(3)
    h=frozenset(a for a in range(g.n) if g.T[g.T[a,a],g.T[a,a]]==g.e)
    n=frozenset(a for a in range(g.n) if len(g.centralizer(a))==g.n)
    cases.append((g,h,n))
    g=agl_prime(7)
    h=frozenset(i for i,(a,b) in enumerate(g.elements) if a in [1,2,4])
    n=frozenset(i for i,(a,b) in enumerate(g.elements) if a==1)
    cases.append((g,h,n))
    rows=[]
    for g,h,n in cases:
        sub=restrict(g,h)
        normal=frozenset(sub.index[a] for a in n)
        assert sub.normal(normal)
        q=len(h)//len(n)
        er,_=g.wall_rank(h)
        mr=sub.magnetic_wall_rank(normal)
        row=dict(group=g.name,order=g.n,H_order=len(h),N_order=len(n),quotient_order=q,
                 electric_algebra_dimension=g.n//len(h),magnetic_algebra_dimension=len(n),
                 parent_double_rank=g.double_rank(),intermediate_double_rank=sub.double_rank(),
                 electric_wall_rank=er,magnetic_wall_rank=mr,
                 dimensions=[g.n*g.n,len(h)**2,q*q])
        assert fibonacci_power_covers(er-1,g.n*len(h))
        assert fibonacci_power_covers(mr-1,len(h)*q)
        # These quotients are C3, C3, V4, C3, hence pointed doubles.
        assert q in [3,4]
        row['final_double_rank']=q*q
        rows.append(row)
    # omega on C2^3 inflated from the first C2. H=<e0,e1>, N=<e1>.
    # This is DS x TC x TC -> DS x TC -> DS.
    twisted=dict(group='C2^3',omega_exponent='a0*b0*c0 mod 2',
                 H='span(e0,e1)',N='span(e1)',
                 phase_ranks=[64,16,4],phase_dimensions=[64,16,4],
                 algebra_dimensions=[2,2],wall_ranks=[32,8],wall_dimensions=[32,8],
                 grade='explicit product construction with omega inflated from the quotient')
    els=list(product(range(2),repeat=3))
    def w(a,b,c):return a[0]*b[0]*c[0]
    def add(a,b):return tuple(x^y for x,y in zip(a,b))
    assert all((w(b,c,d)-w(add(a,b),c,d)+w(a,add(b,c),d)-w(a,b,add(c,d))+w(a,b,c))%2==0
               for a,b,c,d in product(els,repeat=4))
    save('sequential_condensations.json',dict(untwisted=rows,twisted=twisted))


def s6_wall_witness():
    g=symmetric(6)
    def cycle_type(p):
        rem=set(range(6));lengths=[]
        while rem:
            a=min(rem);b=p[a];size=1;rem.remove(a)
            while b!=a:
                rem.remove(b);size+=1;b=p[b]
            lengths.append(size)
        return tuple(sorted(lengths))
    x=[i for i,p in enumerate(g.elements) if cycle_type(p)==(6,)]
    h=frozenset(i for i,p in enumerate(g.elements) if p[5]==5)
    y=g.index[(1,2,3,5,4,0)]
    assert cycle_type(g.elements[y])==(1,5)
    assert g.elements[y][5]!=5
    factors=[a for a in x if int(g.T[g.inv[a],y]) in x]
    assert len(factors)==40
    assert len(g.centralizer(x[0],h))==len(g.centralizer(y,h))==1
    rank,_=g.wall_rank(h)
    save('s6_wall_replay.json',dict(parent_rank=g.double_rank(),wall_rank=rank,
         parent_dimension=720**2,wall_dimension=720*120,
         selected_multiplicity=len(factors),free_orbit_sizes=[120,120],
         rank_bound_pass=fibonacci_power_covers(rank-1,720*120),
         parent_max_multiplicity='13 cited from supplied kill, not recomputed by this script'))


def additional_scalar_checks():
    c=(5+sp.sqrt(5))/2
    # Exact rational upper bound using sin(pi/(k+2)) >= 2/(k+2).
    # The first levels use algebraic values; k>=3 has D <= (k+2)^3/8.
    wzw=[]
    for k in range(1,101):
        bound=sp.Rational((k+2)**3,8)
        if k==1:
            D=sp.Integer(2)
        elif k==2:
            D=sp.Integer(4)
        else:
            D=bound
        assert fibonacci_power_covers(k,D)
        wzw.append(dict(level=k,rank=k+1,dimension_or_bound=str(D),
                        grade='exact value' if k<=2 else 'rational analytic upper bound'))
    # For k>=3 the ratio of consecutive upper bounds <=(6/5)^3<c.
    assert sp.Rational(6,5)**3 < c
    thresholds=[]
    for n in range(1,13):
        B=sp.expand(c**n)
        def violates(k):
            m=k*n
            d=(m+sp.sqrt(m*m+4*n))/2
            answer=sp.simplify(n+d*d-B).is_positive
            assert answer is not None
            return answer
        lo,hi=0,1
        while not violates(hi):
            lo,hi=hi,2*hi
        while hi-lo>1:
            mid=(lo+hi)//2
            if violates(mid):hi=mid
            else:lo=mid
        k=hi
        thresholds.append(dict(group_order=n,first_violating_multiple=k,
                               first_violating_multiplicity=k*n,
                               categorical_existence='NOT asserted'))
    save('quantum_and_neargroup_checks.json',dict(su2=wzw,
         all_level_tail='D(SU2_k)<=(k+2)^3/8, k>=3; verify k=3 and use ratio < c.',
         near_group_thresholds=thresholds))


def main():
    g,n=a13_replay()
    families=[fiber_family(g,n)]
    g=symmetric(4,True)
    n=frozenset(a for a in range(g.n) if g.T[a,a]==g.e)
    families.append(fiber_family(g,n))
    g=sl2(3)
    n=frozenset(a for a in range(g.n) if g.T[g.T[a,a],g.T[a,a]]==g.e)
    families.append(fiber_family(g,n))
    g=symmetric(4)
    n=frozenset(a for a in range(g.n) if g.T[a,a]==g.e and len(g.centralizer(a))>=8)
    assert len(n)==4
    families.append(fiber_family(g,n))
    g=agl_prime(7)
    n=frozenset(i for i,(a,b) in enumerate(g.elements) if a==1)
    families.append(fiber_family(g,n))
    save('fiber_patterns.json',families)
    chains()
    s6_wall_witness()
    additional_scalar_checks()
    print('Completed deeper exact checks.',flush=True)


if __name__=='__main__':
    main()
