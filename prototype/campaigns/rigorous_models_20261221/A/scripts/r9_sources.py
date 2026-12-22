"""Primary references. Cache only small PDFs."""
import measure,sys,subprocess,time
from pathlib import Path
measure.begin()
for a in ['0908.4219','1605.01718','1405.1575','1211.5118','1306.5722','2007.00670','1012.0560','1403.2402','2506.07244','2601.20012','2204.04699']:
    file=Path('refs/r9_'+a.replace('/','_')+'.pdf')
    if not file.exists():
        if sum(p.stat().st_size for p in Path('refs').glob('r9_*.pdf'))>145000000:break
        time.sleep(3.6)
        r=subprocess.run(['curl','--max-time','32','--max-filesize','9500000','-fsSL','https://arxiv.org/pdf/'+a],capture_output=True)
        if r.returncode or not r.stdout.startswith(b'%PDF'):
            print(a,'unavailable',r.stderr[:120],flush=True)
            continue
        file.write_bytes(r.stdout)
    txt=file.with_suffix('.txt')
    if not txt.exists():subprocess.run(['pdftotext','-layout',str(file),str(txt)],check=True)
    print(a,file.stat().st_size,' '.join(txt.read_text().split())[:180],flush=True)
