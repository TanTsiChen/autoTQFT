"""Refresh every open elementary count rank with the independent-sign cut."""
from pathlib import Path
import hashlib
import json
import sys
import sympy as sp

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/round12"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    assert Path(sys.prefix).name == "instrMCPdev"
    OUT.mkdir(exist_ok=True)
    records = []
    for d in range(6, 17):
        old = json.loads((ROOT / f"results/round11/d{d:02}.json").read_text())
        rows, rhs = old["rows"]+[[-30, -30, 32, 0, 1]], old["rhs"]+[16+2*d]
        primal, dual = old["integer_primal"], old["rational_dual"]+[0]
        A, x, y = sp.Matrix(rows), sp.Matrix(primal), sp.Matrix(dual)
        objective = sp.Matrix([0, 0, 1, 0, 1])
        assert all(v >= 0 for v in sp.Matrix(rhs)-A*x)
        assert all(v >= 0 for v in y) and A.T*y == objective
        assert (objective.T*x)[0] == (sp.Matrix(rhs).T*y)[0] == 15+d
        data = {"d": d, "scope": "necessary relaxation for r>=21, elementary glue, H_B=0, no unimodular character blocks; forbidden determinant-two pairs excluded",
            "variables": old["variables"], "rows": rows, "rhs": rhs,
            "objective": list(objective), "integer_primal": primal, "rational_dual": dual,
            "LP_and_ILP_optimum": 15+d, "r21_count_status": "FEASIBLE",
            "new_cut": "32b-30(u+v)+k <=16+2d; when h=u+v=b, delta>=2b-2d",
            "independent_sign_b_excluded_at_r21": list(range(2*d-4, 2*d+1)),
            "primal_is_full_lattice_phase_data": False, "all_lattices_at_this_d_excluded": False}
        (OUT / f"d{d:02}.json").write_text(json.dumps(data, indent=2, default=int)+"\n")
        records.append({"d": d, "LP_and_ILP_optimum": 15+d})
    files = sorted(p for p in OUT.glob("*.json") if p.name not in ("manifest.json", "verification.json"))
    producers = [ROOT / f"scripts/round12_{name}.py" for name in ("non_elementary", "elementary", "counts")]
    inputs = [ROOT / "results/round11/manifest.json", ROOT / "results/round11/non_elementary_d5.json",
        ROOT / "scripts/lattice_exact.py", *(ROOT / f"results/round11/d{d:02}.json" for d in range(6, 17))]
    manifest = {"status": "produced; independent verification required", "python": sys.executable,
        "non_elementary_d5_excluded": True, "new_universal_glue_rank_exclusions": 1,
        "non_elementary_local_phase_contradictions": 1536,
        "new_elementary_d6_realization": "D4^4 plus D8^2; full image has one maximal elementary lift group; rank bound 20",
        "elementary_count_records": records, "elementary_remaining_d": list(range(6, 17)),
        "non_elementary_remaining_d": list(range(6, 32)), "rank32_settled": False, "KILL": False,
        "uniform_bound_status": "independent-sign branch strengthened; r<=20 for every remaining d is unproved",
        "retained_dependencies": ["round-11 boundary classification", "low-charge lattice bounds through rank 24",
            "P1 absorption", "Liu triply-even code bound", "hyperbolic absorption"],
        "certificate_sha256": {str(p.relative_to(ROOT)): sha(p) for p in files},
        "producer_sha256": {str(p.relative_to(ROOT)): sha(p) for p in producers},
        "input_sha256": {str(p.relative_to(ROOT)): sha(p) for p in inputs}}
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=2)+"\n")
    print(json.dumps({"elementary_count_optima": records, "non_elementary_remaining": "6..31", "KILL": False}), flush=True)


if __name__ == "__main__":
    main()
