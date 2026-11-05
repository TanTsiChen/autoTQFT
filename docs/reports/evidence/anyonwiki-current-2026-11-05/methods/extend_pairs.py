"""Untrusted exact candidates from real/imaginary components of rejected decimals."""
from pathlib import Path
import concurrent.futures,json,os,time
import db_numeric_categories as DNC

def one(item):
    index,row=item;start=time.monotonic()
    re=DNC.recognize_minpoly_hp(row['re'],'0')
    im=DNC.recognize_minpoly_hp(row['im'],'0')
    return dict(index=index,real_candidate=re,imag_candidate=im,
                seconds=time.monotonic()-start,complete=re is not None and im is not None)

if __name__=='__main__':
    original=Path(os.environ['ANYONWIKI_BASE_RUN']);out=Path(os.environ['ANYONWIKI_RECHECK_RUN'])
    while not (original/'recognized-pairs.json').exists():time.sleep(5)
    pairs=json.loads((original/'recognized-pairs.json').read_text())['pairs']
    selected=[(i,row) for i,row in enumerate(pairs) if row['candidate'] is None]
    rows=[];last=time.monotonic()
    with (out/'components.jsonl').open('x',buffering=1) as log:
        with concurrent.futures.ProcessPoolExecutor(max_workers=3) as pool:
            futures=[pool.submit(one,item) for item in selected]
            for future in concurrent.futures.as_completed(futures):
                row=future.result();rows.append(row);log.write(json.dumps(row)+'\n')
                if time.monotonic()-last>5 or len(rows)==len(selected):
                    print(json.dumps({'completed':len(rows),'total':len(selected),'recognized':sum(r['complete'] for r in rows)}),flush=True)
                    last=time.monotonic()
    (out/'components.json').write_text(json.dumps(rows)+'\n')
