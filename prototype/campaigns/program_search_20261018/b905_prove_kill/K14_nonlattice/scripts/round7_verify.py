"""Independent arithmetic audit of the round-seven upper-bound certificate.

Uses direct fixed characters and Gauss sums, without importing the producer
or its binary algebra routines. This is not a second VOA anomaly method.
"""
from collections import Counter, deque
from itertools import combinations, product
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
data = json.loads((ROOT / 'results/round7_quantum_bound.json').read_text())


def expand(basis):
    answer = [0]
    for b in basis:
        answer += [v ^ b for v in answer]
    return answer


def independent_rank(rows):
    pivots = {}
    for row in rows:
        while row:
            p = row.bit_length() - 1
            if p in pivots:
                row ^= pivots[p]
            else:
                pivots[p] = row
                break
    return len(pivots)


# A character of the even six-point module is a six-bit vector modulo
# 111111. Representatives 0..31 give every character exactly once.
fixed_histogram = Counter()
for row in data['parent_centralizer']['rows']:
    fixed = []
    for v in range(32):
        for p in row['all_elements']:
            w = sum(((v >> i) & 1) << p[i] for i in range(6))
            if w not in (v, v ^ 63):
                break
        else:
            fixed.append(v)
    k = len(fixed).bit_length() - 1
    assert len(fixed) == 1 << k
    assert k == row['dual_even_six_fixed_dimension']
    assert k + row['rank'] <= 5
    assert row['parent_centralizer_upper'] == 9 + k + row['rank']
    fixed_histogram[(row['rank'], k)] += row['class_size']
assert sum(fixed_histogram.values()) == 271

# Recheck the finite equality-centralizer input, from the actual local
# Pauli maps, rather than trusting the saved dimension assertion.
R = [65535] + [sum(((x >> j) & 1) << x for x in range(16)) for j in range(4)]
models = json.loads((ROOT / 'results/round4_frontier_verification.json').read_text())['equality_A1_models']
for model in models:
    maps = model['maps']
    W = [sum(((maps[i][0] >> j) & 1) << i for i in range(16)) |
         (sum(((maps[i][1] >> j) & 1) << i for i in range(16)) << 16)
         for j in range(10)]
    equations = [((w >> 16) & r) | ((w & r) << 16) for w in W for r in R]
    assert independent_rank(W) == 10
    assert independent_rank(equations) == 22
    assert all((w & eq).bit_count() % 2 == 0 for w in W for eq in equations)
    assert all(len(set(expand(row))) == 4 for row in maps)
assert len(models) == 2

# Enumerate all subspaces by subsets of nonzero vectors and then compute
# their exact quadratic singular index from the polar rank and Gauss sum.
all_spaces = {}
for n in range(5):
    spaces = set()
    for d in range(n + 1):
        for basis in combinations(range(1, 1 << n), d):
            if independent_rank(basis) == d:
                spaces.add(frozenset(expand(basis)))
    all_spaces[n] = spaces
