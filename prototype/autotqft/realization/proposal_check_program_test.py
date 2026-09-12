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
