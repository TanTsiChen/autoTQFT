"""Fixed-catalogue research run using the current public category verifier.

Numeric recognition proposes exact data. It does not authenticate an exact
source value. Source bytes, every occurrence, and every incomplete input remain.
"""
from pathlib import Path
import argparse
import collections
import concurrent.futures
import hashlib
import json
import os
import time
import zipfile
from multiprocessing.util import Finalize

ROOT = Path(os.environ['ANYONWIKI_DIR'])
OUT = Path(os.environ['ANYONWIKI_RECHECK_RUN'])

def emit(**data):
    print(json.dumps({'time':time.time(), **data}), flush=True)

def dump(path, value):
    with path.open('x') as stream:
        json.dump(value, stream, separators=(',', ':'))
        stream.write('\n')

def recognize_one(item):
    import db_numeric_categories as DNC
    i,row=item
    started=time.monotonic()
    try:
        value=DNC.recognize_minpoly_hp(row['re'], row['im'])
        return {'index':i,'candidate':value,'seconds':time.monotonic()-started}
    except Exception as error:
        return {'index':i,'candidate':None,'seconds':time.monotonic()-started,
                'error':type(error).__name__+': '+str(error)}

def recognize(workers):
    pairs=json.loads((OUT/'numeric-pairs.json').read_text())
    completed={}
    path=OUT/'recognition.jsonl'
    if path.exists():
        for line in path.read_text().splitlines():
            row=json.loads(line)
            if row['index'] in completed:raise ValueError('duplicate retained numeric input')
            completed[row['index']]=row
    pending=[(i,row) for i,row in enumerate(pairs) if i not in completed]
    emit(phase='recognition',completed=len(completed),total=len(pairs),workers=workers)
    last=time.monotonic()
    with path.open('a',buffering=1) as log:
        with concurrent.futures.ProcessPoolExecutor(max_workers=workers) as pool:
            futures={pool.submit(recognize_one,item):item[0] for item in pending}
            for future in concurrent.futures.as_completed(futures):
                row=future.result();completed[row['index']]=row
                log.write(json.dumps(row,separators=(',',':'))+'\n')
                if time.monotonic()-last>=5 or len(completed)==len(pairs):
                    emit(phase='recognition',completed=len(completed),total=len(pairs),
                         unrecognized=sum(r['candidate'] is None for r in completed.values()))
                    last=time.monotonic()
    ordered=[dict(pairs[i],candidate=completed[i]['candidate']) for i in range(len(pairs))]
    dump(OUT/'recognized-pairs.json',{'pairs':ordered,'specs':[]})

