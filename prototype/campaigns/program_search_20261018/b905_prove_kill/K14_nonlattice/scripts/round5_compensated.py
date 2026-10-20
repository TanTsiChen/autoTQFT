"""Exact Cartan neighbour for the compensated diagonal orbifold.

Coordinates are Euclidean: the sixteen A1 level-two coroots are 2e_i.
Matrices ending in '2' have all coordinates multiplied by two.
This computes connected-group root data, not a full 2-rank by itself.
"""
from collections import Counter
from fractions import Fraction
from itertools import product, combinations
import json
from pathlib import Path

from sympy import Matrix
from sympy.matrices.normalforms import hermite_normal_form, smith_normal_form
from sympy.polys.domains import ZZ

from binary_algebra import span, nullspace, rank, quadratic_index, pack

ROOT = Path(__file__).resolve().parents[1]
Rbasis = [65535] + [sum(((x >> j) & 1) << x for x in range(16)) for j in range(4)]
R = span(Rbasis)
Cbasis = nullspace(Rbasis, 16)
C = span(Cbasis)
S = sum(((((x >> 0) & 1) * ((x >> 1) & 1)) ^
         (((x >> 2) & 1) * ((x >> 3) & 1))) << x for x in range(16))
inside = [i for i in range(16) if S >> i & 1]
outside = [i for i in range(16) if not (S >> i & 1)]
assert len(inside) == 6 and S in C


def row_hnf(rows):
    return hermite_normal_form(Matrix(rows).T).T


def even_gram(basis2):
    gram = basis2 * basis2.T / 4
    assert all(x.q == 1 for x in gram)
    assert all(gram[i, i] % 2 == 0 for i in range(gram.rows))
    return [[int(x) for x in row] for row in gram.tolist()]


def smith(gram):
    d = smith_normal_form(Matrix(gram), domain=ZZ)
    return [abs(int(d[i, i])) for i in range(d.rows)]


Xrows2 = [[4 * int(i == j) for j in range(16)] for i in range(16)]
Xrows2 += [[2 * ((c >> i) & 1) for i in range(16)] for c in Cbasis]
BX2 = row_hnf(Xrows2)
E82 = [(1, -1, -1, -1, -1, -1, -1, 1), (2, 2, 0, 0, 0, 0, 0, 0),
       (-2, 2, 0, 0, 0, 0, 0, 0)]
for j in range(1, 6):
    v = [0] * 8
    v[j], v[j + 1] = -2, 2
    E82.append(tuple(v))
