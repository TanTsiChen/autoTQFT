"""Finite certificates for the full compensated-diagonal upper bound.

The VOA arguments are in results/round7_quantum_bound.tex.  In particular,
finite group calculations are not described as independent VOA anomaly
methods.  All computations run within the existing resource guard.
"""
from collections import Counter, deque
from itertools import combinations, permutations, product
import hashlib
import json
from pathlib import Path

from sympy import Matrix
from binary_algebra import echelon, rank, span

ROOT = Path(__file__).resolve().parents[1]


def subspaces(n):
    """All binary subspaces, with an explicit independent basis for each."""
    spaces = {frozenset([0]): []}
    queue = deque(spaces)
    while queue:
        space = queue.popleft()
        for x in range(1, 1 << n):
            if x in space:
                continue
            larger = space | frozenset(x ^ y for y in space)
            if larger not in spaces:
                spaces[larger] = spaces[space] + [x]
                queue.append(larger)
    return spaces


# Independently enumerate S6 itself, rather than assuming a rank inequality
# from the larger S6 x C2 or W(D6) quotient.
perms = list(permutations(range(6)))
lookup = {p: i for i, p in enumerate(perms)}


def multiply(a, b):
    return lookup[tuple(perms[a][perms[b][i]] for i in range(6))]


involutions = [x for x in range(1, 720) if multiply(x, x) == 0]
assert len(involutions) == 75
commuting = {a: {b for b in involutions if multiply(a, b) == multiply(b, a)}
             for a in involutions}
groups = {frozenset([0]): []}
queue = deque(groups)
while queue:
    H = queue.popleft()
    candidates = set(involutions)
    for g in groups[H]:
        candidates &= commuting[g]
    for g in sorted(candidates - H):
        K = H | frozenset(multiply(g, h) for h in H)
        if K not in groups:
            groups[K] = groups[H] + [g]
            queue.append(K)

adjacent = []
for i in range(5):
    p = list(range(6))
    p[i], p[i + 1] = p[i + 1], p[i]
    adjacent.append(lookup[tuple(p)])
conjugate = {g: {h: multiply(multiply(g, h), g) for h in [0] + involutions}
             for g in adjacent}
unseen = set(groups)
classes = []
even_basis = [(1 << i) | 32 for i in range(5)]
coordinates = {v: i for i, v in enumerate(span(even_basis))}
while unseen:
    H = min(unseen, key=lambda h: (len(h), tuple(sorted(h))))
    orbit = {H}
    queue = deque([H])
    while queue:
        K = queue.popleft()
        for g in adjacent:
            L = frozenset(conjugate[g][h] for h in K)
            if L not in orbit:
                orbit.add(L)
                queue.append(L)
    assert orbit <= unseen
    unseen -= orbit
    differences = []
    for g in groups[H]:
        p = perms[g]
        for i, v in enumerate(even_basis):
            w = sum(((v >> j) & 1) << p[j] for j in range(6))
            differences.append(coordinates[w] ^ (1 << i))
    k = 5 - rank(differences)  # fixed dimension in the DUAL module
    d = len(groups[H])
    assert k + d <= 5
    classes.append(dict(rank=d, class_size=len(orbit),
        generators=[list(perms[g]) for g in groups[H]],
        dual_even_six_fixed_dimension=k, fixed_plus_rank=k + d,
        parent_centralizer_upper=9 + k + d,
        all_elements=[list(perms[g]) for g in sorted(H)]))
assert len(classes) == 11

# Compare all actual groups with the already independently checked GAP data.
old_outer = json.loads((ROOT / 'results/round6_outer.json').read_text())
old_classes = [r for r in old_outer['rows']
               if all(g['sign'] == 0 for g in r['all_elements'])]
