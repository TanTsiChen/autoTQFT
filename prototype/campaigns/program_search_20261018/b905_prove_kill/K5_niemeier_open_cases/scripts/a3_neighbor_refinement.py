"""Refine A3^8 central subspaces using their D6^4 neighbor component data."""
import sys
sys.dont_write_bytecode = True
from collections import Counter, defaultdict
from itertools import combinations
import json
import os
from pathlib import Path
from binary import basis, span
from uniform_glue_bounds import reduce_vector

ROOT = Path(__file__).resolve().parents[1]


def main(target_file="D6_4_uniform_bound.json", output_file="A3_8_neighbor_refinement.json"):
    assert os.environ.get("CONDA_DEFAULT_ENV") == "instrMCPdev"
    raw = json.loads((ROOT / "results/A3_8_outer_bound.json").read_text())
    original = json.loads((ROOT / "results/A3_8_uniform_bound.json").read_text())
    target = json.loads((ROOT / "results" / target_file).read_text())
    bounds = {}
    for r in target["subgroups"]:
        key = (r["rank"], tuple(r["orbit_sizes"]))
        bounds[key] = max(bounds.get(key, 0), r["total_rank_upper_bound"])
    hb = basis(original["residue_and_2torsion_code_basis"])
    code = raw["glue_code"]
    duads = defaultdict(list)
    for i, j in combinations(range(8), 2):
        v = (1 << i) | (1 << j)
        duads[reduce_vector(v, hb)].append(v)
    assert len(duads) == 7
    neighbor_records = []
    for cocode, words in sorted(duads.items()):
        assert len(words) == 4 and sum(words) == 255
        assert all(not a & b for a, b in combinations(words, 2))
        d = words[0]
        h = sum(2 << (2*i) for i in range(8) if (d >> i) & 1)
        c0 = [c for c in code if sum(((c >> (2*i)) & 1) for i in range(8) if (d >> i) & 1) % 2 == 0]
        shifted = [sum(((((c >> (2*i)) & 3)+((h >> (2*i)) & 3)) % 4) << (2*i) for i in range(8)) for c in c0]
        new = set(c0+shifted)
        norm4 = lambda c: sum((0, 3, 4, 3)[(c >> (2*i)) & 3] for i in range(8))
        assert len(new) == 256 and all(norm4(c) % 8 == 0 for c in new)
        roots = [c for c in new if norm4(c) == 8]
        assert set(roots) == {sum(2 << (2*i) for i in range(8) if (w >> i) & 1) for w in words}
        neighbor_records.append({"central_cocode": cocode, "duads": sorted(words),
                                 "neighbor_root_system": "D6^4", "new_root_glue_words": sorted(roots),
                                 "root_count": 8*12+4*36})
    permutations = [[p[len(code)+i]-len(code) for i in range(8)] for p in raw["group_elements"]]
    records = []
    for row in original["subgroups"]:
        neighbors = {}
        fixed_center = span(row["fixed_center_representatives"])
        for z in fixed_center:
            z = reduce_vector(z, hb)
            if z not in duads:
                continue
            blocks = sorted(duads[z])
            group = {tuple(range(4))}
            for g in row["generator_indices"]:
                p = permutations[g]
                perm = tuple(blocks.index(sum(1 << p[i] for i in range(8) if (w >> i) & 1)) for w in blocks)
                group |= {tuple(perm[q[i]] for i in range(4)) for q in list(group)}
            rank = len(group).bit_length()-1
            assert len(group) == 1 << rank
            remaining, sizes = set(range(4)), []
            while remaining:
                i = min(remaining)
                orbit = {p[i] for p in group}
                remaining -= orbit
                sizes.append(len(orbit))
            sizes.sort()
            neighbors[z] = {"component_rank": rank, "orbit_sizes": sizes,
                            "rank_bound": bounds[rank, tuple(sizes)]}
        alternatives = []
        for item in row["alternatives"]:
            present = [reduce_vector(z, hb) for z in span(item["central_representatives"])]
            nb = [neighbors[z]["rank_bound"] for z in present if z in neighbors]
            upper = min([item["total_rank_bound"]]+nb)
            alternatives.append({**item, "neighbor_refined_rank_bound": upper})
        upper = max(a["neighbor_refined_rank_bound"] for a in alternatives)
        records.append({**row, "central_neighbors": neighbors, "alternatives": alternatives,
                        "total_rank_upper_bound": upper, "rank16_excluded_for_this_image": upper <= 15})
    out = {**original, "central_neighbor_certificates": neighbor_records, "subgroups": records,
           "excluded_component_images": sum(r["rank16_excluded_for_this_image"] for r in records),
           "full_group_upper_bound": max(r["total_rank_upper_bound"] for r in records),
           "profiles": [dict(rank=k[0], orbit_sizes=k[1], upper_bound=k[2], count=v) for k, v in sorted(Counter(
               (r["rank"], tuple(r["orbit_sizes"]), r["total_rank_upper_bound"]) for r in records).items())]}
    (ROOT / "results" / output_file).write_text(json.dumps(out, indent=2)+"\n")
    print(json.dumps({k: v for k, v in out.items() if k not in ("subgroups", "central_neighbor_certificates")}, indent=2))


if __name__ == "__main__":
    main()
