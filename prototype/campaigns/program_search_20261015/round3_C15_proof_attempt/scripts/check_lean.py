"""Compile local Lean files using an existing, read-only Mathlib installation.

Run from <local-python-env>. No Lake update, download, or write outside this directory.
Set C15_MATHLIB_PACKAGES to a compatible .lake/packages directory if needed.
"""
import json
import os
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
DEFAULT = Path.home() / "autoTQFT-data/work/multiplicity-budget/lean435/.lake/packages"
packages = Path(os.environ.get("C15_MATHLIB_PACKAGES", DEFAULT))
lean = Path.home() / ".elan/toolchains/leanprover--lean4---v4.35.0-rc3/bin/lean"
paths = [str(ROOT)] + [str(p / ".lake/build/lib/lean") for p in sorted(packages.iterdir())
                      if (p / ".lake/build/lib/lean").is_dir()]
env = dict(os.environ, LEAN_PATH=os.pathsep.join(paths))
version = subprocess.check_output([str(lean), "--version"], text=True, env=env)
records = []
for name in ["C15Finite", "C15_Extended"]:
    command = [str(lean), "-o", str(ROOT / "results" / (name + ".olean")), str(ROOT / (name + ".lean"))]
    if name == "C15_Extended":
        env["LEAN_PATH"] = os.pathsep.join([str(ROOT / "results")] + paths)
    p = subprocess.run(command, cwd=ROOT, env=env, capture_output=True, text=True)
    (ROOT / "results" / (name + "_lean.log")).write_text(p.stdout + p.stderr)
    print(name, p.returncode, p.stdout, p.stderr, flush=True)
    records.append(dict(file=name + ".lean", returncode=p.returncode,
                        log="results/" + name + "_lean.log"))
    if p.returncode:
        break
(ROOT / "results/lean_check.json").write_text(json.dumps(dict(
    version=version.strip(), packages=str(packages),
    checks=records, passed=len(records) == 2 and all(r["returncode"] == 0 for r in records)), indent=2)+"\n")
raise SystemExit(0 if len(records) == 2 and all(r["returncode"] == 0 for r in records) else 1)
