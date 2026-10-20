"""Two compensated inner conjugacy classes and their rank-nine replacements."""
from collections import Counter, deque
from itertools import product
from fractions import Fraction
import json
from pathlib import Path
from sympy import Matrix
from sympy.matrices.normalforms import hermite_normal_form
from binary_algebra import span, nullspace, rank

ROOT=Path(__file__).resolve().parents[1]
data=json.loads((ROOT/'results/round6_cartan.json').read_text())['examples']
old=json.loads((ROOT/'results/round5_compensated.json').read_text())
R=[65535]+[sum(((x >> j)&1)<<x for x in range(16)) for j in range(4)]
C=span(nullspace(R,16))
perms=[list(x^1 for x in range(16)),
       list(((x<<1)&15)|(x>>3) for x in range(16)),
       list(x^(1 if x&2 else 0) for x in range(16))]
def act(w,p):return sum(((w >> i)&1)<<p[i] for i in range(16))
unseen={w for w in C if w.bit_count()%4==2};orbits=[]
while unseen:
    seed=min(unseen);orbit={seed};queue=deque([seed])
    while queue:
        w=queue.popleft()
        for p in perms:
            v=act(w,p)
            assert v in C
            if v not in orbit:orbit.add(v);queue.append(v)
    assert orbit<=unseen
    unseen-=orbit
    assert len({w.bit_count() for w in orbit})==1
    assert all(rank([r&w for r in R])==5 for w in orbit)
    orbits.append(dict(weight=seed.bit_count(),size=len(orbit),representative=seed,
        all_central_decorations_removed_by_local_conjugation=True,restriction_rank=5))
assert sorted((r['weight'],r['size']) for r in orbits)==[(6,448),(10,448)]

replacement=[]
for weight in (6,10):
    d=data[str(weight)];s=[2*int(i in d['support']) for i in range(16)]+[0]*8
    parent=Matrix([s]+old['parent_basis_scaled_by_two'][16:])
    h=Matrix([d['shift_scaled_by_two']]);g=h+Matrix([d['period_correction_scaled_by_two']])
    parities=[int(x)%2 for x in parent*h.T/2]
    pivot=parities.index(1)
    L0=[list(2*parent.row(i) if i==pivot else parent.row(i)-parities[i]*parent.row(pivot)) for i in range(9)]
    B=hermite_normal_form(Matrix(L0+[list(g)]).T).T
    gram=B*B.T/4
    assert gram.det()==weight
    assert all(x.q==1 for x in gram) and all(gram[i,i]%2==0 for i in range(9))
    inverse=gram.inv();chosen=None
    for bits in product((0,1),repeat=9):
        v=Matrix([bits]);q=(v*inverse*v.T)[0]/2
        if q%1==Fraction(1,2*weight):
            chosen=v;break
    assert chosen is not None
    labels=[]
    for j in range(weight):
        q=((j*chosen)*inverse*(j*chosen).T)[0]/2%1
        assert q==Fraction(j*j,2*weight)%1
        labels.append(str(q))
    assert all(x.q==1 for x in weight*chosen*inverse)
    assert not any(all(x.q==1 for x in j*chosen*inverse) for j in range(1,weight))
    replacement.append(dict(support_weight=weight,charge=9,basis_scaled_by_two=B.tolist(),
        gram=gram.tolist(),determinant=weight,discriminant_generator=list(chosen),
        discriminant_quadratic_values=labels,
        lattice='E7 + A2' if weight==6 else 'A1 + (E7 + <10> + Z(mu + s/2))',
        roots='E7 + A2' if weight==6 else 'E7 + A1',root_rank=9 if weight==6 else 8,
        replacement_rank_one_lattice_norm=weight,
        concrete_charge24_replacement='X = Schellekens No. 5, with the specified diagonal lattice embedding'))

def clean(v):
    if isinstance(v,dict):return {k:clean(w) for k,w in v.items()}
    if isinstance(v,(list,tuple)):return [clean(w) for w in v]
    if hasattr(v,'q'):
        assert v.q==1
        return int(v)
    return v
out=clean(dict(status='PASS',anomalous_inner_support_orbits=orbits,
    anomalous_inner_X_conjugacy_classes=2,
    scope='Exhausts compensated inner involutions of this X paired with the unique anomalous E8 class; not all diagonal Schellekens orbifolds',
    lattice_replacements=replacement,
    target1_unrestricted_complete=False,target2_general_Z3_complete=False,
    target3_compensated_construction_classes_complete=True,target3_full_ranks_complete=False,
    target4_concrete_replacement_identified=True,target4_unrestricted_complete=False))
(ROOT/'results/round6_continuation.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(dict(status='PASS',anomalous_classes=orbits,
    replacements=[r['lattice'] for r in replacement])))
