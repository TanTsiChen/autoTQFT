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
import sys
import tempfile
import unittest
from unittest.mock import patch

from autotqft.evidence import category_record as RECORD, tqft
from autotqft.verification.category_test import c2, check
from autotqft.verification.properties_test import semion
from autotqft.realization import lattice_task, research_loop, study_handoff
from autotqft.realization.tqft_qualification import check_qualification, select_branch
from autotqft.realization.comparison_program import finite_quantity_comparison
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

    def comparison(self, prediction):
        root = Path(tempfile.mkdtemp(dir=self.root))
        raw = json.dumps(prediction).encode()
        lattice_task.prepare_lattice_task(root/'task', category_root=self.category, brief=self.brief,
                                         interpretation=raw)
        author = Worker(root/'proposal', 'lattice-proposal', root/'task')
        self.addCleanup(author.close)
        author.dispatch('lattice-proposal.write', {'name': 'model.json', 'text': self.model.read_text()})
        author.dispatch('lattice-proposal.write', {'name': 'source.md', 'text': 'Tiny density-model transport control.'})
        author.dispatch('lattice-proposal.propose', {'model': 'model.json', 'source': 'source.md',
                                                  'assembly_notes': ['No topological realization claim.']})
        author.checkpoint()
        study_handoff.prepare_comparison_task(root/'cmp-input', proposal_run=root/'proposal', revision='r0001',
            category_root=self.category, numerical_run=self.root/'numerical')
        worker = Worker(root/'comparison', 'target-comparison', comparison_task=root/'cmp-input')
        self.addCleanup(worker.close)
        session = worker.comparison_session
        observation = 'inputs/'+session.index['numerical_resources']['runs/p0001/prefixes.json']['name']
        request = {'quantity': 'closed_surface_dimension', 'observation': observation,
                   'prediction': 'inputs/interpretation.json'}
        self.assertEqual(bytes(session.resources['inputs/interpretation.json']), raw)
        return worker, request, raw

    def test_public_supplied_scope_metadata_remains_an_ordinary_interpretation(self):
        with patch.object(tqft, 'qualify', side_effect=AssertionError('No optional qualification requested')):
            for scope in self.scopes:
                with self.subTest(scope=scope):
                    prediction = {**deepcopy(self.prediction), 'scope': scope}
                    worker, request, raw = self.comparison(prediction)
                    answer = worker.dispatch('target-comparison.compare_quantity', request)
                    result = json.loads(worker.comparison_session.resources[answer['resource']])
                    self.assertEqual((result['status'], result['predicted_dimension']), ('compared', 2))
                    self.assertNotIn('qualification_selection', result)
                    self.assertEqual(bytes(worker.comparison_session.resources[request['prediction']]), raw)

    def test_scope_metadata_preserves_all_three_quantity_results(self):
        import numpy as np
        from autotqft.realization import topological_observables as topo

        s = np.asarray([[1, 1], [1, -1]], dtype=np.complex128)/np.sqrt(2.)
        operation = np.diag(np.asarray([1, 1j], dtype=np.complex128)) @ s.conj().T
        modular = {'status': 'computed', 'request': {'kind': 'mapping_class', 'generator_product': 'U*S^-1'},
            'result': topo.modular_generator_candidates(topo.mapping_class_matrix(
                np.eye(2, dtype=np.complex128), operation), word='U*S^-1')}
        tee = {'status': 'computed', 'request': {'kind': 'tee'},
               'result': {'status': 'computed', 'states': [{'state_index': 0, 'gamma_estimate_nats': .3}]}}
        spectrum = {'prefixes': [], 'candidate_q': []}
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


@unittest.skipUnless(os.environ.get('JULIA_BIN') and os.environ.get('JULIA_VERIFY_PROJECT'),
                     'native runtime not configured')
class QualificationReceivingTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from autotqft.completion.deligne import product_spec
        from autotqft.realization.tqft_interpretation_test import fibonacci_presentation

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
                 'fermionic': (product_spec(fibonacci_presentation(), fermion), True),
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

    def output(self, name):
        return self.root/(self._testMethodName+'-'+name)

    def proposal(self, root):
        author = Worker(root/'proposal', 'lattice-proposal', self.tasks['bosonic'])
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

    def test_bosonic_dimension_uses_explicit_branch_and_fermion_orbits_are_not_gsd(self):
        model = {'instance': {'shape': [2, 2], 'periodic': [True, True]}}
        observation = {'prefixes': [], 'candidate_q': []}
        report = self.reports['bosonic']
        with self.assertRaisesRegex(ValueError, 'branch explicitly'):
            finite_quantity_comparison('closed_surface_dimension', report, observation, model)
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
        run_ref = session.index['numerical']['runs'][0]
        run = json.loads(session.resources['inputs/'+session.index['numerical_resources'][run_ref['resource']]['name']])
        observation = 'inputs/'+session.index['numerical_resources'][run['prefixes']['resource']]['name']
        request = {'quantity': 'closed_surface_dimension', 'prediction': 'inputs/qualification.json',
                   'observation': observation, 'qualification_branch': 'bosonic_modular'}
        with self.assertRaisesRegex(WorkerRefused, 'branch explicitly'):
            comparison.dispatch('target-comparison.compare_quantity',
                                {key: value for key, value in request.items() if key != 'qualification_branch'})
        answer = comparison.dispatch('target-comparison.compare_quantity', request)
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
        from autotqft.realization import research_host
        from autotqft.realization.lattice_program_test import candidate_ref

        root = self.output('host'); root.mkdir()
        self.proposal(root)
        category = self.root/'bosonic-category'
        candidate = study_handoff.reopen_proposal(root/'proposal', 'r0001', category)
        _, originals, _ = lattice_task.read_task(self.tasks['bosonic'])
        expected = originals['qualification.json']
        observed = []
        def launch(program, task, run, **options):
            if program == 'research-files':
                role = run.name.split('-')[0]
                grants = json.loads(task.read_bytes())
                paths = [Path(p) for p in grants['read_paths']]
                contents = [p.read_bytes() for p in paths if p.is_file()]
                if role == 'numerical':
                    self.assertNotIn(expected, contents)
                    for path in paths:
                        self.assertFalse(category.is_relative_to(path))
                        self.assertFalse((root/'proposal').is_relative_to(path))
                else:
                    self.assertIn(expected, contents)
                workspace = Path(grants['workspace'])
                (workspace/'report.md').write_text('Scripted transport delivery; no scientific finding.')
                report = research_host.selected_file(workspace/'report.md')
                research_host.store(run/'delivered.json', {'file': report['file'],
                    'sha256': report['sha256'], 'bytes': report['byte_count'], 'files': {}})
                observed.append(role)
            else:
                _, files, _ = lattice_task.read_task(task)
                self.assertEqual(files['qualification.json'], expected)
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

    def test_binding_subject_metric_and_exact_data_must_survive(self):
        _, files, _ = lattice_task.read_task(self.tasks['bosonic'])
        category = json.loads(files['category.json'])
        report = self.reports['bosonic']
        for field in ['retained_result_reference', 'complete_presentation_reference']:
            changed = deepcopy(report); changed[field] = {}
            with self.assertRaises(ValueError):
                check_qualification(json.dumps(changed).encode(), category)
        for change in ['subject', 'metric', 'float']:
            changed = deepcopy(report)
            if change == 'subject': changed['interpretations']['bosonic_modular']['subject'] = 'Drinfeld_center_of_input'
            elif change == 'metric': changed['metric_property_reference'] = {'sha256': 'wrong'}
            else: changed['interpretations']['bosonic_modular']['data']['quantum_dimensions'][0] = 1.0
            with self.assertRaises(ValueError):
                check_qualification(json.dumps(changed).encode(), category)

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
        self.assertIn('injected unavailable runtime', report['reason'])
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
