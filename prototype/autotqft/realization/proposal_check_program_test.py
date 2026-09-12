"""Check-production boundaries; these controls do not qualify generated mathematics."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from autotqft.dshworker import Worker, WorkerRefused
from autotqft.realization import lattice_research
from autotqft.realization.lattice_task import binding, json_text, read_scoped_check, read_task, freeze_task
from autotqft.realization.proposal_check_program import prepare_check_task, reopen_check_run


class CheckRoleTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.claim = b'{"claims":["a finite relation"]}'
        prepare_check_task(self.root / 'task', brief='Inspect this finite claim.',
                           subjects={'principle_binding': ('claim.json', self.claim)},
                           references=[('method.txt', b'def run(x): return x')])
        self.worker = Worker(self.root / 'run', 'proposal-check', check_task=self.root / 'task')

    def call(self, verb, **params):
        return self.worker.dispatch('proposal-check.' + verb, params)

    def draft(self, name, text):
        return self.call('write', name=name, text=text)

    def report_draft(self, status='unresolved', phase='not_assessed'):
        return json_text({'checks': [{'id': 'finite', 'area': 'mechanism', 'status': status,
                           'claim': 'Selected finite relation', 'scope': 'Supplied input only',
                           'findings': 'No complete independent calculation in this fixture.'}],
                          'phase_assessment': phase})

    def test_only_selected_subjects_and_own_verbs_are_exposed(self):
        hello = self.worker.hello({})
        self.assertEqual([p['name'] for p in hello['programs']], ['proposal-check'])
        view = self.call('describe')
        self.assertEqual(view['subject'], {'principle_binding': binding(self.claim)})
        for role in ('finite-symmetry', 'lattice-proposal', 'numerical-study', 'target-comparison'):
            with self.assertRaises(WorkerRefused):
                self.worker.dispatch(role + '.describe', {})
        for key in ('../private.json', 'inputs/category.json', '/etc/passwd'):
            with self.assertRaises(WorkerRefused):
                self.call('read', resource=key)

    def action_output(self, result):
        self.assertEqual(result['status'], 'completed', result)
        ref = next(r for r in result['files'] if r['resource'].endswith('/output-action.json'))
        return json.loads(self.worker.check_session.resources[ref['resource']])

    def test_self_selected_physical_columns_keep_jw_signs_and_outside_destinations(self):
        import sympy as s
        example = Path(__file__).resolve().parents[3] / 'harness/contracts/examples/lattice-v2/square-fermion.json'
        model = {'format': 'lattice-model@v2', 'units': {'energy': 'E', 'length': 'a'},
            'lattice': {'vectors': [[1]], 'basis': [{'id': 'A', 'position': [0]}]},
            'local_spaces': json.loads(example.read_text())['local_spaces'], 'assignment': {'A': 'F'},
            'domains': {'bond': {'members': ['a', 'b'], 'records': [{'id': 'selected', 'members': {
                'a': {'basis': 'A', 'cell': [0]}, 'b': {'basis': 'A', 'cell': [2]}}}]}},
            'terms': [{'id': 'hop', 'domain': 'bond', 'coefficient': {'complex': [{'rational': [1, 3]}, {'rational': [1, 2]}]},
                'operators': [['F', 'c_dag', 'a'], ['F', 'c', 'b']], 'hc': True}],
            'instance': {'shape': [3], 'periodic': [False]}}
        raw = json_text(model).encode()
        draft = self.draft('model.json', raw.decode())
        action = self.call('action', model=draft['resource'], states=[[0, 1, 1], [0, 0, 0]])
        data = self.action_output(action)
        self.assertEqual(action['model_binding'], binding(raw))
        self.assertEqual(action['scientific_authority'], 'unqualified_check_calculation')
        self.assertEqual(data['phase_assessment'], 'not_assessed')
        self.assertEqual(data['full_dimension'], 8)
        # c_0^dag c_2 crosses the occupied middle mode. The target ket was not selected as an input.
        column = {tuple(e['ket']): s.sympify(e['amplitude']) for e in data['columns'][0]['entries']}
        self.assertEqual(column, {(1, 1, 0): -s.Rational(1, 3)-s.I/2})
        self.assertEqual(data['columns'][1]['entries'], [])
        retained = next(r for r in action['files'] if r['resource'].endswith('/input-model.json'))
        self.draft('model.json', '{}')
        reverse = self.action_output(self.call('action', model=retained['resource'], states=[[1, 1, 0]]))
        self.assertEqual(s.sympify(reverse['columns'][0]['entries'][0]['amplitude']), -s.Rational(1, 3)+s.I/2)
        self.draft('checker.txt', '# Selected exact CAR controls only; no interpreter qualification.')
        self.draft('report.json', self.report_draft())
        self.call('report', report='report.json', checker='drafts/checker.txt',
                  evidence=['inputs/claim.json', action['resource']])
        self.worker.checkpoint()
        opened = reopen_check_run(self.root / 'run', self.root / 'task')
        self.assertEqual(len(opened['calculations']), 2)
        self.assertEqual(opened['report']['qualification'], 'required_separately')
        with self.assertRaisesRegex(WorkerRefused, 'already frozen'):
            self.call('action', model=retained['resource'], states=[[0, 1, 1]])
        output = next(r for r in action['files'] if r['resource'].endswith('/output-action.json'))
        (self.root / 'run/checks' / output['resource']).write_text('{}')
        with self.assertRaisesRegex(ValueError, 'Changed research artifact'):
            reopen_check_run(self.root / 'run', self.root / 'task')

    def test_unrestricted_boson_action_is_not_a_hidden_cutoff_or_zero_on_invalid_input(self):
        import sympy as s
        path = Path(__file__).resolve().parents[3] / 'harness/contracts/examples/lattice-v2/ordinary-boson.json'
        model = json.loads(path.read_text())
        model.pop('conditions')
        model['instance']['shape'] = [1, 1]
        model['domains'] = {'site': {'members': ['a'], 'records': [{'id': 'one', 'members': {
            'a': {'basis': 'A', 'cell': [0, 0]}}}]}}
        model['terms'] = [{'id': 'drive', 'domain': 'site', 'coefficient': 1, 'operators': [['B', 'd0', 'a']], 'hc': True}]
        self.draft('boson.json', json_text(model))
        data = self.action_output(self.call('action', model='boson.json', states=[[[7]]]))
        self.assertIsNone(data['full_dimension'])
        self.assertEqual({e['ket'][0][0]: s.sympify(e['amplitude']) for e in data['columns'][0]['entries']},
                         {6: s.sqrt(7), 8: s.sqrt(8)})
        invalid = self.action_output(self.call('action', model='boson.json', states=[[7]]))
        self.assertEqual(invalid['status'], 'unsupported_or_invalid')
        self.assertNotIn('columns', invalid)

    def test_action_enforces_resources_and_preserves_execution_nonresults(self):
        self.draft('model.json', '{}')
        with patch.object(lattice_research, 'isolated_python') as execute:
            for key in ('../model.json', '/model.json', 'inputs/category.json', 'inputs/unknown.json'):
                with self.subTest(resource=key), self.assertRaises(WorkerRefused):
                    self.call('action', model=key, states=[[0]])
            for states in ([], [[0]]*17, [[True]], [[-1]], [[0.5]]):
                with self.subTest(states=states), self.assertRaises(WorkerRefused):
                    self.call('action', model='model.json', states=states)
            execute.assert_not_called()
            for status in ('unavailable', 'resource_limit', 'implementation_failure'):
                execute.return_value = ({'status': status}, {'output-action.json': b'{"status":"computed"}'})
                result = self.call('action', model='model.json', states=[[0]])
                self.assertEqual(result['status'], status)
                self.assertNotIn('action', result)
                self.assertEqual(result['scientific_authority'], 'unqualified_check_calculation')

    def test_invalid_page_size_explains_the_limit_and_allows_complete_readback(self):
        text = 'a\u03bb' * 12000
        draft = self.draft('long.md', text)
        with self.assertRaisesRegex(WorkerRefused, 'maximum of 16000'):
            self.call('read', resource=draft['resource'], characters=24000)
        first = self.call('read', resource=draft['resource'], characters=16000)
        second = self.call('read', resource=draft['resource'], offset=first['next_offset'], characters=16000)
        self.assertEqual(first['text'] + second['text'], text)
        self.assertIsNone(second['next_offset'])
        self.assertEqual(self.worker.check_session.material(draft['resource']), text.encode())
        self.assertEqual(self.worker.check_session.ledger['calculations'], [])
        self.assertIsNone(self.worker.check_session.ledger['report'])

    def test_changed_subject_duplicate_json_and_target_kind_are_refused(self):
        with self.assertRaises(ValueError):
            prepare_check_task(self.root / 'bad', brief='Review', subjects={})
        files = {'brief.md': ('brief', b'Review'), 'category.json': ('category', b'{}'),
                 'subject.json': ('check_subject', b'{}')}
        with self.assertRaises(ValueError):
            freeze_task(self.root / 'target', role='proposal_check', files=files)
        (self.root / 'task/claim.json').write_bytes(b'{}')
        with self.assertRaises(ValueError):
            read_task(self.root / 'task', role='proposal_check')
        with self.assertRaises(WorkerRefused):
            self.draft('../escape.txt', 'bad')
        self.draft('report.json', '{"checks":[],"checks":[],"phase_assessment":"not_assessed"}')
        with self.assertRaisesRegex(WorkerRefused, 'Duplicate'):
            self.call('report', report='report.json', checker='inputs/method.txt', evidence=['inputs/claim.json'])

    def test_report_binds_actual_source_and_remains_unqualified_and_immutable(self):
        self.draft('report.json', self.report_draft())
        self.draft('checker.txt', 'def check(x): return None')
        answer = self.call('report', report='report.json', checker='drafts/checker.txt', evidence=['inputs/claim.json'])
        raw = (self.root / 'run/checks/report.json').read_bytes()
        report = read_scoped_check(raw, {'principle_binding': binding(self.claim)})
        self.assertEqual(report['qualification'], 'required_separately')
        self.assertEqual(report['checker']['source_binding'], binding(b'def check(x): return None'))
        self.assertEqual(answer['report']['phase_assessment'], 'not_assessed')
        for verb, params in [('write', {'name': 'x.txt', 'text': 'new'}),
                             ('calculate', {'code': 'checker.txt'}),
                             ('report', {'report': 'report.json', 'checker': 'inputs/method.txt', 'evidence': ['inputs/claim.json']})]:
            with self.assertRaises(WorkerRefused): self.call(verb, **params)
        self.assertEqual(raw, (self.root / 'run/checks/report.json').read_bytes())
        with self.assertRaises(ValueError): read_scoped_check(raw, {'principle_binding': binding(b'other')})

    def test_completed_check_reopening_requires_original_inputs_and_all_materials(self):
        with self.assertRaises(ValueError):
            reopen_check_run(self.root / 'run', self.root / 'task')
        self.draft('checker.txt', 'def check(x): return None')
        self.draft('report.json', self.report_draft())
        self.call('report', report='report.json', checker='drafts/checker.txt', evidence=['inputs/claim.json'])
        self.worker.checkpoint()
        result = reopen_check_run(self.root / 'run', self.root / 'task')
        self.assertEqual(result['report']['qualification'], 'required_separately')
        prepare_check_task(self.root / 'other', brief='Different request.',
                           subjects={'principle_binding': ('claim.json', self.claim)})
        with self.assertRaisesRegex(ValueError, 'prepared inputs'):
            reopen_check_run(self.root / 'run', self.root / 'other')
        path = self.root / 'run/checks/materials/checker.txt'
        path.write_text('changed checker')
        with self.assertRaisesRegex(ValueError, 'Changed research artifact'):
            reopen_check_run(self.root / 'run', self.root / 'task')

    def test_returned_report_resource_freezes_identical_bytes_without_other_path_access(self):
        draft = self.draft('report.json', self.report_draft())
        for name in ('../report.json', 'drafts/../report.json', 'drafts/drafts/report.json',
                     '/report.json', 'inputs/claim.json'):
            with self.subTest(report=name), self.assertRaises(WorkerRefused):
                self.call('report', report=name, checker='inputs/method.txt', evidence=['inputs/claim.json'])
        self.assertFalse((self.root / 'run/checks/report.json').exists())
        answer = self.call('report', report=draft['resource'], checker='inputs/method.txt',
                           evidence=['inputs/claim.json'])
        self.worker.checkpoint()
        received = reopen_check_run(self.root / 'run', self.root / 'task')
        self.assertEqual(received['report'], answer['report'])
        other = Worker(self.root / 'flat-run', 'proposal-check', check_task=self.root / 'task')
        other.dispatch('proposal-check.write', {'name': 'report.json', 'text': self.report_draft()})
        other.dispatch('proposal-check.report', {'report': 'report.json', 'checker': 'inputs/method.txt',
                                                'evidence': ['inputs/claim.json']})
        self.assertEqual((self.root / 'run/checks/report.json').read_bytes(),
                         (self.root / 'flat-run/checks/report.json').read_bytes())

    def test_invalid_phase_does_not_freeze_materials_or_prevent_correction(self):
        self.draft('report.json', self.report_draft(phase='verified'))
        self.draft('checker.txt', 'old')
        with self.assertRaises(WorkerRefused):
            self.call('report', report='report.json', checker='drafts/checker.txt', evidence=['inputs/claim.json'])
        self.assertFalse((self.root / 'run/checks/materials').exists())
        self.draft('checker.txt', 'new')
        self.draft('report.json', self.report_draft())
        self.call('report', report='report.json', checker='drafts/checker.txt', evidence=['inputs/claim.json'])

    def test_unavailable_calculation_is_retained_without_fallback(self):
        self.draft('check.txt', 'print(1)')
        with patch.object(lattice_research, 'isolated_python', return_value=(
                {'status': 'unavailable'}, {'code.txt': b'print(1)'})) as run:
            out = self.call('calculate', code='check.txt')
        self.assertEqual(run.call_count, 1)
        self.assertEqual(out['status'], 'unavailable')
        self.assertEqual(len(self.worker.check_session.ledger['calculations']), 1)
        self.assertIn('unqualified', out['scientific_authority'])

    def test_actual_confined_execution_retains_success_failure_and_denied_read(self):
        if not lattice_research.execution_capability()['available']:
            self.skipTest('Qualified confined backend unavailable')
        self.draft('input.json', '{"n":7}')
        code = self.draft('check.txt', 'import json\nprint(json.load(open("case.json"))["n"]**2)')
        out = self.call('calculate', code=code['resource'], inputs=[{'name': 'case.json', 'resource': 'drafts/input.json'}])
        self.assertEqual(out['status'], 'completed')
        self.assertEqual(out['code_binding'], {k: code[k] for k in ('sha256', 'byte_count')})
        ref = next(r for r in out['files'] if r['resource'].endswith('/stdout.txt'))
        self.assertEqual(self.call('read', resource=ref['resource'])['text'].strip(), '49')
        self.assertEqual(out['input_bindings'][0]['sha256'], binding(b'{"n":7}')['sha256'])
        private = self.root / 'outside.txt'; private.write_text('outside-canary')
        self.draft('denied.txt', 'print(open(' + repr(str(private)) + ').read())')
        denied = self.call('calculate', code='denied.txt')
        self.assertNotEqual(denied['status'], 'completed')
        self.assertNotIn(b'outside-canary', b''.join(self.worker.check_session.resources[r['resource']] for r in denied['files']))
        before = len(self.worker.check_session.ledger['calculations'])
        for key in ('../check.txt', 'drafts/../check.txt', 'drafts/drafts/check.txt',
                    '/check.txt', 'inputs/method.txt'):
            with self.subTest(code=key), self.assertRaises(WorkerRefused):
                self.call('calculate', code=key)
        with self.assertRaises(WorkerRefused):
            self.call('calculate', code='check.txt', inputs=[{'name': 'same.txt', 'resource': 'inputs/method.txt'},
                                                           {'name': 'SAME.txt', 'resource': 'inputs/method.txt'}])
        self.assertEqual(len(self.worker.check_session.ledger['calculations']), before)


if __name__ == '__main__':
    unittest.main()
