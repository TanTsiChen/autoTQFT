"""The weight-ten component group and its 290 GAP conjugacy classes.

The shortened code is an even six-point permutation module after
the exceptional outer automorphism of S6.  Recover those six points
from its weight-four words, rather than confusing it with the
punctured Reed--Muller code on the original ten points.
This is not a claim that its extension by the inner VOA group splits.
"""
import ast
from collections import Counter
import csv
from itertools import combinations, permutations
import json
from pathlib import Path
from sympy import Matrix
from binary_algebra import span, pack, nullspace, rank, quadratic_index

ROOT=Path(__file__).resolve().parents[1]
all_data=json.loads((ROOT/'results/round6_cartan.json').read_text())['examples']
data=all_data['10'];S=all_data['6']['support'];T=data['support']
B=Matrix(data['cocharacter_basis_scaled_by_two']);inv=B.inv()
G=Matrix(data['cocharacter_gram'])
source={v:i for i,v in enumerate(span([1|(x<<1) for x in S[:5]]))}
partitions={}
for triple in combinations(range(6),3):
    x=S[triple[0]]^S[triple[1]]^S[triple[2]]
    assert x in T
    partitions.setdefault(x,[]).append(sum(1 << j for j in triple))
assert len(partitions)==10
assert all(len(v)==2 and v[0]^v[1]==63 for v in partitions.values())
even6=[v for v in range(64) if v.bit_count()%2==0]
words=data['component_sign_code'];ones=sum(1 << x for x in T)
weight4=sorted(w for w in words if w.bit_count()==4)
stars=[frozenset(c) for c in combinations(weight4,5)
       if all((a^b).bit_count()==6 for a,b in combinations(c,2))]
assert len(stars)==6
pair_code={sum(1 << i for i,star in enumerate(stars) if c in star):ones^c for c in weight4}
assert set(pair_code)=={(1 << i)|(1 << j) for i,j in combinations(range(6),2)}
even_basis=[(1 << i)|32 for i in range(5)]
code_basis=[pair_code[v] for v in even_basis]
code_map=dict(zip(span(even_basis),span(code_basis)))
assert len(set(code_map.values()))==32
assert set(code_map.values())==set(data['component_sign_code'])
assert all(code_map[x^y]==code_map[x]^code_map[y] for x in even6 for y in even6)
original_permutation={}
for p in permutations(range(6)):
    images=span([1|(S[p[i]]<<1) for i in range(5)])
    affine=[images[source[1|(x<<1)]]>>1 for x in range(16)]
    action={w:sum(((w >> i)&1)<<affine[i] for i in range(16)) for w in words}
    mystic=tuple(stars.index(frozenset(action[c] for c in star)) for star in stars)
    assert mystic not in original_permutation
    original_permutation[mystic]=(p,affine)
    if p==(1,0,2,3,4,5):
        assert sum(mystic[i]!=i for i in range(6))==6
    for v,c in code_map.items():
        pv=sum(((v >> i)&1)<<mystic[i] for i in range(6))
        assert code_map[pv]==action[c]
assert len(original_permutation)==720

centre=data['centre_two_torsion_basis'];cdim=len(centre)
coords={w:i for i,w in enumerate(span(centre))}
CL=Matrix([[int(v >> j & 1) for j in range(24)] for v in centre]);CG=CL*G*CL.T
cache={}
radical_equations=[pack([int((CL*G)[i,j])%2 for i in range(cdim)]) for j in range(24)]
central_radical=nullspace(radical_equations,cdim)
assert len(central_radical)==5
radical_lift=Matrix([[v >> i & 1 for i in range(cdim)] for v in central_radical])
assert quadratic_index((radical_lift*CG*radical_lift.T).tolist())['witt_index']==5


def compose(p,q):return tuple(p[q[i]] for i in range(12))


def decode(p):
    perm=[p[i]%6 for i in range(6)]
    signs=sum(int(p[i]>=6)<<perm[i] for i in range(6))
    assert signs in even6
    assert all(p[i+6]==(p[i]+6)%12 for i in range(6))
    original,affine=original_permutation[tuple(perm)]
    return perm,signs,affine


