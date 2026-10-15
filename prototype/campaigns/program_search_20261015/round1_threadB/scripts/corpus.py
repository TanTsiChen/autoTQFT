"""Named category fixtures and exact, independently checkable invariant data.

Existence of these categories/condensations uses the cited standard constructions.
The runner does not solve general pentagon equations or certify an unknown
category from its fusion rules. See README.md and results/coverage.json.
"""
from collections import Counter
from fractions import Fraction as Q
from functools import lru_cache
from itertools import combinations, permutations, product
from math import gcd, lcm

import sympy as sp

from exact import (check_ring, conjugate, embed, exponent_of, field, integer,
                   nonnegative_gram_factor, poly, pretty, quantum_integer, root, zero_tensor)


class Category:
    def __init__(self, name, n, labels, dims, phases, N=None, dual=None,
                 construction="standard named category", modular=True, grade="CATEGORY_INVARIANTS"):
        self.name, self.n, self.labels = name, n, labels
        self.dims = [field(n).convert(x) for x in dims]
        self.phases = [Q(x) % 1 for x in phases]
        assert all(n % x.denominator == 0 for x in self.phases)
        self.twists = [root(n, int(x*n)) for x in self.phases]
        self.N, self.dual = N, dual
        self.construction, self.modular, self.grade = construction, modular, grade
        self.D = sum(d*d for d in self.dims)
        self.checks = {}

    def gauss(self, m=1):
        return sum(d*d*t**m for d,t in zip(self.dims, self.twists))

    def verify(self, exhaustive=True, spherical_not_fp=False):
        if self.N is not None:
            self.checks.update(check_ring(self.N, self.dual, self.dims, exhaustive))
        if self.modular:
            assert self.gauss()*conjugate(self.gauss(), self.n) == self.D
            self.checks["gauss_norm_equals_global_dimension"] = True
        self.checks["spherical_dimensions_not_FP_dimensions"] = spherical_not_fp
        return self

    def export(self):
        return {"name": self.name, "evidence_grade": self.grade, "construction": self.construction,
                "modular": self.modular, "rank":len(self.labels), "cyclotomic_order":self.n,
                "labels":self.labels, "spherical_dimension_polynomials":[poly(d) for d in self.dims],
                "twist_exponents":[str(x) for x in self.phases], "global_dimension":pretty(self.D),
                "global_dimension_polynomial":poly(self.D), "gauss_sum":pretty(self.gauss()),
                "weakly_integral":integer(self.D) is not None,
                "integral_spherical_dimensions":all(integer(d) is not None for d in self.dims),
                "checks":self.checks, "fusion_tensor":self.N, "dual":self.dual}


def su2(k):
    n=4*(k+2)
    dims=[quantum_integer(n,j+1,k+2) for j in range(k+1)]
    N=zero_tensor(k+1)
    for a,b in product(range(k+1),repeat=2):
        for c in range(abs(a-b),min(a+b,2*k-a-b)+1,2):
            N[a][b][c]=1
    return Category(f"SU(2)_{k}",n,list(range(k+1)),dims,[Q(j*(j+2),4*(k+2)) for j in range(k+1)],
                    N,list(range(k+1)),"unitary U_q(sl2) semisimplification; truncated Clebsch-Gordan rules")


def subcategory(C, ids, name, modular=True):
    N=[[[C.N[i][j][k] for k in ids] for j in ids] for i in ids]
    assert all(not C.N[i][j][k] for i in ids for j in ids for k in range(len(C.labels)) if k not in ids)
    return Category(name,C.n,[C.labels[i] for i in ids],[C.dims[i] for i in ids],
                    [C.phases[i] for i in ids],N,[ids.index(C.dual[i]) for i in ids],
                    "full even-label fusion subcategory of "+C.name,modular)


@lru_cache(None)
def su3_weights(a,b):
    weights=Counter()
    for x in range(b,a+b+1):
        for y in range(b+1):
            for z in range(y,x+1):
                u,v,w=z,x+y-z,a+2*b-x-y
                weights[u-v,v-w]+=1
    assert sum(weights.values())==(a+1)*(b+1)*(a+b+2)//2
    return weights


def reflect_alcove(u,v,K):
    sign=1
    for _ in range(100):
        if u==0 or v==0 or u+v==K:
            return None,0
        if u<0:
            u,v=-u,v+u
        elif v<0:
            u,v=u+v,-v
        elif u+v>K:
            u,v=K-v,K-u
        else:
            return (u-1,v-1),sign
        sign=-sign
    raise AssertionError("affine reflection did not terminate")


