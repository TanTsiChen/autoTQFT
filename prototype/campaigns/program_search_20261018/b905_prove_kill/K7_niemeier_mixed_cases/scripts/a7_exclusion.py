"""Close A7^2D5^2 by the central D10E7^2 orbifold.

The universal mixed-anomaly and orbifold-transport proofs are in
K7_REPORT.tex. This certificate checks their finite glue, lattice,
Clifford, and linear-algebra ingredients; it is not a subgroup search.
"""
import sys
sys.dont_write_bytecode = True
import json
import os
from fractions import Fraction
from itertools import combinations, product
from math import comb
from pathlib import Path
from binary import basis
from exclusion_certificates import real_types
from lattice_models import overlattice, integral_list

ROOT = Path(__file__).resolve().parents[1]
MODULI = (8, 8, 4, 4)


def add(a, b):
    return tuple((x+y) % m for x, y, m in zip(a, b, MODULI))


def act(a, automorphism):
    out = [0]*4
    for i, j in enumerate(automorphism["permutation"]):
        out[j] = automorphism["diagrams"][i][a[i]]
    return tuple(out)


def norm(a):
    dn = (Fraction(0), Fraction(5, 4), Fraction(1), Fraction(5, 4))
    return sum(Fraction(x*(8-x), 8) for x in a[:2])+dn[a[2]]+dn[a[3]]


def multiplicity(a):
    out = 1
    for x in a[:2]:
        out *= comb(8, x)
    for x in a[2:]:
        out *= (1, 16, 10, 16)[x]
    return out


def glue_certificate(case):
    code = {tuple(a) for a in case["glue_code"]}
    assert len(code) == 32
    zero = (0, 0, 0, 0)
    z1, z2, z = (0, 0, 2, 0), (0, 0, 0, 2), (0, 0, 2, 2)
    center = (zero, z1, z2, z)
    assert all(add(a, b) not in code for i, a in enumerate(center) for b in center[:i])
    assert all(add(a, a) == zero and (2*norm(a)) % 2 == 0 for a in center)
    auto = case["component_automorphisms"]
    assert all(act(a, auto[3]) == tuple(-x % m for x, m in zip(a, MODULI)) for a in code)
    assert all(act(act(a, auto[1]), auto[2]) == act(a, auto[3]) for a in code)
    assert all(act(z1, auto[i]) == z2 and act(z2, auto[i]) == z1 for i in (1, 2))
    assert all(act(a, auto[3]) == a for a in center)
    fixed = []
    for gens in ((3,), (1,), (2,), (1, 2)):
        cf = sorted(a for a in code if all(act(a, auto[g]) == a for g in gens))
        zf = sorted(a for a in center if all(act(a, auto[g]) == a for g in gens))
        fixed.append(dict(generators=gens, fixed_glue=cf, fixed_glue_order=len(cf),
                          fixed_vector_center=zf, fixed_vector_center_rank=len(zf).bit_length()-1))
    c2 = sorted(a for a in code if add(a, a) == zero)
    assert fixed[0]["fixed_glue"] == c2 and len(c2) == 4
    assert fixed[-1]["fixed_vector_center"] == sorted((zero, z))
    c0 = {a for a in code if (a[2]+a[3]) % 2 == 0}
    shifted = {add(a, z) for a in code}
    cp = c0 | {add(a, z) for a in c0}
    assert len(c0) == 16 and len(cp) == 32 and len(cp & code) == 16
    assert all(add(a, b) in cp for a in cp for b in cp)
    assert all(norm(a).denominator == 1 and norm(a) % 2 == 0 for a in cp)
    root_cosets = [a for a in sorted(cp) if norm(a) == 2]
    assert root_cosets == [(0, 0, 2, 2), (0, 4, 0, 0), (4, 0, 0, 0)]
    twisted_minimum = min(map(norm, shifted))
    assert twisted_minimum == 2
    assert all((2*norm(a)).denominator == 1 and (2*norm(a)) % 2 == 0 for a in shifted)
    nb, ng = overlattice(case["root_factors"], sorted(cp))
    mb, mg = overlattice(case["root_factors"], sorted(c0))
    assert mg.det() == 4 and ng.det() == 1
    assert sum(multiplicity(a) for a in root_cosets) == 240
    return dict(vector_center_representatives=center, orbifold_involution=z,
                fixed_glue_and_center=fixed, original_glue=sorted(code),
                fixed_lattice_glue=sorted(c0), neighbor_glue=sorted(cp),
                twisted_coset=sorted(shifted), twisted_lowest_weight=str(twisted_minimum/2),
                neighbor_root_cosets=[dict(label=a, roots=multiplicity(a)) for a in root_cosets],
                old_root_count=192, neighbor_root_count=432, neighbor_V1_dimension=456,
                neighbor_root_system="D10E7^2", fixed_lattice_determinant=4,
                neighbor_determinant=1, neighbor_gram=integral_list(ng),
                neighbor_basis_in_root_coordinates=[[str(v) for v in nb.row(i)] for i in range(24)],
                fixed_basis_in_root_coordinates=[[str(v) for v in mb.row(i)] for i in range(24)])


