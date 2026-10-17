"""All elementary images in an M24 Sylow, with new support-form bounds.

This excludes the images whose bound is <=15. It explicitly leaves other
images, including the trivial image, unresolved.
"""
import sys
sys.dont_write_bytecode = True
from collections import Counter
import json
import os
from pathlib import Path
import subprocess
import numpy as np
from binary import basis, fixed_space, span

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / "K1/pydeps"))
from mmgroup import mat24


def elementary_subgroups(table, orders):
    involutions = [i for i, o in enumerate(orders) if o == 2]
    commuting = {i: {j for j in involutions if table[i, j] == table[j, i]} for i in involutions}
    def visit(gens, elements, candidates):
        yield gens, elements
        last = gens[-1] if gens else -1
        remaining = {h for h in candidates if h > last and h not in elements}
        while remaining:
            h = min(remaining)
            coset = {int(table[h, x]) for x in elements}
            remaining.difference_update(coset)
            if min(coset) != h:
                continue
            yield from visit(gens + [h], elements | coset, candidates & commuting[h])
    yield from visit([], {0}, set(involutions))


def orbit_masks(gens, permutations, degree=24):
    remaining = set(range(degree))
    masks = []
    while remaining:
        orbit = {min(remaining)}
        queue = list(orbit)
        while queue:
            v = queue.pop()
            for g in gens:
                w = permutations[g][v]
                if w not in orbit:
                    orbit.add(w)
                    queue.append(w)
        remaining -= orbit
        masks.append(sum(1 << i for i in orbit))
    return tuple(sorted(masks))


def export_gap():
    perms = json.loads((ROOT / "inputs/K1_results/mathieu_generators.json").read_text())["permutations_zero_based"]
    text = "mgens := [" + ",".join("PermList(" + str([v + 1 for v in p]) + ")" for p in perms) + "];;\n"
    (ROOT / "results/mathieu_generators.g").write_text(text)
    env = os.environ.copy()
    env["DYLD_LIBRARY_PATH"] = "/opt/homebrew/opt/gmp/lib:/opt/homebrew/opt/readline/lib:" + env["CONDA_PREFIX"] + "/lib"
    command = [str(ROOT.parent / "K1/gap/bin/gap"), "-l", str(ROOT.parent / "K1/gap/share/gap"),
               "-q", "-A", "-T", "scripts/mathieu_export.g"]
    with (ROOT / "results/mathieu_gap.log").open("w") as log:
        subprocess.run(command, cwd=ROOT, env=env, stdout=log, stderr=subprocess.STDOUT, check=True, timeout=120)


def main():
    if not (ROOT / "results/mathieu_sylow.json").exists():
        export_gap()
    data = json.loads((ROOT / "results/mathieu_sylow.json").read_text())
    table = np.array(data["multiplication"], dtype=np.uint16)
    orders = data["orders"]
    perms = data["permutations"]
    assert len(orders) == 1024 and orders[0] == 1
    cb = [int(mat24.gcode_to_vect(1 << i)) for i in range(12)]
    cocode = {i: [int(mat24.op_cocode_perm(1 << j, perms[i])) for j in range(12)]
              for i, o in enumerate(orders) if o == 2}
    parity = sum((int(mat24.cocode_weight(1 << j)) % 2) << j for j in range(12))
    support_cache = {}
    rows = []
    counts = Counter()
    profiles = Counter()
    for gens, elements in elementary_subgroups(table, orders):
        rank = len(gens)
        assert len(elements) == 1 << rank
        orbits = orbit_masks(gens, perms)
        if orbits not in support_cache:
            checks = basis([sum(((c & mask).bit_count() % 2) << j for j, mask in enumerate(orbits)) for c in cb])
            words = span(checks)
            certificate = max(words, key=lambda v: v.bit_count() + v.bit_count() % 2)
            cost = certificate.bit_count() + certificate.bit_count() % 2
            support_cache[orbits] = (2 * len(orbits) - cost, checks, certificate)
        adjoint_bound, check_basis, certificate = support_cache[orbits]
        center = fixed_space([cocode[g] for g in gens], 12)
        even_center = len(center) - int(any((parity & v).bit_count() % 2 for v in center))
        upper = rank + even_center + adjoint_bound
        sizes = tuple(sorted(mask.bit_count() for mask in orbits))
        rows.append({"rank": rank, "generator_indices": gens, "orbit_masks": list(orbits),
                     "orbit_sizes": sizes, "even_center_fixed_dimension": even_center,
                     "support_check_basis": list(check_basis), "strongest_check_word": certificate,
                     "adjoint_kernel_upper_bound": adjoint_bound, "total_rank_upper_bound": upper,
                     "rank16_excluded_for_this_image": upper <= 15})
        counts[rank] += 1
        profiles[(rank, sizes, even_center, adjoint_bound, upper)] += 1
    assert [counts[i] for i in range(7)] == [1, 191, 2091, 3643, 1449, 130, 2]
    rank6 = [r for r in rows if r["rank"] == 6]
    assert len(rank6) == 2 and all(r["total_rank_upper_bound"] <= 15 for r in rank6)
    results = {"scope": "Complete enumeration of elementary B in one full M24 Sylow, with a rigorous upper bound for all E having that image. Bounds above 15 are unresolved, not examples.",
               "global_A1_verdict": "OPEN", "counts_by_rank": dict(sorted(counts.items())),
               "actual_subgroups_in_sylow": len(rows), "excluded_images": sum(r["rank16_excluded_for_this_image"] for r in rows),
               "unresolved_images": sum(not r["rank16_excluded_for_this_image"] for r in rows),
               "rank6_image_bounds": rank6,
               "profiles": [{"rank": r, "orbit_sizes": o, "even_center": c, "adjoint_bound": a,
                              "total_rank_bound": u, "number_of_images": n}
                             for (r, o, c, a, u), n in sorted(profiles.items())],
               "subgroups": rows}
    (ROOT / "results/a1_outer_bound.json").write_text(json.dumps(results, indent=2) + "\n")
    print(json.dumps({k: v for k, v in results.items() if k not in ("profiles", "subgroups", "rank6_image_bounds")}, indent=2))
    print("Rank-six bounds:", [r["total_rank_upper_bound"] for r in rank6])


if __name__ == "__main__":
    main()
