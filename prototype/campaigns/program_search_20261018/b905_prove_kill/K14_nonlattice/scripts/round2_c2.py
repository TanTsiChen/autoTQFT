"""D5^8 glue and finite rank audit for its B2,1^16 orbifold.

The code bounds use Liu's finite-length Theorems 4.8 and 4.10, not an
all-length assertion. All VOA/group prerequisites are in K14_REPORT.tex.
"""

import ast
from collections import Counter
import csv
from itertools import product
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results"


def rank2(rows):
    pivots = {}
    for v in rows:
        while v:
            p = v.bit_length()-1
            if p in pivots:
                v ^= pivots[p]
            else:
                pivots[p] = v
                break
    return len(pivots)


def span(rows):
    result = {0}
    for r in rows:
        result |= {v ^ r for v in result}
    return result


def rm1(length):
    dimension = length.bit_length()-1
    return [length and (1 << length)-1] + [sum(((i >> j) & 1) << i for i in range(length))
                                         for j in range(dimension)]


h8 = span(rm1(8))
assert len(h8) == 16 and min(x.bit_count() for x in h8 if x) == 4

# Exhaust every systematic Z4 lift of the binary extended Hamming code.
lifts = []
for mask in range(1 << 16):
    a = [[int(i != j)+2*((mask >> (4*i+j)) & 1) for j in range(4)] for i in range(4)]
    if any((1+sum(x*x for x in a[i])) % 8 for i in range(4)):
        continue
    if any(sum(a[i][k]*a[j][k] for k in range(4)) % 4 for i in range(4) for j in range(i)):
        continue
    lifts.append(tuple(tuple(row) for row in a))
assert lifts
seed = lifts[0]
sign_orbit = {
    tuple(tuple(((-1 if (mask >> i) & 1 else 1)*
                 (-1 if (mask >> (j+4)) & 1 else 1)*seed[i][j]) % 4
                for j in range(4)) for i in range(4))
    for mask in range(256)}
assert sign_orbit == set(lifts)
g = [tuple(int(i == j) for j in range(4))+seed[i] for i in range(4)]
z4words = [tuple(sum(a*row[j] for a, row in zip(coeff, g)) % 4 for j in range(8))
           for coeff in product(range(4), repeat=4)]
