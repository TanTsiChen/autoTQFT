"""Exact additional category families; algebraic expressions retain embeddings."""
from collections import Counter
from fractions import Fraction as F
from itertools import combinations, product
import json, math, pathlib
import sympy as s
ROOT=pathlib.Path(__file__).resolve().parents[1]

def record(name,family,dims,**kw):
    dims=list(map(s.sympify,dims)); delta=s.simplify(sum(d*d for d in dims))
    b=max(dims,key=lambda x:float(x.evalf(40)))
    row=dict(id=name,family=family,rank=len(dims),dimensions=list(map(str,dims)),
             global_dimension=str(delta),dmax=str(b),invertibles=sum(d==1 for d in dims),
             global_dimension_approx=float(delta.evalf(30)),dmax_approx=float(b.evalf(30)),
             fs_exponent=None,twist_order=None,linear_T_conductor=None,galois_orbits=None,
             boundary_count=None,fusion_subcategory_count=None,max_fusion_multiplicity=None,
             adjoint_dimension=None,universal_grading_order=None,modular=False,
             exactness='symbolic algebraic expression with positive square roots')
    row.update(kw)
    if row['modular']:
        row['adjoint_dimension']=str(s.simplify(delta/row['invertibles']))
        row['universal_grading_order']=row['invertibles']
        row['z_genus']={str(g):str(s.simplify(sum((delta/d**2)**(g-1) for d in dims))) for g in [1,2,3]}
    return row

def pointed_cyclic():
    rows=[]
    for m in range(1,65):
        for a in range(1,2*m+1):
            if math.gcd(a,m)!=1 or a*m%2: continue
            # Presentations, not claimed inequivalent metric groups.
            twists=[F(a*x*x,2*m)%1 for x in range(m)]
            N=math.lcm(*[t.denominator for t in twists]); q=math.isqrt(m)
            boundary=int(q*q==m and (F(a*q*q,2*m)%1)==0)
            rows.append(record(f'Pointed_C{m}_a{a}','pointed',[1]*m,modular=True,
              realization='metric cyclic group q(x)=exp(2*pi*i*a*x^2/(2m)); a*m even, gcd(a,m)=1',
              twists=list(map(str,twists)),fs_exponent=N,twist_order=N,invertible_exponent=m,
              galois_orbits=int(s.divisor_count(m)),boundary_count=boundary,
              fusion_subcategory_count=int(s.divisor_count(m)),max_fusion_multiplicity=1,
              higher_central_charges={'formula':'tau_j=sum(exp(2*pi*i*j*twists_x)); xi_j=tau_j/abs(tau_j) when nonzero'},
              central_charge_mod8={'formula':'exp(2*pi*i*c/8)=sum(exp(2*pi*i*twists_x))/sqrt(m)'},
              lens_spaces={'formula':'xi_1^(-1)*sum(exp(2*pi*i*p*twists_x))/m for p>0'}))
    return rows

def cyclic_twists():
    rows=[]
    for n in range(1,33):
        for k in range(n):
            twists=[F(k*a*a,n*n)+F(a*b,n) for a,b in product(range(n),repeat=2)]
            N=math.lcm(*[x.denominator for x in twists])
            # For cyclic subgroups H=C_d, restriction is k mod d; H^2=0.
            B=sum(k%d==0 for d in s.divisors(n))
            rows.append(record(f'Twisted_C{n}_k{k}','twisted_cyclic',[1]*(n*n),modular=True,
              realization='D^omega_k(C_n), standard normalized cyclic 3-cocycle',
              fs_exponent=N,twist_order=N,linear_T_conductor=N,invertible_exponent=n*n//math.gcd(n,2*k),twists=[str(t%1) for t in twists],
              central_charge_mod8='0',boundary_count=B,max_fusion_multiplicity=1,
              fusion_law='(a,b)*(c,d)=((a+c)%n,(b+d+2*k*floor((a+c)/n))%n)',
              higher_central_charges_coprime='all 1',
              lens_spaces={'formula':'sum(exp(2*pi*i*p*t) for t in twists)/n^2; p>0'}))
    return rows

