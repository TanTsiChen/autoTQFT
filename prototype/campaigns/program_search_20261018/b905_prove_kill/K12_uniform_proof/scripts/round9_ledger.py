#!/usr/bin/env python
"""Update the active ledger without modifying historical round-eight files."""
import csv
import hashlib
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/round9"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    assert os.environ.get("CONDA_DEFAULT_ENV") == "instrMCPdev"
    verified = json.loads((OUT / "verification.json").read_text())
    assert verified["passed"]
    assert verified["certificate_sha256"] == sha(OUT / "defect_three.json")
    assert verified["proof_sha256"] == sha(OUT / "defect_three_certificate.tex")
    boundary = json.loads((OUT / "boundary_verification.json").read_text())
    assert boundary["passed"] and not boundary["full_exclusion"]
    assert boundary["certificate_sha256"] == sha(OUT / "tuple_04_boundary.json")
    assert boundary["proof_sha256"] == sha(OUT / "tuple_04_boundary.tex")
    rows = json.loads((ROOT / "results/round8/tuple_status.json").read_text())["rows"]
    for row in rows:
        if row["k"] == 13:
            row.update(verdict="INFEASIBLE",
                method="all determinant-64 cuts; odd index-two negation absorption and odd index-four three-factor phase argument; b<=7",
                certificate_path="results/round9/defect_three_certificate.tex",
                finite_certificate_path="results/round9/defect_three.json",
                investigation=("round 9 first investigation; closed" if row["number"] == 3 else
                               "immediate consequence of tuple 3; no separate investigation"))
        elif row["number"] == 4:
            row.update(method="integral envelopes and all index-two (1,64) cuts excluded; other determinant-256 cuts unresolved",
                certificate_path="results/round9/tuple_04_boundary.tex",
                finite_certificate_path="results/round9/tuple_04_boundary.json",
                investigation="round 9 second investigation; OPEN; necessary binary relaxation is not a phase solution")
        elif row["number"] in (5, 9):
            row.update(method="general subcases: integral envelopes and index-two unimodular-side cuts excluded; other cases not reached",
                certificate_path="results/round9/tuple_04_boundary.tex",
                finite_certificate_path="results/round9/tuple_04_boundary.json",
                investigation="general consequence only; separate ordered investigation not reached; OPEN")
    closed = sum(row["verdict"] == "INFEASIBLE" for row in rows)
    assert closed == 12
    current = {"status": "OPEN", "KILL": False, "tuples_closed": closed, "tuples_total": 15,
        "status_line": f"tuples_closed={closed}/15", "active_tuple": [21, 9, 12, 4],
        "stopped_at": [21, 9, 12, 4],
        "active_investigation_order": [[21, 8, 13, 3], [21, 9, 12, 4]],
        "all_fifteen_closed": False, "c32_closed": False,
        "remaining_tuples": [[21, 9, 12, 4], [21, 10, 11, 5], [22, 10, 12, 4]],
        "remaining_active_cases": ["index-two (4,16)", "index-four (1,16) or (4,4)",
                                   "index-eight (1,4)", "index-sixteen (1,1)"],
        "remaining_active_parities": "both even and odd",
        "new_Lean_formalization": False, "rows": rows}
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
            cert, method, verdict = "Round 9, partial", "Determinant 256; active", "Open"
        else:
            cert, method, verdict = "Round 9, partial", "General subcases only", "Open"
        table.append(f"${row['tuple_r_b_k_delta']}$ & {cert} & {method} & {verdict}\\\\")
    table += [r"\bottomrule", r"\end{longtable}\endgroup"]
    (OUT / "tuple_table.tex").write_text("\n".join(table) + "\n")
    paths = [p for p in OUT.iterdir() if p.is_file() and p.name != "manifest.json"]
    paths += [ROOT / p for p in ("scripts/round9_defect_three.py", "scripts/verify_round9.py",
        "scripts/round9_ledger.py", "scripts/round9_defect_four.py", "scripts/verify_round9_boundary.py",
        "K12_REPORT.tex", "TODO.md", "ARISTOTLE_TARGETS.txt",
        "final_message.md", "results/K12_REPORT.pdf", "results/round6/tuple_status.csv",
        "results/round6/tuple_status.json")]
    manifest = {k: v for k, v in current.items() if k != "rows"}
    manifest.update(conda_environment=os.environ["CONDA_DEFAULT_ENV"],
        sha256={str(p.relative_to(ROOT)): sha(p) for p in paths if p.is_file()})
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(current["status_line"])


if __name__ == "__main__":
    main()
