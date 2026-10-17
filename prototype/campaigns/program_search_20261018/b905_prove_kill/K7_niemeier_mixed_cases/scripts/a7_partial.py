"""Historical A7^2D5^2 intermediate bounds, before central orbifold transport.

This deliberately retains the earlier OPEN bound certificate. The current
EXCLUDED verdict is produced by a7_exclusion.py and used by reproduce.py.
"""
import sys
sys.dont_write_bytecode = True
import json
import os
from pathlib import Path
from itertools import product
from lattice_models import overlattice, form_profile, integral_list
from exclusion_certificates import profiles, add_profiles

ROOT = Path(__file__).resolve().parents[1]


def main():
    assert os.environ.get("CONDA_DEFAULT_ENV") == "instrMCPdev"
    case = next(c for c in json.loads((ROOT/"results/mixed_glue_models.json").read_text())["cases"] if c["lattice"] == "A7^2D5^2")
    code = case["glue_code"]
    pure_a = [c for c in code if c[2:] == [0,0]]
    assert pure_a == [[0,0,0,0],[4,4,0,0]]
    c2 = [c for c in code if c[0] in (0,4) and c[1] in (0,4) and c[2] in (0,2) and c[3] in (0,2)]
    assert c2 == [[0,0,0,0],[0,4,2,2],[4,0,2,2],[4,4,0,0]]
    even_spin = [c for c in code if c[2] % 2 == c[3] % 2 == 0]
    assert all(c[0] % 2 == c[1] % 2 == 0 for c in even_spin)
    assert {(c[0] % 2, c[1] % 2) for c in code} == {(0,0),(1,1)}
    assert len({tuple(c[2:]) for c in code}) == 16
    _, gram = overlattice([("A",7)]*2,[[4,4]])
    p = form_profile(gram)
    assert p == dict(dimension=14,polar_rank=12,radical_dimension=2,defective=False,arf=0,witt_index=8)
    torus = dict(d=14,s=6,rad=2,defect=0,arf=0,w=8)
    assert max(add_profiles(torus,j) for j in profiles(12,7))-2 == 13
    dims, lagrangian = [6,5,5,6], [6,4,3,3]
    branches = []
    for s1 in range(4):
        for s2 in range(s1,4):
            d, ell = dims[s1]+dims[s2], lagrangian[s1]+lagrangian[s2]
            candidates = []
            for image_rank in range(d+1):
                half_rank = max(0,image_rank-ell)
                if half_rank > 4:
                    continue
                candidates.append(image_rank+min(7,10-2*half_rank))
            symplectic = max(candidates)
            toralization = 13+s1+s2
            best = min(symplectic,toralization)
            source = "minimum of commutator and toralization bounds"
            if (s1,s2) == (0,3):
                # Here the sum pairing has rank six exactly. A rank-four
                # spin kernel would contain a pure weight-eight word in
                # each length-ten block. Its anomaly derivative forces
                # each local commutator to vanish, a contradiction.
                best = min(best, dims[0]+dims[3]+3)
                source = "rank-six common pairing; saturated rank-four spin kernel forbidden"
            assert best <= 15
            branches.append(dict(s=[s1,s2], normalized_local_ranks=[dims[s1],dims[s2]],
                                 commutator_bound=symplectic, toralization_bound=toralization,
                                 connected_bound=best, certificate=source))
    # Kernel H_A = SU(8)^2 / diagonal(-I). Its largest projective
    # s=1 elementary cover has dimension 10 and the nonzero anomaly
    # f = L(1+x)(1+y). Every singular hyperplane contains its seven
    # translation directions, including its entire central two-space.
    f = lambda w: (w >> 2 & 1)*(1^(w&1))*(1^(w >> 1 & 1))
    singular_hyperplanes = []
    for a in range(1,1 << 10):
        if all(not f(x) for x in range(1 << 10) if not (a&x).bit_count()%2):
            assert not a >> 3
            singular_hyperplanes.append(a)
    assert len(singular_hyperplanes) == 4
    rows = []
    for sub in case["subgroups"]:
        acts = [case["component_automorphisms"][i] for i in sub["generator_indices"]]
        rank = sub["rank"]
        swap_a = any(a["permutation"][0] != 0 for a in acts)
        swap_d = any(a["permutation"][2] != 2 for a in acts)
        assert not (swap_a and swap_d)
        if not rank:
            upper, kind, extra = 15,"connected",{}
        elif swap_a:
            upper, kind = 6+7+rank,"unitary_transposition"
            extra = dict(normalized_unitary_orbit_rank=6, Spin10_squared_kernel_bound=7)
        elif swap_d:
            bounds = []
            for a in branches:
                s1,s2 = a["s"]
                # One D5 projective sign orbit is an 8-dimensional
                # symplectic space. The fixed central kernel has rank 1.
                scalar = 1+lagrangian[s1]+lagrangian[s2]+4
                bound = min(scalar,a["toralization_bound"],a["connected_bound"])+rank
                bounds.append(dict(s=[s1,s2],full_rank_bound=bound))
            upper = max(5+8+rank,max(b["full_rank_bound"] for b in bounds))
            kind = "spin_transposition"
            extra = dict(nonzero_vector_square_bound=5+8+rank, zero_vector_square_bounds=bounds)
        else:
            upper,kind,extra = 15+rank,"simultaneous_diagram",{}
        rows.append(dict(generator_indices=sub["generator_indices"],component_rank=rank,
                         kind=kind,full_rank_bound=upper,rank16_excluded=upper <= 15,**extra))
    assert len(rows) == 8 and sum(r["rank16_excluded"] for r in rows) == 6
    assert [r["generator_indices"] for r in rows if not r["rank16_excluded"]] == [[1,2],[3]]
    out = dict(lattice="A7^2D5^2",verdict="OPEN",glue_2_torsion=c2,
               glue_words_with_even_spin_labels=even_spin,pure_unitary_glue=pure_a,
               torus_gram=integral_list(gram),torus_quadratic_profile=p,
               Spin10_squared_anomaly_free_rank_bound=7, toral_unitary_connected_bound=13,
               connected_projective_branches=branches, connected_rank_bound=15,
               SU8_squared_diagonal_quotient_bound=9,
               saturated_unitary_kernel_hyperplanes=singular_hyperplanes,
               component_images=8,excluded_component_images=6,full_rank_upper_bound=16,
               unresolved_component_generator_indices=[[1,2],[3]],subgroups=rows,
               missing="Full anomaly/centralizer refinement for the simultaneous diagram involution and the rank-two spin-transposition image (zero vector square, one toral and one non-toral unitary projection).",
               dependencies=["Betsumiya--Munemasa length-24 dimension bound 6; maximal codes contain the all-one word",
                             "Yu projective unitary/orthogonal classifications"],
               superseded_by="results/A7_2D5_2_exclusion.json",
               scope="Historical intermediate bounds only. The closing central-orbifold certificate supersedes this OPEN verdict.")
    (ROOT/"results/A7_2D5_2_partial.json").write_text(json.dumps(out,indent=2)+"\n")
    print("A7^2D5^2 intermediate bounds reproduced: 6/8 images; superseded by a7_exclusion.py")


if __name__ == "__main__":
    main()
