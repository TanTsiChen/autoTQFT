"""Actual original-task dispatch, owner decisions and independent inquiries.

Role choices are scripted; these tests qualify enforcement, not scientific
judgment, physical equivalence, autonomous research yield or live adoption.
"""

from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import shutil
import tempfile
import threading
import unittest
from unittest.mock import patch

from autotqft.dshworker import Worker, WorkerRefused
from autotqft.execution import investment
from autotqft.realization import research_host, research_investment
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
        self.assertEqual(result['decisions'][-1]['evidence'][0]['file'], str(original))
        self.assertEqual(self.calls, [])
        original.write_text('Changed original')
        with self.assertRaises(ValueError):
            self.program.dispatch(request, self.host)
        self.assertEqual(self.calls, [])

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

    def test_remote_authority_copy_is_refused_before_new_invocation(self):
        request = self.request()
        self.accept(request)
        host = research_host.Host({'python': '/operator/python', 'read_paths': [], 'runtime_paths': [],
            'remote': {'command': ['/operator/control']}})
        with self.assertRaisesRegex(ValueError, 'one file owner'):
            self.program.dispatch(request, host)
        self.assertNotIn('original_root', self.program.inspect(request))


if __name__ == '__main__':
    unittest.main()
