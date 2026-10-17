"""A3^8: subdirect projective commutator ranks and local kernel bounds."""
import sys
sys.dont_write_bytecode = True
from collections import Counter
from itertools import product
import json
import os
from pathlib import Path
from binary import basis, span
from uniform_glue_bounds import reduce_vector

ROOT = Path(__file__).resolve().parents[1]


def analyze(checks, parity_checks, sizes, component_rank, central_rank, forbidden_derivatives):
    # (rank, polar rank, radical dimension, nonzero square parity).
    profiles = ((2, 0, 2, False), (3, 0, 3, True),
                (3, 2, 1, False), (4, 4, 0, False))
    o, best, witness = len(sizes), -1, None
    words = span(checks)
    for ch in product(profiles, repeat=o):
        zero = [1 << i for i, p in enumerate(ch) if p[1] == 0]
        relations = basis(list(checks)+zero)
        if any(p[1] and reduce_vector(1 << i, relations) == 0 for i, p in enumerate(ch)):
            continue
        toral = sum(p[3] << i for i, p in enumerate(ch))
        qrelations = basis(list(parity_checks)+[1 << i for i, p in enumerate(ch) if not p[3]])
        if any(p[3] and reduce_vector(1 << i, qrelations) == 0 for i, p in enumerate(ch)):
            continue
        loss = len(basis(w & toral for w in parity_checks))
        radical = sum(p[2] for p in ch)-loss
        scalar = sum(p[0] for p in ch)-loss-max(
            sum(p[1]//2 for i, p in enumerate(ch) if (w >> i) & 1) for w in words)
        cost = 0
        for weight, i in sorted((p[1], i) for i, p in enumerate(ch)):
            if reduce_vector(1 << i, relations):
                cost += weight
                relations = basis(list(relations)+[1 << i])
        value = min(component_rank+central_rank+min(scalar, radical+cost),
                    component_rank+15, component_rank+12+cost//2,
                    component_rank+central_rank+11+o-len(qrelations))
        # For rank-one B, a central derivative zero on E0 is a quadratic
        # form on E vanishing on a hyperplane. Replace that hyperplane
        # by the forbidden central involution, preserving the full rank.
        if component_rank == 1 and any(reduce_vector(w, qrelations) == 0 for w in forbidden_derivatives):
            value = min(value, 15)
        if value > best:
            best, witness = value, ch
    return best, witness


def main():
    assert os.environ.get("CONDA_DEFAULT_ENV") == "instrMCPdev"
    old = json.loads((ROOT / "results/A3_8_round3_neighbors.json").read_text())
    cache, records = {}, []
    for row in old["subgroups"]:
        if row["rank16_excluded_for_this_image"]:
            records.append(row)
            continue
        sizes = tuple(w.bit_count() for w in row["orbit_masks"])
        alternatives = []
        checks = row["commutator_check_basis"]
        for item in row["alternatives"]:
            pchecks = item["square_parity_check_basis"]
            derivatives = [sum(((int(z) & w).bit_count() % 2) << i for i, w in enumerate(row["orbit_masks"]))
                           for z in row["central_neighbors"]]
            key = (tuple(checks), tuple(pchecks), sizes, row["rank"], item["central_rank"], tuple(derivatives))
            if key not in cache:
                cache[key] = analyze(checks, pchecks, sizes, row["rank"], item["central_rank"], derivatives)
            bound, witness = cache[key]
            upper = min(item["neighbor_refined_rank_bound"], bound)
            alternatives.append({**item, "round3_combined_rank_bound": bound,
                                 "round3_local_profiles": witness, "round3_total_rank_bound": upper})
        upper = max(a["round3_total_rank_bound"] for a in alternatives)
        records.append({**row, "alternatives": alternatives, "total_rank_upper_bound": upper,
                        "rank16_excluded_for_this_image": upper <= 15})
    out = {"lattice": "A3^8", "verdict": "EXCLUDED" if all(r["rank16_excluded_for_this_image"] for r in records) else "OPEN", "component_images": len(records),
           "excluded_component_images": sum(r["rank16_excluded_for_this_image"] for r in records),
           "full_group_upper_bound": max(r["total_rank_upper_bound"] for r in records),
           "subgroups": records,
           "profiles": [dict(rank=k[0], orbit_sizes=k[1], upper_bound=k[2], count=v) for k, v in sorted(Counter(
               (r["rank"], tuple(r["orbit_sizes"]), r["total_rank_upper_bound"]) for r in records).items())]}
    (ROOT / "results/A3_8_round3_pencils.json").write_text(json.dumps(out, indent=2)+"\n")
    print(json.dumps({k: v for k, v in out.items() if k != "subgroups"}, indent=2))


if __name__ == "__main__":
    main()