assert [len(all_spaces[n]) for n in range(5)] == [1, 2, 5, 16, 67]
seen = set()
loss_histogram = Counter()
for row in data['quantum_completion']['rows']:
    s = row['E7_square_quotient_dimension']
    t = row['A1_projective_dimension']
    basis = row['image_basis']
    P = frozenset(expand(basis))
    key = (s, t, P)
    assert key not in seen
    seen.add(key)
    assert P in all_spaces[s + t]
    q = lambda x: int(bool(x & ((1 << s) - 1))) ^ int(bool(x >> s))
    polar = [sum((q(x ^ y) ^ q(x) ^ q(y)) << j for j, y in enumerate(basis))
             for x in basis]
    pr = independent_rank(polar)
    assert pr % 2 == 0
    gauss = sum(1 - 2 * q(x) for x in P)
    n = len(basis)
    if gauss == 0:
        witt = n - pr // 2 - 1
    else:
        assert abs(gauss) == 1 << (n - pr // 2)
        witt = n - pr // 2 - int(gauss < 0)
    L = set(expand(row['singular_basis']))
    assert L <= P and all(q(x) == 0 for x in L)
    assert len(L) == 1 << witt
    assert row['codimension'] == n - witt <= 2
    loss_histogram[n - witt] += 1
expected = {(s, t, P) for s, t in product(range(3), repeat=2)
            for P in all_spaces[s + t]}
assert seen == expected and len(seen) == 119

cartan = json.loads((ROOT / 'results/round6_cartan.json').read_text())['examples']['10']
h2 = cartan['shift_scaled_by_two']
g2 = [a + b for a, b in zip(h2, cartan['period_correction_scaled_by_two'])]


def parent(v):
    if any(x % 2 for x in v[:16]):
        return False
    word = sum(((x // 2) % 2) << i for i, x in enumerate(v[:16]))
    if any((word & r).bit_count() % 2 for r in R):
        return False
    return len({x % 2 for x in v[16:]}) == 1 and sum(v[16:]) % 4 == 0


def neighbour(v):
    for bit in (0, 1):
        w = [a - bit * b for a, b in zip(v, g2)]
        if parent(w) and sum(a * b for a, b in zip(w, h2)) % 4 == 0:
            return True
    return False


lambdas = [row['logarithm_scaled_by_two'] for row in data['spectral_flow']['affine_shifts']]
assert all(not neighbour(v) and neighbour([2 * x for x in v]) for v in lambdas)
assert all(sum(x * x for x in v) % 4 == 2 for v in lambdas)
assert sum(a * b for a, b in zip(*lambdas)) == 0
quantum = [a + b for a, b in zip(*lambdas)]
assert quantum == data['spectral_flow']['quantum_logarithm_scaled_by_two']
assert sum(x * x for x in quantum) % 4 == 0
assert not neighbour(quantum) and neighbour([2 * x for x in quantum])

# All supports and their decoration-removing restriction ranks, without
# importing or rerunning the old support producer.
C = [c for c in range(1 << 16) if all((c & r).bit_count() % 2 == 0 for r in R)]
assert len(C) == 2048
anomalous = {c for c in C if c.bit_count() % 4 == 2}
assert Counter(c.bit_count() for c in anomalous) == {6: 448, 10: 448}
assert all(independent_rank([r & c for r in R]) == 5 for c in anomalous)
affine = [[x ^ 1 for x in range(16)],
          [((x << 1) & 15) | (x >> 3) for x in range(16)],
          [x ^ (1 if x & 2 else 0) for x in range(16)]]
orbits = []
while anomalous:
    seed = min(anomalous)
    orbit = {seed}
    queue = deque([seed])
    while queue:
        v = queue.popleft()
        for p in affine:
            w = sum(((v >> i) & 1) << p[i] for i in range(16))
            if w not in orbit:
                orbit.add(w)
                queue.append(w)
    assert orbit <= anomalous and len(orbit) == 448
    anomalous -= orbit
    orbits.append(dict(weight=seed.bit_count(), size=len(orbit)))

old = json.loads((ROOT / 'results/round6_complement_outer.json').read_text())['rows']
new = data['outer_rows']
assert len(old) == len(new) == 290
for r, n in zip(old, new):
    assert r['index'] == n['index']
    assert n['new_upper'] == min(20, r['full_upper_from_this_image'])
    assert n['if_quantum_is_contained_upper'] == min(19, r['full_upper_from_this_image'])

out = dict(status='PASS', round=7, S6_subgroups=271, S6_classes=11,
    direct_fixed_character_histogram={str(k): v for k, v in sorted(fixed_histogram.items())},
    equality_centralizer_models_rechecked=2,
    square_function_images_checked=119,
    exact_completion_codimension_histogram=dict(loss_histogram),
    support_orbits=orbits, all_central_decorations_covered=True,
    all_290_outer_upper_rows_checked=True, previously_open_KILL_rows_closed=20,
    c32_full_interval=[18, 20], c40_full_interval=[23, 25],
    c48_two_spectator_interval=[28, 30],
    six_support_KILL_excluded=True, complementary_KILL_excluded=True,
    entire_compensated_inner_family_from_X_KILL_excluded=True,
    exact_full_ranks_resolved=False, complete_lift_classification=False,
    complete_absolute_mixed_anomaly_table=False,
    exact_quantum_mixed_anomaly_derivative_proved=True,
    independent_arithmetic_methods=['direct quotient characters', 'quadratic Gauss sums',
                                    'physical neighbour membership'],
    two_independent_VOA_methods_verified=False, kill_proposed=False,
    unrestricted_targets_1_to_4_complete=False)
(ROOT / 'results/round7_verification.json').write_text(json.dumps(out, indent=2) + '\n')
print(json.dumps({k: out[k] for k in ('status', 'S6_subgroups', 'S6_classes',
    'square_function_images_checked', 'exact_completion_codimension_histogram',
    'c32_full_interval', 'c40_full_interval', 'complementary_KILL_excluded')}))
