"""Finite data for arbitrary conformal C4,1^8 holomorphic extensions.

The induction/condensation and full-group arguments are in the associated
TeX proof. This enumerates the residual pointed extensions and bounds.
"""
from collections import Counter
from fractions import Fraction
from itertools import combinations, product
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def span(rows):
    answer = {0}
    for r in rows:
        answer |= {x ^ r for x in answer}
    return answer


# Local bosonic current J=Lambda_4. The monodromy with Lambda_j is (-1)^j.
weights = [Fraction(j * (10 - j), 24) for j in range(5)]
monodromy = [(weights[4] + weights[j] - weights[4 - j]) % 1 for j in range(5)]
assert weights == [Fraction(0), Fraction(3, 8), Fraction(2, 3), Fraction(7, 8), Fraction(1)]
assert monodromy == [Fraction(j % 2, 2) for j in range(5)]

# Unique E6^8 lattice glue: a tetracode on each intrinsic four-set.
tetracode = [(1, 0, 1, 1), (0, 1, 1, 2)]
glue_basis = [r + (0,) * 4 for r in tetracode] + [(0,) * 4 + r for r in tetracode]
glue = {tuple(sum(a * r[i] for a, r in zip(coeff, glue_basis)) % 3 for i in range(8))
        for coeff in product(range(3), repeat=4)}
assert len(glue) == 81
assert Counter(sum(bool(x) for x in w) for w in glue) == {0: 1, 3: 16, 6: 64}
signs = []
for m in range(256):
    if all(tuple((-x if m >> i & 1 else x) % 3 for i, x in enumerate(w)) in glue
           for w in glue_basis):
        signs.append(m)
assert signs == [0, 15, 240, 255]

# Four modules of each V_N^+: A=0, B=1, C=2, D=3.
# q(B)=q(C)=0 and q(D)=1 (twice the conformal weight mod two).
def q(v):
    return ((v & 1) * ((v >> 1) & 1)) ^ (((v >> 2) & 1) * ((v >> 3) & 1))


lagrangians = {frozenset(span([a, b])) for a, b in combinations(range(1, 16), 2)
              if all(q(v) == 0 for v in span([a, b]))}
assert len(lagrangians) == 6
current_minima = [Fraction(0), Fraction(1), Fraction(2), Fraction(3, 2)]
rows = []
names = {frozenset([0, 2, 8, 10]): 'product',
         frozenset([0, 5, 10, 15]): 'global_inversion',
         frozenset([0, 6, 9, 15]): 'crossed_extension'}
for L in sorted(lagrangians, key=lambda x: tuple(sorted(x))):
    # B tensor A and A tensor B add E6 weight-one currents.
    keeps_C4_8 = 1 not in L and 4 not in L
    nonvacuum_min = min(current_minima[v & 3] + current_minima[v >> 2]
                        for v in L if v)
    if keeps_C4_8:
        assert L in names and nonvacuum_min >= 2
    else:
        assert nonvacuum_min == 1
    current_code = []
    for word in range(256):
        left = (word & 15).bit_count() % 2
        right = (word >> 4).bit_count() % 2
        if left | (right << 2) in L:
            current_code.append(word)
    dimC = len(current_code).bit_length() - 1
    assert len(current_code) == 1 << dimC
    rows.append(dict(module_labels=sorted(L), retains_exact_C4_1_power8=keeps_C4_8,
        construction=names.get(L, 'excluded_by_weight_one'),
        minimum_added_weight=str(nonvacuum_min), current_code=current_code,
        current_code_dimension=dimC, effective_center_rank=8 - dimC,
        relative_sign_rank_bound=2 - (8 - dimC),
        exact_full_rank=30 if keeps_C4_8 else None))
assert sum(r['retains_exact_C4_1_power8'] for r in rows) == 3

# A rank-30 action on the product contains its full central two-plane.
# Every new Lagrangian has a complementary Lagrangian, providing a faithful
# elementary grading action after transport inside the rank-30 double.
complements = []
for L in lagrangians:
    M = next(M for M in lagrangians if L & M == {0})
    assert span(list(L) + list(M)) == set(range(16))
    complements.append(dict(extension=sorted(L), complementary_grading=sorted(M)))

# Every orbit size is a power of two. Use d <= sum log2(size), allowing
# all S8 images rather than relying on an exact component quotient.
profiles = []
for f, pairs, fours, eights in product(range(9), range(5), range(3), range(2)):
    if f + 2 * pairs + 4 * fours + 8 * eights != 8:
        continue
    d_upper = pairs + 2 * fours + 3 * eights
    bound = Fraction(2) + Fraction(7 * f, 2) + 6 * (pairs + fours + eights) + d_upper
    assert bound <= 30 and bound.denominator == 1
    profiles.append(dict(fixed=f, size2=pairs, size4=fours, size8=eights,
        permutation_rank_upper=d_upper, full_rank_upper=int(bound)))

out = dict(status='PASS', round=7,
    theorem_scope='Every strongly rational holomorphic CONFORMAL extension of C4,1^8 with weight-one Lie algebra exactly C4,1^8',
    local_conformal_weights=[str(v) for v in weights],
    current_monodromy=[str(v) for v in monodromy],
    E6_lattice_glue_generator=glue_basis, E6_lattice_glue_size=81,
    diagonal_glue_signs=signs,
    residual_pointed_lagrangians=rows, admissible_constructions=3,
    pairwise_nonisomorphism_claimed=False,
    complementary_gradings=complements, orbit_profiles=profiles,
    full_rank_upper=30, full_rank_lower=30, exact_full_rank=30,
    pointwise_kernel_two_part_beyond_inner_center_at_most_relative_sign=True,
    construction_classification_proof='round7_c4_extensions.tex',
    arbitrary_conformal_C4_1_power8_extensions_closed=True,
    C2_result_recorded_separately=True,
    two_independent_VOA_anomaly_methods=False, kill_proposed=False)
(ROOT / 'results/round7_c4_extensions.json').write_text(json.dumps(out, indent=2) + '\n')
print(json.dumps(dict(status='PASS', admissible_constructions=3, exact_full_rank=30,
                     orbit_profiles=len(profiles))))
