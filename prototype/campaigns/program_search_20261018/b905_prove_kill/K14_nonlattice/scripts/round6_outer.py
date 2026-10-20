"""Enumerate all elementary subgroups of S6 x C2 without GAP.

Cross-check full conjugacy orbits against the separate GAP computation.
Central two-torsion invariants are intrinsic. Cartan fixed spaces are
only for the displayed root-datum representative, not all inner twists.
"""
import ast
from collections import Counter, deque
import csv
from itertools import permutations
import json
from pathlib import Path
from sympy import Matrix
from binary_algebra import span, nullspace, pack, rank, quadratic_index

ROOT=Path(__file__).resolve().parents[1]
perms=list(permutations(range(6)))
lookup={p:i for i,p in enumerate(perms)}
identity=0
assert perms[0]==tuple(range(6))


def compose(a,b):
    return lookup[tuple(perms[a//2][perms[b//2][i]] for i in range(6))]*2+((a^b)&1)


def inverse(a):
    p=perms[a//2]
    return lookup[tuple(p.index(i) for i in range(6))]*2+(a&1)


involutions=[g for g in range(1,1440) if compose(g,g)==0]
commuting={g:{h for h in involutions if compose(g,h)==compose(h,g)} for g in involutions}
all_groups={frozenset([0]):[]}
todo=deque(all_groups)
while todo:
    H=todo.popleft()
    gens=all_groups[H]
    candidates=set(involutions)
    for g in gens: candidates &= commuting[g]
    for g in sorted(candidates-H):
        K=H|frozenset(compose(g,h) for h in H)
        if K not in all_groups:
            all_groups[K]=gens+[g]
            todo.append(K)

adjacent=[]
for i in range(5):
    p=list(range(6));p[i],p[i+1]=p[i+1],p[i]
    adjacent.append(lookup[tuple(p)]*2)
conjugations={g:{h:compose(compose(g,h),inverse(g)) for h in [0]+involutions} for g in adjacent}
unseen=set(all_groups)
classes=[]
while unseen:
    rep=min(unseen,key=lambda h:(len(h),tuple(sorted(h))))
    orbit={rep};queue=deque([rep])
    while queue:
        H=queue.popleft()
        for g in adjacent:
            K=frozenset(conjugations[g][h] for h in H)
            if K not in orbit:
                orbit.add(K);queue.append(K)
    assert orbit <= unseen
    unseen-=orbit
    classes.append((rep,orbit))
assert len(classes)==40
class_of={H:i for i,(_,orbit) in enumerate(classes) for H in orbit}
gap_seen=set()
for row in csv.DictReader((ROOT/'results/round6_outer_gap.tsv').open(),delimiter='\t'):
    gens=[lookup[tuple(x-1 for x in p[:6])]*2+int(p[6]==8)
          for p in ast.literal_eval(row['generators'])]
    H={0}
    for g in gens: H|={compose(g,h) for h in list(H)}
    H=frozenset(H);i=class_of[H]
    assert i not in gap_seen
    gap_seen.add(i)
    assert len(classes[i][1])==int(row['class_size'])
    assert len(H)==1 << int(row['rank'])
assert len(gap_seen)==40

data=json.loads((ROOT/'results/round6_cartan.json').read_text())['examples']['6']
B=Matrix(data['cocharacter_basis_scaled_by_two']);Binv=B.inv()
G=Matrix(data['cocharacter_gram'])
support=data['support'];outside=[x for x in range(16) if x not in support]
centre=data['centre_two_torsion_basis'];cdim=len(centre)
centre_coordinates={v:i for i,v in enumerate(span(centre))}
source=[1|(x<<1) for x in support[:5]]
source_map={v:i for i,v in enumerate(span(source))}


def extend(p):
    image=span([1|(support[p[i]]<<1) for i in range(5)])
    result=[image[source_map[1|(x<<1)]]>>1 for x in range(16)]
    assert [result[x] for x in support]==[support[p[i]] for i in range(6)]
    return result


affine=[extend(p) for p in perms]
action_cache={}


def action(g):
    if g in action_cache: return action_cache[g]
    p=affine[g//2];negative=g&1
    rows=[]
    for v in B.tolist():
        w=v[:]
        for i in range(16): w[p[i]]=v[i]*(-1 if negative and i in support else 1)
        rows.append(w)
    M=Matrix(rows)*Binv
    assert all(x.q==1 for x in M)
    assert M*G*M.T==G
    binary=[pack([int(x)%2 for x in row]) for row in M.tolist()]
    action_cache[g]=(M,binary)
    return M,binary


def binary_apply(v,m):
    answer=0
    for i,row in enumerate(m):
        if v >> i & 1: answer ^= row
    return answer


def restricted(gram,basis,n):
    K=Matrix([[int(v >> i & 1) for i in range(n)] for v in basis])
    if not basis: return quadratic_index([])
    return quadratic_index([[int(x) for x in row] for row in (K*gram*K.T).tolist()])


def orbits(gens,domain):
    unseen=set(domain);answer=[]
    while unseen:
        x=min(unseen);o={x};queue=deque([x])
        while queue:
            v=queue.popleft()
            for g in gens:
                w=affine[g//2][v]
                if w not in o:o.add(w);queue.append(w)
        unseen-=o;answer.append(sorted(o))
    return answer


rows=[]
centre_lift=Matrix([[int(v >> i & 1) for i in range(24)] for v in centre])
centre_gram=centre_lift*G*centre_lift.T
# The five-dimensional singular center is in the radical of the
# entire Cartan anomaly. It can be adjoined to any inner singular
# subgroup, even one that is not simultaneously toral.
centre_rad_equations=[pack([int((centre_lift*G)[i,j])%2 for i in range(cdim)]) for j in range(24)]
central_radical=nullspace(centre_rad_equations,cdim)
assert len(central_radical)==5
assert restricted(centre_gram,central_radical,cdim)['witt_index']==5
for i,(H,orbit) in enumerate(classes):
    gens=all_groups[H]
    centre_equations=[];torus_equations=[]
    for g in gens:
        _,M=action(g)
        changes=[centre_coordinates[binary_apply(v,M)]^(1 << j) for j,v in enumerate(centre)]
        centre_equations += [pack([(v >> j)&1 for v in changes]) for j in range(cdim)]
        changes=[v^(1 << j) for j,v in enumerate(M)]
        torus_equations += [pack([(v >> j)&1 for v in changes]) for j in range(24)]
    centre_fixed=nullspace(centre_equations,cdim)
    radical_fixed=nullspace(centre_equations+centre_rad_equations,cdim)
    torus_fixed=nullspace(torus_equations,24)
    # Invariants of the standard five-dimensional rational representation
    # twisted by the central sign. The character average is exact.
    trace_sum=sum(((-1 if g&1 else 1)*(sum(perms[g//2][j]==j for j in range(6))-1)) for g in H)
    assert trace_sum%len(H)==0
    outside_orbits=orbits(gens,outside)
    inner_upper=19
    rows.append(dict(index=i+1,rank=len(gens),class_size=len(orbit),
        generators=[dict(permutation=[j+1 for j in perms[g//2]],sign=g&1) for g in gens],
        all_elements=[dict(permutation=[j+1 for j in perms[g//2]],sign=g&1) for g in sorted(H)],
        six_point_orbits=orbits(gens,support),ten_point_orbits=outside_orbits,
        central_five_torus_rational_fixed_dimension=trace_sum//len(H),
        centre_two_torsion_fixed_dimension=len(centre_fixed),centre_fixed_basis=centre_fixed,
        centre_fixed_anomaly=restricted(centre_gram,centre_fixed,cdim),
        central_anomaly_radical_fixed_dimension=len(radical_fixed),
        displayed_Cartan_fixed_dimension=len(torus_fixed),displayed_Cartan_fixed_basis=torus_fixed,
        displayed_Cartan_fixed_anomaly=restricted(G,torus_fixed,24),
        inherited_full_rank_upper=inner_upper+len(gens),
        full_rank_upper_by_central_completion=inner_upper-5+len(radical_fixed)+len(gens),
        all_lifts_classified=False,mixed_involution_anomalies=None,exact_full_rank=None))

out=dict(status='PASS',group='S6 x C2',group_order=1440,
    all_elementary_subgroups=len(all_groups),full_conjugacy_classes=len(classes),
    classes_by_rank=dict(Counter(row['rank'] for row in rows)),
    subgroups_by_rank=dict(Counter(len(all_groups[H]) for H in all_groups)),
    independent_enumerations=['direct closure of all 151 involutions and conjugation by adjacent transpositions',
                             'GAP Sylow subgroup conjugacy classes fused in the full group'],
    rows=rows,
    central_anomaly_radical_dimension=5,
    full_rank_upper=max(row['full_rank_upper_by_central_completion'] for row in rows),
    c32_full_interval=[18,20],c40_full_interval=[23,25],
    no_KILL_in_this_compensated_pair=True,
    scope='Exact quotient-subgroup and intrinsic central fixed-space certificate; displayed Cartan actions do not classify all lifts',
    complete_lift_certificate=False,complete_outer_anomaly_certificate=False,exact_full_rank=None)
assert out['full_rank_upper']==20
(ROOT/'results/round6_outer.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps({k:v for k,v in out.items() if k not in ('rows','independent_enumerations')},indent=2))