parent2 = Matrix.diag(BX2, Matrix(E82))
assert Matrix(even_gram(parent2)).det() == 2**10
alpha2 = [2, 2, 0, 0, 0, 0, 0, 0]
h2 = Matrix([[int(S >> i & 1) for i in range(16)] + [x // 2 for x in alpha2]])
assert (h2 * h2.T)[0] == 8
pair2 = parent2 * h2.T / 2
assert all(x.q == 1 for x in pair2)
parities = [int(x) % 2 for x in pair2]
pivot = parities.index(1)
rows0 = []
for i in range(24):
    row = 2 * parent2.row(i) if i == pivot else parent2.row(i) - parities[i] * parent2.row(pivot)
    rows0.append(list(row))
B02 = row_hnf(rows0)
BZ2 = row_hnf(rows0 + [list(h2)])
GZ = even_gram(BZ2)
assert Matrix(GZ).det() == 2**10
assert abs(B02.det() / BZ2.det()) == 2
assert abs(B02.det() / parent2.det()) == 2
assert all(x.q == 1 for x in (2 * h2) * parent2.inv())
assert all(x.q == 1 for x in BZ2 * B02.inv() * 2)
toral = quadratic_index(GZ)

# Recover the period lattice of the connected central five-torus.
# In its six coordinates it is 2 A5 + Z(1,1,1,-1,-1,-1).
Trows = [[2 * int(i == j) - 2 * int(j == 5) for j in range(6)] for i in range(5)]
Trows += [[1, 1, 1, -1, -1, -1]]
# Delete the last coordinate to take HNF, then restore the zero sum.
T5 = row_hnf([v[:5] for v in Trows])
T6 = Matrix([list(T5.row(i)) + [-sum(T5.row(i))] for i in range(5)])
GT = T6 * T6.T
assert GT.det() == 3 * 2**9
torus = quadratic_index([[int(x) for x in row] for row in GT.tolist()])
assert torus['witt_index'] == 4
for row in T6.tolist():
    v = [0] * 24
    for i, value in zip(inside, row):
        v[i] = 2 * value
    assert all(x.q == 1 for x in Matrix([v]) * BZ2.inv())

# The derived-group kernel: intersect the cocharacter lattice with
# the A1^10 root directions and the E7 + A2 root space.  A2 has odd
# centre; the exact 2-kernel on simply connected derived factors is
# the shortened RM(2,4) code on the ten untouched coordinates.
short = [c for c in C if c & S == 0]
assert len(short) == 32
short_hist = Counter(c.bit_count() for c in short)
assert min(c.bit_count() for c in short if c) == 4

roots2 = []
for i in range(8):
    for j in range(i):
        for a, b in product((-2, 2), repeat=2):
            v = [0] * 8
            v[i], v[j] = a, b
            roots2.append(tuple(v))
roots2 += [v for v in product((-1, 1), repeat=8) if sum(v) % 4 == 0]
E7roots2 = [v for v in roots2 if sum(a * b for a, b in zip(v, alpha2)) == 0]
assert len(E7roots2) == 126
newroots2 = []
for a, b in product((-1, 1), repeat=2):
    newroots2.append([a * int(S >> i & 1) for i in range(16)] +
                     [b * x // 2 for x in alpha2])
A2roots2 = newroots2 + [[0] * 16 + alpha2, [0] * 16 + [-x for x in alpha2]]
assert all(sum(x * x for x in v) == 8 for v in A2roots2)
assert rank([r & S for r in Rbasis]) == 5
assert rank([r & ~S for r in Rbasis]) == 5
all_current_roots2 = [[2 * int(j == i) for j in range(24)] for i in outside]
all_current_roots2 += [[0] * 16 + list(v) for v in E7roots2] + A2roots2
central_constraints = []
root_characters = []
for root2 in all_current_roots2:
    ev = BZ2 * Matrix(root2) / 4
    assert all(x.q == 1 for x in ev)
    root_characters.append([int(x) for x in ev])
    central_constraints.append(pack([int(x) % 2 for x in ev]))
root_character_basis = row_hnf(root_characters)
root_smith_matrix = smith_normal_form(root_character_basis, domain=ZZ)
root_smith = [abs(int(root_smith_matrix[i, i])) for i in range(root_character_basis.rows)]
centre_basis = nullspace(central_constraints, 24)
centre_lifts = Matrix([[int(v >> i & 1) for i in range(24)] for v in centre_basis])
centre_gram = centre_lifts * Matrix(GZ) * centre_lifts.T
centre_anomaly = quadratic_index([[int(x) for x in row] for row in centre_gram.tolist()])

# Concrete nontoral commuting subgroups: a diagonal quaternion plane
# on each of a collection of disjoint shortened-code supports.
# The commuting torus is cut out by even cocharacter entries there.
block_models = []
nonzero_short = [c for c in short if c]
collections = [(c,) for c in nonzero_short]
collections += [(a, b) for a, b in combinations(nonzero_short, 2) if not (a & b)]
for blocks in collections:
    mask = 0
    for b in blocks:
        mask |= b
    constraints = []
    for i in outside:
        if mask >> i & 1:
            assert all(BZ2[j, i] % 2 == 0 for j in range(24))
            constraints.append(pack([int(BZ2[j, i] // 2) % 2 for j in range(24)]))
    K = nullspace(constraints, 24)
    lifts = Matrix([[int(v >> i & 1) for i in range(24)] for v in K])
    GK = lifts * Matrix(GZ) * lifts.T
    Gtotal = Matrix.diag(GK, *[Matrix([[2 * ((b.bit_count() // 2) % 2),
                                      (b.bit_count() // 2) % 2],
                                     [(b.bit_count() // 2) % 2,
                                      2 * ((b.bit_count() // 2) % 2)]]) for b in blocks])
    info = quadratic_index([[int(x) for x in row] for row in Gtotal.tolist()])
    block_models.append(dict(blocks=list(blocks),block_weights=[b.bit_count() for b in blocks],
        commuting_torus_dimension=len(K),commuting_torus_basis=K,
        total_gram=Gtotal.tolist(),anomaly=info))
best_block = max(block_models, key=lambda row: row['anomaly']['witt_index'])

# A transported outer construction: match a quaternion plane on S
# with a pure-2A toral plane in E8.  This is a valid lower-bound
# experiment, separately from the exact toral calculation.
beta2 = [0, -2, 2, 0, 0, 0, 0, 0]
assert sum(a*b for a,b in zip(alpha2,beta2)) == -4
parentG = Matrix(even_gram(parent2))
parent_constraints = [pack([int(parent2[j, i] // 2) % 2 for j in range(24)]) for i in inside]
parentK = nullspace(parent_constraints, 24)
KL = Matrix([[int(v >> i & 1) for i in range(24)] for v in parentK])
KG = KL * parentG * KL.T
K2 = KL * parent2
mixed = []
for root2 in (alpha2, beta2):
    values = K2 * Matrix([0] * 16 + root2) / 4
    assert all(x.q == 1 for x in values)
    mixed.append(values)
outerGram = Matrix.zeros(len(parentK)+2)
outerGram[:len(parentK), :len(parentK)] = KG
for i in range(len(parentK)):
    for j in range(2):
        outerGram[i, len(parentK)+j] = mixed[j][i]
        outerGram[len(parentK)+j, i] = mixed[j][i]
outer_q = quadratic_index([[int(x) for x in row] for row in outerGram.tolist()])

# Explicit Gram data are sufficient to reconstruct the connected
# compact group and its invariant form; ranks below are toral only.
out = dict(status='PASS',construction='compensated weight-six diagonal orbifold',
    support=inside,untouched_coordinates=outside,charge=32,
    cocharacter_basis_scaled_by_two=BZ2.tolist(),cocharacter_gram=GZ,
    parent_basis_scaled_by_two=parent2.tolist(),shift_scaled_by_two=list(h2),
    discriminant_smith=smith(GZ),cocharacter_determinant=2**10,
    toral_anomaly=toral,
    central_torus=dict(rank=5,basis_on_six_support_coordinates=T6.tolist(),
        gram=GT.tolist(),determinant=int(GT.det()),anomaly=torus),
    derived_2_kernel=dict(shortened_code_words=short,dimension=5,
        weight_histogram=dict(short_hist),
        statement='SU(2)^10 / shortened_RM(2,4) times E7_sc times SU(3); odd kernel absent'),
    E7_root_count=len(E7roots2),A2_roots_scaled_by_two=A2roots2,
    centre_two_torsion=dict(dimension=len(centre_basis),basis=centre_basis,
        gram=centre_gram.tolist(),anomaly=centre_anomaly,
        root_character_smith=root_smith),
    diagonal_quaternion_models=block_models,
    diagonal_quaternion_lower_rank=best_block['anomaly']['witt_index'],
    transported_outer_plane=dict(parent_torus_dimension=len(parentK),anomaly=outer_q,
        scope='A finite subgroup construction; not an outer upper bound'),
    exact_inner_rank=None,exact_full_rank=None,
    scope='Exact Cartan neighbour, root datum, central five-torus and toral anomaly; not a nontoral or outer maximum')

# Sympy integers must be converted before JSON serialization.
def clean(value):
    if isinstance(value, dict):
        return {k: clean(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [clean(v) for v in value]
    if hasattr(value, 'q'):
        assert value.q == 1
        return int(value)
    return value

out = clean(out)
(ROOT / 'results/round5_compensated.json').write_text(json.dumps(out, indent=2) + '\n')
print(json.dumps(dict(status='PASS',toral_anomaly=toral,central_torus=torus,
    smith=out['discriminant_smith'],shortened_code=short_hist,
    quaternion_ranks=dict(Counter(row['anomaly']['witt_index'] for row in block_models)),
    best_blocks=best_block['block_weights'],centre=centre_anomaly,
    root_character_smith=root_smith,outer_plane=outer_q)))
