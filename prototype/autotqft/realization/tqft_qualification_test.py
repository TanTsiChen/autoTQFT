"""Qualification receiving through actual tasks, continuation and finite comparison.

Native cases use original complete proofs. Tiny numerical transport controls do
not claim microscopic realization; operational nonresults alone are injected.
"""

from copy import deepcopy
import contextlib
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from autotqft.evidence import category_record as RECORD, tqft
from autotqft.verification.category_test import c2, check
from autotqft.verification.properties_test import semion
from autotqft.realization import lattice_task, research_loop, study_handoff
from autotqft.realization.tqft_qualification import read_bound_result, select_branch
from autotqft.realization.comparison_program import finite_quantity_comparison, selected_quantity_comparison
from autotqft.realization.research_question import validate_research
from autotqft.dshworker import Worker, WorkerRefused


class SuppliedInterpretationCompatibilityTest(unittest.TestCase):
    """Ordinary accepted metadata must not select an optional qualification."""

    scopes = ({'geometry': 'closed connected oriented surface'}, ['closed surface'],
              None, 'closed surface', 'fixed_NF', 'fixed_NF_and_given_braiding')

    @classmethod
    def setUpClass(cls):
        from autotqft.realization.category_input import export_category_input
        from autotqft.realization.tqft_interpretation import interpret_category_input
        from autotqft.verification.tqft import POINTED_PROFILE
        from autotqft.realization.legacy_study_test_support import Worker as TinyWorker, prepare_task

        temporary = tempfile.TemporaryDirectory(prefix='autotqft-supplied-scope-')
        cls.addClassCleanup(temporary.cleanup)
        cls.root = Path(temporary.name)
        cls.category = cls.root/'category'; cls.category.mkdir()
        RECORD.retain(check(semion(), braided=True), cls.category/RECORD.FILE)
        cls.prediction = interpret_category_input(export_category_input(cls.category), profile=POINTED_PROFILE)
        cls.brief = cls.root/'brief.md'
        cls.brief.write_text('Finite interface control; no microscopic phase claim.')
        cls.model = Path(__file__).resolve().parents[3]/'harness/contracts/examples/lattice-v2/binary-cell.json'
        prepare_task(cls.model, cls.root/'num-input', {'max_dimension': 256, 'max_cells': 8,
                                                    'max_runs': 1, 'quality_tolerance': 1e-9})
        numerical = TinyWorker(cls.root/'numerical', 'numerical-study', numerical_task=cls.root/'num-input')
        cls.addClassCleanup(numerical.close)
        numerical.dispatch('numerical-study.create_experiment', {'shape': [1, 1], 'reason': 'Complete tiny control.'})
        numerical.dispatch('numerical-study.run', {'experiment_id': 'p0001'})
        numerical.dispatch('numerical-study.analyze', {'observations': 'Complete tiny spectrum.',
            'limitations': 'No physical realization claim.', 'next_questions': 'None for this interface control.'})
        numerical.checkpoint()

    def comparison(self, prediction, resources=(), *, note=False):
        root = Path(tempfile.mkdtemp(dir=self.root))
        raw = json.dumps(prediction).encode()
        lattice_task.prepare_lattice_task(root/'task', category_root=self.category, brief=self.brief,
                                         interpretation=raw if note else None,
                                         resources=resources if note else [*resources, ('hypothesis.json', 'reference', raw)])
        author = Worker(root/'proposal', 'lattice-proposal', root/'task')
        self.addCleanup(author.close)
        if resources:
            self.check_interpretation_resources(author, 'lattice-proposal')
        author.dispatch('lattice-proposal.write', {'name': 'model.json', 'text': self.model.read_text()})
        author.dispatch('lattice-proposal.write', {'name': 'source.md', 'text': 'Tiny density-model transport control.'})
        author.dispatch('lattice-proposal.propose', {'model': 'model.json', 'source': 'source.md',
                                                  'assembly_notes': ['No topological realization claim.']})
        author.checkpoint()
        study_handoff.prepare_comparison_task(root/'base-comparison', proposal_run=root/'proposal', revision='r0001',
            category_root=self.category, numerical_run=self.root/'numerical')
        manifest, inputs, _ = lattice_task.read_task(root/'base-comparison', role='target_comparison')
        files = {e['name']: (e['kind'], inputs.selected(e['name'])) for e in manifest['files']}
        if not note:
            files['hypothesis.json'] = ('reference', raw)
        lattice_task.freeze_task(root/'cmp-input', role='target_comparison', files=files)
        worker = Worker(root/'comparison', 'target-comparison', comparison_task=root/'cmp-input')
        self.addCleanup(worker.close)
        if resources:
            self.check_interpretation_resources(worker, 'target-comparison')
        session = worker.comparison_session
        observation = 'inputs/'+session.index['numerical_resources']['runs/p0001/prefixes.json']['name']
        request = {'quantity': 'closed_surface_dimension', 'observation': observation,
                   'prediction': 'inputs/interpretation.json' if note else 'inputs/hypothesis.json'}
        self.assertEqual(bytes(session.resources[request['prediction']]), raw)
        return worker, request, raw

    def check_interpretation_resources(self, worker, program):
        response = worker.dispatch(program + '.describe', {})
        self.assertEqual(response['tqft_predictions'], {})
        response['tqft_predictions'].clear()
        with patch('autotqft.realization.tqft_qualification.loads_source_json',
                   side_effect=AssertionError('reparsed a bound input while paging')):
            for page in range(3):
                params = {'offset': page, 'count': 1} if program == 'lattice-proposal' else {}
                repeated = worker.dispatch(program + '.describe', params)
                self.assertEqual(repeated['tqft_predictions'], {})
        response = repeated
        for name in ('unbound', 'wrong-category', 'no-checks', 'assertion', 'malformed'):
            key = 'inputs/' + name + '.json'
            self.assertNotIn(key, response['tqft_predictions'])
            self.assertTrue(worker.dispatch(program + '.read', {'resource': key})['text'])
        for name, text in [('scope.md', 'My proposal'), ('note.json', '["text"]')]:
            key = 'inputs/' + name
            self.assertNotIn(key, response['tqft_predictions'])
            self.assertEqual(worker.dispatch(program + '.read', {'resource': key})['text'], text)

    def test_supplied_target_is_selected_without_a_category_or_interpreter(self):
        from autotqft.realization.study_handoff_test import comparison_args
        from autotqft.realization.research_scope import prepare
        root = Path(tempfile.mkdtemp(dir=self.root))
        target = {'target': 'Two-sector hypothesis', 'source': 'Independent finite comparison control',
                  'physical_scope': {'type': 'bosonic_unitary_modular'},
                  'predictions': {'closed_surface_ground_space': {'examples': [{'genus': 1, 'dimension': 2}]}}}
        path = root/'external.json'
        path.write_text(json.dumps(target))
        raw = path.read_bytes()
        with self.assertRaises(ValueError):
            validate_research({'question': 'Study the spectrum.', 'target_answers': 'not_supplied',
                'resources': {'note.json': {'kind': 'reference', 'text': raw.decode()}}}, for_research=True)
        with patch.object(lattice_task, 'read_category_input', side_effect=AssertionError('No category')), \
                patch.object(study_handoff, 'export_category_input', side_effect=AssertionError('No verifier')), \
                patch.object(tqft, 'qualify_checked', side_effect=AssertionError('No interpreter')):
            with self.assertRaisesRegex(ValueError, 'Category operations'):
                lattice_task.prepare_lattice_task(root/'invalid', target=path, brief=self.brief, qualify=True)
            with self.assertRaisesRegex(ValueError, 'Invalid or duplicate resource'):
                lattice_task.prepare_lattice_task(root/'shadow', target=path, brief=self.brief,
                    resources=[('category.json', 'reference', b'{}')])
            lattice_task.prepare_lattice_task(root/'task', target=path, brief=self.brief)
            prepare(root/'owner', lattice_task=root/'task')
            author = Worker(root/'proposal', 'lattice-proposal', root/'task')
            self.addCleanup(author.close)
            index = author.dispatch('lattice-proposal.describe', {})
            self.assertEqual(index['supplied_target']['fields'], ['closed_surface_ground_space'])
            self.assertEqual(index['tqft_predictions'], {})
            self.assertNotIn('inputs/category.json', author.lattice_session.resources)
            author.dispatch('lattice-proposal.write', {'name': 'model.json', 'text': self.model.read_text()})
            author.dispatch('lattice-proposal.write', {'name': 'source.md', 'text': 'Tiny transport control.'})
            author.dispatch('lattice-proposal.propose', {'model': 'model.json', 'source': 'source.md',
                                                       'assembly_notes': ['Finite test only.']})
            author.checkpoint()
            path.write_text(json.dumps({**target, 'target': 'Different subject'}))
            with self.assertRaisesRegex(ValueError, 'differs'):
                study_handoff.reopen_proposal(root/'proposal', 'r0001', path)
            path.unlink()
            study_handoff.prepare_comparison_task(root/'input', proposal_run=root/'proposal', revision='r0001',
                                                 numerical_run=self.root/'numerical')
            worker = Worker(root/'comparison', 'target-comparison', comparison_task=root/'input')
            self.addCleanup(worker.close)
            session = worker.comparison_session
            self.assertEqual(worker.dispatch('target-comparison.describe', {})['supplied_target'],
                             index['supplied_target'])
            self.assertEqual(session.resources['inputs/target.json'], raw)
            observation = 'inputs/'+session.index['numerical_resources']['runs/p0001/prefixes.json']['name']
            request = {'quantity': 'closed_surface_dimension', 'prediction': 'inputs/target.json',
                       'observation': observation}
            answer = worker.dispatch('target-comparison.compare_quantity', request)
            value = json.loads(session.resources[answer['resource']])
            self.assertEqual((value['predicted_dimension'], value['status']), (2, 'compared'))
            self.assertEqual(value['prediction_origin'], 'target')
            self.assertFalse(value['targets_selected_category'])
            with self.assertRaises(WorkerRefused):
                worker.dispatch('target-comparison.compare_quantity', {**request, 'qualification_branch': 'state_sum'})
            args = comparison_args(worker)
            args['comparisons'][0].update(target_resources=['inputs/target.json'],
                                           evidence_resources=[answer['resource']])
            worker.dispatch('target-comparison.assess', args)
            worker.checkpoint()
            study_handoff.prepare_feedback_task(root/'feedback', comparison_run=worker.run_root)
            _, inputs, _ = lattice_task.read_task(root/'feedback')
            self.assertEqual(inputs['target.json'], raw)
            self.assertNotIn('category.json', inputs)

    def test_qualitative_target_needs_no_placeholder_predictions(self):
        target = {'target': 'A candidate phase', 'source': 'Research brief',
                  'physical_scope': {'type': 'bosonic_unitary_modular'}, 'predictions': {}}
        raw = json.dumps(target).encode()
        self.assertEqual(lattice_task.supplied_target(raw), target)
        for quantity in ('closed_surface_dimension', 'tee_gamma', 'modular_data'):
            result = finite_quantity_comparison(quantity, target, {}, {})
            self.assertEqual(result['status'], 'prediction_unavailable')

    def test_supplied_spin_target_does_not_fill_other_sectors_or_parities(self):
        target = {'target': 'Conditional spin theory', 'source': 'An independently supplied even count',
                  'physical_scope': {'type': 'fermionic_super_modular'},
                  'predictions': {'torus_ground_space': {'genus': 1, 'spin_convention': '00 is NS-NS',
                      'sectors': {'00': {'dimensions': {'even': 2}}}}}}
        model = {'instance': {'shape': [2, 2], 'periodic': [True, True]}}
        for sector, parity in [('00', 'even'), ('00', 'odd'), ('00', 'total'), ('11', 'even')]:
            result = finite_quantity_comparison('closed_surface_dimension', target, {}, model,
                spin_surface={'sector': sector, 'parity': parity, 'physical_interpretation': 'NS test.'})
            if (sector, parity) == ('00', 'even'):
                self.assertEqual(result['predicted_dimension'], 2)
                self.assertEqual(result['status'], 'observation_unavailable')
            else:
                self.assertEqual(result['status'], 'prediction_unavailable')

    def test_general_profile_rejects_null_gram_before_native_computation(self):
        from autotqft.verification.tqft import GENERAL_PROFILE
        witness = {'complete_presentation_reference': self.prediction['complete_presentation_reference'],
                   'gram': None}
        with patch.object(tqft, 'qualify_checked', side_effect=AssertionError('Ignored Gram')), \
                self.assertRaisesRegex(ValueError, 'Gram witness'):
            lattice_task.prepare_lattice_task(self.root/'bad-task', category_root=self.category,
                brief=self.brief, interpretation_profile=GENERAL_PROFILE,
                interpretation_witness=json.dumps(witness).encode())

    def test_free_text_and_structured_interpretations_can_be_read_together(self):
        from autotqft.verification.tqft import GENERAL_PROFILE
        report = {**self.prediction, 'profile': GENERAL_PROFILE, 'status': 'unresolved',
                  'reason': 'No interpretation selected.', 'derived_data': None}
        note = {'profile': GENERAL_PROFILE, 'status': 'interpreted',
                'physical_scope': {'basis': 'simple_objects'},
                'derived_data': {'closed_surface_dimensions': [1, 500]}}
        def resource(name, data):
            return (name + '.json', 'physical_interpretation', json.dumps(data).encode())
        worker, request, _ = self.comparison(self.prediction, resources=[
            ('scope.md', 'physical_interpretation', b'My proposal'),
            ('note.json', 'physical_interpretation', b'["text"]'),
            resource('general', report), resource('unbound', note),
            resource('wrong-category', {**report, **note, 'retained_result_reference': {}}),
            resource('no-checks', {**report, **note, 'checks': {}}),
            resource('assertion', {**report, **note, 'checks': {'ribbon': {'outcome': 'PROVED'}}}),
            resource('malformed', {**report, 'status': []})], note=True)
        for name in ('no-checks', 'assertion', 'wrong-category', 'malformed', 'unbound'):
            with self.subTest(note=name), self.assertRaises(WorkerRefused):
                worker.dispatch('target-comparison.compare_quantity',
                                {**request, 'prediction': 'inputs/' + name + '.json'})
        self.assertEqual(worker.comparison_session.ledger['quantity_comparisons'], [])


    def test_general_task_records_one_calculation_and_one_result(self):
        from autotqft.verification import qualification
        from autotqft.verification.tqft import GENERAL_PROFILE
        from autotqft.verification.properties_test import identity_gram
        witness = json.dumps({'complete_presentation_reference': self.prediction['complete_presentation_reference'],
                              'gram': identity_gram(semion())}).encode()
        for options in ({}, {'interpretation_seconds': 2, 'qualification_seconds': 2},
                        {'interpretation_witness': witness}):
            task = Path(tempfile.mkdtemp(dir=self.root))/'task'
            with self.subTest(options=options), patch.object(qualification.julia_process,
                    'configured_julia_command', side_effect=TimeoutError('expired')) as launch:
                lattice_task.prepare_lattice_task(task, category_root=self.category, brief=self.brief,
                    interpretation_profile=GENERAL_PROFILE, qualify=True, allow_uninterpreted=True, **options)
                self.assertEqual(launch.call_count, 1)
                _, files, _ = lattice_task.read_task(task)
                self.assertNotIn('interpretation.json', files)
                report = json.loads(files['qualification.json'])
                self.assertEqual(report['physical']['status'], 'unresolved')
                self.assertIn('timed out', report['reason'])
                self.assertEqual('supplied_gram' in report, 'interpretation_witness' in options)
        with self.assertRaisesRegex(ValueError, 'one time allowance'):
            lattice_task.prepare_lattice_task(self.root/'conflict-task', category_root=self.category, brief=self.brief,
                interpretation_profile=GENERAL_PROFILE, qualify=True, interpretation_seconds=2,
                qualification_seconds=3)


    def test_supplied_reports_are_readable_notes_not_computed_predictions(self):
        with patch.object(tqft, 'qualify', side_effect=AssertionError('No computation requested')):
            for scope in self.scopes:
                with self.subTest(scope=scope):
                    prediction = {**deepcopy(self.prediction), 'scope': scope}
                    worker, request, raw = self.comparison(prediction, note=True)
                    self.assertEqual(bytes(worker.comparison_session.resources[request['prediction']]), raw)
                    self.assertEqual(worker.dispatch('target-comparison.describe', {})['tqft_predictions'], {})
                    with self.assertRaises(WorkerRefused):
                        worker.dispatch('target-comparison.compare_quantity', request)

    def test_parity_selection_does_not_extend_the_observed_spectrum(self):
        # Conditional input for this transport test. Only four levels were returned.
        prediction = {**self.prediction, 'physical_scope': {'type': 'fermionic_spin_torus'},
            'derived_data': {'genus': 1, 'spin_convention': '00=NS-NS', 'surface_assumptions': 'Torus',
                'sectors': {'00': {'dimensions': {'even': 6, 'odd': 0, 'total': 6}},
                            '11': {'dimensions': {'even': 2, 'odd': 7, 'total': 9}}}}}
        worker, request, _ = self.comparison(prediction)
        for sector, parity, q, status in (
                ('00', 'total', 6, 'prefix_not_returned'), ('00', 'even', 6, 'parity_unresolved'),
                ('00', 'odd', 0, 'zero_dimension_has_no_spectral_prefix'),
                ('11', 'odd', 7, 'parity_unresolved'), ('11', 'even', 2, 'parity_unresolved')):
            with self.subTest(sector=sector, parity=parity):
                surface = {'sector': sector, 'parity': parity, 'physical_interpretation': 'Test correspondence.'}
                answer = worker.dispatch('target-comparison.compare_quantity', {**request, 'spin_surface': surface})
                value = json.loads(worker.comparison_session.resources[answer['resource']])
                self.assertEqual(value['predicted_dimension'], q)
                self.assertEqual(value['hypothesis_analysis']['status'], status)
                self.assertEqual(value['status'], 'observation_unavailable')
                self.assertIsNone(value['hypothesis_analysis']['gap_interval_estimate'])

    def test_scope_metadata_preserves_all_three_quantity_results(self):
        import numpy as np
        from autotqft.realization import topological_observables as topo

        s = np.asarray([[1, 1], [1, -1]], dtype=np.complex128)/np.sqrt(2.)
        operation = np.diag(np.asarray([1, 1j], dtype=np.complex128)) @ s.conj().T
        modular = {'status': 'computed', 'request': {'kind': 'mapping_class', 'generator_product': 'U*S^-1'},
            'result': topo.modular_generator_candidates(topo.mapping_class_matrix(
                np.eye(2, dtype=np.complex128), operation), word='U*S^-1')}
        # A supplied S alone is useful without inventing twists or dimensions.
        partial = {'target': 'Semion', 'source': 'Known normalized S',
                   'physical_scope': {'type': 'bosonic_unitary_modular'},
                   'predictions': {k: self.prediction['derived_data'][k]
                                   for k in ('labels', 'vacuum_index', 'normalized_S')}}
        view = finite_quantity_comparison('modular_data', partial, modular, {}, correspondence={
            'target_indices': [0, 1], 's_direction': 'forward', 'twist_direction': 'forward',
            'reason': 'Declared reference frame.'})
        self.assertEqual(view['status'], 'compared')
        row = next(b for b in view['branches'] if b['status'] == 'compared_conditionally')
        self.assertLess(row['S']['max_entry_discrepancy'], 1e-10)
        self.assertIsNone(row['relative_twist']['predicted'])
        self.assertIsNone(row['quantum_dimensions']['predicted'])
        tee = {'status': 'computed', 'request': {'kind': 'tee'},
               'result': {'status': 'computed', 'states': [{'state_index': 0, 'gamma_estimate_nats': .3}]}}
        spectrum = {'prefixes': [{'q': 2, 'gap_assessment': {
                    'spectral_prefix_supported': True, 'gap_interval_estimate': [.1, .2]}}], 'candidate_q': []}
        model = {'instance': {'shape': [2, 2], 'periodic': [True, True]}}
        for quantity, observation in [('closed_surface_dimension', spectrum), ('tee_gamma', tee),
                                       ('modular_data', modular)]:
            options = ({'correspondence': {'target_indices': [0, 1], 's_direction': 'forward',
                         'twist_direction': 'forward', 'reason': 'Declared independent semion algebra control.'},
                        'tolerance': 1e-10} if quantity == 'modular_data' else {})
            expected = finite_quantity_comparison(quantity, self.prediction, observation, model, **options)
            self.assertEqual(expected['status'], 'compared')
            for scope in self.scopes:
                with self.subTest(quantity=quantity, scope=scope):
                    prediction = {**deepcopy(self.prediction), 'scope': scope}
                    original = deepcopy(prediction)
                    self.assertEqual(finite_quantity_comparison(quantity, prediction, observation, model, **options), expected)
                    self.assertEqual(prediction, original)

    def test_unavailable_interpretations_stay_nonresults_with_colliding_scope(self):
        for status in ['unsupported', 'inapplicable', 'unresolved']:
            for scope in self.scopes:
                with self.subTest(status=status, scope=scope):
                    prediction = {**deepcopy(self.prediction), 'status': status, 'derived_data': None, 'scope': scope}
                    worker, request, _ = self.comparison(prediction)
                    answer = worker.dispatch('target-comparison.compare_quantity', request)
                    result = json.loads(worker.comparison_session.resources[answer['resource']])
                    self.assertEqual(result['status'], 'prediction_unavailable')
                    self.assertEqual(result['prediction_status'], status)
                    self.assertNotIn('qualification_selection', result)

    def test_explicit_branch_does_not_upgrade_a_supplied_interpretation(self):
        for scope in self.scopes:
            with self.subTest(scope=scope):
                prediction = {**deepcopy(self.prediction), 'scope': scope}
                worker, request, _ = self.comparison(prediction)
                with self.assertRaises(WorkerRefused):
                    worker.dispatch('target-comparison.compare_quantity',
                                    {**request, 'qualification_branch': 'bosonic_modular'})
                with self.assertRaises(ValueError):
                    finite_quantity_comparison('closed_surface_dimension', prediction, {}, {},
                                               qualification_branch='bosonic_modular')
                self.assertEqual(worker.comparison_session.ledger['quantity_comparisons'], [])

    def test_selected_observation_path_accepts_schema_integral_float_index(self):
        worker, request, _ = self.comparison(self.prediction)
        root = worker.run_root.parent
        manifest, inputs, _ = lattice_task.read_task(root/'cmp-input', role='target_comparison')
        files = {e['name']: (e['kind'], inputs.selected(e['name'])) for e in manifest['files']}
        raw = b'{"values":[1.0],"scope":"Algebra transport control, not measured central charge."}'
        index = json.loads(inputs['handoff.json'])
        index['numerical_resources']['extractions/observables.json'] = {
            'name': 'extracted.json', 'extracted_paths': [['values', 0]], **lattice_task.binding(raw)}
        files['extracted.json'] = ('numerical_evidence', raw)
        files['handoff.json'] = ('reference', lattice_task.json_text(index).encode())
        lattice_task.freeze_task(root/'selected-input', role='target_comparison', files=files)
        selected = Worker(root/'selected-comparison', 'target-comparison', comparison_task=root/'selected-input')
        self.addCleanup(selected.close)
        request.update(quantity='chiral_central_charge', observation='inputs/extracted.json',
            correspondence={'meaning': 'congruence_mod_8', 'orientation': 'forward',
                            'physical_interpretation': 'Independent scalar selection control.'})
        records = []
        for position in (0, 0.):
            reply = selected.dispatch('target-comparison.compare_quantity',
                {**request, 'observation_path': ['values', position]})
            records.append(json.loads(selected.comparison_session.resources[reply['resource']]))
        self.assertEqual(records[0], records[1])
        for position in (.5, -1., True):
            with self.subTest(position=position), self.assertRaises(WorkerRefused):
                selected.dispatch('target-comparison.compare_quantity',
                    {**request, 'observation_path': ['values', position]})