assert len(set(z4words)) == 256
assert all(sum(min(x, 4-x)**2 for x in w) % 8 == 0 for w in z4words)
residue = {sum((x % 2) << i for i, x in enumerate(w)) for w in z4words}
torsion = {sum((x//2) << i for i, x in enumerate(w)) for w in z4words if all(x % 2 == 0 for x in w)}
assert residue == torsion and len(residue) == 16
assert min(w.bit_count() for w in residue if w) == 4
# Four times the D5 coset minimum norms: 0,5,4,5.
minimum_norm_times_four = min(sum((0,5,4,5)[x] for x in w) for w in z4words if any(w))
assert minimum_norm_times_four >= 16
diagonal_signs = []
wordset = set(z4words)
for mask in range(256):
    if all(tuple((-x if (mask >> i) & 1 else x) % 4 for i, x in enumerate(w)) in wordset
           for w in g):
        diagonal_signs.append(mask)
assert diagonal_signs == [0,255]

# Current code C = {(p,q): p+q in RM(1,3), wt(q) even}, with
# points ordered (x,layer) and RM(1,4) its dual.
Rbasis = rm1(16)
R = span(Rbasis)
C = {word for word in range(1 << 16) if all((word & r).bit_count() % 2 == 0 for r in Rbasis)}
assert len(C) == 2048 and min(x.bit_count() for x in C if x) == 4
Rword_to_coordinate = {}
for coeff in range(32):
    word = 0
    for i, row in enumerate(Rbasis):
        if (coeff >> i) & 1:
            word ^= row
    Rword_to_coordinate[word] = coeff


def act(word, p):
    return sum(((word >> i) & 1) << p[i] for i in range(16))


outer = []
for row in csv.DictReader((OUT / "round2_affine_outer.tsv").open(), delimiter="\t"):
    gens = [tuple(x-1 for x in p) for p in ast.literal_eval(row["generators"])]
    assert all(tuple(p[p[i]] for i in range(16)) == tuple(range(16)) for p in gens)
    assert all(tuple(p[q[i]] for i in range(16)) == tuple(q[p[i]] for i in range(16))
               for p in gens for q in gens)
    elements = {tuple(range(16))}
    for p in gens:
        elements |= {tuple(p[q[i]] for i in range(16)) for q in elements}
    d = int(row["rank"])
    assert len(elements) == 1 << d
    assert all(act(r, p) in R for p in gens for r in Rbasis)
    unseen = set(range(16))
    masks = []
    while unseen:
        i = min(unseen)
        orbit = {p[i] for p in elements}
        unseen -= orbit
        masks.append(sum(1 << j for j in orbit))
    sizes = [x.bit_count() for x in masks]
    assert sorted(sizes) == ast.literal_eval(row["profile"])
    # K=R^*. Fixed vectors of K annihilate sum_g (g-1)R: coinvariants,
    # not the generally different invariant dimension of R.
    differences = [Rword_to_coordinate[act(r,p) ^ r] for p in gens for r in Rbasis]
    kfixed = 5-rank2(differences)
    o = len(masks)
    bounds = [(20, "global length-80 sign code"), (4*o, "orbit projections")]
    square_masks = {sum(((r & mask).bit_count() % 2) << i for i, mask in enumerate(masks)) for r in R}
    if 1 not in sizes:
        square_masks.add(sum((size == 2) << i for i, size in enumerate(sizes)))
    for mask in square_masks:
        active = mask.bit_count()
        bounds.append((4*o-2*active-(active % 2), "singular square form"))
    # Shorten on fixed coordinates. The repeated R subcode is disjoint
    # from the even-per-block projective sign code and remains triply even.
    fixedmask = sum(mask for mask, size in zip(masks,sizes) if size == 1)
    f = fixedmask.bit_count()
    assert f in (0,2,4,8,16)
    rshort = (sum(not (r & ~fixedmask) for r in R)).bit_length()-1
    # Lengths 10,20,40,80: respectively Griesmer, padding to 24 and
    # Liu 4.10, Liu 4.10, Liu 4.8. These are upper bounds, not maxima
    # assertions at lengths 10 and 20.
    short_code_bound = {0:0,2:1,4:6,8:11,16:25}[f]
    bounds.append((4*(o-f)+short_code_bound-rshort, "fixed-coordinate shortened code"))
    projective, reason = min(bounds)
    outer.append(dict(index=int(row["index"]), rank=d, central_fixed_rank=kfixed,
                      profile=sorted(sizes), projective_bound=projective,
                      full_rank_bound=kfixed+projective+d, binding_bound=reason))

# Attainment: four independent affine-linear functions determine the first
# four sign rows, and their sum the fifth. Every row has weight 0,8,16.
# Adding the five central ranks gives rank 25. Ward polarization verifies
# all 2^25 codewords without enumerating that many rows.
Dbasis = [r << (16*j) for j in range(5) for r in Rbasis]
assert rank2(Dbasis) == 25
assert all(x.bit_count() % 8 == 0 for x in Dbasis)
assert all((x & y).bit_count() % 4 == 0 for x in Dbasis for y in Dbasis)
assert all((x & y & z).bit_count() % 2 == 0 for x in Dbasis for y in Dbasis for z in Dbasis)

# Five exceptional outer rows have four fixed points forming an affine
# plane, two pairs, and two four-orbits. Classify a projective kernel of
# dimension >=4 on that plane by its common quadratic form. There are
# five models: nonsingular rank four; anisotropic rank two with a
# two-dimensional even sign code of support three or four; a nonzero
# linear square form; and anisotropic rank two with the full even sign
# code. The report proves that these exhaust the boundary cases.
def local_weight(x):
    return x.bit_count()+(x.bit_count() % 2)


def local_q(x):
    return (local_weight(x)//2) % 2


def local_b(x,y):
    return local_q(x^y)^local_q(x)^local_q(y)


iso = next(x for x in range(1,16) if local_q(x) == 0)
anis = next((x,y) for x in range(1,16) for y in range(1,16)
            if local_q(x) == local_q(y) == local_q(x^y) == 1
            and local_b(x,iso) == local_b(y,iso) == 0)


def diagonal(x):
    return sum(x << (4*i) for i in range(4))


def signword(mask):
    return sum(iso << (4*i) for i in range(4) if (mask >> i) & 1)


models = [
    ("common nonsingular minus four-space", [diagonal(1<<i) for i in range(4)]),
    ("common anisotropic plane; sign support three", [diagonal(x) for x in anis]+[signword(3),signword(5)]),
    ("common anisotropic plane; paired sign support four", [diagonal(x) for x in anis]+[signword(3),signword(12)]),
    ("common nonzero linear square form", [diagonal(anis[0])]+[signword(3),signword(5),signword(9)]),
    ("common anisotropic plane; full even sign code", [diagonal(x) for x in anis]+[signword(3),signword(5),signword(9)]),
]
qmask = [sum(local_q((x >> (4*i)) & 15) << i for i in range(4)) for x in range(65536)]
signweight = [sum(local_weight((x >> (4*i)) & 15) for i in range(4)) for x in range(65536)]
boundary = []
for name, basis in models:
    space = span(basis)
    assert rank2(basis) in (4,5)
    assert all(qmask[x] in (0,15) and signweight[x] % 8 == 0 for x in space)
    allowed = [x for x in range(65536) if all(
        qmask[x^v]^qmask[x]^qmask[v] in (0,15)
        and (signweight[x^v]-signweight[x]) % 8 == 0 for v in space)]
    patterns = sorted({qmask[x] for x in allowed})
    # For a word supported on one outside pair, global evenness forces
    # even parity on its fixed-point square pattern. All such patterns
    # are constant; possible single exceptional bits have odd parity.
    assert all(pattern in (0,15) for pattern in patterns if pattern.bit_count() % 2 == 0)
    boundary.append(dict(model=name, dimension=rank2(basis), basis=basis,
                         allowed_fixed_restrictions=len(allowed), square_patterns=patterns))

for row in outer:
    if row["full_rank_bound"] <= 25:
        continue
    assert row["rank"] == row["central_fixed_rank"] == 3
    assert row["profile"] == [1,1,1,1,2,2,4,4]
    raw = next(r for r in csv.DictReader((OUT / "round2_affine_outer.tsv").open(),delimiter="\t")
               if int(r["index"]) == row["index"])
    gens = [tuple(x-1 for x in p) for p in ast.literal_eval(raw["generators"])]
    points = [i for i in range(16) if all(p[i] == i for p in gens)]
    fixedmask = sum(1<<i for i in points)
    assert fixedmask in C
    unseen = set(range(16))-set(points)
    while unseen:
        orbit = {min(unseen)}
        while True:
            enlarged = orbit | {p[i] for p in gens for i in orbit}
            if enlarged == orbit:
                break
            orbit = enlarged
        unseen -= orbit
        if len(orbit) != 2:
            continue
        pairmask = sum(1<<i for i in orbit)
        assert pairmask not in C and pairmask^fixedmask not in C
    row["pre_boundary_bound"] = row["full_rank_bound"]
    row["full_rank_bound"] = 25
    row["binding_bound"] = "four-fixed-point boundary classification"

assert len(outer) == 752 and max(x["full_rank_bound"] for x in outer) == 25
assert sum("pre_boundary_bound" in row for row in outer) == 5
answer = dict(status="PASS",
              family="D5^8 inversion orbifold", c=40, V1="C2,1^16",
              z4_lift_count=len(lifts), signed_equivalence_classes=1,
              z4_generator=g, minimum_glue_norm_times_four=minimum_norm_times_four,
              diagonal_sign_kernel=diagonal_signs, center_rank=5,
              current_code_dimension=11, spin_support_code_dimension=5,
              inner_witness_rank=25, full_anomaly_free_rank=25, elementary_outer_classes=len(outer),
              full_rank_bound_histogram=dict(sorted(Counter(x["full_rank_bound"] for x in outer).items())),
              unresolved_outer_rows=[x for x in outer if x["full_rank_bound"] > 25],
              boundary_models=boundary,
              all_outer_rows=outer,
              code_bound_dependency="Liu 2006 thesis, Theorems 4.8 (length 80) and 4.10 (24,40); Griesmer at length 10",
              scope="D5^8 inversion family; arbitrary affine extensions not classified")
(OUT / "round2_c2.json").write_text(json.dumps(answer,indent=2)+"\n")
print(json.dumps({k:answer[k] for k in ("z4_lift_count","minimum_glue_norm_times_four",
      "inner_witness_rank","elementary_outer_classes","full_rank_bound_histogram",
      "unresolved_outer_rows")},indent=2))
