"""Primary references. Cache only small PDFs."""
import measure,sys,subprocess,time
from pathlib import Path
measure.begin()
for a in ['quant-ph/0304007','quant-ph/0311193','2605.19453','1206.0755','2211.13372','1609.08579','2611.25019','quant-ph/0205064']:
    file=Path('refs/r8_'+a.replace('/','_')+'.pdf')
    if not file.exists():
        if sum(p.stat().st_size for p in Path('refs').glob('r8_*.pdf'))>145000000:break
        time.sleep(3.6)
        r=subprocess.run(['curl','--max-time','32','--max-filesize','9500000','-fsSL','https://arxiv.org/pdf/'+a],capture_output=True)
        if r.returncode or not r.stdout.startswith(b'%PDF'):
            print(a,'unavailable',r.stderr[:120],flush=True)
            continue
        file.write_bytes(r.stdout)
    txt=file.with_suffix('.txt')
    if not txt.exists():subprocess.run(['pdftotext','-layout',str(file),str(txt)],check=True)
    print(a,file.stat().st_size,' '.join(txt.read_text().split())[:180],flush=True)
