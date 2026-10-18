"""Certify the elementary d=4 phase obstruction, without a lattice census.

The seven cases overenumerate discriminant BILINEAR forms: finite quadratic
refinements, positive lattices, and all remaining phase equations can only
remove cases. Each failed linear system has an explicit XOR contradiction.
See K11_REPORT.tex, round eight, for the universal lattice-to-finite reduction.
"""
from collections import Counter
from functools import reduce
from itertools import permutations, product
from pathlib import Path
import json
import sys

from lattice_exact import all_subspaces, binary_basis, binary_kernel, binary_span

ROOT = Path(__file__).resolve().parents[1]
CONFIGURATIONS = [
    ((1,)*8, ()), ((2,)+(1,)*6, ()), ((2,)+(1,)*6, (0,)),
    ((3,)+(1,)*5, ()), ((2, 2)+(1,)*4, ()),
    ((2, 2)+(1,)*4, (0,)), ((2, 2)+(1,)*4, (0, 1)),
]


def permute(word, permutation):
    return sum(((word >> i) & 1) << j for i, j in enumerate(permutation))


def discriminant_glues(lengths, alternating):
    pairing = list(range(8))
    starts, offset = [], 0
    for i, a in enumerate(lengths):
        starts.append(offset)
        if i in alternating:
            assert a == 2
            pairing[offset], pairing[offset+1] = offset+1, offset
        offset += a
    assert offset == 8
    parity = sum(1 << i for i, j in enumerate(pairing) if i == j)
    characteristic = permute(parity, pairing)
    # Every maximal bilinear-isotropic space contains the characteristic.
    level = {binary_basis([characteristic])}
    eligible = [v for v in range(1, 256) if (parity & v).bit_count() % 2 == 0]
    for _ in range(3):
        following = set()
        for H in level:
            words = set(binary_span(H))
            for v in eligible:
                if v not in words and all((permute(v, pairing) & w).bit_count() % 2 == 0 for w in H):
                    following.add(binary_basis((*H, v)))
        level = following
    assert len(level) == 135
    masks = [((1 << a)-1) << start for a, start in zip(lengths, starts)]
    saturated = {H for H in level if all(
        not any(v and v & ~mask == 0 for v in binary_span(H)) for mask in masks)}
    return saturated, masks, parity, starts, pairing


def block_permutations(lengths, alternating, starts):
    keys = sorted(set((a, i in alternating) for i, a in enumerate(lengths)))
    classes = [[i for i, a in enumerate(lengths) if (a, i in alternating) == key] for key in keys]
    output = []
    for orders in product(*(list(permutations(indices)) for indices in classes)):
        block = list(range(len(lengths)))
        for indices, order in zip(classes, orders):
            for i, j in zip(indices, order):
                block[i] = j
        coordinates = [0]*8
        for i, j in enumerate(block):
            for k in range(lengths[i]):
                coordinates[starts[i]+k] = starts[j]+k
        output.append((tuple(block), tuple(coordinates)))
    return output


def phase_equations(B, Z, masks, parity):
    """Bit 0 is RHS; bits 1,...,8b are the unknown linear phase restrictions."""
    annihilator = binary_kernel(Z, 8)
    negative = [sum(mask for i, mask in enumerate(masks) if b >> i & 1) for b in B]
    rows = []
    for j, mask in enumerate(negative):
        for v in annihilator:
            rows.append(((v & ~mask) << (8*j+1)) | ((v & mask & parity).bit_count() & 1))
    for j, mask in enumerate(negative):
        for k in range(j):
            for v in annihilator:
                rows.append(((v & negative[k]) << (8*j+1)) | ((v & mask) << (8*k+1)))
    return rows


def contradiction(rows):
    pivots = {}
    for index, row in enumerate(rows):
        dependency = 1 << index
        while row > 1:
            pivot = row.bit_length()-1
            if pivot not in pivots:
                pivots[pivot] = row, dependency
                break
            other, relation = pivots[pivot]
            row ^= other
            dependency ^= relation
        if row == 1:
            assert reduce(int.__xor__, (v for i, v in enumerate(rows) if dependency >> i & 1), 0) == 1
            return dependency
    raise AssertionError("A necessary phase system survived: do not claim exclusion")


