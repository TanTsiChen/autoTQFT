"""Exact finite-group controls, with explicit non-exhaustive nonabelian scope."""
from collections import Counter
from itertools import product
from math import gcd, lcm
from pathlib import Path
import json
import datetime as dt
import numpy as np
import sympy as sp
from sympy.combinatorics.named_groups import SymmetricGroup, AlternatingGroup

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results'

def part_lists(n, hi=None):
    if n==0:
        yield []
    else:
        for a in range(min(n,hi or n),1-1,-1):
            for tail in part_lists(n-a,a): yield [a]+tail

def abelian_specs(bound):
    for order in range(1,bound+1):
        factors=list(sp.factorint(order).items())
        choices=[[tuple(p**a for a in part) for part in part_lists(e)] for p,e in factors]
        for choice in product(*choices):
            moduli=sum((list(x) for x in choice),[])
            yield order,moduli

def table_from(elements,multiply,identity):
    elements=[identity]+[g for g in elements if g!=identity]
    idx={g:i for i,g in enumerate(elements)}
    n=len(elements)
    t=np.empty((n,n),dtype=np.int32)
    for i,a in enumerate(elements):
        for j,b in enumerate(elements): t[i,j]=idx[multiply(a,b)]
    assert np.array_equal(t[0],np.arange(n)) and np.array_equal(t[:,0],np.arange(n))
    return t

def abelian(moduli):
    els=list(product(*(range(m) for m in moduli)))
    return table_from(els,lambda a,b:tuple((x+y)%m for x,y,m in zip(a,b,moduli)),tuple(0 for _ in moduli))

def dihedral(n):
    return table_from(list(product(range(n),range(2))),
                      lambda a,b:((a[0]+(-1)**a[1]*b[0])%n,(a[1]+b[1])%2),(0,0))

def dicyclic(m):
    return table_from(list(product(range(2*m),range(2))),
                      lambda a,b:((a[0]+(-1)**a[1]*b[0]+m*a[1]*b[1])%(2*m),(a[1]+b[1])%2),(0,0))

def permutation(group):
    els=[tuple(p(i) for i in range(group.degree)) for p in group.generate_schreier_sims()]
    return table_from(els,lambda a,b:tuple(a[i] for i in b),tuple(range(group.degree)))

def affine(p):
    els=list(product(range(1,p),range(p)))
    return table_from(els,lambda a,b:((a[0]*b[0])%p,(a[0]*b[1]+a[1])%p),(1,0))

def sl2(p,projective=False):
    def norm(a): return min(a,tuple(-x%p for x in a)) if projective else a
    els=sorted({norm(a) for a in product(range(p),repeat=4) if (a[0]*a[3]-a[1]*a[2])%p==1})
    def mul(a,b): return norm(((a[0]*b[0]+a[1]*b[2])%p,(a[0]*b[1]+a[1]*b[3])%p,
                              (a[2]*b[0]+a[3]*b[2])%p,(a[2]*b[1]+a[3]*b[3])%p))
    return table_from(els,mul,norm((1,0,0,1)))

def heisenberg(p,k):
    els=list(product(range(p),repeat=2*k+1))
    def mul(a,b):
        return tuple((x+y)%p for x,y in zip(a[:-1],b[:-1]))+((a[-1]+b[-1]+sum(a[j]*b[k+j] for j in range(k)))%p,)
    return table_from(els,mul,(0,)*(2*k+1))

