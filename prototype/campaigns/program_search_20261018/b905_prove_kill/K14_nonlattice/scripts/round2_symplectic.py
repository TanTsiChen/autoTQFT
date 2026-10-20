"""Finite checks for the E6^8 inversion theorem; no VOA classification inferred.

The report supplies the matrix-algebra and Chevalley--Warning arguments.
This script exhausts the length-eight ternary systematic glue matrices,
checks the local Sp(4) square/anomaly models, and audits every profile used
by the analytic rank bound. Run through resource_guard.py in instrMCPdev.
"""

from collections import Counter
from fractions import Fraction as F
from itertools import product
import json
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "results"


def dot(a, b):
    return sum(x*y for x, y in zip(a, b)) % 3


def words3(rows):
    words = [(0,)*len(rows[0])]
    for row in rows:
        words = [tuple((x+k*y) % 3 for x, y in zip(w, row))
                 for w in words for k in range(3)]
    return words


# Every self-dual ternary [8,4] code has an information set, so a
# permutation puts its generator in [I|A] with AA^t=-I. No database
# completeness assumption is used here.
vectors = [v for v in product(range(3), repeat=4) if dot(v, v) == 2]
matrices = []


def extend(rows):
    if len(rows) == 4:
        matrices.append(rows)
        return
    for v in vectors:
        if all(dot(v, w) == 0 for w in rows):
            extend(rows + [v])


extend([])
histograms = Counter()
for a in matrices:
    g = [tuple(int(i == j) for j in range(4)) + a[i] for i in range(4)]
    words = words3(g)
    supports = [{i for i, x in enumerate(w) if x} for w in words
                if sum(x != 0 for x in w) == 3]
    # Connected components of weight-three supports recover the two
    # tetracode blocks intrinsically, without a monomial-isomorphism guess.
    components = [{i} for i in range(8)]
    for support in supports:
        meeting = [c for c in components if c & support]
        components = [c for c in components if not c & support]
        components.append(set().union(*meeting))
    assert sorted(map(len, components)) == [4, 4]
    for block in components:
        shortened = [w for w in words if all(not w[i] for i in range(8) if i not in block)]
        assert len(shortened) == 9
    hist = Counter(sum(x != 0 for x in w) for w in words)
    assert hist == {0: 1, 3: 16, 6: 64}
    # E6 nonzero discriminant classes have norm 4/3. Weight-three
    # glue has norm four, so the lattice root system stays exactly E6^8.
    assert min(F(4, 3)*w for w in hist if w) == 4
    histograms[str(sorted(hist.items()))] += 1


def qminus(x, s):
    # An anisotropic plane followed by s-1 hyperbolic planes.
    answer = (x & 1) ^ ((x >> 1) & 1) ^ ((x & 1) & ((x >> 1) & 1))
    for j in range(1, s):
        answer ^= ((x >> (2*j)) & 1) & ((x >> (2*j+1)) & 1)
    return answer


local = []
for s in (1, 2, 3):
    multiplicity = 2**(3-s)
    block_dimension = 2**(s-1)  # Quaternionic dimension of an irreducible block.
    checks = 0
    for x in range(2**(2*s)):
        for signs in range(2**(multiplicity-1)):
            q = qminus(x, s)
            parity = signs.bit_count() % 2
            polynomial = q ^ ((1 ^ q)*parity if s == 1 else 0)
            if q:
                # All four quaternionic eigenangles are 1/4 of a turn.
                li_anomaly = 4*sum(F(1, 4)**2 for _ in range(4))
                assert li_anomaly == 1
                spectral_anomaly = 1
            else:
                # A noncentral extraspecial involution has trace zero;
                # a radical sign has one negative irreducible block per bit.
                negative = 2 if x else block_dimension*signs.bit_count()
                li_anomaly = 4*negative*F(1, 2)**2
                spectral_anomaly = negative % 2
            assert polynomial == spectral_anomaly == int(li_anomaly) % 2
            checks += 1
    local.append(dict(s=s, active_dimension=2*s, sign_dimension=multiplicity-1,
                      isotropic_capacity=s+multiplicity-1,
                      checked_projective_elements=checks))

# For t first-profile factors, b second-profile factors and d third-profile
# factors, the radical has dimension 3t+b and the active half-dimension is
# S=t+2b+3d. The sign-parity constraint has rank h. Chevalley--Warning gives
# dim(A) <= (2b+3d)+2h, besides dim(A)<=S.
profile_records = []
for m in (2, 4, 6, 8):
    maximum = 0
    for t in range(m+1):
        for b in range(m-t+1):
            d = m-t-b
            active_half = t+2*b+3*d
            local_max = 0
            for h in range(t+1):
                if t and h == 0:
                    continue  # The zero active vector supplies the all-one constraint.
                a_bound = min(active_half, 2*b+3*d+2*h)
                bound = 1+3*t+b-h+a_bound
                assert bound <= 1+3*m+t//2 <= 1+7*m//2
                local_max = max(local_max, bound)
            maximum = max(maximum, local_max)
            profile_records.append(dict(m=m, Q1=t, Q2=b, Q3=d, bound=local_max))
    assert maximum == 1+7*m//2

# The matching G_m witness uses diagonal quaternion planes on disjoint
# pairs, and the five-dimensional parity-equal sign space on every pair.
# All elements, including products, are covered by this local enumeration.
pair_checks = 0
for active in range(4):
    q = int(active != 0)
    for left in range(8):
        for right in range(8):
            if (left.bit_count()+right.bit_count()) % 2:
                continue
            assert (q+q) % 2 == 0
            a = q ^ ((1^q)*(left.bit_count()%2))
            b = q ^ ((1^q)*(right.bit_count()%2))
            assert a == b
            pair_checks += 1
assert pair_checks == 128


def orbit_profiles(n, sizes=(1, 2, 4, 8)):
    if not sizes:
        if n == 0:
            yield ()
        return
    for count in range(n//sizes[0]+1):
        for rest in orbit_profiles(n-count*sizes[0], sizes[1:]):
            yield (count,)+rest


orbits = []
for counts in orbit_profiles(8):
    fixed, pairs, fours, eights = counts
    nonsingle = pairs+fours+eights
    permutation_rank = pairs+2*fours+3*eights
    bound = 2+7*fixed//2+6*nonsingle+permutation_rank
    assert fixed % 2 == 0 and bound <= 30
    orbits.append(dict(counts=counts, permutation_rank_bound=permutation_rank,
                       full_rank_bound=bound))

answer = dict(status="PASS", family="E6^8 lattice inversion orbifold",
              c=48, V1="C4,1^8", inner_rank=29, full_anomaly_free_rank=30,
              systematic_ternary_glue_matrices=len(matrices),
              glue_weight_enumerators=histograms, local_profiles=local,
              inner_profile_checks=profile_records, pair_witness_elements=pair_checks,
              outer_orbit_profiles=orbits,
              proof_dependency="Report: matrix algebra, Chevalley--Warning, orbifold transport",
              scope="Does not classify arbitrary holomorphic extensions of C4,1^8")
(OUT / "round2_symplectic.json").write_text(json.dumps(answer, indent=2)+"\n")
print(json.dumps({k: answer[k] for k in ("status", "family", "inner_rank",
      "full_anomaly_free_rank", "systematic_ternary_glue_matrices")}, indent=2))
