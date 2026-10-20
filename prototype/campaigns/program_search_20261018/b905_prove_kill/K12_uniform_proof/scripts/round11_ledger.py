#!/usr/bin/env python
"""Maintain the current ledger; retain every unrestricted open verdict."""
import csv
import hashlib
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/round11"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    assert os.environ.get("CONDA_DEFAULT_ENV") == "instrMCPdev"
    checked = json.loads((OUT / "verification.json").read_text())
    assert checked["passed"] and not checked["full_exclusion"]
    assert checked["proof_sha256"] == sha(OUT / "unimodular_certificate.tex")
    assert checked["certificate_sha256"] == sha(OUT / "unimodular_certificate.json")
    old = json.loads((ROOT / "results/round10/tuple_status.json").read_text())
    rows = old["rows"]
    for row in rows:
        if row["number"] == 4:
            row.update(method="integral envelopes, index-two (1,64), and all unimodular half-cuts excluded; nonunimodular cuts OPEN",
                certificate_path="results/round11/unimodular_certificate.tex",
                finite_certificate_path="results/round11/unimodular_certificate.json",
                investigation="round 11 active; every norm form at a unimodular half-cut excluded; index-two (4,16), index-four/eight cuts and general normal form OPEN")
        elif row["number"] == 5:
            # No defect-five theorem was added in this round.
            pass
        elif row["number"] == 9:
            row.update(method="integral envelopes, index-two unimodular-side and all unimodular half-cuts excluded; nonunimodular cuts OPEN",
                certificate_path="results/round11/unimodular_certificate.tex",
                finite_certificate_path="results/round11/unimodular_certificate.json",
                investigation="general consequence only; no separate ordered investigation; OPEN")
    closed = sum(r["verdict"] == "INFEASIBLE" for r in rows)
    assert closed == 12 and [r["number"] for r in rows if r["verdict"] == "OPEN"] == [4, 5, 9]
    current = {"round": 11, "status": "OPEN", "KILL": False,
        "tuples_closed": closed, "tuples_total": 15, "status_line": "tuples_closed=12/15",
        "active_tuple": [21, 9, 12, 4], "stopped_at": [21, 9, 12, 4],
        "active_investigation_order": [[21, 9, 12, 4]],
        "all_fifteen_closed": False, "c32_closed": False,
        "remaining_tuples": [[21, 9, 12, 4], [21, 10, 11, 5], [22, 10, 12, 4]],
        "remaining_active_cases": ["index-two (4,16)", "index-four (1,16) or (4,4), outside proved refinements",
            "index-eight (1,4)"],
        "remaining_active_parities": "both even and odd",
        "new_full_subcase_exclusions": ["all defect-four unimodular half-cuts, both parities and every projected norm form"],
        "conditional_subcase_exclusions": ["balanced m-factor cut form, m=delta=3,4,5, as explicitly defined in Theorem R10"],
        "transport_only": "every odd index-two cut; toral parity fibre product retained, general absorption unresolved",
        "normal_form_proved": False,
        "nonplane_matrix_relaxation": "explicit nonzero-norm rank-six family; excluded at violating rank by unimodular half-cut theorem",
        "genuine_phase_solution_constructed": False, "new_Lean_formalization": False, "rows": rows}
    for folder in (OUT, ROOT / "results/round6"):
        (folder / "tuple_status.json").write_text(json.dumps(current, indent=2) + "\n")
        with (folder / "tuple_status.csv").open("w", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
    table = [r"\begingroup\small\setlength{\tabcolsep}{3pt}",
        r"\begin{longtable}{@{}llll@{}}", r"\toprule",
        r"Tuple $(r,b,k,\delta)$ & Certificate & Method & Verdict\\\midrule\endhead"]
    for row in rows:
        if row["k"] >= 13:
            cert = {15: "Round 6", 14: "Round 7", 13: "Round 9"}[row["k"]]
            method, verdict = "All cuts; full phases", "Excluded"
        elif row["number"] == 4:
            cert, method, verdict = "Round 11, partial", "All unimodular cuts; active", "Open"
        elif row["number"] == 5:
            cert, method, verdict = "Round 10, partial", "General subcases only", "Open"
        else:
            cert, method, verdict = "Round 11, partial", "General subcases only", "Open"
        table.append(f"${row['tuple_r_b_k_delta']}$ & {cert} & {method} & {verdict}\\\\")
    table += [r"\bottomrule", r"\end{longtable}\endgroup"]
    (OUT / "tuple_table.tex").write_text("\n".join(table) + "\n")
    paths = [p for p in OUT.iterdir() if p.is_file() and p.name != "manifest.json"]
    paths += [ROOT / p for p in ("scripts/round11_unimodular.py", "scripts/verify_round11.py",
        "scripts/round11_ledger.py", "K12_REPORT.tex", "TODO.md", "ARISTOTLE_TARGETS.txt",
        "final_message.md", "results/K12_REPORT.pdf", "results/report_build.json",
        "results/round6/tuple_status.csv", "results/round6/tuple_status.json")]
    manifest = {k: v for k, v in current.items() if k != "rows"}
    manifest.update(conda_environment=os.environ["CONDA_DEFAULT_ENV"],
                    sha256={str(p.relative_to(ROOT)): sha(p) for p in paths if p.is_file()})
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(current["status_line"])


if __name__ == "__main__":
    main()
