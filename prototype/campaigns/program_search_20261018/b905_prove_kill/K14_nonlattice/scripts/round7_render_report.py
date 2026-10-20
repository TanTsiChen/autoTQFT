"""Render round seven with the inherited per-process 3 GiB monitoring."""
from pathlib import Path
import json
import subprocess
import time
import psutil
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
qa = ROOT / 'results/qa'
for old in list(qa.glob('round7-page-*.png')) + list(qa.glob('round7-contact-*.png')):
    old.unlink()
cmd = ['pdftoppm', '-r', '100', '-png', str(qa / 'K14_REPORT.pdf'), str(qa / 'round7-page')]
p = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
proc = psutil.Process(p.pid)
peak = 0
limit = 3 * 1024**3
while p.poll() is None:
    try:
        rss = proc.memory_info().rss
        peak = max(peak, rss)
        if rss >= limit:
            p.kill()
            raise RuntimeError('Renderer RSS limit')
    except psutil.NoSuchProcess:
        pass
    time.sleep(.03)
if p.returncode:
    raise RuntimeError(p.stderr.read().decode())
pages = sorted(qa.glob('round7-page-*.png'))
for start in range(0, len(pages), 6):
    sheet = Image.new('RGB', (1080, 1000), '#dddddd')
    draw = ImageDraw.Draw(sheet)
    for j, path in enumerate(pages[start:start + 6]):
        with Image.open(path) as im:
            im.thumbnail((350, 460))
            x = 10 + 360 * (j % 3)
            y = 25 + 500 * (j // 3)
            sheet.paste(im, (x, y))
            draw.text((x, y - 18), path.stem, fill='black')
    sheet.save(qa / f'round7-contact-{start // 6 + 1}.png')
out = dict(status='PASS', pages=len(pages), renderer_peak_rss_bytes=peak,
           rss_watchdog_bytes=limit, render_dpi=100, visual_review_required=True)
(qa / 'round7_render.json').write_text(json.dumps(out, indent=2) + '\n')
print(json.dumps(out))
