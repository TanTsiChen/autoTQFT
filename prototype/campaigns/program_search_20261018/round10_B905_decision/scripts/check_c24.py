"""Exact finite quotient checks for the c=24 continuation.

Run with conda environment instrMCPdev. No network is needed: the ATLAS
generators are archived in results/literature/atlas_2m12_g{1,2}.html.
This exhausts elementary subgroups in ONE Sylow subgroup of 2.M12, not
elementary subgroups of the Monster or of the connected Niemeier groups.
"""
from collections import Counter
import hashlib
import json
from pathlib import Path
import re

import sympy
from sympy.combinatorics import Permutation, PermutationGroup
from sympy.core.random import seed

ROOT = Path(__file__).resolve().parents[1]


def read_atlas_generator(path):
    raw = path.read_text(encoding="ascii").strip()
    # Parse permutation cycles only; never execute downloaded GAP code.
    assert re.fullmatch(r"b[12]1\s*:=\s*(?:\([\d,]+\))+;", raw)
    cycles = [[int(x) - 1 for x in body.split(",")]
              for body in re.findall(r"\(([\d,]+)\)", raw)]
    return Permutation(cycles, size=24)


def elementary_subgroups(elements, identity):
    involutions = [g for g in elements if g != identity and g * g == identity]
    level = {frozenset([identity])}
    while level:
        yield level
        next_level = set()
        for subgroup in level:
            for x in involutions:
                if x not in subgroup and all(x * y == y * x for y in subgroup):
                    next_level.add(subgroup | frozenset(x * y for y in subgroup))
        level = next_level


def double_mathieu():
    paths = [ROOT / f"results/literature/atlas_2m12_g{i}.html" for i in (1, 2)]
    generators = [read_atlas_generator(path) for path in paths]
    group = PermutationGroup(generators)
    assert group.order() == 190080
    # The random seed selects a Sylow subgroup; its order certifies that it
    # is Sylow independently of the random choices or SymPy version.
    seed(905)
    sylow = group.sylow_subgroup(2)
    assert sylow.order() == 128 and group.order() // sylow.order() % 2 == 1
    assert all(group.contains(g) for g in sylow.generators)
    elements = list(sylow.generate_schreier_sims())
    identity = Permutation(list(range(24)))
    center = [x for x in elements if all(x * g == g * x for g in generators)]
    assert len(center) == 2
    z = next(x for x in center if x != identity)
    assert z * z == identity
    blocks = sorted(tuple(sorted(v)) for v in PermutationGroup(z).orbits())
    assert len(blocks) == 12 and all(len(v) == 2 for v in blocks)
    block_index = {point: i for i, block in enumerate(blocks) for point in block}

    def on_blocks(x):
        perm = [block_index[x(block[0])] for block in blocks]
        assert all(block_index[x(v)] == perm[i]
                   for i, block in enumerate(blocks) for v in block)
        return Permutation(perm)

    quotient = PermutationGroup([on_blocks(g) for g in generators])
    assert quotient.order() == 95040
    stabilizer = quotient
    orbit_lengths = []
    for point in range(5):
        orbit_lengths.append(len(stabilizer.orbit(point)))
        stabilizer = stabilizer.stabilizer(point)
    assert orbit_lengths == [12, 11, 10, 9, 8] and stabilizer.order() == 1
    rows, counts = Counter(), []
    for rank, level in enumerate(elementary_subgroups(elements, identity)):
        counts.append(len(level))
        for subgroup in level:
            assert len(subgroup) == 2 ** rank
            image = PermutationGroup([on_blocks(x) for x in subgroup])
            image_rank = int(image.order()).bit_length() - 1
            assert image.order() == 2 ** image_rank
            assert rank - image_rank in (0, 1)
            sizes = tuple(sorted(len(v) for v in image.orbits()))
            assert sum(sizes) == 12
            fixed = sizes.count(1)
            nonsingleton = sum(size > 1 for size in sizes)
            # For K in the connected SU(3)^12 quotient, at most two
            # independent binary coordinates per nontrivial component orbit;
            # on singleton components the residual quadratic space permits
            # at most fixed independent singular coordinates. See report.
            kernel_bound = fixed + 2 * nonsingleton
            rows[(rank, image_rank, sizes, kernel_bound, rank + kernel_bound)] += 1
    assert counts == [1, 31, 91, 43, 3]
    records = [{"outer_rank": q, "permutation_rank": p,
                "component_orbit_sizes": list(sizes),
                "connected_kernel_bound": kb, "total_rank_bound": total,
                "subgroups_in_sylow": number}
               for (q, p, sizes, kb, total), number in sorted(rows.items())]
    maximum = max(row["total_rank_bound"] for row in records)
    assert maximum <= 15
    return {"group_order": int(group.order()), "sylow_order": int(sylow.order()),
            "source_generators_sha256": [hashlib.sha256(p.read_bytes()).hexdigest() for p in paths],
            "sylow_generators_zero_based": [g.array_form for g in sylow.generators],
            "central_involution_zero_based": z.array_form,
            "central_blocks_zero_based": blocks,
            "successive_point_stabilizer_orbit_lengths": orbit_lengths,
            "five_point_stabilizer_order": int(stabilizer.order()),
            "elementary_subgroup_counts_by_rank": counts,
            "ordinary_2_rank": len(counts) - 1,
            "orbit_bound_records": records, "A2_12_anomaly_free_rank_upper_bound": maximum,
            "scope": "Every elementary subgroup is conjugate into a Sylow subgroup; rows are not global conjugacy classes."}


def main():
    data = {"sympy_version": sympy.__version__, "double_M12": double_mathieu(),
            "odd_center_A_type_bounds": [
                {"root_system": "A24", "connected_bound": 12, "outer_2_rank_bound": 1, "total_bound": 13},
                {"root_system": "A12^2", "connected_bound": 12, "outer_2_rank_bound": 1, "total_bound": 13},
                {"root_system": "A8^3", "connected_bound": 12, "outer_2_rank_bound": 2, "total_bound": 14},
                {"root_system": "A6^4", "connected_bound": 12, "outer_2_rank_bound": 1, "total_bound": 13},
                {"root_system": "A4^6", "connected_bound": 12, "outer_2_rank_bound": 3, "total_bound": 15}],
            "A2_12_auxiliary_Griesmer_check": {"binary_dimension": 3, "minimum_distance": 4,
                                             "minimum_length": sum((4 + 2 ** i - 1) // 2 ** i for i in range(3)),
                                             "maximum_number_of_pair_orbits": 6},
            "scope": "Finite quotient arithmetic plus the proved kernel bounds in the report; no global c=24 classification."}
    data["universal_Niemeier_lower_bound"] = {
        "toral_singular_rank": 12, "negation_twisted_weight": "3/2",
        "negation_cyclic_type": 0, "rank_after_adjoining_negation": 13,
        "scope": "Construction proved using the plus-type Gauss sum and conjugacy of torus-twisted negations."}
    for row in data["odd_center_A_type_bounds"]:
        row["lower_bound"] = 13
        row["exact_maximum"] = 13 if row["total_bound"] == 13 else None
    path = ROOT / "results/c24_checks.json"
    path.write_text(json.dumps(data, indent=2) + "\n")
    print(json.dumps({"status": "PASS", "double_M12_2_rank": data["double_M12"]["ordinary_2_rank"],
                      "A2_12_total_rank_bound": data["double_M12"]["A2_12_anomaly_free_rank_upper_bound"],
                      "output": str(path.relative_to(ROOT))}, indent=2))


if __name__ == "__main__":
    main()
