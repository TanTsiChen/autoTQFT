"""Whole owner -> continuing search -> Program -> Worker receiving controls."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import redirect_stdout
import io
import json
from pathlib import Path
import tempfile
import threading
import sys
import unittest
from unittest.mock import patch

from autotqft.dshworker import Worker, WorkerRefused
from autotqft.realization import lattice_task, research_host, research_investment, research_scope, research_search
from autotqft.realization.proposal_check_program import prepare_check_task


class SearchTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        self.program = research_investment.Program.create(self.root/'control',
            owner='consumption owner', purpose='Explore useful constructions after individual candidates end.')
        self.search = research_search.Search.create(self.program)
        self.calls = []
        self.host = research_host.Host(launch=self.launch)

    def request(self, name, *, accepted=True):
        task = self.root/name
        prepare_check_task(task, brief='Check the construction premise for '+name,
            subjects={'principle_binding': ('claim.json', json.dumps({'claim': name}).encode())},
            references=[('method.txt', b'Scripted role: this test establishes no physical phase.')])
        request = self.program.request('proposal-check', task, purpose=name)['request']
        if accepted:
            self.program.accept([request], scope={
                'question': 'Does this finite mechanism premise hold for '+name+'?',
                'purpose': 'Select a consequential physical inquiry.', 'conditions': 'Supplied finite model.',
                'freedom': 'Check the premise and competing explanations.',
                'return_boundary': 'Return the result before a new independent inquiry.'},
                reason='Owner accepts this distinct bounded physical question.')
        return request

    def choose(self, *requests, received=(), **kw):
        return self.search.decide(revision=self.search.status()['revision'],
            reason='Owner selected a consequential follow-through.', requests=requests, received=received, **kw)

    def launch(self, program, task, run, **options):
        self.calls.append(run)
        worker = Worker(run, program, check_task=task, check_context=options.get('resume'),
            investment={'binding': self.host.investment, 'root': str(self.host.investment_root)})
        return self.deliver(worker)

    def deliver(self, worker):
        report = {'checks': [{'id': 'premise', 'role': 'subject_claim', 'area': 'mechanism',
            'status': 'unresolved', 'claim': 'Finite physical premise', 'scope': 'Selected input only',
            'findings': 'No phase or novelty claim in this receiving control.'}], 'phase_assessment': 'not_assessed'}
        worker.dispatch('proposal-check.write', {'name': 'report.json', 'text': json.dumps(report)})
        worker.dispatch('proposal-check.report', {'report': 'report.json', 'checker': 'inputs/method.txt',
                                                'evidence': ['inputs/claim.json']})
        worker.checkpoint()
        return 0

    def test_candidate_stop_does_not_complete_search_and_accepted_replacement_enters(self):
        first = self.request('known-candidate')
        self.choose(first)
        result = self.search.run(first, self.host)
        self.assertEqual(result['status'], 'search_decision_required')
        self.assertTrue(result['entries'][first]['outcome']['delivery_available'])
        self.program.dispose(self.program.inspect(first)['work'], 'ended',
                             reason='The candidate is a known construction; preserve its finite result.')
        new = self.request('different-mechanism')
        reopened = research_search.Search(research_investment.Program(self.program.root))
        result = reopened.advance(lambda request: self.host, decision={
            'revision': result['revision'], 'reason': 'Pursue the independently accepted new mechanism.',
            'received': [result['returns'][0]['return']], 'requests': [new]})
        self.assertEqual(len(self.calls), 2)
        self.assertNotEqual(self.calls[0], self.calls[1])
        self.assertEqual(result['status'], 'search_decision_required')
        self.assertEqual(self.program.inspect(first)['status'], 'ended')

    def owner_prompt(self, selected):
        stream = io.StringIO()
        with patch.object(sys, 'argv', ['research_scope', 'prompt', '--task', str(selected.root),
                                       '--search-root', str(self.program.root)]), redirect_stdout(stream):
            research_scope.main()
        prompt = stream.getvalue()
        position = json.loads(prompt.split('\nCurrent continuing-search position:\n', 1)[1])
        return prompt, position

    def test_owner_reentry_keeps_objective_and_receives_current_search_without_reports(self):
        brief = self.root/'objective.txt'
        brief.write_text('Find a useful construction; decide the value of further research from evidence.')
        selected = research_scope.prepare(self.root/'owner-input', brief=brief)
        original = self.request('first-premise')
        self.choose(original)
        _, before = self.owner_prompt(selected)
        self.assertEqual(before['ready'], [original])
        returned = self.search.run(original, self.host)
        self.program.dispose(self.program.inspect(original)['work'], 'answered',
                             reason='This bounded premise was checked; the objective is still open.')
        prompt, current = self.owner_prompt(selected)
        self.assertIn(research_scope.OPERATING_GUIDANCE, prompt)
        self.assertIn(brief.read_text(), prompt)
        self.assertEqual(current['status'], 'search_decision_required')
        self.assertEqual(current['returns'], [{'request': original,
            'return': returned['returns'][0]['return'], 'status': 'delivered'}])
        self.assertNotIn('entries', current)
        self.assertNotIn('outcome', current['returns'][0])
        self.assertEqual(self.search.status(), returned)
        self.assertEqual(len(self.calls), 1)

        # Receiving all existing work still leaves the owner decision open.
        self.choose(received=[current['returns'][0]['return']])
        _, received = self.owner_prompt(selected)
        self.assertEqual(received['returns'], [])
        self.assertEqual(received['status'], 'search_decision_required')
        successor = self.request('distinct-next-question')
        self.choose(successor)
        _, next_position = self.owner_prompt(selected)
        self.assertEqual(next_position['ready'], [successor])
        self.search.advance(lambda request: self.host)
        self.assertEqual(len(self.calls), 2)
        self.assertNotEqual(self.calls[0], self.calls[1])

    def test_owner_prompt_preserves_explicit_pause_wait_and_completion(self):
        brief = self.root/'objective.txt'
        brief.write_text('A continuing assignment with explicitly controlled investment.')
        selected = research_scope.prepare(self.root/'owner-input', brief=brief)
        for disposition in ('paused', 'waiting', 'complete'):
            with self.subTest(disposition=disposition):
                options = {'review_at': 10**12} if disposition == 'waiting' else {}
                state = self.choose(disposition=disposition, **options)
                prompt, prompt_position = self.owner_prompt(selected)
                self.assertIn(research_scope.OPERATING_GUIDANCE, prompt)
                self.assertEqual(prompt_position['status'], state['status'])
                self.assertEqual(prompt_position['disposition'], disposition)
                self.assertEqual(self.search.status(), state)
                self.assertEqual(self.calls, [])

    def test_selection_survives_crash_before_dispatch_and_return_publication_loss(self):
        request = self.request('original')
        self.choose(request)
        with patch.object(research_search, 'record_return', side_effect=OSError('lost receiving publication')):
            failed = self.search.run(request, self.host)
        self.assertIn('owner_receiving_error', failed)
        self.assertTrue(failed['entries'][request]['ready'])
        self.assertEqual(len(self.calls), 1)
        cold = research_search.Search(research_investment.Program(self.program.root))
        result = cold.advance(lambda original: self.host)
        self.assertEqual(result['status'], 'search_decision_required')
        self.assertEqual(len(self.calls), 1)
        self.assertEqual(len(result['returns']), 1)
        self.assertEqual(cold.run(request, self.host), result)

    def test_unrelated_return_does_not_invalidate_independent_owner_selection(self):
        first, second = self.request('first'), self.request('second')
        self.choose(first)
        previous = self.search.status()['revision']
        current = self.search.run(first, self.host)
        selected = self.search.decide(revision=previous, reason='Independent accepted work.', requests=[second])
        self.assertEqual(selected['returns'], current['returns'])
        with self.assertRaises(research_search.StaleDecision):
            self.search.decide(revision=previous, reason='An obsolete owner decision.', requests=[second])
        result = self.search.run(second, self.host)
        self.assertEqual(len(result['returns']), 2)
        self.assertEqual(len(self.calls), 2)

    def test_changed_selected_return_is_not_consumed_by_a_stale_token(self):
        request = self.request('original-result')
        self.choose(request)
        current = self.search.run(request, self.host)
        token = current['returns'][0]['return']
        outcome = {**current['entries'][request]['outcome'], 'receiving_note': 'A consequential late return.'}
        self.search.record(request, outcome, expected_receipt=self.program.return_receipt(request))
        with self.assertRaises(research_search.StaleDecision):
            self.search.decide(revision=current['revision'], reason='Receive the obsolete return.', received=[token])
        self.assertEqual(self.search.status()['returns'][0]['outcome'], outcome)

    def test_concurrent_owner_choices_have_one_winner_and_original_runs_once(self):
        request = self.request('one')
        revision = self.search.status()['revision']
        def select():
            try:
                self.search.decide(revision=revision, reason='Concurrent owner receiving.', requests=[request])
                return True
            except research_search.StaleDecision:
                return False
        with ThreadPoolExecutor(max_workers=2) as pool:
            self.assertEqual(sorted(pool.map(lambda _: select(), range(2))), [False, True])
        started, finish = threading.Event(), threading.Event()
        original = self.host.launch
        def slow(*args, **kwargs):
            started.set()
            self.assertTrue(finish.wait(5))
            return original(*args, **kwargs)
        self.host.launch = slow
        with ThreadPoolExecutor(max_workers=1) as pool:
            future = pool.submit(self.search.run, request, self.host)
            self.assertTrue(started.wait(5))
            second = self.search.run(request, self.host)
            self.assertEqual(second['receiving_active'], request)
            finish.set()
            self.assertEqual(future.result()['status'], 'search_decision_required')
        self.assertEqual(len(self.calls), 1)

    def test_wait_expiry_is_a_decision_not_permission_and_pause_keeps_receipts(self):
        request = self.request('queued')
        self.choose(request)
        with patch.object(research_search.time, 'time', return_value=10):
            result = self.choose(disposition='waiting', review_at=20)
            self.assertEqual(result['status'], 'search_waiting')
        with patch.object(research_search.time, 'time', return_value=21):
            self.assertEqual(self.search.run(request, self.host)['status'], 'search_decision_required')
        self.assertEqual(self.calls, [])
        self.choose()
        returned = self.search.run(request, self.host)
        paused = self.choose(disposition='paused')
        self.assertEqual(paused['returns'], returned['returns'])
        self.assertEqual(self.search.run(request, self.host), paused)

    def test_pending_original_does_not_block_independent_accepted_work(self):
        first, second = self.request('waiting-original'), self.request('independent')
        self.choose(first, second)
        with patch.object(self.program, '_dispatch', return_value={'status': 'research_pending', 'episode': 'original-episode', 'review_at': 100}):
            result = self.search.run(first, self.host, follow=False)
        self.assertEqual(result['returns'], [])
        self.assertEqual(result['entries'][first]['outcome']['episode'], 'original-episode')
        self.assertEqual(self.search.run(second, self.host)['status'], 'search_decision_required')
        self.assertEqual(len(self.calls), 1)
        self.search.run(first, self.host)
        self.assertEqual(len(self.calls), 2)

    def test_pause_before_or_after_dispatch_intent_has_distinct_durable_effects(self):
        first, second = self.request('started'), self.request('queued')
        self.choose(first, second)
        def pause_after_intent(*args, **kwargs):
            self.choose(disposition='paused')
            raise OSError('Lost connection after original dispatch intent.')
        with patch.object(self.program, 'dispatch', side_effect=pause_after_intent):
            with self.assertRaises(OSError):
                self.search.run(first, self.host)
        self.assertIsNotNone(self.search.status()['entries'][first]['dispatch_intent_at'])
        self.search.run(second, self.host)
        self.assertEqual(len(self.calls), 0)
        recovered = research_search.Search(research_investment.Program(self.program.root))
        self.assertEqual(recovered.run(first, self.host)['status'], 'search_paused')
        self.assertEqual(len(self.calls), 1)
        self.assertEqual(self.program.inspect(second).get('original_root'), None)

    def test_unaccepted_ended_and_completed_originals_never_gain_authority(self):
        request = self.request('unaccepted', accepted=False)
        with self.assertRaises(ValueError):
            self.choose(request)
        with self.assertRaises(ValueError):
            self.search.run(request, self.host)
        self.assertEqual(self.calls, [])
        first = self.request('first')
        self.choose(first)
        result = self.search.run(first, self.host)
        with self.assertRaises(ValueError):
            self.choose(first, received=[result['returns'][0]['return']])
        self.assertEqual(self.search.status(), result)
        self.program.dispose(self.program.inspect(first)['work'], 'ended', reason='End this inquiry only.')
        with self.assertRaises(ValueError):
            self.choose(first)
        self.assertEqual(len(self.calls), 1)

    def test_cli_selection_and_actual_entry_return_pending_search(self):
        request = self.request('cli')
        def command(*args):
            output = io.StringIO()
            with patch.object(sys, 'argv', ['research-search', '--root', str(self.program.root), *args]), \
                    patch.object(research_search.research_host, 'Host', return_value=self.host), \
                    redirect_stdout(output):
                research_search.main()
            return json.loads(output.getvalue())
        state = command('status')
        selected = command('decide', '--revision', str(state['revision']), '--request', request,
                           '--reason', 'Execute the accepted physical question.')
        self.assertEqual(selected['ready'], [request])
        result = command('run', '--once')
        self.assertEqual(result['status'], 'search_decision_required')
        self.assertEqual(len(self.calls), 1)
        self.assertEqual(command('run', '--once'), result)

    def test_withdrawal_between_selection_and_dispatch_still_refuses_new_entry(self):
        request = self.request('withdrawn')
        self.choose(request)
        self.program.dispose(self.program.inspect(request)['work'], 'ended', reason='Withdraw this inquiry.')
        result = self.search.advance(lambda _: self.host)
        self.assertEqual(len(self.calls), 0)
        self.assertEqual(result['status'], 'search_decision_required')
        self.assertEqual(result['entries'][request]['outcome']['status'], 'ended')

    def test_equivalent_request_locator_reenters_only_its_original(self):
        original, alias = self.request('original'), self.request('alias', accepted=False)
        self.program.associate(alias, original, reason='Selected fixture locators identify the same inquiry.')
        selected = self.choose(alias)
        self.assertEqual(selected['ready'], [original])
        self.search.run(alias, self.host)
        self.search.run(original, self.host)
        self.assertEqual(len(self.calls), 1)

    def test_public_proposer_stop_returns_to_search_owner(self):
        category = self.root/'category'
        category.mkdir()
        # Transport-only public-reader fixture; no category proof is fabricated.
        target = {'fixture': 'No mathematical claim', 'retained_members': {},
                  'retained_result_reference': {'sha256': '1'*64, 'byte_count': 1},
                  'retained_result': {'body': {'artifacts': {
                      'complete_presentation': {'sha256': '2'*64, 'byte_count': 1}}}}}
        task = self.root/'proposal-task'
        brief = self.root/'brief.txt'
        brief.write_text('Receive a scoped construction stop; the broader search remains open.')
        with patch.object(lattice_task, 'read_category_input', return_value=(target, {})):
            lattice_task.prepare_lattice_task(task, category_root=category, brief=brief)
        request = self.program.request('lattice-proposal', task, purpose='Review one construction.')['request']
        self.program.accept([request], scope={key: 'One selected construction only.' for key in research_investment.SCOPE},
                            reason='Accept a bounded construction inquiry.')
        self.choose(request)
        def stop(program, task, run, **options):
            self.calls.append(run)
            worker = Worker(run, program, task,
                investment={'binding': host.investment, 'root': str(host.investment_root)})
            worker.dispatch('lattice-proposal.decide', {'action': 'stop', 'stop_kind': 'complete_episode',
                'reason': 'This inquiry has returned its scoped result.', 'sources': ['inputs/brief.md']})
            worker.checkpoint()
            return 0
        host = research_host.Host(launch=stop)
        result = self.search.run(request, host)
        self.assertEqual(result['status'], 'search_decision_required')
        self.assertEqual(len(result['returns']), 1)
        self.assertTrue(result['entries'][request]['outcome']['delivery_available'])
        new = self.request('successor-after-public-stop')
        result = self.search.advance(lambda _: self.host, decision={
            'revision': result['revision'], 'received': [result['returns'][0]['return']],
            'requests': [new], 'reason': 'Enter the accepted independent mechanism after receiving the stop.'})
        self.assertEqual(len(self.calls), 2)
        self.assertEqual(result['status'], 'search_decision_required')

    def test_only_explicit_received_completion_ends_search(self):
        first = self.request('first')
        self.choose(first)
        with self.assertRaises(ValueError):
            self.choose(disposition='complete')
        result = self.search.run(first, self.host)
        with self.assertRaises(ValueError):
            self.choose(disposition='complete')
        final = self.choose(disposition='complete', received=[result['returns'][0]['return']])
        self.assertEqual(final['status'], 'search_complete')
        with self.assertRaises(ValueError):
            self.choose()
        with self.assertRaises(ValueError):
            research_search.Search.create(self.program)
        self.assertEqual(len(self.calls), 1)

    def test_expiry_retains_original_episode_and_requires_new_owner_selection(self):
        first = self.request('expiry')
        self.choose(first)
        expired = {'status': 'research_allocation_expired', 'episode': 'original-episode',
                   'pending': {'status': 'research_pending', 'episode': 'original-episode'}}
        with patch.object(self.program, '_dispatch', return_value=expired):
            state = self.search.run(first, self.host)
        self.assertEqual({k: state['entries'][first]['outcome'][k] for k in expired}, expired)
        self.assertEqual(self.search.run(first, self.host), state)
        with self.assertRaises(ValueError):
            self.choose(disposition='complete', received=[state['returns'][0]['return']])
        self.assertEqual(self.search.status(), state)
        self.choose(first, received=[state['returns'][0]['return']])
        returned = self.search.run(first, self.host)
        self.assertEqual(returned['status'], 'search_decision_required')
        self.assertEqual(len(self.calls), 1)

    def test_committed_delivery_survives_interruption_and_cold_search_receiving(self):
        for code in (130, 143, -15):
            with self.subTest(code=code):
                request = self.request('interrupted-'+str(code))
                self.choose(request)
                def interrupted(*args, **kwargs):
                    self.launch(*args, **kwargs)
                    return code
                self.host.launch = interrupted
                state = self.search.run(request, self.host, follow=False)
                outcome = state['entries'][request]['outcome']
                self.assertEqual(outcome['status'], 'host_interrupted')
                self.assertTrue(outcome['delivery_available'])
                token = state['entries'][request]['review']
                with self.assertRaises(ValueError):
                    self.choose(received=[token], disposition='complete')
                calls = len(self.calls)
                original = self.program.inspect(request)['original_root']
                self.search = research_search.Search(research_investment.Program(self.program.root))
                received = self.search.advance(lambda _: self.host, decision={
                    'revision': state['revision'], 'reason': 'Receive the retained original product.',
                    'requests': [request], 'received': [token]})
                self.assertEqual(received['entries'][request]['outcome']['status'], 'delivered')
                self.assertEqual(len(self.calls), calls)
                self.assertEqual(self.program.inspect(request)['original_root'], original)

    def test_withdrawal_preserves_original_receiving_without_new_calculation_authority(self):
        for code in (130, 1):
            for disposition in ('paused', 'ended', 'answered'):
                with self.subTest(code=code, disposition=disposition):
                    request = self.request('withdrawn-'+str(code)+'-'+disposition)
                    self.choose(request)
                    def unfinished(program, task, run, **options):
                        self.calls.append(run)
                        Worker(run, program, check_task=task, investment={
                            'binding': self.host.investment, 'root': str(self.host.investment_root)}).checkpoint()
                        return code
                    self.host.launch = unfinished
                    state = self.search.run(request, self.host, follow=False)
                    original = self.calls[-1]
                    calls = len(self.calls)
                    work = self.program.inspect(request)['work']
                    self.program.dispose(work, disposition, reason='Receive original work; no new investment.')
                    def receive(program, task, run, **options):
                        self.assertEqual(options['resume'], original)
                        self.calls.append(run)
                        worker = Worker(run, program, check_task=task, check_context=options['resume'],
                            investment={'binding': self.host.investment, 'root': str(self.host.investment_root)})
                        with self.assertRaises(WorkerRefused) as caught:
                            worker.dispatch('proposal-check.calculate', {'script': 'not-admitted'})
                        self.assertEqual(caught.exception.cls, 'investment_required')
                        return self.deliver(worker)
                    self.host.launch = receive
                    self.search = research_search.Search(research_investment.Program(self.program.root))
                    self.choose(request, received=[state['entries'][request]['review']])
                    received = self.search.run(request, self.host, follow=False)
                    self.assertEqual(received['entries'][request]['outcome']['status'], 'delivered')
                    self.assertEqual(len(self.calls), calls+1)
                    self.assertEqual(self.program.inspect(request)['status'], disposition)

    def test_paused_unstarted_inquiry_requires_receiving_explicit_closure(self):
        request = self.request('paused-before-entry')
        self.choose(request)
        work = self.program.inspect(request)['work']
        self.program.dispose(work, 'paused', reason='Await a changed premise.')
        paused = self.search.run(request, self.host)
        token = paused['entries'][request]['review']
        with self.assertRaises(ValueError):
            self.choose(received=[token], disposition='complete')
        self.assertEqual(self.search.status(), paused)
        self.program.dispose(work, 'ended', reason='Explicitly abandon this unstarted inquiry.')
        # Disposition changes are received through Program, not inferred from an old return.
        with self.assertRaises(ValueError):
            self.choose(received=[token], disposition='complete')
        self.choose(request, received=[token])
        ended = self.search.run(request, self.host)
        self.assertEqual(ended['entries'][request]['outcome']['status'], 'ended')
        final = self.choose(received=[ended['entries'][request]['review']], disposition='complete')
        self.assertEqual(final['status'], 'search_complete')
        self.assertEqual(self.calls, [])
        self.assertNotIn('original_root', self.program.inspect(request))

    def test_paused_unstarted_inquiry_can_only_enter_after_explicit_program_renewal(self):
        request = self.request('renewable')
        self.choose(request)
        work = self.program.inspect(request)['work']
        self.program.dispose(work, 'paused', reason='Await a useful premise.')
        paused = self.search.run(request, self.host)
        self.choose(request, received=[paused['entries'][request]['review']])
        paused = self.search.run(request, self.host)
        self.assertEqual(self.calls, [])
        basis = self.root/'renewal.txt'
        basis.write_text('Owner-selected basis for renewing the same question.')
        self.program.renew(work, reason='Accept the changed premise.', evidence=[basis])
        self.choose(request, received=[paused['entries'][request]['review']])
        received = self.search.run(request, self.host)
        self.assertEqual(received['entries'][request]['outcome']['status'], 'delivered')
        self.assertEqual(len(self.calls), 1)

    def test_unselected_withdrawn_original_cannot_acquire_search_selection(self):
        request = self.request('never-selected')
        self.program.dispose(self.program.inspect(request)['work'], 'ended', reason='Do not enter this inquiry.')
        with self.assertRaises(ValueError):
            self.choose(request)
        self.assertEqual(self.search.status()['entries'], {})
        self.assertEqual(self.calls, [])

    def test_intermediate_numerical_delivery_is_not_a_completed_episode(self):
        request = self.request('episode-receiving')
        self.choose(request)
        interrupted = {'status': 'host_interrupted', 'delivery_available': True,
                       'stage': 'numerical', 'episode': 'original-episode'}
        with patch.object(self.program, '_dispatch', return_value=interrupted):
            state = self.search.run(request, self.host)
        token = state['entries'][request]['review']
        with self.assertRaises(ValueError):
            self.choose(received=[token], disposition='complete')
        self.choose(request, received=[token])
        complete = {**interrupted, 'status': 'feedback_ready', 'stage': 'lattice_feedback'}
        with patch.object(self.program, '_dispatch', return_value=complete):
            state = self.search.run(request, self.host)
        final = self.choose(received=[state['entries'][request]['review']], disposition='complete')
        self.assertEqual(final['status'], 'search_complete')


class UnstartedClosureTest(unittest.TestCase):
    def case(self):
        case = SearchTest()
        case.setUp()
        self.addCleanup(case.doCleanups)
        return case

    def episode(self, case):
        from autotqft.realization.research_host_test import ResearchHostTest
        from autotqft.realization.research_investment_test import SCOPE
        fixture = ResearchHostTest()
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        root = fixture.prepare()
        request = case.program.request('numerical-episode', root,
                                       purpose='Original closure control.')['request']
        case.program.accept([request], scope=SCOPE, reason='Explicit bounded inquiry.')
        return fixture, root, request

    def close(self, case, request, host, disposition):
        before = case.program.inspect(request)
        case.program.dispose(before['work'], disposition, reason='Explicitly close this original.')
        case.program = research_investment.Program(case.program.root)
        case.search = research_search.Search(case.program)
        token = case.search.status()['entries'][request]['review']
        if token is not None:
            case.choose(request, received=[token])
        returned = case.search.run(request, host, follow=False)
        self.assertEqual(case.program.inspect(request)['original_root'], before['original_root'])
        return returned

    def assert_closed(self, case, request, returned, disposition):
        self.assertEqual(returned['entries'][request]['outcome']['status'], disposition)
        closed = case.choose(received=[returned['entries'][request]['review']], disposition='complete')
        self.assertEqual(closed['status'], 'search_complete')
        self.assertEqual(case.calls, [])

    def test_reserved_worker_and_episode_close_after_expiry(self):
        for kind in ('worker', 'episode'):
            for disposition in ('ended', 'answered'):
                with self.subTest(kind=kind, disposition=disposition):
                    case = self.case()
                    fixture = None
                    if kind == 'worker':
                        request, host = case.request('expired'), case.host
                    else:
                        fixture, _, request = self.episode(case)
                        host = fixture.host
                    case.choose(request)
                    host.time_allocation = dict(started_at=0, deadline=20, previous_deadlines=[])
                    first = case.search.run(request, host, follow=False)
                    self.assertEqual(first['entries'][request]['outcome']['status'], 'research_allocation_expired')
                    original = Path(case.program.inspect(request)['original_root'])
                    saved = (original/'continuation.json').read_bytes()
                    returned = self.close(case, request, host, disposition)
                    self.assert_closed(case, request, returned, disposition)
                    self.assertEqual((original/'continuation.json').read_bytes(), saved)
                    if fixture is not None:
                        self.assertEqual(fixture.calls, [])

    def test_startup_only_attempts_can_close_without_another_launch(self):
        for directory in (False, True):
            for disposition in ('ended', 'answered'):
                with self.subTest(directory=directory, disposition=disposition):
                    case = self.case()
                    request = case.request('startup-only')
                    launches = []
                    def failed_start(program, task, run, **options):
                        launches.append(run)
                        if directory:
                            research_host.store(run/'launch.json', {'program': program})
                            research_host.store(run/'turn.json', {'kind': 'interrupted'})
                        return 1
                    case.host.launch = failed_start
                    case.choose(request)
                    first = case.search.run(request, case.host, follow=False)
                    self.assertEqual(first['entries'][request]['outcome']['status'],
                                     'host_interrupted' if directory else 'stage_incomplete')
                    returned = self.close(case, request, case.host, disposition)
                    self.assert_closed(case, request, returned, disposition)
                    self.assertEqual(len(launches), 1)

    def test_withdrawal_between_reservation_and_host_entry_closes_on_receiving(self):
        case = self.case()
        request = case.request('withdraw-at-entry')
        case.choose(request)
        bind = case.host.bind_investment
        def withdrawn(root):
            bind(root)
            case.program.dispose(case.program.inspect(request)['work'], 'ended',
                                 reason='Withdraw before any role starts.')
        with patch.object(case.host, 'bind_investment', side_effect=withdrawn):
            first = case.search.run(request, case.host, follow=False)
        self.assertEqual(first['entries'][request]['outcome']['status'], 'investment_required')
        returned = self.close(case, request, case.host, 'ended')
        self.assert_closed(case, request, returned, 'ended')

    def test_original_lock_prevents_early_closure(self):
        from autotqft.realization import research_invocation
        case = self.case()
        request = case.request('held-original')
        case.choose(request)
        case.host.time_allocation = dict(started_at=0, deadline=20, previous_deadlines=[])
        case.search.run(request, case.host, follow=False)
        original = Path(case.program.inspect(request)['original_root'])
        with research_invocation.exclusive(original) as lock:
            self.assertIsNotNone(lock)
            held = self.close(case, request, case.host, 'ended')
        self.assertEqual(held['entries'][request]['outcome']['status'], 'host_active')
        returned = case.search.run(request, case.host, follow=False)
        self.assert_closed(case, request, returned, 'ended')

    def test_reserved_paused_original_does_not_close(self):
        case = self.case()
        request = case.request('reserved-pause')
        case.choose(request)
        case.host.time_allocation = dict(started_at=0, deadline=20, previous_deadlines=[])
        case.search.run(request, case.host, follow=False)
        returned = self.close(case, request, case.host, 'paused')
        self.assertEqual(returned['entries'][request]['outcome']['status'], 'investment_required')
        with self.assertRaises(ValueError):
            case.choose(received=[returned['entries'][request]['review']], disposition='complete')
        self.assertEqual(case.calls, [])

    def test_prior_numerical_delivery_prevents_unstarted_episode_closure(self):
        for lost_receipt in (False, True):
            with self.subTest(lost_receipt=lost_receipt):
                case = self.case()
                fixture, root, request = self.episode(case)
                fixture.fail_role = 'comparison'
                case.choose(request)
                store = research_host.store
                def publication(path, value):
                    if lost_receipt and Path(path) == root/'numerical-report.json':
                        raise OSError('Lost aggregate receipt publication after NUM delivery.')
                    return store(path, value)
                with patch.object(fixture.host, 'file_access', return_value=None), \
                     patch.object(research_host, 'store', side_effect=publication):
                    if lost_receipt:
                        with self.assertRaises(OSError):
                            case.search.run(request, fixture.host, follow=False)
                    else:
                        case.search.run(request, fixture.host, follow=False)
                self.assertTrue((root/'hosts/numerical-0001/delivered.json').exists())
                calls = list(fixture.calls)
                returned = self.close(case, request, fixture.host, 'ended')
                self.assertEqual(returned['entries'][request]['outcome']['status'], 'investment_required')
                self.assertTrue((root/'numerical-report.json').exists())
                self.assertEqual(fixture.calls, calls)
                with self.assertRaises(ValueError):
                    case.choose(received=[returned['entries'][request]['review']], disposition='complete')

    def test_committed_worker_product_survives_authority_outage_during_closed_receiving(self):
        case = self.case()
        request = case.request('committed-before-outage')
        case.choose(request)
        def interrupted(*args, **kwargs):
            case.launch(*args, **kwargs)
            return 130
        case.host.launch = interrupted
        first = case.search.run(request, case.host, follow=False)
        case.program.dispose(case.program.inspect(request)['work'], 'ended', reason='Receive existing product only.')
        case.choose(request, received=[first['entries'][request]['review']])
        bind = case.host.bind_investment
        database = case.program.database
        def unavailable(root):
            bind(root)
            database.rename(database.with_suffix('.offline'))
        with patch.object(case.host, 'bind_investment', side_effect=unavailable):
            try:
                returned = case.program.dispatch(request, case.host, follow=False)
            finally:
                database.with_suffix('.offline').rename(database)
        self.assertEqual(returned['status'], 'delivered')
        self.assertEqual(len(case.calls), 1)


if __name__ == '__main__':
    unittest.main()
