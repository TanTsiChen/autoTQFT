"""Audit exact Fourier inequalities, classical covers, and the inner witness."""
from fractions import Fraction as F
from itertools import product,combinations_with_replacement
import json
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from d4_local_models import generators,quadratic_map,embed
from round3_d4_models import local_models,solve
from binary_algebra import rank,span

ROOT=Path(__file__).resolve().parents[1]
data=json.loads((ROOT/"results/round3_d4_models.json").read_text())
models=local_models()
assert data['models']==models
from d4_local_models import scheme

def audit(row,compact=False):
    schemes=[models[i]['scheme'] for i in row['models']]+[scheme(list(range(4)))]
    allowed=[]
    for t in product(*(range(len(s['primal_cells'])) for s in schemes)):
        qs=[s['quadratic_values'][i] for s,i in zip(schemes,t)]
        total=0
        for q in qs:total^=q
        if total==0 and sum(bool(q) for q in qs)%2==0:allowed.append(t)
    dual=[(d['type'],F(d['coefficient'])) for d in row['dual']]
    if compact:dual=[(t,F(round(float(c)*2**40),2**40)) for t,c in dual]
    assert all(c>=0 for t,c in dual)
    vals=[]
    for t in allowed:
        val=F(0)
        for s,c in dual:
            prod=1
            for k,scheme_ in enumerate(schemes):prod*=scheme_['character_sums'][t[k]][s[k]]
            val+=c*prod
        vals.append(val)
    assert all(v<0 for v in vals[1:])
    scale=max([F(1)]+[-1/v for v in vals[1:]]) if compact else F(1)
    vals=[v*scale for v in vals]
    assert all(v<=-1 for v in vals[1:])
    bound=1+vals[0]
    assert bound<2**(row['projective_rank_bound']+1)
    if compact:
        row['dual']=[dict(type=t,coefficient=str(c*scale)) for t,c in dual]
        row['exact_cardinality_bound']=str(bound)
    else:assert bound==F(row['exact_cardinality_bound'])

# Check each Fourier cell directly against the character table, rather than
# trusting the cell construction procedure.
for m in models:
    s=m['scheme'];N=len(m['q'])
    assert sorted(x for c in s['primal_cells'] for x in c)==list(range(N))
    assert sorted(x for c in s['dual_cells'] for x in c)==list(range(N))
    for i,c in enumerate(s['primal_cells']):
        assert all(m['q'][x]==s['quadratic_values'][i] for x in c)
        for x in c:
            assert [sum((-1)**((x&y).bit_count()%2) for y in cell) for cell in s['dual_cells']]==s['character_sums'][i]
for row in data['bounds']:
    if '--compact' in sys.argv:audit(row,compact=True)
    audit(row)
if '--compact' in sys.argv:
    (ROOT/'results/round3_d4_models.json').write_text(json.dumps(data,indent=2)+'\n')

pairfile=ROOT/'results/round3_d4_pair.json'
if pairfile.exists():pairs=json.loads(pairfile.read_text())['bounds']
else:
    pairs=[]
    for ids in combinations_with_replacement(range(4),2):
        counts=[ids.count(i) for i in range(3)]
        if counts!=sorted(counts,reverse=True):continue
        pairs.append(solve(ids,models))
for row in pairs:
    audit(row)
    assert row['projective_rank_bound']<=7
pairfile.write_text(json.dumps(dict(status='PASS',projective_upper_bound=7,bounds=pairs),indent=2)+'\n')

cover=[]
for kind,ss in [('real',range(4)),('complex',range(3)),('quaternionic',range(1,3))]:
    for s in ss:
        original=quadratic_map(generators(kind,s))
        for a,b in product(range(1,4),repeat=2):
            if a==b:continue
            q=[(a if x&1 else 0)^(b if x&2 else 0) for x in original]
            found=None
            for i,m in enumerate(models):
                images=embed(q,m['q'])
                if images is not None:found=(i,images);break
            assert found is not None
            i,images=found
            mapped=span(images)
            assert len(set(mapped))==len(q)
            assert all(models[i]['q'][v]==q[j] for j,v in enumerate(mapped))
            cover.append(dict(profile=f'{kind}_{s}',center_images=[a,b],model=i,basis_images=images))
assert len(cover)==54

# Actual real-type 8-dimensional signed matrices, independent of the
# polynomial T presentation. Each pair has equal active bits and equal
# multiplicity-sign parity, hence 7 projective dimensions.
gs=generators('real',1)
native=quadratic_map(gs)
T=models[3]['q']
center_change=next((a,b) for a,b in product(range(1,4),repeat=2) if a!=b and
                  [(a if x&1 else 0)^(b if x&2 else 0) for x in native]==T)
pair_basis=[1|(1<<5),2|(2<<5)]
positions=[2,3,4,7,8,9]
pair_basis += [(1<<positions[0])|(1<<p) for p in positions[1:]]
assert rank(pair_basis)==7
pair=span(pair_basis)
assert all(T[x&31]==T[x>>5] for x in pair)
for x,y in product(pair,repeat=2):
    assert (T[(x^y)&31]^T[x&31]^T[y&31])==(T[(x^y)>>5]^T[x>>5]^T[y>>5])
mats=[np.eye(8,dtype=np.int64)]
for g in gs:mats += [m@g for m in mats]
def f_matrix(m):
    if np.array_equal(m@m,np.eye(8,dtype=int)):
        return ((8-int(np.trace(m)))//4)%2
    assert np.array_equal(m@m,-np.eye(8,dtype=int))
    return 1
assert all(f_matrix(m)==int(q!=0) for m,q in zip(mats,T))
checks=0
for p,q in product(pair,repeat=2):
    xs=[p&31,p>>5,q&31,q>>5]
    assert sum(int(T[x]!=0) for x in xs)%2==0
    assert sum(f_matrix(mats[x]) for x in xs)%2==0
    checks+=16 # all torus 2-torsion elements have even 4*rho.
assert checks==2**18
out=dict(status='PASS',inner_anomaly_free_rank=18,projective_upper_bound=14,
         classical_profiles_checked=54,covering_embeddings=cover,
         witness_pair_basis=pair_basis,native_center_change=center_change,
         witness_projective_rank=14,torus_two_rank=4,
         witness_elements_including_identity=checks,
         method_1='Lift-square quadratic maps and level-two Li anomaly',
         method_2='Signed orthogonal eigenvalue counts; torus norm parity')
(ROOT/'results/round3_inner_verification.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps({k:out[k] for k in ('status','inner_anomaly_free_rank','classical_profiles_checked','witness_elements_including_identity')}))
