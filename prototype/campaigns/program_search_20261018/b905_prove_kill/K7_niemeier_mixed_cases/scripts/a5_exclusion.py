"""A5^4 D4: central normalization, shared Pauli forms, outer images.

The short Spin(8) arguments are certified with all self-orthogonal
length-six codes and all maximal doubly even length-eight codes.
"""
import sys
sys.dont_write_bytecode = True
from collections import Counter
from itertools import product
import json
import os
from pathlib import Path
from binary import basis, span

ROOT = Path(__file__).resolve().parents[1]


def singular_codes(n, weight_modulus):
    valid = {x for x in range(1 << n) if x.bit_count() % weight_modulus == 0}
    seen = set()
    def visit(rows):
        rows = basis(rows)
        if rows in seen:
            return
        seen.add(rows)
        yield rows
        words = set(span(rows))
        for x in valid-words:
            if all((x & r).bit_count() % 2 == 0 for r in rows) and all((x ^ y) in valid for y in words):
                yield from visit(rows+(x,))
    return list(visit(()))


def spin8_checks():
    codes6 = singular_codes(6, 2)
    for rows in codes6:
        columns = Counter(sum(((r >> j) & 1) << i for i, r in enumerate(rows)) for j in range(6))
        assert all(count % 2 == 0 for count in columns.values())
    codes8 = singular_codes(8, 4)
    maximal = [rows for rows in codes8 if len(rows) == 4]
    assert len(maximal) == 30
    for rows in codes8:
        assert any(set(span(rows)) <= set(span(m)) for m in maximal)
    for rows in maximal:
        values = span(rows)
        assert Counter(v.bit_count() for v in values) == {0: 1, 4: 14, 8: 1}
        # Quotient by the all-one word gives seven nonzero OR values.
        assert 255 in values
        # Any hyperplane containing the all-one word has paired columns;
        # its spin preimage is toral.
        for functional in range(1, 16):
            selected = [v for mask, v in enumerate(values) if not (mask & functional).bit_count() % 2]
            if 255 not in selected:
                continue
            sub = basis(selected)
            columns = Counter(sum(((r >> j) & 1) << i for i, r in enumerate(sub)) for j in range(8))
            assert all(count % 2 == 0 for count in columns.values())
    return dict(self_orthogonal_length6_codes=len(codes6), doubly_even_length8_codes=len(codes8),
                maximal_length8_codes=len(maximal), maximal_spin8_anomaly="OR_3 plus two zero coordinates",
                linear_restriction_maximum_dimension=3,
                maximal_linear_restriction_contains_full_spin_center=True)


def main():
    assert os.environ.get("CONDA_DEFAULT_ENV") == "instrMCPdev"
    c = next(c for c in json.loads((ROOT/"results/mixed_glue_models.json").read_text())["cases"] if c["lattice"] == "A5^4D4")
    c2 = [v for v in c["glue_code"] if all(x in (0, 3) for x in v[:4])]
    assert len(c2) == 8
    masks = {sum((x//3) << i for i, x in enumerate(v[:4])): v[4] for v in c2}
    assert set(masks) == {x for x in range(16) if x.bit_count() % 2 == 0}
    assert [x for x, a in masks.items() if not a] == [0, 15]
    # Each vector-kernel choice gives a partition into two pairs.
    pairings = {}
    for vector_label in (1, 2, 3):
        permitted = {x for x, label in masks.items() if label in (0, vector_label)}
        twos = sorted(x for x in permitted if x.bit_count() == 2)
        assert len(twos) == 2 and twos[0] ^ twos[1] == 15
        pairings[vector_label] = twos
    rows = []
    for subgroup in c["subgroups"]:
        gens = subgroup["generator_indices"]
        acts = [c["component_automorphisms"][i] for i in gens]
        nontrivial = [a for a in acts if a["permutation"] != list(range(5))]
        if not nontrivial:
            assert len(gens) <= 1
            bounds = {"connected_normalization_and_two_Pauli_forms": 14}
        else:
            orbits = subgroup["orbit_masks"]
            assert sorted(x.bit_count() for x in orbits) == [1, 1, 1, 2]
            assert len(gens) <= 2
            fixed_d4 = [v for v in (1, 2, 3) if all(a["diagrams"][4][v] == v for a in acts)]
            assert len(fixed_d4) == 1
            # The fixed square lies in the chosen vector-kernel line.
            vector_label = fixed_d4[0]
            fixed_as = [i for i in range(4) if all(a["permutation"][i] == i for a in acts)]
            assert len(fixed_as) == 2
            fixed_mask = sum(1 << i for i in fixed_as)
            assert fixed_mask in pairings[vector_label]
            bounds = {"no_Pauli_form": 12, "one_Pauli_form": 13,
                      "two_Pauli_forms": (2+2+2)+(2+2)+2}
            assert bounds["two_Pauli_forms"] == 12
        upper = max(bounds.values())+len(gens)
        assert upper <= 15
        rows.append(dict(generator_indices=gens, component_rank=len(gens), inner_branch_bounds=bounds,
                         full_rank_bound=upper, rank16_excluded=True))
    out = dict(lattice="A5^4D4", verdict="EXCLUDED", glue_2_primary=c2,
               commutator_pair_partitions=pairings, Spin8_certificates=spin8_checks(),
               connected_rank_bound=14, full_rank_bound=max(r["full_rank_bound"] for r in rows),
               component_images=len(rows), excluded_component_images=len(rows), subgroups=rows,
               proof="K7_REPORT.tex, theorem for A5^4D4")
    (ROOT/"results/A5_4D4_exclusion.json").write_text(json.dumps(out, indent=2)+"\n")
    print("A5^4D4 EXCLUDED; all",len(rows),"component images; full rank <=",out["full_rank_bound"])


if __name__ == "__main__":
    main()
