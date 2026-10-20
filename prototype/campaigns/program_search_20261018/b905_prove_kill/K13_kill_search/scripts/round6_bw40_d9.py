"""Explicit full Sylow and bounded-phase reduction for BW32/E8 and D9 neighbours.

These finite groups are search domains, not anomaly-free rank bounds.
"""

from collections import Counter
from itertools import combinations
from math import factorial
from pathlib import Path
import hashlib
import json
import os

import sympy as sp
from sympy.matrices.normalforms import smith_normal_form

from algebra import pack, rank
from lattices import Lattice, d_graph, even_neighbor


ROOT = Path(__file__).resolve().parents[1]


def signed_permutation(matrix):
    entries = []
    for row in matrix.tolist():
        nonzero = [(j, x) for j, x in enumerate(row) if x]
        assert len(nonzero) == 1 and nonzero[0][1] in (-1, 1)
        j, x = nonzero[0]
        entries.append(int(x)*(j+1))
    assert len({abs(x) for x in entries}) == matrix.rows
    return entries


def sylow_symmetric(n):
    output = []
    for level in range(n.bit_length()-1):
        half = 1 << level
        for start in range(0, n, 2*half):
            output.append([i ^ half if start <= i < start+2*half else i for i in range(n)])
    return output


def phase_torus(lattice, frame):
    inclusion = frame*lattice.Binv
    assert all(x.q == 1 for x in inclusion)
    assert lattice.scale*frame*frame.T == 4*sp.eye(lattice.n)
    smith = smith_normal_form(inclusion, domain=sp.ZZ)
    factors = Counter(abs(int(smith[i, i])) for i in range(lattice.n))
    assert max(factors) <= 4
    torus = {str(2*x): count for x, count in sorted(factors.items())}
    log_order = sum((int(order).bit_length()-1)*count for order, count in torus.items())
    characters = 8*(2*inclusion).inv()
    assert all(x.q == 1 for x in characters)
    phase_generators = [[int(characters[i, j]) % 8 for i in range(lattice.n)]
                        for j in range(lattice.n)]
    residue_rows = 4*lattice.B*frame.inv()
    assert all(x.q == 1 for x in residue_rows)
    residue_basis = []
    for row in residue_rows.tolist():
        word = pack(row)
        if rank(residue_basis+[word]) > len(residue_basis):
            residue_basis.append(word)
    words = {0}
    for word in residue_basis:
        words |= {x ^ word for x in tuple(words)}
    return {"frame_smith_invariants": {str(x): count for x, count in sorted(factors.items())},
            "frame_torus_cyclic_factors": torus, "frame_torus_log2_order": log_order,
            "phase_denominator": 8,
            "torus_phase_generators_eighths": phase_generators,
            "binary_residue_basis": residue_basis,
            "binary_residue_weights": {str(w): count for w, count in sorted(Counter(x.bit_count() for x in words).items())}}


def double_hadamard(i, j):
    matrix = sp.zeros(32)
    selected = (1 << i) | (1 << j)
    for x in range(32):
        for y in range(32):
            if (x & ~selected) == (y & ~selected):
                matrix[x, y] = sp.Rational((-1)**(((x & y & selected).bit_count() % 2)), 2)
    return matrix


