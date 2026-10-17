"""Compile the TeX report using the previously archived read-only TeX toolchain.

Override --engine and --bundle to use another Tectonic 0.15 installation.
All cache, format and output writes are kept in K5.
"""
import sys
sys.dont_write_bytecode = True
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
OLD = Path("<home>/autoTQFT-data/work/program-search-20261018/A11/tools")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--engine", type=Path, default=OLD / "tectonic")
    parser.add_argument("--bundle", type=Path, default=OLD / "tex-bundle")
    args = parser.parse_args()
    assert os.environ.get("CONDA_DEFAULT_ENV") == "instrMCPdev"
    assert args.engine.is_file() and args.bundle.is_dir()
    cache = ROOT / "results/tectonic-cache"
    cache.mkdir(exist_ok=True)
    env = os.environ.copy()
    env.update(TECTONIC_CACHE_DIR=str(cache), TECTONIC_INTERNAL_TEST_ROOT=str(cache), SOURCE_DATE_EPOCH="1792195200")
    command = [str(args.engine), "-X", "compile", "--bundle", str(args.bundle), "--outdir", "results",
               "--keep-logs", "--keep-intermediates", "K5_REPORT.tex"]
    with (ROOT / "results/latex_build.txt").open("w") as log:
        run = subprocess.run(command, cwd=ROOT, env=env, stdout=log, stderr=subprocess.STDOUT, timeout=180)
    report = {"exit_code": run.returncode, "engine": str(args.engine), "bundle": str(args.bundle),
              "engine_read_only": True, "cache": str(cache.relative_to(ROOT)),
              "tex_sha256": hashlib.sha256((ROOT / "K5_REPORT.tex").read_bytes()).hexdigest()}
    if (ROOT / "results/K5_REPORT.pdf").exists():
        report["pdf_sha256"] = hashlib.sha256((ROOT / "results/K5_REPORT.pdf").read_bytes()).hexdigest()
    (ROOT / "results/latex_build.json").write_text(json.dumps(report, indent=2) + "\n")
    print((ROOT / "results/latex_build.txt").read_text()[-5000:])
    raise SystemExit(run.returncode)


if __name__ == "__main__":
    main()
