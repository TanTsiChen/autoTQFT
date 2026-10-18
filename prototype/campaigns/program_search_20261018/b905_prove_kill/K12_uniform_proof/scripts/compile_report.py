#!/usr/bin/env python
"""Build and render K12 with local TeX resources; no user-directory writes.

The Tectonic cache configuration follows the existing K11 build helper.
The external engine and TeX bundle are read-only tools, not mathematical inputs.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

from PIL import Image, ImageDraw
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]


def main():
    assert os.environ.get("CONDA_DEFAULT_ENV") == "instrMCPdev"
    parser = argparse.ArgumentParser()
    parser.add_argument("--engine", default="<tmp>")
    parser.add_argument("--bundle", default=str(ROOT.parent / "K2/tools/tex-bundle"))
    args = parser.parse_args()
    engine, bundle = Path(args.engine), Path(args.bundle)
    assert engine.is_file() and (bundle / "SHA256SUM").is_file()
    out = ROOT / "results"
    cache = ROOT / "tmp/pdfs/tectonic-cache"
    cache.mkdir(parents=True, exist_ok=True)
    env = os.environ.copy()
    env.update(TECTONIC_CACHE_DIR=str(cache), TECTONIC_INTERNAL_TEST_ROOT=str(cache),
               SOURCE_DATE_EPOCH="1792281600")
    command = [str(engine), "-X", "compile", "--bundle", str(bundle), "--outdir", str(out),
               "--keep-logs", "K12_REPORT.tex"]
    with (out / "tex_build.log").open("w") as log:
        run = subprocess.run(command, cwd=ROOT, env=env, stdout=log,
                             stderr=subprocess.STDOUT, timeout=60)
    assert run.returncode == 0, (out / "tex_build.log").read_text()[-6000:]
    pdf = out / "K12_REPORT.pdf"
    pages = ROOT / "tmp/pdfs/pages"
    pages.mkdir(parents=True, exist_ok=True)
    for old in pages.glob("page-*.png"):
        old.unlink()
    renderer = shutil.which("pdftoppm")
    assert renderer
    subprocess.run([renderer, "-r", "95", "-png", str(pdf), str(pages / "page")],
                   check=True, capture_output=True, timeout=60)
    files = sorted(pages.glob("page-*.png"))
    assert len(files) == len(PdfReader(pdf).pages)
    for start in range(0, len(files), 6):
        batch = files[start:start + 6]
        sheet = Image.new("RGB", (1260, 570 * ((len(batch) + 2) // 3)), "#dddddd")
        for j, path in enumerate(batch):
            im = Image.open(path).convert("RGB")
            im.thumbnail((400, 535))
            x, y = (j % 3) * 420, (j // 3) * 570
            sheet.paste(im, (x + (420 - im.width) // 2, y + 10))
            ImageDraw.Draw(sheet).text((x + 12, y + 550), path.name, fill="black")
        sheet.save(pages / f"contact-{start // 6 + 1}.png")
    result = {"command": command, "exit_code": run.returncode, "python": sys.executable,
              "rendered_pages": len(files), "engine_sha256": hashlib.sha256(engine.read_bytes()).hexdigest(),
              "tex_sha256": hashlib.sha256((ROOT / "K12_REPORT.tex").read_bytes()).hexdigest(),
              "pdf_sha256": hashlib.sha256(pdf.read_bytes()).hexdigest(),
              "visual_inspection": "pending"}
    (out / "report_build.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result))


if __name__ == "__main__":
    main()