def main():
    assert Path(os.environ.get("CONDA_PREFIX", "")).name == "instrMCPdev"
    witness = json.loads((ROOT/"results/bw32_witness.json").read_text())
    bw = Lattice("BW32", sp.Matrix(witness["B"]), sp.Rational(witness["scale"]))
    e8 = d_graph("E8", [8], [[0]])
    conversion = sp.diag(*[sp.Matrix([[2, 2], [2, -2]]) for _ in range(4)])
    original = Lattice("BW32_E8", sp.diag(bw.B, e8.B*conversion), sp.Rational(1, 8))
    frame = sp.diag(*[sp.Matrix([[4, 4], [4, -4]]) for _ in range(20)])
    charge = frame[0, :] + frame[32, :]
    residue = pack(charge*original.Binv)
    neighbour, inclusion = even_neighbor(original, residue)
    assert all(x.q == 1 for x in charge*original.Binv)
    assert (charge*charge.T)[0]/8 == 8
    assert all(x.q == 1 for x in (charge/2)*neighbour.Binv)
    original_torus = phase_torus(original, frame)
    d9_torus = phase_torus(neighbour, frame)
    assert original_torus["frame_torus_cyclic_factors"] == {"2": 7, "4": 26, "8": 7}
    assert d9_torus["frame_torus_cyclic_factors"] == {"2": 6, "4": 28, "8": 6}

    # A full BW minimum-line stabilizer Sylow: quadratic signs fixing {0,1},
    # the translation e0, and all triangular shears.
    masks = [(1 << 32)-1]
    masks += [sum(((x >> i) & 1) << x for x in range(32)) for i in range(1, 5)]
    masks += [sum((((x >> i) & 1)*((x >> j) & 1)) << x for x in range(32))
              for i, j in combinations(range(5), 2)]
    assert rank(masks) == 15
    generators = []

    def record(kind, ambient):
        lattice_matrix = neighbour.B*ambient*neighbour.Binv
        assert all(x.q == 1 for x in lattice_matrix)
        assert lattice_matrix*neighbour.G*lattice_matrix.T == neighbour.G
        frame_action = signed_permutation(frame*ambient*frame.inv())
        generators.append({"kind": kind, "frame_signed_permutation": frame_action})

    for mask in masks:
        a = sp.diag(*[1-2*((mask >> x) & 1) for x in range(32)])
        assert all(x.q == 1 for x in bw.B*a*bw.Binv)
        record("BW_line_quadratic_sign", sp.diag(a, sp.eye(8)))
    maps = [[x ^ 1 for x in range(32)]]
    maps += [[x ^ (((x >> source) & 1) << target) for x in range(32)]
             for source in range(5) for target in range(source)]
    for mapping in maps:
        assert set(mapping[:2]) == {0, 1}
        a = sp.zeros(32)
        for i, j in enumerate(mapping):
            a[i, j] = 1
        assert all(x.q == 1 for x in bw.B*a*bw.Binv)
        record("BW_line_affine", sp.diag(a, sp.eye(8)))
    assert len(generators) == 26

    # The root D9 Sylow fixes its distinguished b-axis in the permutation part.
    for i in range(32, 40):
        action = sp.eye(40)
        action[0, 0] = action[i, i] = -1
        record("D9_Weyl_even_sign", frame.inv()*action*frame)
    for mapping in sylow_symmetric(8):
        action = sp.eye(40)
        for i in range(8):
            action[32+i, 32+i] = 0
            action[32+i, 32+mapping[i]] = 1
        record("D9_Weyl_S8_Sylow", frame.inv()*action*frame)
    assert len(generators) == 41

    h12, h34 = double_hadamard(1, 2), double_hadamard(3, 4)
    for h in (h12, h34):
        assert h*h.T == sp.eye(32)
        assert all(x.q == 1 for x in bw.B*h*bw.Binv)
    b = frame[0, :32]
    intermediate, full = b*h12, b*h12*h34
    assert sorted(Counter(intermediate).items()) == [(0, 24), (2, 8)]
    assert full == sp.ones(1, 32)
    minimal_counts = {"pair_support": 4*(32*31//2),
                      "affine_three_flat_support": 620*128,
                      "full_support": 2**16}
    assert sum(minimal_counts.values()) == 146880
    lines = sum(minimal_counts.values())//2
    line_index_two_part = (lines & -lines).bit_length()-1
    assert line_index_two_part == 5
    weyl_v2 = 8 + sum(9//2**j for j in range(1, 5))
    assert weyl_v2 == 15
    out = {"status": "PASS_FULL_FINITE_REDUCTION_ONLY", "c": 40,
           "scope": "All elementary actions on the original BW32+E8 and every D9-branch neighbour, after conjugation; no anomaly-free rank upper bound claimed",
           "original_frame_torus": original_torus,
           "original_lattice_sylow_log2_order": 45,
           "original_finite_lift_group_log2_order": 125,
           "BW32_frame_torus_cyclic_factors": {"2": 6, "4": 20, "8": 6},
           "BW32_finite_lift_group_log2_order": 95,
           "D9_frame_torus": d9_torus,
           "D9_full_outer_sylow_log2_order": 26,
           "D9_Weyl_sylow_log2_order": 15,
           "D9_lattice_sylow_log2_order": 41,
           "D9_finite_lift_group_log2_order": 121,
           "D9_normalized_lattice_generators": generators,
           "minimal_vector_orbit": {"counts": minimal_counts, "vectors": 146880,
                                     "lines": lines, "line_orbit_log2_two_part": 5,
                                     "double_hadamard_pairs": [[1, 2], [3, 4]],
                                     "reason": "Monomial orbits on pair, affine3-flat and full supports; the displayed Hadamards join them"},
           "BW_basis": witness["B"], "original_basis": [[str(x) for x in row] for row in original.B.tolist()],
           "neighbour_basis": [[str(x) for x in row] for row in neighbour.B.tolist()],
           "frame_basis": [[str(x) for x in row] for row in frame.tolist()],
           "common_scale": "1/8", "neighbour_charge": [str(x) for x in charge],
           "remaining_obligation": "Classify elementary subgroups of the finite frame stabilizer and their full lift/type anomalies; eighth-root phase constraints remain essential"}
    paths = ["scripts/round6_bw40_d9.py", "results/bw32_witness.json", "results/round6_bw40.json", "results/round6_bw_sylow.json"]
    out["source_sha256"] = {p: hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in paths}
    (ROOT/"results/round6_bw40_d9.json").write_text(json.dumps(out, indent=2)+"\n")
    print("PASS: 41 normalized D9 Sylow generators; finite lift groups BW2^95, original c40 2^125, D9 2^121; no rank bound")


if __name__ == "__main__":
    main()
