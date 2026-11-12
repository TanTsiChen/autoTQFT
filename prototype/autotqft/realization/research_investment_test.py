"""Actual original-task dispatch, owner decisions and independent inquiries.

Role choices are scripted; these tests qualify enforcement, not scientific
judgment, physical equivalence, autonomous research yield or live adoption.
"""

from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager, redirect_stdout
import io
import json
from pathlib import Path
import shutil
import sqlite3
import tempfile
import threading
import time
import unittest
from unittest.mock import patch

from autotqft.dshworker import Worker, WorkerRefused
from autotqft.execution import investment
from autotqft.realization import research_host, research_investment, research_receiving
from autotqft.realization.proposal_check_program import prepare_check_task


SCOPE = {'question': 'Does the selected finite operator relation hold?',
         'purpose': 'Check this construction premise.', 'conditions': 'The supplied finite input.',
         'freedom': 'Choose exact or numerical checks and inspect counterexamples.',
         'return_boundary': 'Return the scoped finding before an independent successor.'}


class InvestmentTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        self.program = research_investment.Program.create(self.root/'control',
            owner='consumption owner', purpose='A selected construction program.')
        self.task = self.root/'task'
        prepare_check_task(self.task, brief=SCOPE['question'],
            subjects={'principle_binding': ('claim.json', b'{"claim":"finite relation"}')},
            references=[('method.txt', b'No independent mathematical qualification in this control.')])
        self.calls = []
        self.host = research_host.Host(launch=self.launch)

    def request(self, purpose=SCOPE['purpose'], task=None):
        return self.program.request('proposal-check', task or self.task, purpose=purpose)['request']

    def accept(self, request, **changes):
        return self.program.accept([request], scope={**SCOPE, **changes},
                                   reason='Explicit owner selection from the original request.')

    def launch(self, program, task, run, **options):
        self.calls.append(run)
        worker = Worker(run, program, check_task=task, check_context=options.get('resume'),
            investment={'binding': self.host.investment, 'root': str(self.host.investment_root)})
        report = {'checks': [{'id': 'finite', 'role': 'subject_claim', 'area': 'mechanism',
            'status': 'unresolved', 'claim': 'The finite relation', 'scope': 'Supplied input only',
            'findings': 'Control delivery; no independent physics calculation.'}], 'phase_assessment': 'not_assessed'}
        worker.dispatch('proposal-check.write', {'name': 'report.json', 'text': json.dumps(report)})
        worker.dispatch('proposal-check.report', {'report': 'report.json', 'checker': 'inputs/method.txt',
                                                'evidence': ['inputs/claim.json']})
        worker.checkpoint()
        return 0

    def test_pending_survives_restart_without_dispatch_or_repeated_request(self):
        request = self.request()
        first = self.program.inspect(request)
        for _ in range(3):
            restarted = research_investment.Program(self.program.root)
            self.assertEqual(restarted.dispatch(request, self.host)['status'], 'investment_pending')
            self.assertEqual(restarted.request('proposal-check', self.task, purpose=SCOPE['purpose']), first)
        self.assertEqual(self.calls, [])
        self.assertFalse((self.program.root/'calls').exists())

    def dispatch_cli(self, request, *options, launch=None):
        output = io.StringIO()
        def invoke(host, *args, **kwargs):
            self.host = host
            return (launch or self.launch)(*args, **kwargs)
        with patch('sys.argv', ['investment', '--root', str(self.program.root),
                'dispatch', request, '--once', *options]), redirect_stdout(output), \
             patch.object(research_host.Host, 'launch_native', invoke):
            research_investment.main()
        return json.loads(output.getvalue())

    def test_cli_allocation_survives_cold_dispatch_and_needs_explicit_extension(self):
        request = self.request()
        self.accept(request)
        now = time.time()
        allocation = dict(started_at=now-10, deadline=now-1, previous_deadlines=[])
        selected = self.root/'allocation.json'; selected.write_text(json.dumps(allocation))
        first = self.dispatch_cli(request, '--time-allocation', str(selected))
        self.assertEqual(first['status'], 'research_allocation_expired')
        original = Path(self.program.inspect(request)['original_root'])
        binding = (original/'investment.json').read_bytes()
        self.assertEqual(self.dispatch_cli(request)['status'], 'research_allocation_expired')
        self.assertEqual(self.dispatch_cli(request, '--retry-inference')['status'], 'research_allocation_expired')
        self.assertEqual(json.loads((original/'time-allocation.json').read_bytes()), allocation)
        self.assertEqual(self.calls, [])
        selected.write_text(json.dumps({**allocation, 'deadline': now+60}))
        with self.assertRaisesRegex(ValueError, 'Preserve the original time allocation'):
            self.dispatch_cli(request, '--time-allocation', str(selected))
        selected.write_text(json.dumps({**allocation, 'deadline': now+60,
                                       'previous_deadlines': [allocation['deadline']]}))
        self.assertEqual(self.dispatch_cli(request, '--time-allocation', str(selected))['status'], 'delivered')
        self.assertEqual(len(self.calls), 1)
        self.assertEqual((original/'investment.json').read_bytes(), binding)

    def exhaust_inference(self, request, host):
        failures = []
        def unavailable(program, task, run, **options):
            if program == 'proposal-check':
                worker = Worker(run, program, check_task=task, check_context=options.get('resume'),
                    investment={'binding': host.investment, 'root': str(host.investment_root)})
                worker.checkpoint()
            else:
                run.mkdir()
            (run/'turn.json').write_text(json.dumps(
                {'kind': 'error', 'code': 'SERVER', 'retryable': True}))
            failures.append(run)
            return 1
        host.launch = unavailable
        host.review_seconds = .001
        result = self.program.dispatch(request, host)
        self.assertEqual(result['status'], 'host_unavailable')
        self.assertEqual(len(failures), 6)
        return Path(self.program.inspect(request)['original_root'])

    def test_cli_retry_cannot_reopen_an_expired_closed_original(self):
        self.program.configure_receiving()
        for kind in ('proposal-check', 'numerical-episode'):
            with self.subTest(kind=kind):
                fixture = None
                options = []
                if kind == 'proposal-check':
                    request = self.request()
                else:
                    from autotqft.realization.research_host_test import ResearchHostTest
                    fixture = ResearchHostTest(); fixture.setUp()
                    self.addCleanup(fixture.doCleanups)
                    request = self.program.request(kind, fixture.prepare(), purpose=SCOPE['purpose'])['request']
                    runtime = self.root/'runtime.json'; runtime.write_text(json.dumps(fixture.runtime))
                    options = ['--runtime', str(runtime)]
                work = self.accept(request)
                allocation = self.root/'allocation.json'
                allocation.write_text(json.dumps(dict(started_at=0, deadline=1, previous_deadlines=[])))
                first = self.dispatch_cli(request, *options, '--time-allocation', str(allocation))
                self.assertEqual(first['status'], 'research_allocation_expired')
                original = self.program.inspect(request)['original_root']
                self.program.dispose(work, 'ended', reason='Explicitly close the never-started original.')
                result = self.dispatch_cli(request, *options, '--retry-inference')
                self.assertEqual(result['status'], 'ended')
                self.assertFalse(result['inference_attempted'])
                self.assertEqual(self.program.inspect(request)['original_root'], original)
                tokens = [r['token'] for r in self.program.pending_returns()]
                self.assertEqual(self.dispatch_cli(request, *options)['status'], 'ended')
                self.assertEqual([r['token'] for r in self.program.pending_returns()], tokens)
                self.assertEqual(self.calls, [])
                if fixture is not None:
                    self.assertEqual(fixture.calls, [])

    def test_cli_retry_is_explicit_and_retains_the_original_worker_entry(self):
        request = self.request()
        self.accept(request)
        original = self.exhaust_inference(request, self.host)
        binding = (original/'investment.json').read_bytes()
        self.assertEqual(self.dispatch_cli(request)['status'], 'host_unavailable')
        self.assertEqual(self.calls, [])
        result = self.dispatch_cli(request, '--retry-inference')
        self.assertEqual(result['status'], 'delivered')
        self.assertEqual(len(self.calls), 1)
        self.assertEqual(self.calls[0].parent, original)
        self.assertEqual((original/'investment.json').read_bytes(), binding)
        self.assertEqual(self.dispatch_cli(request)['status'], 'delivered')
        self.assertEqual(len(self.calls), 1)

    def test_cli_retry_receives_the_original_numerical_episode(self):
        from autotqft.realization.research_host_test import ResearchHostTest
        fixture = ResearchHostTest(); fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        episode = fixture.prepare()
        request = self.program.request('numerical-episode', episode, purpose=SCOPE['purpose'])['request']
        self.accept(request)
        self.assertEqual(self.exhaust_inference(request, fixture.host), episode)
        runtime = self.root/'runtime.json'; runtime.write_text(json.dumps(fixture.runtime))
        self.assertEqual(self.dispatch_cli(request, '--runtime', str(runtime),
            launch=fixture.launch)['status'], 'host_unavailable')
        self.assertEqual(fixture.calls, [])
        self.assertEqual(self.dispatch_cli(request, '--runtime', str(runtime),
            '--retry-inference', launch=fixture.launch)['status'], 'feedback_ready')
        self.assertEqual(fixture.calls, ['numerical', 'comparison', 'lattice'])
        self.assertEqual(self.program.inspect(request)['original_root'], str(episode))

    def test_saved_lattice_selection_receives_original_during_authority_outage(self):
        from autotqft.realization import lattice_task, study_handoff
        task = self.root/'proposal-task'
        lattice_task.freeze_task(task, role='lattice_proposer', files={
            'category.json': ('category', b'{"fixture":"transport only, no category validity claim"}'),
            'brief.md': ('brief', b'Receive the selected original; no new scientific inquiry.')})
        request = self.program.request('lattice-proposal', task, purpose=SCOPE['purpose'])['request']
        self.accept(request)
        attempts = []
        def launch(host, program, selected, run, **options):
            attempts.append(run)
            worker = Worker(run, program, lattice_task=selected, lattice_context=options.get('resume'),
                investment={'binding': host.investment, 'root': str(host.investment_root)})
            self.addCleanup(worker.close)
            if len(attempts) == 1:
                worker.dispatch('lattice-proposal.write', {'name': 'notes.md', 'text': 'Retained original finding.'})
                worker.checkpoint()
                return 130
            self.assertEqual(options['resume'], attempts[0])
            self.assertEqual(worker.dispatch('lattice-proposal.read',
                {'resource': 'drafts/notes.md'})['text'], 'Retained original finding.')
            with self.assertRaises(WorkerRefused) as refused:
                worker.dispatch('lattice-proposal.calculate', {'code': 'notes.md', 'seconds': 1})
            self.assertEqual(refused.exception.cls, 'implementation_failure')
            worker.dispatch('lattice-proposal.decide', {'action': 'stop', 'stop_kind': 'complete_episode',
                'reason': 'Receive this control only; no scientific finding.', 'sources': ['inputs/brief.md']})
            worker.checkpoint()
            return 0
        with patch.object(research_host.Host, 'launch_native', launch):
            self.assertEqual(self.program.dispatch(request, research_host.Host())['status'], 'host_interrupted')
            saved = json.loads(json.dumps(self.program.inspect(request)))
            original = Path(saved['original_root'])
            retained = (attempts[0]/'worker/ledger.json').read_bytes()
            self.program.database.rename(self.program.database.with_suffix('.offline'))
            with self.assertRaises(FileNotFoundError):
                research_investment.Program(self.program.root)
            # The documented outage path reads the saved original, without a
            # new Program, new root or replacement investment binding.
            research_host.checked_file(saved['entry']['source'])
            self.assertTrue((original/'investment.json').is_file())
            _, result = research_host.Host().receive('lattice-proposal', task, original,
                lambda run: study_handoff.read_lattice_decision(run, checkpoint=True, task=task))
            self.assertEqual(result['status'], 'delivered')
            self.assertEqual((attempts[0]/'worker/ledger.json').read_bytes(), retained)
            self.program.database.with_suffix('.offline').rename(self.program.database)
            self.assertEqual(self.program.dispatch(request, research_host.Host())['status'], 'delivered')
            self.assertEqual(len(attempts), 2)

    def test_same_task_copies_and_ended_work_return_the_original(self):
        request = self.request()
        work = self.accept(request)
        result = self.program.dispatch(request, self.host)
        self.assertEqual(result['status'], 'delivered')
        original = {p: p.read_bytes() for p in self.calls[0].rglob('*') if p.is_file()}
        self.program.dispose(work, 'answered', reason='The finite question has been received.',
                             evidence=[self.calls[0]/'worker/ledger.json'])
        renamed = self.root/'new-name'
        shutil.copytree(self.task, renamed)
        self.assertEqual(self.request(task=renamed), request)
        self.assertEqual(self.accept(request), work)  # Stale accept is not renewal.
        returned = self.program.dispatch(request, self.host)
        self.assertEqual(returned['host'], result['host'])
        self.assertEqual(len(self.calls), 1)
        self.assertEqual({p: p.read_bytes() for p in original}, original)
        self.assertEqual(self.program.inspect(request)['status'], 'answered')

    def test_different_successors_do_not_inherit_even_when_the_goal_is_unfinished(self):
        first = self.request('Determine the finite low-energy space.')
        work = self.accept(first)
        self.program.dispatch(first, self.host)
        self.program.dispose(work, 'answered', reason='Receive the finite space; discovery remains open.')
        for purpose in ('Study a drive.', 'Study echo control.', 'Study a readout mechanism.'):
            request = self.request(purpose)
            self.assertEqual(self.program.dispatch(request, self.host)['status'], 'investment_pending')
        self.assertEqual(len(self.calls), 1)
        self.accept(request, purpose=purpose, question='What does this readout change?')
        self.assertEqual(self.program.dispatch(request, self.host)['status'], 'delivered')
        self.assertEqual(len(self.calls), 2)

    def test_implementation_improvement_and_independent_replication_can_be_selected(self):
        answered = self.request('Known-family reference.')
        work = self.accept(answered)
        self.program.dispose(work, 'ended', reason='Further characterization has insufficient current value.')
        for purpose in ('Check reduced interaction complexity on the same target.',
                        'Independently qualify another method using the same original input.',
                        'Explore a new unindexed construction.'):
            request = self.request(purpose)
            self.assertEqual(self.program.dispatch(request, self.host)['status'], 'investment_pending')
            self.accept(request, purpose=purpose)
            self.assertEqual(self.program.dispatch(request, self.host)['status'], 'delivered')
        self.assertEqual(len(self.calls), 3)
        self.assertEqual(self.program.dispatch(answered, self.host)['status'], 'ended')

    def test_explicit_scoped_association_reuses_the_original_not_a_family_match(self):
        original = self.request()
        self.accept(original)
        result = self.program.dispatch(original, self.host)
        related = self.request('A differently expressed selected question.')
        self.assertEqual(self.program.dispatch(related, self.host)['status'], 'investment_pending')
        self.program.associate(related, original, reason='Owner checked that the physical question and purpose coincide.')
        self.assertEqual(self.program.dispatch(related, self.host)['host'], result['host'])
        self.assertEqual(len(self.calls), 1)

    def test_one_inquiry_can_accept_necessary_entries_atomically(self):
        first = self.request('Check the first premise of one construction.')
        second = self.request('Check the second premise of the same construction.')
        with self.assertRaises(ValueError):
            self.program.accept([first, 'not-an-original'], scope=SCOPE, reason='Invalid bundle.')
        self.assertEqual(self.program.inspect(first)['status'], 'investment_pending')
        work = self.program.accept([first, second], scope=SCOPE, reason='Both premises serve this question.')
        for request in (first, second):
            self.assertEqual(self.program.inspect(request)['work'], work)
            self.assertEqual(self.program.dispatch(request, self.host)['status'], 'delivered')
        self.assertEqual(len(self.calls), 2)
        self.assertNotEqual(self.program.inspect(first)['original_root'],
                            self.program.inspect(second)['original_root'])
        self.program.dispose(work, 'answered', reason='Both necessary premises have been received.')
        self.assertEqual(self.program.inspect(second)['status'], 'answered')

    def test_concurrent_reentry_uses_the_original_host_lock(self):
        request = self.request()
        self.accept(request)
        entered, release = threading.Event(), threading.Event()
        launch = self.launch
        def delayed(*args, **kwargs):
            entered.set()
            self.assertTrue(release.wait(10))
            return launch(*args, **kwargs)
        self.host.launch = delayed
        with ThreadPoolExecutor(max_workers=2) as pool:
            first = pool.submit(self.program.dispatch, request, self.host)
            try:
                self.assertTrue(entered.wait(10))
                second = research_investment.Program(self.program.root).dispatch(request, research_host.Host())
                self.assertEqual(second['status'], 'host_active')
            finally:
                release.set()
            self.assertEqual(first.result(timeout=10)['status'], 'delivered')
        self.assertEqual(len(self.calls), 1)

    def test_interruption_before_native_entry_preserves_association(self):
        request = self.request()
        self.accept(request)
        with patch.object(self.host, 'receive', side_effect=KeyboardInterrupt), self.assertRaises(KeyboardInterrupt):
            self.program.dispatch(request, self.host)
        original = self.program.inspect(request)['original_root']
        result = research_investment.Program(self.program.root).dispatch(request, self.host)
        self.assertEqual(result['status'], 'delivered')
        self.assertEqual(self.program.inspect(request)['original_root'], original)
        self.assertEqual(len(self.calls), 1)

    def test_lost_receiving_reply_does_not_repeat_completed_native_work(self):
        request = self.request()
        self.accept(request)
        receive = self.host.receive
        def lost(*args, **kwargs):
            receive(*args, **kwargs)
            raise ConnectionError('Injected reply loss after original delivery.')
        with patch.object(self.host, 'receive', side_effect=lost), self.assertRaises(ConnectionError):
            self.program.dispatch(request, self.host)
        self.assertEqual(self.program.dispatch(request, self.host)['status'], 'delivered')
        self.assertEqual(len(self.calls), 1)

    def test_paused_work_does_not_block_another_inquiry_or_self_renew(self):
        request = self.request()
        work = self.accept(request)
        self.program.dispose(work, 'paused', reason='Await a useful changed premise.')
        self.assertEqual(self.program.dispatch(request, self.host)['status'], 'paused')
        self.assertEqual(self.accept(request), work)
        self.assertEqual(self.program.inspect(request)['status'], 'paused')
        other = self.request('A physically distinct useful transfer question.')
        self.accept(other)
        self.assertEqual(self.program.dispatch(other, self.host)['status'], 'delivered')
        with self.assertRaises(ValueError):
            self.program.renew(work, reason='The researcher says continue.', evidence=[])
        basis = self.root/'changed-premise.txt'; basis.write_text('Owner-received changed premise.')
        self.program.renew(work, reason='The owner accepts this premise for the original scope.', evidence=[basis])
        self.assertEqual(self.program.dispatch(request, self.host)['status'], 'delivered')
        self.assertEqual(len(self.calls), 2)

    def test_changed_input_and_wrong_scope_fail_without_launch(self):
        request = self.request()
        self.accept(request)
        with self.assertRaises(ValueError):
            self.accept(request, purpose='A different independent purpose.')
        (self.task/'inputs.json').chmod(0o600)
        (self.task/'inputs.json').write_text('{}')
        with self.assertRaises(ValueError):
            self.program.dispatch(request, self.host)
        self.assertEqual(self.calls, [])

    def test_terminal_work_cannot_be_paused_and_renewed(self):
        basis = self.root/'basis.txt'; basis.write_text('Original control evidence.')
        for terminal in ('ended', 'answered'):
            with self.subTest(terminal=terminal):
                request = self.request('Terminal control: ' + terminal)
                work = self.accept(request)
                self.program.dispose(work, terminal, reason='Owner closes further investment.')
                closed = self.program.inspect(request)
                with self.assertRaises(ValueError):
                    self.program.dispose(work, 'paused', reason='Delayed pause after closure.')
                self.assertEqual(self.program.inspect(request), closed)
                with self.assertRaises(ValueError):
                    self.program.renew(work, reason='Resume the original purpose.', evidence=[basis])
                self.program.dispose(work, terminal, reason='Repeated closure remains inactive.')
                self.assertEqual(self.accept(request), work)
                self.assertEqual(self.program.dispatch(request, self.host)['status'], terminal)
                other_terminal = 'answered' if terminal == 'ended' else 'ended'
                self.program.dispose(work, other_terminal, reason='Annotate closure without new investment.')
                with self.assertRaises(ValueError):
                    self.program.dispose(work, 'paused', reason='Closure annotation is not renewal.')
                self.assertEqual(self.program.dispatch(request, self.host)['status'], other_terminal)
        self.assertEqual(self.calls, [])

    def test_cold_files_receiving_survives_authority_outage_without_starting_next_role(self):
        from autotqft.realization.research_host_test import ResearchHostTest
        fixture = ResearchHostTest(); fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        episode = fixture.prepare()
        request = self.program.request('numerical-episode', episode, purpose='Original receiving control.')['request']
        self.accept(request)
        calls = []
        def pause(program, task, run, **options):
            calls.append(run)
            research_host.store(run/'pending.json', {'review_at': time.time()-1,
                'reason': 'Receive the original numerical result.'})
            return 0
        fixture.host.launch = pause
        with patch.object(fixture.host, 'file_access', return_value=None):
            self.program.dispatch(request, fixture.host, follow=False)
        original = calls[0]
        saved = (original/'pending.json').read_bytes()
        self.program.database.rename(self.program.database.with_suffix('.offline'))
        received = []
        def receive(program, task, run, **options):
            received.append(run)
            self.assertEqual(options['resume'], original)
            self.assertIn('Investment authority is unavailable', options['prompt'])
            return fixture.launch(program, task, run, **options)
        cold = research_host.Host(fixture.runtime, launch=receive)
        # NUM is received; comparison has no original context and cannot start.
        with patch.object(cold, 'file_access', return_value=None), self.assertRaises(investment.InvestmentUnavailable):
            cold.episode(episode, follow=False)
        self.assertEqual(len(received), 1)
        self.assertTrue((episode/'numerical-report.json').is_file())
        self.assertEqual(fixture.calls, ['numerical'])
        self.assertEqual((original/'pending.json').read_bytes(), saved)
        self.assertEqual(cold.investment, json.loads((episode/'investment.json').read_bytes())['binding'])
        self.program.database.with_suffix('.offline').rename(self.program.database)
        cold.launch = fixture.launch
        with patch.object(cold, 'file_access', return_value=None):
            self.assertEqual(cold.episode(episode, follow=False)['status'], 'feedback_ready')
        self.assertEqual(fixture.calls, ['numerical', 'comparison', 'lattice'])
        self.assertEqual(len(received), 1)

    def test_native_resume_keeps_binding_and_refuses_new_entry_during_outage(self):
        request = self.request(); work = self.accept(request)
        def pause(program, task, run, **options):
            worker = Worker(run, program, check_task=task,
                investment={'binding': self.host.investment, 'root': str(self.host.investment_root)})
            worker.dispatch('proposal-check.write', {'name': 'original.txt', 'text': 'Retained finding.'})
            worker.checkpoint()
            return 0
        self.host.launch = pause
        self.program.dispatch(request, self.host, follow=False)
        root = Path(self.program.inspect(request)['original_root'])
        original = root/'attempt-0001'
        self.program.database.rename(self.program.database.with_suffix('.offline'))
        cold = research_host.Host(); cold.bind_investment(root)
        with patch.object(research_host.subprocess, 'run') as launch:
            launch.return_value.returncode = 0
            self.assertEqual(cold.launch_native('proposal-check', self.task, root/'attempt-0002', resume=original), 0)
            binding = json.loads(launch.call_args.kwargs['env']['AUTOTQFT_INVESTMENT'])
            self.assertEqual(binding, {'binding': cold.investment, 'root': str(root)})
            with self.assertRaises(investment.InvestmentUnavailable):
                cold.launch_native('proposal-check', self.task, root/'new-entry')
            with self.assertRaises(investment.InvestmentRequired):
                cold.launch_native('proposal-check', self.task, root/'wrong-context', resume=self.task)
            with self.assertRaises(ValueError):
                cold.launch_native('proposal-check', self.task, original, resume=original)
            self.assertEqual(launch.call_count, 1)
        worker = Worker(root/'received', 'proposal-check', check_task=self.task, check_context=original,
                        investment=binding)
        self.assertIn('Retained finding.', worker.dispatch('proposal-check.read', {'resource': 'drafts/original.txt'})['text'])
        with self.assertRaises(WorkerRefused) as caught:
            worker.dispatch('proposal-check.calculate', {'code': 'original.txt', 'seconds': 1})
        self.assertEqual(caught.exception.cls, 'implementation_failure')
        worker.dispatch('proposal-check.write', {'name': 'closeout.txt', 'text': 'Original received.'})
        worker.checkpoint()
        # Unavailability is not permission to ignore a readable refusal or to
        # change the protected caller binding when cold-receiving an original.
        self.program.database.with_suffix('.offline').rename(self.program.database)
        with investment.transaction(self.program.database) as db:
            db.execute('DELETE FROM investment_surface WHERE work=?', (work,))
        with patch.object(research_host.subprocess, 'run') as launch:
            with self.assertRaises(investment.InvestmentRequired):
                cold.launch_native('proposal-check', self.task, root/'unregistered', resume=original)
            import uuid
            cold.investment = {**cold.investment, 'work': str(uuid.uuid4())}
            with self.assertRaises(ValueError):
                cold.bind_investment(root)
            with self.assertRaises(investment.InvestmentRequired):
                cold.launch_native('proposal-check', self.task, root/'unknown-work', resume=original)
            launch.assert_not_called()

    def test_withdrawn_worker_can_deliver_but_cannot_start_calculations(self):
        request = self.request()
        work = self.accept(request)
        def launch(program, task, run, **options):
            worker = Worker(run, program, check_task=task,
                investment={'binding': self.host.investment, 'root': str(self.host.investment_root)})
            self.program.dispose(work, 'ended', reason='Owner ended additional investment.')
            with self.assertRaises(WorkerRefused) as caught:
                worker.dispatch('proposal-check.calculate', {'script': 'anything'})
            self.assertEqual(caught.exception.cls, 'investment_required')
            self.assertNotIn(SCOPE['purpose'], str(caught.exception))
            worker.dispatch('proposal-check.write', {'name': 'closeout.txt', 'text': 'Original findings remain available.'})
            worker.checkpoint()
            return 0
        self.host.launch = launch
        self.program.dispatch(request, self.host, follow=False)

    def test_selected_subject_history_is_attached_before_a_new_decision(self):
        request = self.request()
        work = self.accept(request)
        self.program.dispose(work, 'ended', reason='This premise has already been answered.')
        next_request = self.request('A proposed independent refinement.')
        related = self.program.inspect(next_request)['related_originals']
        self.assertEqual(len(related), 1)
        self.assertEqual(related[0]['id'], request)
        self.assertEqual(related[0]['status'], 'ended')
        self.assertEqual(related[0]['reason'], 'This premise has already been answered.')
        self.assertEqual(self.program.dispatch(next_request, self.host)['status'], 'investment_pending')

    def test_existing_answer_is_received_without_rerunning_the_old_question(self):
        request = self.request()
        work = self.accept(request)
        original = self.root/'existing-result.txt'; original.write_text('Original finite finding E1399.')
        self.program.dispose(work, 'answered', reason='Receive the already answered question.', evidence=[original])
        result = self.program.dispatch(request, self.host)
        self.assertEqual(result['status'], 'answered')
        reference = result['decisions'][-1]['evidence'][0]
        retained = Path(reference['file'])
        self.assertNotEqual(retained, original)
        self.assertTrue(retained.is_relative_to(self.program.root))
        self.assertEqual(retained.read_bytes(), original.read_bytes())
        self.assertEqual(self.calls, [])
        original.write_text('Changed original')
        original.unlink()
        cold = research_investment.Program(self.program.root)
        received = cold.dispatch(request, self.host)
        # Each observation has a fresh publication receipt, while the retained
        # scientific finding and its selected evidence remain unchanged.
        self.assertEqual(research_receiving.original_outcome(received),
                         research_receiving.original_outcome(result))
        self.assertEqual(research_host.checked_file(reference).read_text(), 'Original finite finding E1399.')
        retained.write_text('Changed retained evidence')
        with self.assertRaises(ValueError):
            cold.dispatch(request, self.host)
        self.assertEqual(self.calls, [])

    def test_pause_and_renew_retain_their_selected_versions_of_one_working_note(self):
        request = self.request()
        work = self.accept(request)
        note = self.root/'owner-review.md'
        note.write_text('First finite result; further investment is paused.')
        self.program.dispose(work, 'paused', reason='Receive the original finite result.', evidence=[note])
        note.write_text('New basis for the same original question.')
        self.program.renew(work, reason='Select the new basis explicitly.', evidence=[note])
        note.write_text('Later working draft, not selected in either decision.')
        cold = research_investment.Program(self.program.root)
        inspected = cold.inspect(request)
        self.assertEqual(inspected['status'], 'accepted')
        decisions = inspected['decisions'][-2:]
        self.assertEqual([d['disposition'] for d in decisions], ['paused', 'renewed'])
        retained = [research_host.checked_file(d['evidence'][0]).read_text() for d in decisions]
        self.assertEqual(retained, ['First finite result; further investment is paused.',
                                   'New basis for the same original question.'])
        self.assertEqual(cold.dispatch(request, self.host)['status'], 'delivered')
        self.assertEqual(len(self.calls), 1)

    def test_failed_decision_does_not_publish_authority_or_partial_evidence(self):
        request = self.request()
        work = self.accept(request)
        note = self.root/'owner-review.md'; note.write_text('Selected finite evidence.')
        for operation in ('dispose', 'renew'):
            if operation=='renew':
                self.program.dispose(work, 'paused', reason='Pause the original inquiry.')
            before = self.program.inspect(request)
            files_before = set(self.program.root.rglob('*'))
            with self.subTest(operation=operation, failure='missing second file'):
                with self.assertRaises((ValueError, OSError)):
                    if operation=='dispose':
                        self.program.dispose(work, 'ended', reason='Receive finite evidence.',
                                             evidence=[note, self.root/'missing.txt'])
                    else:
                        self.program.renew(work, reason='Select a new basis.',
                                           evidence=[note, self.root/'missing.txt'])
                self.assertEqual(before, self.program.inspect(request))
                self.assertEqual(set(self.program.root.rglob('*')), files_before)
            retain = research_investment.materials.retain
            def fail_copy(*args, **kwargs):
                retain(*args, **kwargs)
                raise OSError('Injected copy failure before returning its reference')
            with self.subTest(operation=operation, failure='first selected copy'), patch.object(
                    research_investment.materials, 'retain', side_effect=fail_copy):
                with self.assertRaisesRegex(OSError, 'copy failure'):
                    if operation=='dispose':
                        self.program.dispose(work, 'ended', reason='Receive finite evidence.', evidence=[note])
                    else:
                        self.program.renew(work, reason='Select a new basis.', evidence=[note])
                self.assertEqual(before, self.program.inspect(request))
                self.assertEqual(set(self.program.root.rglob('*')), files_before)
            with investment.transaction(self.program.database) as db:
                db.execute("""CREATE TRIGGER refuse_decision BEFORE INSERT ON investment_decision
                              BEGIN SELECT RAISE(ABORT, 'injected decision storage failure'); END""")
            try:
                with self.subTest(operation=operation, failure='decision transaction'):
                    with self.assertRaises(sqlite3.IntegrityError):
                        if operation=='dispose':
                            self.program.dispose(work, 'ended', reason='Receive finite evidence.', evidence=[note])
                        else:
                            self.program.renew(work, reason='Select a new basis.', evidence=[note])
                    self.assertEqual(before, self.program.inspect(request))
                    self.assertEqual(set(self.program.root.rglob('*')), files_before)
            finally:
                with investment.transaction(self.program.database) as db:
                    db.execute('DROP TRIGGER refuse_decision')
        self.assertEqual(self.calls, [])

    def test_committed_decision_keeps_its_evidence_when_acknowledgement_is_lost(self):
        transaction = investment.transaction
        for operation in ('dispose', 'renew'):
            request = self.request('A separate '+operation+' publication control.')
            work = self.accept(request)
            if operation=='renew':
                self.program.dispose(work, 'paused', reason='Pause this original inquiry.')
            note = self.root/(operation+'-note.txt')
            note.write_text('Selected '+operation+' evidence.')
            interrupted = False
            @contextmanager
            def lose_acknowledgement(database):
                nonlocal interrupted
                with transaction(database) as db:
                    yield db
                if not interrupted:
                    interrupted = True
                    raise OSError('Injected lost acknowledgement after commit')
            with self.subTest(operation=operation), patch.object(
                    investment, 'transaction', lose_acknowledgement):
                with self.assertRaisesRegex(OSError, 'after commit'):
                    if operation=='dispose':
                        self.program.dispose(work, 'answered', reason='Receive finite evidence.', evidence=[note])
                    else:
                        self.program.renew(work, reason='Select a new basis.', evidence=[note])
            note.unlink()
            cold = research_investment.Program(self.program.root)
            retained = cold.inspect(request)['decisions'][-1]['evidence'][0]
            self.assertEqual(research_host.checked_file(retained).read_text(),
                             'Selected '+operation+' evidence.')
            self.assertEqual(cold.dispatch(request, self.host)['status'],
                             'answered' if operation=='dispose' else 'delivered')
        self.assertEqual(len(self.calls), 1)

    def test_numerical_episode_keeps_blind_inputs_and_returns_successor_to_owner(self):
        from autotqft.realization.research_host_test import ResearchHostTest
        fixture = ResearchHostTest(); fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        fixture.stop = False
        episode = fixture.prepare()
        request = self.program.request('numerical-episode', episode, purpose='A selected finite physical question.')['request']
        self.accept(request)
        result = self.program.dispatch(request, fixture.host)
        self.assertEqual(result['status'], 'feedback_ready')
        self.assertEqual(fixture.calls, ['numerical', 'comparison', 'lattice'])
        # A newly requested study is only an original delivered decision. This
        # caller does not route it, relabel it as the old question or launch NUM.
        from autotqft.realization import study_handoff
        decision = study_handoff.read_lattice_decision(result['feedback_run'], checkpoint=True,
                                                       task=episode/'feedback-input')
        self.assertEqual(decision['action'], 'study')
        self.assertEqual(decision['numerical_research']['question'], fixture.followup_question)
        grants = json.loads((episode/'numerical-0001-grants.json').read_bytes())
        self.assertEqual(set(grants['investment']), {'database', 'work'})
        self.assertNotIn('TARGET_CONTEXT', json.dumps(grants))
        self.assertNotIn('purpose', grants['investment'])
        self.assertEqual(self.program.dispatch(request, fixture.host)['status'], 'feedback_ready')
        self.assertEqual(fixture.calls, ['numerical', 'comparison', 'lattice'])
        # A cold, otherwise unconfigured Host cannot drop the original binding
        # and prepare/receive another inquiry by changing the output directory.
        cold = research_host.Host(fixture.runtime)
        cold.bind_investment(episode)
        with self.assertRaises(investment.InvestmentRequired):
            cold.prepare(fixture.root/'successor', fixture.candidate, None, fixture.category)
        with self.assertRaises(investment.InvestmentRequired):
            cold.receive('proposal-check', self.task, self.root/'new-caller', lambda run: None)

    def test_unused_remote_runtime_does_not_block_a_worker_entry(self):
        request = self.request()
        self.accept(request)
        self.host.runtime = {'python': '/operator/python', 'read_paths': [], 'runtime_paths': [],
            'remote': {'command': ['/unused/operator/control']}}
        self.assertEqual(self.program.dispatch(request, self.host)['status'], 'delivered')
        self.assertEqual(len(self.calls), 1)


if __name__ == '__main__':
    unittest.main()
