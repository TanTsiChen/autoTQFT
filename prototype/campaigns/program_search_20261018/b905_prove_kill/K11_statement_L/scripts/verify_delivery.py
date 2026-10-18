"""Check final report, artifact hashes, status wording, and reproduction files."""
from pathlib import Path
import hashlib
import json
import re
import sys
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    assert Path(sys.prefix).name == "instrMCPdev"
    verification = json.loads((ROOT / "results/verification.json").read_text())
    assert verification["status"] == "passed"
    assert verification["group_element_instances_verified"] == 1312832
    continuation = json.loads((ROOT / "results/continuation_verification.json").read_text())
    assert continuation["status"] == "passed"
    assert continuation["independently_reenumerated_root_phase_maps"] == 339968
    assert continuation["unexcluded_neighbour_images_after_all_stages"] == 0
    round3 = json.loads((ROOT / "results/round3_verification.json").read_text())
    assert round3["status"] == "passed"
    assert round3["group_elements_verified"] == 32
    assert round3["phase_group_equations_verified"] == 8192
    assert round3["lift_classes_independently_exhausted"] == 2048
    assert round3["maximum_rank_for_this_image"] == 5
    round4 = json.loads((ROOT / "results/round4_verification.json").read_text())
    assert round4["status"] == "passed"
    assert round4["lattices_verified"] == 308
    assert round4["complete_transported_actions_verified"] == 8
    assert round4["exact_type_congruences_verified"] == 6208
    assert round4["generator_square_checks"] == 70
    assert round4["generator_commutator_checks"] == 290
    round5 = json.loads((ROOT / "results/round5_verification.json").read_text())
    assert round5["status"] == "passed"
    assert round5["subspaces_covered"] == 8283458
    assert round5["subspaces_independently_enumerated"] == 831982
    assert round5["not_excluded"] == 0
    assert round5["hyperbolic_absorption_small_form_checks"] == 75
    assert round5["inherited_low_charge_reports_hashed"] == 4
    round6 = json.loads((ROOT / "results/round6_bw_verification.json").read_text())
    assert round6["status"] == "passed"
    assert round6["subspaces_covered_by_proof"] == 134732283882873635911
    assert round6["exceptional_images_checked"] == 63 and round6["not_excluded"] == 0
    assert round6["independent_low_subspace_counts"] == [651, 9765, 9765, 1953]
    lattice6 = json.loads((ROOT / "results/round6_lattice_verification.json").read_text())
    assert lattice6["status"] == "passed" and lattice6["catalogue_images_verified"] == 125
    assert lattice6["catalogue_lattices"] == 15 and lattice6["neighbour_trials"] == 16
    assert lattice6["tensor_rank"] == 20 and lattice6["all_rank32_lattices_exhausted"] is False
    for record in [round6, lattice6]:
        for name, digest in record["result_sha256"].items():
            assert sha(ROOT / "results" / name) == digest, name
    for name, digest in lattice6["source_sha256"].items():
        assert sha(ROOT / name) == digest, name
    patterns6 = json.loads((ROOT / "results/round6_patterns.json").read_text())
    assert patterns6["rank_multisets_with_at_least_six_characters"] == 7518
    assert patterns6["all_compatible_patterns_enumerated"] is False
    assert patterns6["first_open_lattice_rank"] == 32
    round7 = json.loads((ROOT / "results/round7_verification.json").read_text())
    assert round7["status"] == "passed"
    assert round7["rank_multisets_with_verified_lattice_witnesses"] == 7518
    assert round7["pattern_image_rank_pairs_verified"] == 43230
    assert round7["component_templates_verified"] == 40
    assert round7["primitive_component_checks"] == 81243
    assert round7["local_discriminant_gauss_sum_elements"] == 292
    assert round7["small_glue_cases_independently_enumerated"] == 198
    assert round7["small_glue_deletion_survivors"] == 13
    assert round7["non_elementary_d4_excluded_at_c32"] is True
    assert round7["elementary_d4_excluded_at_c32"] is False
    assert round7["rank32_settled"] is False and round7["all_realizations_classified"] is False
    for name, digest in round7["result_sha256"].items():
        assert sha(ROOT / "results" / name) == digest, name
    for name, digest in round7["certificate_sha256"].items():
        assert sha(ROOT / name) == digest, name
    round8 = json.loads((ROOT / "results/round8_verification.json").read_text())
    assert round8["status"] == "passed"
    assert round8["bilinear_types"] == 7 and round8["representative_cases"] == 266
    assert round8["labelled_cases_covered"] == 1074339
    assert round8["linear_contradictions_checked"] == 416
    assert round8["elementary_d4_excluded_at_c32"] is True
    assert round8["shift_space_models"] == 19
    assert round8["square_compatible_fixed_characters_checked"] == 472
    assert round8["toral_orbit_vertices_without_elementary_glue"] == 270
    assert round8["d5_triple_and_radical_assignment_checked"] is True
    assert round8["d5_boundary_example_is_a_KILL"] is False
    assert round8["rank32_settled"] is False and round8["rank32_remaining_glue"] == "d >= 5"
    for name, digest in round8["result_sha256"].items():
        assert sha(ROOT / "results" / name) == digest, name
    round9 = json.loads((ROOT / "results/round9_verification.json").read_text())
    assert round9["status"] == "passed"
    assert round9["elementary_d_verified"] == list(range(5, 17))
    assert round9["per_d_feasibility_certificates"] == 12
    assert round9["exact_rational_LP_dual_and_integer_primal_pairs_checked"] == 12
    assert round9["image_elements_checked"] == 131584
    assert round9["glue_elements_checked"] == 131040
    assert round9["integer_linear_equations_checked"] == 16470
    assert round9["actual_local_lift_elements_checked"] == 32
    assert round9["actual_local_lift_coordinate_group_laws"] == 2816
    assert round9["actual_local_type_congruences_checked"] == 32
    assert round9["tensor_rank32_permutation_cases_checked"] == 4
    assert round9["rank32_settled"] is False and round9["KILL"] is False
    assert round9["all_r21_candidates_are_only_relaxation_data"] is True
    assert round9["no_rank32_lattice_case_closed_by_d_alone"] is True
    assert round9["inherited_classification_independently_rerun"] is False
    for name, digest in round9["result_sha256"].items():
        assert sha(ROOT / "results" / name) == digest, name
    for key in ["certificate_sha256", "source_sha256"]:
        for name, digest in round9[key].items():
            assert sha(ROOT / name) == digest, name
    round10 = json.loads((ROOT / "results/round10_verification.json").read_text())
    assert round10["status"] == "passed"
    assert round10["maximal_lift_groups"] == 12
    assert round10["local_group_element_instances"] == 3328
    assert round10["quadratic_models"] == 7 and round10["code_models"] == 5
    assert round10["saved_rank32_images_excluded"] == 12
    assert round10["lift_group_products_covered"] == 5474
    assert round10["cube_images"] == 256 and round10["cube_type_coefficient_checks"] == 77056
    assert round10["cube_root_code_words"] == 65536
    assert round10["codimension_one_support_models"] == 288
    assert round10["exact_LP_ILP_pairs"] == 12
    assert round10["elementary_d5_excluded"] is True
    assert round10["elementary_remaining_d"] == list(range(6, 17))
    assert round10["non_elementary_remaining_d"] == list(range(5, 32))
    assert round10["rank32_settled"] is False and round10["KILL"] is False
    assert round10["twisted_character_orbifold_computation_performed"] is False
    for key in ["certificate_sha256", "producer_sha256"]:
        for name, digest in round10[key].items():
            assert sha(ROOT / name) == digest, name
    for name, digest in round5["result_sha256"].items():
        assert sha(ROOT / "results" / name) == digest, name
    round5_inputs = json.loads((ROOT / "results/round5_inputs.json").read_text())
    for source in round5_inputs["records"]:
        assert sha(ROOT / source["archive"]) == source["sha256"]
    for name, digest in round4["result_sha256"].items():
        assert sha(ROOT / "results" / name) == digest, name
    for name, digest in round3["result_sha256"].items():
        assert sha(ROOT / "results" / name) == digest, name
    for name, digest in continuation["result_sha256"].items():
        assert sha(ROOT / "results" / name) == digest, name
    for name, digest in verification["result_sha256"].items():
        assert sha(ROOT / "results" / name) == digest, name
    inputs = json.loads((ROOT / "results/certificates.json").read_text())["input_sha256"]
    for name, digest in inputs.items():
        assert sha(ROOT / name) == digest, name
    message = (ROOT / "final_message.md").read_text()
    assert len(message) < 2500
    assert "remains OPEN" in message and "No B905 KILL" in message
    tex = ROOT / "K11_REPORT.tex"
    assert "Statement L is neither proved in full nor refuted" in tex.read_text()
    assert not any(x < 32 and x not in [9, 10] for x in tex.read_bytes())
    log = (ROOT / "results/K11_REPORT.log").read_text()
    assert not re.search(r"Overfull|Underfull|Warning|Undefined control sequence|undefined references", log)
    build = json.loads((ROOT / "results/latex_build.json").read_text())
    pdf = ROOT / "results/K11_REPORT.pdf"
    assert build["exit_code"] == 0 and build["tex_sha256"] == sha(tex)
    assert build["pdf_sha256"] == sha(pdf)
    reader = PdfReader(pdf)
    assert len(reader.pages) == build["rendered_pages"]
    assert "Statement L remains open" in reader.pages[0].extract_text()
    assert len(list((ROOT / "results/report_pages").glob("page-*.png"))) == len(reader.pages)
    pending = [line for line in (ROOT / "TODO.md").read_text().splitlines() if "[ ]" in line]
    assert pending == [
        "- [ ] Resolve Statement L uniformly for all d, or construct and exactly verify a strict counterexample with 8r > 5c.",
        "- [ ] Settle c=32 by a complete exclusion or a fully verified KILL; only then raise the first open rank to 40.",
        "- [ ] Decide every remaining rank-32 pattern, or construct a complete counterexample and verify every involution twice."]
    scripts = sorted((ROOT / "scripts").glob("*.py"))
    for script in scripts:
        compile(script.read_text(), str(script), "exec")
    files = [tex, pdf, ROOT / "MAXIMAL_TORAL_BRIDGE.txt", ROOT / "ROUND3_LEAN_STATEMENTS.txt",
             ROOT / "ROUND4_LEAN_STATEMENTS.txt", ROOT / "ROUND5_LEAN_STATEMENTS.txt",
             ROOT / "ROUND6_LEAN_STATEMENTS.txt", ROOT / "ROUND7_LEAN_STATEMENTS.txt",
             ROOT / "ROUND8_LEAN_STATEMENTS.txt", ROOT / "ROUND9_LEAN_STATEMENTS.txt",
             ROOT / "ROUND10_LEAN_STATEMENTS.txt", ROOT / "final_message.md",
             ROOT / "REPRODUCE.txt", ROOT / "TODO.md"]
    result = {"status": "passed", "python": sys.executable,
              "final_message_characters": len(message), "pdf_pages": len(reader.pages),
              "latex_layout_or_reference_warnings": 0, "inputs_unchanged": len(inputs),
              "continuation_checks": "passed; 118 neighbour trials and all 339968 residual root-phase maps",
              "round3_checks": "passed; complete 32-element action and all 2048 lift classes for one new image",
              "round3_proved_range": "glue generator rank at most two; additional three-generator defect ranges",
              "round4_checks": "passed; 308 toral-orbit lattices, 8 complete actions, 6208 type congruences",
              "round4_uniform_theorem": "fixed D and N; equality family with g=8t and d>=7t throughout each toral orbit",
              "round5_checks": "passed; 8283458 Q9 subspaces covered, 831982 independently enumerated, no survivors",
              "round5_proved_range": "strict-slack peeling and d<=3, retaining inherited low-charge lattice inputs",
              "round6_checks": "passed; all RM(2,5) sign subgroups by a finite algebra proof, 63 exceptions, 16 neighbours, 125 catalogue images",
              "round6_proved_range": "full quadratic-sign image family on BW32; not all O(BW32) or rank-32 lattices",
              "round6_rank_multisets_overenumerated": 7518,
              "round7_checks": "passed; 7518 lattice/glue witnesses, 43230 labelled image pairs, 198 small-glue cases",
              "round7_proved_range": "all rank-multiset lattice existence; non-elementary d=4 excluded at c=32",
              "round7_all_lattice_realizations_classified": False,
              "round8_checks": "passed; 1074339 bilinear/image cases, 266 representatives, 416 XOR contradictions, 19 shift models",
              "round8_proved_range": "d<=4, retaining inherited low-charge lattice inputs and the finite certificate",
              "round8_remaining_glue_at_c32": "d>=5, elementary or non-elementary",
              "round8_transport_obstruction": "all 270 rank-32 equality-family toral vertices have non-elementary glue",
              "round9_checks": "passed; 12 per-d radical feasibility certificates, 12 exact LP/ILP optima, 16470 equations, actual lift/type checks",
              "round9_proved_range": "phase compression; all E8 tensor powers with retained E8 anomaly and Liu code inputs",
              "round9_remaining_glue_at_c32": "elementary 5<=d<=16; non-elementary 5<=d<=31",
              "round9_universal_glue_rank_exclusions": 0,
              "round10_checks": "passed; 12 full lift groups, 3328 local elements, 5474 products, cube D4^8, 77056 type checks, 288 support models",
              "round10_proved_range": "elementary d=5 excluded at c=32; all phases excluded on the 12 saved images and the new cube image",
              "round10_remaining_glue_at_c32": "elementary 6<=d<=16; non-elementary 5<=d<=31",
              "round10_count_optimum": "15+d; still feasible at rank 21 for d>=6",
              "rank32_settled": False,
              "first_open_lattice_rank": 32,
              "low_charge_theorems_independently_rerun": False,
              "unresolved_user_goal_items": len(pending),
              "outcome": "rank 32 open; no KILL; all d<=4 and elementary d=5 excluded; elementary d>=6 and non-elementary d>=5 remain",
              "deliverable_sha256": {str(p.relative_to(ROOT)): sha(p) for p in files},
              "scripts_sha256": {str(p.relative_to(ROOT)): sha(p) for p in scripts}}
    (ROOT / "results/delivery.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({k: v for k, v in result.items() if not k.endswith("sha256")}, indent=2))


if __name__ == "__main__":
    main()
