"""Render the current report and create correctly ordered inspection sheets."""
import sys
sys.dont_write_bytecode = True
from pathlib import Path
import subprocess
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]


def main():
    dest = ROOT / "results/render"
    dest.mkdir(exist_ok=True)
    # Only remove these scripts' own prior raster intermediates.
    for pattern in ("page-*.png", "montage-*.png"):
        for path in dest.glob(pattern):
            path.unlink()
    subprocess.run(["pdftoppm", "-scale-to", "1400", "-png", str(ROOT / "results/K5_REPORT.pdf"),
                    str(dest / "page")], check=True)
    pages = sorted(dest.glob("page-*.png"), key=lambda p: int(p.stem.split("-")[-1]))
    for start in range(0, len(pages), 4):
        canvas = Image.new("RGB", (1400, 1850), "#d4d4d4")
        for j, path in enumerate(pages[start:start + 4]):
            with Image.open(path) as source:
                im = source.convert("RGB")
                im.thumbnail((680, 880))
            x, y = (j % 2) * 700 + 10, (j // 2) * 925 + 28
            canvas.paste(im, (x, y))
            ImageDraw.Draw(canvas).text((x, y - 18), path.stem, fill="black")
        canvas.save(dest / f"montage-{start // 4 + 1}.png")
    print("Rendered", len(pages), "current pages.")


if __name__ == "__main__":
    main()
