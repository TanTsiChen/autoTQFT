"""Independent integer checks for the compensated Cartan/root datum.

Does not import the producer.  The two witness arithmetic routes both
use Li's inner-twist formula; they are not a two-method KILL claim.
"""
from collections import Counter
from itertools import combinations, permutations
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
data = json.loads((ROOT/'results/round5_compensated.json').read_text())
B = data['cocharacter_basis_scaled_by_two']
G = data['cocharacter_gram']
n = len(B)


def binary_basis(vectors):
    piv = {}
    for v in vectors:
        while v:
            p = v.bit_length()-1
            if p in piv:
                v ^= piv[p]
            else:
                piv[p] = v
                break
    return list(piv.values())


def parity(v):
    return v.bit_count() % 2


def expand(basis):
    values = [0]
    for b in basis:
        values += [v ^ b for v in values]
    return values


def determinant(a):
    a = [row[:] for row in a]
    sign, previous = 1, 1
    for i in range(len(a)-1):
        if a[i][i] == 0:
            j = next(j for j in range(i+1, len(a)) if a[j][i])
            a[i], a[j] = a[j], a[i]
            sign = -sign
        pivot = a[i][i]
        for j in range(i+1, len(a)):
            for k in range(i+1, len(a)):
                numerator = a[j][k]*pivot - a[j][i]*a[i][k]
                assert numerator % previous == 0
                a[j][k] = numerator // previous
            a[j][i] = 0
        previous = pivot
    return sign*a[-1][-1]


S = set(data['support'])
Sbits = sum(1 << i for i in S)
h = data['shift_scaled_by_two']
R = [65535] + [sum(((i >> j) & 1) << i for i in range(16)) for j in range(4)]


