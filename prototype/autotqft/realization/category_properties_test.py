"""Original property evidence across task, candidate and interpretation."""

from copy import deepcopy
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from autotqft.evidence import category_properties as PROPERTY, category_record as RECORD
from autotqft.realization import category_input, lattice_task, study_handoff, tqft_interpretation
from autotqft.verification import tqft as MATH
from autotqft.verification.category_test import c2, check
from autotqft.verification.properties_test import semion, gauged_c3, identity_gram


class PropertyConsumerTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temporary = tempfile.TemporaryDirectory(prefix="autotqft-property-consumers-")
        cls.addClassCleanup(cls.temporary.cleanup)
        cls.root = Path(cls.temporary.name)
        cls.cases = {}
        fermion = c2()
        fermion['R']['x|x|1'] = {'rat': [-1, 1]}
        for name, spec, braided in [('nf', c2(braided=False), False),
                                    ('semion', semion(), True), ('fermion', fermion, True)]:
            root = cls.root / name
            root.mkdir()
            record = check(spec, braided=braided)
            if record.outcome != 'PROVED':
                raise AssertionError(record.body)
            RECORD.retain(record, root / RECORD.FILE)
            properties = PROPERTY.assess(root)
            cls.cases[name] = root, properties

    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="autotqft-property-task-")
        self.addCleanup(temporary.cleanup)
        self.work = Path(temporary.name)
        self.brief = self.work / 'brief.md'
        self.brief.write_text('Inspect the original input; do not infer lattice physics from category tags.')

    def test_unknown_nf_and_plain_export_preserve_original_general_input(self):
        root, record = self.cases['nf']
        before = (root / RECORD.FILE).read_bytes()
        plain = category_input.export_category_input(root)
        with patch('subprocess.Popen', side_effect=AssertionError('read started algebra')), \
                patch.object(MATH, 'derive_pointed', side_effect=AssertionError('implicit profile')):
            exported = category_input.export_category_input(root, properties=record)
            self.assertEqual(exported['mathematical_properties']['tags'], ['FC'])
            self.assertTrue(all(p['value'] is None for p in
                                exported['mathematical_properties']['properties'].values()))
            lattice_task.prepare_lattice_task(self.work / 'task', category_root=root, brief=self.brief,
                                              category_properties=record.raw)
            _, resources, _ = lattice_task.read_task(self.work / 'task')
            self.assertNotIn('interpretation.json', resources)
            self.assertEqual(resources['retained-category_properties.json'], record.raw)
            self.assertEqual(category_input.export_category_input(root), plain)
            result = tqft_interpretation.interpret_category_input(exported,
                properties=record, profile=MATH.POINTED_PROFILE)
            self.assertEqual(result['status'], 'unsupported')
        self.assertEqual((root / RECORD.FILE).read_bytes(), before)

    def test_bosonic_and_fermionic_paths_reuse_center_without_extra_predictions(self):
        for name, profile in [('semion', MATH.POINTED_PROFILE), ('fermion', MATH.FERMIONIC_POINTED_PROFILE)]:
            with self.subTest(name=name):
                root, record = self.cases[name]
                plain = tqft_interpretation.interpret_retained_category(root, profile=profile)
                with patch.object(category_input, 'braiding_transparency',
                                  side_effect=AssertionError('repeated center')), \
                        patch('subprocess.Popen', side_effect=AssertionError('native classification')):
                    view = category_input.export_category_input(root, properties=record)
                    result = tqft_interpretation.interpret_category_input(view, profile=profile, properties=record)
                self.assertEqual(result['status'], 'interpreted')
                self.assertEqual(result['derived_data'], plain['derived_data'])
                self.assertEqual(result['limitations'], plain['limitations'])
                self.assertEqual(result['property_evidence'], record.reference)
                self.assertEqual(result['checks']['reused_property_predicates'], ['transparency'])
                self.assertNotIn('UMTC', view['mathematical_properties']['tags'])

    def test_cross_parent_and_changed_display_never_authorize_reuse(self):
        root, record = self.cases['semion']
        with self.assertRaisesRegex(ValueError, 'different original'):
            category_input.export_category_input(self.cases['fermion'][0], properties=record)
        category = category_input.export_category_input(root, properties=record)
        with self.assertRaisesRegex(ValueError, 'original property record'):
            tqft_interpretation.interpret_category_input(category, profile=MATH.POINTED_PROFILE)
        category['mathematical_properties']['tags'].append('UMTC')
        with self.assertRaisesRegex(ValueError, 'differs'):
            tqft_interpretation.interpret_category_input(category, profile=MATH.POINTED_PROFILE, properties=record)
        with self.assertRaisesRegex(ValueError, 'differs'):
            category_input.check_category_input(category, category_input.export_category_input(root, properties=record))
        with self.assertRaisesRegex(TypeError, 'PropertyRecord'):
            category_input.export_category_input(root, properties=record.document)

    def test_original_crosses_worker_candidate_and_cold_reopen(self):
        from autotqft.dshworker import Worker
        from autotqft.lattice import materials
        root, record = self.cases['semion']
        original = (root / RECORD.FILE).read_bytes()
        task, run = self.work / 'task', self.work / 'run'
        lattice_task.prepare_lattice_task(task, category_root=root, brief=self.brief,
                                          category_properties=record.raw)
        _, inputs, _ = lattice_task.read_task(task)
        worker = Worker(run, 'lattice-proposal', task)
        self.addCleanup(worker.close)
        call = lambda verb, **kwargs: worker.dispatch('lattice-proposal.' + verb, kwargs)
        self.assertEqual(call('read', resource='inputs/retained-category_properties.json')['text'].encode(), record.raw)
        example = Path(__file__).resolve().parents[3] / 'harness/contracts/examples/lattice-v2/binary-cell.json'
        call('write', name='model.json', text=example.read_text())
        call('write', name='source.md', text='Density-model transport control; no realization claim.')
        call('propose', model='model.json', source='source.md', assembly_notes=['Original property transport only.'])
        worker.checkpoint()
        with patch.object(category_input, 'braiding_transparency', side_effect=AssertionError('repeated center')), \
                patch('subprocess.Popen', side_effect=AssertionError('rechecked category')):
            selected = study_handoff.reopen_proposal(run, 'r0001', root)
        self.assertEqual(selected['context']['retained-category_properties.json'][1], record.raw)
        self.assertEqual(json.loads(selected['context']['category.json'][1]), json.loads(inputs['category.json']))
        inherited = lattice_task.inherited_context(selected['context'])
        self.assertEqual(materials.data(inherited['retained-category_properties.json'][1]), record.raw)
        current = category_input.export_category_input(root, properties=record)
        self.assertEqual(category_input.check_category_input(json.loads(inputs['category.json']), current), [])
        resources = dict(inputs)
        resources['retained-category_properties.json'] = self.cases['fermion'][1].raw
        with self.assertRaisesRegex(ValueError, 'original record'):
            category_input.selected_properties(current, resources)
        self.assertEqual((root / RECORD.FILE).read_bytes(), original)


