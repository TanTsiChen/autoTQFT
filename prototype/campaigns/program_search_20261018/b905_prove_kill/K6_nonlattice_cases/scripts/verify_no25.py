"""Optimizer-independent exact verification of No.25's Fourier bounds.

Rebuilds character sums directly from binary dot products, verifies every
profile embedding and every rational inequality, and checks orbifold data.
"""
from fractions import Fraction as F
from itertools import product, permutations
from pathlib import Path
import json

ROOT=Path(__file__).resolve().parents[1]


def span(basis):
    out=[0]
    for x in basis:out += [v^x for v in out]
    return out


def pairing(x,y):return 1-2*((x&y).bit_count()%2)


def verify_models(data):
    models=data['maximal_models']
    # Independent closed forms for the four maximal quadratic maps.
    scalar=[((x.bit_count()+1)//2)%2 for x in range(64)]
    assert [m['q'] for m in models[:3]]==[[color*q for q in scalar] for color in (1,2,3)]
    special=[]
    for v in range(32):
        x,z=v&1,(v>>1)&1
        t=(v>>2).bit_count()%2
        special.append((t*(1^x^z))|((x*z)<<1))
    assert models[3]['q']==special
    for profile,cover in zip(data['profiles'],data['covering_embeddings']):
        assert profile['profile']==cover['profile'] and profile['center_images']==cover['center_images']
        image=span(cover['basis_images'])
        assert len(image)==len(set(image))==len(profile['q'])
        target=models[cover['maximal_model']]['q']
        assert [target[x] for x in image]==profile['q']
    tables=[]
    for m in models:
        s=m['scheme']
        cells,dual=s['primal_cells'],s['dual_cells']
        assert sorted(sum(cells,[]))==list(range(len(m['q'])))
        assert sorted(sum(dual,[]))==list(range(len(m['q'])))
        p=[]
        for cell in cells:
            assert len({m['q'][x] for x in cell})==1
            values={tuple(sum(pairing(x,y) for y in dc) for dc in dual) for x in cell}
            assert len(values)==1
            p.append(list(values.pop()))
        assert p==s['character_sums']
        tables.append(p)
    return tables


def spin5_scheme():
    # Even sign vectors of length five; use the first four coordinates
    # and append their parity. The polar form is the length-five dot product.
    vec=[x|((x.bit_count()%2)<<4) for x in range(16)]
    cells=[[0],[i for i,x in enumerate(vec) if x.bit_count()==4],
           [i for i,x in enumerate(vec) if x.bit_count()==2]]
    p=[]
    for c in cells:
        values={tuple(sum(pairing(vec[x],vec[y]) for y in d) for d in cells) for x in c}
        assert len(values)==1
        p.append(list(values.pop()))
    assert p==[[1,5,10],[1,-3,2],[1,1,-2]]
    return p


def kernel(q):
    a,b,c,d,e,f=q
    # Build C independently from the five printed Shimakura generators.
    bits=a|(b<<2)|(c<<4)|(d<<5)|(e<<6)|(f<<7)
    return bits in set(span([1|(1<<2),2|(2<<2),240,1|48,2|80]))


def verify_duals(data,duals,tables):
    models=data['maximal_models']
    total=0
    bounds=[]
    expected={(i,j) for i in range(4) for j in range(i,4)}
    assert {tuple(row['models']) for row in duals}==expected
    for row in duals:
        i,j=row['models']
        assert row['forbid_balanced'] and row['C2_orbits']==[[0],[1],[2],[3]]
        ds=[models[i]['scheme']['quadratic_values'],models[j]['scheme']['quadratic_values']]
        p=[tables[i],tables[j]]+[spin5_scheme()]*4
        coeff=[(v['character_type'],F(v['coefficient'])) for v in row['dual']]
        assert all(c>=0 for _,c in coeff)
        number=0
        for t in product(range(len(ds[0])),range(len(ds[1])),range(3),range(3),range(3),range(3)):
            q=[ds[0][t[0]],ds[1][t[1]]]+[int(x==2) for x in t[2:]]
            weight=sum((0,4,2)[x] for x in t[2:])
            if not kernel(q) or (4*(bool(q[0])+bool(q[1]))+weight)%8:continue
            if t[0] and t[1] and not q[0] and not q[1] and all(x==2 for x in t[2:]):continue
            value=F(0)
            for s,c in coeff:
                term=1
                for k in range(6):term*=p[k][t[k]][s[k]]
                value+=c*term
            if all(x==0 for x in t):
                upper=value+1
            else:assert value<=-1,(i,j,t,value)
            number+=1
        assert number==row['allowed_types']
        assert upper==F(row['exact_upper_bound']) and upper<2048
        strict_bound=1698 if i==j==3 else 1342 if j==3 else 1497 if i==j else 1020
        assert upper<strict_bound
        total+=number
        bounds.append(dict(models=[i,j],upper_bound=str(upper),strict_integer_upper_bound=strict_bound,
                           projective_dimension_bound=10))
    return total,bounds


def outer_check():
    # Explicit S4 actions on K = F2^4 / <1111>. Enumerate every elementary
    # subgroup, rather than relying on a list of conjugacy types.
    perms=list(permutations(range(4)))
    identity=tuple(range(4))
    def compose(a,b):return tuple(a[b[i]] for i in range(4))
    invol=[p for p in perms if compose(p,p)==identity]
    groups={frozenset([identity])}
    for g in invol:
        for h in list(groups):
            if all(compose(g,x)==compose(x,g) for x in h):
                groups.add(h|frozenset(compose(g,x) for x in h))
    rows=[]
    def canon(x):return x^15 if x&8 else x
    def act(x,p):return sum(((x>>i)&1)<<p[i] for i in range(4))
    for h in groups:
        d=len(h).bit_length()-1
        fixed=[x for x in range(8) if all(canon(act(x,p))==x for p in h)]
        k=len(fixed).bit_length()-1
        assert 2**k==len(fixed)
        rows.append(dict(permutation_rank=d,fixed_center_rank=k,
                         full_outer_rank_upper_bound=d+1,sum_bound=k+d+1))
    assert len(rows)==14 and max(r['sum_bound'] for r in rows)==5
    return rows


def orbifold():
    # Normalized root coordinates, exact rational arithmetic.
    rho=[F(3),F(2),F(1),F(0)]
    weights=[[F(1),F(0),F(0),F(0)], [F(1),F(1),F(0),F(0)],
             [F(1,2),F(1,2),F(1,2),F(-1,2)], [F(1,2)]*4]
    mins=[]
    for a in product(range(3),repeat=4):
        if a[0]+2*a[1]+a[2]+a[3]>2:continue
        lam=[sum(F(a[k])*weights[k][i] for k in range(4)) for i in range(4)]
        conformal=sum(x*(x+2*r) for x,r in zip(lam,rho))/16
        minimum=conformal-(lam[0]+lam[1])/2+F(1,2)
        mins.append(dict(highest_weight=list(a),twisted_minimum=str(minimum)))
    assert len(mins)==11 and min(F(x['twisted_minimum']) for x in mins)==F(1,4)
    bmins=[F(1,8),F(1,8),F(3,16)]
    assert 2*F(1,4)+4*min(bmins)==1
    assert 24+3*(2*12+4*4)-96==48
    # Every non-lattice row with dimension 48, from the supplied full table.
    import re
    source=json.loads((ROOT/'inputs/A11_results/schellekens_bounds.json').read_text())
    def dim(f):
        m=re.fullmatch(r'([A-G])(\d+),(\d+)(?:\^(\d+))?',f)
        a,n,level,mul=m.groups();n=int(n);mul=int(mul or 1)
        v={'A':n*(n+2),'B':n*(2*n+1),'C':n*(2*n+1),'D':n*(2*n-1),
           'E':{6:78,7:133,8:248}.get(n,0),'F':52,'G':14}[a]
        return mul*v
    targets=[r['number'] for r in source['rows'] if sum(dim(f) for f in r['weight_one'].split())==48]
    assert targets==list(range(5,12))
    return dict(D4_twisted_minima=mins,B2_twisted_minima=[str(x) for x in bmins],
                twisted_weight_lower_bound=1,orbifold_weight_one_dimension=48,
                possible_orbifold_numbers=targets)


def main():
    data=json.loads((ROOT/'results/no25_profiles.json').read_text())
    duals=json.loads((ROOT/'results/no25_lp.json').read_text())
    tables=verify_models(data)
    total,bounds=verify_duals(data,duals,tables)
    out=dict(status='PASS: exact finite certificates; No.25 excluded using the stated covering and orbifold lemmas',
             covering_profiles=len(data['profiles']),maximal_models=len(data['maximal_models']),
             verified_duals=len(bounds),checked_allowed_types=total,bounds=bounds,
             outer_fixed_center_profiles=outer_check(),orbifold=orbifold(),
             full_anomaly_free_rank_upper_bound=15)
    (ROOT/'results/no25_verified.json').write_text(json.dumps(out,indent=2)+'\n')
    print({k:v for k,v in out.items() if k not in ('bounds','outer_fixed_center_profiles','orbifold')})


if __name__=='__main__':main()
