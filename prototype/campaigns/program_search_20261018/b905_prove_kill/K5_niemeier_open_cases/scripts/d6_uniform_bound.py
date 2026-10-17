"""D6^4: the same fixed square-form method, with D12^2 neighbors."""
import sys
sys.dont_write_bytecode = True
from collections import Counter
from itertools import product
import json
import os
from pathlib import Path
import numpy as np
from binary import basis, combine, nullspace, span
from classical_covers import orthogonal_covers
from uniform_glue_bounds import (full_center_actions, fixed_center_representatives,
                                orbit_square_map, reduce_vector, square_constraints)

ROOT = Path(__file__).resolve().parents[1]


def pairing(a, b):
    return sum((((a >> (2*i)) & 1)*((b >> (2*i+1)) & 1)
                + ((a >> (2*i+1)) & 1)*((b >> (2*i)) & 1)
                + ((a >> (2*i+1)) & 1)*((b >> (2*i+1)) & 1))
               for i in range(4)) % 2


def anomaly(z):
    return sum((z >> (2*i+1)) & 1 for i in range(4)) % 2


def norm2(z):
    return sum((0, 2, 3, 3)[(z >> (2*i)) & 3] for i in range(4))


def neighbors(cb):
    vectors = [sum(1 << (2*i) for i in range(4) if (w >> i) & 1) for w in range(16)]
    even = {reduce_vector(v, cb) for v in vectors}
    good = {reduce_vector((1 << (2*i)) | (1 << (2*j)), cb) for i in range(4) for j in range(i)}
    assert len(even) == 8 and len(good) == 3 and 0 not in good
    records = []
    for z in sorted(good):
        # Use an actual norm-two vector representative of this cocode.
        representative = next(v for v in vectors if norm2(v) == 4 and reduce_vector(v, cb) == z)
        functional = sum(pairing(representative, c) << i for i, c in enumerate(cb))
        c0 = [combine(x, cb) for x in nullspace([functional], len(cb))]
        new = basis(c0 + [representative])
        words = span(new)
        assert len(new) == 4 and all(norm2(w) % 4 == 0 for w in words)
        roots = [w for w in words if norm2(w) == 4]
        assert len(roots) == 2 and roots[0] ^ roots[1] == 85
        assert all(all(((w >> (2*i)) & 3) in (0, 1) for i in range(4)) for w in roots)
        records.append({"central_cocode": z, "norm2_representative": representative,
                        "neighbor_glue_basis": list(new), "new_root_glue_words": roots,
                        "neighbor_root_system": "D12^2", "root_count": 4*60+2*144})
    assert all(not anomaly(z) for z in even)
    # The three good cocodes form a plane. Any central 2-space in the
    # even 3-space meets it nontrivially.
    assert len(basis(good)) == 2
    return even, good, records