def shift_examples():
    import sympy as sp
    templates = json.loads((ROOT / "results/round7/component_templates.json").read_text())
    models = [("round7:"+name, sp.Matrix(record["gram"])) for name, record in templates.items() if record["rank"] <= 8]
    E8 = sp.Matrix(json.loads((ROOT / "results/E8_1.json").read_text())["gram"])
    models += [("E7", E8[:7, :7]), ("E8", E8), ("E8_scaled_by_2", 2*E8)]
    records = []
    for name, G in models:
        n, inverse = G.rows, G.inv()
        determinant = int(G.det())
        a = determinant.bit_length()-1
        assert determinant == 2**a and all((2*x).q == 1 for x in inverse)
        epsilon = int(any(inverse[j, j].q != 1 for j in range(n)))
        types = Counter()
        for bits in range(1 << n):
            b = sp.Matrix([bits >> j & 1 for j in range(n)])
            w = inverse*b
            if any((w[j]+inverse[j, j]).q != 1 for j in range(n)):
                continue
            value = (2*(b.T*inverse*b)[0]-n)/4
            assert value.q == 1
            types[int(value) % 2] += 1
        expected = 1 if n == a else 2**(n-a-1)+2**((n-a)//2-1)
        assert sum(types.values()) == 2**(n-a) and types[0] == expected
        assert types[0]-types[1] == 2**((n-a)//2)
        records.append({"name": name, "gram": [list(map(int, G.row(j))) for j in range(n)],
            "rank": n, "a": a, "epsilon": epsilon,
            "square_compatible_fixed_characters": sum(types.values()),
            "type_zero_fixed_characters": types[0], "type_one_fixed_characters": types[1]})
    return records


def higher_glue_boundary():
    lengths, ranks = [1, 1, 2, 2, 2, 2], [1, 7, 4, 4, 8, 8]
    H = binary_basis([3, 20, 40, 320, 640])
    masks, offset = [], 0
    for a in lengths:
        masks.append(((1 << a)-1) << offset)
        offset += a
    parity = 3
    tables = [[0, 1], [0, 3], [0, 2, 2, 2], [0, 2, 2, 2], [0, 0, 0, 2], [0, 0, 0, 2]]
    def quadratic(v):
        offset, value = 0, 0
        for a, table in zip(lengths, tables):
            value += table[(v >> offset) & ((1 << a)-1)]
            offset += a
        return value % 4
    H_words = set(binary_span(H))
    assert len(H_words) == 32 and all(quadratic(v) == 0 for v in H_words)
    assert not any(v and v & mask == v for v in H_words for mask in masks)
    q_values = []
    for b in range(64):
        sign = sum(mask for j, mask in enumerate(masks) if b >> j & 1)
        t = (2 if b & 1 else 0) ^ (1 if b & 2 else 0)
        q = (t & ~sign) ^ (parity & sign)
        assert all((q & v).bit_count() % 2 == 0 for v in H_words)
        q_values.append(q)
    Z = binary_basis([parity, *q_values])
    assert Z == (3,)
    fixed = [v for v in H_words if all(v & mask in H_words for mask in masks)]
    assert fixed == [0]
    return {"c": 32, "b": 6, "d": 5, "triples": [[n, a, int(i < 2)] for i, (n, a) in enumerate(zip(ranks, lengths))],
        "lattice": "E8 orthogonal E8 orthogonal D16+",
        "character_lattices": ["A1", "E7", "D4", "D4", "D8", "D8"],
        "H_basis": list(H), "discriminant_q_numerators_mod4": tables,
        "radical_phase_functionals_on_image_generators": [2, 1, 0, 0, 0, 0],
        "parity_functional": parity, "Z_basis": list(Z), "fixed_glue_dimension": 0,
        "radical_bound_on_r": 21, "full_action_or_KILL": False,
        "separate_exclusion": "strict-slack peeling of the rank-16 unimodular summand with image rank two"}


def main():
    assert Path(sys.prefix).name == "instrMCPdev"
    configurations, total_systems, total_cases, total_labelled = [], 0, 0, 0
    for lengths, alternating in CONFIGURATIONS:
        glues, masks, parity, starts, pairing = discriminant_glues(lengths, alternating)
        glue_count = len(glues)
        permutations_ = block_permutations(lengths, alternating, starts)
        representatives = []
        remaining = set(glues)
        while remaining:
            H = min(remaining)
            orbit = {binary_basis(permute(v, p) for v in H) for _, p in permutations_}
            assert orbit <= glues
            remaining -= orbit
            automorphisms = [p for p, q in permutations_ if binary_basis(permute(v, q) for v in H) == H]
            representatives.append((H, automorphisms, len(orbit)))
        h = len(lengths)
        relations = {d: set() for d in range(h-6+1)}
        for C in all_subspaces(h):
            if len(C) in relations and not any(v.bit_count() == 2 for v in binary_span(C)):
                relations[len(C)].add(C)
        counts, records = Counter(), []
        for H, automorphisms, glue_orbit in representatives:
            H_words = set(binary_span(H))
            H_ann = binary_basis(binary_kernel(H, 8))
            candidates = {z: [] for z in (1, 2, 3)}
            for U in all_subspaces(4):
                if len(U) not in candidates:
                    continue
                Z = binary_basis(reduce(int.__xor__, (H_ann[j] for j in range(4) if v >> j & 1), 0) for v in U)
                if parity in binary_span(Z):
                    candidates[len(Z)].append(Z)
            for codimension, templates in relations.items():
                remaining_relations = set(templates)
                while remaining_relations:
                    C = min(remaining_relations)
                    orbit = {binary_basis(permute(v, p) for v in C) for p in automorphisms}
                    assert orbit <= templates
                    remaining_relations -= orbit
                    B = binary_basis(binary_kernel(C, h))
                    b = len(B)
                    negative = [sum(mask for i, mask in enumerate(masks) if v >> i & 1) for v in B]
                    fixed_glue = binary_basis(v for v in H_words if all(v & mask in H_words for mask in negative))
                    assert fixed_glue == ()
                    # r>=21 and k<=16-dim Z+dim H_B would require dim Z<=b-5.
                    maximum_z = b-5
                    exclusions = []
                    for Z in candidates[maximum_z]:
                        rows = phase_equations(B, Z, masks, parity)
                        dependency = contradiction(rows)
                        exclusions.append({"Z_basis": list(Z), "equations": len(rows),
                                           "xor_contradiction": hex(dependency)})
                    weight = glue_orbit*len(orbit)
                    counts[b] += weight
                    records.append({"H_basis": list(H), "B_basis": list(B),
                        "image_relation_basis": list(C), "glue_orbit_size": glue_orbit,
                        "image_orbit_size": len(orbit), "fixed_glue_basis": [],
                        "maximum_Z_dimension_for_a_violation": maximum_z,
                        "excluded_Z_spaces": exclusions})
                    total_systems += len(exclusions)
        count = sum(counts.values())
        total_cases += len(records)
        total_labelled += count
        configurations.append({"lengths": list(lengths), "alternating_blocks": list(alternating),
            "bilinear_pairing_permutation": pairing, "parity_functional": parity,
            "maximal_bilinear_isotropic_spaces_before_saturation": 135,
            "saturated_glues": glue_count, "glue_orbits": len(representatives),
            "image_counts_by_rank": {b: len(relations[h-b]) for b in range(6, h+1)},
            "labelled_counts_by_image_rank": dict(sorted(counts.items())),
            "representative_cases": len(records), "records": records})
        print(json.dumps({k: v for k, v in configurations[-1].items() if k != "records"}), flush=True)
    assert total_cases == 266 and total_labelled == 1074339
    result = {"status": "passed", "python": sys.executable,
        "scope": "all elementary d=4 bilinear discriminant data with no unimodular components and b>=6",
        "quadratic_refinements_overenumerated": True, "positive_lattices_classified": False,
        "configurations": configurations, "representative_cases": total_cases,
        "labelled_cases": total_labelled, "inconsistent_linear_systems": total_systems,
        "phase_compatible_violations": 0,
        "proved_bound_without_unimodular_components": "r <= c/2+4 for b>=6",
        "proved_glue_generator_range_with_low_charge_inputs": "d <= 4",
        "rank32_remaining_glue_generator_rank": "d >= 5",
        "rank32_settled": False, "KILL": False,
        "shift_space_examples": shift_examples(), "higher_glue_boundary_example": higher_glue_boundary()}
    (ROOT / "results/round8_elementary.json").write_text(json.dumps(result, indent=2)+"\n")
    print(json.dumps({k: v for k, v in result.items() if k not in ["configurations", "shift_space_examples", "higher_glue_boundary_example"]}, indent=2))


if __name__ == "__main__":
    main()
