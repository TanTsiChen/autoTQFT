"""Independent finite checks and a transparent final certificate manifest."""
import sys
sys.dont_write_bytecode = True
from collections import Counter
import hashlib
import json
import os
from pathlib import Path
import subprocess
import numpy as np
from binary import basis, quadratic_profile, span

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / "K1/pydeps"))
from mmgroup import mat24


def read(name):
    return json.loads((ROOT / "results" / name).read_text())


def check_a1_centers_and_forms():
    raw = read("mathieu_sylow.json")
    result = read("a1_outer_bound.json")
    even = np.array([mat24.cocode_weight(x) % 2 == 0 for x in range(4096)], dtype=bool)
    fixed = {i: np.array([int(mat24.op_cocode_perm(x, p)) == x for x in range(4096)], dtype=bool)
             for i, p in enumerate(raw["permutations"]) if raw["orders"][i] == 2}
    cb = [int(mat24.gcode_to_vect(1 << i)) for i in range(12)]
    witt = {}
    for record in result["subgroups"]:
        mask = even.copy()
        for i in record["generator_indices"]:
            mask &= fixed[i]
        assert int(mask.sum()) == 2 ** record["even_center_fixed_dimension"]
        orbits = record["orbit_masks"]
        image = basis([sum(((c & o).bit_count() % 2) << i for i, o in enumerate(orbits)) for c in cb])
        assert image == tuple(record["support_check_basis"])
        words = span(image)
        cert = record["strongest_check_word"]
        assert cert in words
        cost = lambda x: x.bit_count() + x.bit_count() % 2
        assert cost(cert) == max(cost(x) for x in words)
        o, k = len(orbits), cert.bit_count()
        if (o, k) not in witt:
            q = lambda x, k=k: sum(bool((x >> (2 * i)) & 3) for i in range(k)) % 2
            witt[o, k] = quadratic_profile([1 << i for i in range(2 * o)], q)["witt_index"]
        assert witt[o, k] == record["adjoint_kernel_upper_bound"]
        assert record["total_rank_upper_bound"] == record["rank"] + record["even_center_fixed_dimension"] + witt[o, k]
    assert result["excluded_images"] == 4659 and result["unresolved_images"] == 2848
    return {"cocode_fixed_masks_exhausted": len(fixed), "cocodes_per_mask": 4096,
            "all_image_bounds_verified": len(result["subgroups"]), "quadratic_profiles_checked": len(witt)}


def verify_glue_with_gap():
    lines = ["cases := ["]
    cases = []
    for prefix in ("A3_8", "D4_6", "D6_4"):
        data = read(prefix + "_outer_bound.json")
        cases.append((data["lattice"], data["cover_group_order"], data["generator_permutations"], data["counts_by_rank"]))
    for case in read("mixed_glue_models.json")["cases"]:
        counts = Counter(r["rank"] for r in case["subgroups"])
        cases.append((case["lattice"], case["full_component_group_order"],
                      [a["code_action"] for a in case["component_automorphisms"]],
                      {str(k): v for k, v in counts.items()}))
    cases.append(("D12^2", 2, [[0, 2, 1, 3, 5, 4]], {"0": 1, "1": 1}))
    for j, (name, order, perms, count_map) in enumerate(cases):
        generators = ",".join("PermList(" + str([x + 1 for x in p]) + ")" for p in perms)
        counts = [count_map[str(i)] for i in range(len(count_map))]
        if j:
            lines.append(",")
        lines.append('rec(name:="' + name + '",order:=' + str(order) +
                     ",counts:=" + str(counts) + ",generators:=[" + generators + "])")
    lines.append("];;\n")
    (ROOT / "results/glue_verify_input.g").write_text("\n".join(lines))
    env = os.environ.copy()
    env["DYLD_LIBRARY_PATH"] = "/opt/homebrew/opt/gmp/lib:/opt/homebrew/opt/readline/lib:" + env["CONDA_PREFIX"] + "/lib"
    with (ROOT / "results/glue_gap_verification.log").open("w") as log:
        subprocess.run([str(ROOT.parent / "K1/gap/bin/gap"), "-l", str(ROOT.parent / "K1/gap/share/gap"),
                        "-q", "-A", "-T", "scripts/glue_verify.g"], cwd=ROOT, env=env,
                       stdout=log, stderr=subprocess.STDOUT, check=True, timeout=120)
    log_text = (ROOT / "results/glue_gap_verification.log").read_text()
    assert "Error" not in log_text and "Syntax error" not in log_text, log_text[:2000]
    records = read("glue_gap_verified.json")
    assert len(records) == 12
    return records


