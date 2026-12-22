"""Primary references. Cache only small PDFs."""
import measure,sys,subprocess,time
from pathlib import Path
measure.begin()
for a in ['2412.19623','1804.07055','0907.1297','1712.09617','1508.04644','0910.2058','2607.23847','2301.10699']:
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
