"""Exact square/commutator systems for every surviving rank-seven sign image."""
from itertools import combinations
from pathlib import Path
import hashlib
import json
import os

import sympy as sp

from algebra import bits, echelon, nullspace, pack, rank, reduce
from lattices import Lattice

ROOT = Path(__file__).resolve().parents[1]


def main():
    assert Path(os.environ.get("CONDA_PREFIX", "")).name == "instrMCPdev"
    w = json.loads((ROOT/"results/round8_d9_witness.json").read_text())
    data = json.loads((ROOT/"results/round8_d9_extension_input.json").read_text())
    screen = json.loads((ROOT/"results/round8_d9_extensions.json").read_text())
    lattice = Lattice("D9_round8", sp.Matrix(w["lattice"]["B"]), sp.Rational(1, 8))
    frame = sp.Matrix(data["frame"])
    left, right = lattice.B*frame.inv(), frame*lattice.Binv
    old_image = data["witness_image_basis"]
    quotient = [rec["sign_mask"] for rec in data["quotient_generators"]]
    cache = {}
    def matrix(mask):
        if mask not in cache:
            s = left*sp.diag(*[1-2*((mask >> i) & 1) for i in range(40)])*right
            assert all(x.q == 1 for x in s)
            cache[mask] = s
        return cache[mask]
    def sign_word(word):
        value = 0
        for i, mask in enumerate(quotient):
            if word >> i & 1:
                value ^= mask
        return value

    records = []
    for rec in screen["candidate_hyperplanes"]:
        words = set(rec["quotient_words"])
        planes = sorted({tuple(sorted((a, b, a ^ b))) for a, b in combinations(words, 2)
                         if a ^ b in words})
        for plane in planes:
            masks = old_image + [sign_word(x) for x in plane[:2]]
            assert masks[0] == (1 << 40)-1 and rank(masks) == 7
            sol = lattice.phase_system([matrix(x) for x in masks[1:]], certificate_data=True)
            record = {"hyperplane": rec["hyperplane"], "quotient_plane": list(plane),
                      "image_sign_generators": masks, "consistent": sol["consistent"],
                      "variable_count": sol["variable_count"], "equation_count": sol["equation_count"]}
            if not sol["consistent"]:
                record["contradiction_equations"] = sol["contradiction"]
                record["contradiction_row_indices"] = sol["contradiction_rows"]
            else:
                # Quotient section translations by the prescribed toral K19.
                coordinates = nullspace([rec["hyperplane"]], 20)
                old_toral = sp.Matrix([bits(x, 40) for x in w["toral_basis"]])
                toral = sp.Matrix([bits(x, 20) for x in coordinates])*old_toral
                character_rows = [pack(row) for row in (toral*lattice.G).tolist()]
                translations = [row << (40*j) for j in range(6) for row in character_rows]
                kernel = echelon(sol["kernel"])
                assert rank(translations) == 114
                assert all(reduce(row, kernel) == 0 for row in translations)
                section = echelon(translations)
                quotient_basis = []
                for row in kernel:
                    if reduce(row, section):
                        quotient_basis.append(row)
                        section = echelon(section+[row])
                record.update({"phase_solution_dimension": sol["dimension"],
                               "fixed_torus_dimension": sol["fixed_torus_dimension"],
                               "section_quotient_dimension": sol["section_quotient_dimension"],
                               "phase_particular": str(sol["particular"]),
                               "phase_kernel_mod_K19": [str(x) for x in quotient_basis],
                               "phase_kernel_mod_K19_dimension": len(quotient_basis)})
            records.append(record)
            print(len(records), rec["hyperplane"], plane,
                  "CONSISTENT" if sol["consistent"] else "NO_ELEMENTARY_LIFT",
                  record.get("phase_kernel_mod_K19_dimension", ""), flush=True)

    out = {"status": "PASS_LIFT_SYSTEMS_ONLY", "branch": "D9",
           "scope": screen["scope"], "images": len(records),
           "inconsistent_images": sum(not rec["consistent"] for rec in records),
           "consistent_images": sum(rec["consistent"] for rec in records),
           "records": records, "full_branch_closed": False,
           "source_sha256": {name: hashlib.sha256((ROOT/name).read_bytes()).hexdigest()
                              for name in ["results/round8_d9_witness.json", "results/round8_d9_extension_input.json", "results/round8_d9_extensions.json"]}}
    if out["consistent_images"] == 0:
        out["status"] = "PASS_RESTRICTED_RANK_26_EXTENSION_EXCLUSION"
        out["reason"] = "All 49 possible rank-seven sign images have inconsistent normalized square/commutator systems"
    (ROOT/"results/round8_d9_extension_phases.json").write_text(json.dumps(out, indent=2)+"\n")
    print(out["status"], out["inconsistent_images"], "inconsistent images")


if __name__ == "__main__":
    main()
