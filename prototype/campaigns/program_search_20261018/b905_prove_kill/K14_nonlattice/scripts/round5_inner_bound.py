"""Finite checks supporting the compensated inner upper bound 19.

The rank-preserving orbifold and equality-code arguments are proved
in the accompanying TeX; this script verifies their finite inputs.
"""
import json
from pathlib import Path
from sympy import Matrix
from binary_algebra import rank, nullspace, span

ROOT = Path(__file__).resolve().parents[1]
R = [65535]+[sum(((x >> j) & 1) << x for x in range(16)) for j in range(4)]
previous = json.loads((ROOT/'results/round4_frontier_verification.json').read_text())
centralizers = []
for model in previous['equality_A1_models']:
    maps = model['maps']
    W = [sum(((maps[i][0] >> j) & 1) << i for i in range(16)) |
         (sum(((maps[i][1] >> j) & 1) << i for i in range(16)) << 16) for j in range(10)]
    equations = [((w >> 16) & r) | ((w & r) << 16) for w in W for r in R]
    centralizer = nullspace(equations,32)
    assert rank(W) == len(centralizer) == rank(W+centralizer) == 10
    assert all(len(span(row)) == 4 for row in maps)
    centralizers.append(dict(shape=model['kind'],projective_basis=W,
        projective_centralizer_dimension=len(centralizer),full_inner_centralizer_rank=15))

data = json.loads((ROOT/'results/round5_compensated.json').read_text())
B = Matrix(data['cocharacter_basis_scaled_by_two'])
alpha = Matrix([[0]*16+[2,2,0,0,0,0,0,0]])  # scaled by two
beta = Matrix([[0]*16+[0,2,2,0,0,0,0,0]])
mu = beta-alpha/2
assert (alpha*beta.T)[0] == 4
assert (mu*mu.T)[0] == 6
assert (mu*alpha.T)[0] == 0
assert any(x.q != 1 for x in beta*B.inv())
assert all(x.q == 1 for x in 2*beta*B.inv())
assert (beta*beta.T)[0] == 8
out = dict(status='PASS',rank15_X_inner_subgroups_self_centralizing=True,
    equality_shapes=centralizers,
    quantum_involution=dict(logarithm_scaled_by_two=list(beta),
        E7_central_logarithm_scaled_by_two=list(mu),
        A2_logarithm_scaled_by_two=list(alpha/2),cyclic_type=0,
        derivative='E7 lift-square bit + the A2 root character; linear on inner elementary groups'),
    c32=dict(inner_lower=17,inner_upper=19,full_lower=17,full_upper=23,
        exact_inner_rank=None,exact_full_rank=None),
    c40=dict(inner_lower=22,inner_upper=24,full_lower=22,full_upper=28,
        exact_inner_rank=None,exact_full_rank=None),
    no_inner_KILL=True,
    remaining_KILL_route='A subgroup with nontrivial image in S6 x C2, including all mixed outer anomalies',
    proof_dependency='round5_compensated.tex; the numerical upper bounds are not an enumeration claim')
def convert(x):
    if isinstance(x,dict): return {k:convert(v) for k,v in x.items()}
    if isinstance(x,list): return [convert(v) for v in x]
    if hasattr(x,'q'):
        assert x.q == 1
        return int(x)
    return x
out = convert(out)
(ROOT/'results/round5_inner_bound.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(dict(status='PASS',equality_shapes=len(centralizers),c32=out['c32'],c40=out['c40'])))
