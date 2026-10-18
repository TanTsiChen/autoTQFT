"""Batches and exact re-solved count constraints; no all-lattice claim."""
from itertools import product
from pathlib import Path
import hashlib
import json
import sys

import sympy as sp

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/round10"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    assert Path(sys.prefix).name == "instrMCPdev"
    common = json.loads((ROOT / "results/round9/templates.json").read_text())
    templates = {i: json.loads((OUT / f"template{i}.json").read_text()) for i in range(1, 5)}
    gram = sp.diag(*([sp.Matrix(common["gram"])]*4))
    records = []
    for d in range(5, 17):
        original = json.loads((ROOT / f"results/round9/d{d:02}.json").read_text())
        kinds = original["factor_templates"]
        combinations_checked = 0
        for groups in product(*(templates[t]["groups"] for t in kinds)):
            quadratic = [g["quadratic_hyperplane"] for g in groups if g["quadratic_hyperplane"]]
            for h in quadratic:
                assert not any(h["radical_values"])
                assert h["gauss_sum"] == 2**(h["hyperplane_dimension"]-h["polar_rank"]//2)
                assert 1+h["isotropic_dimension_bound"] == 5
            codes = [g["hamming_model"] for g in groups if g["hamming_model"]]
            assert len(quadratic)+len(codes) == 4
            assert sum(1+h["isotropic_dimension_bound"] for h in quadratic)+5*len(codes) == 20
            combinations_checked += 1
        failure = next((i, j, x) for i, kind in enumerate(kinds)
            for j, x in enumerate(common["templates"][str(kind)]["lift_extension"]["images"])
            if x["anomaly"])
        factor, word, failed = failure
        old_lp = original["count_LP_certificate"]
        rows = old_lp["rows"]+[[0, 0, 1, 0, 0], [0, 0, 1, 0, 1], [1, 0, 1, 0, 0]]
        rhs = old_lp["rhs"]+[2*d-1, 15+d, 4*d-2]
        point = [2*d, 0, 2*d-2, d-1, 17-d]
        dual = [0]*7+[1, 0]
        A, x, y = sp.Matrix(rows), sp.Matrix(point), sp.Matrix(dual)
        objective = sp.Matrix([0, 0, 1, 0, 1])
        assert all(v >= 0 for v in sp.Matrix(rhs)-A*x)
        assert A.T*y == objective and (objective.T*x)[0] == 15+d
        rec = {"d": d, "scope": "all phases on the saved E8^4 image; count bounds have their own scope",
            "gram": [list(map(int, gram.row(i))) for i in range(32)],
            "factor_templates": kinds, "glue_index": 2**d, "even": True, "unimodular": True,
            "image_rank": original["b"], "target_toral_rank": original["k_target"],
            "certified_toral_rank_upper_bound": 20-original["b"], "rank_upper_bound": 20,
            "maximal_lift_group_products_covered": combinations_checked,
            "original_section_type_failure": {"factor": factor, "local_image_word": word,
                "type_numerator": failed["type_numerator"], "residue_mod8": failed["type_numerator"] % 8},
            "full_phase_rank21_status": "INFEASIBLE on this lattice/image",
            "count_certificate": {"scope": "c=32, no unimodular character component, H_B=0; inherited low-charge bound retained",
                "variable_order": old_lp["variable_order"], "rows": rows, "rhs": rhs,
                "objective": list(map(int, objective)), "integer_primal": point, "rational_dual": dual,
                "LP_and_ILP_optimum": 15+d,
                "target_r21_status": "INFEASIBLE" if d == 5 else "FEASIBLE count relaxation",
                "primal_is_full_lattice_phase_data": False},
            "all_lattices_at_this_elementary_d_excluded": d == 5, "KILL": False}
        (OUT / f"d{d:02}.json").write_text(json.dumps(rec, indent=2)+"\n")
        records.append({k: rec[k] for k in ["d", "image_rank", "rank_upper_bound", "maximal_lift_group_products_covered"]})
        print(json.dumps({**records[-1], "new_count_optimum": 15+d}), flush=True)
    exceptional = []
    for w in [0, 8, 10]:
        for s in range(max(4, w), 11):
            for a in range(2*s-w, 11):
                for t in range(1, 6):
                    if s > 2**(t-1) or t >= s:
                        continue
                    if s == 5:  # affine rows contain 1; a codimension-one even code cannot
                        continue
                    if w == 8 and s == 8 and t != 4:
                        continue
                    if t+10-a >= 6:
                        exceptional.append({"w": w, "s": s, "a_support": a, "affine_rank": t,
                                            "image_rank_upper_bound": t+10-a})
    assert exceptional == [{"w": 8, "s": 8, "a_support": 8, "affine_rank": 4, "image_rank_upper_bound": 6}]
    boundary = {"elementary_d": 5, "rank": 32, "status": "EXCLUDED for r>=21",
        "H_B_zero": "r<=21; equality pairs every length-one block into a unimodular two-character summand",
        "H_B_nonzero_survivors": exceptional,
        "nonzero_self_pairing_support_minimum": 8,
        "small_even_support_contradictions": [
            {"support": w, "minimum_affine_rank": (w-1).bit_length()+1,
             "self_orthogonal_rank_upper_bound": w//2} for w in [2, 4, 6]],
        "rank8_pair_component_ranks": [[1, 7], [7, 1]],
        "larger_pair_ranks_excluded_by_strict_peeling": [16, 24],
        "dependencies": ["positive even-unimodular rank divisibility and E8 uniqueness",
            "signature/Brown invariant for a discriminant of order two",
            "previously retained anomaly-free lattice rank bound through rank 24",
            "new independently checked P1 lift/anomaly table and hyperbolic absorption"],
        "non_elementary_d5_excluded": False}
    (OUT / "elementary_d5.json").write_text(json.dumps(boundary, indent=2)+"\n")
    low_support = []
    for n in range(2, 33, 2):
        for relation_size in range(n+1):
            if relation_size == 0:
                B = [1 << j for j in range(n)]
                fixed = 0
            else:
                B = [(1 << j) | 1 for j in range(1, relation_size)]
                B += [1 << j for j in range(relation_size, n)]
                fixed = int(relation_size == 1)
            selected = B[0]
            forcing = []
            for j in range(n):
                if (selected | fixed) >> j & 1:
                    continue
                k = next(k for k, v in enumerate(B) if v >> j & 1)
                assert k != 0 and (selected | B[k]).bit_count() <= 3
                forcing.append([j, k])
            assert selected and (selected | fixed).bit_count() <= 2
            low_support.append({"n": n, "relation_size": relation_size,
                "B_basis": B, "selected_generator": 0,
                "forced_zero_phase_coordinates": forcing,
                "remaining_square_support": selected | fixed,
                "forced_one_coordinates": selected})
    (OUT / "codimension_one.json").write_text(json.dumps({
        "scope": "self-dual I_n glue; a full or codimension-one sign image forces paired glue",
        "models": low_support, "models_count": len(low_support),
        "rank32_consequence": "u=2d and b>=2d-1 impossible for d>=5",
        "new_integer_cut": "u+b<=4d-2"}, indent=2)+"\n")
    manifest = {"status": "produced; independent verification required", "python": sys.executable,
        "saved_round9_images_excluded": 12, "records": records,
        "local_maximal_lift_groups": sum(x["maximal_elementary_groups"] for x in templates.values()),
        "local_group_element_instances": sum(len(g["elements"]) for x in templates.values() for g in x["groups"]),
        "elementary_d5_excluded": True, "elementary_remaining_d": list(range(6, 17)),
        "non_elementary_remaining_d": list(range(5, 32)),
        "rank32_settled": False, "KILL": False,
        "inherited_E8_anomaly_classification_used_for_saved_images": False,
        "Liu_code_bound_retained": True, "low_charge_lattice_theorems_retained_for_d5": True,
        "input_sha256": {str(p.relative_to(ROOT)): sha(p) for p in sorted((ROOT / "results/round9").glob("*.json"))},
        "certificate_sha256": {p.name: sha(p) for p in sorted(OUT.glob("*.json")) if p.name != "manifest.json"}}
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=2)+"\n")


if __name__ == "__main__":
    main()