class ComparisonArithmeticTest(unittest.TestCase):
    def test_measurement_and_analysis_select_observables_not_metadata(self):
        from autotqft.realization.comparison_program import _selected_observation
        matrix = {'real': [[1.]], 'imaginary': [[0.]]}
        candidate = {'status': 'computed_conditional', 'vacuum_column': 0, 'S': matrix}
        measured = {'status': 'computed', 'request': {'kind': 'mapping_class'},
                    'result': {'status': 'conditional_candidates', 'candidates': [candidate]}}
        analysis = {'modular_interpretations': [
            {'source_status': 'computed_conditional', 'S': matrix,
             'vacuum_column': 0, 'measurement': {'byte_count': 100}}]}
        for document, resource, path in (
                (measured, 'measurements/m0001.json', ['result', 'candidates', 0, 'S']),
                (analysis, 'analysis.json', ['modular_interpretations', 0, 'S'])):
            request = {'quantity': 'fermion_orbit_data', 'observation_paths': {'s': path}}
            self.assertEqual(_selected_observation(document, request, resource), {'s': matrix})
            for component in ('real', 'imag', 'imaginary'):
                with self.assertRaises(ValueError):
                    _selected_observation(document, {**request, 'observation_paths': {'s': path+[component]}}, resource)
            for bad in (path[:-1] + ['vacuum_column'], path[:-1] + ['measurement', 'byte_count'], path):
                with self.assertRaises(ValueError):
                    _selected_observation(document, {'quantity': 'chiral_central_charge',
                                                     'observation_path': bad}, resource)
        for resource in ('computation.json', 'source-computation.json', 'unknown.json',
                         'history/s0001/computation.json'):
            with self.assertRaises(ValueError):
                _selected_observation({'runs': [{'byte_count': 1280}]},
                    {'quantity': 'chiral_central_charge', 'observation_path': ['runs', 0, 'byte_count']},
                    resource, extracted_paths=[['runs', 0, 'byte_count']])
        measured['result']['candidates'][0]['status'] = 'finite_decomposition_only'
        with self.assertRaises(ValueError):
            _selected_observation(measured, {'quantity': 'fermion_orbit_data',
                'observation_paths': {'s': ['result', 'candidates', 0, 'S']}}, 'measurements/m0001.json')

    def test_extracted_observation_must_come_from_the_computed_result(self):
        from autotqft.realization.comparison_program import _selected_observation
        document = {'status': 'computed', 'request': {'q': 4},
                    'result': {'status': 'computed_conditional', 'spins': [.25]}}
        request = {'observation_path': ['result', 'spins']}
        for key in ('measurements/m0001.json', 'history/s0001/measurements/m0001.json'):
            self.assertEqual(_selected_observation(document, request, key), [.25])
            with self.assertRaises(ValueError):
                _selected_observation(document, {'observation_path': ['request', 'q']}, key)
            for failed in ({**document, 'status': 'unavailable'},
                           {**document, 'result': {**document['result'], 'status': 'failed_subspace_checks'}}):
                with self.assertRaises(ValueError):
                    _selected_observation(failed, request, key)

    def test_circular_discrepancy_matches_independent_nearest_lift_arithmetic(self):
        from fractions import Fraction
        import numpy as np
        rng = np.random.default_rng(669697)
        target = 7.
        prediction = {'status': 'interpreted', 'physical_scope': {'type': 'bosonic_unitary_modular'},
                      'derived_data': {'chiral_central_charge_mod_8': {'rat': [7, 1]}}}
        correspondence = {'meaning': 'congruence_mod_8', 'orientation': 'forward',
                          'physical_interpretation': 'Binary64 arithmetic control, not measured data.'}
        observations = [np.nextafter(-1., 0.), np.nextafter(-1., -np.inf),
                        0., 3., -5., np.nextafter(0., 1.), np.finfo(float).max, -np.finfo(float).max]
        observations += np.ldexp(rng.uniform(-1., 1., 256), rng.integers(-1073, 1024, 256)).tolist()
        for observed in observations:
            result = selected_quantity_comparison('chiral_central_charge', prediction, observed,
                                                 correspondence=correspondence, tolerance=1e-20)
            difference = Fraction(float(observed))-Fraction(target)
            nearest = (2*difference+8)//16
            self.assertEqual(result['max_entry_discrepancy'], abs(float(difference-8*nearest)))
        self.assertEqual(selected_quantity_comparison('chiral_central_charge', prediction,
            np.nextafter(-1., 0.), correspondence=correspondence)['max_entry_discrepancy'], 2**-53)