def verdicts():
    inherited = ["D24", "A2^12", "A4^6", "A6^4", "A8^3", "A12^2", "A24", "E6^4", "E8^3"]
    opened = ["A1^24", "A3^8", "A5^4D4", "A7^2D5^2", "A9^2D6", "A11D7E6",
              "D4^6", "D6^4", "D8^3", "D10E7^2"]
    rows = [{"lattice": n, "verdict": "EXCLUDED", "provenance": "inherited established input"} for n in inherited]
    rows += [{"lattice": n, "verdict": "EXCLUDED", "provenance": "K5 proof", "exact_anomaly_free_rank": 15}
             for n in ("Leech", "D16E8")]
    rows += [{"lattice": n, "verdict": "EXCLUDED", "provenance": "K5 continuation uniform proof",
              "anomaly_free_rank_upper_bound": 15} for n in ("D12^2", "A17E7", "A15D9")]
    rows += [{"lattice": n, "verdict": "OPEN", "rank16_excluded": False} for n in opened]
    assert len(rows) == len({r["lattice"] for r in rows}) == 24
    out = {"KILL": False, "B905_fully_resolved_at_c24": False, "new_full_exclusions": 5,
           "continuation_full_exclusions": ["D12^2", "A17E7", "A15D9"],
           "inherited_full_exclusions": 9, "open_Niemeier_cases": 10, "lattices": rows,
           "restricted_results": {
               "D4^6": {"connected_exact_rank": 15, "full_group_upper_bound": 17,
                          "excluded_nontrivial_component_images": 12,
                          "unresolved_nontrivial_component_images": 52},
               "A1^24": {"connected_central_rank_at_least_3_excluded": True,
                           "remaining_connected_rank16_adjoint_rank_at_least": 14,
                           "excluded_component_images_in_M24_Sylow": 4690},
               "A3^8": {"connected_rank_upper_bound": 15, "excluded_component_images_in_cover": 99,
                          "full_group_rank_upper_bound": 18},
               "D6^4": {"excluded_component_images": 7, "total_component_images": 14,
                          "rank16_candidate_central_rank_at_most": 1},
               "D8^3": {"rank16_candidate_central_rank_at_most": 1}}}
    (ROOT / "results/verdicts.json").write_text(json.dumps(out, indent=2) + "\n")
    return out


def main():
    assert os.environ.get("CONDA_DEFAULT_ENV") == "instrMCPdev", "Use the requested testing environment."
    leech = read("leech_bound.json")
    for path, digest in leech["input_sha256"].items():
        assert hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == digest
    d16 = read("d16e8_bound.json")
    assert len(d16["rank6_E8_functions"]) == 12 and d16["rank5_hyperplanes_tested"] == 756
    assert d16["charge16_bound"]["semispin32_anomaly_free_rank"] == 10
    assert d16["charge16_bound"]["radical_anomaly_counts"] == {"0": 64, "1": 64}
    # Independent generating-function check for the RM(1,4)^3 witness.
    weights = Counter({0: 1})
    for _ in range(3):
        nxt = Counter()
        for a, c in weights.items():
            for b, d in ((0, 1), (8, 30), (16, 1)):
                nxt[a + b] += c * d
        weights = nxt
    assert dict(weights) == {int(k): v for k, v in d16["rank15_sign_code"]["weight_enumerator"].items()}
    assert sum(weights.values()) == 32768
    d4 = read("d4_triality.json")
    assert d4["connected_D4_6_exact_anomaly_free_rank"] == 15
    assert len(d4["models"]) == 9
    assert all(m["minimum_singular_codimension_over_triality"] <= 1 for m in d4["models"])
    a1_inner = read("a1_inner_reduction.json")
    assert a1_inner["even_cocode_weight2_subspaces_by_rank"] == {"0": 1, "1": 276, "2": 2024, "3": 0}
    a1 = check_a1_centers_and_forms()
    gap = verify_glue_with_gap()
    continuation = read("uniform_verification.json")
    assert continuation["all_checks_passed"] and continuation["open_Niemeier_cases"] == 10
    status = verdicts()
    assert len((ROOT / "final_message.md").read_text()) < 2500
    paths = list((ROOT / "scripts").glob("*.py")) + list((ROOT / "scripts").glob("*.g"))
    paths += [ROOT / "K5_REPORT.tex"]
    paths += [ROOT / "results" / p for p in ("leech_bound.json", "leech_model.json", "d16e8_bound.json",
              "a1_outer_bound.json", "a1_inner_reduction.json", "d4_triality.json", "A3_8_outer_bound.json",
              "D4_6_outer_bound.json", "D6_4_outer_bound.json", "verdicts.json",
              "D4_6_uniform_bound.json", "D12_2_uniform_exclusion.json", "A17E7_uniform_exclusion.json", "A15D9_uniform_exclusion.json",
              "D6_4_uniform_bound.json", "SO12_projective_covers.json", "A3_8_uniform_bound.json",
              "A3_8_neighbor_refinement.json", "A1_24_uniform_neighbors.json", "mixed_glue_models.json",
              "D8_3_central_neighbors.json", "uniform_verification.json")]
    out = {"all_checks_passed": True, "environment": os.environ["CONDA_DEFAULT_ENV"],
           "python_version": sys.version, "a1_independent_checks": a1, "independent_GAP_checks": gap,
           "continuation_independent_checks": {k: v for k, v in continuation["checks"].items() if k != "D12_lattice"},
           "new_full_exclusions": status["new_full_exclusions"], "open_cases": status["open_Niemeier_cases"],
           "B905_fully_resolved": False,
           "sha256": {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}}
    (ROOT / "results/verification.json").write_text(json.dumps(out, indent=2) + "\n")
    print(json.dumps({k: v for k, v in out.items() if k != "sha256"}, indent=2))


if __name__ == "__main__":
    main()
