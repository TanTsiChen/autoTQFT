"""Exact certificates for the round-nine counterexamples and ring screen.

Run only in instrMCPdev. Category-level inputs are cited in CARDS.md; this
script does not construct associators or prove categorifiability of a ring.
"""
from collections import Counter, deque
from datetime import datetime, timezone
from itertools import permutations, product
from pathlib import Path
from math import gcd, lcm
import hashlib
import json
import sys
import numpy as np
import sympy as s

OUT = Path("results")

def save(name, data):
    (OUT / name).write_text(json.dumps(data, indent=2, ensure_ascii=False))

def check_ring(N, dual):
    r = len(N)
    eye = np.eye(r, dtype=np.int64)
    assert np.array_equal(N[0], eye)
    assert np.array_equal(N[:, 0, :], eye)
    assert all(N[i, j, 0] == int(dual[i] == j) for i in range(r) for j in range(r))
    lhs = np.einsum("ija,akl->ijkl", N, N)
    rhs = np.einsum("jka,ial->ijkl", N, N)
    assert np.array_equal(lhs, rhs)
    for i, j, k in product(range(r), repeat=3):
        assert N[i, j, k] == N[dual[i], k, j]
        assert N[i, j, k] == N[k, dual[j], i]

def ty_certificate():
    p = 3
    A = list(product(range(p), repeat=2))
    dot = lambda x,y: sum(a*b for a,b in zip(x,y)) % p
    anisotropic = [x for x in A if dot(x,x) == 0]
    assert anisotropic == [(0,0)]
    z = s.Symbol('z')
    phi = s.Poly(z*z+z+1, z)
    red = lambda v: s.rem(s.Poly(v,z),phi).as_expr()
    gauss = []
    twists = []
    for b in A:
        counts = Counter((-(dot(x,x)+dot(b,x))) % p for x in A)
        total = red(sum(counts[t]*z**t for t in range(p)))
        t = next(t for t in range(3) if red(total+3*z**t)==0)
        # rho(x+y)=chi(x,y)^(-1)rho(x)rho(y), checked in exponents.
        rho = lambda x: (dot(x,x)+dot(b,x)) % p
        for x,y in product(A,repeat=2):
            xy=tuple((u+v)%p for u,v in zip(x,y))
            assert (rho(xy)+dot(x,y)-rho(x)-rho(y))%p == 0
        e = (3+2*t)%6  # Delta^2 = -zeta_3^t, Delta in Q(zeta_12).
        twists += [e,e+6]
        gauss.append({"b":b,"counts":dict(counts),"sum":str(total),"minus_zeta3_power":t,"delta_exponents_mod12":[e,e+6]})
    for a in A:
        twists += [(-4*dot(a,a))%12]*2
    for i,a in enumerate(A):
        for b in A[i+1:]: twists.append((-4*dot(a,b))%12)
    E=lcm(*(12//gcd(t,12) for t in twists))
    assert E==12 and len(twists)==72
    n=10
    N=np.zeros((n,n,n),dtype=np.int64)
    for i,a in enumerate(A):
        for j,b in enumerate(A):
            ab=tuple((u+v)%p for u,v in zip(a,b))
            N[i,j,A.index(ab)]=1
        N[i,9,9]=N[9,i,9]=1
    N[9,9,:9]=1
    dual=[A.index(tuple((-u)%p for u in a)) for a in A]+[9]
    check_ring(N,dual)
    dims=[1]*9+[3]
    assert sum(d*d for d in dims)==18
    save("ty_exponent_counterexample.json",{
        "category":"TY(F_3^2, chi(x,y)=zeta_3^(x dot y), tau=1/3)",
        "categorical_inputs":["TY existence theorem", "Jordan-Larson Theorem 1.1", "GNN Section 4.3 twist formulas", "Ng-Schauenburg Theorem 7.7 and Corollary 7.8"],
        "isotropic_vectors":anisotropic,"rank":10,"dimensions":dims,"FPdim":18,
        "center_rank":72,"center_dimension_spectrum":{"1":18,"2":36,"3":18},
        "center_dimension":18*18,"twist_exponent":E,
        "gauss_sums":gauss,"twist_order_counts":dict(Counter(12//gcd(t,12) for t in twists)),
        "cyclic_Morita_detection_lcm":3,
        "Morita_argument":"All Morita partners are integral and non-group-theoretical of dimension 18. Jordan-Larson 1.1 forces each to be TY(F_3^2, anisotropic chi, +/-1/3). Its pointed part is untwisted Vec_(F_3^2), so every cyclic pointed subcategory has exponent 1 or 3.",
        "conclusion":"A902 REFUTED: 12 != 3; this does not refute exponent divisibility by D^2."})

def perm_mul(a,b): return tuple(a[b[i]] for i in range(len(a)))
def perm_inverse(a): return tuple(a.index(i) for i in range(len(a)))

def a5_certificate():
    elems=[p for p in permutations(range(5)) if sum(p[i]>p[j] for i in range(5) for j in range(i+1,5))%2==0]
    pos={p:i for i,p in enumerate(elems)}
    T=[[pos[perm_mul(a,b)] for b in elems] for a in elems]
    inv=[pos[perm_inverse(a)] for a in elems]
    assert elems[0]==tuple(range(5)) and len(elems)==60
    def closure(H,g):
        gens=list(H)+[g]
        out={0}; todo=[0]
        while todo:
            x=todo.pop()
            for h in gens:
                y=T[x][h]
                if y not in out: out.add(y);todo.append(y)
        return frozenset(out)
    subgroups={frozenset({0})};todo=list(subgroups)
    while todo:
        H=todo.pop()
        for g in range(60):
            if g in H: continue
            K=closure(H,g)
            if K not in subgroups: subgroups.add(K);todo.append(K)
    dims=set(); pairs=Counter()
    for H in subgroups:
        for F in subgroups:
            if F<=H and all(T[T[h][f]][inv[h]] in F for h in H for f in F):
                dims.add(60//len(H)*len(F));pairs[(len(H),len(F))]+=1
    assert 3 not in dims and 4 not in dims
    rt=s.sqrt(5); a=(1+rt)/2;b=(1-rt)/2
    chars=s.Matrix([[1,1,1,1,1],[3,-1,0,a,b],[3,-1,0,b,a],[4,0,1,-1,-1],[5,1,-1,0,0]])
    sizes=[1,15,20,12,12]
    gram=chars*s.diag(*sizes)*chars.T/60
    assert s.simplify(gram)==s.eye(5)
    fusion=[]
    for i,j,k in product(range(5),repeat=3):
        v=s.simplify(sum(sizes[t]*chars[i,t]*chars[j,t]*chars[k,t] for t in range(5))/60)
        assert v.is_Integer and v>=0
        fusion.append(int(v))
    save("a5_algebra_counterexample.json",{
        "category":"Rep(A5)","order":60,"character_degrees":[1,3,3,4,5],
        "class_sizes":sizes,"character_table":[[str(x) for x in chars.row(i)] for i in range(5)],
        "max_fusion_multiplicity":max(fusion),"subgroup_count":len(subgroups),
        "subgroup_order_counts":dict(Counter(map(len,subgroups))),
        "normal_pair_order_counts":[{"H":h,"F":f,"count":c} for (h,f),c in sorted(pairs.items())],
        "necessary_etale_dimensions":sorted(dims),
        "caution":"The pair test gives necessary dimensions; no enumeration of gamma and epsilon is needed to exclude 3 and 4.",
        "conclusion":"A911 REFUTED: degree-three simples have no dimension-three connected etale algebra in Z(Rep(A5))."})

def braid_certificates():
    t=s.Symbol('t'); a=(s.sqrt(5)-1)/2;b=s.sqrt(a)
    F=s.Matrix([[a,b],[b,-a]])
    assert s.simplify(F*F)==s.eye(2)
    assert s.simplify(a*a+a-1)==0
    assert s.simplify(b**4+b**2-1)==0
    # Exact adjoint action of Ising's two projective braid generators.
    rz=s.ImmutableMatrix([[0,-1,0],[1,0,0],[0,0,1]])
    rx=s.ImmutableMatrix([[1,0,0],[0,0,-1],[0,1,0]])
    identity=s.ImmutableMatrix(s.eye(3)); group={identity};queue=deque([identity])
    while queue:
        g=queue.popleft()
        for u in [rx,rz]:
            h=s.ImmutableMatrix(g*u)
            if h not in group:group.add(h);queue.append(h)
    orders=Counter()
    for g in group:
        h=identity
        for k in range(1,25):
            h=h*g
            if h==identity:orders[k]+=1;break
        else:raise AssertionError("unbounded element")
    assert len(group)==24 and max(orders)==4
    save("braid_counterexamples.json",{
        "A904":{"level":8,"quantum_parameter_order":20,"fundamental_projective_generator_order":5,
                 "B3_channel_dimensions":{"1":2,"3":1},"global_dimension":"30+10*sqrt(5)",
                 "finite_B3_source":"Rowell-Tuba 2.1(b)","not_property_F_source":"Naidu-Rowell introduction, type-A classification; ell=10"},
        "A905":{"category":"Fibonacci","global_dimension":"(5+sqrt(5))/2",
                 "F":[[str(x) for x in F.row(i)] for i in range(2)],
                 "entry_monic_polynomials":["t^2+t-1","t^4+t^2-1"],
                 "R_exponents_mod10":[6,3],"F_squared_is_identity":True,
                 "all_words_argument":"F, F^-1, R and R^-1 have algebraic-integer entries. Products and traces are algebraic integers. The other B3 channel is scalar, and X=1 is trivial.",
                 "verdict":"REFUTED, for every braid word rather than a bounded word search"},
        "A906":{"category":"Ising","global_dimension":4,"projective_image_order":len(group),
                 "projective_element_order_counts":dict(orders),
                 "nonmonomial_certificate":"A finite projective monomial group of degree two has a cyclic subgroup of index <=2. A group of order 24 with maximum element order 4 has no such subgroup.",
                 "verdict":"REFUTED"}})

def ring_screen():
    records=[]; x=s.Symbol('x')
    for path in sorted(Path('inputs/rings').glob('rings_rank*.json')):
        source=json.loads(path.read_text()); rank=source['rank']
        for idx,ring in enumerate(source['replay']['rings']):
            N=np.zeros((rank,rank,rank),dtype=np.int64)
            for i,j,k,v in ring['N']:N[int(i)-1,int(j)-1,int(k)-1]=v
            check_ring(N,[d-1 for d in ring['dual']])
            # B=sum left multiplication. With output index last, use its transpose
            # for the dimension eigenvector. B has strictly positive entries.
            B=s.Matrix(N.sum(axis=0))
            assert all(v>0 for v in B)
            cp=B.charpoly(x).as_expr()
            roots=s.polys.polytools.ground_roots(cp,x)
            dimensions=None
            for root in roots:
                if root<=0 or not root.is_Integer:continue
                ns=(B-root*s.eye(rank)).nullspace()
                if len(ns)!=1 or ns[0][0]==0:continue
                v=ns[0]/ns[0][0]
                if all(z>0 and z.is_Integer for z in v):
                    ds=[int(z) for z in v]
                    assert all(ds[i]*ds[j]==sum(int(N[i,j,k])*ds[k] for k in range(rank)) for i,j in product(range(rank),repeat=2))
                    dimensions=ds;break
            rec={"file":str(path),"zero_based_index":idx,"rank":rank,"integral_FP_spectrum":dimensions is not None}
            if dimensions is not None:
                rec.update(dimensions=dimensions,FPdim=sum(d*d for d in dimensions),invertible_count=dimensions.count(1))
            records.append(rec)
    assert len(records)==115
    ints=[r for r in records if r['integral_FP_spectrum']]
    save("ring_screen.json",{"scope":"115 supplied multiplicity-free based rings, not categories",
         "all_based_ring_axioms_rechecked":True,"records":records,
         "integral_count":len(ints),"integral_by_rank":dict(Counter(r['rank'] for r in ints)),
         "integral_dimensions":dict(Counter(r['FPdim'] for r in ints)),
         "maximum_integral_FPdim":max(r['FPdim'] for r in ints)})

def stretched_rings():
    rows=[]
    for n in [3,5,7,9]:
        for stretch in [1,2,3]:
            r=2*n;N=np.zeros((r,r,r),dtype=np.int64)
            for g,h in product(range(n),repeat=2):
                N[g,h,(g+h)%n]=1
                N[g,n+h,n+(g+h)%n]=1
                N[n+g,h,n+(g-h)%n]=1
                N[n+g,n+h,(g-h)%n]=1
                N[n+g,n+h,n:]=stretch
            dual=[(-g)%n for g in range(n)]+list(range(n,r))
            check_ring(N,dual)
            d=(n*stretch+s.sqrt(n*n*stretch*stretch+4))/2
            D=s.expand(n*(1+d*d))
            assert s.simplify(d*d-1-n*stretch*d)==0
            rows.append({"group":"C"+str(n),"stretch":stretch,"rank":r,"d":str(d),"D":str(D),
                         "ring_axioms":True,"category_status":"known cyclic HI family" if stretch==1 else "not constructed; bare ring only"})
    save("stretched_rings.json",rows)

if __name__=='__main__':
    assert 'instrMCPdev' in sys.executable,sys.executable
    OUT.mkdir(exist_ok=True)
    manifest={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(Path('inputs').rglob('*')) if p.is_file()}
    save('input_hashes.json',manifest)
    start=datetime.now(timezone.utc).isoformat()
    for fn in [ty_certificate,a5_certificate,braid_certificates,ring_screen,stretched_rings]:
        fn();print(fn.__name__,'PASS',flush=True)
    for p,h in manifest.items():assert hashlib.sha256(Path(p).read_bytes()).hexdigest()==h
    save('verification.json',{"started_utc":start,"completed_utc":datetime.now(timezone.utc).isoformat(),
                            "python":sys.executable,"input_files_unchanged":len(manifest),"all_checks_passed":True})
