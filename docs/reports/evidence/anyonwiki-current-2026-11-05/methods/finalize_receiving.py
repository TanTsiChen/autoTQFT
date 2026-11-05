"""Receive original complete records and package a fixed source-occurrence audit.

This reopens evidence and checks bindings; it does not rerun the category solver.
"""
from pathlib import Path
import collections,hashlib,io,json,os,sys,tarfile,time
from autotqft.evidence import category_record as RECORD
from autotqft.evidence import exact_json as JSON

RUN=Path(os.environ['ANYONWIKI_FINAL_RUN'])
ORIGINAL=Path(os.environ['ANYONWIKI_PREVIOUS_RUN'])
RECON=Path(os.environ['ANYONWIKI_SCALAR_RECOVERY'])
SOURCE=Path(os.environ['ANYONWIKI_DIR'])
OUT=Path(os.environ['ANYONWIKI_RECEIVING_OUT'])
OUT.mkdir(exist_ok=False)

def digest(raw):return hashlib.sha256(raw).hexdigest()
def write(name,value):
    raw=json.dumps(value,indent=2,sort_keys=True).encode()+b"\n"
    (OUT/name).write_bytes(raw)
    return raw

inventory=json.loads((RECON/'inventory.json').read_text())
manifest=json.loads((RECON/'source-manifest.json').read_text())
exact_prepared=json.loads((RECON/'prepared.json').read_text())
exact_by_id={r['id']:r for r in exact_prepared['positions']}
source_by_id={r['id']:r for r in inventory['records']}
origins=[ORIGINAL,*[Path(p) for p in json.loads(os.environ.get('ANYONWIKI_RECEIVING_RUNS',json.dumps([str(RUN)])))]]
origin_views={}
for origin in origins:
    prepared=origin/'prepared.json'
    origin_views[origin]={r['id']:r for r in json.loads(prepared.read_text())['positions']} if prepared.exists() else {}
bindings={origin:json.loads((origin/'field-binding.json').read_text()) for origin in origins if (origin/'field-binding.json').exists()}
for binding in bindings.values():assert binding['all_equal'] and all(r['exact_equal'] for r in binding['inputs'])
loaded={}
indexing_checked=set()
def check_scalar_embedding(path,scalar_hash):
    if (path,scalar_hash) in indexing_checked:return
    spec=json.loads(RECORD.reopen(path).input_bytes)
    assert spec['indexing']=='multiplicity@v2' and all(r[3]==1 for r in spec['N'])
    for name,width in (('F',4),('R',2)):
        assert all(key.split('|')[-width:]==['1']*width for key in spec[name])
        reduced={key.rsplit('|',width)[0]:value for key,value in spec[name].items()}
        assert len(reduced)==len(spec[name]);spec[name]=reduced
    spec['indexing']='scalar@v1'
    assert digest(JSON.source_bytes(spec))==scalar_hash
    indexing_checked.add((path,scalar_hash))
def read_original(path,expected_input,scope):
    if path not in loaded:
        record=RECORD.reopen(path)
        assert record.scope==scope and digest(record.input_bytes)==expected_input
        assert all(digest(raw)==manifest['files'][name] for name,raw in record.sources.items())
        loaded[path]=(record.outcome,record.checks)
    return loaded[path]
