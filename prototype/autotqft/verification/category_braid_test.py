"""Boundary controls and exact transformations of retained category inputs."""
from copy import deepcopy
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import sympy
import psutil

from autotqft.backends import exact_algebraic as EXACT
from autotqft.backends import algebraic_products as PRODUCTS
from autotqft.backends import julia_process as JULIA
from autotqft.backends.cyclotomic import Cyclotomic
from autotqft.search.braid_capability import explore
from autotqft.verification import category_braid
from autotqft.verification.braid_capability import verify
from autotqft.verification.braid_capability_test import fibonacci

FIXTURES=Path(__file__).resolve().parents[2]/'fixtures/braid_capability'


def _ownership_child(directory, operation):
    """Run real native work; observe process identity without changing commands."""
    from autotqft.completion import deligne
    from autotqft.verification import centre_braid
    from autotqft.verification.centre_test import toric
    import lzma
    root=Path(directory)
    popen=JULIA.subprocess.Popen
    def observe(command,*args,**kwargs):
        child=popen(command,*args,**kwargs)
        if any(str(arg).endswith(('.jl','latest_sysimage.sh')) for arg in command):
            process=psutil.Process(child.pid)
            record={'pid':child.pid,'created':process.create_time(),
                    'pgid':os.getpgid(child.pid),'owner_pgid':os.getpgrp()}
            pending=root/'native.tmp';pending.write_text(json.dumps(record))
            pending.replace(root/'native.json')
        return child
    JULIA.subprocess.Popen=observe
    raw=(FIXTURES/'fibonacci.json').read_bytes()
    request={'sectors':[],'max_conductor':48}
    certificate={'rule':'braiding_only_from_complete_category','sectors':[],
                 'global_rule':'fibonacci_subcategory','anyon':'tau'}
    if operation=='product':
        spec=json.loads(raw);deligne.product_spec(spec,spec)
    elif operation=='category':
        category_braid.verify(raw,request,certificate,native_new_session=False)
    elif operation=='category-cli':
        (root/'category.json').write_bytes(raw)
        (root/'request.json').write_text(json.dumps(request))
        (root/'certificate.json').write_text(json.dumps(certificate))
        category_braid.main([str(root/name) for name in ('category.json','request.json','certificate.json')])
    elif operation in ('centre','centre-cli'):
        raw,metric,data,pairs,window=toric()
        parent=json.loads(raw);parent['indexing']='multiplicity@v2'
        parent['F']={k+'|1|1|1|1':v for k,v in parent['F'].items()}
        raw=json.dumps(parent).encode()
        # The complete matrix parent forces native admission. This control stops
        # there; it makes no register-universality claim for the toric centre.
        if operation=='centre':
            centre_braid.verify(raw,metric,data,pairs,window,{},prime=241,root=2,native_new_session=False)
        else:
            (root/'parent.spec.json.xz').write_bytes(lzma.compress(raw))
            (root/'metric.json').write_text(json.dumps(metric))
            (root/'centre.json.xz').write_bytes(lzma.compress(json.dumps(data).encode()))
            (root/'encoded.json').write_text(json.dumps({'category':window,'certificate':{}}))
            (root/'pairs').mkdir()
            (root/'pairs/0.json.xz').write_bytes(lzma.compress(json.dumps(pairs).encode()))
            centre_braid.main([str(root),'--prime','241','--root','2','--output',str(root/'result.json')])
    elif operation=='resolver':
        image=root/'image.so';image.write_bytes(b'control')
        (root/'latest_sysimage.sh').write_text('exec "$JULIA_BIN" --startup-file=no --history-file=no -e "sleep(30)"\n')
        environment=dict(os.environ,JULIA_SYSIMAGE=str(image),JULIA_VERIFY_PROJECT=str(root))
        JULIA.configured_julia_command(environment,'unlaunched.jl',repo=root,new_session=False)
    else:
        raise AssertionError(operation)