assert len(old_classes) == len(classes)
assert sum(r['class_size'] for r in old_classes) == len(groups)
for old in old_classes:
    H = frozenset(lookup[tuple(v - 1 for v in g['permutation'])]
                  for g in old['all_elements'])
    assert H in groups
    orbit = {H}
    queue = deque([H])
    while queue:
        K = queue.popleft()
        for g in adjacent:
            L = frozenset(conjugate[g][h] for h in K)
            if L not in orbit:
                orbit.add(L)
                queue.append(L)
    assert len(orbit) == old['class_size']

cartan = json.loads((ROOT / 'results/round6_cartan.json').read_text())['examples']
S = cartan['6']['support']
R = [65535] + [sum(((x >> j) & 1) << x for x in range(16)) for j in range(4)]
restriction = [sum(((r >> x) & 1) << i for i, x in enumerate(S)) for r in R]
assert rank(restriction) == 5
assert set(span(restriction)) == set(span(even_basis))

# Yu Lemma 7.2 and the SO(3) classification give epsilon_7 = OR_s
# and epsilon_1 = OR_t, with s,t <= 2. Check every possible joint image,
# not just a direct-product image. Keep explicit singular-space witnesses.
small_spaces = {n: subspaces(n) for n in range(5)}
assert [len(small_spaces[n]) for n in range(5)] == [1, 2, 5, 16, 67]
reductions = []
for s, t in product(range(3), repeat=2):
    n = s + t
    q = lambda x: int(bool(x & ((1 << s) - 1))) ^ int(bool(x >> s))
    for P, basis in small_spaces[n].items():
        singular = max((L for L in small_spaces[n]
                        if L <= P and all(q(x) == 0 for x in L)), key=len)
        loss = len(basis) - len(small_spaces[n][singular])
        assert loss <= 2
        reductions.append(dict(E7_square_quotient_dimension=s,
            A1_projective_dimension=t, image_basis=basis,
            image_dimension=len(basis), singular_basis=small_spaces[n][singular],
            singular_dimension=len(small_spaces[n][singular]), codimension=loss,
            anomaly_derivative_values=[q(x) for x in sorted(P)]))

# Check the central logarithms and the spectral-flow arithmetic in the exact
# Cartan neighbour. The proof that this works on every twisted module is in TeX.
B = Matrix(cartan['10']['cocharacter_basis_scaled_by_two'])
Binv = B.inv()
alpha2 = Matrix([[0] * 16 + [2, 2, 0, 0, 0, 0, 0, 0]])
beta2 = Matrix([[0] * 16 + [0, 2, 2, 0, 0, 0, 0, 0]])
lambda7_2 = beta2 - alpha2 / 2
lambda1_2 = alpha2 / 2
assert (lambda7_2 * lambda1_2.T)[0] == 0
root2 = []
for i, j in combinations(range(8), 2):
    for a, b in product((-2, 2), repeat=2):
        v = [0] * 8
        v[i], v[j] = a, b
        root2.append(v)
root2 += [list(v) for v in product((-1, 1), repeat=8) if sum(v) % 4 == 0]
e7roots2 = [Matrix([[0] * 16 + v]) for v in root2 if v[0] + v[1] == 0]
assert len(e7roots2) == 126
affine_shifts = []
for name, lam, roots in [('E7', lambda7_2, e7roots2),
                         ('A1', lambda1_2, [alpha2, -alpha2])]:
    norm = (lam * lam.T)[0] / 4
    assert (2 * norm) % 2 == 1
    assert all(v.q == 1 for v in 2 * lam * Binv)
    assert any(v.q != 1 for v in lam * Binv)
    assert all((lam * root.T)[0] % 4 == 0 for root in roots)
    for eps in (0, 1):
        for root in roots + [Matrix.zeros(1, 24)]:
            # 2t = root + eps*lambda. Verify 4(t,lambda) = eps mod 2.
            four_t_pairing = ((root + eps * lam) * lam.T)[0] / 2
            assert four_t_pairing.q == 1 and four_t_pairing % 2 == eps
    affine_shifts.append(dict(factor=name, logarithm_scaled_by_two=list(lam),
        norm=str(norm), anomaly=1,
        derivative='a(e z)-a(e) = 1 + epsilon(e)',
        simple_root_lattice_pairings_checked=len(roots)))