def prepare():
    from autotqft.evidence import category_contract as CONTRACT
    from autotqft.evidence import exact_json as JSON
    inventory=json.loads((OUT/'inventory.json').read_text())
    pairs=json.loads((OUT/'numeric-pairs.json').read_text())
    values=json.loads((OUT/'indexed-pairs.json').read_text())['values']
    indexes={(r['re'],r['im']):i for i,r in enumerate(pairs)}
    groups={};positions=[]
    for source in inventory['records']:
        with zipfile.ZipFile(ROOT/source['archive']) as archive:
            raw=(ROOT/source['archive']).read_bytes()
            if hashlib.sha256(raw).hexdigest()!=source['archive_sha256']:
                raise ValueError('source bytes changed: '+source['id'])
            nrows=[line.split() for line in archive.read(source['files']['N']['archive_member']).decode().splitlines() if line.strip()]
            counts=collections.Counter(tuple(row[:3]) for row in nrows)
            spec={'schema':'spec@v3','indexing':'scalar@v1','labels':[str(i) for i in range(1,source['rank']+1)],
                  'unit':'1','N':[[*key,n] for key,n in sorted(counts.items())], 'F':{},'R':{}}
            missing={'F':[],'R':[]}
            for kind in ('F','R'):
                file=source['files'][kind]
                if file is None:continue
                for line in archive.read(file['archive_member']).decode().splitlines():
                    row=line.split()
                    if not row:continue
                    if len(row)!=(8 if kind=='F' else 5):raise ValueError('malformed original '+source['id'])
                    key='|'.join(row[:-2]);i=indexes[tuple(row[-2:])]
                    if key in spec[kind]:raise ValueError('duplicate original coordinate '+source['id'])
                    if values[i] is None:missing[kind].append({'key':key,'numeric_pair':i})
                    else:spec[kind][key]=values[i]
            braided=source['files']['R'] is not None
            nf=dict(spec,R={})
            position={'id':source['id'],'rank':source['rank'],'braided_supplied':braided,
                      'archive_sha256':source['archive_sha256'],'missing':missing}
            try:
                if missing['F']:raise CONTRACT.IncompletePresentation('unrecognized F values',{})
                CONTRACT.validate_complete_spec_v3(nf,braided=False)
            except Exception as error:
                position.update(outcome='INPUT_INCOMPLETE' if missing['F'] else 'INPUT_INVALID',
                                stage='NF_intake',detail=str(error))
                positions.append(position);continue
            nfraw=JSON.source_bytes(nf);nfid=hashlib.sha256(nfraw).hexdigest()
            if nfid not in groups:
                path=OUT/'inputs'/('nf-'+nfid+'.json');path.write_bytes(nfraw)
                groups[nfid]={'nf_id':nfid,'nf_input':str(path),'members':[]}
            position['nf_id']=nfid
            if braided and not missing['R']:
                try:
                    CONTRACT.validate_complete_spec_v3(spec,braided=True)
                    nfrraw=JSON.source_bytes(spec);nfrid=hashlib.sha256(nfrraw).hexdigest()
                    path=OUT/'inputs'/('nfr-'+nfrid+'.json')
                    if not path.exists():path.write_bytes(nfrraw)
                    position.update(nfr_id=nfrid,nfr_input=str(path))
                except Exception as error:
                    position.update(outcome='INPUT_INVALID',stage='NFR_intake',detail=str(error))
            elif braided:
                position.update(outcome='INPUT_INCOMPLETE',stage='R_intake',detail='unrecognized R values')
            groups[nfid]['members'].append(position)
            positions.append(position)
    ordered=sorted(groups.values(),key=lambda g:(Path(g['nf_input']).stat().st_size,g['nf_id']))
    dump(OUT/'prepared.json',{'source_commit':inventory['summary']['source_commit'],'groups':ordered,'positions':positions})
    emit(phase='prepared',categories=len(positions),NF_groups=len(groups),
         initially_incomplete=sum('outcome' in r for r in positions),
         unrecognized_F=sum(bool(r['missing']['F']) for r in positions),
         unrecognized_R=sum(bool(r['missing']['R']) for r in positions))

SESSION=None
def prior_record(relative,expected_input,scope):
    from autotqft.evidence import category_record as RECORD
    manifest=json.loads((OUT/'source-manifest.json').read_text())
    for root in json.loads(os.environ.get('ANYONWIKI_PRIOR_RESULT_ROOTS','[]')):
        path=Path(root)/relative
        if not path.exists():continue
        record=RECORD.reopen(path)
        assert record.scope==scope
        assert hashlib.sha256(record.input_bytes).hexdigest()==expected_input
        assert all(hashlib.sha256(raw).hexdigest()==manifest['files'][name] for name,raw in record.sources.items())
        if record.outcome in ('PROVED','DISPROVED'):
            emit(phase='retained_complete_proof',scope=scope,input_sha256=expected_input,outcome=record.outcome)
            return record
    return None

def close_session():
    global SESSION
    if SESSION is not None:
        SESSION.close();SESSION=None