@unittest.skipUnless(os.name=='posix','process-group ownership requires POSIX')
class RunnerOwnershipTest(unittest.TestCase):
    def test_external_stop_reaches_native_work_in_apis_and_clis(self):
        from autotqft.execution import local
        JULIA.JuliaProcessRuntime.from_environment(os.environ)
        def live(info):
            try:
                process=psutil.Process(info['pid'])
                return (process.create_time()==info['created'] and process.is_running()
                        and process.status()!=psutil.STATUS_ZOMBIE)
            except psutil.NoSuchProcess:return False
        with tempfile.TemporaryDirectory(prefix='braid-owner-test-') as temporary:
            root=Path(temporary)
            pool=local.configure(root/'pool',memory_bytes=2*1024**3,threads=1)
            for force in (False,True):
                for operation in ('product','category','category-cli','centre','centre-cli','resolver'):
                    with self.subTest(operation=operation,force=force):
                        directory=root/f'{operation}-{force}';directory.mkdir()
                        code='from autotqft.verification.category_braid_test import _ownership_child; import sys; _ownership_child(sys.argv[1],sys.argv[2])'
                        job=local.submit(pool,directory.name,[sys.executable,'-B','-c',code,str(directory),operation],
                            cwd=directory,memory_bytes=2*1024**3,threads=1,
                            env={'PYTHONPATH':str(FIXTURES.parents[1])})
                        info=None
                        try:
                            deadline=time.monotonic()+30
                            while not (directory/'native.json').exists():
                                if time.monotonic()>deadline:self.fail('native launch was not observed')
                                time.sleep(.03)
                            info=json.loads((directory/'native.json').read_text())
                            self.assertTrue(live(info),'control exited before cancellation')
                            local.stop(job,force=force)
                            time.sleep(.6)
                            state=local.inspect(job)
                            self.assertEqual(info['pgid'],info['owner_pgid'])
                            self.assertEqual(state['status'],'stopped',state)
                            self.assertFalse(state['resources_held'])
                            self.assertFalse(live(info),'native computation escaped owning-job stop')
                        finally:
                            local.stop(job,force=True)
                            if info is not None and live(info):
                                process=psutil.Process(info['pid'])
                                children=process.children(recursive=True)
                                process.kill()
                                for child in children:
                                    try:child.kill()
                                    except psutil.NoSuchProcess:pass
                                psutil.wait_procs([process,*children],timeout=3)


def transformed_fibonacci(*,mirror=False,rename=False,gauge=False):
    """Change actual retained data, not a separately authored braid matrix."""
    spec=json.loads((FIXTURES/'fibonacci.json').read_bytes())
    decode=EXACT.LiteralDecoder()
    def u(a,b,c):
        return (2 if c=='1' else 3) if gauge and a==b=='tau' else 1
    for key,v in spec['F'].items():
        a,b,c,d,e,f=key.split('|')
        spec['F'][key]=EXACT.serialize(decode(v)*sympy.Rational(u(a,b,e)*u(e,c,d),u(b,c,f)*u(a,f,d)))
    for key,v in spec['R'].items():
        a,b,c=key.split('|');x=decode(v)
        spec['R'][key]=EXACT.serialize((sympy.conjugate(x) if mirror else x)*sympy.Rational(u(a,b,c),u(b,a,c)))
    gram={'|'.join((a,b,c)):[[{'rat':[1,u(a,b,c)**2]}]] for a,b,c,n in spec['N'] if n}
    names={'1':'vacuum label','tau':'opaque particle'} if rename else {'1':'1','tau':'tau'}
    spec['labels']=[names[a] for a in spec['labels']];spec['unit']=names[spec['unit']]
    spec['N']=[[names[a],names[b],names[c],n] for a,b,c,n in spec['N']]
    for table in ('F','R'):
        spec[table]={'|'.join(names[a] for a in k.split('|')):v for k,v in spec[table].items()}
    gram={'|'.join(names[a] for a in k.split('|')):v for k,v in gram.items()}
    request={'sectors':[{'anyon':names['tau'],'total':names['tau']}],'max_conductor':32,'gram':gram}
    return json.dumps(spec,sort_keys=True).encode(),request


