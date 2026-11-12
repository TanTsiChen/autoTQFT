"""Small complete centre and corrupted-certificate receiving controls."""
from copy import deepcopy
from itertools import product
import json
import unittest

from autotqft.backends.centre_coordinates import CentreCoordinates
from autotqft.backends.fusion_coordinates import FusionCoordinates
from autotqft.backends.quadratic_coordinates import QuadraticCoordinates
from autotqft.backends.cyclotomic import UndecidedArithmetic
from autotqft.verification import centre, centre_braid


def toric():
    parent={'schema':'spec@v3','indexing':'scalar@v1','labels':['1','x'],'unit':'1',
            'N':[['1','1','1',1],['1','x','x',1],['x','1','x',1],['x','x','1',1]],
            'F':{'x|x|x|x|1|1':{'rat':[1,1]}},'R':{},'unrecognised':[],'multiplicity_free':True}
    metric={'positive_root_power':1,'positive_root_value':['1'],
            'vertex_grams':[{'objects':[a,b,c],'diagonal':[{'coefficient':['1'],'exponent':0}]}
                            for a,b,c,n in parent['N']]}
    data={'conductor':2,'quadratic_parameter':['2'],'parent_generators':['x'],
          'labels':[0,1,2,3],'unit':0,'N':[[a,b,a^b,1] for a,b in product(range(4),repeat=2)],'objects':[]}
    for a in range(4):
        z=parent['labels'][a//2];blocks=[]
        for x in parent['labels']:
            q=parent['labels'][(a//2)^int(x=='x')]
            blocks.append({'with':x,'outcome':q,'rows':[[z,0,1]],'columns':[[z,0,1]],
                           'matrix':[[[[str(-1 if x=='x' and a%2 else 1)],[]]]]})
        data['objects'].append({'label':a,'copies':[[z,0]],'half_braiding':blocks})
    pairs=[];window={'conductor':2,'labels':[0,1,2,3],'unit':0,'N':deepcopy(data['N']),'F':[],'R':[]}
    for a,b in product(range(4),repeat=2):
        c=a^b;q=parent['labels'][c//2]
        pairs.append({'a':a,'b':b,'spaces':[{'c':c,'variables':[[q,0,0]],'basis':[[[0,[['1'],[]]]]]}]})
        window['R'].append({'objects':[a,b,c],'matrix':[[['-1' if a//2 and b%2 else '1']]]})
        for c in range(4):
            d=a^b^c
            window['F'].append({'objects':[a,b,c,d],'left_basis':[[a^b,0,0]],'right_basis':[[b^c,0,0]],'matrix':[[['1']]]})
    return json.dumps(parent).encode(),metric,data,pairs,window


class CentreTest(unittest.TestCase):
    def test_full_centre_and_all_coordinates(self):
        result=centre.verify(*toric())
        self.assertEqual(result['centre_subcategory']['ordered_tensor_decompositions'],16)
        self.assertEqual(result['computational_coordinate_binding']['F_blocks'],64)

    def test_observation_failure_changes_no_scientific_output(self):
        def broken(event):raise RuntimeError('observer unavailable')
        self.assertEqual(centre.verify(*toric()),centre.verify(*toric(),progress=broken))

    def test_parallel_pair_check_has_identical_mathematical_output(self):
        import multiprocessing
        if 'fork' not in multiprocessing.get_all_start_methods():self.skipTest('fork unavailable')
        self.assertEqual(centre.verify(*toric()),centre.verify(*toric(),workers=2))

    def test_parallel_bad_pair_cannot_be_accepted(self):
        import multiprocessing
        if 'fork' not in multiprocessing.get_all_start_methods():self.skipTest('fork unavailable')
        values=list(toric());values[3][0]['spaces'][0]['basis']=[[]]
        with self.assertRaises(ValueError):centre.verify(*values,workers=2)

    def reject(self,change):
        values=list(toric());change(values)
        with self.assertRaises((ValueError,UndecidedArithmetic,KeyError)):centre.verify(*values)

    def test_noncoherent_parent(self):
        def change(v):
            p=json.loads(v[0]);p['F']['x|x|x|x|1|1']={'rat':[2,1]};v[0]=json.dumps(p).encode()
        self.reject(change)

    def test_negative_vertex_metric(self):
        self.reject(lambda v:v[1]['vertex_grams'][-1]['diagonal'][0].__setitem__('coefficient',['-1']))

    def test_incomplete_half_braiding(self):
        self.reject(lambda v:v[2]['objects'][1]['half_braiding'].pop())

    def test_invertible_but_incoherent_half_braiding(self):
        self.reject(lambda v:v[2]['objects'][1]['half_braiding'][-1].__setitem__('matrix',[[[['2'],[]]]]))

    def test_distinct_labels_do_not_prove_distinct_simple_objects(self):
        def change(v):v[2]['objects'][1]['half_braiding']=deepcopy(v[2]['objects'][0]['half_braiding'])
        self.reject(change)

    def test_missing_ordered_pair(self):self.reject(lambda v:v[3].pop())

    def test_zero_inclusion_is_not_complete(self):
        self.reject(lambda v:v[3][-1]['spaces'][0].__setitem__('basis',[[]]))

    def test_supplied_window_not_generated_by_centre(self):
        self.reject(lambda v:v[4]['F'][-1].__setitem__('matrix',[[['2']]]))

    def test_false_R_coordinate(self):
        self.reject(lambda v:v[4]['R'][-1].__setitem__('matrix',[[['2']]]))

    def test_insufficient_generators(self):
        self.reject(lambda v:v[2].__setitem__('parent_generators',['1']))

    def test_boolean_half_braiding_index_is_not_an_integer_coordinate(self):
        self.reject(lambda v:v[2]['objects'][0]['half_braiding'][0]['rows'][0].__setitem__(2,True))

    def test_boolean_inclusion_index_is_not_an_integer_coordinate(self):
        self.reject(lambda v:v[3][0]['spaces'][0]['variables'][0].__setitem__(1,False))

    def test_quadratic_quotient_never_inverts_a_zero_divisor(self):
        k=QuadraticCoordinates(2,['1']);v=k.decode([[],['1']]);z=k.one-v
        self.assertFalse(k.mul(k.one+v,z))
        with self.assertRaises(UndecidedArithmetic):k.inv(z)
        self.assertEqual(k.mul(k.inv(k.one+2*k.one+v),k.one+2*k.one+v),k.one)

    def test_quadratic_products_match_the_defining_polynomial(self):
        k=QuadraticCoordinates(8,['2']);w=k.w
        for a,b,c,d in product((k.zero,k.one,w),repeat=4):
            actual=k.mul(k.element(a,b),k.element(c,d))
            expected=k.element(k._base_mul(a,c)+k._base_mul(k.delta,k._base_mul(b,d)),
                               k._base_mul(a,d)+k._base_mul(b,c))
            self.assertEqual(actual,expected)

    def test_nonorthonormal_fusion_gauge_is_transported(self):
        raw,metric,data,pairs,window=toric()
        # Scale one inclusion, then independently use the pointed coboundary
        # F=u_bc*u_a,bc/(u_ab*u_ab,c), R=chi_b(a)*u_ab/u_ba.
        from fractions import Fraction
        def u(a,b):return 2 if (a,b)==(1,2) else 1
        for pair in pairs:pair['spaces'][0]['basis'][0][0][1][0]=[str(u(pair['a'],pair['b']))]
        for block in window['F']:
            a,b,c,d=block['objects'];block['matrix']=[[[str(Fraction(u(b,c)*u(a,b^c),u(a,b)*u(a^b,c)))]]]
        for block in window['R']:
            a,b,c=block['objects'];block['matrix']=[[[str(Fraction((-1 if a//2 and b%2 else 1)*u(a,b),u(b,a)))]]]
        centre.verify(raw,metric,data,pairs,window)

    def test_parent_tokens_do_not_establish_computing_capability(self):
        raw,metric,data,pairs,window=toric()
        data.update(parent_verified=True,unitary=True,universal=True)
        result=centre_braid.verify(raw,metric,data,pairs,window,{'parent_verified':True},prime=241,root=2).document
        self.assertEqual(result['status'],'unresolved')
        self.assertEqual(result['category_universality'],'unresolved')


if __name__=='__main__':unittest.main()