rows=[];unfinished=[]
for source in exact_prepared['positions']:
    row=dict(source);chosen=None
    for origin in origins:
        alias=origin_views[origin].get(source['id'],source)
        if not alias.get('nf_id'):alias=source
        relative=alias['nf_id']+'/'+RECORD.FILE;path=origin/'results'/relative
        if not path.exists():continue
        if alias['nf_id']!=source['nf_id'] or alias.get('nfr_id',source.get('nfr_id'))!=source.get('nfr_id'):
            if origin not in bindings:continue  # An unfinished rewrite is not evidence.
            assert alias['source_exact_nf_id']==source['nf_id']
            pairs={(r['original_sha256'],r['rewritten_sha256']) for r in bindings[origin]['inputs']}
            assert (source['nf_id'],alias.get('matrix_source_nf_id',alias['nf_id'])) in pairs
            if source.get('nfr_id'):
                assert alias['source_exact_nfr_id']==source['nfr_id']
                assert (source['nfr_id'],alias.get('matrix_source_nfr_id',alias['nfr_id'])) in pairs
        nfout,nfchecks=read_original(path,alias['nf_id'],'NF')
        if nfout not in ('PROVED','DISPROVED'):continue
        if alias.get('matrix_source_nf_id'):check_scalar_embedding(path,alias['matrix_source_nf_id'])
        candidate=dict(source,nf_id=alias['nf_id'],_origin=str(origin),NF_outcome=nfout,NF_record=relative)
        if alias.get('matrix_source_nf_id'):
            candidate['indexing_conversion']={k:alias[k] for k in ('matrix_source_nf_id','matrix_source_nfr_id') if k in alias}
        if alias.get('exact_rewrite'):
            candidate['exact_rewrite']=dict(alias['exact_rewrite'],
                pointwise_binding='rewrites/'+digest((origin/'field-binding.json').read_bytes())+'.json')
        if nfout=='DISPROVED' or not source['braided_supplied']:
            candidate.update(outcome=nfout,stage='fusion',checks=nfchecks)
        else:
            rid=alias.get('nfr_id',source['nfr_id']);relative=alias['nf_id']+'/'+rid+'/'+RECORD.FILE
            path=origin/'results'/relative
            if not path.exists():continue
            outcome,checks=read_original(path,rid,'NFR')
            if outcome not in ('PROVED','DISPROVED'):continue
            if alias.get('matrix_source_nfr_id'):check_scalar_embedding(path,alias['matrix_source_nfr_id'])
            candidate.update(outcome=outcome,stage='braiding',checks=checks,category_record=relative,nfr_id=rid)
        if chosen:assert chosen['outcome']==candidate['outcome']
        chosen=candidate
    if chosen is None:
        unfinished.append(source['id'])
        continue
    rows.append(chosen)
if sys.argv[1:]==['--preflight']:
    preflight={'source_presentations':989,'received_complete':len(rows),'pending':unfinished,
        'outcomes':dict(collections.Counter(r['outcome'] for r in rows)),
        'original_records_reopened':len(loaded),'indexing_bindings_checked':len(indexing_checked),
        'scope':'Receiving preflight on available complete records; this is not a final coverage certificate.'}
    write('preflight.json',preflight)
    print(json.dumps({k:v for k,v in preflight.items() if k!='pending'},sort_keys=True),flush=True)
    raise SystemExit(0)
assert not sys.argv[1:],'unexpected receiving arguments'
assert not unfinished,('unfinished verification',unfinished)
result={'positions':rows}
assert len(rows)==len(inventory['records'])==989
assert {r['id'] for r in rows}==set(source_by_id)
positions=[];record_refs={};files={};record_cache={};runtimes={}
for ordinal,row in enumerate(result['positions'],1):
    source=source_by_id[row['id']]
    assert source['archive_sha256']==row['archive_sha256']
    archive=SOURCE/source['archive'];assert digest(archive.read_bytes())==source['archive_sha256']
    files['source/'+source['archive']]=archive
    origin=Path(row['_origin']) if row.get('_origin') else ORIGINAL if row.get('prior_run') else RUN
    refs={}
    for field,expected_scope,input_key in [('NF_record','NF','nf_id'),('category_record','NFR','nfr_id')]:
        if not row.get(field):continue
        path=origin/'results'/row[field]
        if path not in record_cache:
            record=RECORD.reopen(path)
            assert record.scope==expected_scope
            assert digest(record.input_bytes)==row[input_key]
            for name,raw in record.sources.items():
                assert digest(raw)==manifest['files'][name],name
            address=digest(record.raw)
            files['records/'+address+'.json']=path
            reference={'sha256':address,'bytes':len(record.raw),'input_sha256':digest(record.input_bytes),
                       'scope':record.scope,'outcome':record.outcome}
            record_refs[address]=reference;record_cache[path]=reference
            runtime=record.body['runtime'];runtimes[digest(json.dumps(runtime,sort_keys=True).encode())]=runtime
        ref=record_cache[path]
        assert ref['input_sha256']==row[input_key] and ref['scope']==expected_scope
        refs[field]=ref
    if row['outcome'] in ('PROVED','DISPROVED'):
        terminal=refs.get('category_record',refs.get('NF_record'))
        assert terminal and terminal['outcome']==row['outcome']
        if row['outcome']=='PROVED' and row['braided_supplied']:assert terminal['scope']=='NFR'
    entry={k:row[k] for k in ('id','rank','braided_supplied','archive_sha256','outcome','stage','NF_outcome','checks','exact_rewrite','indexing_conversion') if k in row}
    exact_source=exact_by_id[row['id']]
    entry['source_exact_inputs']={k:exact_source[k] for k in ('nf_id','nfr_id') if k in exact_source}
    entry['ring']=source['ring'];entry['archive']=source['archive'];entry['records']=refs
    positions.append(entry)
    if ordinal%100==0:print(json.dumps({'received':ordinal,'of':989,'unique_records':len(record_refs)}),flush=True)
