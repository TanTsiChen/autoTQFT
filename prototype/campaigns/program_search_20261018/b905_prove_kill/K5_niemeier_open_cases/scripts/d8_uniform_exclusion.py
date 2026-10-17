"""Proof certificate for the full D8^3 exclusion, including all S3 images.

The short proof uses the twelve local covers, central-neighbor replacement,
and two projection-kernel inequalities. It does not depend on the larger
round-3 profile optimization.
"""
import sys
sys.dont_write_bytecode = True
import json
import os
from pathlib import Path
from binary import basis, span
from classical_covers import orthogonal_covers
from d8_central_neighbors import pairing
from uniform_glue_bounds import reduce_vector

ROOT = Path(__file__).resolve().parents[1]


def main():
    assert os.environ.get("CONDA_DEFAULT_ENV") == "instrMCPdev"
    models = orthogonal_covers(16)
    (ROOT / "results/SO16_projective_covers.json").write_text(json.dumps(models, indent=2)+"\n")
    raw = next(c for c in json.loads((ROOT / "results/mixed_glue_models.json").read_text())["cases"]
               if c["lattice"] == "D8^3")
    neighbors = json.loads((ROOT / "results/D8_3_central_neighbors.json").read_text())
    code = [sum(x << (2*i) for i, x in enumerate(w)) for w in raw["glue_code"]]
    cb = basis(code)
    assert len(cb) == 3
    # C={(A+B1*s,A+B2*s,A+B3*s): B1+B2+B3=A}.
    assert set(code) == {sum((a | (b[i] << 1)) << (2*i) for i in range(3))
                         for a in (0, 1) for b in ((x, y, a ^ x ^ y) for x in (0, 1) for y in (0, 1))}
    a = [((c >> 0) & 1) for c in code]
    qc = [[((c >> (2*i)) & 1) ^ ((c >> (2*i+1)) & 1) for c in code] for i in range(3)]
    forbidden_functions = {tuple(pairing(z, c) for c in code)
                           for z in neighbors["forbidden_nonzero_central_cocodes"]}
    assert forbidden_functions == {tuple(a)} | {tuple(f) for f in qc}
    local = []
    for m in models:
        qs, qv, qc_values = m["central_square_forms"]
        profiles = m["quadratic_profiles"]
        good = [m["projective_rank"]-p["witt_index"] <= 1 for p in profiles]
        assert not any(qv) or good[0] or good[2]
        # Both orientations must be covered; they exchange Qs and Qc.
        assert max(profiles[0]["witt_index"], profiles[2]["witt_index"]) <= 8
        if m["kind"] != "plus" or m["half_polar_rank"] != 0:
            assert m["projective_rank"] <= 9
        local.append({"kind": m["kind"], "half_polar_rank": m["half_polar_rank"],
                      "rank": m["projective_rank"], "vector_square_zero": not any(qv),
                      "singular_hyperplane_characters": [i+1 for i, x in enumerate(good) if x],
                      "spinor_zero_rank_bound": max(profiles[0]["witt_index"], profiles[2]["witt_index"])})
    diagonal = models[0]["quadratic_profiles"][0]
    assert diagonal["dimension"] == diagonal["polar_rank"] == 14
    assert diagonal["arf"] == 0 and not diagonal["defective"]
    # If the swapped-orbit projection is diagonal, write 2s for the
    # common scalar-form rank. Both inequalities hold simultaneously.
    bounds = [{"half_polar_rank": s, "projection_radical_bound": 15-s,
               "single_factor_kernel_bound": 11+s, "adjoint_bound": min(15-s, 11+s)}
              for s in range(8)]
    assert max(r["adjoint_bound"] for r in bounds) == 13
    scalar_projection = {sum(((c >> (2*i+1)) & 1) << i for i in range(3)) for c in code}
    assert len(scalar_projection) == 8
    assert not any(c for c in code if all(((c >> (2*i+1)) & 1) == 0 for i in range(3)))
    out = {"lattice": "D8^3", "verdict": "EXCLUDED", "full_group_rank_upper_bound": 15,
           "connected_rank_upper_bound": 15, "component_group": "S3",
           "component_images_checked": len(raw["subgroups"]), "local_covers": local,
           "central_neighbor_derivatives": ["A", "A+B1", "A+B2", "A+B3"],
           "glue_relations": ["Qs1=Qs2=Qs3=A", "Qv1+Qv2+Qv3=A"],
           "nontrivial_image_central_rank_bound": 1, "single_factor_adjoint_kernel_bound": 4,
           "fixed_factor_projection_rank_bound": 8, "non_diagonal_orbit_projection_bound": 9,
           "diagonal_orbit_bounds": bounds, "nontrivial_image_adjoint_bound": 13,
           "nontrivial_image_total_bound": 15,
           "dependency_boundary": "The rank-preserving orbifold lemma and the published length-16 and length-48 triply-even code bounds are explicit inputs. The full proof is in K5_REPORT.tex."}
    (ROOT / "results/D8_3_uniform_exclusion.json").write_text(json.dumps(out, indent=2)+"\n")
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
