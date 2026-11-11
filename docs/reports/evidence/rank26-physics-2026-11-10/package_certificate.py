"""Package a completed original-data replay without replacing its proof checks."""
import argparse
import hashlib
import json
from pathlib import Path
import zipfile


README = """# Bosonic and fermionic encoded braid-computation certificate

This package contains complete compact category input, the exact receiving
implementation, physical requests, and an original completed replay. The
source/input manifests identify bytes; they do not establish mathematics.
Reproduction rechecks the original parent category and every required centre
object and tensor decomposition. It never supplies result.json as evidence.

The exact result proves the declared approximate encoded gate-universality
statement for the rank-26 bosonic category and its rank-16 fermion centralizer,
with vacuum-total even-parity encoding. It also checks 225 physical fusion
readout probabilities, including the two-exchange protocol. Preparation by
selected even splitting maps and final fusion-charge readout are operational
assumptions. No efficient compiler, practical resource bound, parity-changing
control, laboratory implementation, novelty or priority claim is included.

Read `source/docs/reports/rank26-physical-capability-certificate-2026-11-10.md`
for the finite checks, mathematical implications and physical assumptions.
General categorical/control theorems are mathematical dependencies, not fully
formalized proof-assistant code. The receiving code contains no LLM or semantic
proof checker.

## Reproduce

Use Python 3.12 and Julia with the supplied Project/Manifest (the producing
runtime is recorded in result.json). `uv` may provision Python dependencies.
Both JULIA_BIN and JULIA_VERIFY_PROJECT must be set, even when `julia` is on
PATH. From this folder, select the executable and use it for both package
installation and verification:

```sh
export JULIA_BIN="$(command -v julia)"
: "${JULIA_BIN:?Set JULIA_BIN to the absolute path of your Julia executable}"
export JULIA_VERIFY_PROJECT="$PWD/source/prototype/jl"
"$JULIA_BIN" --project="$JULIA_VERIFY_PROJECT" -e 'using Pkg; Pkg.instantiate()'
export PYTHONPATH="$PWD/source/prototype"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 JULIA_NUM_THREADS=1
uv run --python 3.12 --with-requirements source/requirements.txt python -B \
  -m autotqft.verification.centre_braid input --physics physics.json \
  --prime 241 --root 2 --workers 4 --output fresh-result.json
```

Four worker processes are used only during the complete ordered-pair checks;
use `--workers 1` for a serial replay. Allow an hour-scale run on a workstation.
Progress reports exact completed/total blocks. The producing run had a 6 GB
aggregate memory estimate for its parent and four worker processes.

The independent request qualification can be repeated with:

```sh
uv run --python 3.12 --with-requirements source/requirements.txt python -B \
  source/docs/reports/evidence/rank26-physics-2026-11-10/qualify.py \
  input physics.json --output fresh-qualification.json
```

That operation tests the finite physical predicates and corrupt inputs. Its
scope alone does not replace complete-category admission in the joined replay.
The frozen implementation is the exact source used by the original run;
subsequent documentation and the additional quadratic-residual unit test are
included separately under `review/`.

The finite local parity supplement is independently replayable:

```sh
uv run --python 3.12 --with-requirements source/requirements.txt python -B \
  review/check_local_parity.py input/encoded.json physics.json \
  --output fresh-local-parity.json
```

It derives the 3|0 local code and 1|0 preparation/readout channel dimensions
from the same original N, and rejects extra odd channels. Its category and
fermion premises are supplied by the joined replay.
"""


def sha(data):return hashlib.sha256(data).hexdigest()


