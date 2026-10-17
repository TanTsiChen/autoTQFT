"""Independent short full D4^6 certificate: fixed glue and saturation.

No projective-profile optimizer or orbit transport is used here.
"""
import sys
sys.dont_write_bytecode = True
import json
import os
from pathlib import Path
from binary import basis, combine
from uniform_glue_bounds import full_center_actions, pairing, reduce_vector

ROOT = Path(__file__).resolve().parents[1]


def main():
    assert os.environ.get("CONDA_DEFAULT_ENV") == "instrMCPdev"
    raw = json.loads((ROOT / "results/D4_6_outer_bound.json").read_text())
    neighbors = json.loads((ROOT / "results/D4_6_central_neighbors.json").read_text())
    cb = basis(raw["glue_basis"])
    actions, _ = full_center_actions(raw, 6)
    choices = [[]]+[[z] for z in neighbors["allowed_nonzero_central_cocodes"]]
    choices += [list(basis(plane)) for plane in neighbors["allowed_central_planes"]]
    records = []
    for row in raw["subgroups"]:
        gens = row["generator_indices"]
        if not gens:
            records.append({"rank": 0, "generator_indices": [], "total_rank_upper_bound": 15,
                            "rank16_excluded_for_this_image": True, "source": "inherited connected proof"})
            continue
        fixed = [c for c in raw["glue_code"] if all(combine(c, actions[g]) == c for g in gens)]
        alternatives = []
        for k in choices:
            if any(reduce_vector(combine(z, actions[g]) ^ z, cb) for z in k for g in gens):
                continue
            dspace = [c for c in fixed if all(pairing(z, c, 6) == 0 for z in k)]
            d = len(dspace).bit_length()-1
            assert len(dspace) == 1 << d
            bound = row["rank"]+len(k)+9+d
            assert bound <= 15
            alternatives.append({"central_representatives": k, "central_rank": len(k),
                                 "fixed_annihilated_glue": dspace, "square_span_rank_bound": d,
                                 "saturation_bound": bound})
        records.append({"rank": row["rank"], "generator_indices": gens,
                        "orbit_sizes": row["orbit_sizes"], "fixed_glue": fixed,
                        "alternatives": alternatives, "total_rank_upper_bound": 15,
                        "rank16_excluded_for_this_image": True})
    out = {"lattice": "D4^6", "verdict": "EXCLUDED", "exact_anomaly_free_rank": 15,
           "full_group_rank_upper_bound": 15, "component_images": len(records),
           "excluded_component_images": len(records), "subgroups": records,
           "method": "dim U + (6-dim span q(U)) <= 15; exclude all 45 norm-two central cocodes through D8^3; enumerate the remaining 18 lines and six planes directly."}
    (ROOT / "results/D4_6_component_exclusion.json").write_text(json.dumps(out, indent=2)+"\n")
    print(json.dumps({k: v for k, v in out.items() if k != "subgroups"}, indent=2))


if __name__ == "__main__":
    main()
