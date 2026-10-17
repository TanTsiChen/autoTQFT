"""Exact checks supporting the general binary cyclic-detection argument."""
import itertools,json
from pathlib import Path
from fractions import Fraction
from gf2 import basis
ROOT=Path(__file__).resolve().parents[1]
checks=[]
for r in range(1,9):
    monomials=[sum(1<<i for i in s) for d in (1,2,3) for s in itertools.combinations(range(r),d)]
    columns=[sum(int((x&m)==m)<<x for x in range(1<<r)) for m in monomials]
    rank=len(basis(columns));assert rank==len(monomials)
    checks.append(dict(rank_E=r,cohomology_dimension=len(monomials),cyclic_evaluation_rank=rank))
weights=[Fraction(1,2),Fraction(3,2),Fraction(2)]
assert min(weights)==Fraction(1,2) and all((4*w)%2==0 for w in weights)
out=dict(cyclic_detection_checks=checks,
         proof='The type I, II and III cocycles restrict to the distinct square-free monomials xi, xi*xj, xi*xj*xk. Boolean monomials are linearly independent for every rank.',
         Monster_2A=dict(twisted_lowest_weight='1/2',source='Yamauchi Corollary 5.10 plus Hohn Satz 4.2.8 (4.13)',cyclic_type=0),
         Monster_2B=dict(twisted_lowest_weight='1',source='Huang Theorems 4.3 and 4.9(2)',cyclic_type=0))
(ROOT/'results/anomaly_audit.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out,indent=2))