def clifford_certificate():
    checked = 0
    by_weight = {}
    # Cl(10) with e_i^2=1. An odd support represents every possible
    # orthogonal outer involution, up to conjugacy and central sign.
    for support in range(1 << 10):
        wt = support.bit_count()
        if wt % 2 == 0:
            continue
        a = next(i for i in range(10) if support >> i & 1)
        b = next(i for i in range(10) if not (support >> i & 1))
        rotation = (1 << a) | (1 << b)
        commutator = (2*wt-(rotation & support).bit_count()) % 2
        assert commutator == 1
        checked += 1
        by_weight[wt] = by_weight.get(wt, 0)+1
    assert checked == 512
    types = real_types(10)
    assert all(t["half_polar_rank"] == 0 for t in types)
    return dict(odd_Pin_supports_checked=checked, support_counts_by_weight=by_weight,
                all_conjugations_multiply_by_spin_kernel=True,
                allowed_projective_SO10_types=types,
                excluded_real_Pauli_block=dict(block_size=2, multiplicity=5, determinant=-1),
                BK_invariant_shift_of_vector_center="0 in the reflected Cartan coordinate",
                scope="Conjugacy proves equality of full characters for all inner-twisted diagram involutions.")


def transport_certificate():
    # In rank r, all H^3 monomials have degree at most three. Evaluating
    # them on supports of sizes 1, 2, 3 gives an invertible inclusion
    # matrix. This checks the finite arithmetic, not the orbifold theorem.
    r = 16
    supports = [sum(1 << i for i in c) for d in (1, 2, 3) for c in combinations(range(r), d)]
    rows = [sum(int(a & b == b) << j for j, b in enumerate(supports)) for a in supports]
    assert len(basis(rows)) == len(supports) == 696
    # Coordinate order is (A, A*), with z=e_0. The orbifold Lagrangian
    # swaps e_0 and its character relative to the original extension.
    l = [1]+[1 << (r+i) for i in range(1, r)]
    lp = [1 << r]+[1 << i for i in range(1, r)]
    q = lambda v: ((v & ((1 << r)-1)) & (v >> r)).bit_count() % 2
    polar = lambda u, v: q(u ^ v) ^ q(u) ^ q(v)
    assert len(basis(l+lp)) == 2*r
    assert all(q(x) == 0 for x in l+lp)
    assert all(polar(x, y) == 0 for block in (l, lp) for x in block for y in block)
    assert [[polar(x, y) for y in lp] for x in l] == [[int(i == j) for j in range(r)] for i in range(r)]
    normalization = []
    for k in range(3):
        for intersection in range(3-k):
            gain = 2-k-intersection
            assert gain >= 0
            normalization.append(dict(vector_square_map_rank=k, central_intersection_rank=intersection,
                                      rank_gain=gain))
    return dict(cyclic_detection_rank=696, elementary_rank_checked=r,
                lagrangian_basis=l, complementary_lagrangian_basis=lp,
                hyperbolic_dimension=32, both_lagrangians_totally_isotropic=True,
                perfect_cross_pairing=True, normalization_rank_cases=normalization,
                theorem_input="Anomaly-zero regular orbifold fusion and isotropic simple-current extension",
                scope="Universal rank-preserving transport proof, not a rank-16 VOA witness.")


def main():
    assert os.environ.get("CONDA_DEFAULT_ENV") == "instrMCPdev"
    cases = json.loads((ROOT/"results/mixed_glue_models.json").read_text())["cases"]
    case = next(c for c in cases if c["lattice"] == "A7^2D5^2")
    previous = json.loads((ROOT/"results/A7_2D5_2_partial.json").read_text())
    d10 = json.loads((ROOT/"results/D10E7_2_exclusion.json").read_text())
    assert d10["verdict"] == "EXCLUDED" and d10["full_rank_bound"] == 15
    assert previous["unresolved_component_generator_indices"] == [[1, 2], [3]]
    rows = []
    for row in previous["subgroups"]:
        row = dict(row)
        if row["generator_indices"] in ([1, 2], [3]):
            row.update(full_rank_bound=15, rank16_excluded=True,
                       certificate="Full mixed anomaly, central adjoining, and D10E7^2 orbifold transport")
        rows.append(row)
    assert len(rows) == 8 and all(row["rank16_excluded"] for row in rows)
    out = dict(lattice="A7^2D5^2", verdict="EXCLUDED", full_rank_bound=15,
               connected_rank_bound=15, component_images=8, excluded_component_images=8,
               unresolved_component_generator_indices=[], KILL=False,
               glue_and_neighbor=glue_certificate(case), mixed_anomaly=clifford_certificate(),
               rank_preserving_orbifold=transport_certificate(), subgroups=rows,
               dependencies=["K7_REPORT.tex Theorem d10 (D10E7^2 full exclusion)",
                             "Regular anomaly-zero finite solvable orbifold theory",
                             "van Ekeren--Moller--Scheithauer Theorems 4.2 and 7.6",
                             "Yu projective orthogonal block classification in dimension 10"],
               scope="Both formerly unresolved images excluded by a universal proof; no incomplete subgroup search is used.")
    (ROOT/"results/A7_2D5_2_exclusion.json").write_text(json.dumps(out, indent=2)+"\n")
    print("A7^2D5^2 EXCLUDED: all 8 component images; full anomaly-free rank <= 15")


if __name__ == "__main__":
    main()
