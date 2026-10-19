#!/usr/bin/env python
"""Attach exact splitting certificates and scope the completed bounded search."""
import json
import os
from pathlib import Path
import sympy as sp

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/round4"


def main():
    assert os.environ.get("CONDA_DEFAULT_ENV") == "instrMCPdev"
    search = json.loads((OUT / "weighted_search.json").read_text())
    roots = json.loads((OUT / "neighbour_roots.json").read_text())
    radical = json.loads((OUT / "weighted_radical_screen.json").read_text())
    split = []
    for model in roots["models"]:
        if not all(c["types"] == ["D16"] for c in model["components"]):
            continue
        seed = next(s for s in search["seeds"] if s["seed"] == "D32+")
        trial = next(t for t in seed["trials"] if any(n["singular_residue"] == model["singular_residue"] for n in t["neighbours"]))
        neighbour = next(n for n in trial["neighbours"] if n["singular_residue"] == model["singular_residue"])
        E = sp.Matrix(seed["euclidean_basis"])
        P = sp.Matrix(neighbour["basis"])
        N = E.T * P
        Ni = N.inv()
        coordinates = []
        projectors = []
        partial = []
        simple_roots = []
        for component in model["components"]:
            C = sorted({j for i in component["root_indices"] for j, x in enumerate(model["roots_scaled_by_four"][i]) if x})
            assert len(C) == 16
            A = Ni * sp.diag(*[int(j in C) for j in range(32)]) * N
            assert all(x.q == 1 for x in A)
            coordinates.append(C)
            projectors.append([[int(x) for x in row] for row in A.tolist()])
            w = next(w for w in trial["code_basis_masks"] if 0 < sum(w >> j & 1 for j in C) < 16)
            partial.append(w)
            I = sp.eye(32)
            R = [I[:, C[j]] - I[:, C[j + 1]] for j in range(15)] + [I[:, C[-2]] + I[:, C[-1]]]
            assert all(x.q == 1 for r in R for x in Ni * r)
            simple_roots.append([[int(x) for x in Ni * r] for r in R])
        assert sorted(coordinates[0] + coordinates[1]) == list(range(32))
        split.append({"singular_residue": model["singular_residue"], "b": trial["b"],
                      "coordinate_factors": coordinates, "integral_projectors": projectors,
                      "D16_simple_roots_in_neighbour_basis": simple_roots,
                      "partial_sign_words": partial, "all_phase_rank_upper_bound": 20})
    assert len(split) == 2
    assert sum(m["all_excluded"] for m in radical["models"]) == 1
    stages = {"individual_toral_and_polar": 0, "known_E8_or_semispin_seed": 0,
              "combined_radical": 0, "split_semispin_partial_sign": 0}
    radical_ids = {m["singular_residue"] for m in radical["models"] if m["all_excluded"]}
    split_ids = {s["singular_residue"] for s in split}
    counts = {}
    for seed in search["seeds"]:
        for trial in seed["trials"]:
            b = trial["b"]
            counts[b] = counts.get(b, 0) + 1 + len(trial["neighbours"])
            if trial["toral_screen"]["rank21_excluded"]:
                stages["individual_toral_and_polar"] += 1
            else:
                assert seed["seed"] in ("E8^4", "D32+")
                stages["known_E8_or_semispin_seed"] += 1
            for neighbour in trial["neighbours"]:
                if neighbour["toral_screen"]["rank21_excluded"]:
                    stages["individual_toral_and_polar"] += 1
                elif neighbour["singular_residue"] in radical_ids:
                    stages["combined_radical"] += 1
                else:
                    assert neighbour["singular_residue"] in split_ids
                    stages["split_semispin_partial_sign"] += 1
    ledger = search["ledger"]
    for row in ledger:
        row["excluded_after_all_stages"] = counts[row["b"]]
        row["surviving_after_all_stages"] = 0
    result = {"scope": "all 855 explicitly listed image trials, not all II_32 actions",
              "seed_models": 15, "seed_image_trials": 555, "neighbour_image_trials": 300,
              "distinct_lattice_isometry_classes_claimed": False,
              "stages": stages, "split_models": split, "ledger": ledger,
              "all_selected_trials_excluded": True, "all_fifteen_count_points_excluded": False,
              "KILL": False}
    (OUT / "weighted_exclusions.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({k: v for k, v in result.items() if k not in ("split_models", "ledger")}))


if __name__ == "__main__":
    main()
