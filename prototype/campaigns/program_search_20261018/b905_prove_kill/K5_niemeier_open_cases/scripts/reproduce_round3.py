"""Reproduce all five assigned exclusions, without changing other verdicts."""
import sys
sys.dont_write_bytecode = True
import hashlib
import json
import os
from pathlib import Path
import subprocess
import time

ROOT = Path(__file__).resolve().parents[1]


def hashes():
    return {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in (ROOT / "inputs").rglob("*") if p.is_file()}


def main():
    assert os.environ.get("CONDA_DEFAULT_ENV") == "instrMCPdev"
    before = hashes()
    env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}
    records = []
    steps = [(name, [sys.executable, "scripts/"+name+".py"]) for name in
             ("d8_uniform_exclusion", "d4_central_neighbors", "d4_component_exclusion", "round3_d_even")]
    steps += [("round3_a3_neighbors", [sys.executable, "-c",
        "import sys; sys.path.insert(0,'scripts'); from a3_neighbor_refinement import main; main('D6_4_round3_pencils.json','A3_8_round3_neighbors.json')"])]
    steps += [(name, [sys.executable, "scripts/"+name+".py"]) for name in
              ("round3_a3", "a1_component_saturation", "a1_orbifold_exclusion", "verify_round3", "sync_round3_verdicts")]
    for name, command in steps:
        start = time.monotonic()
        logfile = ROOT / "results" / (name+".log")
        with logfile.open("w") as log:
            run = subprocess.run(command, cwd=ROOT, env=env, stdout=log, stderr=subprocess.STDOUT)
        row = {"step": name, "exit_code": run.returncode, "seconds": round(time.monotonic()-start, 3)}
        records.append(row)
        print(json.dumps(row), flush=True)
        if run.returncode:
            print(logfile.read_text())
            raise SystemExit(run.returncode)
    assert before == hashes()
    out = {"complete_reproduction": True, "environment": "instrMCPdev", "inputs_unchanged": True,
           "steps": records, "five_assigned_cases_excluded": True, "KILL": False,
           "B905_fully_resolved_at_c24": False}
    (ROOT / "results/round3_reproduction.json").write_text(json.dumps(out, indent=2)+"\n")


if __name__ == "__main__":
    main()
