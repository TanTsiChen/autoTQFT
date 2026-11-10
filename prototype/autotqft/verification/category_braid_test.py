"""Boundary controls and exact transformations of retained category inputs."""
from copy import deepcopy
import json
from pathlib import Path
import subprocess
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import sympy

from autotqft.backends import exact_algebraic as EXACT
from autotqft.backends.cyclotomic import Cyclotomic
from autotqft.search.braid_capability import explore
from autotqft.verification import category_braid
from autotqft.verification.braid_capability import verify
from autotqft.verification.braid_capability_test import fibonacci

FIXTURES=Path(__file__).resolve().parents[2]/'fixtures/braid_capability'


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
