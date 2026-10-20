#!/usr/bin/env python
"""Maintain the current ordered tuple ledger, including the requested round6 path."""
import csv
import hashlib
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/round7"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    assert os.environ.get("CONDA_DEFAULT_ENV") == "instrMCPdev"
    verified = json.loads((OUT / "verification.json").read_text())
    assert verified["passed"]
    assert verified["proof_sha256"] == sha(OUT / "defect_two_certificate.tex")
    assert verified["certificate_sha256"] == sha(OUT / "defect_two.json")
    assert verified["tuple_03_boundary"]["proof_sha256"] == sha(OUT / "tuple_03_boundary.tex")
    assert verified["tuple_03_boundary"]["certificate_sha256"] == sha(OUT / "tuple_03_boundary.json")
    source = json.loads((ROOT / "results/round5/manifest.json").read_text())["ledger"]
    tuples = sorted((r["r"], r["b"], r["k"], r["delta"]) for r in source)
    rows = []
    for number, (r, b, k, delta) in enumerate(tuples, 1):
        row = {"number": number, "tuple_r_b_k_delta": f"({r},{b},{k},{delta})",
               "c": 32, "r": r, "b": b, "k": k, "delta": delta}
        if k == 15:
            row.update(method="determinant-four and exact phase contradiction",
                       certificate_path="results/round6/defect_one_certificate.tex",
                       finite_certificate_path="results/round6/defect_one.json",
                       verdict="INFEASIBLE", investigation="round 6 theorem; retained")
        elif k == 14:
            row.update(method="determinant-16 cut analysis and odd unimodular phase boundary; b<=6",
                       certificate_path="results/round7/defect_two_certificate.tex",
                       finite_certificate_path="results/round7/defect_two.json",
                       verdict="INFEASIBLE",
                       investigation="round 7 first investigation" if number == 2 else
                                     "immediate consequence of tuple 2; no separate investigation")
        elif number == 3:
            row.update(method="integral envelope and even unimodular half-cut excluded; other nonintegral cuts unresolved",
                       certificate_path="results/round7/tuple_03_boundary.tex",
                       finite_certificate_path="results/round7/tuple_03_boundary.json", verdict="OPEN",
                       investigation="second round-7 investigation; stopping point")
        else:
            row.update(method="not reached", certificate_path="", finite_certificate_path="",
                       verdict="OPEN", investigation="not reached in ordered investigation")
        rows.append(row)
    closed = sum(r["verdict"] == "INFEASIBLE" for r in rows)
    assert closed == 9
    ledger = {"status": "OPEN", "KILL": False, "tuples_closed": closed, "tuples_total": 15,
              "status_line": f"tuples_closed={closed}/15",
              "active_investigation_order": [[21, 7, 14, 2], [21, 8, 13, 3]],
              "active_tuple": [21, 8, 13, 3],
              "stopped_at": [21, 8, 13, 3],
              "later_exclusions_are_immediate_theorem_consequences": True,
              "all_fifteen_closed": False, "c32_closed": False, "rows": rows}
    for folder in (OUT, ROOT / "results/round6"):
        (folder / "tuple_status.json").write_text(json.dumps(ledger, indent=2) + "\n")
        with (folder / "tuple_status.csv").open("w", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
    table = [r"\begingroup\small\setlength{\tabcolsep}{3pt}",
             r"\begin{longtable}{@{}llll@{}}", r"\toprule",
             r"Tuple $(r,b,k,\delta)$ & Certificate & Method & Verdict\\\midrule\endhead"]
    for row in rows:
        if row["k"] == 15:
            cert, method, verdict = "Round 6, defect one", "Determinant four; phases", "Excluded"
        elif row["k"] == 14:
            cert, method, verdict = "Round 7, defect two", "All determinant-16 cuts", "Excluded"
        else:
            cert = "Round 7, tuple 3 boundary" if row["number"] == 3 else "None"
            method, verdict = ("Subcases only" if row["number"] == 3 else "Not reached"), "Open"
        table.append(f"${row['tuple_r_b_k_delta']}$ & {cert} & {method} & {verdict}\\\\")
    table += [r"\bottomrule", r"\end{longtable}\endgroup"]
    (OUT / "tuple_table.tex").write_text("\n".join(table) + "\n")
    paths = [p for p in OUT.iterdir() if p.is_file() and p.name != "manifest.json"]
    paths += [ROOT / p for p in ["scripts/round7_defect_two.py", "scripts/verify_round7.py",
              "scripts/round7_defect_three.py", "scripts/round7_ledger.py", "K12_REPORT.tex", "TODO.md", "ARISTOTLE_TARGETS.txt",
              "final_message.md",
              "results/K12_REPORT.pdf", "results/round6/tuple_status.csv",
              "results/round6/tuple_status.json"]]
    manifest = {k: v for k, v in ledger.items() if k != "rows"}
    manifest.update(conda_environment=os.environ["CONDA_DEFAULT_ENV"],
                    sha256={str(p.relative_to(ROOT)): sha(p) for p in paths if p.is_file()})
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(ledger["status_line"])


if __name__ == "__main__":
    main()
