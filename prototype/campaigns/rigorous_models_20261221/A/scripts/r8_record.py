"""Record the coefficient files and proof outputs once, before offline replay."""
from pathlib import Path
import hashlib,measure
measure.begin()
base=Path('results')
targets=['cell.json','pairs.json','gap.json','sharp.json','upper.json','titles.tsv','shortlist.tsv']
records=[]
for t in targets:
    p=base/('r8_'+t)
    records.append(hashlib.sha256(p.read_bytes()).hexdigest()+'  '+str(p)+'\n')
dest=base/'r8_data.sha256'
if dest.exists():assert dest.read_text()==''.join(records)
else:dest.write_text(''.join(records))
print('recorded',len(records),'reference outputs')
