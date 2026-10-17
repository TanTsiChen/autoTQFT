"""Reproduce K5 arithmetic without network access or writes to K1/inputs."""
import sys
sys.dont_write_bytecode = True
import hashlib
import json
import os
from pathlib import Path
import subprocess
import time

ROOT = Path(__file__).resolve().parents[1]


def input_hashes():
    return {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in (ROOT / "inputs").rglob("*") if p.is_file()}


def main():
    assert os.environ.get("CONDA_DEFAULT_ENV") == "instrMCPdev", "Activate instrMCPdev before running."
    before = input_hashes()
    env = os.environ.copy()
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    records = []
    for name in ("leech_bound.py", "d16e8_bound.py", "d4_triality.py", "a1_inner_reduction.py",
                 "a1_outer_bound.py", "glue_outer_bounds.py", "uniform_glue_bounds.py",
                 "d12_uniform_exclusion.py", "d6_uniform_bound.py", "a3_uniform_bound.py",
                 "a3_neighbor_refinement.py", "a1_uniform_neighbors.py", "mixed_glue_models.py",
                 "d8_central_neighbors.py", "a17_uniform_exclusion.py", "a15_uniform_exclusion.py",
                 "verify_uniform.py", "verify_results.py"):
        started = time.monotonic()
        with (ROOT / "results" / (name.removesuffix(".py") + ".log")).open("w") as log:
            run = subprocess.run([sys.executable, str(ROOT / "scripts" / name)], cwd=ROOT, env=env,
                                 stdout=log, stderr=subprocess.STDOUT)
        record = {"script": name, "exit_code": run.returncode, "seconds": round(time.monotonic() - started, 3)}
        records.append(record)
        print(json.dumps(record), flush=True)
        if run.returncode:
            print((ROOT / "results" / (name.removesuffix(".py") + ".log")).read_text())
            raise SystemExit(run.returncode)
    assert input_hashes() == before, "Read-only inputs changed."
    result = {"complete_reproduction": True, "inputs_unchanged": True, "input_hashes": before,
              "steps": records, "B905_fully_resolved": False}
    (ROOT / "results/reproduction.json").write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    main()