def main():
    assert os.environ.get("CONDA_DEFAULT_ENV") == "instrMCPdev"
    data = json.loads((ROOT / "results/D6_4_outer_bound.json").read_text())
    cb = basis(data["glue_basis"])
    even, good, neighbor_records = neighbors(cb)
    models = orthogonal_covers(12)
    (ROOT / "results/SO12_projective_covers.json").write_text(json.dumps(models, indent=2)+"\n")
    profiles = []
    for m in models:
        for reverse in (False, True):
            p = m["quadratic_profiles"]
            pp = [p[2], p[1], p[0]] if reverse else p
            zero = {"polar_rank": 0, "defective": False, "arf": 0}
            profiles.append((m["projective_rank"], [zero]+pp,
                             m["vector_square_has_singular_hyperplane"]))
    actions, perms = full_center_actions(data, 4)
    arrays, cache, records = {}, {}, []
    for row in data["subgroups"]:
        gens = row["generator_indices"]
        center = fixed_center_representatives(gens, actions, cb, 4)
        assert len(center) == row["center_fixed_dimension"]
        fixed_even = {reduce_vector(z, cb) for z in span(center) if not anomaly(z)}
        assert fixed_even <= even
        allowed = sorted(fixed_even - good - {0})
        orbits, phi = orbit_square_map(gens, actions, perms, 4)
        checks = square_constraints(gens, actions, cb, phi, 4)
        o = len(orbits)
        if o not in arrays:
            choices = list(product(range(len(profiles)), repeat=o))
            ranks = np.array([sum(profiles[j][0] for j in ch) for ch in choices], dtype=np.int16)
            costs = np.array([[[profiles[ch[i]][1][a]["polar_rank"]//2 for a in range(4)] for ch in choices] for i in range(o)], dtype=np.int16)
            defects = np.array([[[profiles[ch[i]][1][a]["defective"] for a in range(4)] for ch in choices] for i in range(o)], dtype=bool)
            arfs = np.array([[[profiles[ch[i]][1][a]["arf"] for a in range(4)] for ch in choices] for i in range(o)], dtype=np.int16)
            replaceable = np.array([all(profiles[j][2] for j in ch) for ch in choices], dtype=bool)
            arrays[o] = (ranks, costs, defects, arfs, replaceable, choices)
        alternatives = []
        for z in [0] + allowed:
            k = int(bool(z))
            extra = sum(pairing(z, v) << i for i, v in enumerate(phi))
            new = basis(list(checks)+[extra])
            key = (o, new)
            if key not in cache:
                ranks, costs, defects, arfs, repl, choices = arrays[o]
                bound = ranks.copy()
                for w in span(new):
                    chars = [(w >> (2*i)) & 3 for i in range(o)]
                    loss = sum((costs[i, :, a] for i, a in enumerate(chars)), np.zeros(len(ranks), dtype=np.int16))
                    defect = np.logical_or.reduce([defects[i, :, a] for i, a in enumerate(chars)])
                    arf = sum((arfs[i, :, a] for i, a in enumerate(chars)), np.zeros(len(ranks), dtype=np.int16)) % 2
                    bound = np.minimum(bound, ranks-loss-np.where(defect, 1, arf))
                # A basis of the vector-square function space may be
                # selected from the good forms after imposing all glue
                # checks. This is stronger than requiring every cover to
                # have a good vector form before restriction.
                repl = repl.copy()
                for index, choice in enumerate(choices):
                    if repl[index]:
                        continue
                    relations = list(new)
                    for i, j in enumerate(choice):
                        relations += [a << (2*i) for a in (1, 2, 3)
                                      if profiles[j][1][a]["polar_rank"] == 0
                                      and not profiles[j][1][a]["defective"]]
                        if profiles[j][2]:
                            relations.append(2 << (2*i))
                    reduced = basis(relations)
                    repl[index] = all(reduce_vector(2 << (2*i), reduced) == 0 for i in range(o))
                cache[key] = (bound, repl)
            bound, repl = cache[key]
            bounds = bound + k
            bounds = np.where(repl, np.minimum(bounds, 15), bounds)
            best = int(bounds.argmax())
            alternatives.append({"central_rank": k, "central_representative": z,
                                 "constraint_basis": list(new), "inner_rank_bound": int(bounds[best]),
                                 "maximizing_profile_index": best,
                                 "total_rank_bound": row["rank"]+int(bounds[best])})
        remaining_upper = max(a["total_rank_bound"] for a in alternatives)
        # A group containing a forbidden center has rank at most 15 by
        # transport, not necessarily the smaller bound for the remaining
        # central subspaces. Retain the old independent ordinary bound.
        upper = min(row["total_rank_upper_bound"], max(15, remaining_upper))
        records.append({"rank": row["rank"], "generator_indices": gens,
                        "orbit_sizes": row["orbit_sizes"], "fixed_even_center": sorted(fixed_even),
                        "forbidden_D12_neighbor_centers": sorted(fixed_even & good),
                        "allowed_nonzero_centers": allowed, "orbit_square_map": phi,
                        "alternatives": alternatives, "remaining_center_family_rank_bound": remaining_upper,
                        "total_rank_upper_bound": upper,
                        "rank16_excluded_for_this_image": upper <= 15})
    out = {"lattice": "D6^4", "verdict": "EXCLUDED" if all(r["rank16_excluded_for_this_image"] for r in records) else "OPEN",
           "central_neighbor_certificates": neighbor_records,
           "rank16_candidate_central_rank_at_most": 1,
           "central_rank_at_least_two_excluded_for_full_group": True,
           "full_group_upper_bound": max(r["total_rank_upper_bound"] for r in records),
           "excluded_component_images": sum(r["rank16_excluded_for_this_image"] for r in records),
           "component_images": len(records), "subgroups": records,
           "profiles": [dict(rank=k[0], orbit_sizes=k[1], upper_bound=k[2], count=v) for k, v in sorted(Counter(
               (r["rank"], tuple(r["orbit_sizes"]), r["total_rank_upper_bound"]) for r in records).items())]}
    (ROOT / "results/D6_4_uniform_bound.json").write_text(json.dumps(out, indent=2)+"\n")
    print(json.dumps({k: v for k, v in out.items() if k != "subgroups"}, indent=2))


if __name__ == "__main__":
    main()
