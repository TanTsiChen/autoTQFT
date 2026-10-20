"""A cubic anomaly and a noncentral kernel inside the actual D9 group.

The fixed-involution phase problems are quadratic.  The complete anomaly
on an elementary group need not be quadratic, even over quotient class 0.
"""
from itertools import combinations
from pathlib import Path
import hashlib
import json
import os

import sympy as sp

from algebra import bits, echelon, pack, parity, quadratic_index, rank

ROOT = Path(__file__).resolve().parents[1]


def main():
    assert Path(os.environ.get("CONDA_PREFIX", "")).name == "instrMCPdev"
    path = ROOT / "results/round6_bw40_d9.json"
    source = json.loads(path.read_text())
    b = sp.Matrix(source["neighbour_basis"])
    gram = b*b.T/8
    polar = [pack(gram[i, :]) for i in range(40)]

    def bil(x, y):
        return sum(((x >> i) & 1)*parity(polar[i] & y) for i in range(40)) % 2

    def quadratic(x):
        vector = sp.Matrix(1, 40, bits(x, 40)) * b
        norm = (vector*vector.T)[0]/8
        assert norm.q == 1 and norm % 2 == 0
        return int(norm/2) % 2

    remaining = [1 << i for i in range(40)]
    hyperbolic_pairs = []
    while remaining:
        candidates = remaining + [x ^ y for x, y in combinations(remaining, 2)]
        u = next((x for x in candidates if not quadratic(x)), None)
        if u is None:
            u = next(x ^ y ^ z for x, y, z in combinations(remaining, 3) if not quadratic(x ^ y ^ z))
        v = next(x for x in remaining if bil(u, x))
        if quadratic(v):
            v ^= u
        assert not quadratic(v) and bil(u, v)
        remaining = echelon(x ^ (u if bil(x, v) else 0) ^ (v if bil(x, u) else 0) for x in remaining)
        hyperbolic_pairs.append([u, v])
    assert len(hyperbolic_pairs) == 20
    flat = [x for pair in hyperbolic_pairs for x in pair]
    assert rank(flat) == 40
    u, v = hyperbolic_pairs[0]
    toral_chars = [pack(sp.Matrix(1, 40, bits(w, 40))*gram) for w in (u, v)]
    samples = []
    for word in range(8):
        toral_word = (u if word & 1 else 0) ^ (v if word & 2 else 0)
        z = (word >> 2) & 1
        anomaly = 0 if z else quadratic(toral_word)
        samples.append({"word": word, "toral_vector": toral_word,
                        "negation": z, "phase_mask": (toral_chars[0] if word & 1 else 0) ^ (toral_chars[1] if word & 2 else 0),
                        "anomaly": anomaly})
    assert sum(r["anomaly"] for r in samples) % 2 == 1
    phase = next(t for t in source["D9_frame_torus"]["torus_phase_generators_eighths"]
                 if any(int(v) % 2 for v in t))
    frame_in_lattice = sp.Matrix(source["frame_basis"])*b.inv()
    assert all(int(x) % 8 in (0, 4) for x in frame_in_lattice*sp.Matrix(phase))
    commutator = [(-2*int(x)) % 8 for x in phase]
    assert any(commutator) and all((4*x) % 8 == 0 for x in commutator)
    assert any((2*x) % 8 for x in commutator)
    result = {
        "status": "PASS_EXPLICIT_CUBIC_AND_NONCENTRAL_KERNEL",
        "branch": "D9", "permutation_quotient_class": 0,
        "full_branch_closed": False,
        "toral_quadratic": quadratic_index([[int(x) for x in row] for row in gram.tolist()]),
        "hyperbolic_pairs": hyperbolic_pairs,
        "toral_only_exact_maximum": 20,
        "scalar_negation_image_exact_maximum": 21,
        "rank21_toral_basis": [u for u, _ in hyperbolic_pairs],
        "rank3_generators": {"toral_vectors": [u, v], "toral_phase_masks": toral_chars,
                             "negation_isometry": "-I40", "negation_phase": 0},
        "all_eight_elements": samples,
        "anomaly_polynomial": "x*y + x*y*z", "nonzero_monomial_masks": [3, 7],
        "third_finite_difference": 1,
        "full_toral_negation_completion_rank": 41,
        "full_completion_anomaly": "(1+z)*q(v)",
        "noncentral_kernel_example": {"torus_phase_eighths": phase,
                                      "torus_element_order": 8,
                                      "other_element": "canonical scalar negation",
                                      "commutator_phase_eighths": commutator,
                                      "commutator_order": 4},
        "implication": "One quadratic Witt/radical calculation on each whole GL5 preimage is not justified. Quadraticity holds on a fixed isometry's toral coset, not on the whole elementary completion.",
        "source_sha256": {str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest()}}
    (ROOT / "results/round9_d9_quadratic_scope.json").write_text(json.dumps(result, indent=2) + "\n")
    print("PASS: cubic x*y + x*y*z; noncentral order-4 commutator; scalar-image exact maximum 21")


if __name__ == "__main__":
    main()