assert all(r['outcome'] in ('PROVED','DISPROVED') for r in positions), 'nonterminal science remains'
summary={'categories':989,'outcomes':dict(collections.Counter(r['outcome'] for r in positions)),
 'by_rank':{str(rank):dict(collections.Counter(r['outcome'] for r in positions if r['rank']==rank)) for rank in range(1,8)},
 'by_supplied_scope':{scope:dict(collections.Counter(r['outcome'] for r in positions if r['braided_supplied']==braided)) for scope,braided in [('NF',False),('NFR',True)]},
 'NF_proved':sum(r.get('NF_outcome')=='PROVED' for r in positions),
 'distinct_exact_NF_inputs':len(exact_prepared['groups']),
 'distinct_exact_NFR_inputs':len({r['nfr_id'] for r in exact_prepared['positions'] if r.get('nfr_id')}),
 'distinct_original_records':len(record_refs),'source_commit':inventory['summary']['source_commit'],
 'scientific_source_commit':manifest['base_commit'],
 'claim':'Complete NF/NFR candidate validation at every pinned linked source occurrence. No category identity, pivotal, unitary, modular or novelty inference.'}
write('summary.json',summary);write('positions.json',positions);write('records.json',list(record_refs.values()));write('runtime.json',list(runtimes.values()))
write('source-inventory.json',inventory);write('verifier-sources.json',manifest)
for name in ('proximity.json','official-indexing.json','official-proposals.json','candidate-indexed-pairs.json','numeric-pairs.json'):
    (OUT/name).write_bytes((RECON/name).read_bytes())
write('results.json',{'summary':summary,'positions':positions})
# Check the source-decimal equations through the separately staged evaluator.
import subprocess,sys
subprocess.run([sys.executable,str(Path(__file__).with_name('decimal_residuals.py'))],
 env=dict(os.environ,ANYONWIKI_BASE_RUN=str(RECON),ANYONWIKI_RECHECK_RUN=str(OUT)),check=True)
witnesses=json.loads((OUT/'decimal-witnesses.json').read_text())['counterexamples']
assert {r['id'] for r in witnesses}=={r['id'] for r in positions if r['outcome']=='DISPROVED'}
assert all(r['excludes_zero'] for r in witnesses)
# Preserve the qualification executions separately from the catalogue denominator.
qualification=Path(os.environ['ANYONWIKI_SCALAR_QUALIFICATION'])/'qualification'
scalar_controls=json.loads((qualification/'results.json').read_text())
assert len(scalar_controls)==6
control_rows=[]
for row in scalar_controls:
    path=qualification/row['id']/RECORD.FILE
    record=RECORD.reopen(path)
    assert record.outcome==row['expected']==row['outcome']
    assert all(digest(raw)==manifest['files'][name] for name,raw in record.sources.items())
    address=digest(record.raw);member='controls/scalar/'+address+'.json';files[member]=path
    control_rows.append(dict(name=row['id'],representation='scalar',outcome=record.outcome,
        expected=row['expected'],record_sha256=address,record=member))
