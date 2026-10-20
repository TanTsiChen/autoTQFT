#!/usr/bin/env python
"""Record every weighted tuple, retaining the ordered stopping point."""
import csv
import hashlib
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/round6"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    assert os.environ.get("CONDA_DEFAULT_ENV") == "instrMCPdev"
    source = json.loads((ROOT / "results/round5/manifest.json").read_text())["ledger"]
    verified = json.loads((OUT / "verification.json").read_text())
    proof = json.loads((OUT / "defect_one.json").read_text())
    boundary = json.loads((OUT / "tuple_02_boundary.json").read_text())
    assert verified["passed"]
    assert verified["certificate_sha256"] == sha(OUT / "defect_one.json")
    assert verified["proof_sha256"] == sha(OUT / "defect_one_certificate.tex")
    assert verified["tuple_02_boundary_sha256"] == sha(OUT / "tuple_02_boundary.json")
    assert boundary["proof_sha256"] == sha(OUT / "tuple_02_boundary.tex")
    assert proof["theorem_b_upper_bound"] == 4
    tuples = sorted((r["r"], r["b"], r["k"], r["delta"]) for r in source)
    assert len(tuples) == len(set(tuples)) == 15
    assert tuples[:2] == [(21, 6, 15, 1), (21, 7, 14, 2)]
    rows = []
    for number, (r, b, k, delta) in enumerate(tuples, 1):
        assert r == b+k and delta == 16-k
        row = {"number": number, "tuple_r_b_k_delta": f"({r},{b},{k},{delta})",
               "c": 32, "r": r, "b": b, "k": k, "delta": delta}
        if k == 15:
            assert b > proof["theorem_b_upper_bound"]
            row.update(method="determinant-four and exact phase contradiction",
                       certificate_path="results/round6/defect_one_certificate.tex",
                       finite_certificate_path="results/round6/defect_one.json",
                       verdict="INFEASIBLE",
                       investigation="first tuple" if number == 1 else "immediate consequence of tuple 1; no separate investigation")
        elif number == 2:
            row.update(method="integral character-envelope subcase excluded; nonintegral envelope unresolved",
                       certificate_path="results/round6/tuple_02_boundary.tex",
                       finite_certificate_path="results/round6/tuple_02_boundary.json",
                       verdict="OPEN", investigation="second tuple; stopping point")
        else:
            row.update(method="not reached", certificate_path="", finite_certificate_path="",
                       verdict="OPEN", investigation="not reached in ordered investigation")
        rows.append(row)
    closed = sum(row["verdict"] == "INFEASIBLE" for row in rows)
    assert closed == 5
    ledger = {"status": "OPEN", "KILL": False, "tuples_closed": closed,
              "tuples_total": 15, "status_line": f"STATUS: OPEN; no KILL; tuples_closed={closed}/15",
              "active_investigation_order": [[21, 6, 15, 1], [21, 7, 14, 2]],
              "stopped_at": [21, 7, 14, 2],
              "later_exclusions_are_immediate_theorem_consequences": True,
              "higher_glue_ranks_investigated": False,
              "all_fifteen_closed": False, "c32_closed": False,
              "rows": rows}
    (OUT / "tuple_status.json").write_text(json.dumps(ledger, indent=2) + "\n")
    with (OUT / "tuple_status.csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    files = [OUT / name for name in ["defect_one_certificate.tex", "defect_one.json",
             "tuple_02_boundary.tex", "tuple_02_boundary.json", "verification.json",
             "tuple_status.json", "tuple_status.csv"]]
    files += [ROOT / name for name in ["scripts/round6_defect_one.py", "scripts/verify_round6.py",
              "scripts/round6_ledger.py", "K12_REPORT.tex", "TODO.md", "final_message.md",
              "ARISTOTLE_TARGETS.txt", "results/K12_REPORT.pdf"]]
    manifest = {key: value for key, value in ledger.items() if key != "rows"}
    manifest.update(conda_environment=os.environ["CONDA_DEFAULT_ENV"],
                    exact_proof_kind="written universal proof; finite identities independently verified; no new Lean build",
                    sha256={str(p.relative_to(ROOT)): sha(p) for p in files if p.is_file()})
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(ledger["status_line"])


if __name__ == "__main__":
    main()
