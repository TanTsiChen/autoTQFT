"""Finite certificates for the A9^2 D6 and A11 D7 E6 proofs.

Proof dependencies and all lift arguments are in K7_REPORT.tex.  This
script verifies the finite glue, Gram, projective-type, and quadratic
profile arithmetic; it does not purport to enumerate Lie embeddings.
"""
import sys
sys.dont_write_bytecode = True
import json
import os
from itertools import product
from pathlib import Path
from lattice_models import overlattice, form_profile, integral_list, cartan

ROOT = Path(__file__).resolve().parents[1]


def real_types(d):
    records = []
    for kind in ("plus", "minus", "complex"):
        for s in range(8):
            if kind == "minus" and not s:
                continue
            block = 2**(s + (kind != "plus"))
            if d % block:
                continue
            mult = d//block
            # In dimension 2 mod 4 the real 2-dimensional Pauli
            # reflections have determinant -1, so their full projective
            # symplectic plane cannot lie in PSO(d).
            if kind == "plus" and s == 1 and mult % 2:
                continue
            rank = 2*s+mult-1+(kind == "complex")
            if kind == "plus" and s == 0:
                rank -= 1
            cost = s+(kind != "plus")
            records.append(dict(kind=kind, half_polar_rank=s, block=block,
                                multiplicity=mult, adjoint_rank_bound=rank,
                                square_singular_codimension=cost,
                                square_has_singular_hyperplane=cost <= 1))
    return records


