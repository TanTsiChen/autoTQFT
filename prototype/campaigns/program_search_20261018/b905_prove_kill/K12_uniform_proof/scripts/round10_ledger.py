#!/usr/bin/env python
"""Maintain the current ledger; retain every unrestricted open verdict."""
import csv
import hashlib
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/round10"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    assert os.environ.get("CONDA_DEFAULT_ENV") == "instrMCPdev"
    checked = json.loads((OUT / "verification.json").read_text())
    assert checked["passed"] and not checked["full_exclusion"]
    assert checked["proof_sha256"] == sha(OUT / "cut_certificate.tex")
    assert checked["certificate_sha256"] == sha(OUT / "cut_certificate.json")
    old = json.loads((ROOT / "results/round9/tuple_status.json").read_text())
    rows = old["rows"]
    for row in rows:
        if row["number"] == 4:
            row.update(method="integral envelopes, index-two (1,64), and zero-norm unimodular half-cuts excluded; balanced four-factor refinements excluded; other cuts OPEN",
                certificate_path="results/round10/cut_certificate.tex",
                finite_certificate_path="results/round10/cut_certificate.json",
                investigation="round 10 active; odd index-two (4,16) transported but not absorbed; no complete normal form or phase solution; OPEN")
        elif row["number"] == 5:
            row.update(method="integral envelopes and index-two unimodular-side cuts excluded; conditional balanced five-factor theorem; unrestricted cuts OPEN",
                certificate_path="results/round10/cut_certificate.tex",
                finite_certificate_path="results/round10/cut_certificate.json",
                investigation="general consequence only; no separate ordered investigation; OPEN")
        elif row["number"] == 9:
            row.update(method="integral envelopes, index-two unimodular-side and zero-norm unimodular cuts excluded; conditional balanced four-factor theorem; unrestricted cuts OPEN",
                certificate_path="results/round10/cut_certificate.tex",
                finite_certificate_path="results/round10/cut_certificate.json",
                investigation="general consequence only; no separate ordered investigation; OPEN")
    closed = sum(r["verdict"] == "INFEASIBLE" for r in rows)
    assert closed == 12 and [r["number"] for r in rows if r["verdict"] == "OPEN"] == [4, 5, 9]
    current = {"round": 10, "status": "OPEN", "KILL": False,
        "tuples_closed": closed, "tuples_total": 15, "status_line": "tuples_closed=12/15",
        "active_tuple": [21, 9, 12, 4], "stopped_at": [21, 9, 12, 4],
        "active_investigation_order": [[21, 9, 12, 4]],
        "all_fifteen_closed": False, "c32_closed": False,
        "remaining_tuples": [[21, 9, 12, 4], [21, 10, 11, 5], [22, 10, 12, 4]],
        "remaining_active_cases": ["index-two (4,16)", "index-four (1,16) or (4,4), outside proved refinements",
            "index-eight (1,4)", "index-sixteen (1,1) with nonzero projected norm function"],
        "remaining_active_parities": "both even and odd",
        "new_full_subcase_exclusions": ["defect-four unimodular half-cuts with projected norm identically zero mod4"],
        "conditional_subcase_exclusions": ["balanced m-factor cut form, m=delta=3,4,5, as explicitly defined in Theorem R10"],
        "transport_only": "every odd index-two cut; toral parity fibre product retained, general absorption unresolved",
        "saved_rank_six_matrix_relaxation": "excluded as a violating realization by zero-norm half-cut theorem",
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
            cert, method, verdict = "Round 10, partial", "New cut exclusions; active", "Open"
        else:
            cert, method, verdict = "Round 10, partial", "General subcases only", "Open"
        table.append(f"${row['tuple_r_b_k_delta']}$ & {cert} & {method} & {verdict}\\\\")
    table += [r"\bottomrule", r"\end{longtable}\endgroup"]
    (OUT / "tuple_table.tex").write_text("\n".join(table) + "\n")
    paths = [p for p in OUT.iterdir() if p.is_file() and p.name != "manifest.json"]
    paths += [ROOT / p for p in ("scripts/round10_cuts.py", "scripts/verify_round10.py",
        "scripts/round10_ledger.py", "K12_REPORT.tex", "TODO.md", "ARISTOTLE_TARGETS.txt",
        "final_message.md", "results/K12_REPORT.pdf", "results/report_build.json",
        "results/round6/tuple_status.csv", "results/round6/tuple_status.json")]
    manifest = {k: v for k, v in current.items() if k != "rows"}
    manifest.update(conda_environment=os.environ["CONDA_DEFAULT_ENV"],
                    sha256={str(p.relative_to(ROOT)): sha(p) for p in paths if p.is_file()})
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(current["status_line"])


if __name__ == "__main__":
    main()
