"""Optional offline LaTeX build; all caches and outputs stay inside K10."""
from pathlib import Path
import argparse
import hashlib
import json
import os
import subprocess

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--engine", default="<tmp>")
    parser.add_argument("--bundle", default=str(ROOT.parent / "K2/tools/tex-bundle"))
    args = parser.parse_args()
    engine, bundle = Path(args.engine), Path(args.bundle)
    assert engine.is_file(), "Supply an installed Tectonic engine with --engine."
    assert (bundle / "SHA256SUM").is_file(), "Supply a local TeX bundle with --bundle."
    out = ROOT / "results"
    cache = out / "tectonic-cache"
    cache.mkdir(parents=True, exist_ok=True)
    env = os.environ.copy()
    env.update(TECTONIC_CACHE_DIR=str(cache), TECTONIC_INTERNAL_TEST_ROOT=str(cache),
               SOURCE_DATE_EPOCH="1792281600")
    command = [str(engine), "-X", "compile", "--bundle", str(bundle), "--outdir", str(out),
               "--keep-logs", "--keep-intermediates", "K10_REPORT.tex"]
    with (out / "latex_build.txt").open("w") as log:
        run = subprocess.run(command, cwd=ROOT, env=env, stdout=log,
                             stderr=subprocess.STDOUT, timeout=60)
    pdf = out / "K10_REPORT.pdf"
    manifest = {"command": command, "exit_code": run.returncode,
                "engine_sha256": hashlib.sha256(engine.read_bytes()).hexdigest(),
                "tex_sha256": hashlib.sha256((ROOT / "K10_REPORT.tex").read_bytes()).hexdigest(),
                "pdf_exists": pdf.exists()}
    if pdf.exists():
        manifest["pdf_sha256"] = hashlib.sha256(pdf.read_bytes()).hexdigest()
    (out / "latex_build.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(json.dumps(manifest, indent=2))
    if run.returncode:
        print((out / "latex_build.txt").read_text()[-6000:])
    raise SystemExit(run.returncode)


if __name__ == "__main__":
    main()
