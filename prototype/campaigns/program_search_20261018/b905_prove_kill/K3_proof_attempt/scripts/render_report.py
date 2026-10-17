"""Render the compiled PDF with Poppler and record text-boundary checks."""
import json
from pathlib import Path
import subprocess

import fitz
from PIL import Image, ImageDraw

ROOT=Path(__file__).resolve().parents[1]


def main():
    out=ROOT/"results/render"
    out.mkdir(exist_ok=True)
    pdf=ROOT/"results/K3_REPORT.pdf"
    subprocess.run(["pdftoppm","-r","90","-png",str(pdf),str(out/"page")],check=True)
    doc=fitz.open(pdf)
    checks=[]
    for page in doc:
        blocks=page.get_text("blocks")
        outside=[b[:4] for b in blocks if b[0]<0 or b[1]<0 or b[2]>page.rect.width+1 or b[3]>page.rect.height+1]
        assert not outside
        checks.append(dict(page=page.number+1,text_blocks=len(blocks),outside_page=outside))
    pages=sorted(out.glob("page-*.png"))
    width=510
    thumbs=[]
    for p in pages:
        im=Image.open(p).convert("RGB")
        im.thumbnail((width,700))
        thumbs.append(im)
    for start in range(0,len(thumbs),6):
        subset=thumbs[start:start+6]
        montage=Image.new("RGB",(3*(width+12),2*730),"#dddddd")
        draw=ImageDraw.Draw(montage)
        for i,im in enumerate(subset):
            px,py=(i%3)*(width+12),(i//3)*730
            montage.paste(im,(px,py+22))
            draw.text((px+5,py+3),f"Page {start+i+1}",fill="black")
        montage.save(out/f"montage-{start//6+1}.png")
    (ROOT/"results/layout_checks.json").write_text(json.dumps(dict(pages=len(doc),renderer="Poppler pdftoppm, 90 dpi",checks=checks),indent=2)+"\n")
    print(json.dumps(dict(pages=len(doc),montages=[str(p.relative_to(ROOT)) for p in sorted(out.glob("montage-*.png"))]),indent=2))


if __name__=="__main__":
    main()