def data(t):
    n=len(t)
    inv=np.array([int(np.where(t[i]==0)[0][0]) for i in range(n)])
    conjugates=np.array([t[t[i],inv[i]] for i in range(n)])
    def reps(H):
        unseen=set(H); ans=[]
        while unseen:
            h=min(unseen);ans.append(h)
            unseen.difference_update(map(int,conjugates[H,h]))
        return ans
    representatives=reps(list(range(n)))
    double_rank=0
    for g in representatives:
        H=np.where(t[g]==t[:,g])[0]
        double_rank+=len(reps(H))
    # T on simultaneous-conjugacy classes of commuting pairs.
    pair_orbit={}; orbit_reps=[]
    for g in range(n):
        for h in np.where(t[g]==t[:,g])[0]:
            if (g,int(h)) in pair_orbit: continue
            number=len(orbit_reps);orbit_reps.append((g,int(h)))
            for a,b in zip(conjugates[:,g],conjugates[:,h]): pair_orbit[int(a),int(b)]=number
    assert len(orbit_reps)==double_rank
    perm=[pair_orbit[g,int(t[g,h])] for g,h in orbit_reps]
    assert len(set(perm))==len(perm)
    unseen=set(range(len(perm))); cycles=Counter()
    while unseen:
        a=min(unseen); k=0
        while a in unseen:
            unseen.remove(a);a=perm[a];k+=1
        cycles[k]+=1
    orders=[]
    for g in range(n):
        x=g;k=1
        while x:
            x=int(t[x,g]);k+=1
        orders.append(k)
    exponent=lcm(*orders)
    assert all(exponent%m==0 for m in cycles)
    commutators=set(map(int,t[conjugates,inv[np.newaxis,:]].ravel()))
    derived={0};front=[0]
    while front:
        a=front.pop()
        for b in commutators:
            c=int(t[a,b])
            if c not in derived: derived.add(c);front.append(c)
    quotient_orders=[]
    for g in range(n):
        x=g;k=1
        while x not in derived: x=int(t[x,g]);k+=1
        quotient_orders.append(k)
    cyclic_charge_order=lcm(*quotient_orders)
    assert double_rank>=cyclic_charge_order**2
    # Selected electric walls: every cyclic subgroup plus the derived subgroup.
    subgroups={frozenset(derived),frozenset(range(n))}
    if n<=60:
        for g in range(n):
            H={0};x=g
            while x: H.add(x);x=int(t[x,g])
            subgroups.add(frozenset(H))
    wall_records=[]
    for Hset in subgroups:
        H=sorted(Hset)
        rankH=0
        for g in reps(H):
            central=[h for h in H if t[g,h]==t[h,g]]
            rankH+=len(reps(central))
        wall_records.append({"subgroup_order":len(H),"algebra_dimension":n//len(H),
                             "child_DH_rank":rankH,
                             "normal":all(set(map(int,conjugates[a,H]))==set(H) for a in range(n))})
    return {"order":n,"Rep_rank":len(representatives),"double_rank":double_rank,
            "exponent":exponent,"element_order_histogram":dict(Counter(orders)),
            "T_cycle_counts":dict(cycles),"derived_order":len(derived),
            "max_cyclic_electric_subgroup_order":cyclic_charge_order,
            "B908_electric_rank_floor":cyclic_charge_order**2,
            "tau_n_formula":"|G| sum_{d|n} number_of_elements_of_order_d; positive for every n",
            "selected_electric_walls":wall_records}

def main():
    records=[]
    def add(name,t,family):
        r=data(t);r.update(name=name,family=family);records.append(r)
        if len(records)%25==0: print(len(records),name,r['order'],r['double_rank'],flush=True)
    for order,mods in abelian_specs(60): add(' x '.join('C'+str(m) for m in mods) or '1',abelian(mods),'all_abelian_order_le_60')
    for n in range(3,31): add('Dih('+str(n)+')',dihedral(n),'dihedral')
    for m in range(2,16): add('Dic('+str(m)+')',dicyclic(m),'dicyclic')
    for n in (3,4,5,6): add('S'+str(n),permutation(SymmetricGroup(n)),'symmetric')
    for n in (4,5): add('A'+str(n),permutation(AlternatingGroup(n)),'alternating')
    for p in (3,5,7,11,13,17,19,23,29,31): add('AGL(1,'+str(p)+')',affine(p),'affine_prime_field')
    for p in (3,5): add('SL(2,'+str(p)+')',sl2(p),'Lie_type')
    add('PSL(2,7)',sl2(7,True),'Lie_type')
    for p,k in ((3,1),(5,1),(3,2)): add(f'Heis({p},{k})',heisenberg(p,k),'extraspecial')
    totals={"records":len(records),"records_order_le_60":sum(r['order']<=60 for r in records),
            "abelian_isomorphism_types_order_le_60":sum(r['family']=='all_abelian_order_le_60' for r in records),
            "selected_electric_walls":sum(len(r['selected_electric_walls']) for r in records),
            "nonabelian_exhaustive":False,"duplicates_across_presentations_possible":True,
            "sporadic_enumeration":False,"all_group_structural_coverage":True,
            "timestamp_utc":dt.datetime.now(dt.timezone.utc).isoformat()}
    (OUT/'groups.json').write_text(json.dumps({"coverage":totals,"records":records},indent=2)+'\n')
    print(json.dumps(totals),flush=True)

if __name__=='__main__': main()