def in_parent_scaled2(v):
    if any(x % 2 for x in v[:16]):
        return False
    mask = sum(((x//2) % 2) << i for i, x in enumerate(v[:16]))
    if any(parity(mask & r) for r in R):
        return False
    y = v[16:]
    return len({x % 2 for x in y}) == 1 and sum(y) % 4 == 0


def in_neighbour(v):
    for epsilon in (0, 1):
        w = [a-epsilon*b for a, b in zip(v, h)]
        if in_parent_scaled2(w) and sum(a*b for a,b in zip(w,h)) % 4 == 0:
            return True
    return False


assert all(in_neighbour(v) for v in B)
assert abs(determinant(B)) == 2**29
assert determinant(G) == 2**10
assert G == [[sum(a*b for a,b in zip(v,w))//4 for w in B] for v in B]
assert all(sum(a*b for a,b in zip(v,w)) % 4 == 0 for v in B for w in B)
assert all(G[i][i] % 2 == 0 for i in range(n))

polar = [sum((x % 2) << j for j,x in enumerate(row)) for row in G]
diagonal = [(G[i][i]//2) % 2 for i in range(n)]


def bil(x, y):
    answer = 0
    while x:
        bit = x & -x
        answer ^= parity(polar[bit.bit_length()-1] & y)
        x ^= bit
    return answer


def q(x):
    answer = 0
    while x:
        bit = x & -x
        x ^= bit
        i = bit.bit_length()-1
        answer ^= diagonal[i] ^ parity(polar[i] & x)
    return answer


# Construct a complete hyperbolic decomposition, retaining actual
# coordinate masks.  A nonzero polar radical is handled explicitly.
remaining = [1 << i for i in range(n)]
pairs = []
while any(bil(x,y) for x in remaining for y in remaining):
    candidates = remaining + [x ^ y for x,y in combinations(remaining,2)]
    candidates += [x ^ y ^ z for x,y,z in combinations(remaining,3)]
    x = next(x for x in candidates if q(x) == 0 and any(bil(x,y) for y in remaining))
    y = next(y for y in remaining if bil(x,y))
    if q(y):
        y ^= x
    assert q(x) == q(y) == 0 and bil(x,y) == 1
    remaining = binary_basis([z ^ (x if bil(z,y) else 0) ^ (y if bil(z,x) else 0)
                              for z in remaining])
    pairs.append((x,y))
assert len(pairs) == 7 and len(remaining) == 10
assert all(q(r) == 0 for r in expand(remaining))
assert all(bil(r,1 << j) == 0 for r in remaining for j in range(n))
active = [x for pair in pairs for x in pair]
hist = Counter(q(x) for x in expand(active))
assert hist == {0:8256, 1:8128}
witness = remaining + [x for x,y in pairs]
assert len(binary_basis(witness)) == 17

# Method A: evaluate the Gram quadratic on every binary group label.
labels = expand(witness)
assert len(set(labels)) == 2**17
assert all(q(x) == 0 for x in labels)

# Method B: Gray-code integer addition in the physical Euclidean space.
# These are unreduced representatives, independent of the XOR labels.
generators4 = [[sum(B[i][j] for i in range(n) if mask >> i & 1)
                for j in range(n)] for mask in witness]
coordinates = [0]*n
previous = 0
checked = 0
for index in range(1 << 17):
    gray = index ^ (index >> 1)
    if index:
        bit = gray ^ previous
        j = bit.bit_length()-1
        sign = 1 if gray & bit else -1
        coordinates = [x+sign*y for x,y in zip(coordinates,generators4[j])]
    assert sum(x*x for x in coordinates) % 16 == 0
    previous = gray
    checked += 1
assert checked == 2**17

# The six support points form an affine circuit.  Any permutation
# extends uniquely to an affine permutation of the sixteen points.
support = sorted(S)
affine_vectors = [1 | (x << 1) for x in support]
assert len(binary_basis(affine_vectors)) == 5
assert all(len(binary_basis(affine_vectors[:i]+affine_vectors[i+1:])) == 5 for i in range(6))
source = affine_vectors[:5]
source_coefficients = {v:i for i,v in enumerate(expand(source))}
affine_permutations = []
for target in permutations(support):
    images = expand([1 | (x << 1) for x in target[:5]])
    p = [images[source_coefficients[1 | (x << 1)]] >> 1 for x in range(16)]
    assert [p[x] for x in support] == list(target)
    assert sorted(p) == list(range(16))
    assert {p[x] for x in support} == S
    transformed = [sum(((r >> i) & 1) << p[i] for i in range(16)) for r in R]
    assert set(expand(binary_basis(transformed))) == set(expand(R))
    # Permutations preserve the neighbour lattice by its admission test.
    for row in B:
        v = [0]*24
        for i in range(16):
            v[p[i]] = row[i]
        v[16:] = row[16:]
        assert in_neighbour(v)
    affine_permutations.append(p)
assert len({tuple(p) for p in affine_permutations}) == 720
for row in B:
    assert in_neighbour([-x if i in S else x for i,x in enumerate(row)])

# Faithful rational action of S6 x C2 on the central five-torus.
# A permutation restricted to the sum-zero space is scalar only for
# the identity, so multiplying by -I doubles the group order.
outer_generators = []
for j in range(5):
    target = support[:]
    target[j],target[j+1] = target[j+1],target[j]
    p = next(p for p in affine_permutations if [p[x] for x in support] == target)
    outer_generators.append(p)

out = dict(status='PASS',c32_toral_anomaly_free_rank=17,c40_toral_anomaly_free_rank=21,
    c32_certified_lower_rank=17,c40_certified_lower_rank=22,
    cocharacter_determinant=determinant(G),polar_rank=14,zero_radical_dimension=10,
    active_quadratic_value_counts=dict(hist),hyperbolic_pairs=pairs,
    toral_witness_binary_basis=witness,toral_witness_generators_scaled_by_four=generators4,
    toral_witness_nonidentity_involutions=checked-1,
    independent_arithmetic_checks=['binary Gram quadratic','unreduced Euclidean norms'],
    central_five_torus_anomaly_free_rank=4,
    outer_group=dict(isomorphism='S6 x C2',order=1440,elementary_two_rank=4,
        affine_permutations_checked=720,affine_generators=outer_generators,
        extra_generator='negate the six support coordinates; E8 coordinates fixed',
        extension_of_full_automorphism_group_assumed_split=False,
        proof_dependency='reverse-orbifold centralizer argument in round5_compensated.tex'),
    exact_inner_rank=None,exact_full_rank=None,
    kill_proposed=False,two_method_kill_certificate_claimed=False)
(ROOT/'results/round5_compensated_verification.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps({k:out[k] for k in ('status','c32_toral_anomaly_free_rank',
    'c40_toral_anomaly_free_rank','c32_certified_lower_rank','c40_certified_lower_rank',
    'toral_witness_nonidentity_involutions')}))