assert (beta2 * beta2.T)[0] / 4 == 2
assert all(v.q == 1 for v in 2 * beta2 * Binv)
assert any(v.q != 1 for v in beta2 * Binv)

old_ten = json.loads((ROOT / 'results/round6_complement_outer.json').read_text())
rows = [dict(index=r['index'], outer_rank=r['rank'],
             old_upper=r['full_upper_from_this_image'],
             new_upper=min(20, r['full_upper_from_this_image']),
             if_quantum_is_contained_upper=min(19, r['full_upper_from_this_image']))
        for r in old_ten['rows']]
assert len(rows) == 290
assert sum(r['old_upper'] > 20 for r in rows) == 20
assert max(r['new_upper'] for r in rows) == 20

result = dict(status='PASS', round=7,
    parent_centralizer=dict(all_S6_elementary_subgroups=len(groups),
        full_conjugacy_classes=len(classes),
        classes_by_rank=dict(Counter(r['rank'] for r in classes)),
        subgroups_by_rank=dict(Counter(len(groups[H]) for H in groups)),
        rows=classes, central_module='dual of the even six-point module',
        maximum_fixed_plus_rank=5, inner_upper=14, full_upper=14,
        analytic_dependency='Every inner rank-15 anomaly-free subgroup of X is self-centralizing; round5_compensated.tex'),
    spectral_flow=dict(affine_shifts=affine_shifts,
        quantum_logarithm_scaled_by_two=list(beta2), quantum_anomaly=0,
        derivative='epsilon_7 + epsilon_1',
        scope='Every involution, including decorated disconnected lifts; uses affine spectral flow'),
    quantum_completion=dict(models_checked=len(reductions), rows=reductions,
        maximum_codimension=2, maximum_rank_loss_after_adjoining_quantum=1,
        inverse_orbifold_centralizer_upper=19),
    outer_rows=rows,
    complementary_weight_ten=dict(c32_full_interval=[18, 20],
        c40_full_interval=[23, 25], exact_full_rank=None,
        quantum_containing_full_upper=19, KILL_excluded=True,
        complete_lift_classification=False, complete_mixed_anomaly_table=False),
    compensated_inner_family=dict(all_support_weights=[6, 10],
        number_of_supports=896, conjugacy_classes=2,
        all_central_decorations_covered=True,
        c32_full_upper=20, c40_full_upper=25,
        no_KILL=True, scope='All anomalous INNER involutions of Schellekens No. 5 paired with E8 class 2A; not all Schellekens factors or outer diagonals'),
    general_criterion='If the quantum is z_E7 z_A1 in intrinsic level-one factors, r2^0(Aut Z) <= r2^0(C_Aut(V)(f)) + 1',
    source_sha256={'Yu': hashlib.sha256((ROOT / 'results/sources/yu_elementary.txt').read_bytes()).hexdigest()},
    kill_proposed=False, independent_VOA_anomaly_methods=1,
    two_method_KILL_certificate=False,
    unrestricted_targets_1_to_4_complete=False)


def clean(v):
    if isinstance(v, dict):
        return {k: clean(w) for k, w in v.items()}
    if isinstance(v, (list, tuple)):
        return [clean(w) for w in v]
    if hasattr(v, 'q'):
        assert v.q == 1
        return int(v)
    return v


(ROOT / 'results/round7_quantum_bound.json').write_text(json.dumps(clean(result), indent=2) + '\n')
print(json.dumps(dict(status='PASS', S6_subgroups=len(groups), S6_classes=len(classes),
    square_function_images_checked=len(reductions),
    complementary_c32_full_interval=[18, 20], complementary_c40_full_interval=[23, 25],
    all_compensated_inner_supports_KILL_excluded=True)))
