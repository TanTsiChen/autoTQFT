"""Index verified round-9 reductions without promoting them to class closures."""
from pathlib import Path
import csv
import hashlib
import json
import os

ROOT = Path(__file__).resolve().parents[1]


def main():
    assert Path(os.environ.get("CONDA_PREFIX", "")).name == "instrMCPdev"
    sections = json.loads((ROOT/"results/round9_d9_sections.json").read_text())
    images = json.loads((ROOT/"results/round9_d9_full_images.json").read_text())
    verified = json.loads((ROOT/"results/round9_d9_verification.json").read_text())
    assert verified["status"] == "PASS_REDUCTIONS_ONLY_NOT_A_D9_MAXIMUM"
    for name, digest in verified["source_sha256"].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest() == digest
    fields = ["class_index", "permutation_rank", "invariant_sign_rank", "section_quotient_dimension",
              "containing_images", "no_full_elementary_lift", "full_images_rank_at_most25",
              "full_images_anomaly_unresolved", "exact_class_maximum", "class_closed"]
    table = [r"\begin{longtable}{rrrrrrrr}", r"\toprule Class&$h$&$\dim D^H$&$e$&Cover&No lift&$r\leq25$&Open\\\midrule",
             r"\endfirsthead", r"\toprule Class&$h$&$\dim D^H$&$e$&Cover&No lift&$r\leq25$&Open\\\midrule", r"\endhead"]
    rows = []
    for rec in sections["records"]:
        sub = [r for r in images["records"] if r["class_index"] == rec["class_index"]]
        impossible = sum(not r["consistent"] for r in sub)
        bounded = sum(r["consistent"] and r["anomaly_free_rank_upper_from_toral_form"] <= 25 for r in sub)
        remaining = len(sub)-impossible-bounded
        row = [rec["class_index"], rec["permutation_rank"], rec["invariant_sign_rank"],
               rec["section_quotient_dimension"], len(sub), impossible, bounded, remaining, "", False]
        rows.append(row)
        table.append("&".join(str(x) for x in row[:8]) + r"\\")
    table += [r"\midrule Total&&&&516&398&105&13\\", r"\bottomrule", r"\end{longtable}",
              r"Classes are indexed from zero in the archived GAP order. The last three columns concern surjection onto an entire containing lattice image only. Every class still has an unresolved full maximum, including classes with zero in the last column."]
    with (ROOT/"results/round9_d9_classes.csv").open("w", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(fields)
        writer.writerows(rows)
    (ROOT/"results/round9_d9_classes_table.tex").write_text("\n".join(table)+"\n")
    previous = json.loads((ROOT/"results/round8_status.json").read_text())
    status = {"status_line": "STATUS: NOT-KILLED; classes_closed=175/175; bw40_branches_closed=0/4",
              "round": 9, "classes_closed": 175, "bw40_branches_closed": 0,
              "task_complete": False, "D9_quotient_classes_with_exact_maximum": 0,
              "D9_signed_section_classes_completely_solved": 59,
              "D9_containing_lattice_images": 516,
              "D9_full_image_no_lift": 398, "D9_full_image_rank_at_most25": 105,
              "D9_remaining_full_images": 13,
              "D9_proper_subimages_complete": False,
              "branches": [{"branch": name, "closed": False, "full_rank_exact": None,
                            "round9_status": "full_signed_section_cover_and_partial_full_image_bounds" if name == "D9" else "not_started"}
                           for name in ["D9", "D8", "E7A2", "E7A1"]],
              "base": {"full_rank_exact": None, "verified_lower_bound": 25, "round9_status": "not_started"},
              "remaining_obligation": "All compatible lifts of proper subimages, all toral kernels, and joint cubic anomalies; 13 full containing images also still require anomaly analysis.",
              "preserved_round7_ledger_sha256": previous["preserved_round7_ledger_sha256"],
              "verification_sha256": hashlib.sha256((ROOT/"results/round9_d9_verification.json").read_bytes()).hexdigest()}
    (ROOT/"results/round9_status.json").write_text(json.dumps(status, indent=2)+"\n")
    print(status["status_line"])
    print("59 per-class reduction records; no exact D9 class maximum asserted")


if __name__ == "__main__":
    main()
