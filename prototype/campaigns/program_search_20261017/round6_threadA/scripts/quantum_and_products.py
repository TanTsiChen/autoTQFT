"""Supplemental exact WZW checks and mixed-product prime-support stress."""
from collections import Counter
from itertools import combinations, product
from pathlib import Path
import json
from math import gcd, lcm
import sympy as sp
from exact_groups import hist_stats

OUT=Path(__file__).resolve().parents[1]/'results'


def save(name,x):
    (OUT/name).write_text(json.dumps(x,indent=2,sort_keys=True)+'\n')


def read(name):
    return json.loads((OUT/name).read_text())


def quantum():
    r=4
    rho=sp.Matrix([3,2,1,0])
    weights=[sp.Matrix([1,0,0,0]),sp.Matrix([1,1,0,0]),
             sp.Matrix([sp.Rational(1,2)]*3+[sp.Rational(-1,2)]),
             sp.Matrix([sp.Rational(1,2)]*4)]
    roots=[]
    for i,j in combinations(range(r),2):
        for sign in [1,-1]:
            a=sp.zeros(r,1); a[i]=1; a[j]=sign; roots.append(a)
    den=sp.prod(sp.sin(sp.pi*rho.dot(a)/8) for a in roots)
    data=[]
    for labs in product(range(3),repeat=4):
        if labs[0]+2*labs[1]+labs[2]+labs[3]>2:
            continue
        w=sum((m*v for m,v in zip(labs,weights)),sp.zeros(r,1))
        d=sp.simplify(sp.prod(sp.sin(sp.pi*(rho+w).dot(a)/8) for a in roots)/den)
        assert d in [1,2]
        twist=sp.Rational(w.dot(w+2*rho),16)%1
        data.append({'highest_weight':labs,'dimension':int(d),'twist_exponent':str(twist)})
    assert Counter(x['dimension'] for x in data)=={1:4,2:7}
    su3=[]
    for a in range(4):
        for b in range(4-a):
            d=sp.simplify(sp.sin((a+1)*sp.pi/6)*sp.sin((b+1)*sp.pi/6)*sp.sin((a+b+2)*sp.pi/6)
                          /(sp.sin(sp.pi/6)**2*sp.sin(2*sp.pi/6)))
            assert d in [1,2,3]
            su3.append({'highest_weight':[a,b],'dimension':int(d)})
    assert Counter(x['dimension'] for x in su3)=={1:3,2:6,3:1}
    save('quantum_checks.json',{'D4_level2':data,'D4_level2_stats':hist_stats({1:4,2:7}),
        'SU3_level3':su3,'SU3_level3_stats':hist_stats({1:3,2:6,3:1}),
        'source':'standard quantum Weyl dimension formula; exact sine radicals, no floating-point comparisons',
        'exotics':{'Haagerup_Izumi':'nonintegral, outside A603/A619 domain',
                   'extended_Haagerup':'nonintegral, outside A603/A619 domain; no new data reconstruction',
                   'Asaeda_Haagerup':'nonintegral, outside A603/A619 domain; no new data reconstruction',
                   'irrational_near_groups':'outside A603/A619 domain; not used to claim coverage'}})


def product_checks():
    rows=read('groups.json')+read('formula_groups.json')
    spectra=[(r['name'],r['degrees_double']) for r in rows if 'degrees_double' in r]
    spectra += [('SO(8)_2',{1:4,2:7}),('SU(3)_3',{1:3,2:6,3:1})]
    def maximal(supports):
        fs=set(map(frozenset,supports))
        return tuple(sorted((s for s in fs if not any(s<t for t in fs)),key=lambda s:tuple(sorted(s))))
    unique={}
    certificates=[]
    for name,hist in spectra:
        fs=maximal([set(map(int,sp.factorint(int(d)))) for d in hist])
        key=tuple(tuple(sorted(s)) for s in fs)
        unique.setdefault(key,name)
        union=frozenset().union(*fs)
        witness=next(((a,b) for a in fs for b in fs if a|b==union),None)
        certificates.append({'name':name,'prime_support':sorted(union),
             'two_cover':[sorted(x) for x in witness] if witness else None})
    families=[(name,[frozenset(s) for s in key]) for key,name in unique.items()]
    worst=sp.Rational(0)
    pairs=0
    for i,(an,af) in enumerate(families):
        for bn,bf in families[i:]:
            allp=frozenset().union(*af,*bf)
            sigma=max(len(a|b) for a in af for b in bf)
            assert len(allp)<=2*sigma
            pairs+=1
            if sigma:
                worst=max(worst,sp.Rational(len(allp),sigma))
    assert all(r['two_cover'] is not None for r in certificates)
    # All arbitrary finite products of these spectra pass: multiply first
    # dimensions of their two-covers, and separately the second dimensions.
    save('mixed_products.json',{'unique_prime_support_patterns':len(families),
        'unordered_pair_tests_including_self':pairs,'max_rho_over_sigma':str(worst),
        'two_cover_certificates':certificates,
        'all_product_certificate':'Every listed spectrum has a two-simple prime cover. Pairing first witnesses and second witnesses proves the bound for arbitrary finite mixed products.',
        'fixed_power_asymptotic':'For any fixed spectrum, sigma(C^k)=|rho(C)| once k>=|rho(C)|, by choosing at most one prime witness per factor.'})


def cyclic_twists():
    rows=[]
    for n in range(1,17):
        for u in range(n):
            exps=[sp.Rational(a*b,n)+sp.Rational(u*a*a,n*n) for a,b in product(range(n),repeat=2)]
            order=lcm(*(int(x.q) for x in exps))
            assert order==n*n//gcd(n,u)
            rows.append({'n':n,'cocycle':u,'rank':n*n,'dimension':n*n,
                         'simple_dimensions':'all 1','twist_order':order,
                         'A603':'pointed, excluded from nonpointed bound','A619':'rho=sigma=0'})
    save('twisted_cyclic.json',rows)


if __name__=='__main__':
    quantum()
    product_checks()
    cyclic_twists()
    print({'quantum':'exact D4 level 2 and SU3 level 3 passed',
           'mixed_products':read('mixed_products.json')['unordered_pair_tests_including_self'],
           'cyclic_twists':len(read('twisted_cyclic.json'))})
