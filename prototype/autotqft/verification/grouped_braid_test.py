"""Check finite grouping predicates separately from admission and gate density."""
from collections import Counter
from fractions import Fraction
from itertools import product
import json
import lzma
from pathlib import Path
import unittest
from unittest.mock import patch
from zipfile import ZipFile

from autotqft.backends.centre_coordinates import CentreCoordinates
from autotqft.backends.fusion_coordinates import FusionCoordinates
from autotqft.evidence.exact_json import loads_source_json
from autotqft.verification import category_braid, centre_braid, encoded_braid, fermion_encoding, grouped_braid
from autotqft.verification.braid_capability import CheckedCapability
from autotqft.verification.fusion_braid_paths import FusionData, FusionRules


DIRECTORY = Path(__file__).resolve().parents[3] / 'docs/reports/evidence/rank26-physics-2026-11-10'
PACKAGE = DIRECTORY / 'rank26-bosonic-fermionic-physics-certificate-20261111.zip'
FIXTURES = Path(__file__).resolve().parents[2] / 'fixtures/braid_capability'


class GroupedFibonacciTest(unittest.TestCase):
    def test_second_source_in_larger_parent(self):
        cat = FusionRules(loads_source_json((FIXTURES/'a1-level-3.json').read_bytes()))
        groups = grouped_braid.check_fibonacci(cat, '2')
        self.assertEqual(groups['block_charge'], '0')
        self.assertEqual(groups['ambient']['noninvertible_sources'], ['1', '2'])
        first, second = groups['sources']
        self.assertEqual(first['fixed_channel']['path'], ['1','2'])
        self.assertEqual(first['vacuum_pairs']['mobile_per_block'], 8)
        self.assertEqual(second['vacuum_pairs']['mobile_per_block'], 4)
        for row in groups['sources']:
            p = Fraction(*row['vacuum_pairs']['group_probability_lower_bound'])
            q = Fraction(*groups['vacuum_pairs']['given_groups_per_level_lower_bound'])
            self.assertEqual(Fraction(*row['vacuum_pairs']['one_trial_per_level_lower_bound']),p**4*q)
        with self.assertRaisesRegex(ValueError, 'square'):
            grouped_braid.check_fibonacci(cat, '1')

    def test_local_assessment_and_false_fibonacci_claim_cannot_trigger_extension(self):
        from types import SimpleNamespace
        raw = (FIXTURES/'a1-level-2.json').read_bytes()
        cert = {'rule':'braiding_only_from_complete_category','sectors':[]}
        props = {'properties':{'metric':{'outcome':'PROVED'}}, 'sectors':[], 'fibonacci_objects':[]}
        with patch.object(category_braid.CATEGORY,'verify',return_value=SimpleNamespace(outcome='PROVED',checks=[])), \
             patch.object(category_braid.NATIVE,'derive',return_value=props), \
             patch.object(category_braid,'braiding_transparency',return_value={'transparent_simple_objects':['0']}), \
             patch.object(grouped_braid,'check_fibonacci',side_effect=AssertionError('unproved encoding')):
            for rule,status in [(None,'assessed'), ('fibonacci_subcategory','rejected_certificate')]:
                result = category_braid.verify(raw, {'sectors':[],'max_conductor':48},
                    dict(cert,global_rule=rule,anyon='1'),grouped_encodings=True).document
                self.assertEqual(result['status'],status)
                self.assertNotIn('grouped_encodings',result)


class GroupedEncodingTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Read only proposed coordinates and operation requests. No stored verdict.
        with ZipFile(PACKAGE) as z:
            cls.data = loads_source_json(z.read('input/encoded.json'))
            cls.physics = loads_source_json(z.read('physics.json'))
        cls.structure = cls.physics['fermionic_structure']
        cls.cat = FusionData(cls.data['category'])
        cls.groups = grouped_braid.check(cls.cat, 5, 22, structure=cls.structure)
        cls.rows = {r['source']: r for r in cls.groups['sources']}

    def test_recompute_centralizer_from_compact_coordinates(self):
        # Actual physical predicates, conditional on global category admission.
        with ZipFile(PACKAGE) as z:
            def load(name):
                return loads_source_json(lzma.decompress(z.read(name)))
            data = load('input/centre.json.xz')
            parent = FusionCoordinates(load('input/parent.spec.json.xz'),data['conductor'])
            names = sorted(n for n in z.namelist() if n.startswith('input/pairs/') and n.endswith('.json.xz'))
            compact = CentreCoordinates(parent, data, (row for name in names for row in load(name)))
        self.assertEqual({k:n for k,n in self.cat.N.items() if n},
                         {k:n for k,n in compact.N.items() if n})
        structure = fermion_encoding.check_structure(compact, self.structure)
        cert = self.data['certificate']
        binding = fermion_encoding.check_encoding(self.data['category'], cert, structure,
                                                 self.physics['fermionic_encoding'])
        self.assertEqual(binding['total_parity'], 'even')
        self.assertEqual(self.groups, grouped_braid.check(self.cat, cert['anyon'], cert['code_charge'],
                                                          structure=structure))

    def test_cover_both_sectors_including_multiplicity(self):
        self.assertEqual(self.groups['invertible_types'], [7, 30])
        for name, counts, groups in [('ambient', {1:1, 2:16, 3:3, 4:4}, {1:4, 2:20}),
                                    ('fermionic', {1:1, 2:10, 3:3}, {1:4, 2:10})]:
            sector = self.groups[name]
            sources = sector['noninvertible_sources']
            for key, expected in [('fixed_channel', counts), ('vacuum_pairs', groups)]:
                self.assertEqual(sector[key], {'checked': sum(expected.values()), 'unresolved': []})
                self.assertEqual(Counter(self.rows[r][key]['copies'] for r in sources), expected)
        self.assertEqual(self.rows[22]['fixed_channel']['path'], [22, 5])
        self.assertEqual(self.rows[6]['fixed_channel']['multiplicity'], 2)
        self.assertEqual(self.rows[6]['vacuum_pairs']['accepted_multiplicity'], 4)
        self.assertEqual(self.rows[26]['fixed_channel']['multiplicity'], 129)
        self.assertEqual(self.rows[26]['vacuum_pairs']['group_multiplicities'], [[31, 1]])

    def test_independent_full_tensor_powers_and_vertices(self):
        # Multiply every power, including paths returning to a visited vertex.
        n = self.cat.n
        for r, row in self.rows.items():
            split, pairs = row['fixed_channel'], row['vacuum_pairs']
            readout = self.groups['vacuum_pairs']['readouts'][pairs['readout_index']]
            layer = {self.cat.unit: 1}
            prev = self.cat.unit
            for k, y in enumerate(split['path'], 1):
                self.assertGreater(n(prev, r, y), 0)
                prev = y
                layer = {z:sum(count*n(x,r,z) for x,count in layer.items()) for z in self.cat.labels}
                self.assertEqual(layer[5], 0 if k < split['copies'] else split['multiplicity'])
                if k <= pairs['copies']:
                    self.assertEqual(sum(layer[t] for t in readout['group_readout']),
                                     0 if k < pairs['copies'] else pairs['accepted_multiplicity'])
            self.assertEqual(prev, 5)
            self.assertEqual(len(split['path']), split['copies'])
            expected = (self.structure['sector_labels'] if r in self.structure['sector_labels']
                        else list(self.cat.labels))
            self.assertEqual(row['generated_types'], expected)

    def test_positive_probability_bounds_include_all_three_groups(self):
        cond = Fraction(*self.groups['vacuum_pairs']['given_groups_per_level_lower_bound'])
        # Exact value for a specified logical level given the three groups
        # is 17 - 12 sqrt(2). Use a rational comparison.
        self.assertLess(Fraction(29,1000), cond)
        self.assertGreater(17-cond, 0)
        self.assertGreaterEqual((17-cond)**2, 288)
        for row in self.rows.values():
            pairs = row['vacuum_pairs']
            p = Fraction(*pairs['group_probability_lower_bound'])
            self.assertLess(Fraction(1,40), p)
            self.assertLessEqual(p, 1)
            self.assertEqual(Fraction(*pairs['one_trial_per_level_lower_bound']), p**3 * cond)

    def test_distinct_intermediates_can_still_be_indistinguishable(self):
        # A measurement of charge modulo h merges two of these labels.
        result = grouped_braid._readout(self.cat, 5, 22, [21,46,45],
                                        grouped_braid._partners(self.cat,self.structure), False)
        self.assertEqual(result['status'],'unresolved')
        self.assertIn('overlap', result['reason'])

    def test_all_hidden_attachments_and_dual_orientation(self):
        forward, dual = self.groups['vacuum_pairs']['readouts']
        self.assertEqual(forward['measure_pair'], [1, 2])
        self.assertEqual(dual['measure_pair'], [2, 3])
        self.assertEqual(self.rows[8]['vacuum_pairs']['readout_index'], 1)
        for model in (forward, dual):
            paths = model['hidden_paths']
            self.assertEqual({tuple(p['groups']) for p in paths},
                             set(product(model['group_readout'], repeat=3)))
            self.assertEqual(Counter(p['total'] for p in paths), {22:4, 49:4})
            for p in paths:
                for e, orbit in zip(p['intermediates'], model['logical_readout']):
                    self.assertIn(e, orbit)

    def test_no_implicit_fermion_or_shortcut(self):
        exact = grouped_braid.check(self.cat, 5, 22)
        self.assertNotIn('fermionic', exact)
        self.assertEqual(exact['vacuum_pairs']['charge_resolution'], 'exact')
        row = next(x for x in exact['sources'] if x['source']==26)
        self.assertEqual(row['vacuum_pairs']['copies'], 4)

    def test_wrong_parity_or_unseen_channel_invalidates_that_readout(self):
        for key in [(5, 5, 21), (21, 5, 49), (31, 31, 21), (8, 20, 49)]:
            cat = FusionData(self.data['category'])
            cat.N[key] = cat.n(*key)+1
            if key == (5, 5, 21):
                with self.assertRaises(ValueError):
                    grouped_braid.check(cat, 5, 22, structure=self.structure)
                continue
            grouped = grouped_braid.check(cat, 5, 22, structure=self.structure)
            index = int(key[0]==8)
            self.assertEqual(grouped['vacuum_pairs']['readouts'][index]['status'], 'unresolved')

    def test_opaque_labels_and_identity_not_first(self):
        labels = self.cat.labels
        rename = {x:f'x{len(labels)-i}' for i,x in enumerate(labels)}
        renamed = FusionData(dict(conductor=24, labels=list(rename.values()), unit=rename[7],
                                  F=[], R=[], N=[[rename[x],rename[y],rename[z],n]
                                               for (x,y,z),n in self.cat.N.items()]))
        result = grouped_braid.check(renamed, rename[5], rename[22], structure={
            'fermion':rename[30], 'sector_labels':[rename[x] for x in self.structure['sector_labels']]})
        for entry in self.rows.values():
            new = next(r for r in result['sources'] if r['source']==rename[entry['source']])
            self.assertEqual(new['fixed_channel']['path'], [rename[x] for x in entry['fixed_channel']['path']])
            self.assertEqual(new['vacuum_pairs']['mobile_per_block'],entry['vacuum_pairs']['mobile_per_block'])

    def test_unreachable_source_is_not_a_nonuniversality_claim(self):
        # Product of two copies of the S3 representation ring. This checks N
        # only. No dense image is assumed or inferred for this example.
        def rules(x, y):
            if x == y == 2:
                return [0,1,2]
            return [2 if 2 in (x,y) else x^y]
        labels = list(product(range(3), repeat=2))
        def label(x,y):
            return 3*x+y
        cat = FusionData(dict(conductor=6, labels=list(range(9)), unit=0, F=[], R=[],
            N=[[label(a,b),label(x,y),label(i,j),1] for a,b in labels for x,y in labels
               for i in rules(a,x) for j in rules(b,y)]))
        groups = grouped_braid.check(cat, 6, 6)
        for key in ('fixed_channel','vacuum_pairs'):
            self.assertIn(2, groups['ambient'][key]['unresolved'])
        self.assertNotIn('status', groups)
        self.assertNotIn('category_universality', groups)

    def test_incomplete_duals_and_centralizer_fail_closed(self):
        cat = FusionData(self.data['category'])
        cat.N[5,8,7] = 2
        with self.assertRaisesRegex(ValueError, 'vacuum-pair'):
            grouped_braid.check(cat, 5, 22)
        with self.assertRaisesRegex(ValueError, 'fermion'):
            grouped_braid.check(self.cat, 5, 22, structure={**self.structure,'fermion':7})
        with self.assertRaisesRegex(ValueError, 'fermion'):
            grouped_braid.check(self.cat, 5, 22, structure={**self.structure,'sector_labels':[7,30]})

    def test_saved_success_never_promotes_a_failed_register_check(self):
        window = self.data['category']
        spoof = {'status':'proved','rule':'invented','grouped_encodings':self.groups}
        result = encoded_braid.verify(window,spoof,prime=241,root=2,grouped_encodings=True).document
        self.assertEqual(result['category_universality'], 'unresolved')
        self.assertNotIn('grouped_encodings', result)
        with patch.object(centre_braid.centre, 'verify', return_value={}):
            result = centre_braid.verify(None,{}, {}, [], window,spoof,
                                         prime=241,root=2,grouped_encodings=True).document
        self.assertNotIn('grouped_encodings', result)

    def test_joined_option_uses_admitted_structure_and_preserves_defaults(self):
        # Exercise dispatch only. Replace the slow *unchanged* proof kernels
        # in this unit test. No resulting verdict is used as scientific data.
        data, physics = self.data, self.physics
        args = (None, {}, {}, [], data['category'], data['certificate'])
        parent = dict(fermionic_structure=dict(self.structure,
            local_fermion_orbits=[[7,30],[5,31],[8,33],[6,32],[12,39],[20,45],[21,46],[22,49]]))
        register = CheckedCapability(json.dumps(dict(status='proved_conditional', unresolved_parent_premise='unit test',
            rank_bridges_discharged_under_parent_premise=[])).encode())
        with patch.object(centre_braid.centre,'verify',return_value=parent), \
             patch.object(encoded_braid,'verify',return_value=register):
            def run(**kw):
                return centre_braid.verify(*args, prime=241,root=2,physics=physics,**kw).document
            old = run()
            self.assertNotIn('grouped_encodings',old)
            new = run(grouped_encodings=True)
            self.assertIn('grouped_encodings',new,new.get('reason'))
            groups = new.pop('grouped_encodings')
            self.assertEqual(old, new)
            self.assertEqual(groups['fermionic']['vacuum_pairs']['checked'],14)
            self.assertEqual(groups['ambient']['fixed_channel']['checked'],24)
            self.assertNotIn('grouped_encodings',run(grouped_encodings={'status':'proved'}))


if __name__ == '__main__':
    unittest.main()
