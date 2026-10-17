"""Reproduce every finite result; preserve all supplied input bytes."""
import hashlib
import argparse
import json
import os
from pathlib import Path
import platform
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results"


def hashes(paths):
    return {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(paths) if p.is_file()}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--verify-artifacts', action='store_true',
                        help='Recheck final artifact consistency without repeating computations.')
    args = parser.parse_args()
    assert os.environ.get("CONDA_DEFAULT_ENV") == "instrMCPdev", "Activate instrMCPdev."
    OUT.mkdir(exist_ok=True)
    inputs_before = hashes((ROOT / "inputs").rglob("*"))
    if not args.verify_artifacts:
        with (OUT / "outer_groups.jsonl").open("w") as log:
            subprocess.run(["zsh", "scripts/run_gap.sh", "scripts/outer_groups.g"],
                           cwd=ROOT, stdout=log, check=True, timeout=120)
        for script in ("check_bounds.py", "no39_bounds.py", "open_case_bounds.py",
                       "a1_rank15.py", "search_a1.py", "continuation_bounds.py"):
            subprocess.run([sys.executable, "scripts/" + script], cwd=ROOT, check=True, timeout=180)
        with (OUT / 'no16_outer.json').open('w') as log:
            subprocess.run(['zsh','scripts/run_gap.sh','scripts/no16_outer.g'],
                           cwd=ROOT, stdout=log, check=True, timeout=120)
        for script in ('continuation_bounds.py','no25_profiles.py','no25_lp.py',
                       'verify_no25.py','make_verdicts.py','compile_report.py'):
            subprocess.run([sys.executable,'scripts/'+script],cwd=ROOT,check=True,timeout=180)
    else:
        assert (OUT/'verification.json').exists(), 'Run a complete reproduction first.'
    inputs_after = hashes((ROOT / "inputs").rglob("*"))
    assert inputs_before == inputs_after
    verdicts = json.loads((OUT / "verdicts.json").read_text())
    assert len(verdicts["excluded_numbers"]) == 23
    assert verdicts["unresolved_numbers"] == []
    assert verdicts['total_non_lattice_excluded'] == 46
    final = (ROOT / "final_message.md").read_text()
    assert len(final) < 2500
    tex = (ROOT / "K6_REPORT.tex").read_text()
    assert "all 23 assigned cases excluded" in tex
    assert "unresolved" not in (OUT / "verdict_table.tex").read_text().lower()
    for item in ("source_table", "verdict_table"):
        assert f"\\input{{results/{item}.tex}}" in tex
        assert (OUT / f"{item}.tex").exists()
    source_manifest = json.loads((OUT / "sources/manifest.json").read_text())
    for name, item in source_manifest.items():
        assert hashlib.sha256((OUT / f"sources/{name}.pdf").read_bytes()).hexdigest() == item["sha256"]
    pdf_files = []
    if (OUT / "latex_build.json").exists():
        build = json.loads((OUT / "latex_build.json").read_text())
        assert build["exit_code"] == 0, "Recompile the report successfully."
        assert build["tex_sha256"] == hashlib.sha256((ROOT / "K6_REPORT.tex").read_bytes()).hexdigest()
        pdf_files = [OUT / "K6_REPORT.pdf"]
        assert build["pdf_sha256"] == hashlib.sha256(pdf_files[0].read_bytes()).hexdigest()
    record = dict(status="PASS: finite calculations and artifact consistency",
                  limitation="Finite certificates are exact; VOA/compact-group deductions and the supplied Monster theorem are mathematical dependencies, not formalized proofs",
                  conda_environment=os.environ["CONDA_DEFAULT_ENV"], python=platform.python_version(),
                  inputs_unchanged=True, input_hashes=inputs_after,
                  assigned_cases_excluded=23,total_non_lattice_excluded=46,
                  final_message_characters=len(final),
                  artifact_hashes=hashes(list((ROOT / "scripts").glob("*")) +
                                         [ROOT / "K6_REPORT.tex", ROOT / "final_message.md", ROOT / "TODO.md"] +
                                         pdf_files +
                                         list(OUT.glob("*.json")) + list(OUT.glob("*.tex")) +
                                         list(OUT.glob('*.jsonl')) + list(OUT.glob('*.g'))))
    # The verifier's own previous output is not an input to its manifest.
    record["artifact_hashes"].pop("results/verification.json", None)
    (OUT / "verification.json").write_text(json.dumps(record, indent=2) + "\n")
    print(json.dumps({k: v for k, v in record.items() if not k.endswith("hashes")}, indent=2))


if __name__ == "__main__":
    main()
