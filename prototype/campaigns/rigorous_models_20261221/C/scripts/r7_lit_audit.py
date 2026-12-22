"""Inventory successful and failed research lookups, with no network requests."""
import budget,json,re,shlex
from pathlib import Path
out=Path('results/r7')
run={}
unique={}
for script in ['r7_lit','r7_more','r7_focus','r7_chiral','r7_prior']:
    for line in Path('scripts',script+'.sh').read_text().splitlines():
        if not re.match(r'^(lookup_round7) [a-z0-9]+ (arxiv|abs) ',line):continue
        _,tag,kind,query,*args=shlex.split(line)
        assert tag not in run
        stem=out/('lit_'+tag)
        log=stem.with_suffix('.time').read_text()
        data=stem.with_suffix('.txt').read_text()
        ids=re.findall('^arXiv:(.+?) [|]',data,re.M)
        ids=[re.sub(r'v[0-9]+$','',s) for s in ids]
        count=re.search('^# ([0-9]+) records',log,re.M)
        if not count:assert 'QUERY FAILED' in log and not ids
        else:assert len(ids)==int(count[1])
        for code in ids:unique.setdefault(code,[]).append(tag)
        run[tag]=dict(kind=kind,query=query,options=args,ok=bool(count),ids=ids)
        print(tag,kind,len(ids) if count else 'FAILED')
for kind in ('abs','arxiv'):
    rows=[r for r in run.values() if r['kind']==kind]
    print(kind,len(rows),'successful',sum(r['ok'] for r in rows),'records',sum(len(r['ids']) for r in rows))
print('failed',[k for k,v in run.items() if not v['ok']])
print('total records',sum(map(len,unique.values())),'dedup by arxiv base ID',len(unique))
print('truncated possible',[k for k,v in run.items() if v['options'] and int(v['options'][-1])==len(v['ids'])])
(out/'r7_lit_index.json').write_text(json.dumps({'queries':run,'lookup':unique},indent=1)+'\n')
