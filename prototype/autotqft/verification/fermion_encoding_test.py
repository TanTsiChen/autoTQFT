"""Exact structure, parity and physical-readout controls."""
from copy import deepcopy
import json
import unittest

from autotqft.backends.centre_coordinates import CentreCoordinates
from autotqft.backends.fusion_coordinates import FusionCoordinates
from autotqft.backends.quadratic_coordinates import QuadraticCoordinates
from autotqft.backends.cyclotomic import UndecidedArithmetic
from autotqft.verification import centre, centre_braid, fermion_encoding, fusion_readout
from autotqft.verification.centre_test import toric
from autotqft.verification.encoded_braid_test import fibonacci_data
from autotqft.verification.fusion_braid_paths import FusionData


def toric_request():
    return {'fermion':3, 'ambient_generators':[1,2], 'sector_generators':[3],
            'sector_labels':[0,3], 'check_split':True}


def coordinates(values):
    raw,metric,data,pairs,window = values
    return CentreCoordinates(FusionCoordinates(json.loads(raw),data['conductor']),data,pairs)


def fib_readout():
    data = fibonacci_data(); k = FusionData(data).k
    phi = k.one+k.power(k.w,2)+k.power(k.w,-2)
    cert = {'anyon':'a','code_charge':'a','triple_grams':[{
        'total':'a','matrix':k.encode_matrix([[phi,k.zero],[k.zero,k.one]])}]}
    return data,cert,{'words':[[],[2,2],[2,-2],[1,2,1]]}


class FermionStructureTest(unittest.TestCase):
    def test_complete_toric_admission_derives_svec_and_minimal_extension(self):
        result=centre.verify(*toric(),fermionic_structure=toric_request())
        f=result['fermionic_structure']
        self.assertEqual(f['ambient_transparent'],[0])
        self.assertEqual(f['sector_labels'],[0,3])
        self.assertEqual(f['local_fermion_orbits'],[[0,3]])
        self.assertTrue(f['splitting']['split'])
        self.assertEqual(f['splitting']['complement'],[0])
        self.assertEqual(f['ambient_to_sector_FP_dimension_ratio'],2)

    def test_boson_is_not_accepted_as_fermion(self):
        request=toric_request();request['fermion']=1
        with self.assertRaisesRegex(ValueError,'fermionic'):
            fermion_encoding.check_structure(coordinates(toric()),request)

    def test_non_generating_ambient_witness_rejected(self):
        request=toric_request();request['ambient_generators']=[3]
        with self.assertRaisesRegex(ValueError,'complete parent'):
            fermion_encoding.check_structure(coordinates(toric()),request)

    def test_omitted_centralizer_object_rejected(self):
        request=toric_request();request['sector_labels']=[0]
        with self.assertRaisesRegex(ValueError,'full centralizer'):
            fermion_encoding.check_structure(coordinates(toric()),request)

    def test_wrong_sector_generator_rejected(self):
        request=toric_request();request['sector_generators']=[1]
        with self.assertRaisesRegex(ValueError,'full fermion centralizer'):
            fermion_encoding.check_structure(coordinates(toric()),request)

    def test_svec_alone_is_not_a_modular_extension(self):
        values=list(toric());values[2]=deepcopy(values[2])
        data=values[2];data['labels']=[0,3]
        data['objects']=[x for x in data['objects'] if x['label'] in (0,3)]
        data['N']=[row for row in data['N'] if all(x in (0,3) for x in row[:3])]
        values[3]=[x for x in values[3] if x['a'] in (0,3) and x['b'] in (0,3)]
        request=toric_request();request['ambient_generators']=[3]
        with self.assertRaisesRegex(ValueError,'nondegenerate'):
            fermion_encoding.check_structure(coordinates(values),request)

    def test_narrative_tokens_cannot_supply_the_physics_certificate(self):
        raw,metric,data,pairs,window=toric()
        result=centre_braid.verify(raw,metric,data,pairs,window,{},prime=241,root=2,
            physics={'fermion_verified':True,'proof':'the fermionic theory is universal'}).document
        self.assertEqual(result['status'],'rejected_certificate')
        self.assertNotIn('fermionic_universality',result)

    def test_observer_exception_has_no_mathematical_effect(self):
        def broken(event):raise RuntimeError('unavailable')
        cat=coordinates(toric())
        self.assertEqual(fermion_encoding.check_structure(cat,toric_request()),
                         fermion_encoding.check_structure(cat,toric_request(),progress=broken))

    def test_nonzero_quotient_coordinate_is_not_a_nontransparency_witness(self):
        from types import SimpleNamespace
        k=QuadraticCoordinates(2,['1'])
        v=k.decode([[],['1']])
        # At v=+1 this monodromy is identity. A formal residual v-1
        # cannot exclude transparency at the selected complex embedding.
        cat=SimpleNamespace(k=k,parent=SimpleNamespace(labels=['1']),
            tensor_basis=lambda a,b,q:[0],
            braid=lambda a,b,q:{(0,0):v if a=='a' else k.one})
        with self.assertRaises(UndecidedArithmetic):fermion_encoding.monodromy(cat,'a','b')