def profiles(max_dim, max_witt):
    for d in range(max_dim+1):
        for s in range(d//2+1):
            rad = d-2*s
            for defect in (0, 1):
                if defect and not rad:
                    continue
                for arf in range(2 if s else 1):
                    w = d-s-(1 if defect else arf)
                    if w <= max_witt:
                        yield dict(d=d, s=s, rad=rad, defect=defect, arf=arf, w=w)


def add_profiles(a, b):
    d, s = a["d"]+b["d"], a["s"]+b["s"]
    defect = a["defect"] or b["defect"]
    return d-s-(1 if defect else a["arf"] ^ b["arf"])


def p_from_gram(g):
    p = form_profile(g)
    return dict(d=p["dimension"], s=p["polar_rank"]//2, rad=p["radical_dimension"],
                defect=int(p["defective"]), arf=p["arf"], w=p["witt_index"])


def small_spin_code_bound(n):
    # At n<16 all nonzero triply even words have weight 8. Character
    # orthogonality forces each nonzero character to occur 2^(4-d)
    # times in a d-dimensional constant-weight-8 code.
    possible = [d for d in range(1, 5) if 16-2**(4-d) <= n]
    return max(possible, default=0)+1  # Spin -> SO central kernel


def spin14_saturation():
    """All centralizing involutions on seven real character 2-spaces."""
    simplex = [[(a & j).bit_count() % 2 for j in range(1, 8)] for a in range(8)]
    survivors = []
    for negative_dimensions in product(range(3), repeat=7):
        if sum(negative_dimensions) % 4:
            continue
        if all(sum(a*b for a, b in zip(negative_dimensions, c)) % 4 == 0 for c in simplex):
            assert sum(negative_dimensions) % 8 == 0
            survivors.append(negative_dimensions)
    assert len(survivors) == 8
    assert set(survivors) == {tuple(2*x for x in c) for c in simplex}
    return dict(character_spaces=7, negative_dimension_tuples_checked=3**7,
                constant_anomaly_cosets=survivors, constant_anomaly_one_cosets=0)


def spin14_profiles():
    # A minus form with singular index four would give a constant-one
    # coset on a maximal singular 4-space. The saturation check forbids it.
    return [p for p in profiles(7, 4)
            if not (p["w"] == 4 and not p["defect"] and p["arf"])]


def main():
    assert os.environ.get("CONDA_DEFAULT_ENV") == "instrMCPdev"
    models = {c["lattice"]: c for c in json.loads((ROOT/"results/mixed_glue_models.json").read_text())["cases"]}
    a9 = models["A9^2D6"]
    c2 = [c for c in a9["glue_code"] if c[0] in (0, 5) and c[1] in (0, 5)]
    assert c2 == [[0, 0, 0], [0, 5, 3], [5, 0, 2], [5, 5, 1]]
    odd = [c[:2] for c in a9["glue_code"] if c[2] == 0]
    assert len(odd) == 5
    _, g9 = overlattice([("A", 9)]*2, odd)
    p9 = p_from_gram(g9)
    assert g9.det() == 4 and p9["s"] == 8 and p9["defect"] and p9["w"] == 9
    spin12 = small_spin_code_bound(12)
    assert spin12 == 3
    toral_a9 = max(add_profiles(p9, p) for p in profiles(6, spin12))
    assert toral_a9 == 13
    t12 = real_types(12)
    bad12 = [r for r in t12 if not r["square_has_singular_hyperplane"]]
    assert max(r["adjoint_rank_bound"] for r in bad12) == 6
    # If both PU(10) pairings are the same nonzero rank-two pairing,
    # the joint image has one shared symplectic plane and two radicals.
    a9_shared_pauli = 2+2*(10//2-1)+spin12
    assert a9_shared_pauli == 13
    out9 = dict(lattice="A9^2D6", verdict="EXCLUDED", central_2_glue=c2,
                odd_glue=odd, torus_gram=integral_list(g9), torus_profile=p9,
                Spin12_anomaly_free_rank_bound=spin12, SO12_projective_types=t12,
                connected_bounds={"zero_vector_square_toral_unitary": toral_a9,
                                  "zero_vector_square_nonzero_shared_pairing": a9_shared_pauli,
                                  "singular_hyperplane_square_after_central_adjoining": 13,
                                  "remaining_projective_types": 6+(9-1)},
                saturated_torus_kernel_contains_vector_center=True,
                connected_rank_bound=14, component_rank_bound=1, full_rank_bound=15,
                proof="K7_REPORT.tex, theorem for A9^2D6")

    a11 = models["A11D7E6"]
    assert a11["glue_generators"] == [[1, 1, 1]]
    assert [3, 3, 0] in a11["glue_code"] and [4, 0, 1] in a11["glue_code"]
    p11, p6 = p_from_gram(cartan("A", 11)), p_from_gram(cartan("E", 6))
    assert p11 == dict(d=11, s=5, rad=1, defect=0, arf=1, w=5)
    assert p6 == dict(d=6, s=3, rad=0, defect=0, arf=1, w=2)
    spin14 = small_spin_code_bound(14)
    assert spin14 == 4
    e6_plane = dict(d=4, s=1, rad=2, defect=0, arf=1, w=2)
    saturation14 = spin14_saturation()
    kernel_toral = max(add_profiles(p6, p) for p in spin14_profiles())
    kernel_nontoral = 1+max(add_profiles(e6_plane, p) for p in spin14_profiles())
    assert (kernel_toral, kernel_nontoral) == (7, 8)
    base_toral = dict(d=17, s=8, rad=1, defect=0, arf=0, w=9)
    base_nontoral = dict(d=15, s=6, rad=3, defect=0, arf=0, w=9)
    f_toral = max(add_profiles(base_toral, p) for p in profiles(7, spin14))
    f_nontoral = 1+max(add_profiles(base_nontoral, p) for p in profiles(7, spin14))
    assert (f_toral, f_nontoral) == (13, 14)
    # The elementary lift F has one more rank than E, not one less.
    toral_unitary = max(f_toral, f_nontoral)-1
    assert toral_unitary == 13
    unitary = [dict(s=s, rank=2*s+12//2**s-1) for s in range(3)]
    t14 = real_types(14)
    assert all(r["half_polar_rank"] == 0 for r in t14)
    out11 = dict(lattice="A11D7E6", verdict="EXCLUDED", odd_glue_generator=[4, 0, 1],
                 two_primary_glue_generator=[3, 3, 0], A11_torus_profile=p11,
                 E6_torus_profile=p6, E6_nontoral_quadratic_hyperplane_profile=e6_plane,
                 Spin14_anomaly_free_rank_bound=spin14, SO14_projective_types=t14,
                 Spin14_saturation_certificate=saturation14,
                 Spin14_allowed_quadratic_profiles=spin14_profiles(),
                 Spin14_times_E6_kernel_bound=max(kernel_toral, kernel_nontoral),
                 SU12_projective_cases=unitary,
                 connected_bounds={"unitary_pairing_rank0": toral_unitary,
                                   "unitary_pairing_rank2": toral_unitary+1,
                                   "unitary_pairing_rank4": unitary[2]["rank"]+kernel_nontoral},
                 elementary_lift_rank_increase=1,
                 connected_rank_bound=14, component_rank_bound=1, full_rank_bound=15,
                 proof="K7_REPORT.tex, theorem for A11D7E6")
    for record, name in ((out9, "A9_2D6"), (out11, "A11D7E6")):
        (ROOT/f"results/{name}_exclusion.json").write_text(json.dumps(record, indent=2)+"\n")
        print(record["lattice"], record["verdict"], "connected <= 14; full <= 15")


if __name__ == "__main__":
    main()
