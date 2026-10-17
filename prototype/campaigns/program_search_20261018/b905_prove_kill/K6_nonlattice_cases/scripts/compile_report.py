"""Optional LaTeX/PDF verification; cache writes stay in K6.

Reuse the locally available engine and bundle read-only. This script may also
be given another Tectonic engine/bundle with the same command-line interface.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--engine", default="<home>/autoTQFT-data/work/program-search-20261018/A11/tools/tectonic")
    parser.add_argument("--bundle", default="<home>/autoTQFT-data/work/program-search-20261018/A11/tools/tex-bundle")
    args = parser.parse_args()
    assert os.environ.get("CONDA_DEFAULT_ENV") == "instrMCPdev"
    cache = ROOT / "results/tectonic-cache"
    cache.mkdir(exist_ok=True)
    env = dict(os.environ, TECTONIC_CACHE_DIR=str(cache),
               TECTONIC_INTERNAL_TEST_ROOT=str(cache), SOURCE_DATE_EPOCH="1792195200")
    command = [args.engine, "-X", "compile", "--bundle", args.bundle,
               "--outdir", "results", "--keep-logs", "K6_REPORT.tex"]
    result = subprocess.run(command, cwd=ROOT, env=env, text=True,
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=180)
    (ROOT / "results/latex_build.txt").write_text(result.stdout)
    record = dict(command=command, exit_code=result.returncode,
                  engine_sha256=hashlib.sha256(Path(args.engine).read_bytes()).hexdigest(),
                  tex_sha256=hashlib.sha256((ROOT / "K6_REPORT.tex").read_bytes()).hexdigest())
    pdf = ROOT / "results/K6_REPORT.pdf"
    if result.returncode == 0 and pdf.exists():
        import fitz
        record["pdf_sha256"] = hashlib.sha256(pdf.read_bytes()).hexdigest()
        images = ROOT / "results/report_pages"
        images.mkdir(exist_ok=True)
        for old in list(images.glob("page_*.png")) + list(images.glob("contact*.png")):
            old.unlink()
        with fitz.open(pdf) as doc:
            record["pages"] = len(doc)
            for i, page in enumerate(doc):
                page.get_pixmap(matrix=fitz.Matrix(1.25, 1.25)).save(images / f"page_{i+1:02}.png")
            (ROOT / "results/K6_REPORT.txt").write_text("\n".join(p.get_text() for p in doc))
        from PIL import Image, ImageDraw
        pages = sorted(images.glob("page_*.png"))
        for start in range(0, len(pages), 6):
            sheet = Image.new("RGB", (1224, 1110), "#c4c4c4")
            draw = ImageDraw.Draw(sheet)
            for j, path in enumerate(pages[start:start+6]):
                with Image.open(path) as source:
                    thumb = source.convert("RGB")
                    thumb.thumbnail((396, 522))
                    x, y = (j % 3)*408+6, (j//3)*555+23
                    sheet.paste(thumb, (x, y))
                    draw.text((x, y-18), path.stem, fill="black")
            sheet.save(images / f"contact_{start+1:02}_{min(start+6, len(pages)):02}.png")
    (ROOT / "results/latex_build.json").write_text(json.dumps(record, indent=2) + "\n")
    print(result.stdout)
    print(json.dumps(record, indent=2))
    raise SystemExit(result.returncode)


if __name__ == "__main__":
    main()
