"""Positive and deliberately corrupted complete inputs for this research caller."""
from pathlib import Path
import argparse, copy, json, os, time
from autotqft.backends.category_execution import CategoryVerificationSession
from autotqft.evidence import category_record as RECORD
from autotqft.evidence.exact_json import source_bytes

parser=argparse.ArgumentParser()
parser.add_argument('--adverse-only',action='store_true')
args=parser.parse_args()
root=Path(os.environ['ANYONWIKI_RECHECK_RUN'])
original=json.loads((root/'scratch/pilot-exact.json').read_text())['specs']
rows=[] if args.adverse_only else [dict(row,expected='PROVED') for row in original]
bad=copy.deepcopy(original[1]);bad['id']+='__nonunit-zero-associator'
bad['spec']['F']={key:({'rat':[0,1]} if '1' not in key.split('|')[:3] else value)
                  for key,value in bad['spec']['F'].items()}
rows.append(dict(bad,expected='DISPROVED'))
bad=copy.deepcopy(original[1]);bad['id']+='__unit-zero-associator'
bad['spec']['F']={key:{'rat':[0,1]} for key in bad['spec']['F']}
rows.append(dict(bad,expected='INPUT_INVALID'))
destination=root/('qualification-adverse' if args.adverse_only else 'qualification')
destination.mkdir(exist_ok=False);results=[]
with CategoryVerificationSession() as session:
    for row in rows:
        start=time.monotonic();spec=row['spec']
        record=session.verify_many([source_bytes(spec)],braided=bool(spec['R']))[0]
        directory=destination/row['id'];directory.mkdir()
        RECORD.retain(record,directory/RECORD.FILE)
        result=dict(id=row['id'],outcome=record.outcome,expected=row['expected'],
                    seconds=time.monotonic()-start,checks=record.checks)
        results.append(result);print(json.dumps(result),flush=True)
(destination/'results.json').write_text(json.dumps(results,indent=2)+'\n')
if any(r['outcome']!=r['expected'] for r in results):
    raise RuntimeError('caller qualification outcome differed from the declared expectation')
