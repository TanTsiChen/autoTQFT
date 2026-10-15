"""Rebuild the exact corpus and every card table. Run in <local-python-env>."""
import hashlib
import json
from collections import Counter
from fractions import Fraction as Q
from itertools import product
from math import gcd, isqrt
from pathlib import Path

import sympy as sp

from corpus import *
from exact import *

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"results"
OUT.mkdir(exist_ok=True)


def save(name,value):
    (OUT/name).write_text(json.dumps(value,indent=2,sort_keys=True,ensure_ascii=False)+"\n")


def log(message):print(message,flush=True)


def canon():
    rows=[]
    for rank in range(1,8):
        path=ROOT/"inputs"/"rings"/f"rings_rank{rank}.json"
        data=json.loads(path.read_text())
        for idx,r in enumerate(data["replay"]["rings"]):
            N=zero_tensor(rank)
            for a,b,c,m in r["N"]:N[int(a)-1][int(b)-1][int(c)-1]=m
            dual=[x-1 for x in r["dual"]]
            checks=check_ring(N,dual)
            inv=[i for i in range(rank) if sum(N[i][dual[i]])==1]
            rows.append({"id":f"rank{rank}-{idx:02d}","rank":rank,"grade":"RING_ONLY",
                         "source_sha256":hashlib.sha256(path.read_bytes()).hexdigest(),
                         "invertible_labels_1_based":[i+1 for i in inv],"checks":checks,
                         "condensates_or_categorification_inferred":False})
    assert len(rows)==115
    return rows


