"""Explicit lattice-coordinate realization of the inherited D9 rank-25 action.

This replaces transport-only generators by actual neighbour isometries and
phases.  It is a lower-bound certificate; it does not decide the full maximum.
"""
from pathlib import Path
import hashlib
import json
import os

import sympy as sp

from algebra import bits, echelon, pack, rank, span
from lattices import Lattice, even_neighbor

ROOT = Path(__file__).resolve().parents[1]


def main():
    assert Path(os.environ.get("CONDA_PREFIX", "")).name == "instrMCPdev"
    bw = json.loads((ROOT/"results/bw32_witness.json").read_text())
    e8 = json.loads((ROOT/"results/e8_witness.json").read_text())
    original = Lattice("BW32_E8_round8", sp.diag(sp.Matrix(bw["B"]), 2*sp.Matrix(e8["B"])), sp.Rational(1, 8))
    charge = original.B[28, :] + original.B[32, :] + original.B[33, :]
    assert (charge*charge.T)[0]/8 == 8
    neighbour, _ = even_neighbor(original, pack(charge*original.Binv))
    assert all(x.q == 1 for x in charge/2*neighbour.Binv)
    original_toral = bw["toral_basis"] + [x << 32 for x in e8["toral_basis"]]
    m_generators = sp.Matrix([bits(x, 40) for x in original_toral])*original.B
    m_generators = m_generators.col_join(2*original.B)
    in_neighbour = m_generators*neighbour.Binv
    assert all(x.q == 1 for x in in_neighbour)
    kernel = echelon(pack(row) for row in in_neighbour.tolist())
    assert len(kernel) == 20
    toral = sp.Matrix([bits(x, 40) for x in kernel])*neighbour.B

    e8_negation = 255 << 32
    global_negation = (1 << 40)-1
    image = [global_negation] + bw["image_sign_basis"][1:] + [e8_negation]
    assert len(image) == rank(image) == 5
    matrices = [neighbour.sign(mask) for mask in image[1:]]
    phases = neighbour.phase_system(matrices, standard=True, certificate_data=True)
    assert phases["consistent"]
    generators = [{"sign_mask": global_negation, "phase_bits": [0]*40}]
    generators += [{"sign_mask": mask, "phase_bits": phase}
                   for mask, phase in zip(image[1:], phases["generator_phases"])]

    # Compose exact cocycle lifts; check standardness on every fixed lattice.
    words = [(0, sp.eye(40), sp.zeros(40, 1))]
    for rec in generators:
        s = neighbour.sign(rec["sign_mask"])
        t = sp.Matrix(rec["phase_bits"])
        additions = []
        for mask0, s0, t0 in words:
            correction = sp.Matrix([neighbour.F(s, s0[i, :]) for i in range(40)])
            phase = (t0+s0*t+correction).applyfunc(lambda x: int(x) % 2)
            additions.append((mask0 ^ rec["sign_mask"], s0*s, phase))
        words += additions

    certificates = []
    for mask, matrix, phase in words:
        fixed = neighbour.fixed_rows(matrix)
        fixed_bits = [(int((fixed[i, :]*phase)[0])+neighbour.F(matrix, fixed[i, :])) % 2
                      for i in range(fixed.rows)]
        assert not any(fixed_bits), (mask, fixed_bits)
        projected = toral*sp.diag(*[1-((mask >> i) & 1) for i in range(40)])
        assert all(x.q == 1 for x in projected*neighbour.Binv)
        gram = projected*projected.T/8
        assert all(x.q == 1 and x % 2 == 0 for x in gram)
        assert all(gram[i, i] % 4 == 0 for i in range(20))
        assert mask.bit_count() % 8 == 0
        certificates.append({"sign_mask": mask, "minus_rank": mask.bit_count(),
                             "phase_bits": [int(x) for x in phase],
                             "fixed_lattice_basis": [[int(x) for x in row] for row in fixed.tolist()],
                             "projected_gram": [[int(x) for x in row] for row in gram.tolist()]})

    out = {"status": "PASS_EXPLICIT_RANK_25_LOWER_BOUND", "branch": "D9", "c": 40,
           "rank": 25, "toral_rank": 20, "lattice_image_rank": 5,
           "exact_full_maximum": None, "lattice": neighbour.serialize(),
           "original_basis": [[str(x) for x in row] for row in original.B.tolist()],
           "neighbour_charge": [str(x) for x in charge],
           "toral_basis": kernel, "image_generators": generators,
           "image_word_certificates": certificates,
           "elements_certified": 2**25, "nonidentity_involutions_certified": 2**25-1,
           "method": "Exact cocycle lifts, primitive fixed lattices, and projected Gram divisibility for every image coset and every toral word",
           "scope": "Explicit realization of the existing lower bound; not a KILL and not a full-group exclusion",
           "source_sha256": {name: hashlib.sha256((ROOT/name).read_bytes()).hexdigest()
                              for name in ["results/bw32_witness.json", "results/e8_witness.json"]}}
    (ROOT/"results/round8_d9_witness.json").write_text(json.dumps(out, indent=2)+"\n")
    assert all(x.q == 1 for x in toral)
    direct_input = [" ".join(str(int(x)) for x in row) for row in toral.tolist()]
    direct_input += [str(rec["sign_mask"]) for rec in certificates]
    (ROOT/"results/round8_d9_allwords_input.txt").write_text("\n".join(direct_input)+"\n")
    print("PASS: explicit D9 rank 25; 32 standard image lifts; all 2^25 elements certified")


if __name__ == "__main__":
    main()
