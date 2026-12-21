"""Obtain selected small arXiv papers, with plain text for the priority audit."""
import budget, pathlib,sys,time,subprocess,urllib.request
for ax in sys.argv[1:]:
    p=pathlib.Path('litcache/r4')/(ax+'.pdf')
    if not p.exists():
        time.sleep(2)
        try:
            with urllib.request.urlopen("https://arxiv.org/pdf/"+ax,timeout=25) as r:
                data=r.read(12_000_000)
            assert data.startswith(b'%PDF') and len(data)<12_000_000
            p.write_bytes(data)
        except Exception as e:
            print(ax,repr(e),flush=True);continue
    subprocess.run(['pdftotext','-layout',str(p),str(p.with_suffix('.txt'))],check=True)
    print(ax,p.stat().st_size,p.with_suffix('.txt').read_text()[:160].strip(),flush=True)
