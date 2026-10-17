"""All nontrivial Mathieu images: central saturation through D4^6."""
import sys
sys.dont_write_bytecode = True
from collections import Counter
import json
import os
from pathlib import Path
from binary import basis, nullspace, span

ROOT = Path(__file__).resolve().parents[1]


def main():
    assert os.environ.get("CONDA_DEFAULT_ENV") == "instrMCPdev"
    target = json.loads((ROOT / "results/D4_6_component_exclusion.json").read_text())
    assert target["verdict"] == "EXCLUDED"
    old = json.loads((ROOT / "results/a1_outer_bound.json").read_text())
    previous = json.loads((ROOT / "results/A1_24_uniform_neighbors.json").read_text())
    rows = []
    for r, before in zip(old["subgroups"], previous["subgroups"]):
        b = r["rank"]
        d = len(r["orbit_masks"])-len(r["support_check_basis"])
        if b == 0:
            rows.append({**before, "fixed_Golay_dimension": d,
                         "source": "Connected small-center problem remains unresolved"})
            continue
        assert d <= 9
        # D=<1,S(U)> has dimension <=d. Its even central annihilator
        # has dimension 12-dim(D)>=3, hence contains a tetrad cocode.
        # Adjoining it inside the connected group and orbifolding gives
        # dim(U)+12-dim(D)<=15. A full rank-16 candidate has K rank<=2.
        saturation = b+2+3+d
        upper = min(before["total_rank_upper_bound"], max(15, saturation))
        # Retain older bounds below 15; they apply whether a tetrad is
        # already in K or not, and settle the one rank-six exception.
        upper = min(upper, r["total_rank_upper_bound"])
        rows.append({"rank": b, "generator_indices": r["generator_indices"],
                     "orbit_sizes": r["orbit_sizes"], "fixed_Golay_dimension": d,
                     "candidate_central_rank_bound": 2, "saturated_adjoint_bound": 3+d,
                     "remaining_center_family_bound": saturation,
                     "total_rank_upper_bound": upper, "rank16_excluded_for_this_image": upper <= 15})
    out = {"lattice": "A1^24", "verdict": "OPEN", "component_images": len(rows),
           "excluded_component_images": sum(r["rank16_excluded_for_this_image"] for r in rows),
           "unresolved_component_images": sum(not r["rank16_excluded_for_this_image"] for r in rows),
           "all_nontrivial_component_images_excluded": all(r["rank16_excluded_for_this_image"] for r in rows if r["rank"]),
           "remaining_connected_central_rank_bound": 2,
           "remaining_connected_adjoint_rank_at_least": 14,
           "remaining_connected_support_span_dimension_at_least": 10,
           "profiles": [dict(rank=k[0], fixed_Golay_dimension=k[1], bound=k[2], count=v) for k, v in sorted(Counter(
               (r["rank"], r["fixed_Golay_dimension"], r["total_rank_upper_bound"]) for r in rows).items())],
           "subgroups": rows}
    assert out["excluded_component_images"] == 7506 and out["unresolved_component_images"] == 1
    (ROOT / "results/A1_24_component_saturation.json").write_text(json.dumps(out, indent=2)+"\n")
    print(json.dumps({k: v for k, v in out.items() if k != "subgroups"}, indent=2))


if __name__ == "__main__":
    main()
