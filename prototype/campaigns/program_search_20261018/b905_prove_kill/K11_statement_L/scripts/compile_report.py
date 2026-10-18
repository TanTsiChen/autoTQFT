"""Compile the requested TeX report and render every page for visual review."""
from pathlib import Path
import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def main():
    assert Path(sys.prefix).name == "instrMCPdev"
    parser = argparse.ArgumentParser()
    parser.add_argument("--engine", default="<tmp>")
    parser.add_argument("--bundle", default=str(ROOT.parent / "K2/tools/tex-bundle"))
    args = parser.parse_args()
    engine, bundle = Path(args.engine), Path(args.bundle)
    assert engine.is_file() and (bundle / "SHA256SUM").is_file()
    out = ROOT / "results"
    cache = out / "tectonic-cache"
    cache.mkdir(parents=True, exist_ok=True)
    env = os.environ.copy()
    env.update(TECTONIC_CACHE_DIR=str(cache), TECTONIC_INTERNAL_TEST_ROOT=str(cache),
               SOURCE_DATE_EPOCH="1792281600")
    command = [str(engine), "-X", "compile", "--bundle", str(bundle), "--outdir", str(out),
               "--keep-logs", "--keep-intermediates", "K11_REPORT.tex"]
    with (out / "latex_build.txt").open("w") as log:
        run = subprocess.run(command, cwd=ROOT, env=env, stdout=log,
                             stderr=subprocess.STDOUT, timeout=60)
    if run.returncode:
        print((out / "latex_build.txt").read_text()[-5000:])
        raise SystemExit(run.returncode)
    pdf = out / "K11_REPORT.pdf"
    pages = out / "report_pages"
    pages.mkdir(exist_ok=True)
    for old in pages.glob("page-*.png"):
        old.unlink()
    renderer = shutil.which("pdftoppm")
    assert renderer is not None
    render = subprocess.run([renderer, "-r", "95", "-png", str(pdf), str(pages / "page")],
                            capture_output=True, text=True, timeout=60)
    assert render.returncode == 0, render.stderr
    from PIL import Image, ImageOps, ImageDraw
    files = sorted(pages.glob("page-*.png"))
    from pypdf import PdfReader
    assert len(files) == len(PdfReader(pdf).pages)
    thumbs = []
    for p in files:
        im = Image.open(p).convert("RGB")
        im.thumbnail((400, 540))
        cell = Image.new("RGB", (420, 570), "#dddddd")
        cell.paste(im, ((420 - im.width) // 2, 20))
        ImageDraw.Draw(cell).text((12, 550), p.name, fill="black")
        thumbs.append(cell)
    cols = 3
    sheet = Image.new("RGB", (cols * 420, ((len(thumbs) + cols - 1) // cols) * 570), "white")
    for i, im in enumerate(thumbs):
        sheet.paste(im, ((i % cols) * 420, (i // cols) * 570))
    sheet.save(pages / "contact_sheet.png")
    result = {"python": sys.executable, "command": command, "exit_code": run.returncode,
              "renderer": renderer, "rendered_pages": len(files),
              "engine_sha256": hashlib.sha256(engine.read_bytes()).hexdigest(),
              "tex_sha256": hashlib.sha256((ROOT / "K11_REPORT.tex").read_bytes()).hexdigest(),
              "pdf_sha256": hashlib.sha256(pdf.read_bytes()).hexdigest()}
    (out / "latex_build.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
