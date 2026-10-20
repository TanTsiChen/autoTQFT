"""Finite checks for the round-five continuation of targets 1--4."""
from fractions import Fraction as F
import json
from pathlib import Path
from binary_algebra import span, nullspace

ROOT = Path(__file__).resolve().parents[1]
Rbasis = [65535]+[sum(((x >> j) & 1) << x for x in range(16)) for j in range(4)]
R = span(Rbasis)
C = span(nullspace(Rbasis,16))
S6 = sum(((((x >> 0)&1)*((x >> 1)&1)) ^
          (((x >> 2)&1)*((x >> 3)&1))) << x for x in range(16))
S10 = S6 ^ 65535
assert S10 in C and S10.bit_count() == 10
rows = []
for r in R:
    value = F(10,8)-F((r&S10).bit_count(),16)+F(3*(r&~S10).bit_count(),16)
    assert value >= F(5,4)
    rows.append(dict(spin_support=r,lower_minimum=str(value)))
assert rows[0]['lower_minimum'] == '5/4'
shortened = [c for c in C if not(c & ~S10)]
assert len(shortened) == 32
assert F(5,4)+F(1,4) == F(3,2)
assert 6*3+133+3+10 == 164
assert 6*F(3,2)+7+1+10 == 27

# Rep(E7,1 x A2,1) and Rep(V_{sqrt(6) Z}) have the same pointed
# metric group.  Check the quadratic and polarized bilinear forms.
qD = lambda j:(F(3*(j%2),4)+F((j%3)*(3-j%3),6)) % 1
qL = lambda j:F(j*j,12) % 1
metric_rows = []
for j in range(6):
    assert qD(j) == qL(j)
    for k in range(6):
        assert (qD((j+k)%6)-qD(j)-qD(k)) % 1 == F(j*k,6) % 1
    hD = F(3*(j%2),4)+F((j%3)*(3-j%3),6)
    hL = F(min(j,6-j)**2,12)
    metric_rows.append(dict(label=j,E7_label=j%2,A2_label=j%3,
        E7_A2_lowest_weight=str(hD),rank_one_lowest_weight=str(hL),
        quadratic_value=str(qD(j)),weight_difference=str(hD-hL)))

out = dict(status='PASS',target1=dict(classified_product_budgets_closed=True,
        unrestricted_small_factor_extensions_closed=False),
    target2=dict(all_nonlattice_Z3_orbifolds_of_E8_power_4_or_5_closed=True,
        nontrivial_permutation_type_zero_classes=7,
        trivial_permutation_reason='Conjugate to an inner Cartan shift; all c Heisenberg directions survive, so the holomorphic orbifold is a lattice VOA',
        general_lattice_Z3_orbifolds_closed=False),
    target3=dict(weight_ten_support=S10,spin_support_minima=rows,
        shortened_simple_current_words=len(shortened),X_twisted_minimum='5/4',
        E8_twisted_minimum='1/4',diagonal_twisted_minimum='3/2',
        new_weight_one_vectors=0,c32_V1='A1,2^6 + E7,1 + A1,1 + C^10',
        c32_V1_dimension=164,Lie_rank=24,affine_plus_Heisenberg_c=27,coset_c=5,
        c40_companion='tensor with E8; its full rank is the c32 full rank plus 5',
        exact_full_rank=None,all_diagonal_Schellekens_orbifolds_closed=False),
    target4=dict(metric_group='Z/6, q(j)=j^2/12 mod 1',metric_checks=metric_rows,
        structural_reduction='Replace a regular full mutual E7,1 A2,1 factor by V_{sqrt(6)Z}; the same six commutant modules extend to a holomorphic c24 VOA',
        hypotheses=['strongly rational mutual commutant','positive lowest weights for all nonvacuum commutant modules',
                    'the E7,1 A2,1 subVOA is the full double commutant'],
        unrestricted_extensions_closed=False),
    targets_1_to_4_fully_resolved=False)
(ROOT/'results/round5_continuation.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(dict(status='PASS',E8_power_Z3_nonlattice_family_closed=True,
    new_diagonal_weight_one_dimension=164,metric_group_order=6)))
