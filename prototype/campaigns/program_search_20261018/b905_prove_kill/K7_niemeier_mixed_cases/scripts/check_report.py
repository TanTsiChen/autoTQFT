"""Compile TeX to XDV for syntax/layout diagnostics, with local caches.

Reuse the read-only Tectonic engine and TeX bundle recorded by K5.
The requested report artifact is the TeX source, not a PDF.
"""
import sys
sys.dont_write_bytecode = True
import hashlib
import json
import os
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]


def main():
    assert os.environ.get("CONDA_DEFAULT_ENV") == "instrMCPdev"
    old = json.loads((ROOT/"inputs/K5_results/latex_build.json").read_text())
    engine,bundle = Path(old["engine"]),Path(old["bundle"])
    assert engine.is_file() and bundle.is_dir()
    cache = ROOT/"results/tectonic-cache"
    cache.mkdir(exist_ok=True)
    env = os.environ.copy()
    env.update(TECTONIC_CACHE_DIR=str(cache),TECTONIC_INTERNAL_TEST_ROOT=str(cache),SOURCE_DATE_EPOCH="1792195200")
    command = [str(engine),"-X","compile","--bundle",str(bundle),"--outdir","results",
               "--outfmt","xdv","--keep-logs","--keep-intermediates","K7_REPORT.tex"]
    with (ROOT/"results/latex_check.txt").open("w") as log:
        run = subprocess.run(command,cwd=ROOT,env=env,stdout=log,stderr=subprocess.STDOUT,timeout=180)
    log = (ROOT/"results/latex_check.txt").read_text()
    texlog = (ROOT/"results/K7_REPORT.log").read_text()
    warnings = [line for line in texlog.splitlines()
                if "Warning:" in line or "Overfull" in line or "Underfull" in line]
    out = dict(exit_code=run.returncode,engine=str(engine),bundle=str(bundle),output_format="xdv",
               tex_sha256=hashlib.sha256((ROOT/"K7_REPORT.tex").read_bytes()).hexdigest(),diagnostics=log,
               warnings=warnings, all_checks_passed=run.returncode == 0 and not warnings)
    (ROOT/"results/latex_check.json").write_text(json.dumps(out,indent=2)+"\n")
    print(log[-5000:])
    if warnings:
        print("\n".join(warnings))
    raise SystemExit(run.returncode or int(bool(warnings)))


if __name__ == "__main__":
    main()