class CompleteInputBoundaryTest(unittest.TestCase):
    def test_owner_choice_reaches_every_native_stage(self):
        raw=(FIXTURES/'fibonacci.json').read_bytes()
        data={'properties':{'metric':{'outcome':'PROVED'}},'sectors':[]}
        for selected in (True,False):
            with self.subTest(new_session=selected), \
                    patch.object(category_braid.CATEGORY,'verify',return_value=SimpleNamespace(outcome='PROVED',checks=[])) as parent, \
                    patch.object(category_braid.NATIVE,'derive',return_value=data) as derive, \
                    patch.object(category_braid,'braiding_transparency',return_value={'transparent_simple_objects':['1']}) as transparency:
                result=category_braid.verify(raw,{'sectors':[],'max_conductor':48},
                    {'rule':'braiding_only_from_complete_category','sectors':[]},native_new_session=selected).document
            self.assertEqual(result['status'],'assessed')
            self.assertIs(parent.call_args.kwargs['native_new_session'],selected)
            self.assertIs(derive.call_args.kwargs['new_session'],selected)
            self.assertIs(transparency.call_args.kwargs['native_new_session'],selected)

    def test_saved_success_and_malformed_input_never_reach_local_promotion(self):
        raw=json.dumps({'verified':True,'universal':True,'N':[],'F':{},'R':{}}).encode()
        cert={'rule':'braiding_only_from_complete_category','global_rule':'fibonacci_subcategory',
              'anyon':'tau','sectors':[]}
        with patch.object(category_braid.NATIVE,'derive',side_effect=AssertionError('unverified parent reached native')):
            result=category_braid.verify(raw,{'sectors':[],'max_conductor':32},cert).document
        self.assertEqual(result['status'],'unresolved')
        self.assertEqual(result['category_universality'],'unresolved')

    def test_duplicate_selected_sector_is_not_silently_deduplicated(self):
        raw,request=transformed_fibonacci()
        request['sectors']*=2
        result=category_braid.verify(raw,request,{'rule':'braiding_only_from_complete_category'}).document
        self.assertEqual(result['status'],'rejected_certificate')

    def test_unknown_rule_and_bool_bound_are_not_success(self):
        raw,request=transformed_fibonacci()
        for cert,cap in (({'rule':'universal_by_name'},32),
                         ({'rule':'braiding_only_from_complete_category'},True)):
            request['max_conductor']=cap
            self.assertEqual(category_braid.verify(raw,request,cert).document['status'],'rejected_certificate')

    def test_native_timeout_stays_unresolved_not_nonuniversal(self):
        raw,request=transformed_fibonacci()
        certificate={'rule':'braiding_only_from_complete_category','sectors':[]}
        with patch.object(category_braid.CATEGORY,'verify',return_value=SimpleNamespace(outcome='PROVED',checks=[])), \
                patch.object(category_braid.NATIVE,'derive',side_effect=subprocess.TimeoutExpired('exact process',1)):
            result=category_braid.verify(raw,request,certificate).document
        self.assertEqual(result['status'],'unresolved')
        self.assertEqual(result['category_universality'],'unresolved')

    def test_native_progress_bytes_are_normalized_and_observer_failure_is_harmless(self):
        raw,request=transformed_fibonacci()
        certificate={'rule':'braiding_only_from_complete_category','sectors':[]}
        def parent(*args,progress,**kwargs):
            progress(b'AUTOTQFT_PROGRESS {"phase":"PENTAGON","completed":3,"total":9}\n')
            return SimpleNamespace(outcome='UNRESOLVED',checks=[])
        events=[]
        with patch.object(category_braid.CATEGORY,'verify',side_effect=parent):
            expected=category_braid.verify(raw,request,certificate,progress=events.append).document
            def broken(_):raise RuntimeError('observation failed')
            result=category_braid.verify(raw,request,certificate,progress=broken).document
        self.assertEqual(events,[{'phase':'PENTAGON','completed':3,'total':9}])
        self.assertEqual(result,expected)

    def test_transparency_missing_configuration_is_unresolved(self):
        # Isolate this boundary; these stand-in earlier premises prove no mathematics.
        raw=(FIXTURES/'fibonacci.json').read_bytes()
        request={'sectors':[],'max_conductor':48}
        certificate={'rule':'braiding_only_from_complete_category','sectors':[]}
        data={'properties':{'metric':{'outcome':'PROVED'}},'sectors':[]}
        with patch.object(category_braid.CATEGORY,'verify',return_value=SimpleNamespace(outcome='PROVED',checks=[])), \
                patch.object(category_braid.NATIVE,'derive',return_value=data), \
                patch.object(JULIA,'capture_process',side_effect=AssertionError('unconfigured process launched')):
            result=category_braid.verify(raw,request,certificate,environment={}).document
        self.assertEqual(result['status'],'unresolved')
        self.assertEqual(result['category_universality'],'unresolved')
        self.assertIn('JULIA_BIN and JULIA_VERIFY_PROJECT',result['reason'])

    def test_budget_exhausted_before_transparency_cannot_return_success(self):
        raw=(FIXTURES/'fibonacci.json').read_bytes()
        request={'sectors':[],'max_conductor':48}
        certificate={'rule':'braiding_only_from_complete_category','sectors':[],
                     'global_rule':'fibonacci_subcategory','anyon':'tau'}
        data={'properties':{'metric':{'outcome':'PROVED'}},'sectors':[],
              'fibonacci_objects':[{'anyon':'tau'}]}
        with patch.object(category_braid.CATEGORY,'verify',return_value=SimpleNamespace(outcome='PROVED',checks=[])), \
                patch.object(category_braid.NATIVE,'derive',return_value=data), \
                patch.object(JULIA,'capture_process',side_effect=AssertionError('expired process launched')):
            result=category_braid.verify(raw,request,certificate,deadline=time.monotonic()-1).document
        self.assertEqual(result['status'],'unresolved')
        self.assertEqual(result['category_universality'],'unresolved')
        self.assertIn('wall budget exhausted',result['reason'])

    def test_transparency_child_failure_is_unresolved(self):
        raw=(FIXTURES/'fibonacci.json').read_bytes()
        data={'properties':{'metric':{'outcome':'PROVED'}},'sectors':[]}
        with patch.object(category_braid.CATEGORY,'verify',return_value=SimpleNamespace(outcome='PROVED',checks=[])), \
                patch.object(category_braid.NATIVE,'derive',return_value=data), \
                patch.object(JULIA,'resolve_configured_julia_process'), \
                patch.object(JULIA,'capture_process',return_value=subprocess.CompletedProcess([],7,b'',b'native failure')):
            result=category_braid.verify(raw,{'sectors':[],'max_conductor':48},
                {'rule':'braiding_only_from_complete_category','sectors':[]},environment={}).document
        self.assertEqual(result['status'],'unresolved')
        self.assertEqual(result['category_universality'],'unresolved')
        self.assertIn('returncode=7: native failure',result['reason'])