def span(basis):
    v={0}
    for b in basis: v|={x^b for x in list(v)}
    return frozenset(v)

def subspaces(n):
    found={frozenset([0]):()}; todo=[frozenset([0])]
    while todo:
        V=todo.pop()
        for x in range(1,1<<n):
            if x not in V:
                W=frozenset(set(V)|{v^x for v in V})
                if W not in found: found[W]=found[V]+(x,); todo.append(W)
    return found

def rank2(vecs):
    piv={}
    for v in vecs:
        while v:
            p=v.bit_length()-1
            if p in piv: v^=piv[p]
            else: piv[p]=v; break
    return len(piv)

def elementary_twists(n=3):
    rows=[]; size=1<<n; spaces=subspaces(n)
    terms=[(i,i,i) for i in range(n)]+[(j,i,i) for i,j in combinations(range(n),2)]+list(combinations(range(n),3))
    # All 128 H^3 classes for n=3; selected classes for n=4.
    masks=range(1<<len(terms)) if n==3 else sorted({0,*[1<<i for i in range(len(terms))],(1<<len(terms))-1})
    for mask in masks:
        active=[t for j,t in enumerate(terms) if mask>>j&1]
        def w(a,b,c): return sum(((a>>i)&1)*((b>>j)&1)*((c>>k)&1) for i,j,k in active)%2
        def alpha(g,x,y): return (w(g,x,y)+w(x,y,g)+w(x,g,y))%2
        def comm(g,x,y): return (alpha(g,x,y)+alpha(g,y,x))%2
        dims=[]; twists=[]; inv_exp=2
        for g in range(size):
            radical=[x for x in range(size) if all(comm(g,x,1<<j)==0 for j in range(n))]
            nr=len(radical); d=math.isqrt(size//nr); assert d*d*nr==size
            if d==1 and any((alpha(x,g,g)+alpha(g,x,x))%2 for x in [1<<j for j in range(n)]): inv_exp=4
            dims += [d]*nr
            if g==0: twists += [F(0)]*nr
            else:
                assert g in radical and nr%2==0
                t=F(w(g,g,g),4); twists += [t]*(nr//2)+[t+F(1,2)]*(nr//2)
        B=0
        for V,basis in spaces.items():
            if any(w(v,v,v) for v in V): continue
            pairs=list(combinations(basis,2))
            vectors=[sum(comm(g,x,y)<<j for j,(x,y) in enumerate(pairs)) for g in range(size)]
            B += 1<<(len(pairs)-rank2(vectors))
        N=math.lcm(*[t.denominator for t in twists])
        rows.append(record(f'Twisted_E2_{n}_mask{mask}','twisted_elementary',dims,modular=True,
           realization='D^omega(F2^n); type I/II/III trilinear cocycles, projective radical formula',
           cocycle_terms=active,fs_exponent=N,twist_order=N,linear_T_conductor=N,invertible_exponent=inv_exp,
           twists=list(map(str,twists)),central_charge_mod8='0',boundary_count=B,
           boundary_method='subspaces with trivial restricted H3; H2 torsors modulo ambient slant action',
           higher_central_charges_coprime='all 1'))
    return rows

def exotics():
    rows=[]; d=(3+s.sqrt(13))/2
    rows += [record('Haagerup_H2','Haagerup',[1]*3+[d]*3,realization='Evans-Gannon arXiv:1006.1326, Section 2.2',max_fusion_multiplicity=1),
             record('Haagerup_H1','Haagerup',[1,d,d-1,d+1],realization='same, Section 2.2',max_fusion_multiplicity=2),
             record('Center_Haagerup','Haagerup_center',[1,1+3*d]+[2+3*d]*4+[3*d]*6,modular=True,
                    realization='same, Figure 3 and Section 2.2',fs_exponent=39,twist_order=39,linear_T_conductor=39,
                    central_charge_mod8='0',boundary_count=3)]
    d=4+s.sqrt(17)
    rows.append(record('Asaeda_Haagerup_AH4','Asaeda_Haagerup',[1]*4+[d]*4,
        realization='Grossman-Izumi-Snyder arXiv:1501.07324 Lemma 3.4 and existence theorem'))
    x=s.Symbol('x'); poly=x**3-5*x**2+4*x+5
    def red(a):
        nu,de=s.fraction(s.cancel(a)); return s.rem(nu*s.invert(de,poly,x),poly,x)
    y=red(x*x-x-1); z=red(x*y-x-y)
    q=red((x-1)*z/(x*x-2*x-1)); p=red(x*q-z)
    root=s.CRootOf(poly,2)
    assert 3<float(root)<4
    lists={'EH1':[1,x,y,z,p,q],
           'EH2':[1,x,y,z,red(((x-1)*z-y)/2),red(((x-1)*z-y)/2),red(((x-1)*z-y)/(2*x)),red(((x-1)*z-y)/(2*x))],
           'EH3':[1,red(z/(y-2)),red(z/(y-2)),y-1,y-1,y,z,red(z*(y-1)/(y-2))]}
    deltas=[]
    for name,ds in lists.items():
        ds=[red(s.sympify(a)) for a in ds]; delta=red(sum(a*a for a in ds)); deltas.append(delta)
        vals=[float(a.subs(x,root).evalf(30)) for a in ds]
        row=dict(id=name,family='extended_Haagerup',rank=len(ds),dimensions=list(map(str,ds)),
           global_dimension=str(delta),dmax=str(ds[vals.index(max(vals))]),invertibles=1,modular=False,
           global_dimension_approx=float(delta.subs(x,root).evalf(30)),dmax_approx=max(vals),
           number_field={'variable':'x','minimal_polynomial':str(poly),'embedding':'3<x<4'},
           realization='Grossman et al. arXiv:1810.06076 Section 2; dimensions derived from printed fusion equations',
           fs_exponent=None,twist_order=None,galois_orbits=None,boundary_count=None,
           adjoint_dimension=str(delta),universal_grading_order=1,fusion_subcategory_count=None,max_fusion_multiplicity=None)
        rows.append(row)
    assert len(set(deltas))==1
    return rows

def ty_near():
    rows=[]
    for n in range(2,101):
        for sign in [1,-1]:
            rows.append(record(f'TY_C{n}_sign{sign}','Tambara_Yamagami',[1]*n+[s.sqrt(n)],
              realization='TY(C_n, exp(2*pi*i*ab/n), tau=sign/sqrt(n)); nondegenerate symmetric bicharacter',
              adjoint_dimension=str(n),universal_grading_order=2,max_fusion_multiplicity=1))
    # The exceptional realized near-group C3+6; not hypothetical k>=3 rings.
    rows.append(record('NearGroup_C3_m6','near_group',[1]*3+[3+2*s.sqrt(3)],
                      realization='Evans-Gannon arXiv:1208.1500, known unitary C3+6 category',max_fusion_multiplicity=6))
    for n in [3,4,5,7,9,16,25,27,49,81]:
        rows.append(record(f'Center_TY_C{n}','TY_center',[1]*(2*n)+[2]*(n*(n-1)//2)+[s.sqrt(n)]*(2*n),
            modular=True,central_charge_mod8='0',realization='Gelaki-Naidu-Nikshych arXiv:0905.3117 Section 4; TY center with cyclic group and standard bicharacter'))
    rows.append(record('Center_TY_anisotropic_E3_2','TY_center',[1]*18+[2]*36+[3]*18,
        modular=True,central_charge_mod8='0',fs_exponent=12,twist_order=12,linear_T_conductor=12,
        realization='GNN Section 4; A=F3^2, chi(x,y)=zeta3^(x.y), tau=1/3; non-group-theoretical',
        invertible_exponent=6))
    return rows

if __name__=='__main__':
    groups=[pointed_cyclic,cyclic_twists,lambda:elementary_twists(3),lambda:elementary_twists(4),ty_near,exotics]
    with (ROOT/'results'/'families.jsonl').open('w') as f:
        for build in groups:
            rows=build()
            for row in rows: f.write(json.dumps(row)+'\n')
            print(build.__name__,len(rows),flush=True)
