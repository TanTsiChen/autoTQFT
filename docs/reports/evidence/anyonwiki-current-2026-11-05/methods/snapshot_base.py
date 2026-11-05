"""Freeze completed original outcomes while preserving unfinished work as nonresults."""
from pathlib import Path
import collections,hashlib,json,os
from autotqft.evidence import category_record as RECORD

previous=Path(os.environ['ANYONWIKI_PREVIOUS_RUN'])
base=Path(os.environ['ANYONWIKI_BASE_RUN']);base.mkdir(exist_ok=False)
for name in ('inventory.json','source-manifest.json','prepared.json'):
    (base/name).write_bytes((previous/name).read_bytes())
(base/'results').symlink_to(previous/'results',target_is_directory=True)
prepared=json.loads((base/'prepared.json').read_text());completed={};inputs={}
for group in prepared['groups']:
    inputs[group['nf_id']]=group['nf_input']
    result=previous/'results'/group['nf_id']/'result.json'
    if result.exists():
        try:record=json.loads(result.read_text())
        except json.JSONDecodeError:continue
        completed.update({row['id']:row for row in record['positions']})
rows=[]
for original in prepared['positions']:
    row=dict(completed.get(original['id'],original))
    if 'outcome' not in row:
        row.update(outcome='UNRESOLVED',stage='unfinished_original_execution',
                   detail='No terminal outcome at source snapshot; selected for common-field verification.')
    if row.get('nf_id'):
        row['nf_input']=inputs[row['nf_id']]
        path=previous/'results'/row['nf_id']/RECORD.FILE
        if 'NF_record' not in row and path.exists():
            parent=RECORD.reopen(path)
            assert hashlib.sha256(parent.input_bytes).hexdigest()==row['nf_id']
            row.update(NF_outcome=parent.outcome,NF_record=row['nf_id']+'/'+RECORD.FILE)
    rows.append(row)
summary={'categories':len(rows),'outcomes':dict(collections.Counter(r['outcome'] for r in rows)),
         'completed_original_positions':len(completed),
         'scope':'Immutable observation of original outcomes, not a claim that unfinished verification failed.'}
(base/'results.json').write_text(json.dumps({'summary':summary,'positions':rows},separators=(',',':'))+'\n')
print(json.dumps(summary),flush=True)