field_controls=Path(os.environ['ANYONWIKI_FIELD_CONTROLS'])
field_summary=json.loads((field_controls/'controls.json').read_text())
assert len(field_summary['controls'])==2
field_positive=Path(os.environ['ANYONWIKI_COMPILED_RUN'])
positive_rows={r['id']:r for r in json.loads((field_positive/'prepared.json').read_text())['positions']}
for name in ('FR_1_1_0_1__cat_1_1_1','FR_2_1_0_2__cat_1_1_1',
             'FR_3_1_0_1__cat_1_1_1','FR_5_1_0_4__cat_2_0_1'):
    row=positive_rows[name]
    directory=field_positive/'results'/row['nf_id']
    parent=RECORD.reopen(directory/RECORD.FILE)
    assert parent.outcome=='PROVED' and digest(parent.input_bytes)==row['nf_id']
    if name=='FR_2_1_0_2__cat_1_1_1':
        assert digest(parent.raw)==field_summary['source_positive_record_sha256']
        files['controls/coefficient-field/'+digest(parent.raw)+'.json']=directory/RECORD.FILE
    path=(directory/row['nfr_id'] if row['braided_supplied'] else directory)/RECORD.FILE
    record=RECORD.reopen(path)
    assert record.outcome=='PROVED' and digest(record.input_bytes)==row['nfr_id' if row['braided_supplied'] else 'nf_id']
    assert all(digest(raw)==manifest['files'][name] for name,raw in record.sources.items())
    address=digest(record.raw);member='controls/coefficient-field/'+address+'.json';files[member]=path
    control_rows.append(dict(name=name,representation='coefficient-field',outcome='PROVED',
        expected='PROVED',record_sha256=address,record=member))
for row in field_summary['controls']:
    path=field_controls/'results'/(row['name']+'-CATEGORY.json')
    record=RECORD.reopen(path)
    assert record.outcome==row['expected']==row['outcome']
    assert digest(record.raw)==row['record_sha256'] and digest(record.input_bytes)==row['input_sha256']
    assert all(digest(raw)==manifest['files'][name] for name,raw in record.sources.items())
    member='controls/coefficient-field/'+row['record_sha256']+'.json';files[member]=path
    control_rows.append(dict(row,representation='coefficient-field',record=member))
write('qualification.json',{'controls':control_rows,
    'field_positive_parent_sha256':field_summary['source_positive_record_sha256'],
    'scope':'Caller controls; these additional executions do not add catalogue presentations.'})
files['verification-methods/field-controls/field_controls.py']=field_controls/'sources/field_controls.py'
parallel_control_runs=[(Path(os.environ['ANYONWIKI_PARALLEL_CONTROLS']),4)]
parallel_control_runs.extend((Path(path),8) for path in json.loads(os.environ.get('ANYONWIKI_ADDITIONAL_PARALLEL_CONTROLS','[]')))
for parallel_controls,threads in parallel_control_runs:
    parallel_rows=json.loads((parallel_controls/'controls.json').read_text())
    assert len(parallel_rows)==2
    for row in parallel_rows:
        path=parallel_controls/'results'/(row['name']+'-CATEGORY.json');record=RECORD.reopen(path)
        assert record.outcome==row['outcome']==row['expected']
        assert digest(record.raw)==row['record_sha256'] and digest(record.input_bytes)==row['input_sha256']
        assert all(digest(raw)==manifest['files'][name] for name,raw in record.sources.items())
        files['controls/parallel/'+row['record_sha256']+'.json']=path
        if row['name']=='negative-NFR':assert record.body['runtime']['equation_thread_capacity']==threads
    files['controls/parallel/'+str(threads)+'-thread-summary.json']=parallel_controls/'controls.json'
    files['verification-methods/parallel-controls/'+str(threads)+'-threads.py']=parallel_controls/'sources/parallel_controls.py'
for group in exact_prepared['groups']:
    path=Path(group['nf_input']);assert digest(path.read_bytes())==group['nf_id']
    files['candidate-inputs/'+group['nf_id']+'.json']=path
    for row in group['members']:
        if row.get('nfr_input'):
            path=Path(row['nfr_input']);assert digest(path.read_bytes())==row['nfr_id']
            files['candidate-inputs/'+row['nfr_id']+'.json']=path
