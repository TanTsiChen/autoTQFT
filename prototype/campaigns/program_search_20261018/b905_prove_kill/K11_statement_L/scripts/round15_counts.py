"""Refresh every requested rank's exact count/status certificate and manifest."""
from pathlib import Path
import hashlib
import json
import sys
import sympy as sp

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/round15"


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    assert Path(sys.prefix).name == "instrMCPdev"
    OUT.mkdir(exist_ok=True)
    records = []
    for d in range(6, 17):
        rec = json.loads((ROOT/f"results/round14/d{d:02}.json").read_text())
        rec["new_constraints"] = []
        if d == 6:
            rec["rows"].append([0, -1, 0, 0, 0])
            rec["rhs"].append(-1)
            rec["rational_dual"].append(0)
            rec["new_constraints"] = ["every elementary-six rank-32 counterexample has at least one alternating character discriminant block"]
        A, rhs, x, y, objective = [sp.Matrix(rec[k]) for k in ("rows", "rhs", "integer_primal", "rational_dual", "objective")]
        assert all(v >= 0 for v in rhs-A*x) and all(v >= 0 for v in y)
        assert A.T*y == objective and (x.T*objective)[0] == (y.T*rhs)[0] == 15+d
        rec["round15_note"] = "necessary count optimum only; the new universal elementary-six exclusion is independent of H_B"
        (OUT/f"d{d:02}.json").write_text(json.dumps(rec, indent=2)+"\n")
        records.append({"d": d, "LP_and_ILP_optimum": 15+d})
    ledger = {"scope": "all requested non-elementary ranks; OPEN is not an infeasibility certificate",
              "ranks": [{"d": d, "status": "CLOSED" if d == 5 else "OPEN",
                         "certified_scope": "all realizations, by round 12" if d == 5 else
                         "C4+C2^5 only; W=3 and b=6,7 remain" if d == 6 else
                         "no universal rank-specific exclusion; the higher-generator signed and phase classification is still required"}
                        for d in range(5, 32)],
              "rank32_settled": False, "KILL": False}
    (OUT/"non_elementary_rank_ledger.json").write_text(json.dumps(ledger, indent=2)+"\n")
    uniform = {"proved_bounds": ["delta >= nu+t for arbitrary glue (round 14)",
                  "r <= c/2+floor(b/2)+dim(H_B) when every elementary discriminant block is nonalternating",
                  "six cyclic-four factors with only two residual discriminant bits have nu=2 on every admissible b=6 image"],
               "elementary_d6_new_application": "the three self-dual codes give tau<=1 for b=6,7 and tau=0 for b=8, so r<=20 on every nonalternating shape",
               "non_elementary_d6_new_application": "exclude W=1 at b=6,7 and W=3 at b=8",
               "unproved_uniform_target": "nu+t>=b-4 for arbitrary glue, or a sufficient replacement including phase constraints",
               "why_b_le_d_plus_delta_is_insufficient": "it yields r<=16+d, which is 22 or larger at all remaining d>=6",
               "all_remaining_d_closed": False, "KILL": False}
    (OUT/"uniform_bounds.json").write_text(json.dumps(uniform, indent=2)+"\n")
    producers = [ROOT/f"scripts/round15_{name}.py" for name in ("elementary", "local", "glue", "realize", "counts")]
    inputs = [ROOT/"results/round14/manifest.json", ROOT/"results/round14/verification.json",
              ROOT/"results/round14/non_elementary_d6_reduction.json", ROOT/"results/round13/non_elementary_d6_heads.json",
              ROOT/"results/round11/selfdual12.json", ROOT/"scripts/lattice_exact.py", ROOT/"scripts/round13_realize.py",
              *(ROOT/f"results/round14/d{d:02}.json" for d in range(6, 17))]
    manifest = {"status": "produced; independent verification required", "python": sys.executable,
                "elementary_d6_new_exclusion": "all nonalternating character-discriminant shapes, all H_B",
                "elementary_d6_remaining": "6<=b<=8 and at least one alternating discriminant block",
                "non_elementary_d6_new_exclusion": "all W=1 shapes and all b=8 images",
                "non_elementary_d6_remaining": "C4+C2^5, W=3, b=6 or 7",
                "new_full_realization": "D18 E7^2, b=d=6, no scalar negation; all phases have r<=20",
                "elementary_count_records": records,
                "elementary_remaining_d": list(range(6, 17)), "non_elementary_remaining_d": list(range(6, 32)),
                "new_universal_glue_rank_exclusions": 0, "rank32_settled": False, "KILL": False,
                "retained_dependencies": ["low-charge lattice bounds through rank 24", "P1 absorption",
                    "round-11 binary self-dual code classification", "round-14 image-rank and signed-head reductions",
                    "even Jordan splitting over Z localized at 2", "elementary phase compression and additive toral lemma"],
                "certificate_sha256": {str(p.relative_to(ROOT)): sha(p) for p in sorted(OUT.glob("*.json"))
                                       if p.name not in ("manifest.json", "verification.json")},
                "producer_sha256": {str(p.relative_to(ROOT)): sha(p) for p in producers},
                "input_sha256": {str(p.relative_to(ROOT)): sha(p) for p in inputs}}
    (OUT/"manifest.json").write_text(json.dumps(manifest, indent=2)+"\n")
    print(json.dumps({"exact_count_pairs": 11, "non_elementary_ranks_accounted_for": 27, "rank32_settled": False}), flush=True)


if __name__ == "__main__":
    main()
