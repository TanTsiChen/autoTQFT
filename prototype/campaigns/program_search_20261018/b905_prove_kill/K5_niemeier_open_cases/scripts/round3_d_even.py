"""D6^4 and D8^3: subdirect central-square bounds for every outer image."""
import sys
sys.dont_write_bytecode = True
from collections import Counter
import json
import os
from pathlib import Path
from binary import basis, combine
from round3_pencils import classical_signatures, subdirect_bound, JOINT_CACHE
from uniform_glue_bounds import (full_center_actions, orbit_square_map,
                                square_constraints, pairing, reduce_vector)
from d6_uniform_bound import pairing as pairing6

ROOT = Path(__file__).resolve().parents[1]


def main():
    assert os.environ.get("CONDA_DEFAULT_ENV") == "instrMCPdev"
    for name, dimension, n in (("D6_4", 12, 4), ("D8_3", 16, 3)):
        JOINT_CACHE.clear()
        models = json.loads((ROOT / f"results/SO{dimension}_projective_covers.json").read_text())
        signatures, enumeration = classical_signatures(models)
        print(json.dumps({"lattice": name, "local_signatures": len(signatures)}), flush=True)
        if n == 4:
            old = json.loads((ROOT / "results/D6_4_uniform_bound.json").read_text())
            raw = json.loads((ROOT / "results/D6_4_outer_bound.json").read_text())
            cb = basis(raw["glue_basis"])
            actions, perms = full_center_actions(raw, n)
            rows = old["subgroups"]
            forbidden = [r["central_cocode"] for r in old["central_neighbor_certificates"]]
        else:
            raw = next(d for d in json.loads((ROOT / "results/mixed_glue_models.json").read_text())["cases"]
                       if d["lattice"] == "D8^3")
            neighbor = json.loads((ROOT / "results/D8_3_central_neighbors.json").read_text())
            cb = basis(sum(x << (2*i) for i, x in enumerate(c)) for c in raw["glue_code"])
            perms = [a["permutation"] for a in raw["component_automorphisms"]]
            actions = [[a["diagrams"][i][v] << (2*a["permutation"][i]) for i in range(n) for v in (1, 2)]
                       for a in raw["component_automorphisms"]]
            rows = raw["subgroups"]
            forbidden = neighbor["forbidden_nonzero_central_cocodes"]
        cache, records = {}, []
        for row in rows:
            gens = row["generator_indices"]
            if n == 4 and row["rank16_excluded_for_this_image"]:
                records.append({**row, "round3_source": "inherited exclusion"})
                continue
            orbits, phi = orbit_square_map(gens, actions, perms, n)
            checks = square_constraints(gens, actions, cb, phi, n)
            if n == 4:
                allowed = row["allowed_nonzero_centers"]
            else:
                allowed = [z for z in neighbor["allowed_nonzero_central_cocodes"] if all(
                    reduce_vector(combine(z, actions[g]) ^ z, cb) == 0 for g in gens)]
            alternatives = []
            for z in allowed+[0]:
                extra = sum((pairing6(z, v) if n == 4 else pairing(z, v, n)) << i for i, v in enumerate(phi))
                new = basis(list(checks)+[extra])
                bootstrap = n == 4 and not gens and z == 0 and all(a["total_rank_bound"] <= 15 for a in alternatives)
                key = (tuple(w.bit_count() for w in orbits), new, int(bool(z)), bootstrap)
                if key not in cache:
                    kernels = []
                    for mask in range(1, 1 << len(orbits)):
                        sizes = [w.bit_count() for i, w in enumerate(orbits) if (mask >> i) & 1]
                        if n == 3 and sizes == [1]:
                            kernels.append((mask, 4))
                        if n == 4 and sum(sizes) <= 2:
                            kernels.append((mask, 2 if sizes == [1] else 4 if sizes == [2] else 5))
                    forbidden_checks = [sum((pairing6(c, v) if n == 4 else pairing(c, v, n)) << i
                                            for i, v in enumerate(phi)) for c in forbidden+(allowed if bootstrap else [])] if not gens else []
                    cache[key] = subdirect_bound(new, len(orbits), signatures, kernels,
                                                 central_rank=int(bool(z)), forbidden_checks=forbidden_checks,
                                                 target_adjoint=15-row["rank"]-int(bool(z)))
                p, witness, examined = cache[key]
                alternatives.append({"central_representative": z, "central_rank": int(bool(z)),
                                     "uses_previously_verified_nonzero_center_branches": bootstrap,
                                     "square_constraint_basis": list(new), "adjoint_rank_bound": p,
                                     "maximizing_profiles": witness, "local_profile_tuples_examined": examined,
                                     "total_rank_bound": row["rank"]+int(bool(z))+p})
            upper = min(row["total_rank_upper_bound"], max(15, max(a["total_rank_bound"] for a in alternatives)))
            records.append({"rank": row["rank"], "generator_indices": gens,
                            "orbit_sizes": sorted(w.bit_count() for w in orbits),
                            "alternatives": alternatives, "total_rank_upper_bound": upper,
                            "rank16_excluded_for_this_image": upper <= 15})
            print(json.dumps({"lattice": name, "image": gens, "bound": upper}), flush=True)
        out = {"lattice": name.replace("_", "^"),
               "verdict": "EXCLUDED" if all(r["rank16_excluded_for_this_image"] for r in records) else "OPEN",
               "local_signatures": signatures, "local_enumerations": enumeration,
               "component_images": len(records),
               "excluded_component_images": sum(r["rank16_excluded_for_this_image"] for r in records),
               "full_group_upper_bound": max(r["total_rank_upper_bound"] for r in records),
               "polar_support_certificates": [{"relations": rel, "local_cores_and_ranks": ch, "bound": value}
                                               for (rel, ch), value in JOINT_CACHE.items()],
               "subgroups": records}
        (ROOT / f"results/{name}_round3_pencils.json").write_text(json.dumps(out, indent=2)+"\n")


if __name__ == "__main__":
    main()
