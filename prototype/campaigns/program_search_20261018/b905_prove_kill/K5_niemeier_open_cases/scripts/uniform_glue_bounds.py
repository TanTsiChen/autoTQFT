"""Central-glue square forms and fixed-center bounds for elementary groups.

The first implementation treats D4^6. It uses all projective local covers,
including noncommuting lifts, and every elementary component image already
enumerated in glue_outer_bounds.py. A bound above 15 remains OPEN.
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
from a1_outer_bound import orbit_masks

ROOT = Path(__file__).resolve().parents[1]


def reduce_vector(v, rows):
    for r in rows:
        if v & (1 << (r.bit_length() - 1)):
            v ^= r
    return v


def subspaces(n):
    """All binary subspaces, once, by canonical extension of actual sets."""
    def visit(gens, elements, lower):
        yield tuple(gens)
        available = set(range(lower, 1 << n)) - elements
        while available:
            v = min(available)
            coset = {v ^ x for x in elements}
            available.difference_update(coset)
            if min(coset) == v:
                yield from visit(gens + [v], elements | coset, v + 1)
    yield from visit([], {0}, 1)


def pairing(a, b, n):
    return sum((((a >> (2*i)) & 1) * ((b >> (2*i+1)) & 1)
                + ((a >> (2*i+1)) & 1) * ((b >> (2*i)) & 1))
               for i in range(n)) % 2


def full_center_actions(data, n):
    code = data["glue_code"]
    out, perms = [], []
    for p in data["group_elements"]:
        perm = [p[len(code)+i] - len(code) for i in range(n)]
        matrix = []
        for i in range(n):
            for a in (1, 2):
                j = next(j for j, c in enumerate(code) if (c >> (2*i)) & 3 == a)
                value = (code[p[j]] >> (2*perm[i])) & 3
                matrix.append(value << (2*perm[i]))
        assert all(combine(c, matrix) == code[p[j]] for j, c in enumerate(code))
        out.append(matrix)
        perms.append(perm)
    return out, perms


def fixed_center_representatives(gens, actions, cb, n):
    pivots = {r.bit_length()-1 for r in cb}
    free = [j for j in range(2*n) if j not in pivots]
    quotient = lambda x: sum(((reduce_vector(x, cb) >> j) & 1) << i for i, j in enumerate(free))
    matrices = [[quotient(actions[g][j]) for j in free] for g in gens]
    return [combine(x, [1 << j for j in free]) for x in fixed_space(matrices, len(free))]


def orbit_square_map(gens, actions, perms, n):
    """Transport two central labels from each orbit representative.

    Stabilizer consistency is imposed separately, so a chosen transport
    path makes no assumption about trivial diagram monodromy.
    """
    orbits = orbit_masks(gens, perms, n)
    phi = []
    for orbit in orbits:
        start = (orbit & -orbit).bit_length()-1
        transport = {start: [1 << (2*start), 2 << (2*start)]}
        queue = [start]
        while queue:
            i = queue.pop()
            for g in gens:
                j = perms[g][i]
                if j not in transport:
                    transport[j] = [combine(v, actions[g]) for v in transport[i]]
                    queue.append(j)
        assert set(transport) == {i for i in range(n) if (orbit >> i) & 1}
        phi += [sum(v[a] for v in transport.values()) for a in (0, 1)]
    return orbits, phi


def square_constraints(gens, actions, cb, phi, n):
    checks = [sum(((c & v).bit_count() % 2) << i for i, v in enumerate(phi))
              for c in nullspace(cb, 2*n)]
    for g in gens:
        changes = [combine(v, actions[g]) ^ v for v in phi]
        checks += [sum(((v >> j) & 1) << i for i, v in enumerate(changes)) for j in range(2*n)]
    return basis(checks)


def dominating_d4_profiles():
    """Certify that four profiles dominate every local projective cover.

    For each nonzero central character: diagonal type has half polar
    rank 0 for one character and 3 for the other two; Pauli type has
    half polar rank 1 for all three. All dominating forms are plus.
    """
    profiles = [(6, tuple(0 if a in (0, zero) else 3 for a in range(4))) for zero in (1, 2, 3)]
    profiles += [(5, (0, 1, 1, 1))]
    models = json.loads((ROOT / "results/d4_triality.json").read_text())["models"]
    witnesses = []
    for m in models:
        # central bits are (Qs,Qv); character 3 gives Qc.
        local = [None, m["quadratic_profiles"][1], m["quadratic_profiles"][0], m["quadratic_profiles"][2]]
        candidates = [j for j, (r, costs) in enumerate(profiles)
                      if r >= m["projective_rank"] and all(
                          r-costs[a] >= m["projective_rank"]-local[a]["polar_rank"]//2
                          for a in (1, 2, 3))]
        assert candidates
        witnesses.append({"kind": m["kind"], "half_polar_rank": m["half_polar_rank"],
                          "dominating_profile": candidates[0]})
    return profiles, witnesses


def best_scalar_bound(checks, o, profiles, profile_arrays):
    words = span(checks)
    ranks, costs = profile_arrays
    maxima = np.zeros(len(ranks), dtype=np.int16)
    for word in words:
        total = sum((costs[i, :, (word >> (2*i)) & 3] for i in range(o)), np.zeros(len(ranks), dtype=np.int16))
        maxima = np.maximum(maxima, total)
    bounds = ranks - maxima
    index = int(bounds.argmax())
    return int(bounds[index]), index


def analyze_d4():
    data = json.loads((ROOT / "results/D4_6_outer_bound.json").read_text())
    cb = basis(data["glue_basis"])
    actions, perms = full_center_actions(data, 6)
    profiles, domination = dominating_d4_profiles()
    arrays, bound_cache = {}, {}
    records = []
    for count, row in enumerate(data["subgroups"]):
        if row["rank"] == 0:
            records.append({"rank": 0, "generator_indices": [], "total_rank_upper_bound": 15,
                            "rank16_excluded_for_this_image": True, "source": "Established connected bound"})
            continue
        gens = row["generator_indices"]
        center = fixed_center_representatives(gens, actions, cb, 6)
        assert len(center) == row["center_fixed_dimension"]
        orbits, phi = orbit_square_map(gens, actions, perms, 6)
        checks = square_constraints(gens, actions, cb, phi, 6)
        o = len(orbits)
        if o not in arrays:
            choices = list(product(range(4), repeat=o))
            ranks = np.array([sum(profiles[j][0] for j in choice) for choice in choices], dtype=np.int16)
            costs = np.array([[profiles[choice[i]][1] for choice in choices] for i in range(o)], dtype=np.int16)
            arrays[o] = (ranks, costs)
        alternatives = []
        for sub in subspaces(len(center)):
            kb = [combine(x, center) for x in sub]
            new = basis(list(checks) + [sum(pairing(k, v, 6) << i for i, v in enumerate(phi)) for k in kb])
            key = (o, new)
            if key not in bound_cache:
                bound_cache[key] = best_scalar_bound(new, o, profiles, arrays[o])
            p, profile_index = bound_cache[key]
            upper = row["rank"] + min(15, len(kb) + p)
            alternatives.append({"central_rank": len(kb), "central_representatives": kb,
                                 "square_constraint_basis": list(new), "adjoint_rank_bound": p,
                                 "maximizing_profile_index": profile_index, "total_rank_bound": upper})
        upper = max(a["total_rank_bound"] for a in alternatives)
        records.append({"rank": row["rank"], "generator_indices": gens,
                        "orbit_sizes": row["orbit_sizes"], "fixed_center_representatives": center,
                        "orbit_square_map": phi, "base_square_constraint_basis": list(checks),
                        "total_rank_upper_bound": upper, "rank16_excluded_for_this_image": upper <= 15,
                        "central_subspaces_checked": len(alternatives), "alternatives": alternatives})
        print(json.dumps({"image": count, "rank": row["rank"], "orbits": row["orbit_sizes"],
                          "upper": upper}), flush=True)
    out = {"lattice": "D4^6", "method": "central-valued square/commutator forms and fixed central anomaly derivatives",
           "all_local_projective_covers_dominated": domination,
           "dominating_profiles": profiles, "component_images": len(records),
           "excluded_images": sum(r["rank16_excluded_for_this_image"] for r in records),
           "full_group_upper_bound": max(r["total_rank_upper_bound"] for r in records),
           "verdict": "EXCLUDED" if all(r["rank16_excluded_for_this_image"] for r in records) else "OPEN",
           "profiles": [dict(rank=k[0], orbit_sizes=k[1], upper_bound=k[2], count=v) for k, v in sorted(Counter(
               (r["rank"], tuple(r.get("orbit_sizes", [1]*6)), r["total_rank_upper_bound"]) for r in records).items())],
           "subgroups": records}
    (ROOT / "results/D4_6_uniform_bound.json").write_text(json.dumps(out, indent=2) + "\n")
    print(json.dumps({k: v for k, v in out.items() if k not in ("subgroups", "dominating_profiles")}, indent=2))


if __name__ == "__main__":
    assert os.environ.get("CONDA_DEFAULT_ENV") == "instrMCPdev"
    analyze_d4()