def centre_action(p):
    if p in cache:return cache[p]
    perm,signs,affine=decode(p);negative=code_map[signs]
    image=[]
    for v in B.tolist():
        w=v[:]
        for i in range(16):w[affine[i]]=v[i]*(-1 if negative >> affine[i]&1 else 1)
        image.append(w)
    M=Matrix(image)*inv
    assert all(v.q==1 for v in M)
    assert M*G*M.T==G
    binary=[pack([int(v)%2 for v in row]) for row in M.tolist()]
    def apply(v):
        w=0
        for i,row in enumerate(binary):
            if v >> i & 1:w^=row
        return w
    result=[coords[apply(v)] for v in centre]
    cache[p]=result
    return result


rows=[]
for row in csv.DictReader((ROOT/'results/round6_complement_outer_gap.tsv').open(),delimiter='\t'):
    gens=[tuple(v-1 for v in p) for p in ast.literal_eval(row['generators'])]
    ident=tuple(range(12));H={ident}
    for p in gens:
        assert compose(p,p)==ident
        assert all(compose(p,q)==compose(q,p) for q in gens)
        H|={compose(p,q) for q in list(H)}
    d=int(row['rank']);assert len(H)==1 << d
    equations=[]
    for p in gens:
        changes=[v^(1 << i) for i,v in enumerate(centre_action(p))]
        equations += [pack([v >> i & 1 for v in changes]) for i in range(cdim)]
    fixed=nullspace(equations,cdim)
    radical_fixed=nullspace(equations+radical_equations,cdim)
    K=Matrix([[v >> i & 1 for i in range(cdim)] for v in fixed])
    q=quadratic_index([[int(x) for x in v] for v in (K*CG*K.T).tolist()]) if fixed else quadratic_index([])
    ordinary_perms=[original_permutation[tuple(p[i]%6 for i in range(6))][0] for p in gens]
    unseen=set(range(6));orbits=[]
    while unseen:
        orbit={min(unseen)}
        while True:
            larger=orbit|{p[i] for p in ordinary_perms for i in orbit}
            if larger==orbit:break
            orbit=larger
        orbits.append(sorted(orbit));unseen-=orbit
    projective_A1_bound=max(len(orbits),2)
    completion=19-5+len(radical_fixed)+d
    orbit_bound=q['witt_index']+projective_A1_bound+8+d
    rows.append(dict(index=int(row['index']),rank=d,class_size=int(row['class_size']),
        signed_six_point_generators=[[v+1 for v in p] for p in gens],
        actual_six_A1_orbits=orbits,projective_A1_rank_bound=projective_A1_bound,
        centre_two_torsion_fixed_dimension=len(fixed),centre_fixed_anomaly=q,
        central_anomaly_radical_fixed_dimension=len(radical_fixed),
        central_completion_bound=completion,projective_orbit_bound=orbit_bound,
        inherited_inner_upper=19,full_upper_from_this_image=min(completion,orbit_bound),
        all_lifts_classified=False,mixed_involution_anomalies=None))
assert len(rows)==290 and max(row['rank'] for row in rows)==6
result=dict(status='PASS',group='W(D6) = 2^5 semidirect S6',order=23040,
    elementary_two_rank=6,full_conjugacy_classes=290,
    classes_by_rank=dict(Counter(row['rank'] for row in rows)),
    total_subgroups_by_rank={str(d):sum(r['class_size'] for r in rows if r['rank']==d) for d in range(7)},
    partitions={str(x):v for x,v in partitions.items()},
    six_mystic_stars=[sorted(s) for s in stars],
    module_identification_uses_exceptional_outer_automorphism=True,
    even_six_word_to_shortened_code=code_map,
    rows=rows,c32=dict(toral_rank=17,inner_lower=17,inner_upper=19,full_lower=18,
        full_upper=max(r['full_upper_from_this_image'] for r in rows),
        exact_inner_rank=None,exact_full_rank=None),
    c40=dict(toral_rank=21,inner_lower=22,inner_upper=24,full_lower=23,
        full_upper=max(r['full_upper_from_this_image'] for r in rows)+5,
        exact_inner_rank=None,exact_full_rank=None),
    extension_by_inner_group_known_to_split=False,complete_outer_anomaly_certificate=False,
    proof_dependency='round6_progress.tex; the finite component representation does not settle its VOA lift')
(ROOT/'results/round6_complement_outer.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({k:v for k,v in result.items() if k not in ('rows','partitions','even_six_word_to_shortened_code')},indent=2))