for ordinal,origin in enumerate(origins):
    for path in sorted((origin/'sources').glob('*')):
        if path.is_file() and '.local.' not in path.name:files['verification-methods/'+str(ordinal)+'/'+path.name]=path
    if origin in bindings:files['rewrites/'+digest((origin/'field-binding.json').read_bytes())+'.json']=origin/'field-binding.json'
    if (origin/'qualification/results.json').exists():
        control_results=json.loads((origin/'qualification/results.json').read_text())
        for row in control_results:
            path=origin/'qualification'/row['id']/RECORD.FILE;record=RECORD.reopen(path)
            assert record.outcome==row['outcome']==row['expected']
            assert all(digest(raw)==manifest['files'][name] for name,raw in record.sources.items())
            files['controls/additional/'+digest(record.raw)+'.json']=path
        files['controls/additional/'+digest((origin/'qualification/results.json').read_bytes())+'-summary.json']=origin/'qualification/results.json'
    if (origin/'matrix-binding.json').exists():
        files['rewrites/'+digest((origin/'matrix-binding.json').read_bytes())+'.json']=origin/'matrix-binding.json'
        controls=json.loads((origin/'controls.json').read_text())
        for row in controls:
            path=origin/'results'/(row['name']+'-CATEGORY.json');record=RECORD.reopen(path)
            assert record.outcome==row['outcome']==row['expected']
            assert digest(record.raw)==row['record_sha256'] and digest(record.input_bytes)==row['input_sha256']
            assert all(digest(raw)==manifest['files'][name] for name,raw in record.sources.items())
            files['controls/matrix-field/'+row['record_sha256']+'.json']=path
        files['controls/matrix-field/'+digest((origin/'controls.json').read_bytes())+'-summary.json']=origin/'controls.json'
if os.environ.get('ANYONWIKI_COMPLETED_REWRITES'):
    path=Path(os.environ['ANYONWIKI_COMPLETED_REWRITES'])/'sources/field_groups.jl'
    files['rewrite-methods/field_groups.jl']=path
catalogue=RECON.parent/'official-source/old-catalogue.md'
assert digest(catalogue.read_bytes())==inventory['summary']['catalogue_sha256']
files['source/catalogue.md']=catalogue
alphabet=Path(os.environ['ANYONWIKI_OFFICIAL_ALPHABET'])
files['source/official-scalar-alphabet.json.gz']=alphabet
for name in ('inventory.py','extend_pairs.py','index_roots.jl','index_components.jl',
             'official_candidates.py','index_official.jl','proximity.jl'):
    path=RECON/'sources'/name
    if path.exists():files['reconstruction-methods/'+name]=path
for path in sorted((Path(os.environ['ANYONWIKI_SCALAR_QUALIFICATION'])/'sources').glob('*')):
    if path.is_file() and '.local.' not in path.name:files['qualification-methods/'+path.name]=path
for path in sorted(OUT.glob('*.json')):files['audit/'+path.name]=path
for path in sorted(Path(__file__).parent.glob('*')):
    if path.is_file() and '.local.' not in path.name:files['receiving-methods/'+path.name]=path
file_rows=[]
archive=OUT/'original-evidence.tar.xz'
with tarfile.open(archive,'w:xz',preset=6) as tar:
    for ordinal,(name,path) in enumerate(sorted(files.items()),1):
        raw=path.read_bytes();file_rows.append({'path':name,'sha256':digest(raw),'bytes':len(raw)})
        info=tarfile.TarInfo(name);info.size=len(raw);info.mode=0o644;tar.addfile(info,io.BytesIO(raw))
        if ordinal%100==0:print(json.dumps({'archived':ordinal,'of':len(files)}),flush=True)
    raw=json.dumps(file_rows,indent=2,sort_keys=True).encode()+b"\n"
    info=tarfile.TarInfo('FILES.json');info.size=len(raw);tar.addfile(info,io.BytesIO(raw))
write('bundle.json',{'file':'original-evidence.tar.xz','sha256':digest(archive.read_bytes()),'bytes':archive.stat().st_size,
 'members':len(files)+1,'uncompressed_file_bytes':sum(r['bytes'] for r in file_rows),
 'scope':'Original complete CATEGORY records, source archive bytes, and audit correspondence. Source records are never rewritten.'})
print(json.dumps(summary),flush=True)
print((OUT/'bundle.json').read_text(),flush=True)
