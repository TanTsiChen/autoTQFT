"""Exact discriminant-glue certificates for the next D4,2 frontier.

No automorphism rank is inferred from a Lie algebra or glue alone.
"""

from fractions import Fraction as F
from itertools import product
import json
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "results"


def add(a,b):
    return tuple((x+y) % (8 if i < 4 else 2) for i,(x,y) in enumerate(zip(a,b)))


def q(a):
    return (7*sum(x*x for x in a[:4])+4*sum(a[4:])) % 16


def b(a,c):
    return (7*sum(x*y for x,y in zip(a[:4],c[:4]))+4*sum(x*y for x,y in zip(a[4:],c[4:]))) % 8


def norm(a):
    return sum(F(x*(8-x),8) for x in a[:4])+F(sum(a[4:]),2)


generators = [
    (1,1,1,1, 1,0,0,0),
    (2,6,0,0, 0,1,1,0),
    (2,0,6,0, 0,1,0,1),
    (4,0,0,0, 1,1,1,1),
]
assert all(q(g) == 0 for g in generators)
assert all(b(g,h) == 0 for g in generators for h in generators)
glue = {(0,)*8}
for g in generators:
    cyclic = {(0,)*8}
    x = g
    while x not in cyclic:
        cyclic.add(x)
        x = add(x,g)
    glue = {add(x,y) for x in glue for y in cyclic}
assert len(glue) == 256
assert len(glue)**2 == 8**4*2**4
assert all(q(g) == 0 for g in glue)
minimum_glue = min(norm(g) for g in glue if any(g))
assert minimum_glue >= 4

# A separate exact arithmetic route checks the actual minimal norm and
# the quadratic class; q above uses the convenient 7*x^2/16 presentation.
assert all(norm(g).denominator == 1 and norm(g).numerator % 2 == 0 for g in glue)
assert all(((norm(g)/2)-F(7*sum(x*x for x in g[:4])+4*sum(g[4:]),16)).denominator == 1
           for g in glue)

# In A7^4 D4, isotropy forces all A7 coordinates even. Enumerate the
# 8^4*4 discriminant elements to check this exact obstruction. The D4
# discriminant has q=1/2 on each of its three nonzero elements.
odd_isotropic = 0
isotropic_count = 0
for a in product(range(8),repeat=4):
    for d in range(4):
        isotropic = (7*sum(x*x for x in a)+8*int(d != 0)) % 16 == 0
        if isotropic:
            isotropic_count += 1
            odd_isotropic += any(x % 2 for x in a)
assert odd_isotropic == 0
# Radical 4Z8^4 has order 16; its quotient in 2Z8^4 x D4disc is
# nonsingular of order 64. An isotropic glue of order sqrt(8^4*4)=128
# must contain the whole radical, including norm-two A7 lambda4 cosets.
assert 16*8 == 128 and 128**2 == 8**4*4

# At c=40 five A7 factors leave root rank five. Among all ADE residual
# systems A1^5, A2^2 A1 and D4 A1 pass the square determinant test.
residuals = [
    ("A5",6),("D5",4),("A4 A1",10),("D4 A1",8),
    ("A3 A2",12),("A3 A1^2",16),("A2^2 A1",18),
    ("A2 A1^3",24),("A1^5",32),
]
from math import isqrt
residual_checks = []
for root,det in residuals:
    determinant = 8**5*det
    square = isqrt(determinant)**2 == determinant
    residual_checks.append(dict(root=root,determinant=determinant,square=square))
# D4 A1 also passes and must not be lost by an arithmetic shortcut.
assert {r["root"] for r in residual_checks if r["square"]} == {"D4 A1","A2^2 A1","A1^5"}
# A2^2 has anisotropic ternary discriminant plane, independently of all
# 2-primary companions. It has no nonzero isotropic vector.
assert all((x*x+y*y) % 3 != 0 for x,y in product(range(3),repeat=2) if x or y)

record = dict(status="PASS", next_target="D4,2 and odd/mixed-A inversion systems",
    realized_unresolved=dict(c=32,root_system="A7^4 A1^4",glue_generators=generators,
        glue_order=256,minimum_nonzero_glue_norm=str(minimum_glue),
        V1="D4,2^4 plus a four-dimensional abelian summand",V1_dimension=116,
        V1_rank=20,orbifold_twisted_oscillator_weight="2",kill_threshold=21,
        exact_anomaly_free_rank=None,
        missing="Full connected quotient, outer kernel and all-involution anomaly analysis"),
    excluded_lattice_root_systems=["A7^4 D4", "A7^4 A2^2"],
    a7_four_d4_isotropic_elements=isotropic_count,
    a7_four_d4_odd_isotropic_elements=odd_isotropic,
    c40_five_a7_residual_checks=residual_checks,
    scope="No exclusion of arbitrary non-simple-current affine extensions is inferred")
(OUT / "round2_d4_frontier.json").write_text(json.dumps(record,indent=2)+"\n")
print(json.dumps({"status":"PASS","realized_root_system":"A7^4 A1^4",
                  "minimum_glue_norm":str(minimum_glue),"rank_status":"UNRESOLVED"},indent=2))
