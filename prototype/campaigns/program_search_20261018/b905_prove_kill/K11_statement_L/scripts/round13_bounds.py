"""Exact count updates and the new six-generator discriminant obstruction."""
from collections import Counter
from pathlib import Path
import hashlib
import json
import sys

import sympy as sp
from lattice_exact import binary_basis, binary_kernel, binary_span

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/round13"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def signed_bounds():
    data = json.loads((OUT / "non_elementary_d6_heads.json").read_text())
    obstructions = []
    for index, rec in enumerate(data["survivors"]):
        e = rec["double_rank"]
        if e == 3:
            R = data["double_relations"][rec["relations"]]
            active = rec["active_characters"]
            heads = [rec["heads"][str(x)][0] for x in active]
            assert len(active) == 7 and all(len(rec["heads"][str(x)]) == 1 for x in active)
            assert all(len(binary_basis(heads[:i]+heads[i+1:])) == 6 for i in range(7))
            assert all(v not in binary_span(R) for v in heads)
            a = binary_kernel(R, 6)[0]
            value = 0
            for v in heads:
                if (v & a).bit_count() % 2:
                    value ^= v
            assert value
            b = value & -value
            assert sum((v & a).bit_count() % 2 * ((v & b).bit_count() % 2) for v in heads) % 2 == 1
            obstructions.append({"survivor": index, "head_vectors": heads,
                "generic_character_parity": a, "even_character_functional": b,
                "pairing_twice_mod2": 1})
    assert len(obstructions) == 30
    result = {"scope": "six-generated actual character glue, arbitrary positive rank",
        "max_double_rank_in_head_relaxation": 3,
        "exponent_bound": 4,
        "exponent_reason": "e<=2 uses the small-generator lemma on 2T; at e=3 seven mandatory nonzero double heads contradict its four-character description if 4T is nonzero",
        "double_rank_three_gluing_obstructions": obstructions,
        "pairing_reason": "every active block has one order-four generator modulo order-two elements; their odd inverse pairing coefficients are all 1 mod 2, so isotropy requires sum_v (a.v)(b.v)=0",
        "possible_non_elementary_invariant_factors": [[4]+[2]*5, [4, 4]+[2]*4],
        "all_non_elementary_d6_excluded": False, "KILL": False}
    (OUT / "non_elementary_d6_bounds.json").write_text(json.dumps(result, indent=2)+"\n")
    print(json.dumps({"non_elementary_d6_types": result["possible_non_elementary_invariant_factors"],
        "e3_glue_contradictions": 30}), flush=True)


def counts():
    records = []
    for d in range(6, 17):
        old = json.loads((ROOT / f"results/round12/d{d:02}.json").read_text())
        rows, rhs = old["rows"]+[ [2, 2, 0, 0, 0] ], old["rhs"]+[4*d]
        # On h=b the partner-capacity bound gives 2b<=3d. On h>=b+1
        # the big-M inequality follows from b<=2d and d<=16.
        rows.append([-32, -32, 34, 0, 0]); rhs.append(3*d)
        point = old["integer_primal"]
        if d == 6:
            rows.append([0, 0, 1, 0, 0]); rhs.append(9)
            point = [0, 6, 6, 0, 15]
        dual = [0]*len(rows)
        dual[7] = 1
        A, x, y, c = sp.Matrix(rows), sp.Matrix(point), sp.Matrix(dual), sp.Matrix([0, 0, 1, 0, 1])
        assert all(v >= 0 for v in sp.Matrix(rhs)-A*x)
        assert A.T*y == c and (c.T*x)[0] == (sp.Matrix(rhs).T*y)[0] == 15+d
        rec = {"d": d, "scope": old["scope"], "variables": old["variables"],
            "rows": rows, "rhs": rhs, "objective": list(c), "integer_primal": point,
            "rational_dual": dual, "LP_and_ILP_optimum": 15+d,
            "new_constraints": ["independent character signs force elementary glue",
                "without determinant-two pairs, independent signs imply b<=floor(3d/2)"]+
                (["every elementary d=6 rank-32 counterexample has b<=9"] if d == 6 else []),
            "r21_count_status": "FEASIBLE", "primal_is_full_lattice_phase_data": False,
            "all_lattices_at_this_d_excluded": False}
        (OUT / f"d{d:02}.json").write_text(json.dumps(rec, indent=2, default=int)+"\n")
        records.append({"d": d, "LP_and_ILP_optimum": 15+d})
    branches = []
    for d in range(6, 32):
        branches.append({"d": d, "elementary": "OPEN" if d <= 16 else "IMPOSSIBLE: 2d<=32",
            "non_elementary": "OPEN; two abstract group types remain" if d == 6 else "OPEN",
            "independent_character_signs_non_elementary": "IMPOSSIBLE: (1-s_i)L=2 projection_i(L) is contained in L_i",
            "uniform_rank20_bound_proved": False})
    uniform = {"scope": "any actual elementary lift section with all character signs independent",
        "general_non_elementary_branch_impossible": True,
        "elementary_partner_capacity": "t<=2d-t in the absence of determinant-two pairs; t>=2b-2d, hence 2b<=3d",
        "rank32_independent_branch": "r<=16+2d-b for b>d, retaining the determinant-two sign cost",
        "all_remaining_d": branches, "KILL": False}
    (OUT / "uniform_bounds.json").write_text(json.dumps(uniform, indent=2)+"\n")
    inputs = [ROOT / "results/round12/manifest.json", ROOT / "results/round11/selfdual12.json",
        ROOT / "results/round11/phase_code_8.json", ROOT / "results/round11/phase_code_12.json",
        ROOT / "scripts/lattice_exact.py", ROOT / "scripts/round9_phase.py",
        ROOT / "scripts/round11_glue.py", *(ROOT / f"results/round12/d{d:02}.json" for d in range(6, 17))]
    producers = [ROOT / f"scripts/round13_{name}.py" for name in ("elementary", "signed", "realize", "bounds")]
    certificates = sorted(p for p in OUT.glob("*.json") if p.name not in ("manifest.json", "verification.json"))
    manifest = {"status": "produced; independent verification required", "python": sys.executable,
        "elementary_d6_new_exclusion": "all b>=10, all discriminant shapes and H_B",
        "mixed_shortened_codes": 11475, "mixed_phase_contradictions": 1992,
        "non_elementary_signed_cases": 1056176, "signed_survivors": 19579,
        "non_elementary_d6_possible_groups": [[4]+[2]*5, [4, 4]+[2]*4],
        "new_full_realization": "D4^5 D12, d=b=6, all phases have r<=20",
        "elementary_count_records": records, "elementary_remaining_d": list(range(6, 17)),
        "non_elementary_remaining_d": list(range(6, 32)), "rank32_settled": False, "KILL": False,
        "new_universal_glue_rank_exclusions": 0,
        "retained_dependencies": ["low-charge lattice bounds through rank 24", "P1 absorption",
            "small-generator signed-glue lemma", "round-11 length-12 phase audit", "Liu triply-even code bound", "hyperbolic absorption"],
        "certificate_sha256": {str(p.relative_to(ROOT)): sha(p) for p in certificates},
        "producer_sha256": {str(p.relative_to(ROOT)): sha(p) for p in producers},
        "input_sha256": {str(p.relative_to(ROOT)): sha(p) for p in inputs}}
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=2)+"\n")


def main():
    assert Path(sys.prefix).name == "instrMCPdev"
    signed_bounds()
    counts()


if __name__ == "__main__":
    main()
