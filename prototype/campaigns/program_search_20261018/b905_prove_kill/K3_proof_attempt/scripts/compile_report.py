"""Compile using an existing Tectonic binary and read-only local TeX bundle.

Usage: python scripts/compile_report.py --engine /path/to/tectonic --bundle /path/to/bundle
All caches, logs, and generated files are confined to this workspace.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--engine",required=True)
    ap.add_argument("--bundle",required=True)
    args = ap.parse_args()
    cache = ROOT/"results/tectonic-cache"
    cache.mkdir(parents=True,exist_ok=True)
    env = os.environ.copy()
    env.update(TECTONIC_CACHE_DIR=str(cache),TECTONIC_INTERNAL_TEST_ROOT=str(cache),SOURCE_DATE_EPOCH="1792195200")
    cmd=[str(Path(args.engine).resolve()),"-X","compile","--bundle",str(Path(args.bundle).resolve()),
         "--outdir","results","--keep-logs","--keep-intermediates","K3_REPORT.tex"]
    with (ROOT/"results/latex_build.txt").open("w") as log:
        result=subprocess.run(cmd,cwd=ROOT,env=env,stdout=log,stderr=subprocess.STDOUT,timeout=180)
    pdf=ROOT/"results/K3_REPORT.pdf"
    out=dict(command=cmd,exit_code=result.returncode,pdf_exists=pdf.exists(),
             tex_sha256=hashlib.sha256((ROOT/"K3_REPORT.tex").read_bytes()).hexdigest())
    if pdf.exists():
        out["pdf_sha256"]=hashlib.sha256(pdf.read_bytes()).hexdigest()
    (ROOT/"results/latex_build.json").write_text(json.dumps(out,indent=2)+"\n")
    print(json.dumps(out,indent=2))
    print((ROOT/"results/latex_build.txt").read_text()[-3000:])
    raise SystemExit(result.returncode)


if __name__ == "__main__":
    main()