def su3(k, full=True):
    labels=[(a,b) for a in range(k+1) for b in range(k+1-a)]
    n=6*(k+3)
    dims=[quantum_integer(n,a+1,k+3)*quantum_integer(n,b+1,k+3)*quantum_integer(n,a+b+2,k+3)/quantum_integer(n,2,k+3) for a,b in labels]
    phases=[Q(a*a+b*b+a*b+3*a+3*b,3*(k+3)) for a,b in labels]
    N=None
    if full:
        N=zero_tensor(len(labels))
        lookup={v:i for i,v in enumerate(labels)}
        for i,(a,b) in enumerate(labels):
            for j,(c,d) in enumerate(labels):
                for (u,v),mult in su3_weights(a,b).items():
                    out,sgn=reflect_alcove(c+1+u,d+1+v,k+3)
                    if out is not None:
                        N[i][j][lookup[out]]+=sgn*mult
        assert all(v>=0 for row in N for entry in row for v in entry)
    return Category(f"SU(3)_{k}",n,labels,dims,phases,N,[labels.index((b,a)) for a,b in labels],
                    "unitary U_q(sl3); Gelfand-Tsetlin weights and affine Racah-Speiser reflection")


def ising(nu=1):
    n=16
    N=zero_tensor(3)
    for i in range(3):N[0][i][i]=N[i][0][i]=1
    N[1][1][0]=1
    N[1][2][2]=N[2][1][2]=1
    N[2][2][0]=N[2][2][1]=1
    sqrt2=root(16,2)+root(16,-2)
    return Category(f"Ising({nu})",n,["1","psi","sigma"],[1,1,sqrt2],[0,Q(1,2),Q(nu,16)],N,[0,1,2],
                    "standard unitary Ising category, odd nu specifies ribbon twist")