@unittest.skipUnless(os.environ.get('JULIA_BIN') and os.environ.get('JULIA_VERIFY_PROJECT'),
                     'native runtime not configured')
class NativePropertyConsumerTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temporary = tempfile.TemporaryDirectory(prefix="autotqft-native-property-consumers-")
        cls.addClassCleanup(cls.temporary.cleanup)
        cls.root = Path(cls.temporary.name)
        spec = semion()
        spec['indexing'] = 'multiplicity@v2'
        for table, suffix in [('F', '|1|1|1|1'), ('R', '|1|1')]:
            spec[table] = {k + suffix: v for k,v in spec[table].items()}
        original = check(spec)
        if original.outcome != 'PROVED':
            raise AssertionError(original.body)
        RECORD.retain(original, cls.root / RECORD.FILE)
        cls.witness = {'gram': identity_gram(spec), 'twists': {'1': {'rat': [1,1]}, 'x': semion()['R']['x|x|1']}}
        cls.record = PROPERTY.assess(cls.root, seconds=90, **cls.witness)

    def test_native_same_structure_skips_original_predicates_but_checks_modular_data(self):
        events = []
        ordinary = tqft_interpretation.interpret_retained_category(self.root, profile=MATH.MATRIX_PROFILE,
            witness={'complete_presentation_reference': self.record.document['presentation_reference'], **self.witness},
            seconds=90)
        reused = tqft_interpretation.interpret_retained_category(self.root, properties=self.record,
            profile=MATH.MATRIX_PROFILE, seconds=90, progress=events.append)
        self.assertEqual(reused['status'], 'interpreted', reused)
        self.assertEqual(reused['derived_data'], ordinary['derived_data'])
        self.assertTrue(reused['checks']['structure_predicates_reused'])
        self.assertTrue(reused['checks']['transparency_reused'])
        self.assertFalse(reused['checks']['coherence_reverified'])
        phases = json.dumps(events)
        self.assertIn('UNITARY_MODULAR_RELATIONS', phases)
        self.assertIn('UNITARY_MODULAR_VERLINDE', phases)
        self.assertNotIn('UNITARY_MODULAR_CENTER', phases)
        self.assertNotIn('UNITARY_WITNESS', phases)
        self.assertNotIn('PIVOTAL', phases)

    def test_original_coordinate_witness_uses_exact_parent_embedding(self):
        for root_index in (1, 2):
            with self.subTest(root_index=root_index):
                spec = deepcopy(category_input.export_category_input(self.root)['complete_presentation'])
                generator = dict(coeffs=[1, 0, 1], root_order='real_imag_lex_exact@v1',
                                 root_index=root_index)
                spec['coefficient_field'] = generator
                spec['F']['x|x|x|x|1|1|1|1|1|1'] = {'coordinates': [[-1, 1]]}
                spec['R']['x|x|1|1|1'] = {'coordinates': [[0, 1], [1, 1]]}
                root = self.root / f'field-{root_index}'
                root.mkdir()
                original = check(spec)
                self.assertEqual(original.outcome, 'PROVED', original.body)
                RECORD.retain(original, root / RECORD.FILE)
                witness = {'gram': {key: [[{'coordinates': [[1, 1]]}]]
                                    for key in identity_gram(spec)},
                           'twists': {'1': {'coordinates': [[1, 1]]},
                                      'x': {'coordinates': [[0, 1], [1, 1]]}}}
                record = PROPERTY.assess(root, seconds=90, **witness)
                self.assertTrue(all(result['outcome'] == 'PROVED'
                                    for result in record.document['checks'].values()),
                                record.document)
                before = (root / RECORD.FILE).read_bytes(), record.raw
                subject = record.document['presentation_reference']
                ordinary = tqft_interpretation.interpret_retained_category(root,
                    profile=MATH.MATRIX_PROFILE, seconds=90,
                    witness={'complete_presentation_reference': subject,
                             'gram': identity_gram(spec),
                             'twists': {'1': {'rat': [1, 1]}, 'x': generator}})
                self.assertEqual(ordinary['status'], 'interpreted', ordinary)
                reused = tqft_interpretation.interpret_retained_category(root, properties=record,
                    profile=MATH.MATRIX_PROFILE, seconds=90)
                self.assertEqual(reused['status'], 'interpreted', reused)
                self.assertEqual(reused['derived_data'], ordinary['derived_data'])
                self.assertTrue(reused['checks']['structure_predicates_reused'])
                self.assertEqual(reused['property_evidence'], record.reference)
                explicit = tqft_interpretation.interpret_retained_category(root,
                    profile=MATH.MATRIX_PROFILE, seconds=90,
                    witness={'complete_presentation_reference': subject, **witness})
                self.assertEqual(explicit['status'], 'interpreted', explicit)
                self.assertEqual(explicit['derived_data'], ordinary['derived_data'])
                self.assertNotIn('structure_predicates_reused', explicit['checks'])
                wrong = deepcopy(witness)
                wrong['twists']['x']['coordinates'][1] = [-1, 1]
                rejected = tqft_interpretation.interpret_retained_category(root, properties=record,
                    profile=MATH.MATRIX_PROFILE, seconds=90,
                    witness={'complete_presentation_reference': subject, **wrong})
                self.assertEqual(rejected['status'], 'inapplicable', rejected)
                self.assertEqual(rejected['diagnostics']['native_outcome'], 'DISPROVED')
                self.assertIsNone(rejected['derived_data'])
                self.assertEqual(((root / RECORD.FILE).read_bytes(), record.raw), before)

    def test_coordinate_witness_without_parent_field_does_not_borrow_a_proof(self):
        wrong = deepcopy(self.witness)
        wrong['twists']['x'] = {'coordinates': [[0, 1], [1, 1]]}
        result = tqft_interpretation.interpret_retained_category(self.root, properties=self.record,
            profile=MATH.MATRIX_PROFILE, seconds=90,
            witness={'complete_presentation_reference': self.record.document['presentation_reference'], **wrong})
        self.assertEqual(result['status'], 'inapplicable', result)
        self.assertEqual(result['diagnostics']['native_outcome'], 'INPUT_INVALID')
        self.assertIn('coefficient_field', result['reason'])
        self.assertIsNone(result['derived_data'])

    def test_same_parent_different_twists_require_their_own_check(self):
        wrong = deepcopy(self.witness)
        wrong['twists']['x']['root_index'] = 1
        wrong['complete_presentation_reference'] = self.record.document['presentation_reference']
        result = tqft_interpretation.interpret_retained_category(self.root, properties=self.record,
            profile=MATH.MATRIX_PROFILE, witness=wrong, seconds=90)
        self.assertEqual(result['status'], 'inapplicable', result)
        self.assertEqual(result['diagnostics']['native_outcome'], 'DISPROVED')
        self.assertIsNone(result['derived_data'])
        self.assertNotIn('structure_predicates_reused', result.get('checks', {}))

    def test_unknown_structure_does_not_prevent_explicit_matrix_interpretation(self):
        unknown = PROPERTY.assess(self.root)
        witness = {'complete_presentation_reference': unknown.document['presentation_reference'], **self.witness}
        result = tqft_interpretation.interpret_retained_category(self.root, properties=unknown,
            profile=MATH.MATRIX_PROFILE, witness=witness, seconds=90)
        self.assertEqual(result['status'], 'interpreted', result)
        self.assertNotIn('structure_predicates_reused', result['checks'])

    def test_scalar_profile_does_not_inherit_a_different_supplied_ribbon_child(self):
        twists = deepcopy(self.witness['twists'])
        twists['x']['root_index'] = 1
        record = PROPERTY.assess(self.root, gram=self.witness['gram'], twists=twists, seconds=90)
        category = category_input.export_category_input(self.root, properties=record)
        self.assertFalse(category['mathematical_properties']['properties']['unitary_ribbon']['value'])
        result = tqft_interpretation.interpret_category_input(category, properties=record,
                                                             profile=MATH.POINTED_PROFILE)
        self.assertEqual(result['status'], 'interpreted', result)
        self.assertEqual(result['derived_data']['twists'][1], self.witness['twists']['x'])
        self.assertEqual(result['checks']['reused_property_predicates'], ['metric', 'transparency'])

    def test_arbitrary_positive_gram_does_not_satisfy_scalar_identity_metric(self):
        spec, gram = gauged_c3()
        root = self.root / 'nonorthogonal'
        root.mkdir()
        record = check(spec)
        self.assertEqual(record.outcome, 'PROVED')
        RECORD.retain(record, root / RECORD.FILE)
        supplement = PROPERTY.assess(root, gram=gram, seconds=90)
        view = category_input.export_category_input(root, properties=supplement)
        self.assertTrue(view['mathematical_properties']['properties']['unitarizable']['value'])
        result = tqft_interpretation.interpret_category_input(view, properties=supplement, profile=MATH.POINTED_PROFILE)
        self.assertEqual(result['status'], 'inapplicable', result)
        self.assertIn('identity vertex metric', result['reason'])
        self.assertIsNone(result['derived_data'])


if __name__ == '__main__':
    unittest.main()
