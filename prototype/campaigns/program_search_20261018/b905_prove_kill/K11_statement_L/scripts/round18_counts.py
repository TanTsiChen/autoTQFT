"""Refresh exact count certificates and the precise round-eighteen boundary."""
from pathlib import Path
import hashlib
import json
import sys
import sympy as sp

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/round18"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    assert Path(sys.prefix).name == "instrMCPdev"
    OUT.mkdir(exist_ok=True)
    pairs = []
    for d in range(6, 17):
        rec = json.loads((ROOT/f"results/round17/d{d:02}.json").read_text())
        if d == 6:
            cuts = [([-1, -1, 1, 0, 0], -1), ([0, 0, -1, 0, 0], -8), ([-1, 0, 0, 0, 0], -6)]
            for row, rhs in cuts:
                rec["rows"].append(row); rec["rhs"].append(rhs); rec["rational_dual"].append(0)
            rec["integer_primal"] = [6, 3, 8, 3, 13]
            rec["new_constraints"] = ["h>=b+1: all independent elementary-six signs excluded",
                "b>=8 when H_B=0: saturated toral quotient excludes b=6; the two b=7 phase audits and the function-multiplicity bound exclude b=7",
                "u>=6 follows from h>=b+1>=9 and u+2v<=12"]
            rec.pop("new_primal_realization", None)
            rec["round18_realization_attempt"] = "A1^2 D6 D4^3 D12 realizes the former dependent point (3,4,6,1,15), has a quarter-phase section, and fails every rank-21 toral completion"
        rec["round18_note"] = "necessary count optimum only; no full rank-21 action is certified"
        A, rhs, x, y, c = [sp.Matrix(rec[k]) for k in ("rows", "rhs", "integer_primal", "rational_dual", "objective")]
        assert all(v >= 0 for v in rhs-A*x) and all(v >= 0 for v in y)
        assert A.T*y == c and (x.T*c)[0] == (y.T*rhs)[0] == 15+d
        (OUT/f"d{d:02}.json").write_text(json.dumps(rec, indent=2)+"\n")
        pairs.append({"d": d, "optimum": 15+d, "primal": list(map(int, x))})
    uniform = {"toral_saturation_lemma": "If H_B=0 and an individual alternating sign has q_i=0 after radical normalization, an odd-Arf block forbids equality k=c/2-dim Z. Therefore k<=c/2-dim Z-1.",
               "proof_scope": "arbitrary c and d, with the stated individual-sign and zero-phase hypotheses; no additive cost per odd block is claimed",
               "phase_function_multiplicity_bound": "u<=3*2^(z-1), for z>=1 and distinct nonalternating characters",
               "elementary_d6_consequences": ["all independent character signs excluded", "b=6,7 excluded when H_B=0", "b=8 and u>=6 when H_B=0 at a counterexample"],
               "b_le_d_plus_delta_only_implies": "r<=16+d at c=32, insufficient for every remaining d",
               "unrestricted_uniform_rank20_bound_proved": False,
               "non_elementary_d6_remaining": "C4+C2^5, W=3, b=6 or 7, with at least one residual alternating Jordan block; all residual blocks nonalternating is now excluded"}
    (OUT/"uniform_bounds.json").write_text(json.dumps(uniform, indent=2)+"\n")
    ledger = json.loads((ROOT/"results/round17/non_elementary_rank_ledger.json").read_text())
    ledger["ranks"][1]["certified_scope"] = uniform["non_elementary_d6_remaining"]
    (OUT/"non_elementary_rank_ledger.json").write_text(json.dumps(ledger, indent=2)+"\n")
    batches = [json.loads((OUT/f"non_elementary_d6_b{b}_uncoupled.json").read_text()) for b in (7, 6)]
    assert all(batch["all_nonalternating_residual_cases_excluded"] for batch in batches)
    assert json.loads((OUT/"elementary_d6_b7_four_alternating.json").read_text())["all_applicable_cases_excluded"]
    assert json.loads((OUT/"elementary_d6_b7_five_nonalternating.json").read_text())["all_applicable_cases_excluded"]
    producers = [ROOT/f"scripts/round18_{name}.py" for name in ("elementary", "mixed", "glue", "realize", "counts")]
    inputs = [ROOT/"results/round17/manifest.json", ROOT/"results/round17/verification.json",
              *(ROOT/f"results/round17/non_elementary_d6_b{b}_repeated.json" for b in (7, 6)),
              *(ROOT/f"results/round17/d{d:02}.json" for d in range(6, 17)),
              *(ROOT/f"scripts/{name}.py" for name in ("lattice_exact", "round9_phase", "round15_local", "round15_glue", "round16_glue", "round16_realize", "verify_round17"))]
    result = {"status": "produced; see verification.json for independent verification", "python": sys.executable,
              "elementary_new_exclusions": uniform["elementary_d6_consequences"],
              "non_elementary_new_exclusion": "every residual nonalternating six-space, including all coupling masks and repeated labels",
              "local_batches": [{"b": d["b"], "joint_representatives": len(d["records"]), "counts": d["counts"]} for d in batches],
              "new_realization": "A1^2 D6 D4^3 D12, d=b=6, no scalar negation, quarter phases; all completions have r<=20",
              "uniform_bound_is_conditional": True, "exact_count_pairs": pairs,
              "elementary_remaining_d": list(range(6, 17)), "non_elementary_remaining_d": list(range(6, 32)),
              "new_universal_glue_rank_exclusions": 0, "rank32_settled": False, "KILL": False,
              "retained_dependencies": ["low-charge lattice bounds through rank 24", "P1 absorption and determinant-two pair exclusion",
                  "elementary phase compression, radical bound and shift-space Gauss sum", "signed-head and local Jordan reductions",
                  "independently checked image orbit catalogues in rounds 16 and 17"],
              "certificate_sha256": {str(p.relative_to(ROOT)): sha(p) for p in sorted(OUT.glob("*.json")) if p.name not in ("manifest.json", "verification.json")},
              "producer_sha256": {str(p.relative_to(ROOT)): sha(p) for p in producers},
              "input_sha256": {str(p.relative_to(ROOT)): sha(p) for p in inputs}}
    (OUT/"manifest.json").write_text(json.dumps(result, indent=2)+"\n")
    print(json.dumps({"count_pairs": 11, "d6_primal": pairs[0]["primal"], "rank32_settled": False}), flush=True)


if __name__ == "__main__":
    main()
