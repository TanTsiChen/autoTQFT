"""Finite-group controls, with exact multiplication/conjugacy calculations.

This is NOT the SmallGroups library and does NOT claim all isomorphism types
of order <=60. Analytic all-group arguments are separated in the write-up.
"""
from __future__ import annotations

import itertools as it
import json
import math
import os
from collections import Counter, deque
from pathlib import Path

import numpy as np
import sympy as sp

OUT = Path(__file__).resolve().parents[1] / "results"


class Group:
    def __init__(self, name, elements, multiply, identity, *, family):
        self.name = name; self.family = family
        elements = [identity] + [x for x in elements if x != identity]
        self.elements = elements; self.n = len(elements)
        index = {x:i for i,x in enumerate(elements)}
        self.t = np.array([[index[multiply(a,b)] for b in elements] for a in elements], dtype=np.int32)
        assert list(self.t[0]) == list(range(self.n))
        assert list(self.t[:,0]) == list(range(self.n))
        self.inv = np.array([int(np.where(self.t[i] == 0)[0][0]) for i in range(self.n)])
        assert all(self.t[self.inv[i],i] == 0 for i in range(self.n))
        # Check every associativity triple, using exact integer array indexing.
        for i in range(self.n):
            assert np.array_equal(self.t[self.t[i], :], self.t[i, self.t])
        self.associativity_triples = self.n**3

    def classes(self, subgroup=None, universe=None):
        H = np.array(list(range(self.n)) if subgroup is None else sorted(subgroup), dtype=np.int32)
        unseen = set(range(self.n) if universe is None else universe); classes = []
        while unseen:
            x = min(unseen)
            orbit = set(map(int, self.t[self.t[H,x], self.inv[H]]))
            assert orbit <= unseen
            unseen -= orbit; classes.append(sorted(orbit))
        return classes

    def centralizer(self, x, H=None):
        universe = range(self.n) if H is None else H
        return [h for h in universe if self.t[h,x] == self.t[x,h]]

    def double_rank(self, H=None):
        H = list(range(self.n)) if H is None else sorted(H)
        classes = self.classes(H,H)
        return sum(len(self.classes(C,C)) for c in classes for C in [self.centralizer(c[0],H)])

    def wall(self, H):
        classes = self.classes(H)
        r = sum(len(self.classes(C,C)) for c in classes for C in [self.centralizer(c[0],H)])
        return {"group": self.name, "H_order": len(H), "index": self.n//len(H),
                "H_conjugation_orbits": len(classes), "wall_rank": r,
                "wall_FPdim": self.n*len(H), "local_double_rank": self.double_rank(H),
                "integrality_reason": "simple dimensions [H:C_H(g)]*chi(1) are integers"}

    def subgroups(self):
        known = {frozenset([0]): ()}; queue = deque(known)
        while queue:
            H = queue.popleft()
            for g in range(self.n):
                if g in H: continue
                gens = known[H] + (g,)
                K = {0}; todo = [0]
                while todo:
                    a = todo.pop()
                    for b in gens:
                        ab = int(self.t[a,b])
                        if ab not in K: K.add(ab); todo.append(ab)
                K = frozenset(K)
                if K not in known: known[K] = gens; queue.append(K)
        return sorted(known, key=lambda h:(len(h),sorted(h)))

    def normal(self, H):
        H = set(H)
        return all(set(map(int,self.t[self.t[g,sorted(H)],self.inv[g]])) == H
                   for g in range(self.n))

    def quotient(self, H):
        H = sorted(H); remaining = set(range(self.n)); cosets = []
        while remaining:
            g = min(remaining); c = set(map(int, self.t[g,H])); remaining -= c; cosets.append(sorted(c))
        which = {x:i for i,c in enumerate(cosets) for x in c}
        t = [[which[int(self.t[c[0],d[0]])] for d in cosets] for c in cosets]
        return Group(self.name+"/N"+str(len(H)), range(len(cosets)), lambda a,b:t[a][b], 0,
                     family="quotient")

    def record(self):
        cs = self.classes()
        orders = []
        for x in range(self.n):
            y = x; d = 1
            while y:
                y = int(self.t[y,x]); d += 1
            orders.append(d)
        return {"name": self.name, "family": self.family, "order": self.n,
                "Rep_rank": len(cs), "double_rank": self.double_rank(),
                "double_FPdim": self.n*self.n,
                "class_sizes": sorted(len(c) for c in cs),
                "element_order_histogram": dict(Counter(orders)),
                "associativity_triples": self.associativity_triples}


