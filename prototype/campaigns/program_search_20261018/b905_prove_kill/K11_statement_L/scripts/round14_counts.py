"""Refresh exact count bounds, the all-rank toral lemma, and the manifest."""
from pathlib import Path
import hashlib
import json
import sys

import sympy as sp

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/round14"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    assert Path(sys.prefix).name == "instrMCPdev"
    records = []
    for d in range(6, 17):
        old = json.loads((ROOT / f"results/round13/d{d:02}.json").read_text())
        if d == 6:
            assert old["rows"][-1] == [0, 0, 1, 0, 0] and old["rhs"][-1] == 9
            old["rhs"][-1] = 8
            old["new_constraints"] = ["every elementary d=6 rank-32 counterexample has b<=8, including H_B nonzero"]
        else:
            old["new_constraints"] = []
        A, x, y, rhs, objective = [sp.Matrix(old[key]) for key in ("rows", "integer_primal", "rational_dual", "rhs", "objective")]
        assert all(v >= 0 for v in rhs-A*x) and A.T*y == objective
        assert (x.T*objective)[0] == (y.T*rhs)[0] == 15+d
        old["round14_note"] = "exact necessary count optimum; no full rank-21 action is certified"
        (OUT / f"d{d:02}.json").write_text(json.dumps(old, indent=2)+"\n")
        records.append({"d": d, "LP_and_ILP_optimum": 15+d})
    uniform = {"scope": "every complete action of Statement L, elementary or non-elementary glue, any c and d",
               "definitions": {"V": "L/2L", "U": "sum over s in B of image(1-s) on V",
                               "F": "V^B=U-perp", "nu": "one half the polar rank on U",
                               "t": "number of distinct residues from individually flippable determinant-two blocks"},
               "proved_bound": "k<=c/2-nu-t, equivalently delta>=nu+t",
               "proof": "the t residue lines span R inside rad(F); phase separation gives K intersect R=0; the isotropic dimension of F/R is c/2-nu-t",
               "rank32_form": "r<=16+b-nu-t; closure would require nu+t>=b-4",
               "new_boundary_application": "the two-tetrad non-elementary d=6 image has b=6 and nu=2",
               "non_elementary_d5": "CLOSED by round 12",
               "all_remaining_d": [{"d": d, "elementary": "OPEN" if d <= 16 else "IMPOSSIBLE: 2d<=32",
                                    "non_elementary": "OPEN; C4+C2^5 only, 6<=b<=8" if d == 6 else "OPEN"}
                                   for d in range(6, 32)],
               "uniform_rank20_bound_proved": False, "KILL": False}
    (OUT / "uniform_bounds.json").write_text(json.dumps(uniform, indent=2)+"\n")
    producers = [ROOT / f"scripts/round14_{name}.py" for name in ("elementary", "glue", "realize", "counts")]
    inputs = [ROOT / "results/round13/manifest.json", ROOT / "results/round13/non_elementary_d6_heads.json",
              ROOT / "results/round13/non_elementary_d6_bounds.json", ROOT / "results/round13/elementary_d6_mixed.json",
              ROOT / "results/round11/phase_code_8.json", ROOT / "results/round11/selfdual12.json",
              ROOT / "scripts/lattice_exact.py", ROOT / "scripts/round9_phase.py", ROOT / "scripts/round13_realize.py",
              *(ROOT / f"results/round13/d{d:02}.json" for d in range(6, 17))]
    manifest = {"status": "produced; independent verification required", "python": sys.executable,
                "elementary_d6_new_exclusion": "all b>=9, all discriminant shapes and H_B",
                "elementary_d6_remaining_image_ranks": [6, 7, 8],
                "non_elementary_d6_new_exclusion": "C4^2+C2^4; all W=0,2 one-order-four head families",
                "non_elementary_d6_possible_groups_at_c32": [[4]+[2]*5],
                "non_elementary_d6_remaining_image_ranks": [6, 7, 8],
                "new_uniform_bound": "delta>=nu+t with nu the half polar rank of the commutator image",
                "new_realization": "D3^7 D11 two-tetrad glue, root system D12 D20; all phases have r<=20",
                "elementary_count_records": records, "elementary_remaining_d": list(range(6, 17)),
                "non_elementary_remaining_d": list(range(6, 32)), "new_universal_glue_rank_exclusions": 0,
                "rank32_settled": False, "KILL": False,
                "retained_dependencies": ["low-charge lattice bounds through rank 24", "P1 absorption",
                    "round-11 binary self-dual code classification and H8 codimension-two phase obstruction",
                    "round-13 signed-head audit and exponent-four reduction", "local even Jordan splitting from round 12"],
                "certificate_sha256": {str(p.relative_to(ROOT)): sha(p) for p in sorted(OUT.glob("*.json"))
                                       if p.name not in ("manifest.json", "verification.json")},
                "producer_sha256": {str(p.relative_to(ROOT)): sha(p) for p in producers},
                "input_sha256": {str(p.relative_to(ROOT)): sha(p) for p in inputs}}
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=2)+"\n")
    print(json.dumps({"elementary_d6_b_bound": 8, "non_elementary_d6_group_types": 1,
                      "count_pairs": 11, "rank32_settled": False}), flush=True)


if __name__ == "__main__":
    main()