class ReadoutTest(unittest.TestCase):
    def test_physical_probabilities_and_identity_words(self):
        data,cert,request=fib_readout()
        result=fusion_readout.check(data,cert,request)
        k=FusionData(data).k
        for i in (0,2):
            self.assertEqual(k.matrix(result['words'][i]['transition_probabilities']),k.eye(2))
        probabilities=k.matrix(result['words'][1]['transition_probabilities'])
        self.assertTrue(k.positive(probabilities[0][0]))
        self.assertTrue(k.positive(probabilities[0][1]))
        request['expected_transition_probabilities']=[x['transition_probabilities'] for x in result['words']]
        self.assertEqual(result,fusion_readout.check(data,cert,request))

    def test_false_probability_is_rejected(self):
        data,cert,request=fib_readout();result=fusion_readout.check(data,cert,request)
        request['expected_transition_probabilities']=[x['transition_probabilities'] for x in result['words']]
        request['expected_transition_probabilities'][1][0][0]=['1']
        with self.assertRaisesRegex(ValueError,'probabilities disagree'):
            fusion_readout.check(data,cert,request)

    def test_euclidean_metric_cannot_replace_the_physical_gram(self):
        data,cert,request=fib_readout();k=FusionData(data).k
        cert['triple_grams'][0]['matrix']=k.encode_matrix(k.eye(2))
        with self.assertRaisesRegex(ValueError,'unitarity'):
            fusion_readout.check(data,cert,request)

    def test_negative_gram_is_rejected(self):
        data,cert,request=fib_readout();k=FusionData(data).k
        q=k.matrix(cert['triple_grams'][0]['matrix'])
        cert['triple_grams'][0]['matrix']=k.encode_matrix(k.scale(q,-k.one))
        with self.assertRaises(ValueError):fusion_readout.check(data,cert,request)

    def test_missing_associator_is_not_an_identity(self):
        data,cert,request=fib_readout();data['F']=[]
        with self.assertRaises(KeyError):fusion_readout.check(data,cert,request)

    def test_boolean_braid_generator_rejected(self):
        data,cert,request=fib_readout();request['words']=[[True]]
        with self.assertRaisesRegex(ValueError,'B3 word'):fusion_readout.check(data,cert,request)

    def test_renaming_does_not_change_physical_probabilities(self):
        data,cert,request=fib_readout();expected=fusion_readout.check(data,cert,request)['words']
        mapping={'1':71,'a':903};data['labels']=[71,903];data['unit']=71
        data['N']=[[mapping[a],mapping[b],mapping[c],n] for a,b,c,n in data['N']]
        for block in data['F']+data['R']:
            block['objects']=[mapping[x] for x in block['objects']]
            for name in ('left_basis','right_basis'):
                if name in block:block[name]=[[mapping[e],i,j] for e,i,j in block[name]]
        cert['anyon']=cert['code_charge']=903;cert['triple_grams'][0]['total']=903
        self.assertEqual(fusion_readout.check(data,cert,request)['words'],expected)


class EncodingTest(unittest.TestCase):
    def setUp(self):
        # Fusion rules of Fibonacci x sVec, testing the finite encoding
        # predicates only; no category or universality verdict is inferred.
        original=fibonacci_data()
        self.data={'conductor':10,'labels':['1:0','a:0','1:1','a:1'],'unit':'1:0','F':[],'R':[],
            'N':[[f'{a}:{p}',f'{b}:{q}',f'{c}:{p^q}',n]
                 for a,b,c,n in original['N'] for p in (0,1) for q in (0,1)]}
        self.structure={'sector_labels':self.data['labels'],
                        'local_fermion_orbits':[['1:0','1:1'],['a:0','a:1']]}
        self.cert={'anyon':'a:0','code_charge':'a:0'}
        self.request={'total_parity':'even','readout':'fusion_charge_mod_local_fermion',
                      'initial_intermediate':'1:0'}

    def test_fixed_parity_preparation_and_orbit_readout(self):
        result=fermion_encoding.check_encoding(self.data,self.cert,self.structure,self.request)
        self.assertEqual(result['readout_outcomes'],['1:0','a:0'])
        self.assertEqual(result['total_parity'],'even')
        self.assertFalse(result['generates_entire_fermionic_sector'])

    def test_claimed_parity_superposition_rejected(self):
        self.request['total_parity']='coherent_even_odd'
        with self.assertRaisesRegex(ValueError,'even-parity'):
            fermion_encoding.check_encoding(self.data,self.cert,self.structure,self.request)

    def test_readout_collision_rejected(self):
        self.structure['local_fermion_orbits']=[['1:0','a:0'],['1:1','a:1']]
        with self.assertRaisesRegex(ValueError,'collide'):
            fermion_encoding.check_encoding(self.data,self.cert,self.structure,self.request)

    def test_unavailable_preparation_channel_rejected(self):
        self.request['initial_intermediate']='1:1'
        with self.assertRaisesRegex(ValueError,'splitting path'):
            fermion_encoding.check_encoding(self.data,self.cert,self.structure,self.request)

    def test_encoding_outside_centralizer_rejected(self):
        self.structure['sector_labels']=['1:0','1:1']
        with self.assertRaisesRegex(ValueError,'outside'):
            fermion_encoding.check_encoding(self.data,self.cert,self.structure,self.request)


if __name__ == '__main__':unittest.main()
