"""Disposable full/reduced caller experiment; never a maintained proof route.

Prepare one frozen baseline and an explicitly experimental native patch. Run
each arm in a fresh Python process. Products are known Rep(A4) x Vec(C3), not
discoveries. All trial CATEGORY records are temporary, including positives.
"""
import argparse
from copy import deepcopy
from fractions import Fraction
import gc
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import threading
import time
from unittest.mock import patch

import psutil

from autotqft.backends import category_execution as EXECUTION
from autotqft.completion.deligne import product_spec
from autotqft.evidence import category_record as RECORD
from autotqft.identity.independent_scalar_test import _braided
from autotqft.realization.category_input import export_category_input
from autotqft.verification.category_test import field_a4, input_bytes


def store(path, data):
    with path.open('x') as stream:
        json.dump(data, stream, indent=2)
        stream.write('\n')


def prepare(root):
    root.mkdir(exist_ok=False)
    original, field = field_a4()
    cyclic = _braided(3, lambda a,b,c: {'rat':[1,1]}, lambda a,b: {'rat':[1,1]},
                      names={i:str(i) for i in range(3)})
    started = time.monotonic()
    named = product_spec(original, cyclic, braided=False)
    # Multiplication by the pointed factor's F=1 changes no exact value.
    images = {json.dumps(v, sort_keys=True): field['F'][k] for k,v in original['F'].items()}
    named['F'] = {k: deepcopy(v if 'rat' in v else images[json.dumps(v,sort_keys=True)])
                  for k,v in named['F'].items()}
    named['coefficient_field'] = field['coefficient_field']
    mapping = {x: 'p'+str(i) for i,x in enumerate(named['labels'])}
    generic = deepcopy(named)
    generic['labels'] = [mapping[x] for x in named['labels']]
    generic['unit'] = mapping[named['unit']]
    generic['N'] = [[*(mapping[x] for x in row[:3]), row[3]] for row in named['N']]
    generic['F'] = {'|'.join([*(mapping[x] for x in k.split('|')[:6]), *k.split('|')[6:]]):v
                    for k,v in named['F'].items()}
    # Invertible elementary row addition, in a block whose first label is not
    # the selected generator. It must fail coherence, not just completeness.
    adverse = deepcopy(generic)
    rho = mapping['3*0']
    changed = 0
    for key in generic['F']:
        p = key.split('|')
        if p[:5] != [rho]*5 or p[6:8] != ['1','1']:
            continue
        other = '|'.join(p[:6]+['1','2']+p[8:])
        def coords(v):
            q = [v['rat']] if 'rat' in v else v['coordinates']
            return [Fraction(*x) for x in q] + [Fraction(0)]*(4-len(q))
        value = [a+b for a,b in zip(coords(generic['F'][key]), coords(generic['F'][other]))]
        adverse['F'][key] = {'coordinates':[[x.numerator,x.denominator] for x in value]}
        changed += 1
    assert changed == 7, changed
    for name, spec in [('named',named),('generic',generic),('adverse',adverse)]:
        (root/(name+'.json')).write_bytes(input_bytes(spec))
    for name in ('full-source','reduced-source'):
        destination = root/name
        for relative in EXECUTION._PYTHON_SOURCES + EXECUTION._NATIVE_SOURCES:
            path = destination/relative
            path.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(EXECUTION._REPO/relative, path)
    patch_file = Path(__file__).with_name('generator-first.patch').resolve()
    subprocess.run(['git','apply','--check',str(patch_file)], cwd=root/'reduced-source',check=True)
    subprocess.run(['git','apply',str(patch_file)], cwd=root/'reduced-source',check=True)
    meta = dict(subject='known Rep(A4) x Vec(C3)', rank=len(generic['labels']),
                multiplicity=max(row[3] for row in generic['N']), F=len(generic['F']),
                generator=mapping['3*1'], nongenerator=mapping['1*1'],
                preparation_seconds=time.monotonic()-started, changed_row_coordinates=changed,
                source_commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=EXECUTION._REPO,text=True).strip(),
                scope='untrusted experiment; not a new category or adopted reduction')
    store(root/'preparation.json',meta)
    print(json.dumps(meta),flush=True)