def main():
    cats={};operations=[]
    def add(C,full=True,gal=False):
        C.verify(exhaustive=full,spherical_not_fp=gal)
        cats[C.name]=C
        return C
    for k in range(1,17):add(su2(k))
    for k in [18,20,24,28]:add(su2(k))
    for k in [3,5,7,9]:add(subcategory(cats[f"SU(2)_{k}"],list(range(0,k+1,2)),f"SO(3)_{k}"))
    fib=add(subcategory(cats["SU(2)_3"],[0,2],"Fibonacci"))
    yl=add(galois(fib,3,"Yang-Lee"),gal=True)
    fibsquare=add(deligne(fib,fib,"Fibonacci^2"))
    for k in range(1,6):add(su3(k))
    add(su3(9,full=False))
    for nu in range(1,16,2):add(ising(nu))
    for n in range(2,12):
        for a in range(1,(2*n if n%2==0 else n)):
            if gcd(a,n)==1 and (n%2 or a%2):add(cyclic_metric(n,a))
    for n in range(2,7):
        for p in range(n):
            C=add(cyclic_double(n,p),full=n<=4)
            operations.extend(pointed_condensations(C))
    for name in ["S3","D8","Q8","A4","A5"]:
        C,op=group_double(name);add(C);operations.append(op)
    # Exact resolved S3 -> Z3 electric ungauging, including the confined sector.
    # Boundary columns: vacuum, two electric charges, six nonzero Z3 fluxes,
    # and the confined transposition orbit.
    s3=cats["D(S3)"];B=sp.zeros(8,10)
    B[0,0]=B[1,0]=1
    B[2,1]=B[2,2]=1
    B[3,9]=B[4,9]=1
    for j in range(3):B[5+j,3+2*j]=B[5+j,4+2*j]=1
    M=sp.Matrix([[s3.N[i][j][0]+s3.N[i][j][1] for j in range(8)] for i in range(8)])
    assert B*B.T==M
    boundary_dims=[1]*9+[3]
    assert all(sum(int(B[i,j])*boundary_dims[j] for j in range(10))==integer(s3.dims[i]) for i in range(8))
    operations.append({"parent":"D(S3)","algebra_labels":[("e",0),("e",1)],"algebra_dimension":2,
                       "child":"D(Z3)","child_rank":9,"child_dimension":9,"boundary_rank":10,"confined_count":1,
                       "branching_matrix":[list(map(int,B.row(i))) for i in range(8)],
                       "boundary_dimensions":boundary_dims,"local_columns":list(range(9)),
                       "grade":"OPERATION","existence":"Fun(S3/Z3), with exact S-matrix/Verlinde Gram check",
                       "checks":{"Gram_identity":True,"restriction_dimensions":True,"local_D":9,"wall_D":18}})
    # The other canonical Lagrangian boundary has wall Rep(S3). Restriction is
    # induction of each centralizer representation to S3.
    Bmag=sp.Matrix([[1,0,0],[0,1,0],[0,0,1],[1,0,1],[0,1,1],[1,1,0],[0,0,1],[0,0,1]])
    mag_support=[0,3,5]
    Mmag=sp.Matrix([[sum(s3.N[i][j][a] for a in mag_support) for j in range(8)] for i in range(8)])
    assert Bmag*Bmag.T==Mmag
    assert all(sum(int(Bmag[i,j])*[1,1,2][j] for j in range(3))==integer(s3.dims[i]) for i in range(8))
    operations.append({"parent":"D(S3)","algebra_labels":[s3.labels[i] for i in mag_support],"algebra_dimension":6,
                       "child":"Vec","child_rank":1,"child_dimension":1,"boundary":"Rep(S3)","boundary_rank":3,
                       "confined_count":2,"boundary_dimensions":[1,1,2],"local_columns":[0],
                       "branching_matrix":[list(map(int,Bmag.row(i))) for i in range(8)],"grade":"OPERATION",
                       "existence":"canonical Lagrangian from the Morita-equivalent Rep(S3) input",
                       "checks":{"Gram_identity":True,"restriction_dimensions":True}})
    for C in rep_examples():add(C)
    for k in [4,8,12,16,20,24,28]:operations.append(su2_simple_current(cats[f"SU(2)_{k}"]))
    operations.extend([ade_exception(cats["SU(2)_10"],"E6"),ade_exception(cats["SU(2)_28"],"E8"),su3_embedding5(cats["SU(3)_5"])])
    # The SU(3)_3 simple-current algebra is the D4 conformal embedding.
    C=cats["SU(3)_3"]
    J=lambda ab:(3-ab[0]-ab[1],ab[0])
    seen=set();sectors=[]
    for x in C.labels:
        if x in seen:continue
        orbit={x,J(x),J(J(x))};seen.update(orbit)
        ids=[C.labels.index(y) for y in sorted(orbit)]
        if len(orbit)==1:
            for s in range(3):sectors.append({"lifts":sorted(orbit),"resolution":s,"dimension":"1","local":True,"twist":"1/2"})
            assert C.dims[ids[0]]==field(C.n).convert(3)
        else:
            local=len({C.phases[i] for i in ids})==1
            sectors.append({"lifts":sorted(orbit),"dimension":pretty(C.dims[ids[0]]),"local":local,
                            "twist":str(C.phases[ids[0]]) if local else None})
    operations.append({"parent":C.name,"algebra_labels":[(0,0),(3,0),(0,3)],"algebra_dimension":"3",
                       "child":"SO(8)_1 (three-fermion metric group)","child_rank":4,"child_dimension":"4",
                       "boundary_rank":len(sectors),"confined_count":sum(not x["local"] for x in sectors),"sectors":sectors,
                       "grade":"OPERATION","existence":"simple-current Z3 algebra / SU(3)_3 subset SO(8)_1"})
    assert len(sectors)==6 and sum(s["local"] for s in sectors)==4
    # SU(3)_9 subset E6_1: verified local blocks, no full boundary reconstruction.
    C=cats["SU(3)_9"]
    vac=[(0,0),(9,0),(0,9),(4,4),(4,1),(1,4)]
    other=[(2,2),(2,5),(5,2)]
    A=sum(C.dims[C.labels.index(x)] for x in vac)
    assert all(C.phases[C.labels.index(x)]==0 for x in vac)
    assert all(C.phases[C.labels.index(x)]==Q(2,3) for x in other)
    assert sum(C.dims[C.labels.index(x)] for x in other)==A
    assert C.D==3*A*A
    operations.append({"parent":C.name,"algebra_labels":vac,"algebra_dimension":pretty(A),"child":"E6_1","child_rank":3,
                       "child_dimension":"3","local_lifts":[vac,other,other],"confined_sectors":"NOT_RECONSTRUCTED",
                       "grade":"OPERATION_LOCAL_DATA_ONLY","existence":"known conformal embedding SU(3)_9 subset E6_1"})
    log(f"Named category invariant fixtures: {len(cats)}; operation fixtures: {len(operations)}")
    # Products and nonunitary controls.
    II=add(deligne(cats["Ising(1)"],cats["Ising(1)"],"Ising(1)^2"))
    SU24sq=add(deligne(cats["SU(2)_4"],cats["SU(2)_4"],"SU(2)_4^2"))
    integralization24=order_two_condensation(SU24sq,SU24sq.labels.index((4,4)))
    assert integralization24["local_integral"]
    operations.append(integralization24)
    SU26sq=add(deligne(cats["SU(2)_6"],cats["SU(2)_6"],"SU(2)_6^2"))
    # SO(3)_3 x SO(3)_3 subset SO(9)_1, equivalently SU(2)_6 x SU(2)_6.
    supp=[(0,0),(2,4),(4,2),(6,6)]
    ids=[SU26sq.labels.index(x) for x in supp]
    A6=sum(SU26sq.dims[i] for i in ids)
    M6=sp.Matrix([[sum(SU26sq.N[i][j][a] for a in ids) for j in range(49)] for i in range(49)])
    cols6,rem6=nonnegative_gram_factor(M6)
    assert not any(rem6)
    B6=sp.Matrix.hstack(*cols6)
    assert B6*B6.T==M6
    d6=[sum(int(B6[i,j])*SU26sq.dims[i] for i in range(49))/A6 for j in range(B6.cols)]
    sectors6=[]
    for j in range(B6.cols):
        I=[i for i in range(49) if B6[i,j]];tw={SU26sq.phases[i] for i in I};local=len(tw)==1
        sectors6.append({"lifts":[SU26sq.labels[i] for i in I],"multiplicities":[int(B6[i,j]) for i in I],
                         "dimension":pretty(d6[j]),"local":local,"twist":str(next(iter(tw))) if local else None})
    assert sum(d*d for d in d6)*A6==SU26sq.D
    assert sum(d*d for d,s in zip(d6,sectors6) if s["local"])==field(SU26sq.n).convert(4)
    assert SU26sq.D==4*A6*A6
    operations.append({"parent":SU26sq.name,"algebra_labels":supp,"algebra_dimension":pretty(A6),"child":"Ising(9) = SO(9)_1",
                       "child_rank":3,"child_dimension":"4","boundary_rank":B6.cols,"confined_count":B6.cols-3,
                       "sectors":sectors6,"branching_matrix":[list(map(int,B6.row(i))) for i in range(49)],
                       "grade":"OPERATION","existence":"orthogonal level-rank conformal embedding SO(3)_3 x SO(3)_3 subset SO(9)_1"})
    FF=add(deligne(fib,galois(fib,-1),"Fibonacci x Fibonacci^rev"))
    YY=add(deligne(yl,galois(yl,-1),"Yang-Lee x Yang-Lee^rev"),gal=True)
    semions=add(deligne(cats["Metric(Z2,a=1)"],cats["Metric(Z2,a=1)"],"Semion^2"))
    # Three-fermion and its square, exact pointed fusion and quadratic refinement.
    N=zero_tensor(4)
    for i,j in product(range(4),repeat=2):N[i][j][i^j]=1
    tf=add(Category("Three-fermion",4,list(range(4)),[1]*4,[0,Q(1,2),Q(1,2),Q(1,2)],N,list(range(4)),"SO(8)_1"))
    tftf=add(deligne(tf,tf,"Three-fermion^2"))
    ops_tftf=pointed_condensations(tftf)
    assert any(o["child_rank"]==1 for o in ops_tftf)
    operations.extend(ops_tftf)
    # One explicitly resolved fermion-pair condensation for every Ising twist.
    square_ising=[]
    for nu in range(1,16,2):
        C=cats[f"Ising({nu})"]
        square_ising.append({"parent":C.name+"^2","algebra":"1 + psi x psi","algebra_dimension":2,
                             "child":f"Metric(Z4,a={nu%8})","child_rank":4,"child_dimension":4,"boundary_rank":6,"confined_count":2,
                             "sectors":[{"lifts":[[0,0],[1,1]],"dimension":"1","local":True,"twist":"0"},
                                        {"lifts":[[0,1],[1,0]],"dimension":"1","local":True,"twist":"1/2"},
                                        {"lifts":[[2,2]],"dimension":"1","local":True,"twist":str(Q(nu,8)%1),"resolution":"+"},
                                        {"lifts":[[2,2]],"dimension":"1","local":True,"twist":str(Q(nu,8)%1),"resolution":"-"},
                                        {"lifts":[[0,2],[1,2]],"dimension":"sqrt(2)","local":False},
                                        {"lifts":[[2,0],[2,1]],"dimension":"sqrt(2)","local":False}],
                             "grade":"OPERATION","existence":"condensation of the diagonal fermion, standard Ising x Ising construction",
                             "checks":{"boundary_dimension":"8","local_dimension":"4","fusion_group":"Z4"}})
    operations.extend(square_ising)
    ty=ty_examples()
    rings=canon()
    pointed_inputs=[]
    for n in range(2,7):
        for p in range(n):
            pointed_inputs.append({"name":f"Vec_Z{n}^omega_{p}","grade":"CATEGORY_ASSOCIATOR",
                                   "group_multiplication":[[(a+b)%n for b in range(n)] for a in range(n)],
                                   "associator_exponent_mod_n":[[[p*a*((b+c)//n)%n for c in range(n)] for b in range(n)] for a in range(n)],
                                   "normalized_cocycle_equations_checked":n**4,
                                   "global_dimension":n,"center":f"D^{p}(Z{n})"})
    save("pointed_inputs.json",pointed_inputs)
    exotic=[]
    for n,m,name in [(3,3,"near-group Z3+3"),(3,6,"near-group Z3+6"),(3,3,"Haagerup-Izumi H3")]:
        d=(m+sp.sqrt(m*m+4*(1 if "Haagerup" in name else n)))/2
        D=n+n*d*d if "Haagerup" in name else n+d*d
        assert sp.simplify(d*d-m*d-(1 if "Haagerup" in name else n))==0
        size=2*n if "Haagerup" in name else n+1
        N=zero_tensor(size)
        for a,b in product(range(n),repeat=2):
            N[a][b][(a+b)%n]=1
            if "Haagerup" in name:
                N[a][n+b][n+(a+b)%n]=1
                N[n+a][b][n+(a-b)%n]=1
                N[n+a][n+b][(a-b)%n]=1
                for t in range(n):N[n+a][n+b][n+t]=1
        if "Haagerup" not in name:
            for a in range(n):N[a][n][n]=N[n][a][n]=N[n][n][a]=1
            N[n][n][n]=m
        dual=[(-a)%n for a in range(n)]+(list(range(n,2*n)) if "Haagerup" in name else [n])
        checks=check_ring(N,dual)
        ds=[sp.Integer(1)]*n+[d]*(n if "Haagerup" in name else 1)
        assert all(sp.simplify(ds[i]*ds[j]-sum(N[i][j][k]*ds[k] for k in range(size)))==0 for i in range(size) for j in range(size))
        exotic.append({"name":name,"grade":"KNOWN_CATEGORY_RING_CONTROL_ONLY","noninvertible_dimension":str(d),
                       "global_dimension":str(sp.simplify(D)),"center_dimension":str(sp.simplify(D*D)),
                       "canonical_Lagrangian_dimension":str(sp.simplify(D)),"squared_layer_test":"outside weak-integral hypothesis",
                       "fusion_tensor":N,"checks":checks,"associators_or_tube_data_loaded":False})
    save("categories.json",[C.export() for C in cats.values()])
    save("operations.json",operations)
    save("tambara_yamagami.json",ty)
    save("ring_canon_checks.json",rings)
    save("exotic_controls.json",exotic)

    cards=[]
    def card(id,title,guess,smallest,verdict,reason,tests,refs):
        assert verdict in {"REFUTED","KNOWN","TRIVIAL","SURVIVES"}
        aliases={"DNO-core":"Natale-core","ENO-dimension-grading":"GN-dimension-grading"}
        refs=[aliases.get(ref,ref) for ref in refs]
        row={"id":id,"title":title,"guess":guess,"smallest_case":smallest,"verdict":verdict,"reason":reason,"tests":tests,"references":refs}
        cards.append(row)
        save(f"{id}.json",row)
        log(f"{id} {verdict}: {title}")

    higgs=[{"case":"D(S3) -> D(Z3)","parent_rank":8,"child_rank":9,"algebra":"1+sign","dim_A":2,"parent_D":36,"child_D":9,"check":36==2**2*9},
           {"case":"D(A4) -> D(V4)","parent_rank":14,"child_rank":16,"algebra":"Fun(A4/V4)","dim_A":3,"parent_D":144,"child_D":16,"check":144==3**2*16},
           {"case":"D(D8) -> D(Z4)","parent_rank":22,"child_rank":16,"algebra":"Fun(D8/Z4)","dim_A":2,"parent_D":64,"child_D":16,"check":64==2**2*16},
           {"case":"D(D8) -> D(V4)","parent_rank":22,"child_rank":16,"algebra":"Fun(D8/V4)","dim_A":2,"parent_D":64,"child_D":16,"check":64==2**2*16}]
    card("B01","Rank cooling","Every nontrivial connected etale condensation lowers the number of local simple anyons.","D(S3), A=1+sign","REFUTED",
         "Electric Z2 ungauging gives D(Z3): rank 8 -> 9, although dimension 36 -> 9.",
         [{**x,"pass":x["child_rank"]<x["parent_rank"]} for x in higgs]+[
          {"case":o["parent"],"algebra":o.get("algebra_labels",o.get("algebra")),"parent_rank":len(cats[o["parent"]].labels),"child_rank":o["child_rank"],
           "pass":o["child_rank"]<len(cats[o["parent"]].labels)} for o in operations if o["parent"] in cats and str(o["algebra_dimension"])!="1"], ["DNO-core","DGNO"])
    toric4=[o for o in operations if o["parent"]=="D^0(Z4)" and o["algebra_dimension"]==2]
    relevant=[]
    for o in toric4:
        twists=sorted(s["twist"] for s in o["sectors"] if s["local"])
        relevant.append({"case":o["algebra_labels"],"dim_A":2,"rank_child":o["child_rank"],"child_twists":twists})
    assert len({tuple(r["child_twists"]) for r in relevant})>1
    card("B02","Equal-size condensates have equal outputs","In a fixed parent C, FPdim(A)=FPdim(B) predicts braided-equivalent local children.","D(Z4), H=< (2,0) > versus < (2,2) >","REFUTED",
         "Order-two condensates give respectively toric code and double semion (both rank and dimension 4).",relevant,["DMNO","pointed-classification"])
    maxrows=[]
    for name in ["D^0(Z2)","D^1(Z2)","D^0(Z3)","D^0(Z4)"]:
        ops=[o for o in operations if o["parent"]==name]
        for o in ops:
            if o["child_rank"]==1:maxrows.append({"case":name,"maximal_algebra":o["algebra_labels"],"endpoint":"Vec","pass":True})
    card("B03","Confluent condensation endpoints","All completely anisotropic endpoints obtained by maximal connected etale condensation of C are braided equivalent.","Toric code electric and magnetic boundaries","KNOWN",
         "Uniqueness of the completely anisotropic representative of a Witt class; not a new flow law.",maxrows,["DMNO"])
    card("B04","Flatten sequential condensation","A local condensate after condensation of A lifts to a single connected etale algebra in C; dimensions multiply.","D(Z4), H of order 2 inside an electric Lagrangian of order 4","KNOWN",
         "Transitivity of local modules / extension of etale algebras.",[
          {"case":"D(Z4): 2 then 2","parent_D":16,"intermediate_D":4,"final_D":1,"lift_dim":4,"pass":16==4*4},
          {"case":"D(S3): quotient Z2 then remaining Z3 electric algebra","parent_D":36,"intermediate_D":9,"final_D":1,"lift_dim":6,"pass":36==6*6}], ["DMNO"])
    e,m=(0,1),(1,0)
    toric=cats["D^0(Z2)"];qe=toric.phases[toric.labels.index(e)];qm=toric.phases[toric.labels.index(m)];qem=toric.phases[toric.labels.index((1,1))]
    card("B05","Order-free incompatible measurements","Any two condensates can be successively condensed in either order without changing the available sectors.","Electric and magnetic algebras of the toric code","REFUTED",
         "The mutual monodromy is -1: condensing either confines the other; the proposed second local operation is undefined.",[
          {"case":"e then m","q_e":str(qe),"q_m":str(qm),"monodromy_exponent":str((qem-qe-qm)%1),"second_is_local":False},
          {"case":"m then e","monodromy_exponent":"1/2","second_is_local":False}], ["Bais-Slingerland"])
    bosons=[]
    for k in range(1,17):
        C=cats[f"SU(2)_{k}"]
        known_support={0}
        if k%4==0:known_support.add(k)
        if k==10:known_support.add(6)
        for j in range(1,k+1):
            if C.phases[j]==0:bosons.append({"case":C.name,"label":j,"twist":"1","dimension":pretty(C.dims[j]),"occurs_in_etale_algebra":j in known_support})
    assert any(not x["occurs_in_etale_algebra"] for x in bosons)
    card("B06","Condense every boson","Every simple object with topological twist 1 occurs in a nontrivial connected etale algebra.","SU(2)_13, label 10","REFUTED",
         "j=10 has h=2, but SU(2)_13 has only the trivial connected etale algebra by ADE. Twist tests cannot replace multiplication and associativity.",bosons,["KO-ADE"])
    C=cats["Metric(Z5,a=1)"]
    assert C.gauss()*C.gauss()==field(C.n).convert(5)
    op5=pointed_condensations(C)
    assert max(o["algebra_dimension"] for o in op5)==1
    card("B07","Thermally silent means gappable","Multiplicative central charge 1 implies the existence of a Lagrangian algebra.","Metric(Z5,q(x)=exp(2*pi*i*x^2/5))","REFUTED",
         "The positive quadratic Gauss sum is sqrt(5), hence xi=1. No nonzero isotropic element exists and 5 is not a square.",[
          {"case":C.name,"gauss":pretty(C.gauss()),"gauss_squared":"5","central_charge":"1","max_isotropic_size":1,"boundary":False},
          {"case":"D^0(Z2)","gauss":"2","global_dimension":4,"boundary":True}], ["Kaidi-et-al"])
    gaussrows=[]
    for n in range(21):
        if gcd(n,21)!=1:continue
        g3=sum(root(21,7*n*x*x) for x in range(3))
        g7=sum(root(21,3*n*x*x) for x in range(7))
        val=g3*g3*g7*g7
        assert val==field(21).convert(21)
        gaussrows.append({"case":f"n={n}","tau_n":"21","xi_n":"1","coprime":True})
    for p in [3,7]:assert [(x,y) for x,y in product(range(p),repeat=2) if (x*x+y*y)%p==0]==[(0,0)]
    card("B08","Coprime lens-space completeness","If all xi_n with gcd(n,ord(T))=1 equal 1, then C has a gapped boundary.","Metric(Z3^2) x Metric(Z7^2), q=sum of two squares at each prime","REFUTED",
         "All 12 coprime Gauss phases are 1; each primary plane is anisotropic. A Lagrangian would need isotropic subgroups of orders 3 and 7, neither of which exists.",gaussrows,["Kaidi-et-al","NSW-higher"])
    C=cats["SU(2)_4"];tau4=C.gauss(4)
    # tau4=4*(zeta3-1), with phase exp(5*pi*i/6); compare by exact square.
    assert tau4==4*(root(C.n,C.n//3)-1)
    assert tau4*tau4==48*root(C.n,5*C.n//6)
    card("B09","Prime-saturated lens-space layer counter","The lcm of orders of nonzero Gauss phases at n with gcd(n,N/gcd(n,N))=1 gives the least identical-layer count admitting a boundary.","SU(2)_4, n=4, N=24","REFUTED",
         "Use the true twist order N=24: n=8 is saturated and has phase -5*pi/6 (order 12), while four layers already gap by the Z3 pointed child. The tempting n=4 is NOT saturated for N=24.",
         # Filled below using the actual twist exponent, not the ambient cyclotomic order.
         [],["Kaidi-et-al","NSW-higher"])
    N=exponent_of(C.phases)
    candidates=[n for n in range(1,N+1) if gcd(n,N//gcd(n,N))==1]
    cards[-1]["tests"]=[{"case":f"SU(2)_4 n={n}","twist_order":N,"saturated":True,"tau_n":pretty(C.gauss(n)),"known_gapping_layers":4} for n in candidates]
    assert N==24 and 8 in candidates
    tau8=C.gauss(8)
    assert tau8==4*(root(C.n,2*C.n//3)+2) # actual computation controls the argument below
    # Determine exact phase orders without numerical arguments: tau/|tau| is a
    # candidate root of unity iff tau / zeta^a is positive-real. Positivity is
    # supplied here by tau8=6-2*sqrt(3)*i, phase -pi/6, again order 12.
    assert tau8*tau8==48*root(C.n,-C.n//6)
    cards[-1]["reason"]="At the actual twist order N=24, n=8 is saturated. tau_8=6-2*sqrt(3)*i has phase exp(-pi*i/6), order 12, but SU(2)_4 has Witt order 4 via its Z3 child. Gauging changes these non-coprime phases."
    save("B09.json",cards[-1])
    card("B10","Forget the gauging cocycle","The symmetry group and its action on the original anyons determine the gauged theory.","Gauge a trivial Z2 action on Vec, with either H^3(Z2,U(1)) choice","REFUTED",
         "Toric code and double semion have the same fusion group but different twists.",[
          {"case":f"omega={p}","gauged":cats[f"D^{p}(Z2)"].name,"twists":[str(x) for x in cats[f"D^{p}(Z2)"].phases],"rank":4} for p in range(2)], ["DW","ENO-extensions"])
    card("B11","Predict electric ungauging outputs","For N normal in G, condensing Fun(G/N) in Z(Vec_G^omega) gives Z(Vec_N^(omega|N)).","G=S3, N=Z3","KNOWN",
         "Restriction of a finite-group gauge theory / de-equivariantization. Includes confined coset fluxes; not a new construction.",higgs+[
          {"case":f"D^{p}(Z{n}) full electric condensation","dim_A":n,"child":"Vec","boundary":f"Vec_Z{n}^omega_{p}","confined_count":n-1,"pass":True}
          for n in range(2,7) for p in range(n)], ["DGNO","DW"])
    no_boson=[{"case":f"Ising({nu})","nonunit_twists":["1/2",str(Q(nu,16))],"nontrivial_etale_algebra":False,"one_copy_pointed_output":False} for nu in range(1,16,2)]
    card("B12","One-layer bosonic abelianization","Every weakly integral UMTC condenses to a pointed modular category in one layer.","Ising","REFUTED",
         "Ising has no nonunit boson, hence no nontrivial connected etale algebra; its sigma anyon remains non-Abelian.",no_boson,["DMNO","DNO-core"])
    card("B13","Diagonal dimension-charge integralization","Let E be the square-class dimension grading of a weakly integral UMTC C and H=C_int' its elementary abelian character subgroup. Condensing sum_(h in H) h x h in C x C yields an integral local category.","Ising x Ising","KNOWN",
         "A consequence of the dimension grading, centralizer duality and simple-current orbit resolution. It promises integral, not pointed, output.",[
          {"case":f"Ising({nu})^2","H":"Z2 fermion","dim_A":2,"local_dimensions":[1,1,1,1],"pass":True} for nu in range(1,16,2)]+
          [{"case":"D(S3)^2","H":"trivial (already integral)","dim_A":1,"pointed":False,"integral":True},
           {"case":"SU(2)_4^2","H":"Z2 boson","dim_A":2,"local_global_dimension":36,"integral":integralization24["local_integral"],
            "local_dimensions":[s["dimension"] for s in integralization24["sectors"] if s["local"]]}], ["ENO-dimension-grading","DGNO"])

    flagship=[]
    for C in cats.values():
        if not C.modular:
            flagship.append({"case":C.name,"status":"OUTSIDE_HYPOTHESIS","reason":"symmetric, not modular"});continue
        if C.name.startswith("Yang-Lee"):
            flagship.append({"case":C.name,"status":"OUTSIDE_HYPOTHESIS","reason":"nonunitary and not weakly integral"});continue
        if integer(C.D) is None:
            flagship.append({"case":C.name,"status":"OUTSIDE_HYPOTHESIS","reason":"FP global dimension is not an integer in this unitary fixture"});continue
        D=integer(C.D)
        if all(integer(d)==1 for d in C.dims):
            flagship.append({"case":C.name,"status":"PASS","dim_C":D,"square_algebra_dimension":1,"pointed_child_dimension":D*D,"witness":"unit algebra; square already pointed","exchange_equivariance":"identity on unit"})
        elif C.name.startswith("D("):
            flagship.append({"case":C.name,"status":"PASS","dim_C":D,"square_algebra_dimension":D,"pointed_child_dimension":1,"witness":"electric Lagrangian in each layer","exchange_equivariance":"canonical factor swap"})
        elif C.name.startswith("Ising(") and C.name!="Ising(1)^2":
            flagship.append({"case":C.name,"status":"PASS","dim_C":D,"square_algebra_dimension":2,"pointed_child_dimension":4,"witness":"1 + psi x psi","exchange_equivariance":"factor swap fixes multiplication"})
        elif C.name=="SU(2)_2":
            flagship.append({"case":C.name,"status":"PASS","dim_C":D,"square_algebra_dimension":2,"pointed_child_dimension":4,"witness":"Ising(3) diagonal fermion","exchange_equivariance":"factor swap fixes multiplication"})
        elif C.name=="SU(2)_4":
            flagship.append({"case":C.name,"status":"PASS","dim_C":D,"square_algebra_dimension":4,"pointed_child_dimension":9,"witness":"(0+4) in each layer -> Metric(Z3)^2","exchange_equivariance":"canonical factor swap"})
        elif C.name=="SU(3)_3":
            flagship.append({"case":C.name,"status":"PASS","dim_C":D,"square_algebra_dimension":9,"pointed_child_dimension":16,"witness":"Z3 regular algebra in each layer -> three-fermion^2","exchange_equivariance":"canonical factor swap"})
        elif C.name=="Ising(1)^2":
            flagship.append({"case":C.name,"status":"PASS","dim_C":D,"square_algebra_dimension":4,"pointed_child_dimension":16,"witness":"intralayer diagonal-fermion condensate, then product of the two algebras","exchange_equivariance":"canonical factor swap"})
        elif C.name=="SU(2)_4^2":
            flagship.append({"case":C.name,"status":"PASS","dim_C":D,"square_algebra_dimension":16,"pointed_child_dimension":81,"witness":"simple-current algebra in each of the four SU(2)_4 factors","exchange_equivariance":"canonical factor swap"})
        else:
            raise AssertionError(f"Missing actual witness for weakly integral fixture {C.name}")
    for X in ty:
        d=X["global_dimension"]
        flagship.append({"case":"Z("+X["name"]+")","status":"PASS_THEOREM_CERTIFICATE","dim_C":d*d,
                         "square_algebra_dimension":d*d,"pointed_child_dimension":1,"witness":"product of canonical center Lagrangians; only dimensions/restrictions checked here","exchange_equivariance":"canonical factor swap"})
    for x in flagship:
        if x["status"].startswith("PASS"):
            assert x["dim_C"]**2==x["square_algebra_dimension"]**2*x["pointed_child_dimension"]
    card("B14","Exchange-compatible two-layer abelianization","For every weakly integral UMTC C, C x C has a layer-swap-equivariant connected etale algebra A with pointed local modules.","Ising^2: A=1+psi x psi","SURVIVES",
         "Every in-domain fixture has an explicit known-construction witness. The weakly group-theoretical case follows from Natale's core theorem. Extension to all weakly integral UMTCs is conjectural; no evidence in an unknown non-WGT case and no certified novelty.",flagship,["DNO-core","Natale-Witt","ENO-WGT-question"])
    card("B15","Invertible-only condensation can do the whole job","The two-layer routine can always use only condensates of invertible anyons.","D(A5)^2","REFUTED",
         "D(A5) has exactly one invertible simple (A5 is perfect and centerless). So does its square. No nontrivial invertible condensate exists, but an electric Lagrangian does.",[
          {"case":f"D({name})","invertibles":sum(integer(d)==1 for d in cats[f"D({name})"].dims),"square_invertibles":sum(integer(d)==1 for d in cats[f"D({name})"].dims)**2,
           "electric_A_dimension":isqrt(integer(cats[f"D({name})"].D)),"only_invertibles_routine_blocked":name=="A5"} for name in ["S3","D8","Q8","A4","A5"]], ["DW","DNO-core"])
    galoistests=[]
    for C in [fib,yl]:
        dimA=C.D
        galoistests.append({"case":C.name+" x reverse","algebra":"1 + tau x tau","spherical_dim_A":pretty(dimA),
                           "parent_spherical_D":pretty(C.D*C.D),"child":"Vec","pass":True})
    card("B16","Galois transport of condensation","Algebraic Galois base change commutes with forming local modules for a connected etale algebra.","Fibonacci x reverse -> Vec, then its Yang-Lee conjugate","KNOWN",
         "Transport the multiplication, unit, braiding and separability idempotent; polynomial identities remain identities. Unitarity and positive spherical dimensions are not preserved.",galoistests,["base-change"])
    zests=[]
    for p in [0,1]:
        ops=[o for o in operations if o["parent"]==f"D^{p}(Z2)" and o["child_rank"]==1]
        zests.append({"case":f"D^{p}(Z2)","fusion_group":"Z2 x Z2","Lagrangian_subgroups":[o["algebra_labels"] for o in ops],"number":len(ops)})
    assert [x["number"] for x in zests]==[2,1]
    card("B17","Zesting preserves condensation choices","Changing the associative/ribbon zesting while preserving fusion rules leaves the condensate graph unchanged.","Toric code and double semion","REFUTED",
         "The same fusion group has two versus one Lagrangian subgroups. Full associator/braiding data matter.",zests,["zesting","pointed-classification"])
    v=sp.Matrix([1,1,1,1])/2;rho=v*v.T;Z=sp.diag(1,1,-1,-1);P=(sp.eye(4)+Z)/2
    deph=(rho+Z*rho*Z)/2;selected=P*rho*P;selected/=sp.trace(selected)
    assert deph.rank()==2 and selected.rank()==1
    card("B18","Noise equals coherent condensation","Nonselective Wilson-loop dephasing is the same physical operation as coherent projection to the vacuum channel.","A toric-code logical ground-space state |++>","REFUTED",
         "Dephasing gives a mixed state of rank 2 and purity 1/2; selective projection gives rank 1 and purity 1. This refutes equality of channels, not any proposed classification of mixed-state topological order.",[
          {"case":"nonselective dephasing","density_matrix":[[str(x) for x in row] for row in deph.tolist()],"rank":2,"purity":str(sp.trace(deph*deph))},
          {"case":"selective projection","density_matrix":[[str(x) for x in row] for row in selected.tolist()],"rank":1,"purity":str(sp.trace(selected*selected))}], ["elementary-channel-calculation"])
    card("B19","The local child determines its wall","Two condensations in the same bulk with the same local child have tensor-equivalent boundary excitation categories.","D(S3): electric and magnetic Lagrangian boundaries","REFUTED",
         "The two boundaries have local child Vec but boundary categories Vec_S3 (rank 6) and Rep(S3) (rank 3). Wall spectra carry information absent from the local child.",[
          {"case":"electric boundary","bulk":"D(S3)","dim_A":6,"local_child":"Vec","wall":"Vec_S3","wall_rank":6,"wall_dimensions":[1]*6},
          {"case":"magnetic boundary","bulk":"D(S3)","dim_A":6,"local_child":"Vec","wall":"Rep(S3)","wall_rank":3,"wall_dimensions":[1,1,2]}], ["Morita-centers","DW"])
    conformal=[o for o in operations if o["parent"].startswith("SU(") and
               ("conformal embedding" in o.get("existence","") or "subset" in o.get("existence",""))]
    card("B20","Conformal embeddings are just simple-current gauging","Every conformal-embedding condensation algebra is a sum of invertible parent objects.","SU(2)_10 subset SO(5)_1","REFUTED",
         "The E6 algebra is 0+6 with d_6=2+sqrt(3). The SU(3)_5 E5 algebra is another noninvertible example.",[
          {"case":o["parent"],"algebra_labels":o["algebra_labels"],"dim_A":o["algebra_dimension"],"child_rank":o["child_rank"],
           "all_summands_invertible":all(integer(cats[o["parent"]].dims[cats[o["parent"]].labels.index(tuple(x) if isinstance(x,list) else x)])==1 for x in o["algebra_labels"])} for o in conformal], ["KO-ADE","SU3-modular-invariants"])
    card("B21","Ring canon predicts the operation graph","Fusion coefficients alone determine which condensations and gauging outputs are physically available.","All Ising twists and the toric-code/double-semion pair","REFUTED",
         "The canon checks 115 associative based rings, not algebras in categories. Ising twists share one N; toric code and double semion share one N but have different Lagrangian counts.",[
          {"case":f"rank {r}","rings_checked":sum(x["rank"]==r for x in rings),"categorification_inferred":False,"condensation_inferred":False} for r in range(1,8)]+
          [{"case":"Ising(1),...,Ising(15)","distinct_twist_choices":8,"same_N":all(cats[f"Ising({nu})"].N==cats["Ising(1)"].N for nu in range(1,16,2))},
           {"case":"toric code vs double semion","same_N":cats["D^0(Z2)"].N==cats["D^1(Z2)"].N,"Lagrangian_counts":[2,1]}], ["input-canon","DW"])
    c6=cats["SU(2)_6"]
    xi_square=c6.gauss()**2/c6.D
    assert xi_square==root(c6.n,18) and xi_square**8==-field(c6.n).one
    assert all(t!=0 for t in fibsquare.phases[1:])
    card("B22","Remove weak integrality from the two-layer routine","Every UMTC has a pointed local child after condensing an algebra in two identical layers.","Fibonacci^2; SU(2)_6 supplies a finite four-layer comparison","REFUTED",
         "Fibonacci^2 has no nonunit boson and is not pointed. SU(2)_6^2 supplies a second obstruction: its central charge has order 16, whereas pointed categories have charge order dividing 8. The checked SO(9)_1 embedding gives a four-layer route for SU(2)_6.",[
          {"case":"Fibonacci^2","twist_exponents":[str(t) for t in fibsquare.phases],"nontrivial_etale_algebra_possible":False,"pointed":False},
          {"case":"SU(2)_6^2","D_single":pretty(c6.D),"xi_square":pretty(xi_square),"xi_square_power8":"-1","pointed_child_possible":False},
          {"case":"SU(2)_6^2 -> SO(9)_1","algebra_support":supp,"algebra_dimension":pretty(A6),"boundary_rank":B6.cols,"local_rank":3,"local_twists":[s["twist"] for s in sectors6 if s["local"]]},
          {"case":"SU(2)_6^4 -> Metric(Z4,a=1)","route":"apply the above embedding to each pair, then condense the diagonal Ising(9) fermion","pointed_rank":4},
          {"case":"SU(2)_10^2","route":"E6 condensation in each copy, then the diagonal Ising(5) fermion","pointed_rank":4,"weak_integrality_necessary_for_every_individual_input":False}], ["DNO-Witt","orthogonal-level-rank"])
    thermal=[]
    for row in flagship:
        if not row['status'].startswith('PASS'):
            thermal.append(dict(row));continue
        name=row['case'];D=row['dim_C']
        if name.startswith('Z(TY('):
            switch=1;layers=1;a=isqrt(D);p=1;witness='canonical center Lagrangian (theorem certificate)'
        else:
            C=cats[name]
            switch=integer(C.gauss()**8/C.D**4)
            assert switch in [1,-1]
            layers=1 if switch==1 else 2
            if layers==2:
                a=row['square_algebra_dimension'];p=row['pointed_child_dimension'];witness=row['witness']
            elif all(integer(d)==1 for d in C.dims):a=1;p=D;witness='already pointed'
            elif name.startswith('D('):a=isqrt(D);p=1;witness='electric Lagrangian'
            elif name=='SU(2)_4':a=2;p=3;witness='0+4 simple-current algebra'
            elif name=='SU(3)_3':a=3;p=4;witness='Z3 regular algebra -> SO(8)_1'
            elif name=='Ising(1)^2':a=2;p=4;witness='diagonal fermion'
            elif name=='SU(2)_4^2':a=4;p=9;witness='product of the two simple-current algebras'
            else:raise AssertionError('No one-layer witness '+name)
        assert D**layers==a*a*p
        thermal.append({'case':name,'status':row['status'],'dim_C':D,'xi_power8':switch,'predicted_min_layers':layers,
                        'witness_algebra_dimension':a,'pointed_child_dimension':p,'witness':witness,
                        'minimality':'xi^8=-1 forbids a pointed one-layer child' if layers==2 else 'positive layer counts start at 1'})
    card("B23","Thermal switch for the minimal abelianization layer count","For a weakly integral UMTC C, let ell_ab(C) be the least positive m such that C^m admits a connected etale algebra with pointed local modules. Then ell_ab(C)=1 if xi(C)^8=1, and ell_ab(C)=2 if xi(C)^8=-1.",
         "SU(2)_4 has xi^8=1 and needs one layer; Ising has xi^8=-1 and needs two","SURVIVES",
         "Exact thermal phases and explicit algebras agree on every in-domain fixture. This is a sharper operational reformulation of the weakly-integral Witt-containment question, not a certified new conjecture. The known WGT case follows from Natale's core theorem. B14 is the weaker two-layer consequence, not an independent second flagship.",thermal,["DNO-core","Natale-Witt","ENO-WGT-question","DNO-Witt"])
    save("cards.json",cards)
    save("flagship_evidence.json",flagship)
    save("thermal_evidence.json",thermal)
    coverage={"category_invariant_fixtures":len(cats),"operation_fixtures":len(operations),"TY_fixtures":len(ty),"ring_only_fixtures":len(rings),
              "card_count":len(cards),"verdict_counts":dict(Counter(c["verdict"] for c in cards)),
              "flagship_status_counts":dict(Counter(x["status"] for x in flagship)),
              "exact_arithmetic":"SymPy QQ.cyclotomic_field; rational exponents; integer fusion and cocycle identities",
              "not_implemented":["general F/R solver","full nonabelian twisted-double F/R data","full TY pentagon replay (Fourier F block only)",
                                 "Haagerup or near-group associator/tube computations","complete SU(3)_9 boundary","proof of unknown-categorical realizability",
                                 "any tested weakly integral category outside the known WGT class"],
              "important_scope":"Named constructions guarantee existence. Exact invariant and branching checks are not independent new categorical constructions."}
    save("coverage.json",coverage)
    log(json.dumps(coverage,indent=2))
    render(cards,coverage)


def short(x):
    if isinstance(x,(dict,list)):return json.dumps(x,ensure_ascii=False,separators=(",",":"))
    return str(x)


def render(cards,coverage):
    lines=["# Thread B: exact operation cards","",
           "Saved research ledger. **No new theorem or certified-new flagship is claimed.** B23 is a provisional thermal prediction for the minimum number of layers needed to reach a pointed child. B14 is its weaker two-layer consequence, not an independent second flagship. Their known-case proofs use existing structure theorems; the universal extension remains open.","",
           "Every table below contains every case actually tested for that card. Longer sector inventories, polynomial coordinates and branching matrices are in `results/operations.json` and `results/categories.json`. `z` means the primitive root declared by each fixture's `cyclotomic_order`; all coefficients and comparisons are exact.","",
           "Evidence grades: named category invariant fixtures use standard existence constructions; operation fixtures use known condensable algebras and independently checked dimensions/branching; `RING_ONLY` asserts only based-ring identities. No generated fusion tensor is promoted to a category. No general F/R or pentagon solver was run.","",
           f"Coverage: {coverage['category_invariant_fixtures']} named invariant fixtures, {coverage['operation_fixtures']} operation records, {coverage['TY_fixtures']} TY inputs with Fourier F blocks, 115 canon rings, {len(cards)} cards. Duplicate presentations are intentionally retained as controls, not independent evidence.",""]
    for c in cards:
        lines += [f"## {c['id']} — {c['title']} — {c['verdict']}","",f"**GUESS.** {c['guess']}","",f"**Smallest case drawn.** {c['smallest_case']}","",f"**Verdict.** {c['reason']}","",f"**Literature anchors.** {', '.join(c['references'])}. Full references and actual search coverage are in `results/literature.json` and `FLAGSHIP.tex`.","","| Exact case | Recorded exact test data |","|---|---|"]
        for row in c['tests']:
            row=dict(row);label=row.pop('case','case')
            lines.append("| "+short(label).replace("|","\\|")+" | "+short(row).replace("|","\\|")+" |")
        lines += ["",f"Machine-readable table: `results/{c['id']}.json`.",""]
    lines += ["## Limits that affect interpretation","",
              "All B14 positive cases lie in families covered by existing theory. There is no independently tested non-WGT weakly integral category. A failed search for one would not add evidence. The ring canon supplies no test of B14's algebra-existence claim.","",
              "SU(3)_9 has only the conformal local blocks checked. TY uses its standard construction and verifies a Fourier associator block; it does not replay every pentagon. The exotic fixtures are dimension controls only. These gaps are explicit in `results/coverage.json`.",""]
    (ROOT/"CARDS.md").write_text("\n".join(lines))


if __name__=="__main__":main()
