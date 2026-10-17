"""A3^8 via central glue, projective commutators, and square parity.

Order-four glue is retained: the square parity lives in C/2C, while
commutators lie in C[2]. Neither is replaced by an assumed honest lift.
"""
import sys
sys.dont_write_bytecode = True
from collections import Counter
from itertools import product
import json
import os
from pathlib import Path
import numpy as np
from binary import basis, combine, fixed_space, nullspace, span
from uniform_glue_bounds import reduce_vector, subspaces
from a1_outer_bound import orbit_masks

ROOT = Path(__file__).resolve().parents[1]


def main():
    assert os.environ.get("CONDA_DEFAULT_ENV") == "instrMCPdev"
    data = json.loads((ROOT / "results/A3_8_outer_bound.json").read_text())
    code = data["glue_code"]
    residue = {sum(((c >> (2*i)) & 1) << i for i in range(8)) for c in code}
    torsion = {sum(((c >> (2*i+1)) & 1) << i for i in range(8)) for c in code
               if all(((c >> (2*i)) & 1) == 0 for i in range(8))}
    assert residue == torsion
    hb = basis(residue)
    assert len(hb) == 4 and len(residue) == 16
    assert all((a & b).bit_count() % 2 == 0 for a in residue for b in residue)
    assert Counter(x.bit_count() for x in residue) == {0: 1, 4: 14, 8: 1}
    pivots = {x.bit_length()-1 for x in hb}
    free = [j for j in range(8) if j not in pivots]
    quot = lambda x: sum(((reduce_vector(x, hb) >> j) & 1) << k for k, j in enumerate(free))
    perms = [[p[len(code)+i]-len(code) for i in range(8)] for p in data["group_elements"]]
    permute = lambda v, p: sum(((v >> i) & 1) << p[i] for i in range(8))
    cache, records = {}, []
    for row in data["subgroups"]:
        gens = row["generator_indices"]
        matrices = [[quot(1 << perms[g][j]) for j in free] for g in gens]
        center = [combine(v, [1 << j for j in free]) for v in fixed_space(matrices, 4)]
        assert len(center) == row["center_fixed_dimension"]
        orbits = orbit_masks(gens, perms, 8)
        o = len(orbits)
        checks = basis([sum(((h & orbit).bit_count() % 2) << i for i, orbit in enumerate(orbits)) for h in hb])
        key = (o, checks)
        if key not in cache:
            choices = list(product(range(3), repeat=o))
            # s=0: toral rank 3; s=1: Pauli rank 2 + radical rank 1;
            # s=2: irreducible Pauli rank 4.
            ranks = np.array([sum((3, 3, 4)[s] for s in choice) for choice in choices], dtype=np.int16)
            polar_cost = np.array([[choice[i] for choice in choices] for i in range(o)], dtype=np.int16)
            max_cost = np.zeros(len(choices), dtype=np.int16)
            for word in span(checks):
                loss = sum((polar_cost[i] for i in range(o) if (word >> i) & 1), np.zeros(len(choices), dtype=np.int16))
                max_cost = np.maximum(max_cost, loss)
            # Weighted basis for the span of commutator forms. Killing
            # rank-2s local forms costs at most s to obtain a toral group.
            toral_costs = []
            toral_masks = []
            for choice in choices:
                toral_mask = sum((s == 0) << i for i, s in enumerate(choice))
                toral_masks.append(toral_mask)
                rel = basis(list(checks)+[1 << i for i, s in enumerate(choice) if s == 0])
                cost = 0
                for i in sorted(range(o), key=lambda i: choice[i]):
                    if reduce_vector(1 << i, rel):
                        cost += choice[i]
                        rel = basis(list(rel)+[1 << i])
                toral_costs.append(cost)
            cache[key] = (ranks-max_cost, np.array(toral_costs), toral_masks)
        base_bounds, toral_costs, toral_masks = cache[key]
        alternatives = []
        for sub in subspaces(len(center)):
            kb = [combine(x, center) for x in sub]
            parity_checks = basis(list(checks)+[
                sum(((k & orbit).bit_count() % 2) << i for i, orbit in enumerate(orbits)) for k in kb])
            # Square parity is a nonzero linear form only in a toral
            # local cover. These linear equations remove radical directions
            # and do not change any commutator polar rank.
            losses = {mask: len(basis([c & mask for c in parity_checks])) for mask in set(toral_masks)}
            p_bounds = base_bounds - np.array([losses[mask] for mask in toral_masks])
            # A3 = D3: every vector square form in PSO(6) is linear.
            # Central adjoining converts every connected action to a
            # length-48 triply even sign code without decreasing rank.
            bounds = np.minimum(np.minimum(len(kb)+p_bounds, 12+toral_costs), 15)
            index = int(bounds.argmax())
            alternatives.append({"central_rank": len(kb), "central_representatives": kb,
                                 "square_parity_check_basis": list(parity_checks),
                                 "inner_rank_upper_bound": int(bounds[index]),
                                 "maximizing_profile_index": index,
                                 "total_rank_bound": row["rank"]+int(bounds[index])})
        upper = max(a["total_rank_bound"] for a in alternatives)
        records.append({"rank": row["rank"], "generator_indices": gens,
                        "orbit_sizes": row["orbit_sizes"], "orbit_masks": orbits,
                        "fixed_center_representatives": center,
                        "commutator_check_basis": list(checks), "alternatives": alternatives,
                        "total_rank_upper_bound": upper, "rank16_excluded_for_this_image": upper <= 15})
    out = {"lattice": "A3^8", "verdict": "EXCLUDED" if all(r["rank16_excluded_for_this_image"] for r in records) else "OPEN",
           "connected_rank_upper_bound": 15,
           "residue_and_2torsion_code_basis": list(hb), "residue_equals_2torsion": True,
           "full_group_upper_bound": max(r["total_rank_upper_bound"] for r in records),
           "component_images": len(records), "excluded_component_images": sum(r["rank16_excluded_for_this_image"] for r in records),
           "profiles": [dict(rank=k[0], orbit_sizes=k[1], upper_bound=k[2], count=v) for k, v in sorted(Counter(
               (r["rank"], tuple(r["orbit_sizes"]), r["total_rank_upper_bound"]) for r in records).items())],
           "subgroups": records}
    (ROOT / "results/A3_8_uniform_bound.json").write_text(json.dumps(out, indent=2)+"\n")
    print(json.dumps({k: v for k, v in out.items() if k != "subgroups"}, indent=2))


if __name__ == "__main__":
    main()
