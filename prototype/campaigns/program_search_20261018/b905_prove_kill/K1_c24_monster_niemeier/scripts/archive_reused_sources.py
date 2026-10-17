"""Copy the primary-source archive identified by the supplied A11 report."""
import hashlib,json,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
OLD=Path('<home>/autoTQFT-data/work/program-search-20261018/A11/results/literature')
records=[]
for name in ('meier_shpectorov.pdf','meier_shpectorov.txt','meier_ii.pdf','meier_ii.txt',
             'hohn_thesis.pdf','hohn_thesis.txt','gls_table561.png','gls_number3.txt'):
    src=OLD/name;dest=ROOT/'results/sources'/name
    if not dest.exists():shutil.copyfile(src,dest)
    assert src.read_bytes()==dest.read_bytes()
    records.append(dict(source=str(src),file=str(dest.relative_to(ROOT)),
                        sha256=hashlib.sha256(dest.read_bytes()).hexdigest()))
(ROOT/'results/sources/reused_manifest.json').write_text(json.dumps(records,indent=2)+'\n')
print('Reused',len(records),'primary-source files from the archived input investigation.')
