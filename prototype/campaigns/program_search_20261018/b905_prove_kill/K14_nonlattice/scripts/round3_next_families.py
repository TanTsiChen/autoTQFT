"""Exact arithmetic for bounded continuations of targets 1--4."""
from collections import Counter
from fractions import Fraction as F
from itertools import product
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
budgets=[]
for c in (32,40):
    for m in range(c//8+1):
        n=F(2*(c-8*m),3)
        if n.denominator==1 and n>0:
            assert n==16
            budgets.append(dict(c=c,A1_level_two_factors=int(n),E8_level_one_factors=m,
                existence='Schellekens No.5 tensor E8 lattice factors',
                rank_lower_bound=15+5*m,full_rank_exact=None))

# E8 roots in coordinates scaled by two, independently counted.
roots=[]
for i in range(8):
    for j in range(i):
        for a,b in product((-2,2),repeat=2):
            r=[0]*8;r[i]=a;r[j]=b;roots.append(tuple(r))
roots += [s for s in product((-1,1),repeat=8) if sum(s)%4==0]
assert len(set(roots))==240
dot_counts=Counter((r[0]-r[1])//2 for r in roots)
assert dot_counts==Counter({-2:1,-1:56,0:126,1:56,2:1})
rho_permutation=F(8,24)*(3-F(1,3))
rho_shift=F(2,18)
assert rho_permutation+rho_shift==1
assert F(3*248,3+30)+F(133,1+18)+F(9*3,9+2)==32
assert 248+(126+8)+2==384
z3=[]
for c,m in ((32,0),(40,1)):
    z3.append(dict(c=c,construction='E8 three-cycle times root/3 inner shift, with E8 spectators',
        fixed_weight_one_dimension=382+248*m,twisted_weight_one_dimension=2,
        V1='E8,3 + E7,1 + A1,9'+(' + E8,1' if m else ''),
        permutation_twisted_minimum=str(rho_permutation),shift_twisted_minimum=str(rho_shift),
        full_twisted_minimum='1',full_anomaly_free_rank_upper_bound=10+5*m,
        exact_rank=None,proof='Inner anomaly embeds into E8^(2+m); the outer quotient has odd order'))

g=json.loads((ROOT/'results/round2_c2.json').read_text())['z4_generator']
words=[tuple(sum(a*row[j] for a,row in zip(coeff,g))%4 for j in range(8))
       for coeff in product(range(4),repeat=4)]
assert len(set(words))==256
norm4=lambda w:sum((0,3,4,3)[x] for x in w)
assert all(norm4(w)%8==0 for w in words)
assert min(norm4(w) for w in words if any(w))==16
diagonal=[]
for c,m in ((32,0),(40,1)):
    diagonal.append(dict(c=c,
        construction='Diagonal quantum involution on (A3^8 inversion) tensor E8, with E8 spectators',
        equivalent_inversion_roots='A3^8 E8'+('^2 with inversion only on first E8' if m else ''),
        V1='A1,2^16 + D8,1'+(' + E8,1' if m else ''),
        affine_central_charge=str(16*F(3,2)+8+8*m),
        V1_dimension=168+248*m,diagonal_twisted_minimum='3/2',
        full_rank_lower_bound=20+5*m,full_rank_exact=None,
        scope='Existence and attained lower bound; full enhanced automorphism upper bound remains open'))
out=dict(status='PASS',A1_two_E8_budgets=budgets,
    E8_root_inner_product_histogram=dict(sorted(dot_counts.items())),
    order_three_family=z3,A3_eight_glue_generator=g,A3_eight_minimum_glue_norm='4',
    diagonal_family=diagonal,
    smallest_charge_new_unresolved_extension='c=32, A1,2^16 + D8,1 diagonal orbifold; not a minimality claim on Lie algebras',
    all_general_targets_complete=False)
(ROOT/'results/round3_next_families.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(dict(status='PASS',A1_E8_budgets=len(budgets),Z3_excluded_families=len(z3),
                     diagonal_realized_frontiers=len(diagonal))))
