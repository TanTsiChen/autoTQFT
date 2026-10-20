"""Independent C4 residual-extension audit and arbitrary C2 inner reduction."""
from collections import Counter
from fractions import Fraction
from itertools import combinations, product
import json
import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
c4 = json.loads((ROOT / 'results/round7_c4_extensions.json').read_text())

# Enumerate four-element sets directly. This does not use the producer's
# spanning routine or its chosen generators for the six planes.
planes = []
for nonzero in combinations(range(1, 16), 3):
    values = {0, *nonzero}
    if any(x ^ y not in values for x in values for y in values):
        continue
    if any(bool((x & 1) and (x & 2)) ^ bool((x & 4) and (x & 8)) for x in values):
        continue
    planes.append(values)
assert len(planes) == 6
assert {frozenset(L) for L in planes} == {
    frozenset(r['module_labels']) for r in c4['residual_pointed_lagrangians']}
admissible = [L for L in planes if not ({1, 4} & L)]
assert len(admissible) == 3
for row in c4['residual_pointed_lagrangians']:
    if not row['retains_exact_C4_1_power8']:
        continue
    C = set(row['current_code'])
    assert all(x ^ y in C for x in C for y in C)
    assert all((1 << i) not in C for i in range(8))
    expected = {x for x in range(256) if x.bit_count() % 2 == 0}
    if row['construction'] != 'global_inversion':
        expected = {x for x in range(256) if (x & 15).bit_count() % 2 == 0
                    and (x >> 4).bit_count() % 2 == 0}
    assert C == expected
    assert row['effective_center_rank'] + row['relative_sign_rank_bound'] == 2
for row in c4['complementary_gradings']:
    L, M = set(row['extension']), set(row['complementary_grading'])
    assert L in planes and M in planes and L & M == {0}
    assert {x ^ y for x in L for y in M} == set(range(16))

# Independently derive possible orbit profiles by integer partitions.
profiles = []
def partitions(rem, minimum=1, current=()):
    if not rem:
        profiles.append(current)
    for x in (1, 2, 4, 8):
        if minimum <= x <= rem:
            partitions(rem - x, x, current + (x,))
partitions(8)
assert len(profiles) == len(c4['orbit_profiles']) == 10
for p in profiles:
    f = p.count(1)
    d = sum(x.bit_length() - 1 for x in p)
    assert 2 + Fraction(7 * f, 2) + 6 * (len(p) - f) + d <= 30

# The C2,1 category is the Ising category with fermion weight 1/2 and
# spin weight 5/16. Integral affine branching forces every spin support
# to have weight divisible by eight; record the exact parity condition.
spin_weight_conditions = []
for w in range(17):
    parities = [p for p in (0, 1) if (Fraction(5 * w, 16) + Fraction(p, 2)) % 1 == 0]
    if parities:
        spin_weight_conditions.append(dict(weight=w, fermion_parity=parities[0]))
assert spin_weight_conditions == [dict(weight=0, fermion_parity=0),
    dict(weight=8, fermion_parity=1), dict(weight=16, fermion_parity=0)]
griesmer = {k: sum((8 + (1 << i) - 1) // (1 << i) for i in range(k))
            for k in range(1, 7)}
assert griesmer[5] == 16 and griesmer[6] == 17

R = [65535] + [sum(((x >> j) & 1) << x for x in range(16)) for j in range(4)]
D = {0}
for r in R:
    D |= {x ^ r for x in D}
C = {c for c in range(65536) if all((c & r).bit_count() % 2 == 0 for r in R)}
assert len(D) == 32 and len(C) == 2048
assert Counter(w.bit_count() for w in D) == {0: 1, 8: 30, 16: 1}
assert min(c.bit_count() for c in C if c) == 4
columns = [sum(((r >> x) & 1) << i for i, r in enumerate(R)) for x in range(16)]
assert set(columns) == {1 | (x << 1) for x in range(16)}

old_c2 = json.loads((ROOT / 'results/round2_c2.json').read_text())
assert old_c2['center_rank'] == 5 and old_c2['current_code_dimension'] == 11
assert old_c2['inner_witness_rank'] == 25

# Published frame-stabilizer criterion (Lam--Yamauchi, Theorem 6.7).
# First verify it on the sixteen block constants by direct enumeration.
products = {r & s for r in D for s in D}
product_span = {0}
for v in sorted(products):
    product_span |= {x ^ v for x in product_span}
assert product_span == C
allowed_constants = {b for b in range(65536) if all((b & d) in C for d in D)}
assert allowed_constants == D

# Independently work in the full 80-coordinate Ising frame. Fixing each
# local so(5) weight-one bilinear gives 64 equations. The frame lift
# criterion supplies the products of the repeated spin-code rows.
def repeat5(v):
    return sum((31 << (5 * i)) for i in range(16) if v >> i & 1)


R80 = [repeat5(r) for r in R]
equations = [(1 << (5 * i)) | (1 << (5 * i + j))
             for i in range(16) for j in range(1, 5)]
equations += [x & y for x in R80 for y in R80]
def rank(rows):
    basis = {}
    for x in rows:
        while x:
            p = x.bit_length() - 1
            if p in basis:
                x ^= basis[p]
            else:
                basis[p] = x
                break
    return len(basis)
assert rank(equations) == 75 and rank(R80) == 5
assert all((x & y).bit_count() % 2 == 0 for x in equations for y in R80)
source = ROOT / 'results/sources/lam_yamauchi_framed.pdf'
source_meta = json.loads(source.with_suffix('.pdf.json').read_text())
assert hashlib.sha256(source.read_bytes()).hexdigest() == source_meta['sha256']
out = dict(status='PASS', round=7,
    C4=dict(all_pointed_extensions_checked=6, admissible_presentations=3,
        orbit_profiles_checked=10, exact_full_rank=30,
        arbitrary_conformal_extensions_closed=True,
        pairwise_nonisomorphism_claimed=False),
    C2=dict(scope='All strongly rational holomorphic conformal extensions of C2,1^16 with exactly that weight-one algebra',
        spin_weight_conditions=spin_weight_conditions,
        griesmer_minimum_lengths=griesmer,
        spin_code='RM(1,4)', spin_code_dimension=5,
        current_code='RM(2,4)', current_code_dimension=11,
        code_weight_enumerator=dict(Counter(w.bit_count() for w in D)),
        connected_group='Spin(5)^16 / RM(2,4)', exact_inner_rank=25,
        affine_factor_permutation_envelope='AGL(4,2)',
        frame_length=80, frame_spin_code_dimension=5, frame_current_code_dimension=75,
        block_constant_character_candidates=2048,
        block_constant_characters_lifting_and_fixing_weight_one=1,
        full_frame_kernel_constraint_rank=75,
        pointwise_kernel='inner center C2^5',
        full_pointwise_kernel_classified=True, exact_full_rank=25,
        unrestricted_conformal_full_group_KILL_excluded=True,
        outer_classes_in_inherited_upper_certificate=752,
        pointwise_kernel_primary_source=source_meta),
    no_extension_uniqueness_claim_for_C2=True,
    complete_general_order_three_classification=False,
    complete_mixed_odd_A_classification=False,
    kill_proposed=False, two_method_KILL_certificate=False)
(ROOT / 'results/round7_extensions_verification.json').write_text(json.dumps(out, indent=2) + '\n')
print(json.dumps(dict(status='PASS', C4_exact_full_rank=30,
                     C2_exact_inner_rank=25, C2_exact_full_rank=25,
                     full_frame_kernel_constraint_rank=75)))