def partitions(n, floor=1):
    if n == 0: yield ()
    for a in range(floor,n+1):
        for q in partitions(n-a,a): yield (a,)+q


def abelian_types(order):
    factors = list(sp.factorint(order).items())
    choices = [[tuple(p**a for a in t) for t in partitions(e)] for p,e in factors]
    for pieces in it.product(*choices):
        yield tuple(a for piece in pieces for a in piece)


def cyclic_product(factors):
    elems = list(it.product(*(range(n) for n in factors)))
    return Group("x".join("C"+str(n) for n in factors) or "1", elems,
       lambda a,b:tuple((x+y)%n for x,y,n in zip(a,b,factors)), (0,)*len(factors), family="abelian")


def dihedral(n):
    return Group("Dih("+str(2*n)+")", list(it.product(range(n),range(2))),
                 lambda x,y:((x[0]+(-1)**x[1]*y[0])%n,(x[1]+y[1])%2),(0,0),family="dihedral")


def dicyclic(n):
    return Group("Dic("+str(4*n)+")", list(it.product(range(2*n),range(2))),
                 lambda x,y:((x[0]+(-1)**x[1]*y[0]+n*x[1]*y[1])%(2*n),(x[1]+y[1])%2),
                 (0,0),family="dicyclic")


def perm_group(n, even=False):
    def parity(a):return sum(a[i]>a[j] for i in range(n) for j in range(i+1,n))%2
    elems = [a for a in it.permutations(range(n)) if not even or not parity(a)]
    return Group(("A" if even else "S")+str(n),elems,lambda a,b:tuple(a[b[j]] for j in range(n)),
                 tuple(range(n)),family="alternating" if even else "symmetric")


def sl2(p, projective=False):
    def canon(a):return min(a,tuple((-x)%p for x in a)) if projective else a
    def mul(a,b):
        return canon(((a[0]*b[0]+a[1]*b[2])%p,(a[0]*b[1]+a[1]*b[3])%p,
                      (a[2]*b[0]+a[3]*b[2])%p,(a[2]*b[1]+a[3]*b[3])%p))
    elems = sorted({canon(a) for a in it.product(range(p),repeat=4) if (a[0]*a[3]-a[1]*a[2])%p==1})
    return Group(("PSL" if projective else "SL")+"(2,"+str(p)+")",elems,mul,canon((1,0,0,1)),family="matrix")


def extraspecial(p,n):
    def mul(a,b):
        return tuple((a[j]+b[j])%p for j in range(2*n))+(
            (a[-1]+b[-1]+sum(a[j]*b[n+j] for j in range(n)))%p,)
    return Group("Heis("+str(p)+","+str(n)+")",list(it.product(range(p),repeat=2*n+1)),mul,
                 (0,)*(2*n+1),family="extraspecial")


