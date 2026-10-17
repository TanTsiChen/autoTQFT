"""Transport central tetrads through the uniform D4^6 image bounds."""
import sys
sys.dont_write_bytecode = True
from collections import Counter, defaultdict
from itertools import combinations
import json
import os
from pathlib import Path
from binary import basis, span
from component_signature import action_signature, elementary_group

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / "K1/pydeps"))
from mmgroup import mat24


def maximum_allowed_subspace(allowed):
    """Exact maximum; the admissibility condition is closed under subspaces."""
    if not allowed:
        return 0
    if len(allowed)+1 == 1 << len(basis(allowed)):
        return len(basis(allowed))
    best = 0
    def visit(elements, candidates, rank):
        nonlocal best
        best = max(best, rank)
        if rank + (len(candidates)+1).bit_length()-1 <= best:
            return
        while candidates:
            v = min(candidates)
            coset = {v ^ x for x in elements}
            candidates -= coset
            if min(coset) != v:
                continue
            extended = elements | coset
            remaining = {w for w in candidates if all(w ^ x in allowed for x in extended)}
            visit(extended, remaining, rank+1)
    visit({0}, set(allowed), 0)
    return best


def main(d4_file="D4_6_uniform_bound.json", output_file="A1_24_uniform_neighbors.json", exact_actions=False):
    assert os.environ.get("CONDA_DEFAULT_ENV") == "instrMCPdev"
    raw = json.loads((ROOT / "results/mathieu_sylow.json").read_text())
    old = json.loads((ROOT / "results/a1_outer_bound.json").read_text())
    d4 = json.loads((ROOT / "results" / d4_file).read_text())
    bounds = {}
    for r in d4["profiles"]:
        key = (r["rank"], tuple(r["orbit_sizes"]))
        bounds[key] = max(bounds.get(key, 0), r["upper_bound"])
    exact_bounds = {}
    if exact_actions:
        d4raw = json.loads((ROOT / "results/D4_6_outer_bound.json").read_text())
        size = len(d4raw["glue_code"])
        d4perms = [[p[size+i]-size for i in range(6)] for p in d4raw["group_elements"]]
        for r in d4["subgroups"]:
            group = elementary_group([d4perms[g] for g in r["generator_indices"]], 6)
            key = action_signature(tuple(sorted(group)))
            exact_bounds[key] = max(exact_bounds.get(key, 0), r["total_rank_upper_bound"])
    sextets = defaultdict(list)
    for four in combinations(range(24), 4):
        w = sum(1 << i for i in four)
        sextets[int(mat24.vect_to_cocode(w))].append(w)
    assert len(sextets) == 1771
    for sextet in sextets.values():
        sextet.sort()
        assert len(sextet) == 6 and sum(sextet) == (1 << 24)-1
        assert all(not (a & b) for a, b in combinations(sextet, 2))
    even = {x for x in range(4096) if mat24.cocode_weight(x) % 2 == 0}
    fixed = {g: {x for x in even if mat24.op_cocode_perm(x, p) == x}
             for g, p in enumerate(raw["permutations"]) if raw["orders"][g] == 2}
    permutations, maxima, rows = {}, {}, []
    for index, record in enumerate(old["subgroups"]):
        gens = record["generator_indices"]
        fixed_center = even.copy()
        for g in gens:
            fixed_center &= fixed[g]
        assert len(fixed_center) == 1 << record["even_center_fixed_dimension"]
        forbidden, neighbor_bounds = [], []
        for d in sorted(fixed_center & sextets.keys()):
            sextet = sextets[d]
            ps = []
            for g in gens:
                if (g, d) not in permutations:
                    p = raw["permutations"][g]
                    images = [sum(1 << p[i] for i in range(24) if (w >> i) & 1) for w in sextet]
                    permutations[g, d] = tuple(sextet.index(w) for w in images)
                ps.append(permutations[g, d])
            group = {tuple(range(6))}
            for p in ps:
                group |= {tuple(p[q[i]] for i in range(6)) for q in list(group)}
            b = len(group).bit_length()-1
            assert len(group) == 1 << b
            remaining, sizes = set(range(6)), []
            while remaining:
                i = min(remaining)
                orbit = {p[i] for p in group}
                remaining -= orbit
                sizes.append(len(orbit))
            sizes.sort()
            upper = (exact_bounds[action_signature(tuple(sorted(group)))] if exact_actions
                     else bounds[b, tuple(sizes)])
            neighbor_bounds.append({"central_cocode": d, "component_rank": b,
                                    "orbit_sizes": sizes, "rank_bound": upper})
            if upper <= 15:
                forbidden.append(d)
        allowed = fixed_center - set(forbidden) - {0}
        key = tuple(sorted(allowed))
        if key not in maxima:
            # For the trivial component image this exact Golay fact was
            # independently verified by a1_inner_reduction.py.
            maxima[key] = 2 if not gens else maximum_allowed_subspace(allowed)
        k_bound = maxima[key]
        improved = min(record["total_rank_upper_bound"], record["rank"]+k_bound+record["adjoint_kernel_upper_bound"])
        # If a tetrad occurs at all, transport supplies the recorded D4
        # bound; if no tetrad occurs, the central rank is at most two.
        if neighbor_bounds:
            fallback = record["rank"]+min(2, record["even_center_fixed_dimension"])+record["adjoint_kernel_upper_bound"]
            improved = min(improved, max(fallback, max(r["rank_bound"] for r in neighbor_bounds)))
        upper = min(record["total_rank_upper_bound"], max(15, improved)) if forbidden else improved
        rows.append({"rank": record["rank"], "generator_indices": gens,
                     "orbit_sizes": record["orbit_sizes"], "fixed_even_center_dimension": record["even_center_fixed_dimension"],
                     "forbidden_tetrad_cocodes": forbidden,
                     "central_rank_without_forbidden_tetrads": k_bound,
                     "neighbor_bounds": neighbor_bounds, "total_rank_upper_bound": upper,
                     "rank16_excluded_for_this_image": upper <= 15})
        if index % 1000 == 0:
            print(json.dumps({"images_processed": index+1}), flush=True)
    out = {"lattice": "A1^24", "verdict": "OPEN", "component_images": len(rows),
           "excluded_component_images": sum(r["rank16_excluded_for_this_image"] for r in rows),
           "unresolved_component_images": sum(not r["rank16_excluded_for_this_image"] for r in rows),
           "central_tetrad_sextets": len(sextets), "maximum_subspace_problems": len(maxima),
           "profiles": [dict(rank=k[0], upper_bound=k[1], count=v) for k, v in sorted(Counter(
               (r["rank"], r["total_rank_upper_bound"]) for r in rows).items())],
           "subgroups": rows}
    out["D4_component_action_matched_up_to_conjugacy"] = exact_actions
    (ROOT / "results" / output_file).write_text(json.dumps(out, indent=2)+"\n")
    print(json.dumps({k: v for k, v in out.items() if k != "subgroups"}, indent=2))


if __name__ == "__main__":
    main()
