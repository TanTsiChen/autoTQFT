"""Refresh exact count certificates and scope after round seventeen."""
from pathlib import Path
import hashlib
import json
import sys
import sympy as sp

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/round17"


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    assert Path(sys.prefix).name == "instrMCPdev"
    OUT.mkdir(exist_ok=True)
    records = []
    for d in range(6, 17):
        rec = json.loads((ROOT/f"results/round16/d{d:02}.json").read_text())
        if d == 6:
            rec["rows"].append([-1, 0, 0, 0, 0])
            rec["rhs"].append(-2)
            rec["rational_dual"].append(0)
            rec["integer_primal"] = [2, 4, 6, 1, 15]
            rec["new_constraints"] = ["at least two nonalternating blocks and at least one alternating block: all-alternating six is closed; exactly one nonalternating block violates saturation"]
            rec["new_primal_realization"] = "elementary_d6_mixed_realization.json; count and radical data pass, but every full completion on that image has rank at most 20"
        rec["round17_note"] = "exact necessary count optimum remains feasible; no full rank-21 action is certified"
        A, rhs, x, y, c = [sp.Matrix(rec[k]) for k in ("rows", "rhs", "integer_primal", "rational_dual", "objective")]
        assert all(v >= 0 for v in rhs-A*x) and all(v >= 0 for v in y)
        assert A.T*y == c and (x.T*c)[0] == (y.T*rhs)[0] == 15+d
        (OUT/f"d{d:02}.json").write_text(json.dumps(rec, indent=2)+"\n")
        records.append({"d": d, "LP_and_ILP_optimum": 15+d, "primal": list(x)})
    ledger = {"scope": "all requested non-elementary ranks; OPEN is not an infeasibility certificate",
              "ranks": [{"d": d, "status": "CLOSED" if d == 5 else "OPEN",
                         "certified_scope": "all realizations, by round 12" if d == 5 else
                         "C4+C2^5, W=3, b=6 or 7; residual alternating Jordan blocks or at least one uncoupled pair remain; fully coupled nonalternating residual carrier excluded at all label multiplicities" if d == 6 else
                         "no new universal rank-specific exclusion; higher-generator signed-glue and full-phase classification remains required"}
                        for d in range(5, 32)], "rank32_settled": False, "KILL": False}
    (OUT/"non_elementary_rank_ledger.json").write_text(json.dumps(ledger, indent=2)+"\n")
    local = [json.loads((OUT/f"non_elementary_d6_b{b}_repeated.json").read_text()) for b in (7, 6)]
    assert all(d["all_applicable_repeated_label_cases_excluded"] for d in local)
    assert json.loads((OUT/"elementary_d6_mixed_realization.json").read_text())["all_phases_on_this_image_excluded"]
    producers = [ROOT/f"scripts/round17_{name}.py" for name in ("elementary", "glue", "realize", "mixed", "counts")]
    inputs = [ROOT/"results/round16/manifest.json", ROOT/"results/round16/verification.json",
              *(ROOT/f"results/round16/non_elementary_d6_b{b}_ten_blocks.json" for b in (7, 6)),
              ROOT/"results/round16/uniform_alternating_branch.json",
              *(ROOT/f"scripts/{name}.py" for name in ("lattice_exact", "round9_phase", "round15_local", "round15_glue", "round16_glue", "round16_realize")),
              *(ROOT/f"results/round16/d{d:02}.json" for d in range(6, 17))]
    manifest = {"status": "produced; independent verification required", "python": sys.executable,
                "elementary_d6_new_exclusion": "all entirely alternating discriminant shapes, including two-block glue; remaining shapes must mix at least two nonalternating blocks and one alternating block",
                "uniform_lemma": "independent alternating signs have dim Z=0 or dim Z>=2",
                "uniform_conditional_theorem": "independent alternating planes satisfy r<=max(5c/8,c/2+h-2), hence r<=5c/8 when h<=c/8+2",
                "uniform_theorem_is_unrestricted": False,
                "non_elementary_d6_new_exclusion": "all repeated-label images of the fully coupled residual nonalternating carrier, b=6 or 7",
                "non_elementary_image_batches": [{"b": d["b"], "images": d["total_images"], "orbits": len(d["records"]), "counts": d["counts"]} for d in local],
                "new_full_realizations": ["D4^5 D12 star glue, two-block support, root system D20 D12, every section has r<=20",
                                          "D6 D10 D4^4 mixed glue, next count point (2,4,6,1,15), every section has r<=20"],
                "elementary_count_records": records,
                "elementary_remaining_d": list(range(6, 17)), "non_elementary_remaining_d": list(range(6, 32)),
                "new_universal_glue_rank_exclusions": 0, "rank32_settled": False, "KILL": False,
                "retained_dependencies": ["low-charge lattice bounds through rank 24", "P1 absorption",
                    "signed-head and local Jordan carrier reductions", "elementary radical phase bounds and shift-space Gauss sums",
                    "hyperbolic absorption", "Liu triply-even code bound"],
                "certificate_sha256": {str(p.relative_to(ROOT)): sha(p) for p in sorted(OUT.glob("*.json")) if p.name not in ("manifest.json", "verification.json")},
                "producer_sha256": {str(p.relative_to(ROOT)): sha(p) for p in producers},
                "input_sha256": {str(p.relative_to(ROOT)): sha(p) for p in inputs}}
    (OUT/"manifest.json").write_text(json.dumps(manifest, indent=2, default=int)+"\n")
    print(json.dumps({"exact_count_pairs": 11, "non_elementary_statuses": 27, "rank32_settled": False}), flush=True)


if __name__ == "__main__":
    main()
