"""Exact group searches: permutation conjugacy, binary M22 modules, Lie rank one.

The M22 starting generators are the user-supplied independently checked
generators. Their closure and conjugacy classes are recomputed here using a
different (bytes/orbit) implementation. No floating character table is used.
"""
from collections import Counter, deque
from itertools import combinations, product
from math import gcd
import json
import math
import sys
from common import ROOT, OUT, covers, save, group_row


def compose(a,b):
    return b.translate(a+bytes(range(len(a),256)))


def inverse(a):
    r=bytearray(len(a))
    for i,j in enumerate(a):r[j]=i
    return bytes(r)


def closure(gs, limit=2000000):
    n=len(gs[0]);identity=bytes(range(n));els=[identity];seen={identity}
    trans=[g+bytes(range(n,256)) for g in gs]
    for a in els:
        for t in trans:
            b=a.translate(t)
            if b not in seen:
                seen.add(b);els.append(b)
                if len(els)>limit:raise RuntimeError('Closure limit exceeded')
    return els


def conjugacy(els,gs, representatives=False):
    n=len(gs[0]);remaining=set(els);classes=[]
    maps=[(g+bytes(range(n,256)),inverse(g)) for g in gs]
    while remaining:
        start=min(remaining);remaining.remove(start);orbit=[start]
        for a in orbit:
            for t,iv in maps:
                ag=a.translate(t)
                b=bytes(ag[j] for j in iv)
                if b in remaining:remaining.remove(b);orbit.append(b)
        classes.append((start,len(orbit)))
    if representatives:return classes
    return len(classes),sorted(v for a,v in classes)


def cyc(n,*cycles):
    a=bytearray(range(n))
    for cycle in cycles:
        for i,j in zip(cycle,cycle[1:]+cycle[:1]):a[i]=j
    return bytes(a)


def subgroup_from_candidates(candidates,n):
    gs=[];seen={bytes(range(n))};els=list(seen)
    for g in candidates:
        if g not in seen:
            gs.append(g);els=closure(gs);seen=set(els)
    return els,gs


def orbit_stabilizers(gs,action,points):
    """Schreier generators; all stabilizer class counts computed exactly."""
    n=len(gs[0]);remaining=set(points);rows=[]
    while remaining:
        v=min(remaining);remaining.remove(v)
        transversal={v:bytes(range(n))};orbit=[v];candidates=[]
        for x in orbit:
            for g in gs:
                y=action(g,x)
                t=compose(g,transversal[x])
                if y not in transversal:
                    transversal[y]=t;orbit.append(y);remaining.remove(y)
                else:candidates.append(compose(inverse(transversal[y]),t))
        els,hs=subgroup_from_candidates(candidates,n)
        if not hs:hs=[bytes(range(n))]
        k,sizes=conjugacy(els,hs)
        rows.append(dict(representative=v,orbit=len(orbit),stabilizer_order=len(els),
                         stabilizer_classes=k,class_sizes=sizes))
    return rows


def m22_modules(gs,els):
    n=22
    def on_mask(g,x):
        out=0
        while x:
            b=x&-x;out|=1<<g[b.bit_length()-1];x-=b
        return out
    # Find the Witt S(3,6,22) hexads from the 6-subset orbit of length 77.
    todo={sum(1<<i for i in s) for s in combinations(range(n),6)}
    hexads=None;orbit_sizes=[]
    while todo:
        x=min(todo);todo.remove(x);orb=[x]
        for v in orb:
            for g in gs:
                w=on_mask(g,v)
                if w in todo:todo.remove(w);orb.append(w)
        orbit_sizes.append(len(orb))
        if len(orb)==77:hexads=orb
    assert hexads is not None
    incidence=Counter(t for h in hexads for t in combinations([i for i in range(n) if h>>i&1],3))
    assert len(incidence)==1540 and set(incidence.values())=={1}
    basis={}
    for h in hexads:
        x=((1<<n)-1)^h
        while x:
            j=x.bit_length()-1
            if j in basis:x^=basis[j]
            else:basis[j]=x;break
    basis=list(basis.values());assert len(basis)==10
    code=[0]
    for b in basis:code += [x^b for x in code]
    assert len(set(code))==1024
    code_index={x:i for i,x in enumerate(code)}
    assert Counter(x.bit_count() for x in code)=={0:1,8:330,12:616,16:77}
    direct=orbit_stabilizers(gs,on_mask,code)
    matrices={g:[code_index[on_mask(inverse(g),b)] for b in basis] for g in gs}
    def dual_action(g,x):
        return sum(((x&b).bit_count()%2)<<i for i,b in enumerate(matrices[g]))
    dual=orbit_stabilizers(gs,dual_action,range(1024))
    for records in [direct,dual]:
        assert sum(r['orbit'] for r in records)==1024
        assert all(r['orbit']*r['stabilizer_order']==443520 for r in records)
    # For V semidirect H, the character formula uses the H-orbits on V*.
    out=[]
    for name,records in [('dual-shortened-Golay',direct),('shortened-Golay',dual)]:
        out.append(group_row('2^10:M22 ('+name+')',443520*1024,
                            sum(r['stabilizer_classes'] for r in records),
                            'EXACT_COMPUTED_LITTLE_GROUPS',orbits_on_dual=records))
    save('m22_modules.json',dict(rows=out,six_subset_orbits=sorted(orbit_sizes),
         code_basis=basis,code_weight_distribution=dict(Counter(x.bit_count() for x in code)),
         explanation='Split extensions only; both dual 10-dimensional binary modules tested.'))
    print('M22 modules',[(r['name'],r['classes']) for r in out],flush=True)
    return out,hexads