def verify_group(group):
    global SESSION
    from autotqft.backends.category_execution import CategoryVerificationSession
    from autotqft.evidence import category_record as RECORD
    if SESSION is None:
        SESSION=CategoryVerificationSession()
        Finalize(None,close_session,exitpriority=10)
    started=time.monotonic();gid=group['nf_id'];results=[]
    directory=OUT/'results'/gid
    if (directory/'result.json').exists():
        retained=json.loads((directory/'result.json').read_text())
        if retained['nf_id']!=gid:raise ValueError('retained result differs')
        return retained
    directory.mkdir(exist_ok=False)
    with (directory/'progress.jsonl').open('w',buffering=1) as progress:
        def observe(line):
            progress.write(line.decode())
        try:
            parent=prior_record(gid+'/'+RECORD.FILE,gid,'NF')
            if parent is None:
                parent=SESSION.verify_many([Path(group['nf_input']).read_bytes()],braided=False,progress=observe)[0]
            RECORD.retain(parent,directory/RECORD.FILE)
            Rchecked={}
            for member in group['members']:
                result=dict(member,NF_outcome=parent.outcome,NF_record=gid+'/CATEGORY.json')
                if parent.outcome!='PROVED':
                    result.update(outcome=parent.outcome,stage='fusion',checks=parent.checks)
                elif not member['braided_supplied']:
                    result.update(outcome='PROVED',stage='fusion',checks=parent.checks)
                elif 'nfr_id' not in member:
                    pass
                else:
                    rid=member['nfr_id']
                    if rid not in Rchecked:
                        record=prior_record(gid+'/'+rid+'/'+RECORD.FILE,rid,'NFR')
                        if record is None:
                            record=SESSION.verify_many([Path(member['nfr_input']).read_bytes()],braided=True,
                                fusion_parent=parent,progress=observe)[0]
                        rpath=directory/rid;rpath.mkdir()
                        RECORD.retain(record,rpath/RECORD.FILE)
                        Rchecked[rid]=record
                    record=Rchecked[rid]
                    result.update(outcome=record.outcome,stage='braiding',checks=record.checks,
                                  category_record=gid+'/'+rid+'/CATEGORY.json')
                results.append(result)
            result={'nf_id':gid,'seconds':time.monotonic()-started,'positions':results}
        except Exception as error:
            if SESSION is not None:SESSION.close(abort=True);SESSION=None
            result={'nf_id':gid,'seconds':time.monotonic()-started,'operational_error':repr(error),
                    'positions':[dict(m,outcome='UNRESOLVED',stage='execution',detail=repr(error)) for m in group['members']]}
    dump(directory/'result.json',result)
    return result

def verify(workers):
    prepared=json.loads((OUT/'prepared.json').read_text());groups=prepared['groups']
    completed=[];last=time.monotonic()
    emit(phase='verification',groups=len(groups),workers=workers)
    with concurrent.futures.ProcessPoolExecutor(max_workers=workers) as pool:
        futures={pool.submit(verify_group,g):g['nf_id'] for g in groups}
        for future in concurrent.futures.as_completed(futures):
            row=future.result();completed.append(row)
            if time.monotonic()-last>=5 or len(completed)==len(groups):
                emit(phase='verification',completed_groups=len(completed),total_groups=len(groups),
                     categories=sum(len(r['positions']) for r in completed),
                     outcomes=dict(collections.Counter(p['outcome'] for r in completed for p in r['positions'])))
                last=time.monotonic()
    byid={p['id']:p for row in completed for p in row['positions']}
    rows=[byid.get(p['id'],p) for p in prepared['positions']]
    summary={'categories':len(rows),'outcomes':dict(collections.Counter(r['outcome'] for r in rows)),
             'NF_proved':sum(r.get('NF_outcome')=='PROVED' for r in rows),
             'scope':'Current complete NF/NFR candidate validity; exact identity with finite decimal sources is not asserted.'}
    dump(OUT/'results.json',{'summary':summary,'positions':rows})
    emit(phase='complete',**summary)

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('phase',choices=['recognize','prepare','verify'])
    parser.add_argument('--workers',type=int,default=1);args=parser.parse_args()
    if args.phase=='recognize':recognize(args.workers)
    elif args.phase=='prepare':prepare()
    else:verify(args.workers)
