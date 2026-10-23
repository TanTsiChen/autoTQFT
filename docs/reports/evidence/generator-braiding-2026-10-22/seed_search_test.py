"""No-seed controls; native acceptance remains an independent caller."""
from copy import deepcopy
import json
from pathlib import Path
import resource
import signal
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

from sympy import I

from autotqft.backends import exact_algebraic as ALG
from autotqft.search.programs.method_development import kit
from autotqft.verification.category_test import field_a4
from controls import A4_STEPS, H27_STEPS, exact, gauge, h27, residuals
from seed_search import search


class SeedSearchTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        _, cls.known = field_a4()
        cls.nf = {key:deepcopy(value) for key,value in cls.known.items() if key!='R'}
        cls.result = search(cls.nf,['3'],A4_STEPS)

    def test_no_supplied_braiding_and_all_forward_roots(self):
        self.assertNotIn('R',self.nf)
        self.assertEqual(self.result['status'],'finite_forward_candidates')
        self.assertEqual(self.result['seed_variables'],9)
        self.assertEqual(self.result['complete_R_coordinates'],15)
        self.assertEqual(self.result['forward_rows'],178)
        self.assertEqual(self.result['distinct_polynomials'],68)
        self.assertEqual(len(self.result['candidates']),4)
        for candidate in self.result['candidates']:
            self.assertEqual(candidate['F'],self.nf['F'])
            self.assertEqual(candidate['N'],self.nf['N'])
            _,_,_,R=exact(candidate)
            self.assertEqual(residuals(candidate,R),[
                {'equations':178,'nonzero':0},{'equations':178,'nonzero':0}])
        expected=exact(self.known)[3]
        self.assertTrue(any(exact(candidate)[3]==expected
                            for candidate in self.result['candidates']))

    def test_nondiagonal_basis_preserves_the_entire_solution_set(self):
        transformed=gauge(self.known)
        del transformed['R']
        result=search(transformed,['3'],A4_STEPS,copy=2)
        self.assertEqual(len(result['candidates']),4)
        expected=[exact(gauge(candidate))[3] for candidate in self.result['candidates']]
        actual=[exact(candidate)[3] for candidate in result['candidates']]
        self.assertTrue(all(row in expected for row in actual))
        self.assertTrue(all(row in actual for row in expected))

    def test_supplied_R_or_missing_F_does_not_become_an_answer(self):
        with self.assertRaisesRegex(ValueError,'no supplied R'):
            search(self.known,['3'],A4_STEPS)
        missing=deepcopy(self.nf)
        missing['F']={key:value for key,value in missing['F'].items()
                      if key.split('|')[:3]!=['3','3','3']}
        with self.assertRaises(KeyError):
            search(missing,['3'],A4_STEPS)

    def test_roots_can_extend_the_supplied_coefficient_field(self):
        spec=kit.presentation(['e','s'],'e',[
            ['e','e','e',1],['e','s','s',1],['s','e','s',1],['s','s','e',1]],
            {kit.fkey('s','s','s','s','e','e',1,1,1,1):kit.integer(-1)},
            indexing='multiplicity@v2')
        result=search(spec,['s'],[])
        omitted=dict(spec)
        omitted.pop('R',None)
        self.assertEqual(result['candidates'],search(omitted,['s'],[])['candidates'])
        self.assertEqual(len(result['candidates']),2)
        roots=[ALG.LiteralDecoder()(candidate['R']['s|s|e|1|1'])
               for candidate in result['candidates']]
        self.assertEqual(set(roots),{-I,I})
        for candidate in result['candidates']:
            K,_,_,R=exact(candidate)
            self.assertTrue(all(row['nonzero']==0 for row in residuals(candidate,R)))