def m22_automorphism(gs,els,hexads):
    import networkx as nx
    graph=nx.Graph()
    for i in range(22):graph.add_node(i,color=i if i<3 else 3)
    for j,h in enumerate(hexads):
        graph.add_node(22+j,color=4)
        graph.add_edges_from((i,22+j) for i in range(22) if h>>i&1)
    gm=nx.algorithms.isomorphism.GraphMatcher(graph,graph,
                node_match=nx.algorithms.isomorphism.categorical_node_match('color',None))
    eset=set(els);outer=None
    for iso in gm.isomorphisms_iter():
        p=bytes(iso[i] for i in range(22))
        if p not in eset:outer=p;break
    assert outer is not None
    extgs=gs+[outer];ext=closure(extgs)
    assert len(ext)==887040
    k,sizes=conjugacy(ext,extgs)
    row=group_row('M22:2',len(ext),k,'EXACT_COMPUTED_WITT_DESIGN_AUTOMORPHISM',
                  generators=[list(g) for g in extgs],class_sizes=sizes)
    save('m22_automorphism.json',row)
    print('M22:2',k,flush=True)
    return row


def permutation_search():
    m22=[cyc(22,*[tuple(i-1 for i in c) for c in [(1,13),(2,8),(3,16),(4,12),(6,22),(7,17),(9,10),(11,14)]]),
         cyc(22,*[tuple(i-1 for i in c) for c in [(1,22,3,21),(2,18,4,13),(5,12),(6,11,7,15),(8,14,20,10),(17,19)]])]
    examples={'M11':[cyc(11,tuple(range(11))),cyc(11,(2,6,10,7),(3,9,4,5))], 'M22':m22}
    rows=[]
    for name,gs in examples.items():
        els=closure(gs);k,sizes=conjugacy(els,gs)
        row=group_row(name,len(els),k,'EXACT_COMPUTED_PERMUTATION_ORBITS',
                      generators=[list(g) for g in gs],class_sizes=sizes)
        rows.append(row);save('permutation_groups.json',rows)
        print(name,len(els),k,flush=True)
        if name=='M22':
            extra,hexads=m22_modules(gs,els);rows+=extra
            save('permutation_groups.json',rows)
            rows.append(m22_automorphism(gs,els,hexads))
            save('permutation_groups.json',rows)
    return rows


def formula_groups():
    import sympy as sp
    rows=[]
    primepowers=sorted({p**e for p in list(sp.primerange(2,1025)) for e in range(1,11) if p**e<=1024})
    for q in primepowers:
        for name,order,k in [('PSL',q*(q*q-1)//gcd(2,q-1),q+1 if q%2==0 else (q+5)//2),
                             ('SL',q*(q*q-1),q+1 if q%2==0 else q+4),
                             ('PGL',q*(q*q-1),q+1 if q%2==0 else q+2)]:
            rows.append(group_row(f'{name}(2,{q})',order,k,'EXACT_STANDARD_RANK_ONE_CLASS_FORMULA'))
        # Frobenius groups (F_q,+):C_m; count from Clifford theory.
        for m in sp.divisors(q-1):
            rows.append(group_row(f'Frob({q}:{m})',q*m,m+(q-1)//m,'EXACT_FROBENIUS_FORMULA'))
    for p in [2,3,5,7,11]:
        for m in range(1,9):
            rows.append(group_row(f'extraspecial({p}^{2*m+1})',p**(2*m+1),p**(2*m)+p-1,
                                  'EXACT_EXTRASPECIAL_CLASS_FORMULA'))
    assert all(r['candidate_pass'] for r in rows)
    save('formula_groups.json',dict(rows=rows,maximum=max(rows,key=lambda r:r['log_ratio']),
         scope='Formula families, not a database of all groups of these orders.'))
    return rows


if __name__=='__main__':
    assert '<local-python-env>' in sys.executable
    formula_groups()
    permutation_search()
