"""Verify the tetrad neighbor and the remaining connected A1^24 constraint."""
import sys
sys.dont_write_bytecode = True
from collections import Counter, defaultdict
from itertools import combinations
import json
from pathlib import Path
from binary import basis, combine, nullspace, span

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / "K1/pydeps"))
from mmgroup import mat24


def main():
    cb = [int(mat24.gcode_to_vect(1 << i)) for i in range(12)]
    tetrad = 15
    assert mat24.vect_to_cocode(tetrad) != 0
    functional = sum(((tetrad & c).bit_count() % 2) << i for i, c in enumerate(cb))
    kernel = [combine(v, cb) for v in nullspace([functional], 12)]
    neighbor_basis = basis(kernel + [tetrad])
    assert len(neighbor_basis) == 12
    neighbor = span(neighbor_basis)
    weights = Counter(w.bit_count() for w in neighbor)
    assert all(w % 4 == 0 for w in weights)
    tetrads = [w for w in neighbor if w.bit_count() == 4]
    assert len(tetrads) == 6 and all(not (a & b) for a, b in combinations(tetrads, 2))
    assert sum(tetrads) == (1 << 24) - 1
    # All 10,626 tetrads, without using Mathieu transitivity as a shortcut.
    incident = defaultdict(list)
    for octad in (w for w in span(cb) if w.bit_count() == 8):
        positions = [i for i in range(24) if (octad >> i) & 1]
        for four in combinations(positions, 4):
            t = sum(1 << i for i in four)
            incident[t].append(octad ^ t)
    assert len(incident) == 10626
    for t, others in incident.items():
        assert len(others) == 5
        sextet = [t] + others
        assert all(not (a & b) for a, b in combinations(sextet, 2))
        assert sum(sextet) == (1 << 24) - 1
    # Exhaust all subspaces whose nonzero even cocodes have minimum weight 2.
    weight2 = {int(mat24.vect_to_cocode((1 << i) | (1 << j))) for i in range(24) for j in range(i)}
    assert len(weight2) == 276
    planes = {tuple(sorted((a, b, a ^ b))) for a, b in combinations(sorted(weight2), 2) if a ^ b in weight2}
    assert len(planes) == 2024
    rank3 = set()
    for plane in planes:
        for c in weight2 - set(plane):
            coset = {c} | {c ^ a for a in plane}
            if coset <= weight2:
                rank3.add(tuple(sorted(set(plane) | coset)))
    assert not rank3
    all_weights = Counter(int(mat24.cocode_weight(x)) for x in range(4096))
    assert all_weights == {0: 1, 1: 24, 2: 276, 3: 2024, 4: 1771}
    minimum = {}
    for k in range(5):
        for positions in combinations(range(24), k):
            word = sum(1 << i for i in positions)
            syndrome = int(mat24.vect_to_cocode(word))
            minimum.setdefault(syndrome, k)
    assert len(minimum) == 4096
    assert all(minimum[x] == int(mat24.cocode_weight(x)) for x in range(4096))
    out = {"global_A1_24_verdict": "OPEN",
           "connected_family_excluded": "All anomaly-free inner elementary groups with central intersection rank at least 3; also any group extendible by central anomaly translations to that family.",
           "proof": "Such a center contains a weight-4 cocode. Its inner shift orbifold has root system D4^6; the transported action remains connected, where the K5 bound is 15.",
           "tetrad_representative": tetrad, "neighbor_code_basis": list(neighbor_basis),
           "neighbor_code_weight_enumerator": dict(sorted(weights.items())), "six_disjoint_tetrads": tetrads,
           "neighbor_root_system": "D4^6", "neighbor_root_count": 144,
           "tetrad_neighbor_sextets_exhausted": len(incident), "minimum_cocode_weights_independently_checked": len(minimum),
           "even_cocode_weight2_subspaces_by_rank": {0: 1, 1: 276, 2: 2024, 3: 0},
           "remaining_rank16_connected_constraints": {"center_rank_at_most": 2, "adjoint_image_rank_at_least": 14,
               "span_of_one_and_supports_dimension_at_least": 10},
           "caveat": "The remaining adjoint quaternion-support embeddings are not exhaustively classified."}
    (ROOT / "results/a1_inner_reduction.json").write_text(json.dumps(out, indent=2) + "\n")
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
