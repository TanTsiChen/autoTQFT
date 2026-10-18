"""Exact count certificates, branch ledger and reproducible round-16 manifest."""
from pathlib import Path
import hashlib
import json
import sys
import sympy as sp

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/round16"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    assert Path(sys.prefix).name == "instrMCPdev"
    OUT.mkdir(exist_ok=True)
    local = [json.loads((OUT/f"non_elementary_d6_b{b}_ten_blocks.json").read_text()) for b in (7, 6)]
    assert all(x["all_ten_block_cases_excluded"] for x in local)
    records = []
    for d in range(6, 17):
        rec = json.loads((ROOT/f"results/round15/d{d:02}.json").read_text())
        rec["round16_branch_exclusions"] = ["independent signs, alternating length-two discriminants, and no one- or two-block glue imply r<=20"] if d in (6, 7, 8) else []
        rec["round16_note"] = "the new support-sensitive theorem does not give an unconditional inequality in these five count variables; exact count optimum remains feasible"
        A, rhs, x, y, objective = [sp.Matrix(rec[k]) for k in ("rows", "rhs", "integer_primal", "rational_dual", "objective")]
        assert all(v >= 0 for v in rhs-A*x) and all(v >= 0 for v in y)
        assert A.T*y == objective and (x.T*objective)[0] == (y.T*rhs)[0] == 15+d
        (OUT/f"d{d:02}.json").write_text(json.dumps(rec, indent=2)+"\n")
        records.append({"d": d, "LP_and_ILP_optimum": 15+d})
    ledger = {"scope": "all requested non-elementary ranks; OPEN is not an infeasibility certificate",
              "ranks": [{"d": d, "status": "CLOSED" if d == 5 else "OPEN",
                         "certified_scope": "all realizations, by round 12" if d == 5 else
                         "C4+C2^5 only; W=3, b=6 or 7, at most nine character blocks" if d == 6 else
                         "no universal rank-specific exclusion; higher-generator signed-glue and full-phase classification still required"}
                        for d in range(5, 32)], "rank32_settled": False, "KILL": False}
    (OUT/"non_elementary_rank_ledger.json").write_text(json.dumps(ledger, indent=2)+"\n")
    manifest = {"status": "produced; independent verification required", "python": sys.executable,
                "elementary_d6_new_exclusion": "entirely alternating length-two branch with no two-block glue; every lattice and gluing, both possible rank partitions",
                "higher_elementary_branch_applications": [7, 8],
                "uniform_theorem": "r<=5c/8 for independent alternating length-two blocks and no one- or two-block glue",
                "uniform_theorem_is_unrestricted": False,
                "non_elementary_d6_new_exclusion": "all ten-character-block cases at b=6 and b=7",
                "non_elementary_d6_remaining": "C4+C2^5, W=3, b=6 or 7, at most nine character blocks",
                "non_elementary_image_batches": [{"b": row["b"], "images": row["total_images"],
                                                   "orbits": len(row["records"]), "counts": row["counts"]} for row in local],
                "new_full_realization": "D4^6 D8, b=d=7; every phase and toral completion has r<=20",
                "elementary_count_records": records,
                "elementary_remaining_d": list(range(6, 17)), "non_elementary_remaining_d": list(range(6, 32)),
                "new_universal_glue_rank_exclusions": 0, "rank32_settled": False, "KILL": False,
                "retained_dependencies": ["low-charge lattice bounds through rank 24", "P1 absorption",
                    "round-14 and round-15 signed-head reductions", "local Jordan splitting and coupled-pair carrier normalization",
                    "elementary radical phase equations and shift-space Gauss sum", "hyperbolic absorption", "Liu triply-even code bound"]}
    producers = [ROOT/f"scripts/round16_{name}.py" for name in ("glue", "realize", "uniform", "counts")]
    inputs = [ROOT/"results/round15/manifest.json", ROOT/"results/round15/verification.json",
              ROOT/"results/round15/non_elementary_d6_b8.json",
              ROOT/"results/round13/elementary_d6_realization.json", ROOT/"results/round10/cube_d4.json",
              *(ROOT/f"scripts/{name}.py" for name in ("lattice_exact", "round9_phase", "round15_local", "round15_glue")),
              *(ROOT/f"results/round15/d{d:02}.json" for d in range(6, 17))]
    manifest["certificate_sha256"] = {str(p.relative_to(ROOT)): sha(p) for p in sorted(OUT.glob("*.json")) if p.name not in ("manifest.json", "verification.json")}
    manifest["producer_sha256"] = {str(p.relative_to(ROOT)): sha(p) for p in producers}
    manifest["input_sha256"] = {str(p.relative_to(ROOT)): sha(p) for p in inputs}
    (OUT/"manifest.json").write_text(json.dumps(manifest, indent=2)+"\n")
    print(json.dumps({"exact_count_pairs": 11, "non_elementary_ranks_accounted_for": 27, "rank32_settled": False}), flush=True)


if __name__ == "__main__":
    main()
