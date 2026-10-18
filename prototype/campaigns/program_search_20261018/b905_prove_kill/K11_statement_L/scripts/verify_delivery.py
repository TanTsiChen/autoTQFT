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
    round11 = json.loads((ROOT / "results/round11/verification.json").read_text())
    assert round11["status"] == "passed"
    assert round11["selfdual_codes_independently_enumerated"] == 75735
    assert round11["radical_phase_contradictions"] == 6177
    assert round11["signed_module_cases"] == 24991 and round11["signed_module_survivors"] == 576
    assert round11["non_elementary_d5_group_types_excluded"] == 1
    assert round11["full_lattice_phase_equations"] == 480 and round11["full_section_contradictions"] == 1
    assert round11["mixed_local_elements_and_types"] == 512 and round11["mixed_radical_contradictions"] == 34
    assert round11["mixed_all_phase_rank_bound"] == 20 and round11["exact_LP_ILP_pairs"] == 11
    assert round11["elementary_remaining_d"] == list(range(6, 17))
    assert round11["non_elementary_remaining_d"] == list(range(5, 32))
    assert round11["rank32_settled"] is False and round11["KILL"] is False
    for key in ["certificate_sha256", "producer_sha256", "input_sha256"]:
        for name, digest in round11[key].items():
            assert sha(ROOT / name) == digest, name
    assert sha(ROOT / "scripts/verify_round11.py") == round11["verifier_sha256"]
    round12 = json.loads((ROOT / "results/round12/verification.json").read_text())
    assert round12["status"] == "passed"
    assert round12["universal_non_elementary_d5_systems"] == 1536
    assert round12["integer_relation_terms"] == 11776 and round12["non_elementary_d5_excluded"]
    assert round12["image_fibers_verified"] == 64
    assert round12["exact_original_type_evaluations"] == 22528
    assert round12["all_phase_rank_bound"] == 20 and round12["exact_LP_ILP_pairs"] == 11
    assert round12["elementary_remaining_d"] == list(range(6, 17))
    assert round12["non_elementary_remaining_d"] == list(range(6, 32))
    assert round12["rank32_settled"] is False and round12["KILL"] is False
    for key in ["certificate_sha256", "producer_sha256", "input_sha256"]:
        for name, digest in round12[key].items():
            assert sha(ROOT / name) == digest, name
    assert sha(ROOT / "scripts/verify_round12.py") == round12["verifier_sha256"]
    round13 = json.loads((ROOT / "results/round13/verification.json").read_text())
    assert round13["status"] == "passed"
    assert round13["mixed_shortened_codes_covered"] == 11475
    assert round13["mixed_unpaired_labelled_codes"] == 3600
    assert round13["mixed_phase_contradictions"] == 1992
    assert round13["high_image_discriminant_shapes"] == 8
    assert round13["elementary_d6_image_rank_upper_bound_at_violation"] == 9
    assert round13["signed_module_cases"] == 1056176
    assert round13["signed_module_survivors"] == 19579
    assert round13["non_elementary_d6_discriminant_contradictions"] == 30
    assert round13["non_elementary_d6_remaining_group_types"] == 2
    assert round13["image_fibers_verified"] == 64
    assert round13["exact_original_type_evaluations"] == 22528
    assert round13["all_phase_rank_bound"] == 20 and round13["exact_LP_ILP_pairs"] == 11
    assert round13["elementary_remaining_d"] == list(range(6, 17))
    assert round13["non_elementary_remaining_d"] == list(range(6, 32))
    assert round13["rank32_settled"] is False and round13["KILL"] is False
    for key in ["certificate_sha256", "producer_sha256", "input_sha256"]:
        for name, digest in round13[key].items():
            assert sha(ROOT / name) == digest, name
    assert sha(ROOT / "scripts/verify_round13.py") == round13["verifier_sha256"]
    round14 = json.loads((ROOT / "results/round14/verification.json").read_text())
    assert round14["status"] == "passed"
    assert round14["D12_phase_contradictions"] == 37813
    assert round14["D12_color_multisets_covered"] == 4496388
    assert round14["mixed_images_covered"] == 698027
    assert round14["mixed_phase_contradictions"] == 3612
    assert round14["ten_block_phase_contradictions"] == 28644
    assert round14["elementary_d6_image_rank_upper_bound"] == 8
    assert round14["signed_head_records_rechecked"] == 19549
    assert round14["head_subspace_models"] == 8115 and round14["two_tetrad_head_models"] == 10
    assert round14["non_elementary_d6_remaining_group_types"] == 1
    assert round14["non_elementary_d6_image_rank_upper_bound"] == 8
    assert round14["quadratic_unit_forms_verified"] == 8192
    assert round14["original_type_evaluations"] == 64
    assert round14["realized_fixed_dimension"] == 26 and round14["realized_fixed_polar_rank"] == 24
    assert round14["all_phase_rank_bound"] == 20 and round14["exact_LP_ILP_pairs"] == 11
    assert round14["elementary_remaining_d"] == list(range(6, 17))
    assert round14["non_elementary_remaining_d"] == list(range(6, 32))
    assert round14["rank32_settled"] is False and round14["KILL"] is False
    for key in ["certificate_sha256", "producer_sha256", "input_sha256"]:
        for name, digest in round14[key].items():
            assert sha(ROOT / name) == digest, name
    assert sha(ROOT / "scripts/verify_round14.py") == round14["verifier_sha256"]
    round15 = json.loads((ROOT / "results/round15/verification.json").read_text())
    assert round15["status"] == "passed"
    assert round15["elementary_fixed_glue_subspaces_verified"] == 2142
    assert round15["all_nonalternating_elementary_d6_excluded"] is True
    assert round15["W1_unit_forms"] == 8192 and round15["W1_images"] == 226
    assert round15["W1_form_image_checks"] == 464896
    assert round15["non_elementary_d6_W1_excluded"] is True
    assert round15["b8_full_phase_contradictions"] == 9216
    assert round15["b8_integer_relation_terms"] == 44544
    assert round15["non_elementary_d6_remaining_W"] == [3]
    assert round15["non_elementary_d6_remaining_b"] == [6, 7]
    assert round15["realization"]["image_fibers"] == 64
    assert round15["realization"]["fixed_dimension"] == 26
    assert round15["realization"]["fixed_polar_rank"] == 24
    assert round15["realization"]["all_phase_rank_bound"] == 20
    assert round15["exact_LP_ILP_pairs"] == 11
    assert round15["elementary_remaining_d"] == list(range(6, 17))
    assert round15["non_elementary_remaining_d"] == list(range(6, 32))
    assert not round15["rank32_settled"] and not round15["KILL"]
    for key in ["certificate_sha256", "producer_sha256", "input_sha256"]:
        for name, digest in round15[key].items():
            assert sha(ROOT / name) == digest, name
    assert sha(ROOT / "scripts/verify_round15.py") == round15["verifier_sha256"]
    round16 = json.loads((ROOT / "results/round16/verification.json").read_text())
    assert round16["status"] == "passed"
    assert round16["uniform_rank32_partitions"] == 22 and round16["uniform_phase_models"] == 3
    assert round16["uniform_alternating_branch_verified"]
    assert round16["image_fibers_verified"] == 128 and round16["exact_original_type_evaluations"] == 41728
    assert round16["all_phase_rank_bound"] == 20 and round16["exact_LP_ILP_pairs"] == 11
    assert [r["images_covered"] for r in round16["non_elementary_ten_blocks"]] == [43435, 788035]
    assert [r["image_orbits"] for r in round16["non_elementary_ten_blocks"]] == [456, 3257]
    assert sum(r["full_phase_contradictions"] for r in round16["non_elementary_ten_blocks"]) == 534528
    assert sum(r["quadratic_radical_form_checks"] for r in round16["non_elementary_ten_blocks"]) == 9216
    assert round16["elementary_remaining_d"] == list(range(6, 17))
    assert round16["non_elementary_remaining_d"] == list(range(6, 32))
    assert not round16["rank32_settled"] and not round16["KILL"]
    for key in ["certificate_sha256", "producer_sha256", "input_sha256"]:
        for name, digest in round16[key].items():
            assert sha(ROOT / name) == digest, name
    assert sha(ROOT / "scripts/verify_round16.py") == round16["verifier_sha256"]
    round17 = json.loads((ROOT / "results/round17/verification.json").read_text())
    assert round17["status"] == "passed"
    assert round17["phase_line_systems_verified"] == 4077
    assert round17["entirely_alternating_elementary_d6_excluded"]
    assert round17["image_fibers_verified"] == 64 and round17["exact_original_type_evaluations"] == 22528
    assert round17["mixed_restricted_image_fibers"] == 16 and round17["mixed_original_type_evaluations"] == 5632
    assert round17["all_phase_rank_bound"] == round17["mixed_all_phase_rank_bound"] == 20
    assert round17["exact_LP_ILP_pairs"] == 11 and round17["non_elementary_rank_statuses"] == 27
    batches = round17["non_elementary_repeated_labels"]
    assert [r["images_covered"] for r in batches] == [9966, 366120]
    assert [r["image_orbits"] for r in batches] == [154, 1896]
    assert sum(r["full_phase_contradictions"] for r in batches) == 306176
    assert sum(r["quadratic_radical_form_checks"] for r in batches) == 19968
    assert round17["elementary_remaining_d"] == list(range(6, 17))
    assert round17["non_elementary_remaining_d"] == list(range(6, 32))
    assert not round17["rank32_settled"] and not round17["KILL"]
    for key in ["certificate_sha256", "producer_sha256", "input_sha256"]:
        for name, digest in round17[key].items():
            assert sha(ROOT / name) == digest, name
    assert sha(ROOT / "scripts/verify_round17.py") == round17["verifier_sha256"]
    round18 = json.loads((ROOT / "results/round18/verification.json").read_text())
    assert round18["status"] == "passed"
    assert round18["independent_phase_spaces"] == 12288
    assert round18["independent_phase_contradictions"] == 5077
    assert round18["dependent_mixed_phase_spaces"] == 75776
    assert round18["dependent_mixed_phase_contradictions"] == 37310
    assert round18["six_length_one_multiplicity_spaces"] == 2048
    assert round18["all_independent_elementary_d6_excluded"]
    assert round18["new_lattice_image_fibers"] == 64 and round18["section_phase_denominator"] == 4
    assert round18["alternating_norm_evaluations"] == 4144
    assert round18["new_realization_all_phase_rank_bound"] == 20
    assert round18["exact_count_pairs"] == 11 and round18["non_elementary_rank_statuses"] == 27
    batches = round18["non_elementary_uncoupled"]
    assert [r["joint_representatives"] for r in batches] == [875, 10458]
    assert sum(r["full_phase_contradictions"] for r in batches) == 33792
    assert sum(r["quadratic_radical_forms"] for r in batches) == 552448
    assert sum(r["local_form_polar_checks"] for r in batches) == 1598976
    assert round18["elementary_remaining_d"] == list(range(6, 17))
    assert round18["non_elementary_remaining_d"] == list(range(6, 32))
    assert not round18["rank32_settled"] and not round18["KILL"]
    for key in ["certificate_sha256", "producer_sha256", "input_sha256"]:
        for name, digest in round18[key].items():
            assert sha(ROOT / name) == digest, name
    assert sha(ROOT / "scripts/verify_round18.py") == round18["verifier_sha256"]
    ledger = json.loads((ROOT / "results/round18/non_elementary_rank_ledger.json").read_text())
    assert [row["d"] for row in ledger["ranks"]] == list(range(5, 32))
    assert [row["status"] for row in ledger["ranks"]] == ["CLOSED"]+["OPEN"]*26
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
    assert message.splitlines()[0] == "STATUS: OPEN d=6..31"
    assert sum(line.startswith("STATUS:") for line in message.splitlines()) == 1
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
             ROOT / "ROUND10_LEAN_STATEMENTS.txt", ROOT / "ROUND11_LEAN_STATEMENTS.txt",
             ROOT / "ROUND12_LEAN_STATEMENTS.txt", ROOT / "ROUND13_LEAN_STATEMENTS.txt",
             ROOT / "ROUND14_LEAN_STATEMENTS.txt", ROOT / "ROUND16_LEAN_STATEMENTS.txt",
             ROOT / "ROUND17_LEAN_STATEMENTS.txt", ROOT / "ROUND18_LEAN_STATEMENTS.txt", ROOT / "final_message.md",
             ROOT / "results/round11/manifest.json", ROOT / "results/round11/verification.json",
             ROOT / "results/round12/manifest.json", ROOT / "results/round12/verification.json",
             ROOT / "results/round13/manifest.json", ROOT / "results/round13/verification.json",
             ROOT / "results/round14/manifest.json", ROOT / "results/round14/verification.json",
             ROOT / "results/round15/manifest.json", ROOT / "results/round15/verification.json",
             ROOT / "results/round16/manifest.json", ROOT / "results/round16/verification.json",
             ROOT / "results/round17/manifest.json", ROOT / "results/round17/verification.json",
             ROOT / "results/round18/manifest.json", ROOT / "results/round18/verification.json",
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
              "round11_checks": "passed; 75735 self-dual codes, 6177 phase contradictions, 24991 signed-module cases, 34 mixed-span contradictions, 512 local type checks, full-section XOR",
              "round11_proved_range": "elementary d=6 length-one b>=10 subcase; non-elementary d=5 C4^2+C2^3; every phase on two new lattice images",
              "round11_remaining_glue_at_c32": "elementary 6<=d<=16; non-elementary 5<=d<=31; d=5 reduced to the documented C4+C2^4 boundary",
              "round11_count_optimum": "15+d for d=6,...,16, after additional valid cuts",
              "round12_checks": "passed; 1536 integer full-phase contradictions, 11776 relation terms, 64 new lattice image fibers, 22528 original type evaluations, 11 exact count pairs",
              "round12_proved_range": "all d<=5 excluded at c=32; all phase and toral completions on the new D4^4 D8^2 block-sign image have rank at most 20",
              "round12_remaining_glue_at_c32": "elementary 6<=d<=16; non-elementary 6<=d<=31",
              "round12_count_optimum": "15+d after the independent-sign branch cut; uniform closure unproved",
              "round13_checks": "passed; 1992 mixed phase contradictions, 1056176 signed-head cases, 30 discriminant obstructions, 22528 exact type evaluations, 11 LP/ILP pairs",
              "round13_proved_range": "elementary d=6 b>=10 excluded; non-elementary d=6 reduced to two group types; all phase completions on D4^5 D12 image have r<=20",
              "round13_remaining_glue_at_c32": "elementary 6<=d<=16; non-elementary 6<=d<=31; no new complete d-rank exclusion",
              "round14_checks": "passed; 70069 phase contradictions, 19549 signed-head records, 8192 local forms, one full lattice realization, 64 exact type evaluations, 11 LP/ILP pairs",
              "round14_proved_range": "elementary d=6 b>=9 excluded; non-elementary d=6 C4^2+C2^4 excluded, leaving C4+C2^5 and b<=8; uniform delta>=nu+t",
              "round14_remaining_glue_at_c32": "elementary 6<=d<=16; non-elementary 6<=d<=31; no new complete d-rank exclusion",
              "round15_checks": "passed; 2142 fixed-glue subspaces, 464896 carrier form/image checks, 9216 full-phase contradictions, 64 new lattice fibers, 11 exact count pairs",
              "round15_proved_range": "all nonalternating elementary-six shapes excluded; non-elementary six requires C4+C2^5, W=3, b=6 or 7; every completion on D18 E7^2 image has r<=20",
              "round15_remaining_glue_at_c32": "elementary 6<=d<=16; non-elementary 6<=d<=31; no new complete d-rank exclusion",
              "round16_checks": "passed; 831470 local sign images, 534528 integer phase contradictions, 9216 quadratic-radical forms, 41728 type evaluations, 11 exact count pairs",
              "round16_proved_range": "uniform r<=5c/8 for independent alternating length-two blocks without one- or two-block glue; ten-block non-elementary six excluded; D4^6 D8 image has r<=20 for all phases",
              "round16_remaining_glue_at_c32": "elementary 6<=d<=16; non-elementary 6<=d<=31; non-elementary six requires W=3, b=6 or 7, and at most nine character blocks",
              "round17_checks": "passed; 4077 phase-line systems, 306176 integer phase contradictions, 19968 quadratic-radical forms, 28160 exact type evaluations, 11 count pairs",
              "round17_proved_range": "all entirely alternating elementary-six shapes; fully coupled nonalternating residual non-elementary-six carrier at all label multiplicities; both new lattice images have all-phase rank bound 20",
              "round17_remaining_glue_at_c32": "elementary 6<=d<=16; non-elementary 6<=d<=31; six requires mixed elementary blocks or alternating/uncoupled non-elementary residual glue",
              "round18_checks": "passed; 42387 XOR contradictions, 33792 integer phase contradictions, 552448 odd-radical forms, 64 new lattice image fibers, 11 count pairs",
              "round18_proved_range": "independent elementary-six signs excluded; H_B=0 forces b=8 and u>=6; every nonalternating residual non-elementary-six carrier excluded; new quarter-phase realization has all-phase bound 20",
              "round18_remaining_glue_at_c32": "elementary 6<=d<=16; non-elementary 6<=d<=31; at six, dependent elementary signs and either b=8 or nonzero fixed glue; non-elementary residual alternating Jordan blocks",
              "rank32_settled": False,
              "first_open_lattice_rank": 32,
              "low_charge_theorems_independently_rerun": False,
              "unresolved_user_goal_items": len(pending),
              "outcome": "rank 32 open; no KILL; all d<=5 excluded; elementary d>=6 and non-elementary d>=6 remain",
              "deliverable_sha256": {str(p.relative_to(ROOT)): sha(p) for p in files},
              "scripts_sha256": {str(p.relative_to(ROOT)): sha(p) for p in scripts}}
    (ROOT / "results/delivery.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({k: v for k, v in result.items() if not k.endswith("sha256")}, indent=2))


if __name__ == "__main__":
    main()
