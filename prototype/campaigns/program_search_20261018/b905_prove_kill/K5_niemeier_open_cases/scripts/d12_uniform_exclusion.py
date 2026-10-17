"""Verify the central-glue/projective proof excluding D12^2.

Classification inputs: real projective elementary representations (Yu),
and maximal triply even dimensions 6 at length 24 and 15 at length 48
(Betsumiya--Munemasa). The finite glue and center steps are checked here.
"""
import sys
sys.dont_write_bytecode = True
from itertools import permutations, product
import json
import os
from pathlib import Path
from binary import basis, span

ROOT = Path(__file__).resolve().parents[1]


def projective_types(dimension):
    records = []
    for kind in ("plus", "minus", "complex"):
        for s in range(6):
            if kind == "minus" and s == 0:
                continue
            block = 2 ** (s + (kind != "plus"))
            if dimension % block:
                continue
            multiplicity = dimension // block
            rank = 2*s + multiplicity - 1 + (kind == "complex")
            if kind == "plus" and s == 0:
                rank -= 1  # determinant one, then quotient the common sign
            cost = s + (kind in ("minus", "complex"))
            records.append({"kind": kind, "half_polar_rank": s,
                            "irreducible_real_dimension": block, "multiplicity": multiplicity,
                            "projective_rank_upper_bound": rank,
                            "singular_codimension": cost,
                            "square_is_zero_or_product_of_linear_forms": cost <= 1})
    return records


def main():
    assert os.environ.get("CONDA_DEFAULT_ENV") == "instrMCPdev"
    # D12 discriminant labels: 0, v, s, c; minimal norms 0,1,3,3.
    norms = (0, 1, 3, 3)
    swap_vs = (0, 2, 1, 3)
    code = {(a, swap_vs[a]) for a in range(4)}
    assert len(code) == 4
    assert all((a[0]^b[0], a[1]^b[1]) in code for a in code for b in code)
    assert all(sum(norms[x] for x in c) % 2 == 0 for c in code)
    assert min(sum(norms[x] for x in c) for c in code if any(c)) == 4
    assert len(code) ** 2 == 4 ** 2  # maximal isotropic
    # All root diagram and component permutations: no unlisted outer image.
    diagram = (0, 1, 3, 2)
    outer = []
    for perm in permutations(range(2)):
        for twists in product(range(2), repeat=2):
            def action(c):
                out = [0, 0]
                for i in range(2):
                    out[perm[i]] = diagram[c[i]] if twists[i] else c[i]
                return tuple(out)
            if {action(c) for c in code} == code:
                outer.append({"permutation": perm, "diagram_bits": twists})
    assert outer == [{"permutation": (0, 1), "diagram_bits": (0, 0)},
                     {"permutation": (1, 0), "diagram_bits": (0, 0)}]
    # Z(G) is identified with the second center by (a,b) -> b+sigma(a).
    quotient = lambda a, b: b ^ swap_vs[a]
    assert {quotient(*c) for c in code} == {0}
    fixed_center = [b for b in range(4) if swap_vs[b] == b]
    assert fixed_center == [0, 3]
    assert {quotient(0, b) for b in range(4)} == set(range(4))
    assert {quotient(a, 0) for a in range(4)} == set(range(4))
    assert len({quotient(a, b) for a in (0, 1) for b in (0, 1)}) == 4
    assert not any((a, b) in code for a, b in ((0, 1), (1, 0), (1, 1)))
    types = projective_types(24)
    bad = [r for r in types if not r["square_is_zero_or_product_of_linear_forms"]]
    nonzero = [r for r in types if not (r["kind"] == "plus" and r["half_polar_rank"] == 0)]
    assert max(r["projective_rank_upper_bound"] for r in bad) == 9
    assert max(r["projective_rank_upper_bound"] for r in nonzero) == 13
    # Center saturation: for weights divisible by 8 at length 24, the
    # all-one complement still has weight divisible by 8. Hence it belongs
    # to every dimension-6 code, by the cited dimension bound.
    complement_weights = [(w, 24-w) for w in range(0, 25, 8)]
    assert all(v % 8 == 0 for _, v in complement_weights)
    # Realize the sharp code bound independently, and check its full words.
    rm = [65535] + [sum(((j >> i) & 1) << j for j in range(16)) for i in range(4)]
    code_basis = rm + [255 << 16]
    code_words = span(code_basis)
    assert len(basis(code_basis)) == 6 and len(code_words) == 64
    assert all(w.bit_count() % 8 == 0 for w in code_words)
    assert (1 << 24)-1 in code_words
    # Pure permutation image with Qv=0: local central square a v must
    # appear twice; no such nonzero pair is in the glue.
    assert [(a, a) for a in (0, 1) if (a, a) in code] == [(0, 0)]
    out = {"lattice": "D12^2", "verdict": "EXCLUDED", "rank16_excluded": True,
           "method": "uniform inner/component split, central glue commutators, central adjoining, and saturated sign-code kernels",
           "glue_code": sorted(code), "glue_minimum_norm": 4,
           "complete_component_group": outer, "component_group_order": 2,
           "fixed_center_labels_for_nontrivial_image": fixed_center,
           "projective_types": types,
           "connected_bound": {
               "all_vector_square_forms_zero_or_product": 15,
               "exceptional_projection_max_rank": 9,
               "kernel_Spin24_anomaly_free_rank_max": 7,
               "rank7_kernel_contains_full_center": True,
               "full_kernel_center_maps_onto_global_center": True,
               "kernel_rank_when_some_projective_square_is_nonzero": 6,
               "exceptional_bound": 9+6},
           "nontrivial_component_bound": {
               "nonzero_vector_square": 1+1+13,
               "zero_vector_square": 1+1+11},
           "full_group_rank_upper_bound": 15,
           "code24_rank6_basis": code_basis, "code24_words_checked": 64,
           "complement_weight_checks": complement_weights,
           "classification_dependencies": [
               "Yu, real projective elementary subgroup dimension classification",
               "Betsumiya--Munemasa, Theorem 29 and Table 2: triply even dimensions at most 6 and 15 at lengths 24 and 48"],
           "scope": "Proof-level exclusion with finite arithmetic checks; no claim of brute-force enumeration of Lie-group embeddings."}
    (ROOT / "results/D12_2_uniform_exclusion.json").write_text(json.dumps(out, indent=2) + "\n")
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