def consumer():
    """N/F only -> finite candidates -> full proof with shared NF -> cold read."""
    from autotqft.backends.category_execution import verify_record
    from autotqft.evidence import category_record as RECORD
    from autotqft.realization.category_input import export_category_input

    began=time.monotonic()
    _,known=field_a4()
    nf=dict(deepcopy(known),R={})
    result=search(nf,['3'],A4_STEPS,
                  observe=lambda event:print(json.dumps(event),file=sys.stderr,flush=True))
    encoded=lambda spec:json.dumps(spec,ensure_ascii=False,allow_nan=False).encode('utf-8')
    print('checking complete N/F once before the four conditional R proofs',file=sys.stderr,flush=True)
    parent=verify_record(encoded(nf),braided=False,deadline=time.monotonic()+120)
    assert parent.outcome=='PROVED',parent.checks
    checked=[]
    with tempfile.TemporaryDirectory(prefix='generator-r-seed-consumer-') as temporary:
        root=Path(temporary)
        for ordinal,candidate in enumerate(result['candidates']):
            print(f'checking complete R branch {ordinal+1}/{len(result["candidates"])}',
                  file=sys.stderr,flush=True)
            record=verify_record(encoded(candidate),braided=True,fusion_parent=parent,
                                 deadline=time.monotonic()+120)
            assert record.outcome=='PROVED',record.checks
            assert record.scope=='NFR' and record.fusion_parent.input_bytes==parent.input_bytes
            target=root/str(ordinal)
            target.mkdir()
            RECORD.retain(record,target/RECORD.FILE)
            with patch('subprocess.Popen',side_effect=AssertionError('cold read invoked mathematics')):
                exported=export_category_input(target)
            assert exported['presentation_summary']['completeness']=='complete_N_F_R'
            assert exported['complete_presentation']==candidate
            checked.append(dict(branch=ordinal,checks=record.checks,cold_NFR_equal=True))
        adverse=deepcopy(result['candidates'][0])
        # A one-dimensional output block is still nonzero/invertible, but its
        # value is incompatible with the untouched complete N/F and other R.
        adverse['R']['3|3|1|1|1']={'rat':[2,1]}
        rejected=verify_record(encoded(adverse),braided=True,fusion_parent=parent,
                               deadline=time.monotonic()+120)
        assert rejected.outcome=='DISPROVED',rejected.checks
        assert 'hex' in rejected.checks[-1]['detail'].lower(),rejected.checks
    return dict(scope='Known multiplicity-two seed-search control, no novelty or UMTC claim',
        search={key:value for key,value in result.items() if key!='candidates'},
        parent_checks=parent.checks,branches=checked,adverse_checks=rejected.checks,
        full_F_checks_reused=1,temporary_duplicate_records_removed=True,
        total_seconds=time.monotonic()-began,
        peak_parent_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*(1 if sys.platform=='darwin' else 1024))


def scale_probe():
    """One 45-second exploratory control, not a framework execution limit."""
    last={}
    def observe(event):
        last.update(event)
        print(json.dumps(event),file=sys.stderr,flush=True)
    def expired(*args):
        raise TimeoutError('45-second exploratory limit; not a mathematical rejection')
    began=time.monotonic()
    previous=signal.signal(signal.SIGALRM,expired)
    signal.alarm(45)
    try:
        spec=h27()
        del spec['R']
        result=search(spec,['X1'],H27_STEPS['X1'],observe=observe)
        return {key:value for key,value in result.items() if key!='candidates'}
    except TimeoutError as error:
        return dict(status='bounded_incomplete',reason=str(error),last=last,
                    seconds=time.monotonic()-began,
                    peak_parent_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*(1 if sys.platform=='darwin' else 1024))
    finally:
        signal.alarm(0)
        signal.signal(signal.SIGALRM,previous)


if __name__=='__main__':
    if sys.argv[1:]==['--consumer']:
        print(json.dumps(consumer(),indent=2))
    elif sys.argv[1:]==['--scale-probe']:
        print(json.dumps(scale_probe(),indent=2))
    else:
        unittest.main()
