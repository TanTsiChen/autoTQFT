"""Construct the exact corpus and persist each stage before further work."""
from collections import Counter
from itertools import product
from math import gcd, prod
from pathlib import Path
import json
import numpy as np
import sympy as sp
from exact_groups import (abelian, cyclic, dihedral, dicyclic, direct,
    finite_field_affine, heisenberg, hist_stats, metacyclic, sl2, symmetric)

OUT = Path(__file__).resolve().parents[1] / "results"


def save(name, value):
    (OUT / name).write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")


def partitions(n, lower=1):
    if n == 0:
        yield ()
    for a in range(lower, n+1):
        for rest in partitions(n-a, a):
            yield (a,) + rest


def abelian_types(n):
    fs = list(sp.factorint(n).items())
    for choices in product(*(list(partitions(a)) for p, a in fs)):
        yield [int(p)**a for (p, _), part in zip(fs, choices) for a in part]


def psl_formula(q):
    rep=Counter({1:1,q:1})
    if q % 2 == 0:
        rep[q-1] += q//2
        rep[q+1] += (q-2)//2
        order=q*(q*q-1)
        dd=rep.copy()
        dd[q*q-1] += q
        dd[q*(q+1)] += (q-2)*(q-1)//2
        dd[q*(q-1)] += q*(q+1)//2
    else:
        order=q*(q*q-1)//2
        if q % 4 == 1:
            rep[(q+1)//2] += 2
            rep[q+1] += (q-5)//4
            rep[q-1] += (q-1)//4
        else:
            rep[(q-1)//2] += 2
            rep[q+1] += (q-3)//4
            rep[q-1] += (q-3)//4
        dd=rep.copy()
        dd[(q*q-1)//2] += 2*q
        for t in [(q-1)//2,(q+1)//2]:
            dd[order//t] += t*((t-1)//2)
            if t % 2 == 0:
                dd[order//(2*t)] += 4
                dd[order//t] += t//2-1
    rep={d:m for d,m in rep.items() if m}
    dd={d:m for d,m in dd.items() if m}
    assert sum(d*d*m for d,m in rep.items()) == order
    assert sum(d*d*m for d,m in dd.items()) == order**2
    return {"name":f"PSL(2,{q})", "order":order,"degrees_rep":rep,"degrees_double":dd,
            "source":"standard rank-one Lie group character and centralizer formulas; checked at q=3,4,5,7,9 against explicit groups where available"}


def symmetric_degrees(n):
    out=Counter()
    for part in partitions(n):
        shape=part[::-1]
        hooks=[]
        for i,row in enumerate(shape):
            for j in range(row):
                hooks.append(row-j+sum(r>j for r in shape[i+1:]))
        d=int(sp.factorial(n))//prod(hooks)
        out[d]+=1
    assert sum(d*d*m for d,m in out.items()) == sp.factorial(n)
    return dict(out)


def frobenius_formula(v,m):
    assert (v-1) % m == 0 and m>1
    rep={1:m,m:(v-1)//m}
    dd={1:m,m:(v*v-1)//m,v:m*(m-1)}
    wall={1:m*m,m:v-1}
    assert hist_stats(rep)["dimension"] == v*m
    assert hist_stats(dd)["dimension"] == v*v*m*m
    assert hist_stats(wall)["dimension"] == v*m*m
    return {"kernel_order":v,"complement_order":m,"degrees_rep":rep,
            "degrees_double":dd,"degrees_complement_wall":wall}


def extra_formula(p,n):
    rep={1:p**(2*n),p**n:p-1}
    dd=Counter({1:p**(2*n+1)})
    if n==1:
        dd[p]=p**4-p
    else:
        dd[p]=p**(2*n-1)*(p**(2*n)-1)
        dd[p**n]=p**(2*n+1)*(p-1)
    assert hist_stats(rep)["dimension"] == p**(2*n+1)
    assert hist_stats(dd)["dimension"] == p**(4*n+2)
    return {"p":p,"n":n,"degrees_rep":rep,"degrees_double":dict(dd)}


def run():
    OUT.mkdir(exist_ok=True)
    records=[]
    objects={}
    def add(g,construction):
        if g.name in objects:
            return
        assert all(np.array_equal(g.t[g.t[x],:],g.t[x,g.t]) for x in range(g.n))
        row=g.record()
        triples=0
        for cl in g.classes:
            cc=list(g.centralizer(cl[0]))
            ct=g.t[np.ix_(cc,cc)]
            triples+=len(cl)*int(np.count_nonzero(ct==ct.T))
        assert triples==g.n*row['rank_double']
        row['associativity_exhaustively_checked']=True
        row['pairwise_commuting_triples']=triples
        row['rank_double_independently_counted']=True
        row["construction"]=construction
        row["stats_rep"]=hist_stats(g.degrees)
        row["stats_double"]=hist_stats(g.double_degrees)
        objects[g.name]=g
        records.append(row)
        if len(records)%25==0:
            print("Explicit group records",len(records),flush=True)
            save("groups.json",records)
    for n in range(1,61):
        for fs in abelian_types(n):
            add(abelian(fs) if fs else cyclic(1),"all abelian isomorphism types of this order")
    for n in range(3,31):
        add(dihedral(n),"dihedral presentation")
    for n in range(2,16):
        add(dicyclic(n),"dicyclic presentation")
    for n in range(3,61):
        for m in range(2,61//n+1):
            for a in range(2,n):
                if gcd(a,n)==1 and pow(a,m,n)==1:
                    add(metacyclic(n,m,a),"split cyclic-by-cyclic presentation; not deduplicated up to isomorphism")
    for n in range(2,7):
        add(symmetric(n),"permutations")
    for n in range(4,7):
        add(symmetric(n,True),"even permutations")
    for g in [sl2(3),sl2(5),sl2(7,True),heisenberg(2,2),heisenberg(3),heisenberg(5)]:
        add(g,"matrix or extraspecial coordinates")
    for p,pol in [(2,[1,1,1]),(2,[1,1,0,1]),(3,[1,0,1]),(2,[1,1,0,0,1])]:
        add(finite_field_affine(p,pol),"affine transformations of a verified finite field")
    for p in [3,5,7,11,13]:
        add(finite_field_affine(p,[0,1]),"affine transformations of a prime field")
    for a,b in [(dihedral(3),cyclic(2)),(dihedral(4),cyclic(2)),
                (dicyclic(2),cyclic(2)),(symmetric(4,True),cyclic(5)),(sl2(3),cyclic(2))]:
        add(direct(a,b),"direct product")
    save("groups.json",records)
    root_checks=[]
    for g in objects.values():
        roots=[sum(1 for o in g.orders if n%o==0) for n in range(1,g.record(False)['exponent']+1)]
        assert all(count%gcd(n,g.n)==0 for n,count in enumerate(roots,1))
        root_checks.append({'name':g.name,'root_counts_n_from_1':roots})
    save('classical_frobenius.json',root_checks)

    formula=[]
    for q in range(3,257):
        if len(sp.factorint(q))==1:
            row=psl_formula(q)
            for key in ["degrees_rep","degrees_double"]:
                row["stats_"+key[8:]]=hist_stats(row[key])
            formula.append(row)
    for q,name in [(3,"A4"),(4,"A5"),(5,"A5"),(7,"PSL(2,7)"),(9,"A6")]:
        row=psl_formula(q)
        assert row["degrees_rep"] == objects[name].degrees
        assert row["degrees_double"] == objects[name].double_degrees
    for n in range(2,31):
        hist=symmetric_degrees(n)
        if n<=6:
            assert hist == objects[f"S{n}"].degrees
        formula.append({"name":f"S{n}","order":int(sp.factorial(n)),"degrees_rep":hist,
                        "stats_rep":hist_stats(hist),"source":"exact hook-length formula; double not computed here"})
    # Standard ATLAS degree lists, with provenance limitation made explicit.
    for name,order,ds in [("M11",7920,[1,10,10,10,11,16,16,44,45,55]),
                         ("M22",443520,[1,21,45,45,55,99,154,210,231,280,280,385])]:
        hist=dict(Counter(ds))
        assert hist_stats(hist)["dimension"]==order
        formula.append({"name":name,"order":order,"degrees_rep":hist,"stats_rep":hist_stats(hist),
            "source":"standard ATLAS degree list, recalled; sum-of-squares checked, primary table NOT retrieved",
            "independent_table_verified":False})
    save("formula_groups.json",formula)

    walls=[]
    magnetic=[]
    cond=[]
    mckay=[]
    for name in ["S3","Dih(8)","Dic(8)","A4","S4","A5","SL(2,3)","AGL(1,8)"]:
        g=objects[name]
        normals=[h for h in g.subgroups if g.normal(h)]
        for normal in normals:
            mh=g.magnetic_wall_degrees(normal)
            magnetic.append({"group":name,"normal_subgroup_elements":sorted(normal),
                             "normal_subgroup_order":len(normal),"degrees":mh,"stats":hist_stats(mh)})
        for h in g.subgroups:
            hs=g.subgroup(h)
            wh=g.wall_degrees(h)
            walls.append({"group":name,"subgroup_elements":sorted(h),"subgroup_order":len(h),
                          "degrees":wh,"stats":hist_stats(wh)})
            for nn in normals:
                intersection=set(h)&set(nn)
                # Quotient in the H table uses its own element numbering.
                hh=sorted(h)
                quotient=hs.quotient([hh.index(x) for x in intersection])
                cond.append({"group":name,"H":sorted(h),"N":sorted(nn),
                    "cost":g.n//len(h)*len(intersection),"child_order":quotient.n,
                    "child_degrees":quotient.double_degrees,
                    "child_stats":hist_stats(quotient.double_degrees)})
        for p,a in sp.factorint(g.n).items():
            p=int(p)
            sylow=next(h for h in g.subgroups if len(h)==p**a)
            normalizer=[x for x in range(g.n) if set(map(int,g.t[g.t[x,list(sylow)],g.inv[x]])) == set(sylow)]
            ng=g.subgroup(normalizer)
            pp=lambda ds:sum(m for d,m in ds.items() if d % p)
            row={"group":name,"p":p,"normalizer_order":ng.n,
                 "rep_parent":pp(g.degrees),"rep_normalizer":pp(ng.degrees),
                 "double_parent":pp(g.double_degrees),"double_normalizer":pp(ng.double_degrees)}
            assert row["rep_parent"]==row["rep_normalizer"]
            assert row["double_parent"]==row["double_normalizer"]
            mckay.append(row)
        print("Wall, condensation, McKay completed",name,flush=True)
        save("walls.json",walls)
        save("magnetic_walls.json",magnetic)
        save("condensations.json",cond)
        save("mckay.json",mckay)
    for n in [5,6]:
        g=objects[f"S{n}"]
        from itertools import permutations
        h=[i for i,p in enumerate(permutations(range(n))) if p[-1]==n-1]
        wh=g.wall_degrees(h)
        walls.append({"group":g.name,"subgroup":"point stabilizer S"+str(n-1),
                      "subgroup_order":len(h),"degrees":wh,"stats":hist_stats(wh)})
    save("walls.json",walls)

    families={"frobenius_fiber_products":[],"extraspecial":[],"direct_product_checks":[],
              "dihedral_fiber_products":[]}
    for p,m in [(3,2),(5,2),(7,3),(11,5),(23,11),(29,7)]:
        for k in [1,2,3,10,25,100]:
            row=frobenius_formula(p**k,m)
            row.update({"p":p,"k":k,"construction":"(C_p:C_m) fiber product over C_m, k factors"})
            families["frobenius_fiber_products"].append(row)
    for p in [2,3,5,7,11]:
        for n in [1,2,3,10,25,100]:
            families["extraspecial"].append(extra_formula(p,n))
    for k in [1,2,3,25,100]:
        rank=(64**k+7*52**k)//2
        dim=4*400**k
        assert 32*rank <= 11*dim
        families["dihedral_fiber_products"].append({"k":k,"rank_double":rank,"dimension":dim,
            "rank_source":"supplied A13 fiber-product formula, independently checked at k=1 below",
            "ratio":str(sp.Rational(rank,dim))})
    assert objects["Dih(40)"].record()["rank_double"]==(64+7*52)//2
    for row in records:
        if row["stats_double"]["rho"]:
            for k in [2,25,100]:
                r=row["rank_double"]**k
                dim=row["order"]**(2*k)
                assert 32*r<=11*dim
                families["direct_product_checks"].append({"group":row["name"],"k":k,
                    "ratio":str(sp.Rational(r,dim)),"bound_holds":True})
    save("parametric.json",families)

    integral=[row["stats_double"] for row in records]
    integral += [row["stats_double"] for row in formula if "stats_double" in row]
    integral += [row["child_stats"] for row in cond]
    for s in integral:
        if s["rho"]:
            assert 32*s["rank"] <= 11*s["dimension"]
            assert len(s["rho"]) <= 2*s["sigma"]
    save("coverage.json",{"explicit_group_presentations":len(records),
        "explicit_presentations_order_at_most_60":sum(r["order"]<=60 for r in records),
        "abelian_order_at_most_60":"complete isomorphism types",
        "all_smallgroups_order_at_most_60":False,
        "formula_records":len(formula),"electric_walls":len(walls),"magnetic_walls":len(magnetic),"sequential_condensations":len(cond),
        "mckay_checks":len(mckay),"integral_modular_spectrum_checks":len(integral),
        "exact_method":"integer commutator-sum eigenvalues and exact family formulas",
        "sporadic_double_tables_retrieved":False})
    print(json.dumps(json.loads((OUT/"coverage.json").read_text()),indent=2),flush=True)


if __name__ == "__main__":
    run()
