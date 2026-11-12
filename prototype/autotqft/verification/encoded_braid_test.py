"""Exact controls for category-derived ambient actions and encoded proof rules."""
from copy import deepcopy
import gc
from itertools import product
import unittest
import weakref

from autotqft.backends.cyclotomic import Cyclotomic
from autotqft.search.braid_capability import invariant_gram
from autotqft.verification.braid_capability import checked_representation
from autotqft.verification.fusion_braid_paths import FusionData
from autotqft.verification.encoded_braid import verify


def fibonacci_data():
    k = Cyclotomic(10)
    labels = ['1','a']
    n = {(x,y,z):int((x=='1' and y==z) or (y=='1' and x==z) or (x==y=='a'))
         for x,y,z in product(labels,repeat=3)}
    phi = k.one+k.power(k.w,2)+k.power(k.w,-2)
    f = [[k.inv(phi),k.inv(phi)],[k.one,-k.inv(phi)]]
    data = {'conductor':10,'labels':labels,'unit':'1',
            'N':[[*key,value] for key,value in n.items() if value], 'F':[],'R':[]}
    for a,b,c,d in product(labels,repeat=4):
        left = [[e,0,0] for e in labels if n[a,b,e] and n[e,c,d]]
        right = [[e,0,0] for e in labels if n[b,c,e] and n[a,e,d]]
        if left:
            data['F'].append({'objects':[a,b,c,d],'left_basis':left,'right_basis':right,
                             'matrix':k.encode_matrix(f if a==b==c==d=='a' else k.eye(len(left)))})
    for a,b,c in product(labels,repeat=3):
        if n[a,b,c]:
            value = k.power(k.w,6 if c=='1' else 3) if a==b=='a' else k.one
            data['R'].append({'objects':[a,b,c],'matrix':[[k.encode(value)]]})
    return data


def tensor(k,a,b):
    return [[k.mul(a[i][j],b[s][t]) for j in range(len(a[0])) for t in range(len(b[0]))]
            for i in range(len(a)) for s in range(len(b))]


class FusionPathTest(unittest.TestCase):
    def setUp(self):
        self.data = fibonacci_data()
        self.cat = FusionData(self.data)

    def gram(self,total):
        cat,k = self.cat,self.cat.k
        phi = k.one+k.power(k.w,2)+k.power(k.w,-2)
        values = []
        for s in cat.paths(('a',)*6,total):
            exponent = sum(s[2*i-2]=='a' and s[2*i]=='1' for i in range(1,6))
            values.append(k.power(phi,exponent))
        return [[values[i] if i==j else k.zero for j in range(len(values))] for i in range(len(values))]

    def test_full_fibonacci_b6_actions_preserve_physical_metric_and_relations(self):
        cat,k = self.cat,self.cat.k
        for total,dimension in [('1',5),('a',8)]:
            self.assertEqual(len(cat.paths(('a',)*6,total)),dimension)
            generators = [cat.act(('a',)*6,total,bond,k.eye(dimension)) for bond in range(5)]
            raw = {'conductor':10,'generators':[k.encode_matrix(g) for g in generators],
                   'gram':k.encode_matrix(self.gram(total))}
            checked_representation(raw)
            # Compare thin application with full action on a nontrivial column.
            column = [[(i+1)*k.one] for i in range(dimension)]
            for bond,g in enumerate(generators):
                self.assertEqual(cat.act(('a',)*6,total,bond,column),k.mm(g,column))
                self.assertEqual(cat.act(('a',)*6,total,bond,cat.act(('a',)*6,total,bond,column),inverse=True),column)

    def test_fusion_tree_encoding_has_tensor_product_physical_metric(self):
        cat,k = self.cat,self.cat.k
        phi = k.one+k.power(k.w,2)+k.power(k.w,-2)
        q = [[phi,k.zero],[k.zero,k.one]]
        for total in ('1','a'):
            e,l = cat.full_code_maps('a','a',total)
            self.assertEqual(k.mm(l,e),k.eye(4))
            metric = self.gram(total)
            expected = k.scale(tensor(k,q,q),phi if total=='1' else k.one)
            self.assertEqual(k.mm(k.mm(k.adj(e),metric),e),expected)
            projector = k.mm(e,l)
            self.assertEqual(k.mm(k.adj(projector),metric),k.mm(metric,projector))

    def test_labels_do_not_encode_special_case_decisions(self):
        renamed = deepcopy(self.data)
        mapping = {'1':71,'a':903}
        renamed['unit']=71;renamed['labels']=[71,903]
        renamed['N']=[[mapping[a],mapping[b],mapping[c],n] for a,b,c,n in renamed['N']]
        for block in renamed['F']+renamed['R']:
            block['objects']=[mapping[x] for x in block['objects']]
            for key in ('left_basis','right_basis'):
                if key in block:
                    block[key]=[[mapping[e],mu,nu] for e,mu,nu in block[key]]
        other=FusionData(renamed);k=other.k
        self.assertEqual(other.act((903,)*6,71,2,k.eye(5)),self.cat.act(('a',)*6,'1',2,k.eye(5)))

    def test_missing_coordinate_is_not_a_trivial_associator(self):
        data=deepcopy(self.data)
        data['F']=[b for b in data['F'] if b['objects']!=['a']*4]
        with self.assertRaises(KeyError):
            FusionData(data).act(('a',)*6,'1',1,self.cat.k.eye(5))

    def test_boolean_index_is_not_an_exact_multiplicity_index(self):
        data=deepcopy(self.data)
        block=next(b for b in data['F'] if b['objects']==['a']*4)
        block['left_basis'][0][1]=False
        with self.assertRaisesRegex(ValueError,'exact integers'):
            FusionData(data).f('a','a','a','a')

    def test_path_caches_do_not_retain_completed_category_instances(self):
        cat=FusionData(self.data)
        cat.triple('a','a');cat.paths(('a',)*6,'1')
        reference=weakref.ref(cat)
        del cat
        gc.collect()
        self.assertIsNone(reference())

    def test_invariant_metric_is_solved_exactly_and_rechecked(self):
        k=self.cat.k
        _,gs=self.cat.triple('a','a')
        encoded=[k.encode_matrix(g) for g in gs]
        gram=invariant_gram(10,encoded)
        checked_representation({'conductor':10,'generators':encoded,'gram':gram})
        q=k.matrix(gram)
        self.assertEqual(k.trace(q),k.one)
        self.assertEqual(q[0][1],k.zero)

    def test_reducible_unitary_sector_needs_no_unique_form(self):
        k=self.cat.k
        g=[[k.w,k.zero],[k.zero,k.one]]
        gs=[k.encode_matrix(g)]*2
        q=invariant_gram(10,gs)
        checked_representation({'conductor':10,'generators':gs,'gram':q})
        self.assertEqual(k.matrix(q),k.scale(k.eye(2),k.one/2))

    def test_semantic_assertions_cannot_discharge_the_encoded_rule(self):
        for cert in ({'rule':'paired_su3_triple_register_v1','universal':True,'parent_verified':True},
                     {'rule':'known_theorem','proof':'The category is universally computational.'}):
            result=verify(self.data,cert,prime=101,root=1).document
            self.assertNotIn(result['status'],('proved','proved_conditional'))
            self.assertEqual(result['category_universality'],'unresolved')


if __name__=='__main__':
    unittest.main()
