"""Exact certificates for the card ledger; no numerical decisions."""
from collections import Counter
from itertools import combinations, product
from pathlib import Path
import hashlib
import json
from math import gcd, isqrt
import numpy as np
import sympy as sp
from exact_groups import dihedral, hist_stats, metacyclic

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"results"


def save(name,value):
    (OUT/name).write_text(json.dumps(value,indent=2,sort_keys=True)+"\n")


def read(name):
    return json.loads((OUT/name).read_text())


def tensor(a,b):
    c=Counter()
    for d,m in a.items():
        for e,n in b.items():
            c[int(d)*int(e)]+=int(m)*int(n)
    return dict(c)


def mod_rank(matrix,p):
    a=[list(map(lambda x:x%p,row)) for row in matrix]
    rank=0
    for j in range(len(a[0])):
        pivot=next((i for i in range(rank,len(a)) if a[i][j]),None)
        if pivot is None:
            continue
        a[rank],a[pivot]=a[pivot],a[rank]
        iv=pow(a[rank][j],-1,p)
        a[rank]=[x*iv%p for x in a[rank]]
        for i in range(len(a)):
            if i!=rank and a[i][j]:
                v=a[i][j]
                a[i]=[(x-v*y)%p for x,y in zip(a[i],a[rank])]
        rank+=1
    return rank


