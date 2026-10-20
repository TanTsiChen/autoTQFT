#!/usr/bin/env python
"""Update the active ledger without promoting subcase proofs to tuple closures."""
import csv
import hashlib
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/round8"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    assert os.environ.get("CONDA_DEFAULT_ENV") == "instrMCPdev"
    verified = json.loads((OUT / "verification.json").read_text())
    assert verified["passed"]
    for key, filename in (("certificate", "odd_cut.json"), ("proof", "odd_cut_certificate.tex"),
                          ("even_cut_proof", "even_cut_certificate.tex"),
                          ("odd_small_cut_proof", "odd_small_cut_boundary.tex"),
                          ("odd_local_boundary", "odd_local_boundary.json")):
        assert verified[key + "_sha256"] == sha(OUT / filename)
    old = json.loads((ROOT / "results/round7/tuple_status.json").read_text())
    rows = old["rows"]
    row = rows[2]
    assert [row[k] for k in ("r", "b", "k")] == [21, 8, 13] and row["verdict"] == "OPEN"
    row.update(method="integral envelopes; all unimodular and even nontrivial half-cuts; odd index-two (4,4) cuts excluded; odd (1,16) and (1,4) cuts unresolved",
               certificate_path="results/round8/odd_small_cut_boundary.tex",
               finite_certificate_path="results/round8/odd_cut.json",
               investigation="round 8 sole active tuple; narrowed odd-cut boundary; OPEN")
    assert sum(r["verdict"] == "INFEASIBLE" for r in rows) == 9
    current = {"status": "OPEN", "KILL": False, "tuples_closed": 9, "tuples_total": 15,
               "status_line": "tuples_closed=9/15", "active_investigation_order": [[21, 8, 13, 3]],
               "active_tuple": [21, 8, 13, 3], "stopped_at": [21, 8, 13, 3],
               "all_fifteen_closed": False, "c32_closed": False,
               "remaining_active_cases": [
                   "odd index-two half-cut (1,16): negative unimodular side of rank 8 with two independent odd character factors; odd determinant-16 side of rank 24",
                   "odd index-four half-cut with determinants (1,4), with a nontrivial cut of the odd determinant-four factor under the reduction kernel"],
               "proof_paths": ["results/round8/odd_cut_certificate.tex", "results/round8/even_cut_certificate.tex",
                               "results/round8/odd_small_cut_boundary.tex"], "rows": rows}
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
        if row["k"] == 15:
            cert, method, verdict = "Round 6", "Determinant four; phases", "Excluded"
        elif row["k"] == 14:
            cert, method, verdict = "Round 7", "All determinant-16 cuts", "Excluded"
        elif row["number"] == 3:
            cert, method, verdict = "Round 8, partial", "Two odd-cut cases remain", "Open"
        else:
            cert, method, verdict = "None", "Not reached", "Open"
        table.append(f"${row['tuple_r_b_k_delta']}$ & {cert} & {method} & {verdict}\\\\")
    table += [r"\bottomrule", r"\end{longtable}\endgroup"]
    (OUT / "tuple_table.tex").write_text("\n".join(table) + "\n")
    sources = json.loads((ROOT / "results/round7/lean_inputs.json").read_text())
    for item in sources["declarations"]:
        assert item["sha256"] == sha(Path(item["source_path"]))
    sources["source_declarations_inspected_here"] = True
    sources["round"] = 8
    (OUT / "lean_inputs.json").write_text(json.dumps(sources, indent=2) + "\n")
    paths = [p for p in OUT.iterdir() if p.is_file() and p.name != "manifest.json"]
    paths += [ROOT / name for name in ("scripts/round8_odd_cut.py", "scripts/verify_round8.py", "scripts/round8_ledger.py",
              "K12_REPORT.tex", "TODO.md", "ARISTOTLE_TARGETS.txt", "final_message.md", "results/K12_REPORT.pdf",
              "results/round6/tuple_status.csv", "results/round6/tuple_status.json")]
    manifest = {key: value for key, value in current.items() if key != "rows"}
    manifest.update(conda_environment=os.environ["CONDA_DEFAULT_ENV"],
                    sha256={str(path.relative_to(ROOT)): sha(path) for path in paths if path.is_file()})
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(current["status_line"])


if __name__ == "__main__":
    main()
