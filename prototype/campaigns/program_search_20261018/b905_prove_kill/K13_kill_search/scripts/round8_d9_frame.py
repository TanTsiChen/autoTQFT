"""Full D9 lattice frame group, with explicit lifts of its permutation quotient.

This is an exact group reduction, not an anomaly-free rank certificate.
The historical round-6 artifact supplies the neighbour lattice.
"""
from collections import Counter
from itertools import combinations
from math import factorial
from pathlib import Path
import hashlib
import json
import os

import sympy as sp

from algebra import affine_solve, echelon, nullspace, pack, rank, span

ROOT = Path(__file__).resolve().parents[1]


def main():
    assert Path(os.environ.get("CONDA_PREFIX", "")).name == "instrMCPdev"
    source = ROOT / "results/round6_bw40_d9.json"
    data = json.loads(source.read_text())
    basis = sp.Matrix(data["neighbour_basis"])
    frame = sp.Matrix(data["frame_basis"])
    a = basis * frame.inv()
    z = 4 * a
    inverse = a.inv()
    assert all(x.q == 1 for x in z) and all(x.q == 1 for x in inverse)
    c1 = echelon(pack(row) for row in z.tolist())
    products = echelon(x & y for x in c1 for y in c1)
    signs = nullspace(products, 40)
    assert len(c1) == 6 and len(products) == 16 and len(signs) == 24
    for word in signs:
        s = a * sp.diag(*[1 - 2*((word >> j) & 1) for j in range(40)]) * inverse
        assert all(x.q == 1 for x in s)

    # Retain the archived coordinate identification for a deterministic GL(5,2).
    archived_c1 = data["D9_frame_torus"]["binary_residue_basis"]
    columns = [sum(((w >> j) & 1) << i for i, w in enumerate(archived_c1))
               for j in range(40)]
    root_axes = [j for j, col in enumerate(columns) if columns.count(col) == 9]
    assert root_axes == [0] + list(range(32, 40))
    labels = [col & 31 for col in columns]
    assert set(labels[:32]) == set(range(32))
    locations = {labels[j]: j for j in range(32)}
    assert locations[0] == 0
    assert set(span(archived_c1)) == set(span([
        (1 << 40)-1,
        *[sum(((label >> k) & 1) << j for j, label in enumerate(labels))
          for k in range(5)]
    ]))

    lifts = []
    def lift(kind, permutation):
        # S=A diag((-1)^s) P A^-1.  All integrality constraints are binary.
        pw = inverse[permutation, :]
        constant = z * pw
        assert all(x % 2 == 0 for x in constant)
        equations = []
        for i in range(40):
            for j in range(40):
                coefficient = sum((int(z[i, k]*pw[k, j]) % 2) << k
                                  for k in range(40))
                equations.append((coefficient, int(constant[i, j] // 2) % 2))
        solution = affine_solve(equations, 40, certificate=True)
        assert solution["consistent"] and solution["dimension"] == 24
        mask = solution["particular"]
        signed = [(1-2*((mask >> j) & 1))*(permutation[j]+1) for j in range(40)]
        s = a * sp.diag(*[1-2*((mask >> j) & 1) for j in range(40)]) * pw
        assert all(x.q == 1 for x in s)
        gram = basis*basis.T/8
        assert s*gram*s.T == gram
        lifts.append({"kind": kind, "permutation": permutation,
                      "sign_mask": mask, "signed_permutation": signed,
                      "integrality_equation_rank": solution["rank"]})

    for source_bit in range(5):
        for target_bit in range(5):
            if source_bit == target_bit:
                continue
            perm = list(range(40))
            for j in range(32):
                x = labels[j]
                y = x ^ (((x >> source_bit) & 1) << target_bit)
                perm[j] = locations[y]
            lift(f"GL5_transvection_{source_bit}_{target_bit}", perm)
    for j in range(8):
        perm = list(range(40))
        x, y = root_axes[j:j+2]
        perm[x], perm[y] = y, x
        lift(f"S9_adjacent_{j}", perm)

    gl_order = 1
    for k in range(5):
        gl_order *= 32 - 2**k
    frame_order = 2**24 * gl_order * factorial(9)
    omega10_order = 2**20 * 31
    for i in range(1, 5):
        omega10_order *= 2**(2*i)-1
    bw_order = 2**11 * omega10_order
    outer_order = bw_order // 73440
    full_lattice_order = outer_order * 2**8 * factorial(9)
    assert outer_order == 2**16 * gl_order
    assert frame_order == full_lattice_order
    out = {
        "status": "PASS_FULL_LATTICE_GROUP_REDUCTION_ONLY",
        "branch": "D9", "c": 40, "exact_anomaly_free_maximum": None,
        "full_lattice_group_order": frame_order,
        "full_lattice_group_order_v2": 41,
        "full_outer_group_order": outer_order,
        "frame_permutation_quotient": "GL(5,2) x S9",
        "frame_permutation_quotient_order": gl_order*factorial(9),
        "sign_kernel_rank": 24, "sign_kernel_basis": signs,
        "residue_code_basis": archived_c1,
        "coordinate_labels_F2_5": labels, "D9_root_axes": root_axes,
        "permutation_generator_lifts": lifts,
        "extension_splitting_claimed": False,
        "proof_dependencies": [
            "O(BW32)=2_+^(1+10).Omega+(10,2) with the archived minimum-line orbit of length 73440",
            "O(N)/W(D9)=O(BW32)_{+-b} from the primitive commutant/glue theorem",
            "Stable Cartan and phase normalization from the supplied lattice-VOA reduction"
        ],
        "remaining_obligation": "Elementary subgroups, compatible central lifts, and every-involution anomalies; neither quotient enumeration nor order agreement establishes a rank bound",
        "source_sha256": {str(source.relative_to(ROOT)): hashlib.sha256(source.read_bytes()).hexdigest()}
    }
    target = ROOT / "results/round8_d9_frame.json"
    target.write_text(json.dumps(out, indent=2) + "\n")
    print("PASS: full D9 lattice frame group 2^24 . (GL(5,2) x S9)")
    print("Order", frame_order, "; 28 explicit quotient-generator lifts; rank maximum unresolved")


if __name__ == "__main__":
    main()
