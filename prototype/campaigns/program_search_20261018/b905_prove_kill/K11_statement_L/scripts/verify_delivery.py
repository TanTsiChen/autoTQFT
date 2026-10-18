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
        "- [ ] Settle c=32 by a complete exclusion or a fully verified KILL; only then raise the first open rank to 40."]
    scripts = sorted((ROOT / "scripts").glob("*.py"))
    for script in scripts:
        compile(script.read_text(), str(script), "exec")
    files = [tex, pdf, ROOT / "MAXIMAL_TORAL_BRIDGE.txt", ROOT / "ROUND3_LEAN_STATEMENTS.txt",
             ROOT / "ROUND4_LEAN_STATEMENTS.txt", ROOT / "ROUND5_LEAN_STATEMENTS.txt",
             ROOT / "ROUND6_LEAN_STATEMENTS.txt", ROOT / "final_message.md",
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
              "rank32_settled": False,
              "first_open_lattice_rank": 32,
              "low_charge_theorems_independently_rerun": False,
              "unresolved_user_goal_items": len(pending),
              "outcome": "universal L and rank 32 open; no KILL; full BW32 quadratic-sign image family excluded",
              "deliverable_sha256": {str(p.relative_to(ROOT)): sha(p) for p in files},
              "scripts_sha256": {str(p.relative_to(ROOT)): sha(p) for p in scripts}}
    (ROOT / "results/delivery.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({k: v for k, v in result.items() if not k.endswith("sha256")}, indent=2))


if __name__ == "__main__":
    main()