def revise_instructions(original, archive, receipt):
    """Publish corrected setup text without rewriting the original replay."""
    with zipfile.ZipFile(original) as source:
        names=source.namelist()
        if len(names)!=len(set(names)):
            raise ValueError('duplicate original archive members')
        members={name:source.read(name) for name in names}
        infos={info.filename:info for info in source.infolist()}
    manifest=json.loads(members['manifest.json'])
    if manifest!={name:sha(raw) for name,raw in members.items() if name!='manifest.json'}:
        raise ValueError('original archive manifest does not match its members')
    original_manifest=sha(members['manifest.json'])
    original_readme=sha(members['README.md'])
    members['README.md']=README.encode()
    members['manifest.json']=(json.dumps({name:sha(raw) for name,raw in members.items()
        if name!='manifest.json'},sort_keys=True,indent=2)+'\n').encode()
    with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as destination:
        for name in names:
            destination.writestr(infos[name],members[name])
    digest=sha(archive.read_bytes())
    archive.with_suffix(archive.suffix+'.sha256').write_text(digest+'  '+archive.name+'\n')
    revision={'scope':'reproduction instructions only; no new scientific replay or verdict',
        'original_archive':original.name,'original_archive_sha256':sha(original.read_bytes()),
        'original_manifest_sha256':original_manifest,'original_readme_sha256':original_readme,
        'archive':archive.name,'archive_sha256':digest,'archive_bytes':archive.stat().st_size,
        'changed_members':['README.md','manifest.json'],'unchanged_member_count':len(members)-2,
        'readme_sha256':sha(members['README.md']),'manifest_sha256':sha(members['manifest.json']),
        'result_sha256':sha(members['result.json']),
        'source_manifest_sha256':sha(members['source-manifest.json']),
        'input_manifest_sha256':sha(members['input-manifest.json'])}
    with receipt.open('x') as handle:json.dump(revision,handle,indent=2);handle.write('\n')
    print(json.dumps(revision))


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('run',type=Path,nargs='?');p.add_argument('repository',type=Path,nargs='?')
    p.add_argument('--revise-instructions',type=Path,metavar='ORIGINAL_ARCHIVE',
                   help='copy a manifest-checked archive with only README and manifest changes')
    p.add_argument('--archive',type=Path,required=True);p.add_argument('--receipt',type=Path,required=True)
    args=p.parse_args();run=args.run;repo=args.repository
    if args.revise_instructions:
        if run is not None or repo is not None:p.error('instruction revision takes no run or repository')
        revise_instructions(args.revise_instructions,args.archive,args.receipt)
        return
    if run is None or repo is None:p.error('packaging requires run and repository')
    stages=json.loads((run/'completion.json').read_bytes())
    if [s['stage'] for s in stages]!=['tests','qualification','positive'] or any(s['exit_code'] for s in stages):
        raise ValueError('all declared receiving stages must complete successfully')
    result=json.loads((run/'positive.json').read_bytes())
    if result.get('status')!='proved' or result.get('fermionic_universality')!='proved_for_declared_even_parity_encoding_and_operations':
        raise ValueError('joined bosonic/fermionic theorem not established')
    qualification=json.loads((run/'qualification.json').read_bytes())
    parity=json.loads((run/'local-parity.json').read_bytes())
    parity_source=repo/'docs/reports/evidence/rank26-physics-2026-11-10/check_local_parity.py'
    if (parity['encoded_sha256']!=sha((run/'input/encoded.json').read_bytes())
        or parity['physics_sha256']!=sha((run/'physics.json').read_bytes())
        or parity['checker_sha256']!=sha(parity_source.read_bytes())):
        raise ValueError('local parity supplement differs from the declared source or input')
    for name,base in [('source-manifest.json',run/'source'),('input-manifest.json',run)]:
        for path,digest in json.loads((run/name).read_bytes()).items():
            if sha((base/path).read_bytes())!=digest:raise ValueError('original replay bytes changed: '+path)
    members={}
    for directory in ('source','input'):
        for path in (run/directory).rglob('*'):
            if path.is_file() and '__pycache__' not in path.parts:
                members[path.relative_to(run).as_posix()]=path.read_bytes()
    for name in ('physics.json','source-manifest.json','input-manifest.json'):
        members[name]=(run/name).read_bytes()
    members['readout-claim.json']=(run/'readout-claim.json').read_bytes()
    members['result.json']=(run/'positive.json').read_bytes()
    members['qualification.json']=(run/'qualification.json').read_bytes()
    members['local-parity.json']=(run/'local-parity.json').read_bytes()
    members['receiving-tests.log']=(run/'tests.log').read_bytes()
    report='docs/reports/rank26-physical-capability-certificate-2026-11-10.md'
    text=(repo/report).read_text().replace('(evidence/rank26-physics-2026-11-10/receipt.json)',
                                         '(../../../result.json)')
    members['source/'+report]=text.encode()
    members['source/docs/reports/exact-braid-capability-2026-11-09.md']=(repo/'docs/reports/exact-braid-capability-2026-11-09.md').read_bytes()
    members['review/fermion_encoding_test.py']=(repo/'prototype/autotqft/verification/fermion_encoding_test.py').read_bytes()
    members['review/SCIENTIFIC_REFERENCES.md']=(repo/'docs/SCIENTIFIC_REFERENCES.md').read_bytes()
    members['review/check_local_parity.py']=parity_source.read_bytes()
    members['source/docs/reports/evidence/rank26-physics-2026-11-10/check_local_parity.py']=parity_source.read_bytes()
    members['review/source-review.json']=(run/'source-review.json').read_bytes()
    members['review/quadratic-control.log']=(run/'review-quadratic-control.log').read_bytes()
    members['README.md']=README.encode()
    manifest={name:sha(raw) for name,raw in members.items()}
    members['manifest.json']=(json.dumps(manifest,sort_keys=True,indent=2)+'\n').encode()
    with zipfile.ZipFile(args.archive,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for name,raw in sorted(members.items()):
            entry=zipfile.ZipInfo(name,date_time=(2026,11,10,0,0,0))
            entry.compress_type=zipfile.ZIP_DEFLATED
            entry.create_system=3
            entry.external_attr=(0o100755 if name.endswith('.sh') else 0o100644)<<16
            z.writestr(entry,raw)
    digest=sha(args.archive.read_bytes())
    args.archive.with_suffix(args.archive.suffix+'.sha256').write_text(digest+'  '+args.archive.name+'\n')
    f=result['global_category']['fermionic_structure'];r=result['fusion_readout']
    receipt={'claim':result['claim'],'status':result['status'],
        'bosonic_universality':result['category_universality'],'fermionic_universality':result['fermionic_universality'],
        'ambient_rank':f['ambient_rank'],'fermionic_rank':f['sector_rank'],
        'fermion':f['fermion'],'transparent_sector_labels':f['transparent_sector_labels'],
        'monodromy_pairs':len(f['monodromy_checks']),
        'nonsplit_sections_excluded':len(f['splitting']['excluded_sections']),
        'readout_orbits':result['fermionic_encoding']['readout_orbits'],
        'readout_probabilities_checked':len(r['words'])*len(r['outcomes'])**2,
        'local_parity_supplement':parity,
        'pair_charge_sectors':len(result['pair_sectors']),'joint_rank':result['joint_rank'],
        'category_admission':result['global_category']['centre_subcategory'],
        'coordinate_binding':result['global_category']['computational_coordinate_binding'],
        'physical_checks_repeated':qualification['rounds'],'actual_data_controls':len(qualification['controls']),
        'focused_tests':{'frozen_receiving':71,'additional_quadratic_residual_control':1,'total_distinct':72},
        'controls':qualification['controls'],'receiving_stages':stages,
        'result_sha256':sha(members['result.json']),'qualification_sha256':sha(members['qualification.json']),
        'archive':args.archive.name,'archive_sha256':digest,'archive_bytes':args.archive.stat().st_size,
        'base_commit':json.loads((run/'execution.json').read_bytes())['base_commit'],
        'source_binding':'frozen source-manifest.json in the archive; includes uncommitted additions to base_commit',
        'assumptions':result['fermionic_encoding']['operation_assumptions'],
        'nonclaims':result['nonclaims']}
    with args.receipt.open('x') as handle:json.dump(receipt,handle,indent=2);handle.write('\n')
    print(json.dumps({'archive':args.archive.name,'sha256':digest,'bytes':args.archive.stat().st_size,
                      'status':result['status']}))


if __name__=='__main__':main()