def twisted_abelian(p,n,terms):
    hist=Counter()
    rank_count=Counter()
    for g in product(range(p),repeat=n):
        b=[[0]*n for _ in range(n)]
        for i,j,k in terms:
            for u,v,c in [(j,k,g[i]),(i,k,-g[j]),(i,j,g[k])]:
                b[u][v]+=c
                b[v][u]-=c
        r=mod_rank(b,p)
        assert r%2==0
        rank_count[r]+=1
        hist[p**(r//2)]+=p**(n-r)
    s=hist_stats(hist)
    assert s["dimension"]==p**(2*n)
    if s["rho"]:
        assert 32*s["rank"]<=11*s["dimension"]
    return {"p":p,"n":n,"type_III_terms":terms,"contraction_ranks":dict(rank_count),
            "degrees":dict(hist),"stats":s}


def rings():
    result=[]
    for rank in range(1,8):
        payload=json.loads((ROOT/f"inputs/rings/rings_rank{rank}.json").read_text())
        for ri,ring in enumerate(payload["replay"]["rings"]):
            n=np.zeros((rank,rank,rank),dtype=np.int64)
            for i,j,k,m in ring["N"]:
                n[int(i)-1,int(j)-1,int(k)-1]=m
            assert np.array_equal(n[0],np.eye(rank,dtype=int))
            assert np.array_equal(n[:,0,:],np.eye(rank,dtype=int))
            assert np.array_equal(np.einsum('ijm,mkl->ijkl',n,n),np.einsum('jkm,iml->ijkl',n,n))
            dual=[x-1 for x in ring["dual"]]
            assert all(dual[dual[i]]==i for i in range(rank))
            assert all(n[i,j,0]==int(j==dual[i]) for i in range(rank) for j in range(rank))
            assert all(n[i,j,k]==n[dual[i],k,j]==n[k,dual[j],i]
                       and n[i,j,k]==n[dual[j],dual[i],dual[k]]
                       for i,j,k in product(range(rank),repeat=3))
            a=sp.Matrix(n.sum(axis=0))
            candidates=[]
            _,factors=sp.factor_list(a.charpoly().as_expr())
            for f,m in factors:
                var=next(iter(f.free_symbols))
                if sp.degree(f,var)!=1:
                    continue
                lam=sp.solve(f,var)[0]
                for v in (a-lam*sp.eye(rank)).nullspace():
                    if v[0] and all(x/v[0]>0 for x in v):
                        candidates.append([sp.Rational(x/v[0]) for x in v])
            row={"rank":rank,"index":ri,"based_ring_identities":True,
                 "categorification_claim":False}
            if candidates:
                assert len(candidates)==1
                dims=candidates[0]
                assert all(d.q==1 for d in dims)
                assert all(sum(n[i,j,k]*dims[k] for k in range(rank))==dims[i]*dims[j]
                           for i in range(rank) for j in range(rank))
                row["FP_dimensions"]=[int(d) for d in dims]
                row["stats"]=hist_stats(Counter(map(int,dims)))
            else:
                row["FP_dimensions"]="nonintegral (no positive rational PF eigenvector)"
            result.append(row)
    assert len(result)==115
    save("ring_checks.json",result)
    return result


def indicators():
    z=sp.Symbol('z')
    records=[]
    for p in [2,3,5,7,11]:
        modulus=sp.cyclotomic_poly(p,z)
        for u in range(p):
            omega=lambda a,b,c:u*a*((b+c)//p)%p
            assert all((omega(b,c,d)+omega(a,(b+c)%p,d)+omega(a,b,c)
                        -omega((a+b)%p,c,d)-omega(a,b,(c+d)%p))%p==0
                       for a,b,c,d in product(range(p),repeat=4))
            assert all(sum(omega(a,(j*a)%p,a) for j in range(1,p))%p==u*a*a%p
                       for a in range(p))
            poly=sp.rem(sum(z**((u*a*a)%p) for a in range(p)),modulus,z)
            records.append({"category":f"Vec_C{p}^omega{u}","n":p,
                            "cyclotomic_modulus":str(modulus),"regular_indicator":str(poly)})
    f55=metacyclic(11,5,3,name="F55")
    assert all(int(f55.t[i,j])%5==(i+j)%5 for i,j in product(range(55),repeat=2))
    d122=dihedral(61)
    assert d122.degrees=={1:2,2:30}
    save('jordan_family.json',{'test':d122.record(),
         'parametric_degrees':'Rep(Dih(2p)): 1^2, 2^((p-1)/2), p odd prime',
         'faithful_degree':2,'pointed_index':'p, unbounded',
         'classical_Jordan_degree_two_bound':60})
    assert f55.n==55
    # Element encoding is (a,b) with index 5*a+b.  Projection to C5 is b.
    coeff=Counter()
    for i,order in enumerate(f55.orders):
        if 5%order==0:
            b=i%5
            coeff[b*b%5]+=1
    nu=sp.rem(sum(c*z**a for a,c in coeff.items()),sp.cyclotomic_poly(5,z),z)
    nu_conj=sp.rem(sum(c*z**((-a)%5) for a,c in coeff.items()),sp.cyclotomic_poly(5,z),z)
    square=sp.rem(nu*nu_conj,sp.cyclotomic_poly(5,z),z)
    # t=z+z^-1 satisfies t^2+t-1=0; sqrt(5)=1+2t.
    expected=sp.rem(705-220*(1+2*(z+z**4)),sp.cyclotomic_poly(5,z),z)
    assert square==expected
    assert sp.Poly(square,z).degree()>0
    assert f55.double_degrees=={1:5,5:24,11:20}
    records.append({"category":"Vec_(C11:C5)^infl(omega1)","n":5,
        "coefficient_histogram":dict(coeff),"indicator_polynomial":str(nu),
        "indicator_radical":"11*sqrt(5)-10","modular_center_regular_indicator":str(square),
        "modular_center_regular_indicator_radical":"705-220*sqrt(5)",
        "minimal_polynomial_center_indicator":str(sp.minpoly(705-220*sp.sqrt(5))),
        "center_degrees":f55.double_degrees,"center_dimension":3025,
        "reason_twisted_dimensions_unchanged":"all nonidentity centralizers are cyclic; identity slant cocycle is trivial"})
    save("indicators.json",records)
    return records


def parity_fibers():
    g=dihedral(20)
    par=[(i//2)%2 for i in range(g.n)]
    assert all(par[int(g.t[i,j])]==(par[i]+par[j])%2 for i,j in product(range(g.n),repeat=2))
    pairs=Counter(); triples=Counter()
    com=g.t==g.t.T
    for x,y in product(range(g.n),repeat=2):
        if not com[x,y]:
            continue
        pairs[2*par[x]+par[y]]+=1
        for z in range(g.n):
            if com[x,z] and com[y,z]:
                triples[4*par[x]+2*par[y]+par[z]]+=1
    assert pairs=={0:160,1:120,2:120,3:120}
    assert triples=={0:1280,**{j:1040 for j in range(1,8)}}
    rows=[]
    for k in [1,2,3,10,25,100]:
        order=2*20**k
        rr=sum(n**k for n in pairs.values())//order
        rd=sum(n**k for n in triples.values())//order
        assert rr==(8**k+3*6**k)//2
        assert rd==(64**k+7*52**k)//2
        assert 32*rd<=11*order**2
        rows.append({'k':k,'group_order':order,'rank_rep':rr,'rank_double':rd})
    save('parity_fiber_certificate.json',{'base':'Dih(40), parity of rotation exponent',
        'commuting_pair_counts_by_parity':dict(pairs),
        'pairwise_commuting_triple_counts_by_parity':dict(triples),
        'records':rows,'independent_of_supplied_code':True,
        'double_ratio_formula':'((64/400)^k + 7*(52/400)^k)/8 -> 0',
        'prime_budget_argument':'All double dimensions divide the group order, with primes only 2 and 5; hence |rho|<=2<=2*sigma unless pointed.'})


def main():
    ringrows=rings()
    ind=indicators()
    parity_fibers()
    twist=[]
    for p,n in [(2,3),(2,4),(2,5),(2,6),(3,3),(3,4),(3,5),(5,3),(5,4)]:
        options=[[(0,1,2)],list(combinations(range(n),3))]
        if n>=5:
            options.append([(0,1,2),(0,3,4)])
        for terms in options:
            twist.append(twisted_abelian(p,n,terms))
    save("twisted_abelian.json",twist)
    groups={r["name"]:r for r in read("groups.json")}
    s3=groups['S3']; a4=groups['A4']; a5=groups['A5']
    f55=metacyclic(11,5,3,name="F55")
    ds=hist_stats(tensor(s3['degrees_double'],f55.double_degrees))
    assert len(ds['rho'])==4 and ds['sigma']==2
    assert len(a5['stats_rep']['rho'])==3 and a5['stats_rep']['sigma']==1
    assert sp.Rational(10,18)>sp.Rational(1,2)
    assert sp.Rational(10,18)-sp.Rational(1,2)==sp.Rational(1,18)
    assert sp.Rational(11,32)==sp.Rational(22,64)
    assert isqrt(32)**2!=32
    assert s3['element_orders']=={'1':1,'2':3,'3':2}
    cards=[
      {'id':'A601','verdict':'REFUTED','witness':'Ising','rank':3,'dimension':4,'ratio':'3/4','claimed_bound':'5/8'},
      {'id':'A602','verdict':'REFUTED','witness':'TY(C3^2)','rank':10,'dimension':18,'ratio':'5/9','gap':'1/18, not 1/2^(2m+1)'},
      {'id':'A603','verdict':'TRIVIAL','bound':'11/32','equality':['D(Dih(8))','SO(8)_2'],
       'equality_criterion':'FPdim(C_ad)=8 and all noninvertible simple dimensions are 2','proof':'FLAGSHIP.tex'},
      {'id':'A604','verdict':'REFUTED','witness':'SO(8)_2','degrees':{1:4,2:7},'dimension':32,
       'obstruction':'a Lagrangian algebra would have irrational dimension sqrt(32) in an integral category'},
      {'id':'A605','verdict':'REFUTED','witness':'Rep(S3)','p':3,'degrees':s3['degrees_rep'],'pointed_dimension':2},
      {'id':'A606','verdict':'REFUTED','witness':'Rep(A4)','p':3,'degrees':a4['degrees_rep'],
       'center_order':a4['center_order'],'adjoint':'Rep(A4) at every iteration'},
      {'id':'A607','verdict':'REFUTED','witness':'Vec_A5','degrees':{1:60},
       'obstruction':'pointed category solvable iff its grading group is solvable; A5 is nonabelian simple'},
      {'id':'A608','verdict':'REFUTED','witness':'Rep(Dih(122))','faithful_degree':2,
       'pointed_index':61,'classical_Jordan_bound':60,'unbounded_family':'p for Rep(Dih(2p))'},
      {'id':'A609','verdict':'REFUTED','witness':'Rep(Dih(10))','largest_nilpotent_subcategory_dimension':2,
       'index':5,'largest_degree_squared':4},
      {'id':'A610','verdict':'REFUTED','witness':'Rep(A5)','rho':a5['stats_rep']['rho'],'sigma':1},
      {'id':'A611','verdict':'REFUTED','witness':'D(S3) x D(C11:C5)','stats':ds,
       'degrees':tensor(s3['degrees_double'],f55.double_degrees)},
      {'id':'A612','verdict':'REFUTED','witness':'Vec_C3^omega1','n':3,'dimension':3,
       'regular_indicator':'1+2*zeta3','minimal_polynomial':'x^2+3'},
      {'id':'A613','verdict':'REFUTED','witness':'Z(Vec_(C11:C5)^infl(omega1))','n':5,
       'regular_indicator':'705-220*sqrt(5)','dimension':3025,'rank':49},
      {'id':'A614','verdict':'REFUTED','witness':'Rep(S3)','n':3,'regular_indicator':3,
       'fusion_subcategory_dimensions':[1,2,6]},
      {'id':'A615','verdict':'REFUTED','witness':'Vec_S3 and Rep(S3)','p':2,'prime_to_p_counts':[6,2]},
      {'id':'A616','verdict':'TRIVIAL','conditional_on':'ordinary McKay equality for the relevant centralizers',
       'witness':'D(S3), p=2','counts':[4,4],'proof':'FLAGSHIP.tex'},
      {'id':'A617','verdict':'REFUTED','witness':'D(S3)','exponent':6,'twist_orders':[1,2,3]},
      {'id':'A618','verdict':'REFUTED','witness':'D(A5)','twist_orders':[1,2,3,5],
       'twist_prime_graph_components':3,'degree_prime_graph_components':1,'degrees':a5['degrees_double']},
      {'id':'A619','verdict':'UNRESOLVED','guess':'integral modular categories satisfy |rho| <= 2*sigma',
       'not_a_survivor':True,'reasons':['novelty unchecked','full SmallGroups and sporadic-double gauntlet absent',
                                     'no verified general-group implication or smallest open category',
                                     'no noncategorifiable ring or modular datum separating witness']}
    ]
    save('cards.json',cards)
    # Exact support tests across the new integral-modular spectra.
    checked=[]
    for row in list(groups.values())+read('formula_groups.json'):
        if 'degrees_double' in row:
            s=hist_stats(row['degrees_double'])
            assert len(s['rho'])<=2*s['sigma']
            checked.append({'name':row['name'],'stats':s})
    for row in twist:
        s=row['stats']
        assert len(s['rho'])<=2*s['sigma']
    save('A619_checks.json',{'explicit_and_formula_double_spectra':checked,
        'twisted_abelian_spectra':len(twist),'twisted_frobenius_55_spectrum':hist_stats(f55.double_degrees),
        'scope':'finite checks and named families only; no general theorem and no SURVIVES verdict'})
    save('ring_counts.json',{'total':len(ringrows),'integral':sum('stats' in x for x in ringrows),
        'interpretation':'based rings only; no categorification inferred'})
    current={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest()
             for p in sorted((ROOT/'inputs').rglob('*')) if p.is_file()}
    assert current==read('input_hashes.json')
    save('verification.json',{'cards':len(cards),'refuted':sum(c['verdict']=='REFUTED' for c in cards),
        'trivial':sum(c['verdict']=='TRIVIAL' for c in cards),'unresolved':1,'survives':0,
        'inputs_unchanged':True,'input_files':len(current),'arithmetic':'exact integers, rationals, cyclotomic reduction'})
    print(json.dumps(read('verification.json'),indent=2))


if __name__=='__main__':
    main()