def run(root, route, label, seconds):
    meta = json.loads((root/'preparation.json').read_text())
    reduced = route.startswith('reduced')
    selected = 'adverse' if route.endswith('adverse') else 'named' if route=='tensor' else 'generic'
    expected = 'UNRESOLVED' if route=='reduced-nongenerator' else 'DISPROVED' if selected=='adverse' else 'PROVED'
    EXECUTION._REPO = root/('reduced-source' if reduced else 'full-source')
    env = dict(os.environ, JULIA_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1')
    env.pop('AUTOTQFT_EXPERIMENT_GENERATORS',None)
    if reduced:
        env['AUTOTQFT_EXPERIMENT_GENERATORS'] = json.dumps([meta['nongenerator' if route=='reduced-nongenerator' else 'generator']])
    stop, samples = threading.Event(), []
    me = psutil.Process()
    def sample():
        while not stop.is_set():
            try:
                sample_bytes = 0
                for process in [me]+me.children(recursive=True):
                    try:
                        sample_bytes += process.memory_info().rss
                    except (psutil.NoSuchProcess,psutil.AccessDenied):
                        pass
                samples.append(sample_bytes)
            except psutil.Error:
                pass
            stop.wait(.2)
    phase_results = []
    def progress(line):
        try:
            event = json.loads(line)
        except (ValueError,UnicodeError):
            return
        if event.get('state') in ('STARTED','RETURNED','FAILED'):
            print(json.dumps(dict(arm=label,phase=event.get('phase'),state=event.get('state'),
                                  elapsed_ns=event.get('elapsed_nanoseconds'))),flush=True)
        if event.get('state') in ('RETURNED','FAILED'):
            phase_results.append(event)
    gc.collect()
    started = time.monotonic()
    observer = threading.Thread(target=sample)
    observer.start()
    try:
        raw = (root/(selected+'.json')).read_bytes()
        record = EXECUTION.verify_record(raw,braided=False,environment=env,
            deadline=started+seconds,progress=progress)
        verification_seconds = time.monotonic()-started
        assert record.outcome==expected,(route,record.checks)
        if selected=='adverse':
            assert 'pentagon' in record.checks[-1]['detail'],record.checks
        if route=='reduced-nongenerator':
            assert 'does not generate' in record.checks[-1]['detail'],record.checks
        with tempfile.TemporaryDirectory(prefix='trial-',dir=root) as temporary:
            retained = Path(temporary)/'CATEGORY.json'
            t = time.monotonic()
            RECORD.retain(record,retained)
            retain_seconds = time.monotonic()-t
            t = time.monotonic()
            with patch.object(subprocess,'Popen',side_effect=AssertionError('cold reader launched a process')):
                cold = RECORD.reopen(retained)
                assert cold.input_bytes==raw and cold.outcome==expected
                if expected=='PROVED':
                    view = export_category_input(temporary)
                    assert view['complete_presentation']==json.loads(raw)
            cold_seconds = time.monotonic()-t
            result = dict(route=route,label=label,experimental=reduced,source_commit=meta['source_commit'],
                seconds=time.monotonic()-started,verification_seconds=verification_seconds,
                retain_seconds=retain_seconds,cold_seconds=cold_seconds,input_bytes=len(raw),
                record_bytes=retained.stat().st_size,outcome=cold.outcome,checks=cold.checks,
                phases=phase_results,thread_capacity=1)
        assert not Path(temporary).exists()
    finally:
        stop.set(); observer.join()
    result['peak_sampled_tree_rss']=max(samples,default=None)
    result['memory_samples']=len(samples)
    result['rss_cadence_seconds']=.2
    store(root/(label+'.json'),result)
    print(json.dumps({k:v for k,v in result.items() if k not in ('checks','phases')}),flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode',choices=['prepare','run'])
    parser.add_argument('directory',type=Path)
    parser.add_argument('--route',choices=['tensor','full','reduced','full-adverse','reduced-adverse','reduced-nongenerator'])
    parser.add_argument('--label')
    parser.add_argument('--seconds',type=float,default=180,
        help='Explicit experiment observation allowance, not a scientific rejection threshold')
    args=parser.parse_args()
    if args.mode=='prepare':
        prepare(args.directory.resolve())
    else:
        if args.route is None or args.label is None or args.seconds<=0:
            parser.error('run requires route, label and positive seconds')
        run(args.directory.resolve(),args.route,args.label,args.seconds)