def deligne(C,D,name=None,full=True):
    n=lcm(C.n,D.n)
    r,s=len(C.labels),len(D.labels)
    dims=[embed(c,C.n,n)*embed(d,D.n,n) for c in C.dims for d in D.dims]
    phases=[c+d for c in C.phases for d in D.phases]
    N=None
    if full and C.N is not None and D.N is not None:
        N=[[[C.N[i//s][j//s][k//s]*D.N[i%s][j%s][k%s] for k in range(r*s)] for j in range(r*s)] for i in range(r*s)]
    dual=[C.dual[i]*s+D.dual[j] for i in range(r) for j in range(s)] if C.dual and D.dual else None
    return Category(name or f"({C.name}) x ({D.name})",n,[(i,j) for i in C.labels for j in D.labels],dims,phases,N,dual,
                    "Deligne product of named categories",C.modular and D.modular)


def galois(C,p,name=None):
    assert gcd(C.n,p)==1
    return Category(name or f"Gal_{p}({C.name})",C.n,C.labels,[conjugate(x,C.n,p) for x in C.dims],
                    [p*x for x in C.phases],C.N,C.dual,"Galois base change of a named category",C.modular)


def cyclic_metric(n,a=1):
    den=2*n if n%2==0 else n
    assert gcd(2*a,n)==1 if n%2 else gcd(a,n)==1
    N=zero_tensor(n)
    for i,j in product(range(n),repeat=2):N[i][j][(i+j)%n]=1
    return Category(f"Metric(Z{n},a={a})",den,list(range(n)),[1]*n,[Q(a*i*i,den) for i in range(n)],N,[(-i)%n for i in range(n)],
                    "pointed modular category classified by the displayed nondegenerate metric group")


def cyclic_double(n,p):
    labels=list(product(range(n),repeat=2))
    phases=[Q(p*a*a,n*n)+Q(a*b,n) for a,b in labels]
    order=lcm(n*n,4)
    N=zero_tensor(n*n)
    lookup={x:i for i,x in enumerate(labels)}
    def mul(x,y):
        a,b=x;c,d=y
        return ((a+c)%n,(b+d+2*p*((a+c)//n))%n)
    for i,x in enumerate(labels):
        for j,y in enumerate(labels):N[i][j][lookup[mul(x,y)]]=1
    dual=[next(j for j,y in enumerate(labels) if mul(x,y)==(0,0)) for x in labels]
    C=Category(f"D^{p}(Z{n})",order,labels,[1]*(n*n),phases,N,dual,
               "Z(Vec_Zn^omega_p), omega(a,b,c)=exp(2*pi*i*p*a*floor((b+c)/n)/n)")
    # Full normalized group-cocycle equation, exponents modulo n.
    omega=lambda a,b,c:p*a*((b+c)//n)%n
    for a,b,c,d in product(range(n),repeat=4):
        assert (omega(b,c,d)+omega(a,(b+c)%n,d)+omega(a,b,c)-omega((a+b)%n,c,d)-omega(a,b,(c+d)%n))%n==0
    C.checks["cocycle_equations"]=n**4
    return C


def pointed_subgroups(C):
    assert C.N is not None and all(integer(d)==1 for d in C.dims)
    r=len(C.labels)
    mul=[[C.N[i][j].index(1) for j in range(r)] for i in range(r)]
    allsubs={frozenset([0])}
    todo=list(allsubs)
    while todo:
        H=todo.pop()
        for g in range(r):
            if g in H:continue
            K=set(H);K.add(g)
            while True:
                old=len(K)
                K.update(mul[x][y] for x,y in product(list(K),repeat=2))
                if len(K)==old:break
            K=frozenset(K)
            if K not in allsubs:allsubs.add(K);todo.append(K)
    return sorted(allsubs,key=lambda h:(len(h),sorted(h))),mul


def pointed_condensations(C):
    subgroups,mul=pointed_subgroups(C)
    ans=[]
    for H in subgroups:
        if not all(C.phases[h]==0 for h in H):continue
        perp=[g for g in range(len(C.labels)) if all((C.phases[mul[g][h]]-C.phases[g]-C.phases[h])%1==0 for h in H)]
        seen=set();orbits=[]
        for g in range(len(C.labels)):
            if g in seen:continue
            orbit=sorted({mul[g][h] for h in H});seen.update(orbit)
            local=g in perp
            orbits.append({"lifts":[C.labels[i] for i in orbit],"local":local,"dimension":"1",
                           "twist":str(C.phases[g]) if local else None})
        local=[x for x in orbits if x["local"]]
        assert len(local)*len(H)**2==len(C.labels)
        ans.append({"parent":C.name,"algebra_labels":[C.labels[i] for i in sorted(H)],"algebra_dimension":len(H),
                    "child_rank":len(local),"child_dimension":len(local),"boundary_rank":len(orbits),
                    "confined_count":len(orbits)-len(local),"sectors":orbits,"grade":"OPERATION",
                    "existence":"isotropic-subgroup algebra in a pointed modular category"})
    return ans


def su2_simple_current(C):
    k=len(C.labels)-1
    assert k%4==0
    sectors=[]
    for j in range(k//2):
        sectors.append({"lifts":[j,k-j],"dimension":pretty(C.dims[j]),"local":j%2==0,
                        "twist":str(C.phases[j]) if j%2==0 else None})
    for resolution in ["+","-"]:
        sectors.append({"lifts":[k//2],"resolution":resolution,"dimension":pretty(C.dims[k//2]/2),
                        "local":True,"twist":str(C.phases[k//2])})
    boundary=sum(C.dims[j]**2 for j in range(k//2))+2*(C.dims[k//2]/2)**2
    local=sum(C.dims[j]**2 for j in range(0,k//2,2))+2*(C.dims[k//2]/2)**2
    assert boundary*2==C.D and local*4==C.D
    return {"parent":C.name,"algebra_labels":[0,k],"algebra_dimension":"2","boundary_rank":len(sectors),
            "child_rank":sum(x["local"] for x in sectors),"child_dimension":pretty(local),
            "confined_count":sum(not x["local"] for x in sectors),"sectors":sectors,"grade":"OPERATION",
            "existence":"ADE D_even connected etale algebra; explicit simple-current orbit resolution"}


def order_two_condensation(C,g):
    """Resolve a bosonic invertible Z2 algebra in a named modular category."""
    r=len(C.labels)
    assert C.dims[g]==field(C.n).one and C.phases[g]==0 and C.N[g][g][0]==1
    action=[C.N[g][j].index(1) for j in range(r)]
    assert all(action[action[j]]==j for j in range(r))
    seen=set();sectors=[];ds=[]
    for j in range(r):
        if j in seen:continue
        orbit=sorted({j,action[j]});seen.update(orbit)
        local=C.phases[action[j]]==C.phases[j]
        count=2 if len(orbit)==1 else 1
        for a in range(count):
            d=C.dims[j]/count
            ds.append(d)
            sectors.append({"lifts":[C.labels[i] for i in orbit],"dimension":pretty(d),"local":local,
                            "twist":str(C.phases[j]) if local else None,"resolution":a if count==2 else None})
    assert sum(d*d for d in ds)*2==C.D
    localdim=sum(d*d for d,s in zip(ds,sectors) if s["local"])
    assert localdim*4==C.D
    return {"parent":C.name,"algebra_labels":[C.labels[0],C.labels[g]],"algebra_dimension":2,
            "child_rank":sum(s["local"] for s in sectors),"child_dimension":pretty(localdim),"boundary_rank":len(sectors),
            "confined_count":sum(not s["local"] for s in sectors),"sectors":sectors,"grade":"OPERATION",
            "local_integral":all(integer(d) is not None for d,s in zip(ds,sectors) if s["local"]),
            "existence":"bosonic Z2 simple-current algebra with exact orbit and fixed-point resolution"}


def ade_exception(C,kind):
    k=len(C.labels)-1
    size=6 if kind=="E6" else 8
    edges=[(i,i+1) for i in range(size-2)]+[(2,size-1)]
    G=sp.zeros(size)
    for i,j in edges:G[i,j]=G[j,i]=1
    nim=[sp.eye(size),G]
    for j in range(2,k+2):nim.append(G*nim[-1]-nim[-2])
    assert nim[-1]==sp.zeros(size)
    assert all(x>=0 for mat in nim[:-1] for x in mat)
    support=[0,6] if kind=="E6" else [0,10,18,28]
    vertex=next(v for v in range(size) if [j for j in range(k+1) if nim[j][v,v]]==support)
    B=sp.Matrix([[nim[j][vertex,a] for a in range(size)] for j in range(k+1)])
    A=sum(C.dims[j] for j in support)
    ds=[sum(int(B[j,a])*C.dims[j] for j in range(k+1))/A for a in range(size)]
    sectors=[]
    for a in range(size):
        lifts=[j for j in range(k+1) if B[j,a]]
        twists={C.phases[j] for j in lifts}
        local=len(twists)==1
        sectors.append({"node":a,"lifts":lifts,"multiplicities":[int(B[j,a]) for j in lifts],
                        "dimension":pretty(ds[a]),"local":local,"twist":str(next(iter(twists))) if local else None})
    assert sum(d*d for d in ds)*A==C.D
    localdim=sum(ds[a]**2 for a in range(size) if sectors[a]["local"])
    assert localdim*A*A==C.D
    M=sp.Matrix([[sum(C.N[i][j][a] for a in support) for j in range(k+1)] for i in range(k+1)])
    assert B*B.T==M
    assert all(sum(int(B[j,a])*ds[a] for a in range(size))==C.dims[j] for j in range(k+1))
    return {"parent":C.name,"algebra_labels":support,"algebra_dimension":pretty(A),"boundary_rank":size,
            "child_rank":sum(x["local"] for x in sectors),"child_dimension":pretty(localdim),
            "confined_count":sum(not x["local"] for x in sectors),"sectors":sectors,"branching_matrix":[list(map(int,B.row(i))) for i in range(k+1)],
            "grade":"OPERATION","existence":"ADE "+kind+" algebra and its standard nimrep; conformal embedding",
            "checks":{"nimrep_truncation":True,"Gram_identity":True,"restriction_dimensions":True,"local_dimension_formula":True}}


def su3_embedding5(C):
    labels=C.labels;r=len(labels)
    support=[labels.index((0,0)),labels.index((2,2))]
    A=sum(C.dims[i] for i in support)
    M=sp.Matrix([[sum(C.N[C.dual[i]][j][a] for a in support) for j in range(r)] for i in range(r)])
    cols,remainder=nonnegative_gram_factor(M)
    assert not any(remainder), "SU3 E5 Gram peeling incomplete"
    B=sp.Matrix.hstack(*cols)
    assert B*B.T==M
    dims=[sum(int(B[i,j])*C.dims[i] for i in range(r))/A for j in range(B.cols)]
    sectors=[]
    for j in range(B.cols):
        ids=[i for i in range(r) if B[i,j]]
        twists={C.phases[i] for i in ids}
        local=len(twists)==1
        sectors.append({"lifts":[labels[i] for i in ids],"multiplicities":[int(B[i,j]) for i in ids],
                        "dimension":pretty(dims[j]),"local":local,"twist":str(next(iter(twists))) if local else None})
    assert sum(d*d for d in dims)*A==C.D
    assert sum(dims[j]**2 for j in range(B.cols) if sectors[j]["local"])*A*A==C.D
    assert sum(s["local"] for s in sectors)==6
    assert all(dims[j]==field(C.n).one for j in range(B.cols) if sectors[j]["local"])
    # Gram factorization is checked against the known conformal-embedding algebra;
    # it is not used to assert existence of a new algebra.
    return {"parent":C.name,"algebra_labels":[labels[i] for i in support],"algebra_dimension":pretty(A),
            "child_rank":6,"child_dimension":"6","child":"SU(6)_1","boundary_rank":B.cols,
            "confined_count":B.cols-6,"sectors":sectors,"grade":"OPERATION",
            "branching_matrix":[list(map(int,B.row(i))) for i in range(r)],
            "existence":"known SU(3)_5 subset SU(6)_1 conformal embedding; E5 module category"}


def group_double(name):
    """Conjugacy-class/centralizer character fixtures; no guessed modular data."""
    if name=="S3":
        blocks=[("e",1,[1,1,2],[0,0,0]),("transposition",3,[1,1],[0,Q(1,2)]),("3-cycle",2,[1]*3,[Q(i,3) for i in range(3)])]
        size=6
    elif name=="D8":
        blocks=[("e",1,[1,1,1,1,2],[0]*5),("r2",1,[1,1,1,1,2],[0,0,0,0,Q(1,2)]),
                ("r",2,[1]*4,[Q(i,4) for i in range(4)]),("s",2,[1]*4,[0,0,Q(1,2),Q(1,2)]),
                ("rs",2,[1]*4,[0,0,Q(1,2),Q(1,2)])];size=8
    elif name=="Q8":
        blocks=[("e",1,[1,1,1,1,2],[0]*5),("-1",1,[1,1,1,1,2],[0,0,0,0,Q(1,2)])]+[(x,2,[1]*4,[Q(i,4) for i in range(4)]) for x in ["i","j","k"]];size=8
    elif name=="A4":
        blocks=[("e",1,[1,1,1,3],[0]*4),("double-transposition",3,[1]*4,[0,0,Q(1,2),Q(1,2)])]+[(x,4,[1]*3,[Q(i,3) for i in range(3)]) for x in ["3a","3b"]];size=12
    elif name=="A5":
        blocks=[("e",1,[1,3,3,4,5],[0]*5),("2a",15,[1]*4,[0,0,Q(1,2),Q(1,2)]),("3a",20,[1]*3,[Q(i,3) for i in range(3)])]+[(x,12,[1]*5,[Q(i,5) for i in range(5)]) for x in ["5a","5b"]];size=60
    else:raise ValueError(name)
    labels=[];dims=[];phases=[]
    for cls,cs,degs,ts in blocks:
        assert sum(d*d for d in degs)*cs==size
        for j,(d,t) in enumerate(zip(degs,ts)):
            labels.append((cls,j));dims.append(cs*d);phases.append(t)
    n=lcm(exponent_of(phases),4)
    C=Category(f"D({name})",n,labels,dims,phases,construction="untwisted Drinfeld double; conjugacy classes and irreducible centralizer characters")
    if name=="S3":
        # Explicit character-sum S matrix, in the label order above. Its entries
        # are rational even though the 3-cycle twists require zeta_3.
        raw=sp.Matrix([[1,1,2,3,3,2,2,2],
                       [1,1,2,-3,-3,2,2,2],
                       [2,2,4,0,0,-2,-2,-2],
                       [3,-3,0,3,-3,0,0,0],
                       [3,-3,0,-3,3,0,0,0],
                       [2,2,-2,0,0,4,-2,-2],
                       [2,2,-2,0,0,-2,-2,4],
                       [2,2,-2,0,0,-2,4,-2]])
        S=raw/6
        assert S*S==sp.eye(8)
        N=zero_tensor(8)
        for i,j,k in product(range(8),repeat=3):
            value=sum(S[i,t]*S[j,t]*S[k,t]/S[0,t] for t in range(8))
            assert value.is_Integer and value>=0
            N[i][j][k]=int(value)
        C.N=N;C.dual=list(range(8))
        C.checks["S_squared_identity"]=True
        C.checks["S_matrix_sixfold_integer_entries"]=[list(map(int,raw.row(i))) for i in range(8)]
    assert C.D==field(n).convert(size*size)
    C.checks["centralizer_character_degree_sums"]=True
    electric=[{"label":labels[j],"multiplicity":d} for j,d in enumerate(blocks[0][2])]
    restriction=[{"bulk_label":(cl,j),"boundary_fluxes":cs,"multiplicity_each":d,"local_boundary_sector":cl=="e"}
                 for cl,cs,degs,ts in blocks for j,d in enumerate(degs)]
    op={"parent":C.name,"algebra":electric,"algebra_dimension":size,"child":"Vec","child_rank":1,
        "boundary":"Vec_"+name,"boundary_rank":size,"confined_count":size-1,"restriction_class_compressed":restriction,
        "grade":"OPERATION","existence":"canonical electric Lagrangian algebra Fun(G) in Rep(G) subset D(G)"}
    return C,op


def rep_examples():
    # Complete character tables for these small groups, with class-size weights.
    data={
      "Z2":([1,1],[[1,1],[1,-1]]),
      "S3":([1,3,2],[[1,1,1],[1,-1,1],[2,0,-1]]),
      "D8":([1,1,2,2,2],[[1,1,1,1,1],[1,1,1,-1,-1],[1,1,-1,1,-1],[1,1,-1,-1,1],[2,-2,0,0,0]]),
      "Q8":([1,1,2,2,2],[[1,1,1,1,1],[1,1,1,-1,-1],[1,1,-1,1,-1],[1,1,-1,-1,1],[2,-2,0,0,0]])}
    out=[]
    for name,(sizes,chars) in data.items():
        r=len(chars);order=sum(sizes)
        assert all(sum(sizes[c]*chars[i][c]*chars[j][c] for c in range(r))==order*int(i==j) for i in range(r) for j in range(r))
        N=zero_tensor(r)
        for i,j,k in product(range(r),repeat=3):
            value=Q(sum(sizes[c]*chars[i][c]*chars[j][c]*chars[k][c] for c in range(r)),order)
            assert value.denominator==1 and value>=0
            N[i][j][k]=int(value)
        out.append(Category(f"Rep({name})",4,list(range(r)),[row[0] for row in chars],[0]*r,N,list(range(r)),
                            "ordinary finite-group representations, fusion reconstructed from the exact character table",False))
    return out


def ty_examples():
    out=[]
    for n in [2,3,4,5]:
        for sign in [1,-1]:
            N=zero_tensor(n+1)
            for a,b in product(range(n),repeat=2):N[a][b][(a+b)%n]=1
            for a in range(n):N[a][n][n]=N[n][a][n]=1;N[n][n][a]=1
            check=check_ring(N,[(-a)%n for a in range(n)]+[n])
            # Fourier F^{mmm}_m has entries tau * chi(a,b)^-1.
            assert all(sum(root(n,(a-b)*x) for x in range(n))==field(n).convert(n*int(a==b)) for a in range(n) for b in range(n))
            out.append({"name":f"TY(Z{n},chi=standard,tau={sign}/sqrt({n}))","grade":"CATEGORY_INVARIANTS",
                        "construction":"Tambara-Yamagami bicharacter and tau construction",
                        "dimensions":["1"]*n+[f"sqrt({n})"],"global_dimension":2*n,"fusion_tensor":N,
                        "chi_exponent_mod_n":[[a*b%n for b in range(n)] for a in range(n)],
                        "tau_squared":str(Q(1,n)),"tau_sign":sign,
                        "F_mmm_m":"tau * exp(-2*pi*i*a*b/n)","checks":{**check,"Fourier_F_unitarity":True},
                        "center":{"rank":(n*n+7*n)//2,"dimension":4*n*n,"dimension_multiplicities":{"1":2*n,"2":n*(n-1)//2,f"sqrt({n})":2*n},
                                  "canonical_Lagrangian_dimension":2*n,"local_child":"Vec","boundary_rank":n+1,
                                  "restriction":"X_(a,epsilon)->a; Y_(a,b)->a+b (direct sum); Z_(rho,Delta)->m",
                                  "Lagrangian_support":"X_(0,+) + X_(0,-) + sum_{b != 0} Y_(0,b)",
                                  "confined_boundary_labels":[str(a) for a in range(1,n)]+["m"]}})
    return out