class PredictionViewAssessmentTest(unittest.TestCase):
    """Bookkeeping controls, not category data or microscopic evidence."""

    def assess_pair(self, values, originals, *, distinguish=True, extra_evidence=(), retained=False):
        from types import SimpleNamespace
        from autotqft.realization.comparison_program import assessment_facts
        from autotqft.realization.study_handoff_test import comparison_args
        keys = ['quantities/q0001.json', 'quantities/q0002.json']
        values = [{'prediction': {'resource': key}, **value} for key, value in zip(
            ('inputs/interpretation.json', 'inputs/alternative.json'), values)]
        resources = {key: json.dumps(value).encode() for key, value in zip(keys, values)}
        resources.update(originals)
        # Explicit subjects for these arithmetic controls. Filenames and
        # comparison summaries must never choose the target category.
        subject = {'retained_result_reference': {'control': 'target'},
                   'complete_presentation_reference': {'control': 'target-presentation'}}
        resources['inputs/category.json'] = json.dumps({
            'retained_result_reference': subject['retained_result_reference'],
            'construction_context': {'subject': subject['complete_presentation_reference']}}).encode()
        for name in ('inputs/interpretation.json', 'inputs/alternative.json'):
            prediction = json.loads(resources.get(name, b'{}'))
            prediction.update(subject if name.endswith('/interpretation.json') else {
                'retained_result_reference': {'control': 'alternative'},
                'complete_presentation_reference': {'control': 'alternative-presentation'}})
            resources[name] = json.dumps(prediction).encode()
        session = SimpleNamespace(index={'numerical_resources': {}, 'numerical': {}},
            resources=resources, kinds={'inputs/category.json': 'category',
                                        'one-measurement':'numerical_evidence', 'other-measurement':'numerical_evidence',
                                        'copied':'numerical_evidence', 'repeated-theory':'reference',
                                        'inputs/interpretation.json': 'topological_qualification',
                                        'inputs/alternative.json': 'reference'},
            ledger={'quantity_comparisons': [{'resource': key} for key in keys]})
        args = comparison_args()
        args['comparisons'][0].update(relation='compatible', evidence_resources=[keys[0]])
        args['comparisons'].append({**deepcopy(args['comparisons'][0]), 'relation': 'tension',
            'target_resources': ['inputs/alternative.json'], 'evidence_resources': [keys[1]]})
        for row, extra in zip(args['comparisons'], extra_evidence):
            row['evidence_resources'].extend(extra)
        args['summary']['assessment']['discrimination'] = 'DISTINGUISHES_TARGET_WITHIN_TESTED_SET'
        args['tested_alternatives'] = [{'hypothesis_resource': 'inputs/alternative.json',
                                       'comparison_indices': [1.0], 'result': 'disfavored'}]
        if not distinguish:
            args['summary']['assessment']['discrimination'] = 'NO_VALID_COMPARISON'
        if retained:
            from autotqft.realization.comparison_program import CITATION_KINDS, check_retained_discrimination
            args['tested_alternatives'][0]['hypothesis_resource'] = {'resource': 'inputs/alternative.json'}
            for row in args['comparisons']:
                for field in CITATION_KINDS:
                    row[field] = [{'resource': key} for key in row[field]]
            return check_retained_discrimination(args, dict(zip(keys, values)), session.kinds, resources)
        return assessment_facts(args, session)

    def test_discrimination_uses_congruences_selected_paths_and_availability(self):
        correspondence = {'meaning': 'congruence_mod_8', 'orientation': 'forward',
                          'physical_interpretation': 'Supplied algebra hypothesis only.'}
        for case in ('equal', 'congruent_lift', 'different', 'different_path', 'unavailable', 'modular_unavailable'):
            with self.subTest(case=case):
                values, originals = [], {}
                for ordinal, charge in enumerate((1, 9 if case == 'congruent_lift' else 2 if case == 'different' else 1)):
                    prediction = {'status': 'interpreted', 'physical_scope': {'type': 'bosonic_unitary_modular'},
                                  'derived_data': {'chiral_central_charge_mod_8': {'rat': [charge, 1]}}}
                    value = selected_quantity_comparison('chiral_central_charge', prediction, 1.,
                        correspondence=None if ordinal and case == 'unavailable' else correspondence)
                    if ordinal and case == 'modular_unavailable':
                        value = finite_quantity_comparison('modular_data', {'status': 'unresolved'}, {}, {})
                    source = 'inputs/alternative.json' if ordinal else 'inputs/interpretation.json'
                    originals[source] = json.dumps(prediction).encode()
                    value.update(prediction={'resource': source}, observation={'resource': 'inputs/observation.json'},
                                 request={'observation_path': ['values', int(bool(ordinal and case == 'different_path'))]})
                    values.append(value)
                if case == 'different':
                    self.assertEqual(self.assess_pair(values, originals)['target_comparison_indices'], [0])
                else:
                    with self.assertRaisesRegex(ValueError, 'Equal measured coarse'):
                        self.assess_pair(values, originals)
                with patch('autotqft.realization.comparison_program._selected_scalar_prediction',
                           side_effect=AssertionError('No discrimination identity requested')):
                    self.assess_pair(values, originals, distinguish=False)

    def test_central_charge_containment_uses_exact_oriented_predictions(self):
        def compare(first, second, extra_evidence=()):
            values, originals = [], {}
            for source, (meaning, charge, orientation) in zip(
                    ('inputs/interpretation.json', 'inputs/alternative.json'), (first, second)):
                field = {'congruence_mod_8': 'chiral_central_charge_mod_8',
                         'congruence_mod_half': 'chiral_central_charge_mod_half',
                         'absolute': 'absolute_chiral_central_charge'}[meaning]
                prediction = {'status': 'interpreted', 'derived_data': {field: {'rat': charge}}}
                value = selected_quantity_comparison('chiral_central_charge', prediction, 2.8,
                    correspondence={'meaning': meaning, 'orientation': orientation,
                                    'physical_interpretation': 'Common orientation on the measured path.'})
                self.assertEqual(value['status'], 'compared_conditionally')
                value.update(prediction={'resource': source}, observation={'resource': 'one-measurement'})
                originals[source] = json.dumps(prediction).encode()
                values.append(value)
            originals.update({'one-measurement': b'2.8', 'other-measurement': b'1.7',
                              'copied': b'2.8', 'repeated-theory': originals['inputs/alternative.json']})
            return self.assess_pair(values, originals, extra_evidence=extra_evidence)

        strong = ('congruence_mod_8', [14, 5], 'forward')
        weak = ('congruence_mod_half', [3, 10], 'forward')
        absolute = ('absolute', [14, 5], 'forward')
        for extra in (([], ['one-measurement']), (['one-measurement'], ['one-measurement']),
                      ([], ['inputs/alternative.json']), ([], ['one-measurement', 'inputs/alternative.json']),
                      ([], ['copied']), ([], ['repeated-theory']), ([], ['other-measurement'])):
            with self.subTest(extra=extra), self.assertRaisesRegex(ValueError, 'Equal measured coarse'):
                compare(strong, weak, extra)
        for target, alternative in ((strong, weak), (absolute, strong), (absolute, weak),
                                    (strong, ('congruence_mod_half', [1, 5], 'reversed'))):
            with self.subTest(target=target, alternative=alternative), self.assertRaisesRegex(
                    ValueError, 'Equal measured coarse'):
                compare(target, alternative)
        # Containment only runs from the stronger constraint to the weaker.
        for target, alternative in ((weak, strong), (strong, absolute),
                                    (strong, ('congruence_mod_half', [1, 5], 'forward'))):
            self.assertEqual(compare(target, alternative)['target_comparison_indices'], [0])

    def test_spin_residues_imply_weaker_constraints_in_measured_order(self):
        def compare(residue, retained, *, alias=False):
            from autotqft.realization.lattice_task import binding
            values, originals = [], {'one-measurement': b'[0,0.75]', 'copied': b'[0,0.75]'}
            for source, data, period, order in (
                    ('inputs/interpretation.json', {'labels': ['1', 's'],
                        'topological_spins_mod_1': [0, {'rat': [3, 4]}]}, 1, [0, 1]),
                    ('inputs/alternative.json', {'reduced': {'representatives': ['s', '1'],
                        'topological_spins_mod_half': [{'rat': residue}, 0]}}, .5, [1, 0])):
                prediction = {'status': 'interpreted', 'derived_data': data}
                value = selected_quantity_comparison('topological_spins', prediction, [0., .75],
                    correspondence={'period': period, 'target_indices': order, 'direction': 'forward',
                                    'physical_interpretation': 'Same ordered spin measurement.'})
                self.assertEqual(value['status'], 'compared_conditionally')
                key = 'copied' if alias and values else 'one-measurement'
                value.update(prediction={'resource': source}, observation={'resource': key, **binding(originals[key])})
                values.append(value)
                originals[source] = json.dumps(prediction).encode()
            return self.assess_pair(values, originals, retained=retained)

        for retained in (False, True):
            for alias in (False, True):
                with self.subTest(retained=retained, alias=alias), self.assertRaisesRegex(
                        ValueError, 'Equal measured coarse'):
                    compare([1, 4], retained, alias=alias)
            compare([1, 5], retained)

    def test_single_parity_does_not_measure_total_torus_dimension(self):
        model = {'instance': {'shape': [2, 2], 'periodic': [True, True]}}
        def compare(spectrum, parity, totals=(2, 3)):
            values = []
            for total in totals:
                surface = {'sector': '11', 'parity': parity, 'physical_interpretation': 'Periodic torus.'}
                prediction = {'status': 'interpreted', 'physical_scope': {'type': 'fermionic_spin_torus'},
                    'derived_data': {'genus': 1, 'spin_convention': '00=NS-NS', 'surface_assumptions': 'Torus',
                                     'sectors': {'11': {'dimensions': {'total': total, 'even': total-1, 'odd': 1}}}}}
                view = finite_quantity_comparison('closed_surface_dimension', prediction, spectrum, model,
                                                  spin_surface=surface)
                view['observation'] = {'resource': 'frozen-spectrum'}
                values.append(view)
            return values

        originals = {'inputs/alternative.json': b'{}'}
        for parity in ('even', 'odd'):
            spectrum = {'sector': {'parity': parity, 'physical_full_dimension': 16, 'scoped_dimension': 8},
                        'prefixes': [{'q': 2}, {'q': 3}]}
            values = compare(spectrum, 'total')
            self.assertEqual([v['predicted_dimension'] for v in values], [2, 3])
            self.assertEqual(values[0]['hypothesis_analysis']['status'], 'global_sector_ordering_unavailable')
            with self.assertRaisesRegex(ValueError, 'Equal measured coarse'):
                self.assess_pair(values, originals)
            self.assertEqual(values[0]['status'], 'observation_unavailable')
            self.assertEqual(compare(spectrum, parity)[0]['status'], 'observation_unavailable')
            # Previously retained records may still be marked compared.
            for row in values:
                row['status'] = 'compared'
            with self.assertRaisesRegex(ValueError, 'Equal measured coarse'):
                self.assess_pair(values, originals)
            for row in values:
                row['hypothesis_series'] = [{'hypothesis_analysis': row.pop('hypothesis_analysis')}]
                del row['global_sector_ordering_available']
            with self.assertRaisesRegex(ValueError, 'Equal measured coarse'):
                self.assess_pair(values, originals)
        from autotqft.realization.conserved_sectors import spectral_screen
        from autotqft.realization.conserved_sectors_test import PartialSectorSpectrumTest
        fixture = PartialSectorSpectrumTest()
        entries = fixture.problem(counts=(5, 5))[0]
        union = spectral_screen(fixture.combined(entries))
        partial = spectral_screen(fixture.combined(entries[:1]))
        self.assertEqual(partial['coverage'], 'global_coverage_unresolved')
        # The globally adjacent state belongs to the opposite parity.
        energies = entries[1]['summary']['energies']
        self.assertAlmostEqual(energies[1]-energies[0], 3.)
        self.assertAlmostEqual(union['prefixes'][0]['exterior_gap'], 0.)
        for parity in ('even', 'odd'):
            relabelled = deepcopy(union)
            relabelled['sector']['parity'] = parity
            self.assertEqual(compare(relabelled, parity)[0]['status'], 'observation_unavailable')
            wrong = compare(union, parity)
            for row in wrong:
                self.assertEqual(row['status'], 'observation_unavailable')
                self.assertEqual(row['hypothesis_analysis']['status'], 'parity_unresolved')
                self.assertIsNone(row['hypothesis_analysis']['returned_exterior_gap'])
            # Historical global results could have carried a successful status.
            stale = compare(union, parity)
            for row in stale:
                row['status'] = 'compared'
                row['hypothesis_analysis'] = compare(union, 'total', (row['predicted_dimension'],))[0]['hypothesis_analysis']
            for retained in (False, True):
                with self.assertRaisesRegex(ValueError, 'Equal measured coarse'):
                    self.assess_pair(stale, originals, retained=retained)
        for data, totals, reason in ((partial, (2, 3), 'ordered_spectrum_unresolved'),
                                     (union, (6, 7), 'prefix_not_returned')):
            bad = compare(data, 'total', totals)
            for row in bad:
                self.assertFalse(row['global_sector_ordering_available'])
                self.assertEqual(row['hypothesis_analysis']['status'], reason)
                self.assertEqual(row['status'], 'observation_unavailable')
            for row in bad:
                row['status'] = 'compared'
            with self.assertRaisesRegex(ValueError, 'Equal measured coarse'):
                self.assess_pair(bad, originals, extra_evidence=(['frozen-spectrum'], ['frozen-spectrum']))
            with self.assertRaisesRegex(ValueError, 'Equal measured coarse'):
                self.assess_pair([bad[0], compare(union, 'total')[1]], originals,
                                 extra_evidence=(['frozen-spectrum'], []))
        values = compare(union, 'total')
        self.assertEqual([row['status'] for row in values], ['compared'] * 2)
        self.assertEqual(self.assess_pair(values, originals)['target_comparison_indices'], [0])
        stale = deepcopy(values)
        stale[1]['hypothesis_analysis']['q'] = 2
        with self.assertRaisesRegex(ValueError, 'Equal measured coarse'):
            self.assess_pair(stale, originals)
        with self.assertRaisesRegex(ValueError, 'Equal measured coarse'):
            self.assess_pair([compare(spectrum, 'total')[0], values[1]], originals)

    def test_copied_modular_data_test_the_same_branch_in_live_and_retained_assessments(self):
        from autotqft.realization.numerical_program import interpreted_modular_data
        matrix = {'real': [[1.]], 'imaginary': [[0.]]}
        row = {'status': 'computed_conditional', 'vacuum_column': 0, 'S': matrix}
        measurement = {'status': 'computed', 'request': {'kind': 'mapping_class', 'generator_product': 'S'},
            'result': {'status': 'conditional_candidates', 'word': 'S', 'candidates': [row]}}
        inputs, refs = {}, {}
        def bind(key, name, document):
            raw = json.dumps(document).encode()
            inputs['inputs/' + name] = raw
            refs[key] = {'name': name, **lattice_task.binding(raw)}
            return {'resource': key, **lattice_task.binding(raw)}
        first = bind('measurements/m0001.json', 'original.json', measurement)
        other = bind('measurements/m0002.json', 'second.json', measurement)
        key = first['resource']
        rows = interpreted_modular_data([{'measurement': key, 'vacuum_column': 0, 'reason': 'Scalar control.'}],
                                      {key: first}, lambda _: measurement)
        analysis = bind('analysis.json', 'view.json', {'modular_interpretations': rows})
        inputs['inputs/handoff.json'] = json.dumps({'numerical_resources': refs}).encode()
        def comparison(ref, predicted):
            path = (['modular_interpretations', 0, 'S'] if ref == analysis
                    else ['result', 'candidates', 0, 'S'])
            return {'quantity': 'fermion_orbit_data', 'observation': {**ref,
                        'resource': 'inputs/' + refs[ref['resource']]['name']},
                    'request': {'quantity': 'fermion_orbit_data', 'observation_paths': {'s': path}},
                    'data_dependencies': {'selected_observation': ref},
                    'quantities': {'s': {'status': 'compared_conditionally', 'predicted': predicted}}}
        for retained in (True, False):
            self.assess_pair([comparison(first, 1), comparison(analysis, 2)], inputs, retained=retained)
            with self.assertRaisesRegex(ValueError, 'Equal measured coarse'):
                self.assess_pair([comparison(other, 1), comparison(analysis, 2)], inputs, retained=retained)

    def test_dimension_evidence_is_local_to_the_observed_prefix_and_parity(self):
        model = {'instance': {'shape': [2, 2], 'periodic': [True, True]}}
        for parity in ('even', 'odd'):
            surface = {'sector': '00', 'parity': parity, 'physical_interpretation': 'Selected parity.'}
            def compare(q, prefixes, selected=parity):
                prediction = {'status': 'interpreted', 'physical_scope': {'type': 'fermionic_spin_torus'},
                    'derived_data': {'genus': 1, 'spin_convention': '00=NS-NS', 'surface_assumptions': 'Torus',
                                     'sectors': {'00': {'dimensions': {parity: q}}}}}
                spectrum = {'sector': {'parity': selected, 'physical_full_dimension': 16, 'scoped_dimension': 8},
                            'prefixes': prefixes}
                result = finite_quantity_comparison('closed_surface_dimension', prediction, spectrum, model,
                                                     spin_surface=surface)
                result['observation'] = {'resource': 'spectrum'}
                return result
            gap = {'spectral_prefix_supported': True, 'gap_interval_estimate': [.5, .6]}
            prefixes = [{'q': q, 'gap_assessment': gap} for q in (1, 2)]
            good = [compare(q, prefixes) for q in (1, 2)]
            self.assertEqual([v['status'] for v in good], ['compared', 'compared'])
            self.assertTrue(all(not v['global_sector_ordering_available'] for v in good))
            originals = {'inputs/alternative.json': b'{}'}
            self.assertEqual(self.assess_pair(good, originals)['target_comparison_indices'], [0])
            self.assertEqual(compare(1, prefixes, 'odd' if parity == 'even' else 'even')['status'],
                             'observation_unavailable')
            for q, rows in ((0, prefixes), (6, prefixes),
                            (1, [{'q': 1, 'gap_assessment': {'spectral_prefix_supported': True}}]),
                            (1, [{'q': 1, 'gap_assessment': {**gap, 'spectral_prefix_supported': False}}])):
                bad = compare(q, rows)
                self.assertEqual(bad['predicted_dimension'], q)
                self.assertEqual(bad['status'], 'observation_unavailable')
                bad['status'] = 'compared'
                for key in ('hypothesis_analysis', 'hypothesis_series'):
                    if key == 'hypothesis_series':
                        bad[key] = [{'plan': 'p1', 'hypothesis_analysis': bad.pop('hypothesis_analysis')}]
                    for retained in (False, True):
                        with self.assertRaisesRegex(ValueError, 'Equal measured coarse'):
                            self.assess_pair([good[1], bad], originals, retained=retained)

    def test_historical_prefix_eligibility_comes_from_bound_spectrum(self):
        from autotqft.realization.comparison_program import _dimension_evidence
        spectrum = {'prefixes': [{'q': 2, 'gap_assessment': {
            'spectral_prefix_supported': True, 'gap_interval_estimate': [3., 3.]}}]}
        raw = json.dumps(spectrum).encode()
        ref = {'resource': 'runs/p0001/prefixes.json', **lattice_task.binding(raw)}
        historical = {'quantity': 'closed_surface_dimension', 'predicted_dimension': 2,
            'observation': {'resource': 'inputs/prefixes.json', **lattice_task.binding(raw)},
            'data_dependencies': {'prefixes': ref},
            'hypothesis_analysis': {'q': 2, 'status': 'finite_spectral_estimates_available',
                                    'gap_interval_estimate': [3., 3.]}}
        resources = {'inputs/prefixes.json': raw}
        self.assertEqual(_dimension_evidence(historical, resources), {None: 2})
        self.assertEqual(_dimension_evidence(historical, {}), {})
        parity = {**historical, 'spin_surface': {'sector': '00', 'parity': 'even'}}
        self.assertEqual(_dimension_evidence(parity, resources), {})
        spectrum['prefixes'][0]['gap_assessment']['spectral_prefix_supported'] = False
        changed = json.dumps(spectrum).encode()
        historical['observation'].update(lattice_task.binding(changed))
        historical['data_dependencies']['prefixes'].update(lattice_task.binding(changed))
        self.assertEqual(_dimension_evidence(historical, {'inputs/prefixes.json': changed}), {})

    def test_disk_entropy_needs_a_common_measured_state(self):
        def compare(total, state):
            prediction = {'status': 'interpreted', 'derived_data': {'topological_entanglement_entropy':
                {'gamma_nats': {'log_base': 'e', 'argument': total}}}}
            rows = [{'state_index': i, 'status': 'computed' if i == state else 'parity_unresolved',
                     'gamma_estimate_nats': .7 if i == state else None} for i in (1, 2)]
            observation = {'request': {'kind': 'tee'}, 'status': 'computed',
                           'result': {'status': 'computed', 'states': rows}}
            value = finite_quantity_comparison('tee_gamma', prediction, observation, {})
            value['observation'] = {'resource': 'entropy'}
            return value

        originals = {'inputs/alternative.json': b'{}'}
        missing = compare(3, None)
        self.assertEqual(missing['status'], 'observation_unavailable')
        self.assertIn('predicted_gamma_nats', missing)
        measured = compare(2, 1)
        self.assertEqual(measured['status'], 'compared')
        for retained in (False, True):
            self.assess_pair([measured, compare(3, 1)], originals, retained=retained)
            for alternative in (missing, dict(missing, status='compared'), compare(3, 2)):
                with self.assertRaisesRegex(ValueError, 'Equal measured coarse'):
                    self.assess_pair([measured, alternative], originals, retained=retained)

    def test_discrimination_requires_prefixes_from_a_common_size(self):
        def series(q, plan):
            return {'quantity': 'closed_surface_dimension', 'observation': {'resource': 'series'},
                    'predicted_dimension': q, 'status': 'compared',
                    'hypothesis_series': [{'plan': plan, 'hypothesis_analysis': {
                        'q': q, 'status': 'finite_spectral_estimates_available',
                        'ordered_prefix_supported': True, 'gap_interval_estimate': [.5, .6]}}]}
        originals = {'inputs/alternative.json': b'{}'}
        for retained in (False, True):
            self.assess_pair([series(1, 'p1'), series(2, 'p1')], originals, retained=retained)
            for plan in ('p2', None):
                with self.assertRaisesRegex(ValueError, 'Equal measured coarse'):
                    self.assess_pair([series(1, 'p1'), series(2, plan)], originals, retained=retained)
            stale = series(2, 'p1')
            stale['hypothesis_series'][0]['hypothesis_analysis']['gap_interval_estimate'] = []
            with self.assertRaisesRegex(ValueError, 'Equal measured coarse'):
                self.assess_pair([series(1, 'p1'), stale], originals, retained=retained)

    def test_identical_original_view_sets_never_supply_discrimination(self):
        from itertools import combinations, product
        from types import SimpleNamespace
        from autotqft.realization.comparison_program import assessment_facts
        from autotqft.realization.study_handoff_test import comparison_args

        # Every nonempty partial/joint binary assignment of two quantities.
        # In particular, a joint record's second value cannot be transplanted
        # to another record that disagrees with its first value.
        views = [{field: {'predicted': value} for field, value in zip(('S', 'relative_twist'), values)
                  if value is not None}
                 for values in product((None, 0, 1), repeat=2) if values != (None, None)]
        sources = ('inputs/interpretation.json', 'inputs/alternative.json')
        keys = ['quantities/q%04d.json' % i for i in range(len(views)*2)]
        session = SimpleNamespace(index={'numerical_resources': {}, 'numerical': {}},
            resources={key: json.dumps({'quantity': 'modular_data',
                'prediction': {'resource': source},
                'observation': {'resource': 'inputs/one-observation.json'},
                'branches': [{'status': 'compared_conditionally', 'vacuum_column': 0, **view}]}).encode()
                for key, (source, view) in zip(keys, product(sources, views))},
            kinds={'inputs/interpretation.json': 'physical_interpretation',
                   'inputs/alternative.json': 'reference'},
            ledger={'quantity_comparisons': [{'resource': key} for key in keys]})
        session.resources['inputs/alternative.json'] = b'{}'
        from autotqft.realization.study_handoff_test import bind_comparison_control
        bind_comparison_control(session)
        args = comparison_args()
        args['comparisons'][0]['relation'] = 'compatible'
        args['comparisons'].append({**deepcopy(args['comparisons'][0]), 'relation': 'tension',
                                    'target_resources': ['inputs/alternative.json']})
        args['summary']['assessment']['discrimination'] = 'DISTINGUISHES_TARGET_WITHIN_TESTED_SET'
        args['tested_alternatives'] = [{'hypothesis_resource': 'inputs/alternative.json',
                                       'comparison_indices': [1], 'result': 'disfavored'}]
        for size in range(1, len(views)+1):
            for selected in combinations(range(len(views)), size):
                args['comparisons'][0]['evidence_resources'] = [keys[i] for i in selected]
                args['comparisons'][1]['evidence_resources'] = [keys[i+len(views)] for i in reversed(selected)]
                with self.subTest(views=selected), self.assertRaisesRegex(ValueError, 'Equal measured coarse'):
                    assessment_facts(args, session)


class RuntimeSelectionTest(unittest.TestCase):
    def test_missing_native_runtime_runs_python_controls_and_skips_native_receiving(self):
        environment = {key: value for key, value in os.environ.items()
                       if key not in {'JULIA_BIN', 'JULIA_VERIFY_PROJECT'}}
        probe = '''
import json
import unittest
from autotqft.realization import tqft_qualification_test as tests

suite = unittest.defaultTestLoader.loadTestsFromNames([
    'ComparisonArithmeticTest', 'PredictionViewAssessmentTest',
    'QualificationReceivingTest.test_explicit_operation_and_original_proofs_stay_read_only',
], tests)
result = unittest.TextTestRunner(verbosity=2).run(suite)
print(json.dumps({'successful': result.wasSuccessful(), 'run': result.testsRun,
                  'skipped': [test.id() for test, reason in result.skipped]}))
'''
        completed = subprocess.run([sys.executable, '-B', '-c', probe], env=environment,
            cwd=Path(__file__).resolve().parents[2], capture_output=True, text=True)
        self.assertEqual(completed.returncode, 0, completed.stderr)
        expected = sum(unittest.defaultTestLoader.loadTestsFromTestCase(case).countTestCases()
                       for case in (ComparisonArithmeticTest, PredictionViewAssessmentTest))
        self.assertEqual(json.loads(completed.stdout), {'successful': True, 'run': expected + 1,
            'skipped': ['autotqft.realization.tqft_qualification_test.QualificationReceivingTest.'
                        'test_explicit_operation_and_original_proofs_stay_read_only']}, completed.stderr)


class AgentQualificationTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory(prefix='autotqft-agent-qualification-')
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        roots = patch.dict(os.environ, AUTOTQFT_RETAINED_ROOTS='')
        roots.start()
        self.addCleanup(roots.stop)
        self.theory = self.worker('theory', 'free-exploration')

    def worker(self, name, program, **options):
        worker = Worker(self.root/name, program, **options)
        self.addCleanup(worker.close)
        return worker

    def retain(self, name, spec):
        root = self.root/'theory'/'validations'/name
        root.mkdir(parents=True)
        outcome = check(spec)
        self.assertEqual(outcome.outcome, 'PROVED')
        RECORD.retain(outcome, root/RECORD.FILE)
        return str(root)

    def test_selected_proofs_are_read_once_per_worker_request(self):
        from autotqft.evidence import category
        from autotqft.verification import qualification
        from autotqft.completion.subcategory import restrict_spec
        from autotqft.realization.tqft_interpretation_test import presentation
        spec = presentation('0010')
        self.retain('extension', spec)
        self.retain('parent', restrict_spec(spec, ['0', 'e12']))
        call = self.theory.dispatch
        roots = {r['rank']: r['result_id'] for r in call('method-development.list_retained', {})['retained']}
        request = {'result_id': roots[2]}
        spin = {'extension_id': roots[4], 'embedding': {'0':'0', 'e12':'e12'}, 'fermion':'e12'}
        decode = json.loads
        decoded = []
        def observe(raw, *args, **kwargs):
            value = decode(raw, *args, **kwargs)
            if isinstance(value, dict) and value.get("schema") == "spec@v3":
                decoded.append(len(value["labels"]))
            return value
        with patch.object(qualification.julia_process, 'configured_julia_command', side_effect=TimeoutError('expired')):
            for params, count in ((request, 1), ({**request, 'spin': spin}, 2)):
                decoded.clear()
                with self.subTest(count=count), patch.object(category, 'read', wraps=category.read) as reader, \
                        patch.object(json, 'loads', side_effect=observe):
                    reply = call('method-development.qualify_tqft', params)
                    self.assertEqual(reply['status'], 'unresolved')
                    self.assertEqual(reader.call_count, count)
                    self.assertEqual(sorted(decoded), [2] if count == 1 else [2, 4])
                    if count == 2:
                        self.assertEqual(reply['index']['spin_torus']['fermion'], 'e12')
            with self.assertRaises(WorkerRefused):
                call('method-development.qualify_tqft', {'result_id': 'wrong-proof-id'})

    def test_native_diagnostics_are_local_to_the_worker(self):
        from autotqft.verification import qualification
        from autotqft.verification.properties_test import identity_gram
        self.retain('semion', semion())
        call = self.theory.dispatch
        source, = call('method-development.list_retained', {})['retained']
        gram = identity_gram(semion())
        gram['x|x|1'][0][0] = {'rat': [1, 0]}
        diagnostic = b'ERROR: LoadError: exact rational denominator must be positive\nStacktrace:\n [1] @ /private/example/run.jl:77'
        with patch.object(qualification.julia_process, 'configured_julia_command', return_value=['unused']), \
                patch.object(qualification.julia_process, 'capture_process',
                             return_value=subprocess.CompletedProcess(['unused'], 1, b'', diagnostic)):
            response = call('method-development.qualify_tqft', {'result_id': source['result_id'], 'gram': gram})
        saved = json.loads((self.theory.run_root/response['path']).read_bytes())
        self.assertEqual(saved['status'], 'unresolved')
        self.assertEqual(saved['supplied_gram'], gram)
        for report in (saved, response['index']):
            self.assertIn('returncode=1', report['reason'])
            self.assertIn('denominator', report['reason'])
            self.assertNotIn('Stacktrace', json.dumps(report))
            self.assertNotIn('/private/', json.dumps(report))

    def test_spin_task_retains_distinct_requests_even_when_the_extension_times_out(self):
        from autotqft.completion.subcategory import restrict_spec
        from autotqft.realization.tqft_interpretation_test import presentation
        from autotqft.verification import qualification
        spec = presentation('1011')
        extension = self.retain('extension', spec)
        parent = self.retain('parent', restrict_spec(spec, ['0', 'e12']))
        brief = self.root/'brief.md'
        brief.write_text('Inspect the selected spin refinement.')
        selection = self.root/'selection.json'
        saved = set()
        with patch.object(qualification.julia_process, 'configured_julia_command', side_effect=TimeoutError('expired')):
            for label in ('e1', 'e2', 'e12'):
                selection.write_text(json.dumps({'fermion': label, 'embedding': {'0': '0', 'e12': 'e12'}}))
                task = self.root/label
                lattice_task.prepare_lattice_task(task, category_root=parent, brief=brief,
                    spin_extension_root=extension, spin_selection=selection)
                _, files, _ = lattice_task.read_task(task)
                raw = bytes(files['spin.json'])
                saved.add(raw)
                category = json.loads(files['category.json'])
                report = read_bound_result(raw, category)
                self.assertEqual(report['status'], 'unresolved')
                self.assertEqual(tqft.report_index(report)['spin_torus']['fermion'], label)
        self.assertEqual(len(saved), 3)
        conflict = dict(report, status='evaluated', data={'fermion': 'e1'})
        with self.assertRaisesRegex(ValueError, 'fermion'):
            tqft.report_index(conflict)

    def test_numerical_paging_rechecks_the_source_and_reuses_only_successful_views(self):
        from autotqft.verification import qualification
        self.retain('semion', semion())
        call = self.theory.dispatch
        source, = call('method-development.list_retained', {})['retained']
        with patch.object(qualification.julia_process, 'configured_julia_command', side_effect=TimeoutError('expired')):
            report = call('method-development.qualify_tqft', {'result_id': source['result_id']})
        request = {'ordinal': report['ordinal'], 'view': 'numerical', 'json_path': [], 'characters': 12}
        rendered = {'status': 'available', 'normalized_S': {'real': [[1.]]}}
        with patch.object(tqft, 'numerical_predictions',
                          side_effect=[{'status': 'unavailable'}, rendered, rendered, rendered]) as convert:
            def page(**options):
                return call('method-development.read_tqft', {**request, **options})
            self.assertIn('unavailable', page(characters=200)['text'])
            first = page()
            second = page(offset=first['next_offset'], characters=200)
            self.assertEqual(json.loads(first['text'] + second['text']), rendered)
            self.assertEqual(page(json_path=['normalized_S', 'real', 0, 0])['text'], '1.0\n')
            self.assertEqual(first['sha256'], second['sha256'])
            self.assertEqual(convert.call_count, 2)
            path = self.root/'theory'/report['path']
            path.write_bytes(path.read_bytes() + b' ')
            with self.assertRaises(WorkerRefused):
                page()

    def test_requires_an_authorized_positive_proof_and_explicit_spin_choice(self):
        self.assertIn('qualify_tqft', str(self.theory.dispatch('hello', {})))
        for request in ({'result_id': '../category'}, {'result_id': 'unknown', 'spin': {}},
                        {'result_id': 'unselected', 'seconds': 0}):
            with self.assertRaises(WorkerRefused):
                self.theory.dispatch('method-development.qualify_tqft', request)
        with self.assertRaises(WorkerRefused):
            self.theory.dispatch('method-development.read_tqft', {'ordinal': 1, 'json_path': []})
        self.assertFalse(self.theory.ledger.get('tqft_reports'))

    @unittest.skipUnless(os.environ.get('JULIA_BIN') and os.environ.get('JULIA_VERIFY_PROJECT'),
                         'native runtime not configured')
    def test_agent_verifies_selected_metrics_and_does_not_promote_symmetric_braiding(self):
        from autotqft.verification.properties_test import identity_gram
        spec = json.loads((Path(__file__).resolve().parents[2]/'fixtures/mult_control_a4.spec.json').read_bytes())
        self.retain('multiplicity', spec)
        call = self.theory.dispatch
        source, = call('method-development.list_retained', {})['retained']
        request = {'result_id': source['result_id']}
        for invalid in ({'bad': [[{'rat':[1,1]}]]}, {'outcome': 'PROVED'}):
            with self.assertRaises(WorkerRefused):
                call('method-development.qualify_tqft', {**request, 'gram': invalid})
        gram = identity_gram(spec)
        for a,b,c,m in spec['N']:
            if m and spec['unit'] not in (a,b) and c == '3':
                for i in range(m):
                    gram['|'.join((a,b,c))][i][i] = {'rat':[3,1]}
        result = call('method-development.qualify_tqft', {**request, 'gram': gram})
        self.assertTrue(result['index']['branches']['state_sum']['unitary'])
        self.assertEqual(result['index']['direct']['status'], 'inapplicable')
        numeric = call('method-development.read_tqft', {'ordinal': result['ordinal'],
                       'view': 'numerical', 'json_path': []})
        self.assertEqual(json.loads(numeric['text'])['status'], 'inapplicable')
        self.assertNotIn('normalized_S', json.loads(numeric['text']))
        metric = call('method-development.read_tqft', {'ordinal': result['ordinal'],
                      'json_path': ['checks','supplied_metric']})
        self.assertEqual(json.loads(metric['text'])['outcome'], 'PROVED')

    @unittest.skipUnless(os.environ.get('JULIA_BIN') and os.environ.get('JULIA_VERIFY_PROJECT'),
                         'native runtime not configured')
    def test_nonpointed_and_selected_spin_from_theory_via_operator_to_lattice(self):
        from autotqft.completion.quantum_group import generate_a1
        extension = generate_a1(6)
        other = self.retain('extension', extension)
        call = self.theory.dispatch
        parent, = call('method-development.list_retained', {})['retained']
        source = parent['result_id']
        modular = call('method-development.qualify_tqft', {'result_id': source})
        self.assertEqual(modular['index']['direct']['type'], 'bosonic_unitary_modular')
        self.assertEqual(modular['index']['direct']['matrix_dimension'], 7)
        numeric = call('method-development.read_tqft', {'ordinal': modular['ordinal'],
                       'view': 'numerical', 'json_path': ['closed_surface_ground_space', 'examples', 1]})
        self.assertEqual(json.loads(numeric['text']), {'genus': 1, 'dimension': 7})
        boson_observables = modular['index']['direct']['observables']
        self.assertEqual(boson_observables['chiral_central_charge']['meaning'], 'congruence_mod_8')
        self.assertEqual(boson_observables['twists']['power'], 1)
        boson = modular['index']['branches']['bosonic_modular']
        self.assertEqual(boson['fermion_candidates'], ['6'])
        choices = call('method-development.read_tqft', {'ordinal': modular['ordinal'],
            'json_path': boson['data_path'] + ['fermion_centralizers']})
        choice, = json.loads(choices['text'])
        labels = choice['simple_labels']
        self.assertEqual(labels, ['0', '2', '4', '6'])
        child, = call('stacking.propose', {'slots': 1,
            'subcategories': [{'parent_id': source, 'simple_labels': labels}]})['candidates']
        proof = call('stacking.validate', {'candidate_record_id': child['candidate_record_id']})
        self.assertTrue(proof['verification_proved'])
        category = str(self.root/'theory'/proof['complete_verification_root'])
        request = {'result_id': proof['retained_root_reference']}
        general = call('method-development.qualify_tqft', request)
        branch = general['index']['branches']['fermionic_anyon']
        self.assertTrue(branch['unitary'])
        self.assertEqual(branch['status'], 'PROVED')
        self.assertEqual(branch['local_fermion'], '6')
        path = branch['data_path'] + ['reduced', 'twist_squares']
        self.assertEqual(general['index']['direct']['type'], 'fermionic_super_modular')
        self.assertEqual(general['index']['direct']['matrix_dimension'], 2)
        self.assertEqual(general['index']['direct']['T_squared_diagonal_path'], path)
        self.assertNotIn('T_diagonal_path', general['index']['direct'])
        observables = general['index']['direct']['observables']
        self.assertEqual(observables['twists']['power'], 2)
        self.assertEqual(observables['chiral_central_charge']['meaning'], 'congruence_mod_half')
        def read_prediction(name):
            response = call('method-development.read_tqft',
                            {'ordinal': general['ordinal'], 'json_path': observables[name]['path']})
            return json.loads(response['text'])
        self.assertEqual(read_prediction('chiral_central_charge'), {'rat':[1,4]})
        torus = read_prediction('closed_surface_dimension')['sectors']
        self.assertEqual(torus['11']['dimensions'], {'total': 2})
        self.assertNotIn('spin_mapping_class', observables)
        preview = {'ordinal': general['ordinal'], 'view': 'numerical', 'json_path': []}
        entropy = ['topological_entanglement_entropy', 'gamma_nats']
        from autotqft.backends import exact_algebraic
        with patch.object(exact_algebraic.LiteralDecoder, '__call__', autospec=True,
                          side_effect=exact_algebraic.LiteralDecoder.__call__) as decode:
            cold = call('method-development.read_tqft', {**preview, 'json_path': entropy})
            self.assertEqual(decode.call_count, 1)
            self.assertEqual(call('method-development.read_tqft', {**preview, 'json_path': entropy}), cold)
            self.assertEqual(decode.call_count, 1)
        with patch.object(tqft, 'qualify', side_effect=AssertionError('unexpected requalification')):
            page = call('method-development.read_tqft', preview)
        self.assertEqual(page['source_reference'], general['reference'])
        self.assertNotIn('reference', page)
        values = json.loads(page['text'])
        self.assertEqual(json.loads(cold['text']), values[entropy[0]][entropy[1]])
        self.assertEqual(cold['source_reference'], general['reference'])
        with patch.object(tqft, 'numerical_predictions', side_effect=AssertionError('full view already available')):
            self.assertEqual(call('method-development.read_tqft', {**preview, 'json_path': entropy}), cold)
            for field, expected in values.items():
                reply = call('method-development.read_tqft', {**preview, 'json_path': [field]})
                self.assertEqual(json.loads(reply['text']), expected)
        self.assertEqual(values['representatives'], ['0', '2'])
        self.assertIn('dual(a)', values['S_convention'])
        self.assertIn('sqrt(2)', values['S_convention'])
        self.assertEqual(values['fermion_pairs'], [['0','6'], ['2','4']])
        self.assertEqual(values['torus_ground_space']['sectors'], torus)
        self.assertEqual(values['modular_spin_structure'], '00')
        self.assertNotIn('topological_T', values)
        self.assertEqual(values['topological_T_squared']['real'], [[1,0],[0,-1]])
        self.assertEqual(values['topological_spins_mod_half'], [0, 0.25])
        self.assertEqual(values['chiral_central_charge_mod_half'], 0.25)
        self.assertAlmostEqual(values['normalized_S']['real'][0][0], 0.3826834323650898)
        self.assertAlmostEqual(values['total_quantum_dimension'], (4+2*2**0.5)**0.5)
        self.assertAlmostEqual(values['topological_entanglement_entropy']['gamma_nats'], 0.9605471789297305)
        with self.assertRaises(WorkerRefused):
            call('method-development.read_tqft', {**preview, 'view': 'unknown'})
        read = {'ordinal': general['ordinal'], 'json_path': path}
        twists = [{'rat': [1, 1]}, {'rat': [-1, 1]}]
        self.assertEqual(json.loads(call('method-development.read_tqft', read)['text']), twists)
        spin = {'extension_id': source, 'fermion': choice['fermion'], 'embedding': {x: x for x in labels}}
        with self.assertRaises(WorkerRefused):
            call('method-development.qualify_tqft', {**request, 'spin': {**spin, 'embedding': {'0': '0'}}})
        selected = call('method-development.qualify_tqft', {**request, 'spin': spin})
        refined = call('method-development.read_tqft', {**preview, 'ordinal': selected['ordinal'],
                                                        'json_path': ['torus_ground_space', 'sectors']})
        dimensions = selected['index']['spin_torus']['sector_dimensions']
        self.assertIn('spin_mapping_class', selected['index']['spin_torus']['observables'])
        for sector, row in torus.items():
            for parity, count in row['dimensions'].items():
                self.assertEqual(dimensions[sector][parity], count)
        self.assertEqual(set(dimensions), {'00', '01', '10', '11'})
        self.assertEqual(dimensions['11'], {'even': 1, 'odd': 1, 'total': 2})
        self.assertEqual({s: row['dimensions'] for s, row in json.loads(refined['text']).items()}, dimensions)
        self.theory.checkpoint()
        paths = [str(self.root/'theory'/entry['path']) for entry in (general, selected)]
        operator = self.worker('operator', 'operator', operator_roots=str(self.root))
        prepare = {'transition': 'lattice_task', 'category_root': category,
                   'brief': 'first-open-lattice-proposal-task.md', 'tqft_reports': paths}
        with patch.object(tqft, 'qualify', side_effect=AssertionError('unexpected recomputation')), \
                patch.object(tqft, 'qualify_spin', side_effect=AssertionError('unexpected recomputation')):
            task = operator.dispatch('operator.prepare', prepare)['prepared']['task']
            with self.assertRaises(WorkerRefused):
                operator.dispatch('operator.prepare', {**prepare, 'category_root': other})
        lattice = self.worker('proposal', 'lattice-proposal', lattice_task=task)
        predictions = lattice.dispatch('lattice-proposal.describe', {})['tqft_predictions']
        for name, report, original in zip(('qualification', 'spin'), (general, selected), paths):
            key = 'inputs/'+name+'.json'
            self.assertEqual(predictions[key], report['index'])
            self.assertEqual(lattice.lattice_session.resources[key], Path(original).read_bytes())
        page = lattice.dispatch('lattice-proposal.read', {'resource': 'inputs/qualification.json', 'json_path': path})
        self.assertEqual(json.loads(page['text']), twists)
        Path(paths[0]).write_bytes(Path(paths[0]).read_bytes()+b' ')
        with self.assertRaises(WorkerRefused):
            call('method-development.read_tqft', preview)
        with self.assertRaises(WorkerRefused):
            call('method-development.read_tqft', read)
        with self.assertRaises(WorkerRefused):
            operator.dispatch('operator.prepare', prepare)


@unittest.skipUnless(os.environ.get('JULIA_BIN') and os.environ.get('JULIA_VERIFY_PROJECT'),
                     'native runtime not configured')
class QualificationReceivingTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from autotqft.completion.deligne import product_spec
        from autotqft.realization.tqft_interpretation_test import fibonacci_presentation, cyclic_sixth_root_presentation

        cls.temporary = tempfile.TemporaryDirectory(prefix='autotqft-qualification-receiving-')
        cls.addClassCleanup(cls.temporary.cleanup)
        cls.root = Path(cls.temporary.name)
        cls.brief = cls.root/'brief.md'
        cls.brief.write_text('Investigate a microscopic realization, retaining all unresolved assumptions.')
        fermion = c2()
        fermion['R']['x|x|1'] = {'rat': [-1, 1]}
        # Same exact Galois conjugate as the producer's native Yang-Lee
        # control: d=(1-sqrt(5))/2, sqrt(1/d) on the positive imaginary ray,
        # and zeta_10 -> zeta_10^3. Check its complete NF/R here as well.
        nonunitary = fibonacci_presentation()
        for key, index in [('tau|tau|tau|tau|1|1', 1),
                           ('tau|tau|tau|tau|tau|tau', 2),
                           ('tau|tau|tau|tau|1|tau', 3),
                           ('tau|tau|tau|tau|tau|1', 3)]:
            nonunitary['F'][key]['root_index'] = index
        for value in nonunitary['R'].values():
            value['root_index'] = 3
        cases = {'bosonic': (semion(), True),
                 'abelian': (fermion, True),
                 'fermionic': (product_spec(fibonacci_presentation(), fermion), True),
                 'thirds': (cyclic_sixth_root_presentation(3, 1), True),
                 'thirds_mirror': (cyclic_sixth_root_presentation(3, 2), True),
                 'nonunitary': (nonunitary, True),
                 'fusion': (c2(braided=False), False)}
        cls.tasks, cls.reports, cls.originals = {}, {}, {}
        for name, (spec, braided) in cases.items():
            category = cls.root/(name+'-category')
            category.mkdir()
            RECORD.retain(check(spec, braided=braided), category/RECORD.FILE)
            cls.originals[name] = {p.name: p.read_bytes() for p in category.iterdir() if p.is_file()}
            task = cls.root/(name+'-task')
            with contextlib.redirect_stderr(io.StringIO()):
                lattice_task.prepare_lattice_task(task, category_root=category, brief=cls.brief,
                                                 qualify=True, qualification_seconds=180)
            cls.tasks[name] = task
            cls.reports[name] = json.loads(lattice_task.read_task(task)[1]['qualification.json'])
            if cls.reports[name]['status'] != 'evaluated':
                raise AssertionError(cls.reports[name])
        from itertools import product
        from autotqft.completion.subcategory import restrict_spec
        from autotqft.realization.tqft_interpretation_test import ising_presentation, presentation
        ising, fib = ising_presentation(), fibonacci_presentation()
        extension = product_spec(ising, fib)
        coordinates = dict(zip(product(ising['labels'], fib['labels']), extension['labels']))
        spin_cases = {
            'spin_abelian': (presentation('0010'), 'e12', ['0', 'e12']),
            'spin_nonabelian': (extension, coordinates['psi', '1'],
                [coordinates[a, b] for a in ('1', 'psi') for b in fib['labels']])}
        cls.spin_reports = {}
        for name, (extension, fermion, labels) in spin_cases.items():
            parent = restrict_spec(extension, labels)
            category, extension_root = cls.root/(name+'-category'), cls.root/(name+'-extension')
            for destination, spec in ((category, parent), (extension_root, extension)):
                destination.mkdir()
                proof = check(spec)
                if proof.outcome != 'PROVED':
                    raise AssertionError(proof.checks)
                RECORD.retain(proof, destination/RECORD.FILE)
            cls.originals[name] = {p.name: p.read_bytes() for p in category.iterdir() if p.is_file()}
            selection = cls.root/(name+'-selection.json')
            selection.write_text(json.dumps({'fermion': fermion, 'embedding': {label: label for label in labels}}))
            task = cls.root/(name+'-task')
            lattice_task.prepare_lattice_task(task, category_root=category, brief=cls.brief,
                spin_extension_root=extension_root, spin_selection=selection, spin_seconds=180)
            report = json.loads(lattice_task.read_task(task)[1]['spin.json'])
            if report['status'] != 'evaluated':
                raise AssertionError(report)
            cls.tasks[name], cls.spin_reports[name] = task, report

    def test_bulk_predictions_match_independent_modular_and_entropy_formulas(self):
        import math
        import numpy as np
        from autotqft.verification.tqft import physical_predictions

        d = (1 + math.sqrt(5))/2
        root = np.exp(2j*np.pi/3)
        for name, fermion, S, twists, total in [
                ('bosonic', False, [[1, 1], [1, -1]], [1, 1j], math.sqrt(2)),
                ('thirds', False, [[root**(-2*a*b) for b in range(3)] for a in range(3)],
                 [1, root, root], math.sqrt(3)),
                ('thirds_mirror', False, [[root**(2*a*b) for b in range(3)] for a in range(3)],
                 [1, root**2, root**2], math.sqrt(3)),
                ('abelian', True, [[1]], [1], 1),
                ('fermionic', True, [[1, d], [d, -1]], [1, np.exp(8j*np.pi/5)], math.sqrt(1+d*d))]:
            with self.subTest(theory=name):
                report = self.reports[name]
                data = report['interpretations']['fermionic_anyon' if fermion else 'bosonic_modular']['data']
                direct = physical_predictions(data, report['complete_presentation_reference'], report)
                view = tqft.numerical_predictions(direct)
                self.assertEqual(view['status'], 'available', view.get('reason'))
                self.assertEqual(view, tqft.numerical_predictions(report))
                for field, expected in [('normalized_S', np.array(S)/total),
                                        ('topological_T_squared' if fermion else 'topological_T', np.diag(twists))]:
                    matrix = view[field]
                    actual = np.array(matrix['real']) + 1j*np.array(matrix['imaginary'])
                    np.testing.assert_allclose(actual, expected, rtol=0, atol=2e-14)
                self.assertAlmostEqual(view['total_quantum_dimension'], total)
                self.assertAlmostEqual(view['topological_entanglement_entropy']['gamma_nats'], math.log(total))
                if fermion:
                    self.assertNotIn('topological_T', view)
                    for sector, row in view['torus_ground_space']['sectors'].items():
                        expected = {'total': len(S)}
                        if sector != '11':
                            expected.update(even=len(S), odd=0)
                        self.assertEqual(row['dimensions'], expected)
                else:
                    for example in view['closed_surface_ground_space']['examples']:
                        self.assertEqual(example['dimension'], len(S)**example['genus'])


    def test_notes_cannot_replace_the_computation_or_select_its_input(self):
        from autotqft.realization.tqft_qualification import PredictionSources
        fusion = lattice_task.read_task(self.tasks['fusion'])[1]['category.json']
        claim = deepcopy(self.reports['bosonic'])
        for field in ('retained_result_reference', 'complete_presentation_reference'):
            claim[field] = self.reports['fusion'][field]
        raw = json.dumps(claim).encode()
        task = self.output('nf-note')
        lattice_task.prepare_lattice_task(task, category_root=self.root/'fusion-category',
                                         brief=self.brief, interpretation=raw)
        sources = PredictionSources({'category': 'category', 'note': 'physical_interpretation'},
                                    {'category': fusion, 'note': raw})
        self.assertEqual(sources.index(), {})
        with self.assertRaisesRegex(ValueError, 'computed TQFT'):
            sources.read('note')
        with self.assertRaisesRegex(ValueError, 'not supplied JSON'):
            lattice_task.prepare_lattice_task(self.output('forged-result'),
                category_root=self.root/'fusion-category', brief=self.brief,
                resources=[('claim.json', 'topological_qualification', raw)])
        self.assertEqual(self.reports['fusion']['physical']['status'], 'unsupported')
        self.assertEqual(sources.resources['note'], raw)

    def test_results_are_read_without_repeating_the_mathematical_decision(self):
        from autotqft.realization.tqft_qualification import PredictionSources
        from autotqft.verification import qualification
        for name in ('bosonic', 'abelian', 'fermionic', 'thirds', 'thirds_mirror', 'nonunitary'):
            with self.subTest(theory=name):
                manifest, files, _ = lattice_task.read_task(self.tasks[name])
                sources = PredictionSources({e['name']: e['kind'] for e in manifest['files']}, files)
                with patch.object(qualification, 'physical_decision', side_effect=AssertionError('reclassified a result')):
                    read = sources.read('qualification.json')
                    self.assertEqual(read, self.reports[name])
                    self.assertEqual(sources.index()['qualification.json']['direct'], read['physical'])
                    preview = tqft.numerical_predictions(read)
                    self.assertEqual(preview['status'], 'inapplicable' if name == 'nonunitary' else 'available')
                self.assertIn('unitarizable', read)
        for report in self.spin_reports.values():
            self.assertTrue(report['extension_unitarizable']['value'])
            self.assertEqual(tqft.numerical_predictions(report)['status'], 'available')


    def output(self, name):
        return self.root/(self._testMethodName+'-'+name)

    def proposal(self, root, name='bosonic'):
        author = Worker(root/'proposal', 'lattice-proposal', self.tasks[name])
        self.addCleanup(author.close)
        model = Path(__file__).resolve().parents[3]/'harness/contracts/examples/lattice-v2/binary-cell.json'
        author.dispatch('lattice-proposal.write', {'name': 'model.json', 'text': model.read_text()})
        author.dispatch('lattice-proposal.write', {'name': 'source.md', 'text': 'Tiny density model, no topological realization claim.'})
        author.dispatch('lattice-proposal.propose', {'model': 'model.json', 'source': 'source.md',
                                                  'assembly_notes': ['Actual interface control.']})
        author.checkpoint()
        return model

    def test_explicit_operation_and_original_proofs_stay_read_only(self):
        for name in self.tasks:
            category = self.root/(name+'-category')
            with patch.object(tqft, 'qualify', side_effect=AssertionError('No implicit qualification')):
                lattice_task.prepare_lattice_task(self.output(name), category_root=category, brief=self.brief)
                lattice_task.read_task(self.tasks[name])
            self.assertEqual(self.originals[name],
                {p.name: p.read_bytes() for p in category.iterdir() if p.is_file()})

    def test_original_qualification_survives_public_pre_candidate_continuation(self):
        run = self.output('initial')
        worker = Worker(run, 'lattice-proposal', self.tasks['bosonic'])
        self.addCleanup(worker.close)
        worker.dispatch('lattice-proposal.decide', {'action': 'research',
            'reason': 'A concrete construction premise remains unresolved.', 'sources': ['inputs/brief.md']})
        worker.checkpoint()
        visits = []
        def launch(program, task, destination):
            manifest, files, _ = lattice_task.read_task(task)
            self.assertEqual(next(e['kind'] for e in manifest['files'] if e['name'] == 'qualification.json'),
                             'topological_qualification')
            visits.append(json.loads(files['qualification.json']))
            next_worker = Worker(destination, program, task)
            self.addCleanup(next_worker.close)
            described = next_worker.dispatch('lattice-proposal.describe', {})
            read = next_worker.dispatch('lattice-proposal.read', {
                'resource': 'inputs/qualification.json', 'json_path': ['interpretations', 'bosonic_modular']})
            self.assertEqual(json.loads(read['text'])['status'], 'PROVED')
            next_worker.dispatch('lattice-proposal.decide', {'action': 'stop',
                'stop_kind': 'complete_episode', 'reason': 'This interface control is complete.',
                'sources': ['inputs/brief.md'] + described['decision_guidance']['required_sources']})
            next_worker.checkpoint()
            return 0
        with patch.object(tqft, 'qualify', side_effect=AssertionError('No native replay on continuation')):
            result = research_loop.run_lattice_research(self.output('continued'),
                research_run=run, max_rounds=1, launch=launch)
        self.assertEqual(result['status'], 'research_episode_completed', result)
        self.assertEqual(visits, [self.reports['bosonic']])

    def test_bosonic_dimension_uses_explicit_branch_and_fermionic_count_needs_spin_surface(self):
        model = {'instance': {'shape': [2, 2], 'periodic': [True, True]}}
        observation = {'prefixes': [], 'candidate_q': []}
        report = self.reports['bosonic']
        automatic = finite_quantity_comparison('closed_surface_dimension', report, observation, model)
        self.assertEqual(automatic['predicted_dimension'], 2)
        result = finite_quantity_comparison('closed_surface_dimension', report, observation, model,
                                             qualification_branch='bosonic_modular')
        self.assertEqual(result['predicted_dimension'], 2)
        self.assertIsNone(result['ground_state_degeneracy'])
        for name, branch in [('bosonic', 'state_sum'), ('fermionic', 'fermionic_anyon'),
                             ('fermionic', 'bosonic_modular'), ('fusion', 'bosonic_modular')]:
            result = finite_quantity_comparison('closed_surface_dimension', self.reports[name],
                observation, model, qualification_branch=branch)
            self.assertEqual(result['status'], 'prediction_unavailable')
        data = self.reports['fermionic']['interpretations']['fermionic_anyon']['data']
        self.assertEqual(len(data['normalized_premodular_S']), 4)
        self.assertEqual(data['spin_TQFT'], 'not_selected')
        self.assertEqual(len(data['reduced']['normalized_S']), 2)
        self.assertNotIn('closed_surface_dimensions', data)
        self.assertNotIn('chiral_central_charge_mod_8', data)
        self.assertEqual(select_branch(self.reports['fusion'], 'bosonic_modular')['status'], 'UNRESOLVED')
        for sector in ('00', '01', '10', '11'):
            for parity in ('total', 'even', 'odd'):
                surface = {'sector': sector, 'parity': parity, 'physical_interpretation': 'Torus spin control.'}
                result = finite_quantity_comparison('closed_surface_dimension', self.reports['fermionic'],
                    observation, model, qualification_branch='fermionic_anyon', spin_surface=surface)
                if sector == '11' and parity != 'total':
                    self.assertEqual(result['status'], 'prediction_unavailable')
                else:
                    self.assertEqual(result['predicted_dimension'], 0 if parity == 'odd' else 2)
        for genus in (0,2):
            result = finite_quantity_comparison('closed_surface_dimension', self.reports['fermionic'],
                observation, model, qualification_branch='fermionic_anyon', spin_surface=surface, genus=genus)
            self.assertEqual(result['status'], 'prediction_unavailable')

    def test_producer_publishes_only_charge_residues_matching_the_exact_phase(self):
        from autotqft.verification.qualification import physical_decision
        for name, key in [('bosonic', 'chiral_central_charge_mod_8'), ('thirds', 'chiral_central_charge_mod_8'),
                          ('thirds_mirror', 'chiral_central_charge_mod_8'), ('abelian', 'chiral_central_charge_mod_half'),
                          ('fermionic', 'chiral_central_charge_mod_half')]:
            with self.subTest(name=name):
                report = deepcopy(self.reports[name])
                original = report['physical']
                self.assertEqual(physical_decision(report), original)
                self.assertIn('chiral_central_charge', original['observables'])
                data = report['interpretations'][original['branch']]['data']
                data[key] = {'rat': [0, 1] if data[key]['rat'][0] else [1, 4]}
                report['physical'] = physical_decision(report)
                self.assertEqual(report['physical']['status'], 'interpreted')
                self.assertNotIn(key, data)
                self.assertEqual(set(report['physical']['observables']),
                                 original['observables'].keys() - {'chiral_central_charge'})
                self.assertEqual(tqft.numerical_predictions(report, field=key)['status'], 'unavailable')
                self.assertEqual(tqft.numerical_predictions(report, field='topological_entanglement_entropy')['status'], 'available')

    def test_nonunitary_data_are_retained_but_not_a_unitary_physical_prediction(self):
        report = self.reports['nonunitary']
        branch = report['interpretations']['bosonic_modular']
        self.assertEqual(branch['status'], 'PROVED')
        self.assertIs(branch['unitary'], False)
        self.assertEqual(branch['data']['closed_surface_dimensions'],
                         [{'rat': [n, 1]} for n in [1, 2, 5, 15]])
        original = deepcopy(report)
        result = finite_quantity_comparison('modular_data', report, {}, {},
                                             qualification_branch='bosonic_modular')
        self.assertEqual(result['status'], 'prediction_unavailable')
        self.assertEqual(report, original)

    def test_modular_data_compare_without_a_legacy_interpretation_envelope(self):
        import numpy as np
        from autotqft.realization import topological_observables as topo
        # Independent semion matrices. This is a numerical algebra control,
        # not measurements from a physical model or anyon-label discovery.
        s = np.asarray([[1, 1], [1, -1]], dtype=np.complex128)/np.sqrt(2.)
        operation = np.diag(np.asarray([1, 1j], dtype=np.complex128)) @ s.conj().T
        measured = topo.modular_generator_candidates(topo.mapping_class_matrix(
            np.eye(2, dtype=np.complex128), operation), word='U*S^-1')
        record = {'status': 'computed', 'request': {'kind': 'mapping_class', 'generator_product': 'U*S^-1'},
                  'result': measured}
        result = finite_quantity_comparison('modular_data', self.reports['bosonic'], record, {},
            qualification_branch='bosonic_modular', tolerance=1e-10,
            correspondence={'target_indices': [0, 1], 's_direction': 'forward',
                            'twist_direction': 'forward', 'reason': 'Explicit algebra control.'})
        self.assertEqual(result['status'], 'compared', result)
        self.assertEqual(result['prediction_conventions']['subject'], 'given_braiding')
        self.assertNotIn('profile', self.reports['bosonic'])

    def test_public_comparison_and_cold_feedback_preserve_original_qualification(self):
        from autotqft.realization.legacy_study_test_support import Worker as TinyWorker, prepare_task
        from autotqft.realization.study_handoff_test import comparison_args

        root = self.output('chain'); root.mkdir()
        category = self.root/'bosonic-category'
        model = self.proposal(root)
        prepare_task(model, root/'num-input', {'max_dimension': 256, 'max_cells': 8,
                                             'max_runs': 1, 'quality_tolerance': 1e-9})
        numerical = TinyWorker(root/'numerical', 'numerical-study', numerical_task=root/'num-input')
        self.addCleanup(numerical.close)
        numerical.dispatch('numerical-study.create_experiment', {'shape': [1, 1], 'reason': 'Tiny complete spectral control.'})
        numerical.dispatch('numerical-study.run', {'experiment_id': 'p0001'})
        numerical.dispatch('numerical-study.analyze', {'observations': 'Complete tiny spectrum.',
            'limitations': 'No phase or scaling evidence.', 'next_questions': 'This interface control is complete.'})
        numerical.checkpoint()
        study_handoff.prepare_comparison_task(root/'cmp-input', proposal_run=root/'proposal',
            revision='r0001', category_root=category, numerical_run=root/'numerical')
        comparison = Worker(root/'comparison', 'target-comparison', comparison_task=root/'cmp-input')
        self.addCleanup(comparison.close)
        session = comparison.comparison_session
        predictions = comparison.dispatch('target-comparison.describe', {})['tqft_predictions']
        self.assertEqual(predictions['inputs/qualification.json'], tqft.report_index(self.reports['bosonic']))
        run_ref = session.index['numerical']['runs'][0]
        run = json.loads(session.resources['inputs/'+session.index['numerical_resources'][run_ref['resource']]['name']])
        observation = 'inputs/'+session.index['numerical_resources'][run['prefixes']['resource']]['name']
        request = {'quantity': 'closed_surface_dimension', 'prediction': 'inputs/qualification.json',
                   'observation': observation, 'qualification_branch': 'bosonic_modular'}
        answer = comparison.dispatch('target-comparison.compare_quantity',
            {key: value for key, value in request.items() if key != 'qualification_branch'})
        record = json.loads(session.resources[answer['resource']])
        self.assertEqual(record['predicted_dimension'], 2)
        self.assertEqual(record['qualification_selection']['subject'], 'given_braiding')
        args = comparison_args(comparison)
        args['comparisons'][0]['target_resources'] = ['inputs/qualification.json']
        comparison.dispatch('target-comparison.assess', args); comparison.checkpoint()
        with patch.object(tqft, 'qualify', side_effect=AssertionError('Cold receiving cannot rerun mathematics')):
            reopened = study_handoff.reopen_comparison(root/'comparison')
            self.assertEqual(len(reopened['quantity_files']), 1)
            study_handoff.prepare_feedback_task(root/'feedback-input', comparison_run=root/'comparison')
            manifest, files, _ = lattice_task.read_task(root/'feedback-input')
        self.assertEqual(json.loads(files['qualification.json']), self.reports['bosonic'])
        self.assertEqual(next(e['kind'] for e in manifest['files'] if e['name'] == 'qualification.json'),
                         'topological_qualification')

    def test_ordinary_file_host_exposes_qualification_only_to_comparison_and_feedback(self):
        for name in ('bosonic', 'abelian', 'fermionic', 'spin_nonabelian'):
            with self.subTest(name=name):
                self.ordinary_file_host_receiving(name)

    def ordinary_file_host_receiving(self, name):
        from autotqft.realization import research_host
        from autotqft.realization.lattice_program_test import candidate_ref

        root = self.output('host-'+name); root.mkdir()
        self.proposal(root, name)
        category = self.root/(name+'-category')
        candidate = study_handoff.reopen_proposal(root/'proposal', 'r0001', category)
        _, originals, _ = lattice_task.read_task(self.tasks[name])
        prediction_file = 'spin.json' if name.startswith('spin_') else 'qualification.json'
        expected = originals[prediction_file]
        observed = []
        def launch(program, task, run, **options):
            if program == 'research-files':
                role = run.name.split('-')[0]
                grants = json.loads(task.read_bytes())
                paths = [Path(p) for p in grants['read_paths']]
                contents = [p.read_bytes() for p in paths if p.is_file()]
                if role == 'numerical':
                    self.assertNotIn(expected, contents)
                    self.assertNotIn(study_handoff.TQFT_COMPARISON_GUIDANCE, options['prompt'])
                    for path in paths:
                        self.assertFalse(category.is_relative_to(path))
                        self.assertFalse((root/'proposal').is_relative_to(path))
                else:
                    self.assertIn(expected, contents)
                    self.assertIn(study_handoff.TQFT_COMPARISON_GUIDANCE, options['prompt'])
                workspace = Path(grants['workspace'])
                (workspace/'report.md').write_text('Scripted transport delivery; no scientific finding.')
                report = research_host.selected_file(workspace/'report.md')
                research_host.store(run/'delivered.json', {'file': report['file'],
                    'sha256': report['sha256'], 'bytes': report['byte_count'], 'files': {}})
                observed.append(role)
            else:
                _, files, _ = lattice_task.read_task(task)
                self.assertEqual(files[prediction_file], expected)
                worker = Worker(run, program, task); self.addCleanup(worker.close)
                required = worker.dispatch('lattice-proposal.describe', {})['decision_guidance']['required_sources']
                worker.dispatch('lattice-proposal.decide', {'action': 'stop', 'stop_kind': 'complete_episode',
                    'candidate': candidate_ref(worker, 'previous'), 'sources': required,
                    'reason': 'The scripted receiving control is complete, without a phase claim.'})
                worker.checkpoint(); observed.append('feedback')
            return 0
        runtime = {'read_paths': [], 'python': sys.executable, 'runtime_paths': [],
                   'pool': str(root/'pool'), 'environment': {}}
        host = research_host.Host(runtime, launch=launch)
        episode = host.prepare(root/'episode', candidate, None, category)
        with patch.object(tqft, 'qualify', side_effect=AssertionError('Receiving starts no qualification')):
            cold = research_host.Host(runtime, launch=launch)
            result = cold.episode(episode)
        self.assertEqual(result['status'], 'feedback_ready', result)
        self.assertEqual(observed, ['numerical', 'comparison', 'feedback'])


    def test_binding_and_original_result_bytes_must_survive(self):
        _, files, _ = lattice_task.read_task(self.tasks['bosonic'])
        category = json.loads(files['category.json'])
        report = self.reports['bosonic']
        for field in ['retained_result_reference', 'complete_presentation_reference']:
            changed = deepcopy(report); changed[field] = {}
            with self.assertRaises(ValueError):
                read_bound_result(json.dumps(changed).encode(), category)
        # Any modification is rejected by the existing original-resource binding,
        # regardless of whether it changes metadata, an exact coefficient or a decision.
        task = self.output('byte-integrity')
        manifest = lattice_task.freeze_task(task, role='lattice_proposer',
            files={key: (next(e['kind'] for e in lattice_task.read_task(self.tasks['bosonic'])[0]['files']
                             if e['name'] == key), files[key]) for key in ('category.json', 'brief.md', 'qualification.json')})
        from autotqft.lattice.materials_test import fixture_file
        path = fixture_file(task/'qualification.json')
        original = path.read_bytes()
        for field in ('unitarizable', 'checks', 'physical'):
            changed = deepcopy(report); changed[field] = {}
            path.write_bytes(json.dumps(changed).encode())
            with self.assertRaises(ValueError):
                lattice_task.read_task(task)
            path.write_bytes(original)
        self.assertEqual(lattice_task.read_task(task)[1]['qualification.json'], original)

    def test_nonpointed_orbit_data_and_spin_residues_use_original_coordinates(self):
        import math
        import numpy as np
        from autotqft.realization.fermion_comparison_test import FermionOrbitComparisonTest
        target = self.reports['fermionic']
        data = target['interpretations']['fermionic_anyon']['data']
        correspondence = FermionOrbitComparisonTest.correspondence({'derived_data': data})
        phi = (1+math.sqrt(5))/2
        s = np.asarray([[1, phi], [phi, -1]])/math.sqrt(1+phi**2)
        t2 = np.exp(2j*np.pi*np.asarray([0., .8]))
        original = deepcopy(target)
        result = selected_quantity_comparison('fermion_orbit_data', target,
            {'s': s, 'twist_squares': t2}, qualification_branch='fermionic_anyon',
            correspondence=correspondence, tolerance=1e-12)
        self.assertEqual(result['status'], 'compared', result)
        self.assertTrue(all(row['within_comparison_tolerance'] for row in result['quantities'].values()))
        wrong = selected_quantity_comparison('fermion_orbit_data', target, {'s': s/math.sqrt(2)},
            qualification_branch='fermionic_anyon', correspondence=correspondence, tolerance=1e-12)
        self.assertFalse(wrong['quantities']['s']['within_comparison_tolerance'])
        spins = selected_quantity_comparison('topological_spins', target, [0., .4],
            qualification_branch='fermionic_anyon', tolerance=1e-12,
            correspondence={'target_indices': [0, 1], 'period': .5, 'direction': 'forward',
                            'physical_interpretation': 'Independent Fibonacci orbit spin residues, algebra control.'})
        self.assertTrue(spins['within_comparison_tolerance'], spins)
        self.assertEqual(target, original)

    def test_central_charge_congruence_does_not_supply_an_absolute_lift(self):
        correspondence = {'meaning': 'congruence_mod_8', 'orientation': 'forward',
                          'physical_interpretation': 'Independent semion central-charge algebra control.'}
        for observed, orientation in [(9., 'forward'), (-1., 'reversed')]:
            result = selected_quantity_comparison('chiral_central_charge', self.reports['bosonic'], observed,
                qualification_branch='bosonic_modular', correspondence={**correspondence, 'orientation': orientation},
                tolerance=1e-12)
            self.assertTrue(result['within_comparison_tolerance'])
            self.assertIsNone(result['absolute_chiral_central_charge'])
        result = selected_quantity_comparison('chiral_central_charge', self.reports['bosonic'], 1.,
            qualification_branch='bosonic_modular', correspondence={**correspondence, 'meaning': 'absolute'})
        self.assertEqual(result['status'], 'prediction_unavailable')
        large = selected_quantity_comparison('chiral_central_charge', self.reports['bosonic'], 1e308,
            qualification_branch='bosonic_modular', correspondence=correspondence, tolerance=1e-12)
        self.assertEqual(large['max_entry_discrepancy'], 1.)
        self.assertFalse(large['within_comparison_tolerance'])
        result = selected_quantity_comparison('chiral_central_charge', self.reports['fermionic'], 2.8,
            qualification_branch='fermionic_anyon', correspondence=correspondence)
        self.assertEqual(result['status'], 'prediction_unavailable')
        for direction, measured in (('forward',2.8), ('reversed',-3.3)):
            result = selected_quantity_comparison('chiral_central_charge', self.reports['fermionic'], measured,
                qualification_branch='fermionic_anyon', correspondence={**correspondence,
                    'orientation':direction, 'meaning':'congruence_mod_half'}, tolerance=1e-12)
            self.assertEqual(result['comparison_period'], 0.5)
            self.assertTrue(result['within_comparison_tolerance'])
            self.assertIsNone(result['absolute_chiral_central_charge'])
        for observed in [float('nan'), float('inf'), [1.], 1j]:
            with self.subTest(observed=observed), self.assertRaises(ValueError):
                selected_quantity_comparison('chiral_central_charge', self.reports['bosonic'], observed,
                    qualification_branch='bosonic_modular', correspondence=correspondence)

    @staticmethod
    def spin_correspondence(operation='S', source='11', target='11', parity='odd', indices=(0, 1)):
        return {'operation': operation, 'direction': 'forward', 'source_sector': source,
            'target_sector': target, 'parity': parity, 'source_indices': list(indices),
            'target_indices': list(indices), 'coordinates': 'original_producer_bases',
            'physical_interpretation': 'Independent product-theory algebra in the original splitting bases; no microscopic assertion.'}

    def test_selected_spin_maps_preserve_sectors_parity_and_unavailable_blocks(self):
        import math
        import numpy as np
        target = self.spin_reports['spin_nonabelian']
        phi = (1+math.sqrt(5))/2
        s = (1-1j)/math.sqrt(2)*np.asarray([[1, phi], [phi, -1]])/math.sqrt(1+phi**2)
        correspondence = self.spin_correspondence()
        result = selected_quantity_comparison('spin_mapping_class', target, s,
            qualification_branch='spin_torus', correspondence=correspondence, tolerance=1e-12)
        self.assertTrue(result['within_comparison_tolerance'], result)
        changed = deepcopy(target)
        changed['data']['mapping_class_actions_complete'] = False
        changed['data']['maps']['S']['11']['odd'] = {'status': 'UNRESOLVED', 'matrix': None,
            'reason': 'Injected producer nonresult, not a scientific negative.'}
        preview = tqft.numerical_predictions(changed)
        self.assertEqual(preview['status'], 'available')
        self.assertIsNone(preview['maps']['S']['11']['odd']['matrix'])
        self.assertEqual(preview['torus_ground_space']['sectors']['11']['dimensions']['odd'], 2)
        self.assertEqual(select_branch(changed, 'spin_torus')['status'], changed['status'])
        result = selected_quantity_comparison('spin_mapping_class', changed, s,
            qualification_branch='spin_torus', correspondence=correspondence)
        self.assertEqual(result['status'], 'prediction_unavailable')
        even = selected_quantity_comparison('spin_mapping_class', changed, s,
            qualification_branch='spin_torus', correspondence=self.spin_correspondence(source='00', target='00', parity='even'))
        self.assertEqual(even['status'], 'compared_conditionally')
        self.assertFalse(even['mapping_class_actions_complete'])
        wrong = selected_quantity_comparison('spin_mapping_class', self.spin_reports['spin_abelian'], [[1.]],
            qualification_branch='spin_torus', correspondence=self.spin_correspondence('T', '00', '00', 'even', (0,)))
        self.assertEqual(wrong['status'], 'correspondence_conflict')
        right = selected_quantity_comparison('spin_mapping_class', self.spin_reports['spin_abelian'], [[1.]],
            qualification_branch='spin_torus', correspondence=self.spin_correspondence('T', '00', '01', 'even', (0,)),
            tolerance=1e-12)
        self.assertTrue(right['within_comparison_tolerance'])
        surface = {'sector': '11', 'parity': 'odd', 'physical_interpretation': 'Algebraic parity-resolved torus control.'}
        dimension = finite_quantity_comparison('closed_surface_dimension', changed, {'prefixes': []},
            {'instance': {'shape': [2, 2], 'periodic': [True, True]}},
            qualification_branch='spin_torus', spin_surface=surface)
        self.assertEqual(dimension['predicted_dimension'], 2)
        self.assertIsNone(dimension['ground_state_degeneracy'])
        self.assertEqual(finite_quantity_comparison('closed_surface_dimension', changed, {}, {},
            qualification_branch='spin_torus')['status'], 'prediction_unavailable')

    def test_nonorthonormal_spin_inverse_is_not_an_adjoint(self):
        import numpy as np
        from autotqft.backends.exact_algebraic import decode, serialize
        import sympy
        # Synthetic coordinate change tests consumer arithmetic only. Native
        # producer gauge qualification is independently covered by spin_test.
        target = deepcopy(self.spin_reports['spin_nonabelian'])
        block = target['data']['maps']['S']['11']['odd']
        scales = [sympy.Integer(1), sympy.Integer(3)]
        block['matrix'] = [[serialize(decode(value)*scales[j]/scales[i])
                            for j, value in enumerate(row)] for i, row in enumerate(block['matrix'])]
        matrix = np.array([[complex(decode(v)) for v in row] for row in block['matrix']])
        expected = np.linalg.inv(matrix)
        self.assertGreater(np.max(np.abs(expected-matrix.conj().T)), 1.)
        result = selected_quantity_comparison('spin_mapping_class', target, expected,
            qualification_branch='spin_torus', correspondence={**self.spin_correspondence(), 'direction': 'inverse'},
            tolerance=1e-12)
        self.assertTrue(result['within_comparison_tolerance'])

    def test_original_spin_refinement_binding_and_continuation(self):
        name = 'spin_nonabelian'
        _, files, _ = lattice_task.read_task(self.tasks[name])
        category, report = json.loads(files['category.json']), self.spin_reports[name]
        for field in ['retained_result_reference', 'complete_presentation_reference']:
            changed = deepcopy(report); changed[field] = {}
            with self.subTest(field=field), self.assertRaises(ValueError):
                read_bound_result(json.dumps(changed).encode(), category)
        run = self.output('spin-research')
        worker = Worker(run, 'lattice-proposal', self.tasks[name]); self.addCleanup(worker.close)
        worker.dispatch('lattice-proposal.decide', {'action': 'research', 'reason': 'A physical bridge remains unresolved.',
                                                  'sources': ['inputs/spin.json']})
        worker.checkpoint()
        def launch(program, task, destination):
            _, inputs, _ = lattice_task.read_task(task)
            self.assertEqual(json.loads(inputs['spin.json']), report)
            next_worker = Worker(destination, program, task); self.addCleanup(next_worker.close)
            required = next_worker.dispatch('lattice-proposal.describe', {})['decision_guidance']['required_sources']
            next_worker.dispatch('lattice-proposal.decide', {'action': 'stop', 'stop_kind': 'complete_episode',
                'reason': 'The selected receiving control is complete.', 'sources': ['inputs/spin.json']+required})
            next_worker.checkpoint()
            return 0
        with patch.object(tqft, 'qualify_spin', side_effect=AssertionError('No spin replay on receiving')):
            result = research_loop.run_lattice_research(self.output('spin-continued'), research_run=run,
                                                        max_rounds=1, launch=launch)
        self.assertEqual(result['status'], 'research_episode_completed', result)

    def test_actual_entropy_receiving_for_bosonic_abelian_and_nonabelian_fermionic_targets(self):
        from autotqft.realization.legacy_study_test_support import Worker as TinyWorker, prepare_task
        from autotqft.realization.study_handoff_test import comparison_args
        for name, branch in [('bosonic', 'bosonic_modular'), ('abelian', 'fermionic_anyon'),
                             ('fermionic', 'fermionic_anyon'), ('spin_nonabelian', 'spin_torus')]:
            with self.subTest(name=name):
                root = self.output('entropy-'+name); root.mkdir()
                model = self.proposal(root, name)
                prepare_task(model, root/'num-input', {'max_dimension': 256, 'max_cells': 8,
                    'max_runs': 1, 'quality_tolerance': 1e-9})
                numerical = TinyWorker(root/'numerical', 'numerical-study', numerical_task=root/'num-input')
                self.addCleanup(numerical.close)
                numerical.dispatch('numerical-study.create_experiment', {'shape': [2, 1],
                    'reason': 'Complete tiny product-state entropy control, not a topological realization.'})
                numerical.dispatch('numerical-study.run', {'experiment_id': 'p0001'})
                measurement = numerical.dispatch('numerical-study.measure', {'experiment_id': 'p0001', 'kind': 'tee',
                    'qs': [1], 'regions': [[0], [1], [2]], 'construction': 'kitaev_preskill',
                    'memory_bytes': 256*1024**2, 'reason': 'Finite product-state subtraction; no bulk interpretation.'})
                numerical.dispatch('numerical-study.analyze', {'observations': 'Actual finite product-state entropy.',
                    'limitations': 'No realization, scale or phase claim.', 'next_questions': 'This receiving control is complete.'})
                numerical.checkpoint()
                study_handoff.prepare_comparison_task(root/'cmp-input', proposal_run=root/'proposal', revision='r0001',
                    category_root=self.root/(name+'-category'), numerical_run=root/'numerical')
                comparison = Worker(root/'comparison', 'target-comparison', comparison_task=root/'cmp-input')
                self.addCleanup(comparison.close)
                session = comparison.comparison_session
                observed = 'inputs/'+session.index['numerical_resources'][measurement['resource']]['name']
                predicted = 'inputs/'+('spin.json' if branch == 'spin_torus' else 'qualification.json')
                answer = comparison.dispatch('target-comparison.compare_quantity', {'quantity': 'tee_gamma',
                    'prediction': predicted, 'observation': observed, 'qualification_branch': branch})
                record = json.loads(session.resources[answer['resource']])
                self.assertEqual(record['status'], 'compared', record)
                self.assertEqual(record['states'][0]['observed_gamma_nats'], 0.)
                self.assertEqual(record['physical_regime'], 'not_established_by_this_comparison')
                args = comparison_args(comparison); args['comparisons'][0]['target_resources'] = [predicted]
                comparison.dispatch('target-comparison.assess', args); comparison.checkpoint()
                with patch.object(tqft, 'qualify', side_effect=AssertionError('No category replay')), patch.object(
                        tqft, 'qualify_spin', side_effect=AssertionError('No spin replay')):
                    self.assertEqual(len(study_handoff.reopen_comparison(root/'comparison')['quantity_files']), 1)
                    study_handoff.prepare_feedback_task(root/'feedback-input', comparison_run=root/'comparison')
                    _, feedback, _ = lattice_task.read_task(root/'feedback-input')
                original = self.spin_reports[name] if branch == 'spin_torus' else self.reports[name]
                self.assertEqual(json.loads(feedback[predicted.removeprefix('inputs/')]), original)

    def test_public_selected_arrays_keep_original_paths_discrepancies_and_cold_bindings(self):
        import math
        import numpy as np
        from autotqft.realization.legacy_study_test_support import Worker as TinyWorker, prepare_task
        from autotqft.realization.study_handoff_test import comparison_args
        from autotqft.realization.fermion_comparison_test import FermionOrbitComparisonTest
        from autotqft.realization.observables import matrix_record
        from autotqft.realization.lattice_task import binding, json_text
        root = self.output('selected-arrays'); root.mkdir()
        model = self.proposal(root, 'fermionic')
        prepare_task(model, root/'num-input', {'max_dimension': 256, 'max_cells': 8,
                                             'max_runs': 1, 'quality_tolerance': 1e-9})
        numerical = TinyWorker(root/'numerical', 'numerical-study', numerical_task=root/'num-input')
        self.addCleanup(numerical.close)
        numerical.dispatch('numerical-study.create_experiment', {'shape': [1, 1], 'reason': 'Tiny interface control.'})
        numerical.dispatch('numerical-study.run', {'experiment_id': 'p0001'})
        numerical.dispatch('numerical-study.analyze', {'observations': 'Complete product-space spectrum.',
            'limitations': 'No topological realization.', 'next_questions': 'Control complete.'})
        numerical.checkpoint()
        study_handoff.prepare_comparison_task(root/'cmp-input', proposal_run=root/'proposal', revision='r0001',
            category_root=self.root/'fermionic-category', numerical_run=root/'numerical')
        # This additional frozen resource is an explicit algebra/transport
        # fixture, not an assertion that the tiny model measured modular data.
        phi = (1+math.sqrt(5))/2
        s = np.asarray([[1, phi], [phi, -1]])/math.sqrt(1+phi**2)
        raw = json_text({'scope': 'Independent algebra control, not a microscopic measurement.',
            'arrays': {'S': matrix_record(s), 'wrong_S': matrix_record(s/math.sqrt(2)),
                       'T2': matrix_record(np.exp(2j*np.pi*np.asarray([0., .8]))[:, None])}}).encode()
        manifest, inputs, _ = lattice_task.read_task(root/'cmp-input', role='target_comparison')
        files = {e['name']: (e['kind'], inputs.selected(e['name'])) for e in manifest['files']}
        index = json.loads(inputs['handoff.json'])
        index['numerical_resources']['extractions/observables.json'] = {
            'name': 'extracted.json', **binding(raw),
            'extracted_paths': [['arrays', field] for field in ('S', 'wrong_S', 'T2')]}
        files['extracted.json'] = ('numerical_evidence', raw)
        files['handoff.json'] = ('reference', json_text(index).encode())
        lattice_task.freeze_task(root/'cmp-controls', role='target_comparison', files=files)
        worker = Worker(root/'comparison', 'target-comparison', comparison_task=root/'cmp-controls')
        self.addCleanup(worker.close)
        data = self.reports['fermionic']['interpretations']['fermionic_anyon']['data']
        correspondence = FermionOrbitComparisonTest.correspondence({'derived_data': data})
        request = {'quantity': 'fermion_orbit_data', 'prediction': 'inputs/qualification.json',
            'qualification_branch': 'fermionic_anyon', 'observation': 'inputs/extracted.json',
            'observation_paths': {'s': ['arrays', 'S'], 'twist_squares': ['arrays', 'T2']},
            'correspondence': correspondence, 'tolerance': 1e-12}
        reply = worker.dispatch('target-comparison.compare_quantity', request)
        record = json.loads(worker.comparison_session.resources[reply['resource']])
        self.assertTrue(all(row['within_comparison_tolerance'] for row in record['quantities'].values()))
        self.assertEqual(record['request'], request)
        bad = {**request, 'observation_paths': {'s': ['arrays', 'wrong_S']}}
        reply = worker.dispatch('target-comparison.compare_quantity', bad)
        record = json.loads(worker.comparison_session.resources[reply['resource']])
        self.assertFalse(record['quantities']['s']['within_comparison_tolerance'])
        for paths in [{'s': ['arrays', 'absent']}, {'s': ['arrays', 0]}]:
            with self.subTest(paths=paths), self.assertRaises(WorkerRefused):
                worker.dispatch('target-comparison.compare_quantity', {**request, 'observation_paths': paths})
        self.assertEqual(len(worker.comparison_session.ledger['quantity_comparisons']), 2)
        assessment = comparison_args(worker)
        assessment['comparisons'][0]['target_resources'] = ['inputs/qualification.json']
        worker.dispatch('target-comparison.assess', assessment); worker.checkpoint()
        with patch.object(tqft, 'qualify', side_effect=AssertionError('No cold mathematics')):
            reopened = study_handoff.reopen_comparison(root/'comparison')
            self.assertEqual(len(reopened['quantity_files']), 2)
            study_handoff.prepare_feedback_task(root/'feedback', comparison_run=root/'comparison')
        _, feedback, _ = lattice_task.read_task(root/'feedback')
        self.assertIn(raw, feedback.values())

    def selected_comparison_control(self, name, observations, *, prediction=None, alternative=False,
                                    alternative_prediction=None):
        """Public transport of declared algebra controls, not measured phase data."""
        from autotqft.realization.legacy_study_test_support import Worker as TinyWorker, prepare_task
        from autotqft.realization.lattice_task import binding, json_text
        root = Path(tempfile.mkdtemp(prefix=self.output(name).name+'-', dir=self.root))
        model = self.proposal(root, name)
        prepare_task(model, root/'num-input', {'max_dimension': 256, 'max_cells': 8,
                                             'max_runs': 1, 'quality_tolerance': 1e-9})
        numerical = TinyWorker(root/'numerical', 'numerical-study', numerical_task=root/'num-input')
        self.addCleanup(numerical.close)
        numerical.dispatch('numerical-study.create_experiment', {'shape': [1, 1], 'reason': 'Tiny transport control.'})
        numerical.dispatch('numerical-study.run', {'experiment_id': 'p0001'})
        numerical.dispatch('numerical-study.analyze', {'observations': 'Complete tiny spectrum.',
            'limitations': 'No microscopic phase or modular measurement.', 'next_questions': 'None for transport.'})
        numerical.checkpoint()
        study_handoff.prepare_comparison_task(root/'cmp-input', proposal_run=root/'proposal', revision='r0001',
            category_root=self.root/(name+'-category'), numerical_run=root/'numerical')
        manifest, inputs, _ = lattice_task.read_task(root/'cmp-input', role='target_comparison')
        files = {e['name']: (e['kind'], inputs.selected(e['name'])) for e in manifest['files']}
        prediction_name = 'spin.json' if name.startswith('spin_') else 'qualification.json'
        if prediction is not None:
            files[prediction_name] = ('topological_qualification', json_text(prediction).encode())
        if alternative:
            # Default: same original category under a different correspondence.
            # A supplied alternative can instead retain its own original theory.
            files['alternative.json'] = ('reference', files[prediction_name][1] if alternative_prediction is None
                                         else json_text(alternative_prediction).encode())
        raw = json_text({'scope': 'Independent algebra/coordinate control only.', 'observations': observations}).encode()
        index = json.loads(inputs['handoff.json'])
        index['numerical_resources']['extractions/observables.json'] = {
            'name': 'extracted.json', **binding(raw),
            'extracted_paths': [['observations', i, *tail] for i, item in enumerate(observations)
                for tail in ([(), *((k,) for k in item)] if isinstance(item, dict) and 's' in item else [()])]}
        files['extracted.json'] = ('numerical_evidence', raw)
        files['handoff.json'] = ('reference', json_text(index).encode())
        lattice_task.freeze_task(root/'cmp-controls', role='target_comparison', files=files)
        worker = Worker(root/'comparison', 'target-comparison', comparison_task=root/'cmp-controls')
        self.addCleanup(worker.close)
        return worker, {'prediction': 'inputs/'+prediction_name, 'observation': 'inputs/extracted.json'}

    def retain_selected_controls(self, worker, prediction, count):
        from autotqft.realization.study_handoff_test import comparison_args
        assessment = comparison_args(worker)
        assessment['comparisons'][0]['target_resources'] = [prediction]
        worker.dispatch('target-comparison.assess', assessment); worker.checkpoint()
        with patch.object(tqft, 'qualify', side_effect=AssertionError('No cold theory recomputation')):
            reopened = study_handoff.reopen_comparison(worker.run_root)
            self.assertEqual(len(reopened['quantity_files']), count)
            study_handoff.prepare_feedback_task(worker.run_root.parent/'feedback', comparison_run=worker.run_root)

    def test_public_circular_comparison_preserves_small_signed_residuals(self):
        import numpy as np
        cases = [('bosonic', 'bosonic_modular', 'chiral_central_charge', 1.,
                  {'meaning': 'congruence_mod_8', 'orientation': 'forward',
                   'physical_interpretation': 'Independent central-charge arithmetic control.'}),
                 ('fermionic', 'fermionic_anyon', 'topological_spins', .4,
                  {'target_indices': [0, 1], 'period': .5, 'direction': 'forward',
                   'physical_interpretation': 'Independent spin-residue arithmetic control.'})]
        for name, branch, quantity, target, correspondence in cases:
            with self.subTest(quantity=quantity):
                values = [np.nextafter(target, -np.inf), np.nextafter(target, np.inf)]
                observed = values if quantity == 'chiral_central_charge' else [[0., v] for v in values]
                if quantity == 'topological_spins':
                    observed += [[-1e-20, target], [1e-20, target]]
                worker, base = self.selected_comparison_control(name, observed)
                for i, value in enumerate(observed):
                    reply = worker.dispatch('target-comparison.compare_quantity', {**base,
                        'quantity': quantity, 'qualification_branch': branch,
                        'observation_path': ['observations', i], 'correspondence': correspondence,
                        'tolerance': 1e-22})
                    result = json.loads(worker.comparison_session.resources[reply['resource']])
                    expected = abs(values[i]-target) if i < 2 else 1e-20
                    self.assertEqual(result['max_entry_discrepancy'], expected)
                    self.assertFalse(result['within_comparison_tolerance'])
                self.retain_selected_controls(worker, base['prediction'], len(observed))

    def test_public_integral_float_indices_preserve_declared_order(self):
        from autotqft.backends.exact_algebraic import decode
        from autotqft.realization.observables import matrix_record
        import numpy as np
        target = self.spin_reports['spin_nonabelian']
        matrix = np.array([[complex(decode(v)) for v in row] for row in target['data']['maps']['S']['11']['odd']['matrix']])
        controls = [('fermionic', 'fermionic_anyon', 'topological_spins', [.4, 0.],
                     {'target_indices': [1., 0.], 'period': .5, 'direction': 'forward',
                      'physical_interpretation': 'Declared reversed label order, algebra control.'}),
                    ('spin_nonabelian', 'spin_torus', 'spin_mapping_class', matrix_record(matrix[::-1, ::-1]),
                     {**self.spin_correspondence(), 'source_indices': [1., 0.], 'target_indices': [1., 0.]})]
        for name, branch, quantity, observation, correspondence in controls:
            with self.subTest(quantity=quantity):
                worker, base = self.selected_comparison_control(name, [observation])
                request = {**base, 'quantity': quantity, 'qualification_branch': branch,
                    'observation_path': ['observations', 0], 'correspondence': correspondence, 'tolerance': 1e-12}
                reply = worker.dispatch('target-comparison.compare_quantity', request)
                result = json.loads(worker.comparison_session.resources[reply['resource']])
                self.assertTrue(result['within_comparison_tolerance'])
                self.assertEqual(result['request'], request)
                with self.assertRaises(WorkerRefused):
                    worker.dispatch('target-comparison.compare_quantity', {**request,
                        'correspondence': {**correspondence, 'target_indices': [1., .5]}})
                self.retain_selected_controls(worker, base['prediction'], 1)

    def test_public_circular_comparison_across_period_representatives(self):
        from fractions import Fraction
        import numpy as np
        controls = [
            ('bosonic', 'bosonic_modular', 'chiral_central_charge', -1., 8.,
             {'meaning': 'congruence_mod_8', 'orientation': 'reversed',
              'physical_interpretation': 'Independent reversed-orientation congruence control.'}),
            ('bosonic', 'bosonic_modular', 'topological_spins', -.25, 1.,
             {'target_indices': [0, 1], 'period': 1, 'direction': 'inverse',
              'physical_interpretation': 'Independent inverse-twist congruence control.'}),
            ('fermionic', 'fermionic_anyon', 'topological_spins', .4, .5,
             {'target_indices': [0, 1], 'period': .5, 'direction': 'forward',
              'physical_interpretation': 'Independent fermion-orbit congruence control.'})]
        for name, branch, quantity, target, period, correspondence in controls:
            with self.subTest(quantity=quantity, period=period):
                lifts = [target+period, target-period]
                values = [v for lift in lifts for v in (lift, np.nextafter(lift, -np.inf), np.nextafter(lift, np.inf))]
                values += [np.finfo(float).max, -np.finfo(float).max]
                observations = values if quantity == 'chiral_central_charge' else [[0., v] for v in values]
                worker, base = self.selected_comparison_control(name, observations)
                for i, observed in enumerate(values):
                    reply = worker.dispatch('target-comparison.compare_quantity', {**base,
                        'quantity': quantity, 'qualification_branch': branch,
                        'observation_path': ['observations', i], 'correspondence': correspondence,
                        'tolerance': 1e-22})
                    result = json.loads(worker.comparison_session.resources[reply['resource']])
                    difference = Fraction(float(observed))-Fraction(target)
                    quotient = (2*difference+Fraction(period))//(2*Fraction(period))
                    expected = abs(float(difference-quotient*Fraction(period)))
                    self.assertEqual(result['max_entry_discrepancy'], expected)
                    self.assertEqual(result['within_comparison_tolerance'], expected <= 1e-22)
                    self.assertFalse(result['floating_point_certified'])
                self.retain_selected_controls(worker, base['prediction'], len(values))

    def test_public_selected_discrimination_and_cold_feedback(self):
        from autotqft.backends.exact_algebraic import decode
        from autotqft.realization.observables import matrix_record
        from autotqft.realization.study_handoff_test import comparison_args
        import numpy as np
        orbit = self.reports['fermionic']['interpretations']['fermionic_anyon']['data']['reduced']
        s = [[complex(decode(v)) for v in row] for row in orbit['normalized_S']]
        t = [[complex(decode(v))] for v in orbit['twist_squares']]
        spin = self.spin_reports['spin_nonabelian']['data']['maps']['S']['11']['odd']['matrix']
        controls = [
            ('bosonic', 'bosonic_modular', 'chiral_central_charge', 1.,
             {'meaning': 'congruence_mod_8', 'orientation': 'forward', 'physical_interpretation': 'Algebra control.'},
             {'orientation': 'reversed'}),
            ('bosonic', 'bosonic_modular', 'topological_spins', [0., .25],
             {'target_indices': [0, 1], 'period': 1, 'direction': 'forward', 'physical_interpretation': 'Algebra control.'},
             {'direction': 'inverse'}),
            ('fermionic', 'fermionic_anyon', 'fermion_orbit_data',
             {'s': matrix_record(np.array(s)), 'twist_squares': matrix_record(np.array(t))},
             {'representatives': orbit['representatives'], 'basis': 'Original independent algebra basis.',
              's': {'direction': 'forward', 'normalization': 'unitary_fermion_orbits', 'physical_interpretation': 'Algebra control.'},
              'twist_squares': {'direction': 'forward', 'physical_interpretation': 'Algebra control.'}},
             {'twist_squares': {'direction': 'inverse', 'physical_interpretation': 'Algebra control.'}}),
            ('spin_nonabelian', 'spin_torus', 'spin_mapping_class',
             matrix_record(np.array([[complex(decode(v)) for v in row] for row in spin])),
             self.spin_correspondence(), {'source_indices': [1, 0]})]
        for name, branch, quantity, observation, correspondence, change in controls:
            with self.subTest(quantity=quantity):
                worker, base = self.selected_comparison_control(name, [observation], alternative=True)
                request = {**base, 'quantity': quantity, 'qualification_branch': branch,
                           'observation_path': ['observations', 0], 'correspondence': correspondence}
                target = worker.dispatch('target-comparison.compare_quantity', request)
                args = comparison_args(worker)
                args['comparisons'][0].update(relation='compatible', target_resources=[base['prediction']],
                                               evidence_resources=[target['resource']])
                args['comparisons'].append({**deepcopy(args['comparisons'][0]), 'relation': 'tension',
                    'target_resources': ['inputs/alternative.json']})
                args['summary']['assessment']['discrimination'] = 'DISTINGUISHES_TARGET_WITHIN_TESTED_SET'
                args['tested_alternatives'] = [{'hypothesis_resource': 'inputs/alternative.json',
                                               'comparison_indices': [1.0], 'result': 'disfavored'}]
                options = [correspondence, None]
                if quantity == 'fermion_orbit_data':
                    options.append({k: v for k, v in correspondence.items() if k != 'twist_squares'})
                for supplied in options:
                    alternative = worker.dispatch('target-comparison.compare_quantity',
                        {**request, 'prediction': 'inputs/alternative.json', 'correspondence': supplied})
                    args['comparisons'][1]['evidence_resources'] = [alternative['resource']]
                    with self.assertRaisesRegex(WorkerRefused, 'Equal measured coarse'):
                        worker.dispatch('target-comparison.assess', args)
                    for duplicate in (request['observation'], 'inputs/alternative.json'):
                        args['comparisons'][1]['evidence_resources'] = [alternative['resource'], duplicate]
                        with self.assertRaisesRegex(WorkerRefused, 'Equal measured coarse'):
                            worker.dispatch('target-comparison.assess', args)
                    self.assertIsNone(worker.comparison_session.ledger['assessment'])
                # A different prediction permits a scoped comparison, but does
                # not certify the supplied physical hypothesis or a phase.
                alternative = worker.dispatch('target-comparison.compare_quantity',
                    {**request, 'prediction': 'inputs/alternative.json', 'correspondence': {**correspondence, **change}})
                args['comparisons'][1]['evidence_resources'] = [alternative['resource']]
                frozen = worker.dispatch('target-comparison.assess', args)
                worker.checkpoint()
                with patch.object(tqft, 'qualify', side_effect=AssertionError('No cold native recomputation')):
                    reopened = study_handoff.reopen_comparison(worker.run_root)
                    self.assertEqual(len(reopened['quantity_files']), len(options)+2)
                    study_handoff.prepare_feedback_task(worker.run_root.parent/'feedback', comparison_run=worker.run_root)
                retained = json.loads(worker.comparison_session.resources[frozen['resource']])
                self.assertEqual(retained['tested_alternatives'][0]['comparison_indices'], [1.0])
                self.assertEqual(retained['authority'], 'target_informed_interpretation_not_phase_or_admission_verdict')

    def discrimination_args(self, worker, prediction, target, alternative):
        from autotqft.realization.study_handoff_test import comparison_args
        args = comparison_args(worker)
        args['comparisons'][0].update(relation='compatible', target_resources=[prediction],
                                       evidence_resources=target)
        args['comparisons'].append({**deepcopy(args['comparisons'][0]), 'relation': 'tension',
            'target_resources': ['inputs/alternative.json'], 'evidence_resources': alternative})
        args['summary']['assessment']['discrimination'] = 'DISTINGUISHES_TARGET_WITHIN_TESTED_SET'
        args['tested_alternatives'] = [{'hypothesis_resource': 'inputs/alternative.json',
                                       'comparison_indices': [1], 'result': 'disfavored'}]
        return args

    def test_public_exact_spin_congruence_is_not_rounding_discrimination(self):
        original = self.reports['thirds_mirror']
        # An ordinary supplied interpretation of the alternative's original
        # qualified data, not a qualification of the selected target category.
        alternative = {'status': 'interpreted', 'physical_scope': {'type': 'bosonic_unitary_modular'},
            'derived_data': original['interpretations']['bosonic_modular']['data'],
            **{k: original[k] for k in ('retained_result_reference', 'complete_presentation_reference')}}
        self.assertEqual(alternative['derived_data']['topological_spins_mod_1'],
                         [{'rat': [0, 1]}, {'rat': [2, 3]}, {'rat': [2, 3]}])
        worker, base = self.selected_comparison_control('thirds', [[0., 1/3, 1/3]],
                                                       alternative=True, alternative_prediction=alternative)
        correspondence = {'target_indices': [0, 1, 2], 'period': 1, 'direction': 'forward',
                          'physical_interpretation': 'Original pointed-category congruence control.'}
        request = {**base, 'quantity': 'topological_spins', 'observation_path': ['observations', 0],
                   'correspondence': correspondence, 'tolerance': 1e-12}
        target = worker.dispatch('target-comparison.compare_quantity',
                                 {**request, 'qualification_branch': 'bosonic_modular'})
        inverse = worker.dispatch('target-comparison.compare_quantity', {**request,
            'prediction': 'inputs/alternative.json', 'correspondence': {**correspondence, 'direction': 'inverse'}})
        values = [json.loads(worker.comparison_session.resources[r['resource']]) for r in (target, inverse)]
        self.assertEqual([v['max_entry_discrepancy'] for v in values], [0., 2**-54])
        self.assertTrue(all(v['within_comparison_tolerance'] for v in values))
        args = self.discrimination_args(worker, base['prediction'], [target['resource']], [inverse['resource']])
        with self.assertRaisesRegex(WorkerRefused, 'Equal measured coarse'):
            worker.dispatch('target-comparison.assess', args)
        self.assertIsNone(worker.comparison_session.ledger['assessment'])
        # Genuinely different residue predictions remain usable. This permits
        # an assessment; it does not certify its physical interpretation.
        forward = worker.dispatch('target-comparison.compare_quantity',
                                  {**request, 'prediction': 'inputs/alternative.json'})
        args['comparisons'][1]['evidence_resources'] = [forward['resource']]
        worker.dispatch('target-comparison.assess', args)
        worker.checkpoint()
        with patch.object(tqft, 'qualify', side_effect=AssertionError('No cold theory recomputation')):
            reopened = study_handoff.reopen_comparison(worker.run_root)
            self.assertEqual(len(reopened['quantity_files']), 3)
            study_handoff.prepare_feedback_task(worker.run_root.parent/'feedback', comparison_run=worker.run_root)

    def test_public_hypothesized_sectors_do_not_add_observed_evidence(self):
        from autotqft.realization.observables import matrix_record
        import numpy as np
        for quantity in ('spin_mapping_class', 'closed_surface_dimension'):
            with self.subTest(quantity=quantity):
                worker, base = self.selected_comparison_control('spin_abelian',
                    [matrix_record(np.array([[1.]])), matrix_record(np.array([[1.]]))], alternative=True)
                request = {**base, 'quantity': quantity, 'qualification_branch': 'spin_torus'}
                if quantity == 'spin_mapping_class':
                    request.update(observation_path=['observations', 0], correspondence={
                        'operation': 'S', 'direction': 'forward', 'source_sector': '00', 'target_sector': '00',
                        'parity': 'even', 'source_indices': [0], 'target_indices': [0],
                        'coordinates': 'original_producer_bases', 'physical_interpretation': 'Algebra control.'})
                    changed = {'correspondence': {**request['correspondence'],
                                                 'source_sector': '11', 'target_sector': '11'}}
                else:
                    mapping = worker.comparison_session.index['numerical_resources']
                    request.update(observation='inputs/'+mapping['runs/p0001/prefixes.json']['name'],
                                   spin_surface={'sector': '00', 'parity': 'even',
                                                 'physical_interpretation': 'Algebra control.'})
                    changed = {'spin_surface': {**request['spin_surface'], 'sector': '11'}}
                target = worker.dispatch('target-comparison.compare_quantity', request)
                alternative = worker.dispatch('target-comparison.compare_quantity',
                    {**request, **changed, 'prediction': 'inputs/alternative.json'})
                key = 'predicted' if quantity == 'spin_mapping_class' else 'predicted_dimension'
                values = [json.loads(worker.comparison_session.resources[r['resource']])
                          for r in (target, alternative)]
                self.assertEqual(values[0][key], values[1][key])
                args = self.discrimination_args(worker, base['prediction'],
                                                [target['resource']], [alternative['resource']])
                with self.assertRaisesRegex(WorkerRefused, 'Equal measured coarse'):
                    worker.dispatch('target-comparison.assess', args)
                self.assertIsNone(worker.comparison_session.ledger['assessment'])
                # The physical label stays in provenance and is not silently
                # changed to make the two comparison objects look identical.
                field = 'correspondence' if quantity == 'spin_mapping_class' else 'spin_surface'
                self.assertNotEqual(values[0][field], values[1][field])
                self.retain_selected_controls(worker, base['prediction'], 2)

    def test_public_discrimination_is_independent_of_comparison_grouping(self):
        from autotqft.realization.fermion_comparison_test import FermionOrbitComparisonTest
        from autotqft.realization.observables import matrix_record
        import numpy as np
        orbit = self.reports['abelian']['interpretations']['fermionic_anyon']['data']
        correspondence = FermionOrbitComparisonTest.correspondence({'derived_data': orbit})
        observed = {'s': matrix_record(np.array([[1.]])), 'twist_squares': matrix_record(np.array([[1.]]))}
        worker, base = self.selected_comparison_control('abelian', [observed, observed], alternative=True)
        request = {**base, 'quantity': 'fermion_orbit_data', 'qualification_branch': 'fermionic_anyon',
                   'correspondence': correspondence, 'tolerance': 1e-12}
        refs = []
        for prediction in (base['prediction'], 'inputs/alternative.json'):
            group = []
            for fields in (('s',), ('twist_squares',), ('s', 'twist_squares')):
                reply = worker.dispatch('target-comparison.compare_quantity', {**request, 'prediction': prediction,
                    'observation_paths': {key: ['observations', 0, key] for key in fields}})
                value = json.loads(worker.comparison_session.resources[reply['resource']])
                self.assertTrue(all(row['max_entry_discrepancy'] == 0 for row in value['quantities'].values()))
                group.append(reply['resource'])
            refs.append(group)
        for target in (refs[0][:2], refs[0][1::-1], refs[0][2:]):
            for alternative in (refs[1][:2], refs[1][1::-1], refs[1][2:]):
                args = self.discrimination_args(worker, base['prediction'], target, alternative)
                with self.assertRaisesRegex(WorkerRefused, 'Equal measured coarse'):
                    worker.dispatch('target-comparison.assess', args)
                self.assertIsNone(worker.comparison_session.ledger['assessment'])
        # Two disjoint selections cannot demonstrate a contrast on a common measurement.
        separate = worker.dispatch('target-comparison.compare_quantity', {**request,
            'prediction': 'inputs/alternative.json',
            'observation_paths': {key: ['observations', 1, key] for key in observed}})
        args = self.discrimination_args(worker, base['prediction'], refs[0][:2], [separate['resource']])
        with self.assertRaisesRegex(WorkerRefused, 'Equal measured coarse'):
            worker.dispatch('target-comparison.assess', args)
        args['summary']['assessment']['discrimination'] = 'NO_VALID_COMPARISON'
        args['tested_alternatives'][0]['result'] = 'unresolved'
        args['comparisons'][1]['relation'] = 'unresolved'
        assessment = worker.dispatch('target-comparison.assess', args)
        worker.checkpoint()
        with patch.object(tqft, 'qualify', side_effect=AssertionError('No cold theory recomputation')):
            reopened = study_handoff.reopen_comparison(worker.run_root)
            self.assertEqual(len(reopened['quantity_files']), 7)
            feedback = worker.run_root.parent/'feedback'
            study_handoff.prepare_feedback_task(feedback, comparison_run=worker.run_root)
            _, files, _ = lattice_task.read_task(feedback)
        saved = json.loads(worker.comparison_session.resources[assessment['resource']])
        self.assertTrue(any(saved == json.loads(raw) for raw in files.values() if bytes(raw).lstrip().startswith(b'{')))

    def test_public_exact_spin_map_identity_survives_numerical_inversion(self):
        from autotqft.backends.exact_algebraic import decode
        from autotqft.realization.observables import matrix_record
        import numpy as np
        import sympy as sp
        block = self.spin_reports['spin_nonabelian']['data']['maps']['S']['00']['even']['matrix']
        exact = sp.Matrix([[decode(v) for v in row] for row in block])
        self.assertEqual((exact*exact).applyfunc(sp.simplify), sp.eye(exact.rows))
        observed = matrix_record(np.asarray(exact.evalf(), dtype=np.complex128))
        worker, base = self.selected_comparison_control('spin_nonabelian', [observed], alternative=True)
        correspondence = self.spin_correspondence(source='00', target='00', parity='even')
        request = {**base, 'quantity': 'spin_mapping_class', 'qualification_branch': 'spin_torus',
                   'observation_path': ['observations', 0], 'correspondence': correspondence,
                   'tolerance': 1e-12}
        forward = worker.dispatch('target-comparison.compare_quantity', request)
        inverse = worker.dispatch('target-comparison.compare_quantity', {**request,
            'prediction': 'inputs/alternative.json',
            'correspondence': {**correspondence, 'direction': 'inverse'}})
        values = [json.loads(worker.comparison_session.resources[r['resource']]) for r in (forward, inverse)]
        self.assertNotEqual(values[0]['predicted'], values[1]['predicted'])
        self.assertTrue(all(v['within_comparison_tolerance'] for v in values))
        args = self.discrimination_args(worker, base['prediction'], [forward['resource']], [inverse['resource']])
        with self.assertRaisesRegex(WorkerRefused, 'Equal measured coarse'):
            worker.dispatch('target-comparison.assess', args)
        self.assertIsNone(worker.comparison_session.ledger['assessment'])
        self.retain_selected_controls(worker, base['prediction'], 2)

    def test_public_identical_partial_and_joint_views_do_not_create_a_hybrid(self):
        from autotqft.realization.fermion_comparison_test import FermionOrbitComparisonTest
        from autotqft.realization.observables import matrix_record
        import numpy as np

        data = self.reports['abelian']['interpretations']['fermionic_anyon']['data']
        correspondence = FermionOrbitComparisonTest.correspondence({'derived_data': data})
        observed = {'s': matrix_record(np.array([[1.]])), 'twist_squares': matrix_record(np.array([[1.]]))}
        worker, base = self.selected_comparison_control('abelian', [observed], alternative=True)
        request = {**base, 'quantity': 'fermion_orbit_data', 'qualification_branch': 'fermionic_anyon',
                   'tolerance': 1e-12}
        groups = []
        predictions = []
        for prediction in (base['prediction'], 'inputs/alternative.json'):
            refs, values = [], []
            for fields in (('s',), ('s', 'twist_squares')):
                selected = deepcopy(correspondence)
                if len(fields) == 2:
                    selected['s']['normalization'] = 'normalized_super_modular_parent'
                reply = worker.dispatch('target-comparison.compare_quantity', {**request,
                    'prediction': prediction, 'correspondence': selected,
                    'observation_paths': {key: ['observations', 0, key] for key in fields}})
                refs.append(reply['resource'])
                values.append(json.loads(worker.comparison_session.resources[reply['resource']])['quantities'])
            groups.append(refs)
            predictions.append(values)
        self.assertEqual(predictions[0], predictions[1])
        self.assertNotEqual(predictions[0][0]['s']['predicted'], predictions[0][1]['s']['predicted'])
        pairs = [(target, alternative) for target in (groups[0], groups[0][::-1])
                 for alternative in (groups[1], groups[1][::-1])]
        pairs.append((groups[0][1:], groups[1][1:]))
        for target, alternative in pairs:
            args = self.discrimination_args(worker, base['prediction'], target, alternative)
            with self.assertRaisesRegex(WorkerRefused, 'Equal measured coarse'):
                worker.dispatch('target-comparison.assess', args)
            self.assertIsNone(worker.comparison_session.ledger['assessment'])
        originals = {key: bytes(value) for key, value in worker.comparison_session.resources.items()}
        args = self.discrimination_args(worker, base['prediction'], *groups)
        args['summary']['assessment']['discrimination'] = 'COMPATIBLE_WITH_MULTIPLE_HYPOTHESES'
        args['comparisons'][1]['relation'] = 'compatible'
        args['tested_alternatives'][0]['result'] = 'not_distinguished'
        frozen = worker.dispatch('target-comparison.assess', args)
        worker.checkpoint()
        with patch.object(tqft, 'qualify', side_effect=AssertionError('No cold theory recomputation')):
            reopened = study_handoff.reopen_comparison(worker.run_root)
            self.assertEqual(len(reopened['quantity_files']), 4)
            feedback = worker.run_root.parent/'feedback'
            study_handoff.prepare_feedback_task(feedback, comparison_run=worker.run_root)
            _, files, _ = lattice_task.read_task(feedback)
        retained = json.loads(worker.comparison_session.resources[frozen['resource']])
        self.assertEqual(retained['summary']['assessment']['discrimination'],
                         'COMPATIBLE_WITH_MULTIPLE_HYPOTHESES')
        self.assertTrue(any(retained == json.loads(raw) for raw in files.values()
                            if bytes(raw).lstrip().startswith(b'{')))
        for key, raw in originals.items():
            self.assertEqual(bytes(worker.comparison_session.resources[key]), raw)

    def test_public_discrimination_is_local_to_observed_coordinates(self):
        from autotqft.backends.exact_algebraic import decode
        from autotqft.realization.fermion_comparison_test import FermionOrbitComparisonTest
        from autotqft.realization.observables import matrix_record
        import numpy as np
        data = self.reports['fermionic']['interpretations']['fermionic_anyon']['data']
        orbit = data['reduced']
        observed = {'s': matrix_record(np.array([[complex(decode(v)) for v in row]
                                                for row in orbit['normalized_S']])),
                    'twist_squares': matrix_record(np.array([[complex(decode(v))]
                                                            for v in orbit['twist_squares']]))}
        worker, base = self.selected_comparison_control('fermionic', [observed, observed], alternative=True)
        correspondence = FermionOrbitComparisonTest.correspondence({'derived_data': data})
        request = {**base, 'quantity': 'fermion_orbit_data', 'qualification_branch': 'fermionic_anyon',
                   'correspondence': correspondence, 'tolerance': 1e-12}

        def view(fields, index=0, *, alternative=False, order=None, s_parent=False, inverse_twists=False):
            selected = deepcopy(correspondence)
            if order is not None:
                selected['representatives'] = [selected['representatives'][i] for i in order]
            if s_parent:
                selected['s']['normalization'] = 'normalized_super_modular_parent'
            if inverse_twists:
                selected['twist_squares']['direction'] = 'inverse'
            return worker.dispatch('target-comparison.compare_quantity', {**request,
                'prediction': 'inputs/alternative.json' if alternative else base['prediction'],
                'correspondence': selected,
                'observation_paths': {key: ['observations', index, key] for key in fields}})['resource']

        split = [view(('s',)), view(('twist_squares',))]
        joint = view(('s', 'twist_squares'), alternative=True)
        conflict = [view(('s',), 1), view(('s',), 1, order=[1, 0])]
        # A different observation in the same file cannot erase the identical
        # split/joint prediction at the selected coordinate.
        for extra in ([], conflict, conflict[::-1]):
            args = self.discrimination_args(worker, base['prediction'], split+extra, [joint])
            with self.assertRaisesRegex(WorkerRefused, 'Equal measured coarse'):
                worker.dispatch('target-comparison.assess', args)
            self.assertIsNone(worker.comparison_session.ledger['assessment'])
        # Even an incompatible joint view of the same observation does not
        # erase compatible, explicitly cited partial comparisons.
        incompatible = view(('s', 'twist_squares'), s_parent=True, inverse_twists=True)
        args = self.discrimination_args(worker, base['prediction'], split+[incompatible], [joint])
        with self.assertRaisesRegex(WorkerRefused, 'Equal measured coarse'):
            worker.dispatch('target-comparison.assess', args)
        # Do not manufacture a matching joint prediction by selecting one
        # coordinate from each of two incompatible joint correspondences.
        crossed = [view(('s', 'twist_squares'), inverse_twists=True),
                   view(('s', 'twist_squares'), s_parent=True)]
        args = self.discrimination_args(worker, base['prediction'], crossed, [joint])
        worker.dispatch('target-comparison.assess', args)
        worker.checkpoint()
        with patch.object(tqft, 'qualify', side_effect=AssertionError('No cold theory recomputation')):
            reopened = study_handoff.reopen_comparison(worker.run_root)
            self.assertEqual(len(reopened['quantity_files']), 8)
            study_handoff.prepare_feedback_task(worker.run_root.parent/'feedback', comparison_run=worker.run_root)

    def test_public_unavailable_inverse_retains_finite_nonresult(self):
        target = deepcopy(self.spin_reports['spin_nonabelian'])
        # A finite exact involution in deliberately ill-conditioned coordinates.
        # Its eigenvalues match the even S block; this consumer fixture does
        # not qualify a native producer gauge or a microscopic extracted map.
        target['data']['maps']['S']['00']['even']['matrix'] = [[1, 10**200], [0, -1]]
        worker, base = self.selected_comparison_control('spin_nonabelian', [[[1., 0.], [0., 1.]]], prediction=target)
        reply = worker.dispatch('target-comparison.compare_quantity', {**base, 'quantity': 'spin_mapping_class',
            'qualification_branch': 'spin_torus', 'observation_path': ['observations', 0],
            'correspondence': {**self.spin_correspondence(source='00', target='00', parity='even'),
                               'direction': 'inverse'}})
        result = json.loads(worker.comparison_session.resources[reply['resource']])
        self.assertEqual(result['status'], 'prediction_unavailable')
        self.assertNotIn('predicted', result)
        json.dumps(result, allow_nan=False)
        self.retain_selected_controls(worker, base['prediction'], 1)

    def test_operational_unknown_is_delivered_and_not_a_category_rejection(self):
        from autotqft.verification import qualification
        with patch.object(qualification.julia_process, 'configured_julia_command',
                          side_effect=OSError('injected unavailable runtime')):
            lattice_task.prepare_lattice_task(self.output('unknown'),
                category_root=self.root/'bosonic-category', brief=self.brief, qualify=True)
        _, files, _ = lattice_task.read_task(self.output('unknown'))
        report = json.loads(files['qualification.json'])
        self.assertEqual(report['status'], 'unresolved')
        self.assertEqual(report['interpretations'], {})
        self.assertIn('OSError', report['reason'])
        for branch in [None, 'bosonic_modular']:
            result = finite_quantity_comparison('closed_surface_dimension', report, {}, {},
                                                 qualification_branch=branch)
            self.assertEqual(result['status'], 'prediction_unavailable')

    def test_new_kind_cannot_enter_blind_numerical_research(self):
        research = {'question': 'Which low-energy behavior is supported?', 'target_answers': 'not_supplied',
                    'resources': {'qualification.json': {'kind': 'topological_qualification',
                        'text': json.dumps(self.reports['bosonic'])}}}
        with self.assertRaisesRegex(ValueError, 'independent comparison'):
            validate_research(research, for_research=True)


if __name__ == '__main__':
    unittest.main()