def affine(q):
    if sp.isprime(q):
        add=lambda a,b:(a+b)%q; mul=lambda a,b:a*b%q
    elif q in (4,8):
        poly={4:7,8:11}[q]
        add=lambda a,b:a^b
        def mul(a,b):
            out=0
            while b:
                if b&1:out^=a
                a<<=1;b>>=1
                if a&q:a^=poly
            return out
    elif q==9:
        add=lambda a,b:((a%3+b%3)%3)+3*((a//3+b//3)%3)
        mul=lambda a,b:((a%3*(b%3)-a//3*(b//3))%3)+3*((a%3*(b//3)+a//3*(b%3))%3)
    else:raise ValueError(q)
    return Group("AGL(1,"+str(q)+")",list(it.product(range(q),range(1,q))),
        lambda x,y:(add(x[0],mul(x[1],y[0])),mul(x[1],y[1])),(0,1),family="affine")


def main():
    assert os.environ.get("CONDA_DEFAULT_ENV") == "instrMCPdev"
    records=[]; walls=[]; magnetic=[]; subgroup_records=[]
    # Abelian types are checked from their invariant factors; no redundant tables.
    for n in range(1,61):
        for factors in abelian_types(n):
            assert math.prod(factors)==n
            records.append({"name":"x".join("C"+str(a) for a in factors) or "1",
               "family":"abelian", "order":n,"Rep_rank":n,"double_rank":n*n,
               "double_FPdim":n*n,"invariant_factors_prime_primary":factors,
               "method":"exact abelian formula"})
    nonabelian = [dihedral(n) for n in range(3,31)]
    nonabelian += [dicyclic(n) for n in range(2,16)]
    nonabelian += [perm_group(n) for n in range(3,7)] + [perm_group(4,True),perm_group(5,True)]
    nonabelian += [sl2(3),sl2(7,True)]
    nonabelian += [affine(q) for q in (3,4,5,7,8,9,11,13)]
    nonabelian += [extraspecial(p,n) for p,n in ((2,1),(2,2),(3,1),(5,1))]
    for G in nonabelian:
        record=G.record(); records.append(record)
        if G.family=="symmetric":
            H=[i for i,x in enumerate(G.elements) if x[0]==0]
            walls.append(G.wall(H))
        if G.family=="affine":
            H=[i for i,x in enumerate(G.elements) if x[0]==0]
            walls.append(G.wall(H))
        if G.n<=60:
            subgroups=G.subgroups()
            for H in subgroups:
                walls.append(G.wall(H))
                normal=G.normal(H)
                subgroup_records.append({"group":G.name,"H":sorted(H),"normal":normal,
                                         "H_order":len(H),"index":G.n//len(H)})
                if normal:
                    Q=G.quotient(H)
                    magnetic.append({"group":G.name,"N_order":len(H),"quotient_order":Q.n,
                                     "quotient_double_rank":Q.double_rank()})
        print(G.name,G.n,record["Rep_rank"],record["double_rank"],flush=True)
    lookup={r["name"]:r for r in records}
    assert [lookup['S'+str(n)]["double_rank"] for n in range(3,7)]==[8,21,39,92]
    assert lookup["A5"]["double_rank"]==22
    assert lookup["PSL(2,7)"]["double_rank"]==32
    assert lookup["AGL(1,7)"]["order"]==42
    # The rank-25 odd-dimensional equality/exception control is C7:C3, not AGL(1,7).
    F21=Group("C7:C3",list(it.product(range(7),range(3))),
        lambda x,y:((x[0]+pow(2,x[1],7)*y[0])%7,(x[1]+y[1])%3),(0,0),family="Frobenius")
    f21=F21.record(); assert f21["double_rank"]==25;records.append(f21)
    payload={"groups":records,"walls":walls,"magnetic":magnetic,"subgroups":subgroup_records,
       "coverage":{"abelian_isomorphism_types_order_le60":sum(r["family"]=="abelian" for r in records),
          "group_presentations":len(records),"all_small_groups":False,
          "wall_records":len(walls),"magnetic_records":len(magnetic),
          "duplicates":"Named presentations can be isomorphic; totals are not isomorphism counts."},
       "scope":"Class counts and wall orbit/stabilizer ranks. No rounded characters, no claimed enumeration of F/R data or all twists.",
       "candidate_B816":"For integral modular M in this corpus, sVec x M has eight integral extensions by the known split theorem; counts are structural, not newly classified by the script."}
    (OUT/"group_corpus.json").write_text(json.dumps(payload,indent=2)+"\n")
    print(json.dumps(payload["coverage"]),flush=True)


if __name__=="__main__":main()
