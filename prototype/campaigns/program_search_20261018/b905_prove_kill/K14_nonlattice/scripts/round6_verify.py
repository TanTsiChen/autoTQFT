"""Independent integer audit of the round-six bounds and Cartan data.

Uses direct neighbour membership and enumerated center elements,
not the producers' matrix fixed-space computations.
"""
from collections import Counter
from itertools import permutations
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
cartan=json.loads((ROOT/'results/round6_cartan.json').read_text())['examples']
outer=json.loads((ROOT/'results/round6_outer.json').read_text())
comp=json.loads((ROOT/'results/round6_complement_outer.json').read_text())
R=[65535]+[sum(((x >> j)&1)<<x for x in range(16)) for j in range(4)]


def expand(basis):
    out=[0]
    for b in basis:out += [v^b for v in out]
    return out


def independent_basis(values):
    piv={}
    for v in values:
        while v:
            j=v.bit_length()-1
            if j in piv:v^=piv[j]
            else:piv[j]=v;break
    return list(piv.values())


def in_parent(v):
    if any(x%2 for x in v[:16]):return False
    mask=sum(((x//2)%2)<<i for i,x in enumerate(v[:16]))
    if any((mask&r).bit_count()%2 for r in R):return False
    y=v[16:]
    return len({x%2 for x in y})==1 and sum(y)%4==0


def in_neighbour(v,data):
    h=data['shift_scaled_by_two']
    g=[x+y for x,y in zip(h,data['period_correction_scaled_by_two'])]
    for e in (0,1):
        w=[x-e*y for x,y in zip(v,g)]
        if in_parent(w) and sum(x*y for x,y in zip(w,h))%4==0:return True
    return False


def determinant(matrix):
    a=[row[:] for row in matrix];previous=1;sign=1
    for i in range(len(a)-1):
        if a[i][i]==0:
            j=next(j for j in range(i+1,len(a)) if a[j][i])
            a[i],a[j]=a[j],a[i];sign=-sign
        pivot=a[i][i]
        for j in range(i+1,len(a)):
            for k in range(i+1,len(a)):
                numerator=a[j][k]*pivot-a[j][i]*a[i][k]
                assert numerator%previous==0
                a[j][k]=numerator//previous
            a[j][i]=0
        previous=pivot
    return sign*a[-1][-1]


def qfunction(gram):
    upper=[sum((gram[i][j]%2)<<j for j in range(i+1,len(gram))) for i in range(len(gram))]
    diagonal=[gram[i][i]//2%2 for i in range(len(gram))]
    def q(v):
        ans=0;w=v
        while w:
            bit=w&-w;i=bit.bit_length()-1;w^=bit
            ans ^= diagonal[i]^((upper[i]&v).bit_count()%2)
        return ans
    return q


def quadratic_index_on(values,q):
    basis=independent_basis(values);n=len(basis)
    assert len(values)==1 << n
    polar=[sum((q(a^b)^q(a)^q(b))<<j for j,b in enumerate(basis)) for a in basis]
    pr=len(independent_basis(polar));assert pr%2==0
    gauss=sum(1-2*q(v) for v in values)
    if gauss==0:return n-pr//2-1
    assert abs(gauss)==1 << (n-pr//2)
    return n-pr//2-int(gauss<0)


S=cartan['6']['support']
source={v:i for i,v in enumerate(expand([1|(x<<1) for x in S[:5]]))}
def extend(p):
    image=expand([1|(S[p[i]]<<1) for i in range(5)])
    return [image[source[1|(x<<1)]]>>1 for x in range(16)]

stars=[frozenset(v) for v in comp['six_mystic_stars']]
words=cartan['10']['component_sign_code']
to_original={}
for p in permutations(range(6)):
    affine=extend(p)
    action={w:sum(((w >> i)&1)<<affine[i] for i in range(16)) for w in words}
    mystic=tuple(stars.index(frozenset(action[w] for w in star)) for star in stars)
    to_original[mystic]=affine
assert len(to_original)==720
code_map={int(k):v for k,v in comp['even_six_word_to_shortened_code'].items()}

records=[]
for weight in ('6','10'):
    d=cartan[weight];B=d['cocharacter_basis_scaled_by_two'];G=d['cocharacter_gram']
    assert abs(determinant(B))==2**29 and determinant(G)==2**10
    assert all(in_neighbour(v,d) for v in B)
    for i in range(24):
        for j in range(24):
            assert sum(a*b for a,b in zip(B[i],B[j]))==4*G[i][j]
    q=qfunction(G)
    witness=d['toral_witness_binary_basis'];labels=expand(witness)
    assert len(set(labels))==2**17 and all(q(v)==0 for v in labels)
    centre=expand(d['centre_two_torsion_basis'])
    physical={v:[sum(B[i][j] for i in range(24) if v >> i & 1) for j in range(24)] for v in centre}
    radical=[v for v in centre if q(v)==0 and
        all(sum(G[i][j] for i in range(24) if v >> i & 1)%2==0 for j in range(24))]
    assert len(radical)==32
    if weight=='6':assert {v for v in centre if q(v)==0}==set(radical)
    # Enumerate central periods of the simply connected derived factors.
    untouched=[i for i in range(16) if i not in d['support']]
    mu2=[0]*16+[-1,1,2,0,0,0,0,0]
    derived=[]
    for mask in range(1 << len(untouched)):
        c=sum(((mask >> j)&1)<<i for j,i in enumerate(untouched))
        for z7 in (0,1):
            for z1 in ((0,1) if weight=='10' else (0,)):
                v=[2*((c >> i)&1) for i in range(16)]+[0]*8
                v=[a+z7*b for a,b in zip(v,mu2)]
                v[16]+=z1;v[17]+=z1
                if in_neighbour(v,d):derived.append((c,z7,z1))
    assert derived==[(c,0,0) for c in sorted(d['derived_A1_central_kernel'])]
    # Verify F^B by testing physical equality modulo 2 L directly.
    rows=outer['rows'] if weight=='6' else comp['rows']
    verified=[]
    for row in rows:
        actions=[]
        if weight=='6':
            for gen in row['generators']:
                p=extend([x-1 for x in gen['permutation']])
                negative=sum(1 << x for x in S) if gen['sign'] else 0
                actions.append((p,negative))
        else:
            for gen in row['signed_six_point_generators']:
                gen=[x-1 for x in gen];p=tuple(gen[i]%6 for i in range(6))
                sign=sum(int(gen[i]>=6)<<p[i] for i in range(6))
                actions.append((to_original[p],code_map[sign]))
        fixed=[]
        for mask,v in physical.items():
            good=True
            for p,negative in actions:
                w=v[:]
                for i in range(16):w[p[i]]=v[i]*(-1 if negative >> p[i]&1 else 1)
                delta=[a-b for a,b in zip(w,v)]
                if any(x%2 for x in delta) or not in_neighbour([x//2 for x in delta],d):
                    good=False;break
            if good:fixed.append(mask)
        k=(len(set(fixed)&set(radical))).bit_length()-1
        assert 1 << k==len(set(fixed)&set(radical))
        assert k==row['central_anomaly_radical_fixed_dimension']
        assert quadratic_index_on(fixed,q)==row['centre_fixed_anomaly']['witt_index']
        bound=14+k+row['rank']
        assert bound==(row['full_rank_upper_by_central_completion'] if weight=='6' else row['central_completion_bound'])
        verified.append(bound)
    assert max(verified)==(20 if weight=='6' else 24)
    records.append(dict(weight=int(weight),toral_rank=17,toral_involutions_checked=2**17-1,
        central_anomaly_radical_dimension=5,outer_classes_checked=len(rows),
        central_completion_full_upper=max(verified),
        derived_central_kernel_size=len(derived),
        exact_full_rank=None))

enum=json.loads((ROOT/'results/round6_complement_enumeration.json').read_text())
assert enum['all_elementary_subgroups']==50969 and enum['full_conjugacy_classes']==290
probe=json.loads((ROOT/'results/round6_nontoral_probe.json').read_text())
assert probe['commutator_subspaces']==310 and probe['best_rank_in_this_search']==16
rank18=json.loads((ROOT/'results/round6_rank18.json').read_text())
assert all(r['full_lower_rank']==18 and r['involution_counts']==
           {'inner_nonidentity':131071,'outer':131072} for r in rank18['examples'])
out=dict(status='PASS',examples=records,six_support_KILL_excluded=True,
    full_rank_lower_bounds={'32':18,'40':23},
    complementary_KILL_excluded=False,exact_full_ranks_resolved=False,
    complete_outer_lift_classification=False,complete_outer_twisted_weight_table=False,
    two_independent_VOA_methods_verified=False,
    independent_methods_scope='Group enumeration and lattice arithmetic only; no KILL claim')
(ROOT/'results/round6_verification.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out,indent=2))