class CompleteInputNativeTest(unittest.TestCase):
    def test_explicit_environment_without_ambient_julia_settings(self):
        """Real complete-category, metric and transparency checks, repeated cold."""
        environment=dict(os.environ)
        JULIA.JuliaProcessRuntime.from_environment(environment)
        ambient={k:v for k,v in environment.items() if k not in ('JULIA_BIN','JULIA_VERIFY_PROJECT')}
        raw=(FIXTURES/'fibonacci.json').read_bytes()
        request={'sectors':[],'max_conductor':48}
        certificate={'rule':'braiding_only_from_complete_category','sectors':[],
                     'global_rule':'fibonacci_subcategory','anyon':'tau'}
        for new_session in (True,False):
            with self.subTest(new_session=new_session), patch.dict(os.environ,ambient,clear=True):
                PRODUCTS._cached_native_products.cache_clear()
                result=category_braid.verify(raw,request,certificate,environment=environment,
                    deadline=time.monotonic()+180,native_new_session=new_session,
                    grouped_encodings=new_session).document
            self.assertEqual(result['status'],'proved',result)
            self.assertEqual('grouped_encodings' in result,new_session)
            if new_session:
                self.assertEqual(result['grouped_encodings']['ambient']['vacuum_pairs']['checked'],1)
            self.assertEqual(result['transparency']['transparent_simple_objects'],['1'])
            self.assertEqual(result['category_universality'],'proved_for_declared_encoding_and_operations')


class CyclotomicTorsionTest(unittest.TestCase):
    def test_same_physical_fibonacci_image_in_odd_conductor_field(self):
        source=fibonacci();k=Cyclotomic(5);k10=Cyclotomic(10)
        # Exact isomorphism zeta_10 -> -zeta_5^3; keeps every matrix entry.
        def converted(raw):
            out=k.zero
            for c in reversed(k10.decode(raw)):
                out=k.mul(out,k.torsion_root)+c
            return k.encode(out)
        rep={'conductor':5,'generators':[[[converted(v) for v in row] for row in g]
              for g in source['generators']],'gram':[[converted(v) for v in row] for row in source['gram']]}
        proposal=explore(rep,max_projective_elements=8)
        self.assertEqual(proposal['assessment']['status'],'proved')
        self.assertEqual(proposal['assessment']['spectrum_order'],10)
        bad=deepcopy(proposal['certificate']);bad['witness']['spectrum_order']=5
        self.assertEqual(verify(rep,bad).document['status'],'rejected_certificate')
        bad['witness']['spectrum_order']=20
        self.assertEqual(verify(rep,bad).document['status'],'rejected_certificate')

    def test_rational_and_even_fields_keep_their_exact_roots(self):
        for n in (1,2,3,5,8,16,24):
            k=Cyclotomic(n)
            self.assertEqual(k.power(k.torsion_root,k.torsion_order),k.one)
            self.assertEqual(k.power(k.torsion_root,k.torsion_order//2),-k.one)


if __name__=='__main__':
    unittest.main()
