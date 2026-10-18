"""A full lattice realization attempt for the residual non-elementary d=5 shape.

The image and character glue exist, but every possible elementary section
is excluded by an exact XOR of the full-lattice square/commutator equations.
"""
from pathlib import Path
import hashlib
import json
import sys

import sympy as sp
from sympy.matrices.normalforms import smith_normal_form

from lattice_exact import (assert_even_unimodular, binary_basis, binary_kernel,
    binary_span, cocycle, f_coeff, f_eval, integral, mask, matrix_json)
from round9_phase import xor_contradiction

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/round11"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    assert Path(sys.prefix).name == "instrMCPdev"
    OUT.mkdir(exist_ok=True)
    old = json.loads((ROOT / "results/round9/templates.json").read_text())
    T = sp.Matrix([[sp.Rational(x) for x in row] for row in old["basis_in_roots"]])
    G8 = 2*T.T*T
    P = sp.diag(sp.Matrix([[1, 1], [1, -1]]), sp.Matrix([[1, 1], [1, -1]]), sp.eye(4))
    J8 = T.inv()*P
    G = sp.diag(G8, G8, G8, G8)
    assert_even_unimodular(G)
    J = sp.diag(J8, sp.eye(24))
    Sdiag = [3, 5, 9, 48, 80, 255]
    assert len(binary_basis(Sdiag)) == 6
    generators = []
    for word in Sdiag:
        S8 = T.inv()*P*sp.diag(*[-1 if word >> i & 1 else 1 for i in range(8)])*P.inv()*T
        # The other E8 factors carry the same character as the last A1 line.
        generators.append(sp.diag(S8, (-1 if word >> 7 & 1 else 1)*sp.eye(24)))
    assert generators[-1] == -sp.eye(32)
    assert all(integral(S) and S.T*G*S == G for S in generators)
    assert all(S*S == sp.eye(32) for S in generators)
    assert all(S*U == U*S for S in generators for U in generators)
    smith = smith_normal_form(J, domain=sp.ZZ)
    invariants = sorted(abs(int(smith[i, i])) for i in range(32))
    assert invariants == [1]*27+[2]*4+[4]
    labels = [sum((word >> i & 1) << j for j, word in enumerate(Sdiag)) for i in range(8)]
    assert len(set(labels)) == 8
    blocks = [[i] for i in range(7)]+[[7, *range(8, 32)]]
    for label, columns in zip(labels, blocks):
        U = J[:, columns]
        snf = smith_normal_form(U, domain=sp.ZZ)
        assert all(abs(snf[j, j]) == 1 for j in range(U.cols))
        assert all(S*U == (-1 if label >> j & 1 else 1)*U for j, S in enumerate(generators))
    C = cocycle(G)
    fs = [f_coeff(C, S) for S in generators[:-1]]
    equations = []
    for j, S in enumerate(generators[:-1]):
        for l in range(32):
            equations.append((mask((sp.eye(32)+S)[:, l]) << (32*j), f_eval(fs[j], S[:, l])))
        for k in range(j):
            for l in range(32):
                row = (mask((generators[k]-sp.eye(32))[:, l]) << (32*j)) ^ (
                    mask((sp.eye(32)-S)[:, l]) << (32*k))
                rhs = f_eval(fs[k], S[:, l]) ^ f_eval(fs[j], generators[k][:, l])
                equations.append((row, rhs))
    contradiction = xor_contradiction(equations)
    F = binary_kernel([mask((S-sp.eye(32))[i, :]) for S in generators for i in range(32)], 32)
    result = {"lattice": "E8^4, with two rotated orthogonal root pairs in the first factor",
        "c": 32, "d": 5, "g": 6, "H_invariants": [2, 2, 2, 2, 4],
        "b": 6, "target_r": 21, "target_k": 15,
        "gram": matrix_json(G), "character_sum_basis": matrix_json(J),
        "smith_invariants": invariants, "character_labels": labels, "character_columns": blocks,
        "character_ranks": [len(x) for x in blocks],
        "character_discriminant_orders": [4]*4+[2]*4,
        "local_sign_generators": Sdiag, "image_generators": [matrix_json(S) for S in generators],
        "fixed_residue_basis": list(F), "variables": 160,
        "equations": [[hex(row), rhs] for row, rhs in equations],
        "xor_contradiction": contradiction,
        "normalization": "the image contains global -1; torus conjugation makes its lift canonical, so every commuting phase is a sign",
        "full_elementary_section_status": "INFEASIBLE",
        "all_phases_on_this_lattice_image_excluded": True,
        "all_non_elementary_d5_excluded": False, "KILL": False}
    (OUT / "non_elementary_d5_realization.json").write_text(json.dumps(result, indent=2)+"\n")
    manifest = {"status": "produced; independent verification required", "python": sys.executable,
        "elementary_d6_subcase_closed": "all twelve discriminant blocks of length one, b>=10",
        "mixed_d6_realization_attempt": "lattice exists; target radical rank and all full phase completions excluded",
        "non_elementary_d5_type_closed": "Z/4 + Z/4 + (Z/2)^3",
        "non_elementary_d5_remaining": "Z/4 + (Z/2)^4; b=6, k=15; four cyclic-four and four cyclic-two discriminant blocks; residual relation support 3 or 4",
        "elementary_remaining_d": list(range(6, 17)),
        "non_elementary_remaining_d": list(range(5, 32)),
        "rank32_settled": False, "KILL": False,
        "retained_dependencies": ["low-charge anomaly-free lattice bounds through rank 24",
            "P1 hyperbolic absorption and rank-eight lattice uniqueness",
            "signed-glue small-generator lemma and finite quadratic signature formula"],
        "certificate_sha256": {str(p.relative_to(ROOT)): sha(p) for p in sorted(OUT.glob("*.json"))
                               if p.name not in ("manifest.json", "verification.json")},
        "producer_sha256": {str(p.relative_to(ROOT)): sha(p) for p in
                            [ROOT / "scripts/round11_glue.py", ROOT / "scripts/round11_mixed.py", ROOT / "scripts/round11_realize.py"]},
        "input_sha256": {str(p.relative_to(ROOT)): sha(p) for p in
            [ROOT / "scripts/lattice_exact.py", ROOT / "scripts/round9_phase.py", ROOT / "scripts/round10_realize.py",
             ROOT / "results/round9/templates.json", ROOT / "results/round10/template1.json",
             *(ROOT / f"results/round10/d{d:02}.json" for d in range(6, 17))]}}
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=2)+"\n")
    print(json.dumps({"realization": "positive even unimodular; exact glue and primitive character blocks",
                      "b": 6, "d": 5, "equations": len(equations), "section": "INFEASIBLE", "KILL": False}), flush=True)


if __name__ == "__main__":
    main()
