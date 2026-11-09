"""Check-production boundaries; these controls do not qualify generated mathematics."""
from autotqft.lattice.materials_test import fixture_file
import json
from pathlib import Path
import tempfile
import sys
import unittest
from unittest.mock import patch

from autotqft.backends import confined
from autotqft.dshworker import Worker, WorkerRefused
from autotqft.realization import lattice_research
from autotqft.realization import research_host, research_invocation, research_loop
from autotqft.realization.lattice_task import binding, json_text, read_scoped_check, read_task, freeze_task
from autotqft.realization.proposal_check_program import prepare_check_task, reopen_check_run, read_check_product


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
        return json_text({'checks': [{'id': 'finite', 'role': 'subject_claim', 'area': 'mechanism', 'status': status,
                           'claim': 'Selected finite relation', 'scope': 'Supplied input only',
                           'findings': 'No complete independent calculation in this fixture.'}],
                          'phase_assessment': phase})

    def test_delivery_discovery_distinguishes_absence_from_invalid_committed_evidence(self):
        self.worker.checkpoint()
        self.assertIsNone(research_loop._check_delivery(self.root/'run', self.root/'task'))
        self.draft('report.json', self.report_draft())
        self.call('report', report='report.json', checker='inputs/method.txt', evidence=['inputs/claim.json'])
        self.worker.checkpoint()
        self.assertIsNotNone(research_loop._check_delivery(self.root/'run', self.root/'task'))
        fixture_file(self.root/'run/checks/report.json').write_bytes(b'{}')
        (self.root/'run/turn.json').write_text('{"kind":"error","code":"TRANSPORT","retryable":true}')
        value, outcome = research_invocation.invoke(self.root/'run', lambda: 1,
            lambda: research_loop._check_delivery(self.root/'run', self.root/'task'))
        self.assertIsNone(value)
        self.assertEqual(outcome['status'], 'stage_incomplete')

    def test_check_receiving_authority_does_not_depend_on_producer_pledges(self):
        from autotqft.lattice.checks import read_check
        from autotqft.lattice import materials
        self.draft('report.json', self.report_draft())
        reference = self.call('report', report='report.json', checker='inputs/method.txt', evidence=['inputs/claim.json'])
        self.worker.checkpoint()
        products = self.worker.check_session.products
        delivery = read_check_product(products, self.root/'task', report=reference)
        original = delivery['report']
        # Receive the same published subject/evidence under different producer
        # descriptions. None of these descriptions establishes qualification.
        for declaration in (None, '', 'independently_qualified'):
            report = dict(original)
            if declaration is None:
                report.pop('qualification')
            else:
                report['qualification'] = declaration
            raw = json.dumps(report).encode()
            def read(ref):
                return materials.read(products, ref['resource'], ref)
            received = read_check(raw, subject=original['subject'], read=read)
            self.assertEqual(received['report'], report)
            self.assertEqual(received['authority'], 'retention_only; qualification_required_separately')
            with self.assertRaisesRegex(ValueError, 'Missing or changed'):
                read_check(raw, subject=original['subject'], read=lambda ref: read(ref) + b'changed')
            with self.assertRaisesRegex(ValueError, 'exact subject'):
                read_check(raw, subject={'different': binding(b'other')}, read=read)

    def test_host_receives_same_check_with_bounded_recovery_and_original_materials(self):
        for failure, expected_count in [
            ({'code': 'PI_AI_ERROR', 'retryable': True, 'cause': {
                'kind': 'incomplete_response', 'transport': 'websocket', 'close_code': 1012}}, 2),
            ({'code': 'AUTH', 'retryable': False}, 1),
            ({'code': 'QUOTA_EXCEEDED', 'retryable': False}, 1),
            ({'code': 'PI_AI_ERROR', 'retryable': False}, 1),
        ]:
            with self.subTest(failure=failure):
                calls = []
                def launch(program, task, run, **options):
                    calls.append(run)
                    worker = Worker(run, program, check_task=task, check_context=options.get('resume'))
                    if len(calls) == 1:
                        worker.dispatch('proposal-check.write', {'name': 'retained.txt', 'text': 'Original unfinished work.'})
                    else:
                        self.assertEqual(options['resume'], calls[0])
                        self.assertEqual(worker.check_session.material('drafts/retained.txt'), b'Original unfinished work.')
                        worker.dispatch('proposal-check.write', {'name': 'report.json', 'text': self.report_draft()})
                        worker.dispatch('proposal-check.report', {'report': 'report.json',
                            'checker': 'inputs/method.txt', 'evidence': ['drafts/retained.txt']})
                    worker.checkpoint()
                    raw = (run/'worker/ledger.json').read_bytes()
                    (run/'autotqft-dsh-run.json').write_text(json.dumps({'body': {
                        'terminal': {'state': 'failed' if len(calls) == 1 else 'completed'},
                        'session': {'worker_ledger_sha256': binding(raw)['sha256'],
                                    'turn_end_kind': 'error' if len(calls) == 1 else 'completed',
                                    **({'inference_failure': failure} if len(calls) == 1 else {})}}}))
                    return 1 if len(calls) == 1 else 0
                host = research_host.Host({'python': sys.executable, 'read_paths': [],
                    'runtime_paths': [], 'review_interval_seconds': .001}, launch=launch)
                delivery, outcome = host.receive('proposal-check', self.root/'task',
                    self.root/('receiving-' + failure['code'] + '-' + str(expected_count)),
                    lambda run: research_loop._check_delivery(run, self.root/'task'))
                self.assertEqual(len(calls), expected_count)
                self.assertEqual(outcome['status'], 'delivered' if expected_count == 2 else 'host_unavailable')
                self.assertEqual(outcome['host'], str(calls[-1]))
                self.assertEqual(delivery is not None, expected_count == 2)
                if delivery is not None:
                    self.assertEqual(delivery['report']['qualification'], 'required_separately')
                    self.assertIsNone(research_loop._check_delivery(calls[0], self.root/'task'))

    def test_startup_failures_preserve_check_context_and_delivery_source(self):
        calls, originals = [], {}
        def launch(program, task, run, **options):
            calls.append((run, options.get('resume')))
            if len(calls) in (2, 3):
                run.mkdir(parents=True)
                (run/'startup.log').write_text('Failed before starting the Worker.')
                return 17
            worker = Worker(run, program, check_task=task, check_context=options.get('resume'))
            self.addCleanup(worker.close)
            if len(calls) == 1:
                worker.dispatch('proposal-check.write', {'name': 'notes.md', 'text': 'Original unfinished work.'})
            else:
                self.assertEqual(options.get('resume'), calls[0][0])
                self.assertEqual(worker.check_session.material('drafts/notes.md'), b'Original unfinished work.')
                worker.dispatch('proposal-check.write', {'name': 'report.json', 'text': self.report_draft()})
                worker.dispatch('proposal-check.report', {'report': 'report.json',
                    'checker': 'inputs/method.txt', 'evidence': ['drafts/notes.md']})
            worker.checkpoint()
            if len(calls) == 1:
                originals['ledger'] = (run/'worker/ledger.json').read_bytes()
                (run/'turn.json').write_text('{"kind":"error","code":"TRANSPORT","retryable":true}')
            return 1 if len(calls) == 1 else 0
        runtime = {'python': sys.executable, 'read_paths': [], 'runtime_paths': [], 'review_interval_seconds': .001}
        root, task = self.root/'receiving', self.root/'task'
        read = lambda run: research_loop._check_delivery(run, task)
        for expected_count in (2, 3):
            host = research_host.Host(runtime, launch=launch)
            product, outcome = host.receive('proposal-check', task, root, read)
            self.assertIsNone(product)
            self.assertEqual(outcome['status'], 'stage_incomplete')
            self.assertEqual(len(calls), expected_count)
        host = research_host.Host(runtime, launch=launch)
        product, outcome = host.receive('proposal-check', task, root, read)
        self.assertEqual(outcome['status'], 'delivered')
        self.assertEqual(outcome['host'], str(root/'attempt-0004'))
        self.assertEqual([prior for _, prior in calls], [None, calls[0][0], calls[0][0], calls[0][0]])
        self.assertEqual((calls[0][0]/'worker/ledger.json').read_bytes(), originals['ledger'])
        # An unstarted attempt cannot hide an already committed product either.
        (root/'attempt-0005').mkdir()
        again, received = host.receive('proposal-check', task, root, read)
        self.assertEqual(again, product)
        self.assertEqual(received['host'], str(root/'attempt-0004'))
        self.assertEqual(len(calls), 4)

    def test_missing_or_invalid_latest_checkpoint_never_falls_back_to_old_work(self):
        for defect in ('missing', 'malformed'):
            with self.subTest(defect=defect):
                root = self.root/defect
                for ordinal in (1, 2):
                    run = root/('attempt-%04d' % ordinal)
                    worker = Worker(run, 'proposal-check', check_task=self.root/'task')
                    self.addCleanup(worker.close)
                    worker.checkpoint()
                    research_host.store(run/'autotqft-dsh-run.json', {'body': {'session': {
                        'worker_ledger_sha256': binding((run/'worker/ledger.json').read_bytes())['sha256']}}})
                ledger = root/'attempt-0002/worker/ledger.json'
                if defect == 'missing':
                    ledger.unlink()
                else:
                    ledger.write_text('{')
                (root/'attempt-0003').mkdir()
                host = research_host.Host({'python': sys.executable, 'read_paths': [], 'runtime_paths': []},
                    launch=lambda *a, **k: self.fail('Invalid retained work must not trigger fresh research.'))
                with self.assertRaises((ValueError, FileNotFoundError)):
                    host.receive('proposal-check', self.root/'task', root,
                        lambda run: research_loop._check_delivery(run, self.root/'task'))

    def test_worker_retry_exhaustion_and_corrupted_resume_do_not_launch_more_work(self):
        calls = []
        def launch(program, task, run, **options):
            calls.append(run)
            worker = Worker(run, program, check_task=task, check_context=options.get('resume'))
            worker.dispatch('proposal-check.write', {'name': 'notes.md', 'text': 'Retained unfinished reasoning.'})
            worker.checkpoint()
            (run/'turn.json').write_text('{"kind":"error","code":"TRANSPORT","retryable":true}')
            return 1
        host = research_host.Host({'python': sys.executable, 'read_paths': [],
            'runtime_paths': [], 'review_interval_seconds': .001}, launch=launch)
        root = self.root/'bounded'
        read = lambda run: research_loop._check_delivery(run, self.root/'task')
        _, result = host.receive('proposal-check', self.root/'task', root, read)
        self.assertEqual(result['status'], 'host_unavailable')
        self.assertEqual(len(calls), 6)
        self.assertEqual(result['inference_retry']['failures'], 6)
        self.assertEqual(host.receive('proposal-check', self.root/'task', root, read)[1], result)
        self.assertEqual(len(calls), 6)
        # Explicit retry cannot bypass the original task/evidence binding.
        fixture_file(calls[-1]/'checks/inputs/claim.json').write_bytes(b'changed')
        with self.assertRaises(ValueError):
            host.receive('proposal-check', self.root/'task', root, read, retry_inference=True)
        self.assertEqual(len(calls), 7)
        self.assertFalse((calls[-1]/'worker/ledger.json').exists())

    def test_recovery_keeps_drafts_completed_units_and_catalogue_order(self):
        self.draft('checker.txt', 'print(3 * 7)')
        calculation = self.call('calculate', code='checker.txt', seconds=5)
        self.draft('notes.md', 'Unfinished reasoning, not a scientific report.')
        self.worker.ledger['errors'].append({'method': 'proposal-check.read',
                                            'class': 'invalid_request', 'reason': 'Unknown resource.'})
        before = self.call('describe', count=50)
        self.worker.checkpoint()
        original = (self.root/'run/worker/ledger.json').read_bytes()
        partial = self.root/'run/checks/calculations/0002'
        partial.mkdir()
        (partial/'uncommitted.txt').write_text('Not a completed calculation.')
        (self.root/'run/checks/report.json').write_text('Interrupted publication, not a report.')
        restored = Worker(self.root/'restored', 'proposal-check', check_task=self.root/'task',
                          check_context=self.root/'run')
        self.assertEqual(restored.dispatch('proposal-check.describe', {'count': 50})['resources'],
                         before['resources'])
        self.assertEqual(restored.check_session.ledger['calculations'],
                         [{k: calculation[k] for k in ('resource', 'sha256', 'byte_count')}])
        self.assertIsNone(restored.check_session.ledger['report'])
        self.assertEqual(restored.check_session.material('drafts/notes.md'),
                         b'Unfinished reasoning, not a scientific report.')
        self.assertEqual(restored.ledger['errors'], self.worker.ledger['errors'])
        self.assertFalse((self.root/'restored/checks/calculations/0002').exists())
        self.assertEqual((self.root/'run/worker/ledger.json').read_bytes(), original)
        self.assertTrue((partial/'uncommitted.txt').is_file())
        restored.checkpoint()
        again = Worker(self.root/'again', 'proposal-check', check_task=self.root/'task',
                       check_context=self.root/'restored')
        self.assertEqual(again.check_session.ledger, restored.check_session.ledger)

    def test_recovery_rejects_changed_task_and_committed_material_before_writing(self):
        self.draft('checker.txt', 'print(21)')
        result = self.call('calculate', code='checker.txt', seconds=5)
        self.worker.checkpoint()
        prepare_check_task(self.root/'changed', brief='A different claim.',
                           subjects={'principle_binding': ('claim.json', b'{}')})
        with self.assertRaisesRegex(ValueError, 'original role and task'):
            Worker(self.root/'wrong-task', 'proposal-check', check_task=self.root/'changed',
                   check_context=self.root/'run')
        self.assertFalse((self.root/'wrong-task').exists())
        output = next(ref for ref in result['files'] if ref['resource'].endswith('/stdout.txt'))
        fixture_file(self.root/'run/checks'/output['resource']).write_bytes(b'Changed evidence.')
        with self.assertRaises(ValueError):
            Worker(self.root/'corrupt', 'proposal-check', check_task=self.root/'task',
                   check_context=self.root/'run')
        self.assertFalse((self.root/'corrupt').exists())
        with self.assertRaisesRegex(ValueError, 'separate output root'):
            Worker(self.root/'run/child', 'proposal-check', check_task=self.root/'task',
                   check_context=self.root/'run')
        self.assertFalse((self.root/'run/child').exists())

    def test_recovery_checks_manifest_checkpoint_and_keeps_report_closed(self):
        self.draft('checker.txt', 'print(21)')
        result = self.call('calculate', code='checker.txt', seconds=5)
        self.draft('report.json', self.report_draft())
        report = self.call('report', report='report.json', checker='calculations/0001/code.txt',
                           evidence=[result['resource']])
        self.worker.checkpoint()
        ledger_path = self.root/'run/worker/ledger.json'
        raw = ledger_path.read_bytes()
        (self.root/'run/autotqft-dsh-run.json').write_text(json_text(
            {'body': {'session': {'worker_ledger_sha256': binding(raw)['sha256']}}}))
        restored = Worker(self.root/'restored', 'proposal-check', check_task=self.root/'task',
                          check_context=self.root/'run')
        read_check_product(self.root/'restored/checks', self.root/'task', report=report)
        with self.assertRaisesRegex(WorkerRefused, 'already frozen'):
            restored.dispatch('proposal-check.write', {'name': 'later.md', 'text': 'No new work.'})
        value = json.loads(raw)
        value['errors'].append({'reason': 'Changed after finalization.'})
        ledger_path.write_text(json_text(value))
        with self.assertRaisesRegex(ValueError, 'checkpoint differs'):
            Worker(self.root/'mixed', 'proposal-check', check_task=self.root/'task',
                   check_context=self.root/'run')
        self.assertFalse((self.root/'mixed').exists())

    def test_stopped_publication_exposes_only_checkpointed_resources(self):
        from autotqft.worker_transport import OperationStopped

        self.draft('checker.txt', 'print(21)')
        session = self.worker.check_session
        store = session.store
        before = self.call('describe', count=50)['resources']
        def interrupted_store(key, raw):
            ref = store(key, raw)
            if key == 'calculations/0001/record.json':
                raise OperationStopped()
            return ref
        with patch.object(session, 'store', side_effect=interrupted_store):
            with self.assertRaises(OperationStopped):
                self.call('calculate', code='checker.txt', seconds=5)
        self.assertEqual(self.call('describe', count=50)['resources'], before)
        self.assertEqual(session.ledger['calculations'], [])
        partial = fixture_file(self.root/'run/checks/calculations/0001/record.json')
        original = partial.read_bytes()
        self.worker.checkpoint()
        restored = Worker(self.root/'restored', 'proposal-check', check_task=self.root/'task',
                          check_context=self.root/'run')
        result = restored.dispatch('proposal-check.calculate', {'code': 'checker.txt', 'seconds': 5})
        self.assertEqual(result['resource'], 'calculations/0001/record.json')
        self.assertEqual(len(restored.check_session.ledger['calculations']), 1)
        self.assertEqual(partial.read_bytes(), original)

    def test_calculation_and_report_stop_preserve_one_complete_commit(self):
        from autotqft.worker_transport import OperationStopped

        for operation in ('calculate', 'report'):
            for committed in (False, True):
                with self.subTest(operation=operation, committed=committed):
                    root = self.root / (operation + str(committed))
                    worker = Worker(root, 'proposal-check', check_task=self.root/'task')
                    self.addCleanup(worker.close)
                    call = lambda verb, **args: worker.dispatch('proposal-check.' + verb, args)
                    call('write', name='checker.txt', text='print(21)')
                    call('calculate', code='checker.txt', seconds=5)
                    call('write', name='report.json', text=self.report_draft())
                    session = worker.check_session
                    publish = session.commit_output
                    def stopped(*args, **kwargs):
                        if committed:
                            publish(*args, **kwargs)
                        raise OperationStopped()
                    with patch.object(session, 'commit_output', side_effect=stopped):
                        with self.assertRaises(OperationStopped):
                            if operation == 'calculate':
                                call('calculate', code='checker.txt', seconds=5)
                            else:
                                call('report', report='report.json', checker='drafts/checker.txt',
                                     evidence=['inputs/inputs.json'])
                    worker.checkpoint()
                    original = (root/'worker/ledger.json').read_bytes()
                    restored = Worker(root.with_name(root.name+'-restored'), 'proposal-check',
                                      check_task=self.root/'task', check_context=root)
                    self.addCleanup(restored.close)
                    current = restored.check_session
                    self.assertEqual(current.ledger, session.ledger)
                    self.assertEqual(len(current.ledger['calculations']),
                                     1 + int(committed and operation == 'calculate'))
                    if committed and operation == 'report':
                        read_check_product(current.products, self.root/'task', report=current.ledger['report'])
                        with self.assertRaisesRegex(WorkerRefused, 'already frozen'):
                            restored.dispatch('proposal-check.write', {'name': 'new.txt', 'text': 'No new inference.'})
                    else:
                        self.assertIsNone(current.ledger['report'])
                        expected = len(current.ledger['calculations']) + 1
                        result = restored.dispatch('proposal-check.calculate', {'code': 'checker.txt', 'seconds': 5})
                        self.assertEqual(result['resource'], 'calculations/%04d/record.json' % expected)
                    self.assertEqual((root/'worker/ledger.json').read_bytes(), original)

    def test_recovery_rejects_catalogue_without_a_committed_operation(self):
        session = self.worker.check_session
        orphan = session.store('calculations/0001/partial.txt', b'Interrupted publication.')
        session.ledger['resources'].append(orphan)
        self.worker.checkpoint()
        with self.assertRaisesRegex(ValueError, 'catalogue differs from its committed operations'):
            Worker(self.root/'restored', 'proposal-check', check_task=self.root/'task',
                   check_context=self.root/'run')
        self.assertFalse((self.root/'restored').exists())

    def test_report_manifest_evidence_has_identical_read_and_recovery_meaning(self):
        from autotqft.lattice import materials
        self.draft('checker.txt', 'print(21)')
        self.draft('report.json', self.report_draft())
        ref = self.call('report', report='report.json', checker='drafts/checker.txt',
                        evidence=['inputs/inputs.json'])
        self.worker.checkpoint()
        expected = read_check_product(self.worker.check_session.products, self.root/'task', report=ref)
        restored = Worker(self.root/'restored', 'proposal-check', check_task=self.root/'task',
                          check_context=self.root/'run')
        self.addCleanup(restored.close)
        actual = read_check_product(restored.check_session.products, self.root/'task', report=ref)
        self.assertEqual(actual, expected)
        self.assertIn('inputs/inputs.json', {item['resource'] for item in actual['resources']})
        original = materials.select(self.worker.check_session.products, 'materials/checker.txt')
        original.path.write_bytes(b'Changed committed evidence.')
        with self.assertRaises(ValueError):
            Worker(self.root/'corrupt', 'proposal-check', check_task=self.root/'task',
                   check_context=self.root/'run')
        with self.assertRaises(ValueError):
            read_check_product(restored.check_session.products, self.root/'task', report=ref)

    def test_selected_check_reopens_without_worker_or_unrelated_attempts(self):
        self.draft('unused.txt', "raise ValueError('unrelated failed attempt')")
        unused = self.call('calculate', code='unused.txt', seconds=5)
        self.assertEqual(unused['status'], 'execution_failed')
        self.draft('checker.txt', 'print(3 * 7)')
        selected = self.call('calculate', code='checker.txt', seconds=5)
        output = next(ref for ref in selected['files'] if ref['resource'].endswith('/stdout.txt'))
        self.draft('report.json', self.report_draft())
        report = self.call('report', report='report.json', checker='calculations/0002/code.txt',
                           evidence=[output['resource']])
        self.worker.checkpoint()
        root = self.root / 'run/checks'
        before = read_check_product(root, self.root / 'task', report=report)
        kept = {r['resource'] for r in before['resources']}
        self.assertIn('calculations/0002/record.json', kept)
        self.assertIn('calculations/0002/code.txt', kept)
        self.assertFalse(any(key.startswith('calculations/0001/') for key in kept))
        (fixture_file(self.root / 'run/worker/ledger.json')).unlink()
        for path in (root / 'calculations/0001').iterdir():
            fixture_file(path).unlink()
        self.assertEqual(read_check_product(root, self.root / 'task', report=report), before)
        (fixture_file(root / output['resource'])).write_bytes(b'changed result')
        with self.assertRaises(ValueError):
            read_check_product(root, self.root / 'task', report=report)

    def test_check_reader_is_independent_of_theory_worker_and_research_history(self):
        import subprocess
        import sys

        self.draft('report.json', self.report_draft())
        report = self.call('report', report='report.json', checker='inputs/method.txt',
                           evidence=['inputs/claim.json'])
        _, files, _ = read_task(self.root / 'task', role='proposal_check')
        payload = {'files': {name: raw.decode() for name, raw in files.items()},
                   'resources': {name: raw.decode() for name, raw in self.worker.check_session.resources.items()},
                   'report': report['report']}
        probe = '''import builtins, json, sys
original = builtins.__import__
def isolated(name, *args, **kwargs):
    if name.startswith(('autotqft.realization', 'autotqft.dshworker', 'autotqft.search', 'autotqft.backends')):
        raise AssertionError('Scientific check reader imported its host: ' + name)
    return original(name, *args, **kwargs)
builtins.__import__ = isolated
from autotqft.lattice.checks import read_check, subject_bindings
d = json.load(sys.stdin)
result = read_check(json.dumps(d['report']).encode(), subject=subject_bindings({k:v.encode() for k,v in d['files'].items()}),
                    read=lambda ref: d['resources'][ref['resource']].encode())
assert result['report']['checks'][0]['status'] == 'unresolved'
assert result['report']['phase_assessment'] == 'not_assessed'
'''
        result = subprocess.run([sys.executable, '-B', '-c', probe], input=json_text(payload),
                                text=True, capture_output=True, timeout=20)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_check_product_binds_question_not_just_subject(self):
        self.draft('report.json', self.report_draft())
        report = self.call('report', report='report.json', checker='inputs/method.txt', evidence=['inputs/claim.json'])
        with self.assertRaisesRegex(ValueError, 'committed report reference'):
            read_check_product(self.root / 'run/checks', self.root / 'task', report=None)
        prepare_check_task(self.root / 'different-question', brief='Prove a strictly stronger statement.',
                           subjects={'principle_binding': ('claim.json', self.claim)},
                           references=[('method.txt', b'def run(x): return x')])
        with self.assertRaisesRegex(ValueError, 'selected request'):
            read_check_product(self.root / 'run/checks', self.root / 'different-question', report=report)

    def test_subject_names_do_not_choose_a_construction_framework(self):
        raw = b'%PDF-1.7\nOriginal derivation transport control'
        prepare_check_task(self.root / 'named', brief='Compare these explicitly identical subjects.',
                           subjects={'derivation': ('derivation.pdf', raw), 'reference': ('derivation.pdf', raw)})
        worker = Worker(self.root / 'named-run', 'proposal-check', check_task=self.root / 'named')
        self.assertEqual(worker.check_session.subject, {'derivation': binding(raw), 'reference': binding(raw)})

    def test_control_subjects_are_bound_and_retained_without_candidate_rejection(self):
        from autotqft.realization.lattice_task import definition_or_source_defects
        draft = json.loads(self.report_draft(status='failed'))
        row = draft['checks'][0]
        row.update(role='control', area='source_fidelity', expected_status='failed',
                   subject_resource='drafts/mutation.json',
                   claim='The deliberately changed coefficient equals the original formula.')
        self.draft('checker.txt', '# The control is expected to disprove this equality.\n')
        self.draft('mutation.json', '{"coefficient":-1,"scope":"deliberate mutation"}')
        self.draft('report.json', json_text(draft))
        answer = self.call('report', report='report.json', checker='drafts/checker.txt',
                           evidence=['inputs/claim.json'])
        report = answer['report']
        self.assertEqual(definition_or_source_defects(report), [])
        self.assertIn(report['checks'][0]['subject'], report['evidence'])
        self.assertEqual(report['checks'][0]['subject']['resource'], 'materials/mutation.json')
        self.worker.checkpoint()
        reopened = reopen_check_run(self.root / 'run', self.root / 'task')
        self.assertEqual(reopened['report'], report)

    def test_unlabelled_reports_are_historical_only_and_failures_remain_conservative(self):
        from autotqft.realization.lattice_task import definition_or_source_defects
        draft = json.loads(self.report_draft(status='failed'))
        draft['checks'][0].pop('role')
        draft['checks'][0]['area'] = 'source_fidelity'
        self.draft('checker.txt', '# Historical missing semantics control\n')
        self.draft('report.json', json_text(draft))
        with self.assertRaises(WorkerRefused):
            self.call('report', report='report.json', checker='drafts/checker.txt', evidence=['inputs/claim.json'])
        draft.update(subject=self.worker.check_session.subject,
                     checker={'name': 'historical', 'source_binding': binding(b'checker')})
        original = json_text(draft).encode()
        reopened = read_scoped_check(original, self.worker.check_session.subject)
        self.assertEqual(len(definition_or_source_defects(reopened)), 1)
        self.assertNotIn('role', reopened['checks'][0])
        self.assertEqual(json_text(reopened).encode(), original)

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

    def test_exact_json_evidence_navigation_keeps_failures_and_original_bytes(self):
        value = {'cases': [{'status': 'failed', 'residual': ['-1/2', 'i'],
                            'detail': 'α' * 19000}],
                 'unexamined': {'path': 'inputs/category.json'}, 'nonresult': None}
        raw = json.dumps(value, ensure_ascii=False, separators=(',', ':'))
        resource = self.draft('results.json', raw)
        first = self.call('read', resource=resource['resource'], json_path=[], characters=1)
        self.assertEqual(first['member_count'], len(value))
        keys = self.call('read', resource=resource['resource'], json_path=[], keys_only=True)
        self.assertEqual(set(json.loads(keys['text'])), set(value))
        self.assertEqual(self.call('read', resource=resource['resource'],
                                   json_path=['cases'])['element_count'], 1)
        pieces, offset = [], 0
        while offset is not None:
            page = self.call('read', resource=resource['resource'], json_path=['cases', 0],
                             offset=offset, characters=7000)
            pieces.append(page['text'])
            self.assertEqual({k: page[k] for k in ('sha256', 'byte_count')}, binding(raw.encode()))
            offset = page['next_offset']
        self.assertGreater(len(pieces), 2)
        self.assertEqual(json.loads(''.join(pieces)), value['cases'][0])
        self.assertIsNone(json.loads(self.call('read', resource=resource['resource'],
                                              json_path=['nonresult'])['text']))
        self.assertEqual(json.loads(self.call('read', resource=resource['resource'],
            json_path=['unexamined', 'path'])['text']), 'inputs/category.json')
        for path in (['missing'], ['cases', '0'], ['cases', True], ['cases', -1], ['cases', 1]):
            with self.subTest(path=path), self.assertRaises(WorkerRefused):
                self.call('read', resource=resource['resource'], json_path=path)
        self.assertEqual(self.worker.check_session.material('drafts/results.json'), raw.encode())
        for i, text in enumerate(('{"x":1,"x":2}', '{"x":NaN}', '{"x":Infinity}', 'not JSON')):
            key = self.draft('invalid-%d.txt' % i, text)['resource']
            self.assertEqual(self.call('read', resource=key)['text'], text)
            with self.subTest(text=text), self.assertRaises(WorkerRefused):
                self.call('read', resource=key, json_path=[])

    def test_multiple_check_selections_preserve_failures_and_role_isolation(self):
        raw = json_text({'failed': [{'residual': '-1/2', 'detail': 'α'*19000}],
                         'not_checked': None, 'path': 'inputs/category.json'})
        key = self.draft('batch.json', raw)['resource']
        paths = [['failed', 0], ['not_checked'], ['path']]
        batch = self.call('read', resource=key, json_paths=paths, characters=7000)
        for path, page in zip(paths, batch['selections']):
            single = self.call('read', resource=key, json_path=path, characters=7000)
            self.assertEqual({'authority': batch['authority'], 'resource': batch['resource'], **page}, single)
        self.assertEqual(batch['selections'][0]['next_offset'], 7000)
        self.assertIsNone(batch['selections'][1]['next_offset'])
        for hidden in ('inputs/category.json', '../private.json'):
            with self.assertRaises(WorkerRefused):
                self.call('read', resource=hidden, json_paths=[[]])
        with self.assertRaises(WorkerRefused):
            self.call('read', resource=key, json_paths=[['failed'], ['missing']])
        self.assertEqual(self.worker.check_session.material('drafts/batch.json'), raw.encode())

    def test_retained_check_program_transfers_with_new_inputs_and_keeps_failed_attempt(self):
        if not confined.execution_capability()['available']:
            self.skipTest('Qualified confined backend unavailable')
        code = ('import json, os\nfrom pathlib import Path\nfrom sympy import Matrix\n'
                'case = json.load(open("case.json"))\n'
                'a, b = Matrix(case["a"]), Matrix(case["b"])\n'
                'assert a.shape == b.shape == (2, 2), "two complete 2x2 operators required"\n'
                'r = a*b-b*a\n'
                'out = {"commuting": r.is_zero_matrix, "residual": [[str(x) for x in row] for row in r.tolist()]}\n'
                'Path(os.environ["RESEARCH_OUTPUT"], "result.json").write_text(json.dumps(out))\n')
        self.draft('check.txt', code)
        self.draft('case.json', '{"a":[[1]],"b":[[1]]}')
        failed = self.call('calculate', code='check.txt',
                           inputs=[{'name': 'case.json', 'resource': 'drafts/case.json'}],
                           outputs=['result.json'])
        self.assertEqual(failed['status'], 'execution_failed')
        saved = {r['resource']: self.worker.check_session.resources[r['resource']] for r in failed['files']}
        retained = next(r for r in failed['files'] if r['resource'].endswith('/code.txt'))
        self.draft('check.txt', 'raise RuntimeError("changed draft must not run")')
        z = [[1, 0], [0, -1]]
        self.draft('case.json', json_text({'a': z, 'b': z}))
        result = self.call('calculate', code=retained['resource'],
                          inputs=[{'name': 'case.json', 'resource': 'drafts/case.json'}],
                          outputs=['result.json'])
        self.assertEqual(result['status'], 'completed', result)
        output = next(r for r in result['files'] if r['resource'].endswith('/output-result.json'))
        self.assertTrue(json.loads(self.call('read', resource=output['resource'])['text'])['commuting'])
        self.assertEqual(result['code_binding'], binding(code.encode()))
        prepare_check_task(self.root / 'transfer-task', brief='Evaluate the supplied finite operators.',
                           subjects={'principle_binding': ('claim.json', self.claim)},
                           references=[('retained.txt', saved[retained['resource']]),
                                       ('case.json', json_text({'a': [[0, 1], [1, 0]], 'b': z}).encode())])
        other = Worker(self.root / 'transfer-run', 'proposal-check', check_task=self.root / 'transfer-task')
        transferred = other.dispatch('proposal-check.calculate', {'code': 'inputs/retained.txt',
            'inputs': [{'name': 'case.json', 'resource': 'inputs/case.json'}], 'outputs': ['result.json']})
        self.assertEqual(transferred['status'], 'completed', transferred)
        output = next(r for r in transferred['files'] if r['resource'].endswith('/output-result.json'))
        observed = json.loads(other.dispatch('proposal-check.read', {'resource': output['resource']})['text'])
        self.assertEqual(observed, {'commuting': False, 'residual': [['0', '-2'], ['2', '0']]})
        self.assertEqual(transferred['code_binding'], binding(code.encode()))
        self.assertEqual(transferred['scientific_authority'], 'unqualified_check_calculation')
        self.assertEqual(saved, {key: self.worker.check_session.resources[key] for key in saved})

    def action_output(self, result):
        self.assertEqual(result['status'], 'completed', result)
        ref = next(r for r in result['files'] if r['resource'].endswith('/output-action.json'))
        return json.loads(self.worker.check_session.resources[ref['resource']])

    def test_self_selected_physical_columns_keep_jw_signs_and_outside_destinations(self):
        import sympy as s
        example = Path(__file__).resolve().parents[3] / 'harness/contracts/examples/lattice-v2/square-fermion.json'
        model = {'format': 'lattice-model@v2', 'units': {'energy': 'E', 'length': 'a'},
            'lattice': {'vectors': [[1]], 'basis': [{'id': 'A', 'position': [0]}]},
            'local_spaces': json.loads(fixture_file(example).read_text())['local_spaces'], 'assignment': {'A': 'F'},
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
        (fixture_file(self.root / 'run/checks' / output['resource'])).write_text('{}')
        with self.assertRaisesRegex(ValueError, 'Changed research artifact'):
            reopen_check_run(self.root / 'run', self.root / 'task')

    def test_unbounded_boson_action_is_unsupported_without_a_scientific_verdict(self):
        import sympy as s
        path = Path(__file__).resolve().parents[3] / 'harness/contracts/examples/lattice-v2/ordinary-boson.json'
        model = json.loads(fixture_file(path).read_text())
        model.pop('conditions')
        model['instance']['shape'] = [1, 1]
        model['domains'] = {'site': {'members': ['a'], 'records': [{'id': 'one', 'members': {
            'a': {'basis': 'A', 'cell': [0, 0]}}}]}}
        model['terms'] = [{'id': 'drive', 'domain': 'site', 'coefficient': 1, 'operators': [['B', 'd0', 'a']], 'hc': True}]
        self.draft('boson.json', json_text(model))
        states_raw = '\n[ [[7]] ]\n'
        states = self.draft('states.json', states_raw)
        saved = self.call('action', model='boson.json', states=states['resource'])
        data = self.action_output(saved)
        self.assertEqual(saved['states_resource'], states['resource'])
        ref = next(x['resource'] for x in saved['files'] if x['resource'].endswith('/input-states.json'))
        self.assertEqual(self.worker.check_session.material(ref), states_raw.encode())
        self.assertEqual(data['status'], 'unsupported_or_invalid')
        self.assertNotIn('columns', data)
        self.assertEqual(data['phase_assessment'], 'not_assessed')
        invalid = self.action_output(self.call('action', model='boson.json', states=[[7]]))
        self.assertEqual(invalid['status'], 'unsupported_or_invalid')
        self.assertNotIn('columns', invalid)
        self.draft('states.json', '[]')
        self.assertEqual(self.action_output(self.call('action', model='boson.json', states=ref)), data)

    def test_action_enforces_resources_and_preserves_execution_nonresults(self):
        self.draft('model.json', '{}')
        with patch.object(confined, 'isolated_python') as execute:
            for key in ('../model.json', '/model.json', 'inputs/category.json', 'inputs/unknown.json'):
                with self.subTest(resource=key), self.assertRaises(WorkerRefused):
                    self.call('action', model=key, states=[[0]])
            for states in ([], [[0]]*17, [[True]], [[-1]], [[0.5]]):
                with self.subTest(states=states), self.assertRaises(WorkerRefused):
                    self.call('action', model='model.json', states=states)
            for raw in ('[]', '{}', '[', '[[true]]', '[[-1]]', '[[0.5]]', json.dumps([[0]]*17)):
                self.draft('states.json', raw)
                with self.subTest(raw=raw), self.assertRaises(WorkerRefused):
                    self.call('action', model='model.json', states='states.json')
            for key in ('../states.json', '/states.json', 'inputs/category.json', 'inputs/unknown.json'):
                with self.subTest(resource=key), self.assertRaises(WorkerRefused):
                    self.call('action', model='model.json', states=key)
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
        (fixture_file(self.root / 'task/claim.json')).write_bytes(b'{}')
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
        raw = (fixture_file(self.root / 'run/checks/report.json')).read_bytes()
        report = read_scoped_check(raw, {'principle_binding': binding(self.claim)})
        self.assertEqual(report['qualification'], 'required_separately')
        self.assertEqual(report['checker']['source_binding'], binding(b'def check(x): return None'))
        self.assertEqual(answer['report']['phase_assessment'], 'not_assessed')
        for verb, params in [('write', {'name': 'x.txt', 'text': 'new'}),
                             ('calculate', {'code': 'checker.txt'}),
                             ('report', {'report': 'report.json', 'checker': 'inputs/method.txt', 'evidence': ['inputs/claim.json']})]:
            with self.assertRaises(WorkerRefused): self.call(verb, **params)
        self.assertEqual(raw, (fixture_file(self.root / 'run/checks/report.json')).read_bytes())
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
        fixture_file(path).write_text('changed checker')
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
        self.assertEqual((fixture_file(self.root / 'run/checks/report.json')).read_bytes(),
                         (fixture_file(self.root / 'flat-run/checks/report.json')).read_bytes())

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
        with patch.object(confined, 'isolated_python', return_value=(
                {'status': 'unavailable'}, {'code.txt': b'print(1)'})) as run:
            out = self.call('calculate', code='check.txt')
        self.assertEqual(run.call_count, 1)
        self.assertEqual(out['status'], 'unavailable')
        self.assertEqual(len(self.worker.check_session.ledger['calculations']), 1)
        self.assertIn('unqualified', out['scientific_authority'])

    def test_actual_confined_execution_retains_success_failure_and_denied_read(self):
        if not confined.execution_capability()['available']:
            self.skipTest('Qualified confined backend unavailable')
        self.draft('input.json', '{"n":7}')
        code = self.draft('check.txt', 'import json\nprint(json.load(open("case.json"))["n"]**2)')
        out = self.call('calculate', code=code['resource'], inputs=[{'name': 'case.json', 'resource': 'drafts/input.json'}])
        self.assertEqual(out['status'], 'completed')
        self.assertEqual(out['code_binding'], {k: code[k] for k in ('sha256', 'byte_count')})
        ref = next(r for r in out['files'] if r['resource'].endswith('/stdout.txt'))
        self.assertEqual(self.call('read', resource=ref['resource'])['text'].strip(), '49')
        self.assertEqual(out['input_bindings'][0]['sha256'], binding(b'{"n":7}')['sha256'])
        private = self.root / 'outside.txt'; fixture_file(private).write_text('outside-canary')
        self.draft('denied.txt', 'print(open(' + repr(str(private)) + ').read())')
        denied = self.call('calculate', code='denied.txt')
        self.assertNotEqual(denied['status'], 'completed')
        self.assertNotIn(b'outside-canary', b''.join(self.worker.check_session.resources[r['resource']] for r in denied['files']))
        before = len(self.worker.check_session.ledger['calculations'])
        for key in ('../check.txt', 'drafts/../check.txt', 'drafts/drafts/check.txt',
                    '/check.txt', 'inputs/missing.txt'):
            with self.subTest(code=key), self.assertRaises(WorkerRefused):
                self.call('calculate', code=key)
        with self.assertRaises(WorkerRefused):
            self.call('calculate', code='check.txt', inputs=[{'name': 'same.txt', 'resource': 'inputs/method.txt'},
                                                           {'name': 'SAME.txt', 'resource': 'inputs/method.txt'}])
        self.assertEqual(len(self.worker.check_session.ledger['calculations']), before)


if __name__ == '__main__':
    unittest.main()
