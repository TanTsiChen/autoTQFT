"""Offline verification driver; run in conda environment instrMCPdev.

python scripts/verify_b905.py --require-pdf

Runs the exact checks, exploratory certificates and source archive validation,
then checks report references and final-message length. It records versions,
stdout, return codes and hashes. PASS is not a formal proof-checking claim.
"""
import argparse
import ast
from concurrent.futures import ThreadPoolExecutor
import datetime as dt
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run_script(name):
    result = subprocess.run([sys.executable, str(ROOT / "scripts" / name)],
                            cwd=ROOT, capture_output=True, text=True, timeout=90)
    log = OUT / "verification" / (Path(name).stem + ".txt")
    log.write_text(result.stdout + result.stderr)
    return {"script": "scripts/" + name, "exit_code": result.returncode,
            "stdout_log": str(log.relative_to(ROOT)), "sha256": sha(ROOT / "scripts" / name)}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--require-pdf", action="store_true")
    args = parser.parse_args()
    assert os.environ.get("CONDA_DEFAULT_ENV") == "instrMCPdev", "Activate instrMCPdev first."
    (OUT / "verification").mkdir(exist_ok=True)
    scripts = ["check_b905.py", "check_c24.py", "modular_probe.py", "archive_sources.py"]
    with ThreadPoolExecutor(max_workers=4) as pool:
        runs = list(pool.map(run_script, scripts))
    assert all(r["exit_code"] == 0 for r in runs), runs
    for path in (ROOT / "scripts").glob("*.py"):
        ast.parse(path.read_text(), filename=str(path))
    tex = (ROOT / "B905_DECISION.tex").read_text()
    bibkeys = re.findall(r"\\bibitem\{([^}]+)\}", tex)
    citations = {key.strip() for group in re.findall(r"\\cite\{([^}]+)\}", tex)
                 for key in group.split(",")}
    assert len(bibkeys) == len(set(bibkeys)) and citations <= set(bibkeys)
    labels = re.findall(r"\\label\{([^}]+)\}", tex)
    references = set(re.findall(r"\\(?:eqref|ref)\{([^}]+)\}", tex))
    assert len(labels) == len(set(labels)) and references <= set(labels)
    stack = []
    for match in re.finditer(r"\\(begin|end)\{([^}]+)\}", tex):
        operation, name = match.groups()
        if operation == "begin":
            stack.append(name)
        else:
            assert stack and stack.pop() == name, match.group()
    assert not stack
    manifest = json.loads((OUT / "literature/inspection_manifest.json").read_text())
    assert set(bibkeys) == {x["bibkey"] for x in manifest["cited_sources"]}
    for item in manifest["cited_sources"]:
        if "pdf" in item:
            assert sha(ROOT / item["pdf"]) == item["sha256"]
        for generator in item.get("generator_files", []):
            assert sha(ROOT / generator["file"]) == generator["sha256"]
    modular = json.loads((OUT / "modular_probe.json").read_text())
    assert len(modular) == 6
    assert all(r["rational_finite_relaxation_pass"] is True for r in modular)
    c24 = json.loads((OUT / "c24_checks.json").read_text())
    assert c24["double_M12"]["A2_12_anomaly_free_rank_upper_bound"] == 15
    final = (ROOT / "final_message.md").read_text()
    assert 0 < len(final) < 3500
    assert not re.search(r"in progress|being updated|verification is pending", final, re.I)
    pdf_status = "not requested"
    if args.require_pdf:
        build = json.loads((OUT / "latex_build.json").read_text())
        assert build["exit_code"] == 0
        assert build["tex_sha256"] == sha(ROOT / "B905_DECISION.tex"), "Recompile changed TeX."
        pdf = OUT / "B905_DECISION.pdf"
        assert pdf.read_bytes().startswith(b"%PDF")
        assert build["pdf_sha256"] == sha(pdf)
        log = (OUT / "B905_DECISION.log").read_text()
        assert not re.search(r"undefined references|Citation .* undefined|Reference .* undefined|Overfull|Missing character|^!", log, re.M)
        pdf_status = "PASS: matching TeX/PDF hashes, successful build, resolved references"
    tracked = [ROOT / "B905_DECISION.tex", ROOT / "final_message.md", ROOT / "B905_FINAL.txt",
               ROOT / "TODO.md", OUT / "exact_checks.json", OUT / "c24_checks.json",
               OUT / "modular_probe.json", OUT / "literature/inspection_manifest.json",
               OUT / "literature/requests.jsonl"]
    report = {"status": "PASS", "time_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
              "conda_environment": os.environ["CONDA_DEFAULT_ENV"], "python_version": sys.version,
              "dependencies": {name: importlib.metadata.version(name)
                               for name in ("numpy", "sympy", "scipy", "requests", "beautifulsoup4")},
              "script_runs": runs, "report_bibliography_entries": len(bibkeys),
              "final_message_characters": len(final), "finite_modular_certificates": 6,
              "pdf_verification": pdf_status,
              "artifacts": [{"path": str(p.relative_to(ROOT)), "sha256": sha(p)} for p in tracked],
              "scope": "Exact finite arithmetic, finite quotient enumeration, source/file integrity and document checks; not a formal verification of VOA or group structure theorems."}
    (OUT / "verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({k: report[k] for k in ("status", "conda_environment", "report_bibliography_entries",
                                           "final_message_characters", "pdf_verification")}, indent=2))


if __name__ == "__main__":
    main()
