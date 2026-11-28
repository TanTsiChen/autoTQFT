"""Actual Program/Host returns, owner acknowledgement and notification failures."""
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import threading
import unittest
from unittest.mock import patch

from autotqft.execution import investment
from autotqft.dshworker import Worker
from autotqft.lattice import materials
from autotqft.realization import research_investment, research_receiving, research_search
from autotqft.realization import research_investment_test as fixtures
from autotqft.realization import research_host_test as episodes


class ReceivingTest(unittest.TestCase):
    def setUp(self):
        self.fixture = fixtures.InvestmentTest()
        self.fixture.setUp()
        self.addCleanup(self.fixture.doCleanups)
        self.program, self.host = self.fixture.program, self.fixture.host
        self.request = self.fixture.request()
        self.work = self.fixture.accept(self.request)
        self.messages = self.fixture.root/'messages.jsonl'
        command = [sys.executable, '-c',
            'import json,sys; from pathlib import Path; '
            f'with_path = Path({str(self.messages)!r}); '
            'stream = with_path.open("a"); stream.write(json.dumps(sys.argv[-1])+"\\n"); stream.close()']
        self.program.configure_receiving(command=command)

    def notices(self):
        return [json.loads(s) for s in self.messages.read_text().splitlines()] if self.messages.exists() else []

    def retained_state(self):
        path = self.program.root/'return-receiving'/self.request/'return.json'
        with investment.transaction(self.program.database) as db:
            return (path.read_bytes() if path.exists() else None, list(db.iterdump()))

    def return_rows(self):
        with investment.transaction(self.program.database) as db:
            return [dict(row) for row in db.execute('SELECT * FROM investment_return ORDER BY ordinal')]

    def failed_launch(self, program, task, run, **options):
        self.fixture.calls.append(run)
        Worker(run, program, check_task=task, check_context=options.get('resume'),
            investment={'binding': self.host.investment, 'root': str(self.host.investment_root)}).checkpoint()
        return 1

    def receiving_cli(self, *arguments, error=None):
        # The scientific caller may use a different frozen source. Exercise the
        # maintained receiver in its own process, outside the source directory.
        result = subprocess.run([sys.executable, '-B', '-m',
            'autotqft.realization.research_investment', '--root', str(self.program.root), *arguments],
            cwd=self.fixture.root, env={**os.environ,
                'PYTHONPATH': str(Path(research_investment.__file__).parents[2])},
            capture_output=True, text=True, timeout=30)
        if error is not None:
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(error, result.stderr)
            return
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def receiving_json(self, name, value):
        path = self.fixture.root/name
        path.write_text(json.dumps(value))
        return str(path)

    def test_cli_adopts_an_external_original_without_repeating_scientific_work(self):
        checked = self.receiving_cli('return-receipt', self.request)
        self.assertEqual(checked, {'original_request': self.request, 'receipt': None})
        # The pre-receiving Program entered this same original Host path but
        # returned without publishing an owner receipt.
        outcome = self.program._dispatch(self.request, self.host)
        self.assertEqual(outcome['status'], 'delivered')
        self.assertEqual(self.program.pending_returns(), [])
        original = Path(self.program.inspect(self.request)['original_root'])
        files = {str(p.relative_to(original)): p.read_bytes() for p in original.rglob('*') if p.is_file()}
        saved = self.receiving_json('outcome.json', outcome)
        captured = self.receiving_json('observation.json', checked)
        received = self.receiving_cli('returned', self.request, '--outcome', saved, '--observation', captured)
        self.assertEqual(received['original_request'], self.request)
        self.assertIsNotNone(received['receipt'])
        self.assertEqual(self.notices(), [])  # Publication alone cannot execute a receiver.
        self.assertEqual(len(self.program.pending_returns()), 1)
        # A lost acknowledgement of publication can re-adopt the same saved
        # outcome without claiming a new observation.
        self.assertEqual(self.receiving_cli('returned', self.request, '--outcome', saved,
                                          '--notify-owner'), received)
        self.assertEqual(len(self.notices()), 1)
        token = self.program.pending_returns()[0]['token']
        self.receiving_cli('received', self.request, '--token', token)
        self.assertEqual(self.receiving_cli('returned', self.request, '--outcome', saved,
                                          '--notify-owner'), received)
        self.assertEqual(self.program.pending_returns(), [])
        self.assertEqual(len(self.notices()), 1)
        self.assertEqual(len(self.fixture.calls), 1)
        self.assertEqual({str(p.relative_to(original)): p.read_bytes()
                          for p in original.rglob('*') if p.is_file()}, files)

    def test_cli_refuses_an_external_observation_superseded_before_publication(self):
        captured = self.receiving_json('observation.json', self.receiving_cli('return-receipt', self.request))
        saved = self.receiving_json('old-outcome.json', {'status': 'stage_incomplete'})
        self.program.dispatch(self.request, self.host)
        before = self.retained_state()
        self.receiving_cli('returned', self.request, '--outcome', saved, '--observation', captured,
                           error='changed after expected_receipt')
        self.receiving_cli('returned', self.request, '--outcome', saved,
                           error='current original observation')
        self.assertEqual(self.retained_state(), before)

    def test_cli_capture_binds_the_original_and_accepts_its_alias(self):
        other = self.fixture.request('An independent inquiry.'); self.fixture.accept(other)
        wrong = self.receiving_json('wrong-observation.json', self.receiving_cli('return-receipt', other))
        captured = self.receiving_json('observation.json', self.receiving_cli('return-receipt', self.request))
        saved = self.receiving_json('outcome.json', {'status': 'stage_incomplete'})
        before = self.retained_state()
        self.receiving_cli('returned', self.request, '--outcome', saved, '--observation', wrong,
                           error='another original inquiry')
        self.assertEqual(self.retained_state(), before)
        alias = self.fixture.request('Another name for the selected original.')
        self.program.associate(alias, self.request, reason='Explicit same-inquiry association.')
        result = self.receiving_cli('returned', alias, '--outcome', saved, '--observation', captured)
        self.assertEqual(result['original_request'], self.request)
        self.assertEqual(self.program.return_receipt(alias), result['receipt'])
        self.assertEqual(len(self.fixture.calls), 0)

    def test_cli_receives_delivered_work_after_investment_withdrawal(self):
        captured = self.receiving_json('observation.json', self.receiving_cli('return-receipt', self.request))
        outcome = self.program._dispatch(self.request, self.host)
        saved = self.receiving_json('outcome.json', outcome)
        self.program.dispose(self.work, 'ended', reason='No further investment selected.')
        self.receiving_cli('returned', self.request, '--outcome', saved, '--observation', captured)
        self.assertEqual(self.program.inspect(self.request)['status'], 'ended')
        self.assertEqual(self.program.pending_returns()[0]['outcome']['status'], 'delivered')
        self.assertEqual(len(self.fixture.calls), 1)

    def test_cli_does_not_publish_an_unassociated_or_contended_observation(self):
        pending = self.fixture.request('A question not yet selected.')
        busy = self.receiving_json('busy.json', {'status': 'host_active', 'owner_receiving_receipt': None})
        for arguments in [('return-receipt', pending), ('returned', pending, '--outcome', busy)]:
            self.receiving_cli(*arguments, error='associated original inquiry')
        result = self.receiving_cli('returned', self.request, '--outcome', busy, '--notify-owner')
        self.assertEqual(result, {'original_request': self.request, 'receipt': None})
        self.assertEqual(self.program.pending_returns(), [])
        self.assertEqual(self.notices(), [])
        self.assertEqual(len(self.fixture.calls), 0)

    def test_first_search_selection_receives_existing_failed_and_delivered_returns(self):
        for failed in (False, True):
            for search_before in (False, True):
                with self.subTest(failed=failed, search_before=search_before):
                    f = ReceivingTest(); f.setUp(); self.addCleanup(f.doCleanups)
                    if failed:
                        f.host.launch = f.failed_launch
                    search = research_search.Search.create(f.program) if search_before else None
                    saved = f.program.dispatch(f.request, f.host)
                    receipt = f.retained_state()[0]
                    rows = f.return_rows()
                    if search is None:
                        search = research_search.Search.create(f.program)
                    search.decide(revision=0, requests=[f.request], reason='First receive the existing original.')
                    with patch.object(f.host, 'receive', side_effect=AssertionError('Adoption must not enter Host')):
                        search.record(f.request, saved)
                        state = search.advance(lambda request: f.host)
                    self.assertEqual(state['status'], 'search_decision_required')
                    review, = state['returns']
                    self.assertEqual(review['outcome']['status'], saved['status'])
                    self.assertEqual(review['return'], rows[0]['token'])
                    self.assertEqual(f.return_rows(), rows)
                    self.assertEqual(f.retained_state()[0], receipt)
                    self.assertEqual(len(f.fixture.calls), 1)
                    f.program.notify_returns()
                    self.assertEqual(len(f.notices()), 1)
                    if failed:
                        search.decide(revision=state['revision'], requests=[f.request],
                            received=[review['return']], reason='Explicitly retry the received failure.')
                        f.program.receive_return(f.request, review['return'])
                        before = f.retained_state()
                        search.record(f.request, saved)
                        self.assertEqual(f.retained_state(), before)
                        retried = search.advance(lambda request: f.host)
                        self.assertEqual(len(f.fixture.calls), 2)
                        self.assertNotEqual(retried['returns'][0]['return'], review['return'])
                        f.program.notify_returns()
                        self.assertEqual(len(f.notices()), 2)

    def test_first_search_adoption_preserves_notice_and_acknowledgement_state(self):
        for notice in ('pending', 'notified', 'received', 'uncertain'):
            with self.subTest(notice=notice):
                f = ReceivingTest(); f.setUp(); self.addCleanup(f.doCleanups)
                saved = f.program.dispatch(f.request, f.host)
                token = f.program.pending_returns()[0]['token']
                if notice in {'notified', 'received'}:
                    f.program.notify_returns()
                if notice == 'received':
                    f.program.receive_return(f.request, token)
                if notice == 'uncertain':
                    with patch.object(subprocess, 'run', side_effect=KeyboardInterrupt('Lost send acknowledgement')):
                        with self.assertRaises(KeyboardInterrupt):
                            f.program.notify_returns()
                rows, receipt = f.return_rows(), f.retained_state()[0]
                search = research_search.Search.create(f.program)
                search.decide(revision=0, requests=[f.request], reason='First receive original evidence in Search.')
                search.record(f.request, saved)
                state = search.status()
                self.assertEqual(state['status'], 'search_decision_required')
                self.assertEqual(state['returns'][0]['return'], token)
                self.assertEqual(f.return_rows(), rows)
                self.assertEqual(f.retained_state()[0], receipt)
                f.program.notify_returns()
                self.assertEqual(len(f.notices()), 0 if notice == 'uncertain' else 1)
                search.decide(revision=state['revision'], received=[token], reason='Evidence received.')
                f.program.receive_return(f.request, token)
                before = f.retained_state()
                search.record(f.request, saved)
                f.program.returned(f.request, saved, notify=True)
                self.assertEqual(f.retained_state(), before)
                self.assertEqual(len(f.fixture.calls), 1)

    def test_first_search_receiving_rollback_reenters_publication_without_host(self):
        self.host.launch = self.failed_launch
        saved = self.program.dispatch(self.request, self.host)
        rows, receipt = self.return_rows(), self.retained_state()[0]
        search = research_search.Search.create(self.program)
        search.decide(revision=0, requests=[self.request], reason='First receiving of the retained failure.')
        with investment.transaction(self.program.database) as db:
            db.execute(f'''CREATE TRIGGER fail_adoption BEFORE UPDATE ON continuing_search
                WHEN json_type(NEW.state, '$.entries."{self.request}".outcome') != 'null'
                BEGIN SELECT RAISE(ABORT, 'first receiving outage'); END''')
        with self.assertRaisesRegex(sqlite3.IntegrityError, 'first receiving outage'):
            search.record(self.request, saved)
        with patch.object(self.host, 'receive', side_effect=AssertionError('Publication failure must not enter Host')):
            unavailable = search.run(self.request, self.host)
        self.assertEqual(unavailable['owner_receiving_error']['error_type'], 'IntegrityError')
        self.assertIsNone(search.status()['entries'][self.request]['outcome'])
        self.assertEqual(self.return_rows(), rows)
        self.assertEqual(self.retained_state()[0], receipt)
        self.program.notify_returns()
        self.assertEqual(self.return_rows(), rows)
        with investment.transaction(self.program.database) as db:
            db.execute('DROP TRIGGER fail_adoption')
        with patch.object(self.host, 'receive', side_effect=AssertionError('Recover receiving before Host entry')):
            state = search.advance(lambda request: self.host)
        self.assertEqual(state['returns'][0]['return'], rows[0]['token'])
        self.assertEqual(state['returns'][0]['outcome']['status'], 'stage_incomplete')
        self.assertEqual(self.retained_state()[0], receipt)
        self.assertEqual(len(self.fixture.calls), 1)
        self.program.notify_returns()
        self.assertEqual(len(self.notices()), 1)

    def test_original_reentry_first_receives_a_late_search_selection(self):
        for entry in ('program', 'search'):
            with self.subTest(entry=entry):
                f = ReceivingTest(); f.setUp(); self.addCleanup(f.doCleanups)
                f.host.launch = f.failed_launch
                f.program.dispatch(f.request, f.host)
                rows = f.return_rows()
                search = research_search.Search.create(f.program)
                search.decide(revision=0, requests=[f.request], reason='Select the original for first receiving.')
                with patch.object(f.host, 'receive', side_effect=AssertionError('Original has an unreceived result')):
                    if entry == 'program':
                        f.program.dispatch(f.request, f.host)
                    else:
                        search.run(f.request, f.host)
                self.assertEqual(search.status()['returns'][0]['return'], rows[0]['token'])
                self.assertEqual(f.return_rows(), rows)
                self.assertEqual(len(f.fixture.calls), 1)

    def test_first_receiving_with_no_prior_notification_record(self):
        for configure in (False, True):
            with self.subTest(configure=configure):
                f = ReceivingTest(); f.setUp(); self.addCleanup(f.doCleanups)
                with investment.transaction(f.program.database) as db:
                    command = json.loads(db.execute('SELECT command FROM investment_receiver').fetchone()['command'])
                    db.execute('DROP TABLE investment_receiver')
                    db.execute('DROP TABLE investment_return')
                saved = f.program.dispatch(f.request, f.host)
                if configure:
                    f.program.configure_receiving(command=command)
                search = research_search.Search.create(f.program)
                search.decide(revision=0, requests=[f.request], reason='First receiving after optional setup.')
                search.record(f.request, saved)
                reviews = search.status()['returns']
                self.assertEqual(len(reviews), 1)
                review, = reviews
                self.assertEqual(review['outcome']['status'], 'delivered')
                f.program.notify_returns()
                self.assertEqual(len(f.notices()), int(configure))
                if configure:
                    self.assertEqual(f.program.pending_returns()[0]['token'], review['return'])
                else:
                    self.assertEqual(f.program.pending_returns(), [])
                self.assertEqual(len(f.fixture.calls), 1)

    def test_first_pending_adoption_is_quiet_and_preserves_later_progress(self):
        for review_at in (1, 2):
            with patch.object(self.program, '_dispatch', return_value={'status': 'research_pending', 'review_at': review_at}):
                saved = self.program.dispatch(self.request, self.host)
        rows = self.return_rows()
        search = research_search.Search.create(self.program)
        search.decide(revision=0, requests=[self.request], reason='Receive original pending progress.')
        search.record(self.request, saved)
        state = search.status()
        self.assertIsNotNone(state['entries'][self.request]['outcome'])
        self.assertEqual(state['entries'][self.request]['outcome']['review_at'], 2)
        self.assertTrue(state['entries'][self.request]['ready'])
        self.assertEqual(state['returns'], [])
        self.assertEqual(self.return_rows(), rows)
        self.program.notify_returns()
        self.assertEqual(self.notices(), [])
        with patch.object(self.program, '_dispatch', return_value={'status': 'stage_incomplete'}):
            state = search.run(self.request, self.host)
        self.assertEqual(state['status'], 'search_decision_required')
        self.program.notify_returns()
        self.assertEqual(len(self.notices()), 1)

    def test_concurrent_first_adoption_keeps_one_receipt_review_and_notice(self):
        saved = self.program.dispatch(self.request, self.host)
        receipt, rows = self.retained_state()[0], self.return_rows()
        search = research_search.Search.create(self.program)
        search.decide(revision=0, requests=[self.request], reason='First receive the saved original.')
        with ThreadPoolExecutor(max_workers=4) as pool:
            list(pool.map(lambda _: self.program.returned(self.request, saved), range(8)))
        reviews = search.status()['returns']
        self.assertEqual(len(reviews), 1)
        self.assertEqual(reviews[0]['return'], rows[0]['token'])
        self.assertEqual(self.return_rows(), rows)
        self.assertEqual(self.retained_state()[0], receipt)
        self.program.notify_returns()
        self.assertEqual(len(self.notices()), 1)
        self.assertEqual(len(self.fixture.calls), 1)

    def test_delayed_contended_dispatch_cannot_hide_a_later_delivery(self):
        for with_search in (False, True):
            for boundary in ('launch', '_publish_return'):
                with self.subTest(search=with_search, boundary=boundary):
                    f = ReceivingTest(); f.setUp(); self.addCleanup(f.doCleanups)
                    search = research_search.Search.create(f.program) if with_search else None
                    if search:
                        search.decide(revision=0, reason='Select the original.', requests=[f.request])
                    entered, release = threading.Event(), threading.Event()
                    owner = f.host if boundary == 'launch' else f.program
                    original = getattr(owner, boundary)
                    def held(*args, **kwargs):
                        entered.set()
                        if not release.wait(10):
                            raise TimeoutError('Bounded original was not released.')
                        return original(*args, **kwargs)
                    with patch.object(owner, boundary, side_effect=held), ThreadPoolExecutor(max_workers=1) as pool:
                        first = pool.submit(f.program.dispatch, f.request, f.host)
                        try:
                            self.assertTrue(entered.wait(10))
                            saved = f.program.dispatch(f.request, f.host)
                            self.assertEqual(saved['status'], 'host_active')
                        finally:
                            release.set()
                        self.assertEqual(first.result(timeout=10)['status'], 'delivered')
                    before = f.retained_state()
                    f.program.returned(f.request, saved)
                    self.assertEqual(f.retained_state(), before)
                    f.program.notify_returns()
                    self.assertEqual(len(f.notices()), 1)
                    self.assertEqual(len(f.fixture.calls), 1)
                    if search:
                        self.assertEqual(search.status()['status'], 'search_decision_required')

    def test_prior_failure_cannot_replace_successful_explicit_retry(self):
        search = research_search.Search.create(self.program)
        search.decide(revision=0, reason='Select original.', requests=[self.request])
        launch = self.host.launch
        def fail(program, task, run, **options):
            self.fixture.calls.append(run)
            Worker(run, program, check_task=task, check_context=options.get('resume'),
                investment={'binding': self.host.investment, 'root': str(self.host.investment_root)}).checkpoint()
            return 1
        self.host.launch = fail
        saved = self.program.dispatch(self.request, self.host)
        self.assertEqual(saved['status'], 'stage_incomplete')
        state = search.status()
        search.decide(revision=state['revision'], requests=[self.request],
                      received=[state['returns'][0]['return']], reason='Explicitly retry the original.')
        self.host.launch = launch
        self.assertEqual(search.run(self.request, self.host)['entries'][self.request]['outcome']['status'], 'delivered')
        before = self.retained_state()
        for observation in (saved, research_receiving.original_outcome(saved)):
            with self.assertRaisesRegex(ValueError, 'current original observation'):
                self.program.returned(self.request, observation)
            self.assertEqual(self.retained_state(), before)
        self.program.notify_returns()
        self.assertEqual(len(self.notices()), 1)
        self.assertEqual(len(self.fixture.calls), 2)

    def test_rejected_binding_never_replaces_or_publishes_the_original_receipt(self):
        for prior in ('absent', 'unpublished', 'published'):
            with self.subTest(prior=prior):
                f = ReceivingTest(); f.setUp(); self.addCleanup(f.doCleanups)
                other = f.fixture.request('A distinct accepted original.'); f.fixture.accept(other)
                foreign = f.program.dispatch(other, f.host)
                if prior == 'unpublished':
                    with patch.object(research_receiving, 'publish', side_effect=OSError('Temporary publication outage')):
                        own = f.program.dispatch(f.request, f.host)
                elif prior == 'published':
                    own = f.program.dispatch(f.request, f.host)
                else:
                    own = {'status': 'stage_incomplete', 'reason': 'Original external observation.'}
                before = f.retained_state()
                for invalid in (foreign, {**own, 'consumption_owner': 'Another owner'}):
                    with self.assertRaisesRegex(ValueError, 'selected original and its existing owner'):
                        f.program.returned(f.request, invalid)
                    self.assertEqual(f.retained_state(), before)
                f.program.returned(f.request, own)
                received = f.program.dispatch(f.request, f.host)
                self.assertNotIn('owner_receiving_error', received)
                self.assertEqual(received['original_request'], f.request)
                self.assertEqual(len(f.fixture.calls), 2)

    def test_saved_observation_cannot_consume_a_new_selection_or_be_modified(self):
        search = research_search.Search.create(self.program)
        search.decide(revision=0, reason='Select original.', requests=[self.request])
        with patch.object(self.program, '_dispatch', return_value={'status': 'stage_incomplete'}):
            saved = self.program.dispatch(self.request, self.host)
        state = search.status()
        search.decide(revision=state['revision'], requests=[self.request],
                      received=[state['returns'][0]['return']], reason='Select another original observation.')
        before = self.retained_state()
        self.program.returned(self.request, saved)
        self.assertEqual(self.retained_state(), before)
        with self.assertRaisesRegex(ValueError, 'current original observation'):
            self.program.returned(self.request, {**saved, 'status': 'research_pending'})
        self.assertEqual(self.retained_state(), before)
        self.assertTrue(search.status()['entries'][self.request]['ready'])
        # A genuinely new externally obtained observation can be received for
        # the explicit selection, even if it has the same scientific payload.
        checked = self.program.return_receipt(self.request)
        search.record(self.request, saved, expected_receipt=checked)
        self.assertNotEqual(self.program.return_receipt(self.request), checked)
        self.assertEqual(search.status()['status'], 'search_decision_required')
        self.assertEqual(len(self.fixture.calls), 0)

    def test_explicit_adoption_checks_the_observed_receipt_before_writing(self):
        before_first = self.program.return_receipt(self.request)
        self.assertIsNone(before_first)
        first = self.program.dispatch(self.request, self.host)
        before = self.retained_state()
        with self.assertRaisesRegex(ValueError, 'changed after expected_receipt'):
            self.program.returned(self.request, {'status': 'stage_incomplete'}, expected_receipt=before_first)
        self.assertEqual(self.retained_state(), before)
        checked = self.program.return_receipt(self.request)
        self.program.dispatch(self.request, self.host)  # New observation wins the race.
        before = self.retained_state()
        with self.assertRaisesRegex(ValueError, 'changed after expected_receipt'):
            self.program.returned(self.request, first, expected_receipt=checked)
        self.assertEqual(self.retained_state(), before)
        self.assertEqual(len(self.fixture.calls), 1)

    def test_alias_adoption_and_legacy_first_return_work_without_receiver(self):
        f = self.fixture  # This Program has receiving; remove only its configuration.
        with investment.transaction(self.program.database) as db:
            db.execute('DROP TABLE investment_receiver')
        related = f.request('Another expression of this original question.')
        self.program.associate(related, self.request, reason='Explicit original association.')
        outcome = {'status': 'stage_incomplete', 'details': {'owner_receiving_receipt': 'scientific evidence'}}
        self.program.returned(related, outcome, expected_receipt=None)
        before = self.retained_state()
        self.program.returned(self.request, outcome)
        self.assertEqual(self.retained_state(), before)
        saved = self.program.dispatch(related, self.host)
        self.assertEqual(saved['investment_request'], related)
        self.assertEqual(saved['original_request'], self.request)
        before = self.retained_state()
        self.program.returned(self.request, saved)
        self.assertEqual(self.retained_state(), before)
        self.assertEqual(self.program.return_receipt(related), self.program.return_receipt(self.request))
        self.assertEqual(len(f.calls), 1)

    def test_default_dispatch_only_publishes_without_external_host_authority(self):
        self.program.dispatch(self.request, self.host)
        row, = self.program.pending_returns()
        self.assertIsNone(row['attempted_at'])
        self.assertEqual(self.notices(), [])
        self.program.notify_returns()  # Explicit external owner, after dispatch.
        self.assertEqual(len(self.notices()), 1)

    def test_external_receiver_does_not_execute_reconfigured_workspace_command(self):
        allowed = [sys.executable, '-c', 'pass']
        self.program.configure_receiving(command=allowed)
        self.program.dispatch(self.request, self.host)
        # The persisted command is research-workspace data for a confined
        # outer caller; it cannot select arbitrary external-host execution.
        with investment.transaction(self.program.database) as db:
            db.execute('UPDATE investment_return SET command=?',
                       (json.dumps([sys.executable, '-c', 'raise RuntimeError("untrusted")']),))
        with patch.object(subprocess, 'run', side_effect=AssertionError('Must not execute')):
            self.program.notify_returns(expected_command=allowed)
        row, = self.program.pending_returns()
        self.assertIn('differs', row['notification_error'])
        self.assertIsNone(row['attempted_at'])
        self.assertIsNone(row['notified_at'])

    def test_return_reaches_receiver_without_another_owner_status_request(self):
        result = self.program.dispatch(self.request, self.host, notify_owner=True)
        self.assertEqual(result['status'], 'delivered')
        self.assertEqual(len(self.notices()), 1)
        reopened = research_investment.Program(self.program.root)
        row, = reopened.pending_returns()
        self.assertIn(row['token'], self.notices()[0])
        self.assertIn(str(self.program.root), self.notices()[0])
        self.assertLessEqual(row['returned_at'], row['attempted_at'])
        self.assertLessEqual(row['attempted_at'], row['notified_at'])
        self.assertIsNone(row['received_at'])
        reopened.receive_return(self.request, row['token'])
        self.assertEqual(reopened.pending_returns(), [])
        self.assertEqual(reopened.inspect(self.request)['status'], 'accepted')
        self.assertEqual(len(self.fixture.calls), 1)  # Receiving is no successor.

    def test_queued_notice_becomes_obsolete_after_receiving_without_disposition(self):
        self.program.dispatch(self.request, self.host, notify_owner=True)
        row, = self.program.pending_returns()
        message, = self.notices()
        old_message = message.replace(research_receiving.NOTICE_RECEIVING_CHECK, '', 1)
        messages = {'current': message, 'prior-wording': old_message}
        self.assertEqual(research_receiving.obsolete_notices(self.program, messages), [])
        self.program.receive_return(self.request, row['token'])
        before = self.retained_state()
        self.assertEqual(research_receiving.obsolete_notices(self.program, messages), list(messages))
        self.assertEqual(self.retained_state(), before)
        self.assertEqual(self.program.inspect(self.request)['status'], 'accepted')
        self.assertIn('no pending return', message)
        self.assertIn('separately outstanding investment decision', message)

    def test_only_exact_known_notices_of_this_owner_can_be_retired(self):
        self.program.dispatch(self.request, self.host, notify_owner=True)
        row, = self.program.pending_returns()
        message, = self.notices()
        self.program.receive_return(self.request, row['token'])
        messages = {'user': 'Review this result again.', 'edited': message+' A new user instruction.',
            'unknown': message.replace(row['token'], 'f'*64),
            'other-program': message.replace(str(self.program.root), str(self.fixture.root/'other')),
            'other-owner': message.replace('consumption owner consumption owner.', 'consumption owner another owner.'),
            'exact': message}
        self.assertEqual(research_receiving.obsolete_notices(self.program, messages), ['exact'])

    def test_superseded_notice_is_retired_but_new_unreceived_return_remains(self):
        self.program.returned(self.request, {'status': 'stage_incomplete'}, notify=True)
        self.program.dispatch(self.request, self.host, notify_owner=True)
        old, new = self.notices()
        self.assertEqual(research_receiving.obsolete_notices(self.program, {'old': old, 'new': new}), ['old'])
        self.assertEqual(len(self.program.pending_returns()), 1)
        self.assertEqual(len(self.fixture.calls), 1)

    def test_uncertain_notice_is_not_retired_until_received(self):
        self.program.dispatch(self.request, self.host)
        row, = self.program.pending_returns()
        message = research_receiving.attention(self.program, row)
        with patch.object(subprocess, 'run', side_effect=KeyboardInterrupt('Unknown send outcome')):
            with self.assertRaises(KeyboardInterrupt):
                self.program.notify_returns()
        self.assertEqual(research_receiving.obsolete_notices(self.program, {'queued': message}), [])
        self.program.receive_return(self.request, row['token'])
        self.assertEqual(research_receiving.obsolete_notices(self.program, {'queued': message}), ['queued'])

    def test_explicit_human_receiving_and_withdrawal_preserve_original(self):
        self.program.configure_receiving()
        self.program.dispatch(self.request, self.host, notify_owner=False)
        self.program.dispose(self.work, 'ended', reason='Stop investment, retain original findings.')
        self.program.dispatch(self.request, self.host, notify_owner=True)
        row, = self.program.pending_returns()
        self.assertEqual(row['outcome']['status'], 'delivered')
        self.assertEqual(self.notices(), [])
        self.assertIsNone(row['attempted_at'])
        self.program.receive_return(self.request, row['token'])
        self.assertEqual(self.program.inspect(self.request)['status'], 'ended')
        self.assertEqual(len(self.fixture.calls), 1)

    def test_reentry_and_concurrent_observation_coalesce_the_same_return(self):
        result = self.program.dispatch(self.request, self.host, notify_owner=True)
        with ThreadPoolExecutor(max_workers=4) as pool:
            list(pool.map(lambda _: research_investment.Program(self.program.root).returned(self.request, result), range(8)))
        self.program.dispatch(self.request, self.host, notify_owner=True)
        self.assertEqual(len(self.notices()), 1)
        self.assertEqual(len(self.program.pending_returns()), 1)
        self.assertEqual(len(self.fixture.calls), 1)

    def test_quiet_role_work_and_remote_access_wait_do_not_notify(self):
        for result in [{'status': 'research_pending', 'wait_for': 'remote_access', 'inference_attempted': False},
                       {'status': 'host_active'}, {'status': 'investment_pending'}]:
            self.program.returned(self.request, result, notify=True,
                                  expected_receipt=self.program.return_receipt(self.request))
        self.assertEqual(self.program.pending_returns(), [])
        self.assertEqual(self.notices(), [])

    def test_explicit_search_retry_receives_identical_failure_with_or_without_pending(self):
        for quiet in (False, True):
            with self.subTest(quiet=quiet):
                f = ReceivingTest(); f.setUp(); self.addCleanup(f.doCleanups)
                search = research_search.Search.create(f.program)
                search.decide(revision=0, reason='Select the original inquiry.', requests=[f.request])
                failure = {'status': 'stage_incomplete', 'error_type': 'OSError',
                           'error_message': 'Repeated original observation failure.'}
                with patch.object(f.program, '_dispatch', return_value=failure):
                    first = search.run(f.request, f.host)
                f.program.notify_returns()
                old, = f.program.pending_returns()
                f.program.receive_return(f.request, old['token'])
                search.decide(revision=first['revision'], received=[first['returns'][0]['return']],
                              requests=[f.request], reason='Explicitly retry the original.')
                if quiet:
                    with patch.object(f.program, '_dispatch', return_value={'status': 'research_pending'}):
                        search.run(f.request, f.host, follow=False)
                    self.assertEqual(f.program.pending_returns(), [])
                with patch.object(f.program, '_dispatch', return_value=failure):
                    second = search.run(f.request, f.host)
                f.program.notify_returns()
                new, = f.program.pending_returns()
                self.assertEqual(new['token'], second['returns'][0]['return'])
                self.assertNotEqual(new['token'], old['token'])
                self.assertEqual(len(f.notices()), 2)
                with self.assertRaises(ValueError):
                    f.program.receive_return(f.request, old['token'])
                with self.assertRaises(research_search.StaleDecision):
                    search.decide(revision=second['revision'], received=[first['returns'][0]['return']],
                                  reason='A stale acknowledgement must not receive this return.')
                f.program.receive_return(f.request, new['token'])
                search.decide(revision=second['revision'], received=[second['returns'][0]['return']],
                              reason='Receive without selecting another retry.')
                # Cold observation, including an unrelated owner decision,
                # cannot turn acknowledgement into a fresh return obligation.
                with patch.object(f.program, '_dispatch', return_value=failure):
                    f.program.dispatch(f.request, f.host)
                f.program.notify_returns()
                self.assertEqual(search.status()['returns'], [])
                self.assertEqual(f.program.pending_returns(), [])
                self.assertEqual(len(f.notices()), 2)
                self.assertEqual(f.fixture.calls, [])

    def test_standalone_program_retains_quiet_progress_without_poll_notifications(self):
        failure = {'status': 'stage_incomplete', 'error_type': 'OSError'}
        self.program.returned(self.request, failure, notify=True)
        first, = self.program.pending_returns()
        self.program.receive_return(self.request, first['token'])
        for review in range(5):
            self.program.returned(self.request, {'status': 'research_pending', 'review_at': review}, notify=True,
                                  expected_receipt=self.program.return_receipt(self.request))
        self.assertEqual(self.program.pending_returns(), [])
        self.assertEqual(len(self.notices()), 1)
        self.program.returned(self.request, failure, notify=True,
                              expected_receipt=self.program.return_receipt(self.request))
        current, = self.program.pending_returns()
        self.assertNotEqual(current['token'], first['token'])
        self.assertEqual(len(self.notices()), 2)
        with investment.transaction(self.program.database) as db:
            self.assertEqual(db.execute('SELECT COUNT(*) FROM investment_return').fetchone()[0], 3)
        self.program.receive_return(self.request, current['token'])
        self.program.returned(self.request, failure, notify=True)
        self.assertEqual(self.program.pending_returns(), [])
        self.assertEqual(len(self.notices()), 2)

    def test_same_question_alias_receives_one_original_notice(self):
        self.program.dispatch(self.request, self.host, notify_owner=True)
        related = self.fixture.request('The same question expressed differently.')
        self.program.associate(related, self.request,
                               reason='The owner checked the original physical question.')
        self.program.dispatch(related, self.host, notify_owner=True)
        row, = self.program.pending_returns()
        self.assertEqual(row['request'], self.request)
        self.assertEqual(len(self.notices()), 1)
        self.program.receive_return(related, row['token'])
        self.assertEqual(self.program.pending_returns(), [])
        self.assertEqual(len(self.fixture.calls), 1)

    def test_reconfiguration_does_not_redirect_a_retained_return(self):
        self.program.dispatch(self.request, self.host, notify_owner=False)
        self.program.configure_receiving()  # Select human receiving for future returns.
        self.program.notify_returns()
        self.assertEqual(len(self.notices()), 1)
        self.program.returned(self.request, {'status': 'stage_incomplete',
                                            'reason': 'New original observation failed.'}, notify=True,
                              expected_receipt=self.program.return_receipt(self.request))
        row, = self.program.pending_returns()
        self.assertIsNone(row['attempted_at'])
        self.assertEqual(len(self.notices()), 1)

    def test_expiry_return_preserves_episode_retry_and_allocation(self):
        result = {'status': 'research_allocation_expired', 'episode': '/original/episode',
                  'pending': {'status': 'research_pending', 'inference_retry': {'failures': 3}},
                  'submit_before': 12}
        self.program.returned(self.request, result, notify=True)
        row, = self.program.pending_returns()
        for key in result:
            self.assertEqual(row['outcome'][key], result[key])
        self.assertEqual(len(self.notices()), 1)
        self.assertEqual(self.fixture.calls, [])

    def test_interrupted_publication_reenters_original_without_scientific_replay(self):
        with patch.object(research_receiving, 'publish', side_effect=OSError('receiving storage unavailable')):
            result = self.program.dispatch(self.request, self.host, notify_owner=True)
        self.assertEqual(result['status'], 'delivered')
        self.assertIn('owner_receiving_error', result)
        self.assertEqual(self.notices(), [])
        self.program.dispatch(self.request, self.host, notify_owner=True, retry_inference=True)
        self.assertEqual(len(self.notices()), 1)
        self.assertEqual(len(self.fixture.calls), 1)

    def test_uncertain_notification_stays_visible_without_duplicate_inference(self):
        def lost_ack(*args, **kwargs):
            raise KeyboardInterrupt('Receiver may already have accepted the message.')
        with patch.object(subprocess, 'run', side_effect=lost_ack):
            with self.assertRaises(KeyboardInterrupt):
                self.program.dispatch(self.request, self.host, notify_owner=True)
        row, = self.program.pending_returns()
        self.assertIsNotNone(row['attempted_at'])
        self.assertIsNone(row['notified_at'])
        self.program.notify_returns()
        self.assertEqual(self.notices(), [])
        # Explicit operator reconciliation permits retry; ordinary re-entry does not.
        self.program.notify_returns(retry=True)
        self.assertEqual(len(self.notices()), 1)
        self.assertEqual(len(self.fixture.calls), 1)

    def test_notification_failure_does_not_hide_delivery_or_renew_investment(self):
        self.program.configure_receiving(command=[sys.executable, '-c', 'raise SystemExit(4)'])
        result = self.program.dispatch(self.request, self.host, notify_owner=True)
        self.assertEqual(result['status'], 'delivered')
        row, = self.program.pending_returns()
        self.assertIn('exited 4', row['notification_error'])
        self.assertIsNone(row['notified_at'])
        self.assertEqual(self.program.inspect(self.request)['status'], 'accepted')
        self.assertEqual(len(self.fixture.calls), 1)

    def test_saved_receipt_failure_preserves_uncertainty_until_explicit_retry(self):
        for with_search in (False, True):
            with self.subTest(with_search=with_search):
                f = ReceivingTest(); f.setUp(); self.addCleanup(f.doCleanups)
                if with_search:
                    search = research_search.Search.create(f.program)
                    search.decide(revision=0, reason='Select original.', requests=[f.request])
                with investment.transaction(f.program.database) as db:
                    db.execute("""CREATE TRIGGER fail_receipt BEFORE UPDATE ON investment_return
                        WHEN NEW.notified_at IS NOT NULL
                        BEGIN SELECT RAISE(ABORT, 'lost notification receipt'); END""")
                saved = f.program.dispatch(f.request, f.host, notify_owner=True)
                self.assertIn('owner_receiving_error', saved)
                self.assertEqual(len(f.notices()), 1)
                original, = f.program.pending_returns()
                self.assertIsNotNone(original['attempted_at'])
                self.assertIsNone(original['notified_at'])
                with investment.transaction(f.program.database) as db:
                    db.execute('DROP TRIGGER fail_receipt')
                f.program.returned(f.request, saved, notify=True)
                f.program.dispatch(f.request, f.host, notify_owner=True)
                retained, = f.program.pending_returns()
                self.assertEqual(retained['token'], original['token'])
                self.assertEqual(retained['attempted_at'], original['attempted_at'])
                self.assertIsNone(retained['notified_at'])
                self.assertEqual(len(f.notices()), 1)
                self.assertEqual(len(f.fixture.calls), 1)
                self.assertIn('owner_receiving_error', saved)  # The caller's evidence is unchanged.
                self.assertNotIn('owner_receiving_error', retained['outcome'])
                f.program.notify_returns(retry=True)
                retried, = f.program.pending_returns()
                self.assertEqual(retried['token'], original['token'])
                self.assertIsNotNone(retried['notified_at'])
                self.assertEqual(len(f.notices()), 2)
                self.assertEqual(len(f.fixture.calls), 1)

    def test_saved_publication_failure_does_not_reopen_received_results(self):
        for mode in ('absent', 'active', 'complete'):
            with self.subTest(search=mode):
                f = ReceivingTest(); f.setUp(); self.addCleanup(f.doCleanups)
                if mode != 'absent':
                    search = research_search.Search.create(f.program)
                    search.decide(revision=0, reason='Select original.', requests=[f.request])
                with investment.transaction(f.program.database) as db:
                    db.execute("""CREATE TRIGGER fail_publication BEFORE INSERT ON investment_return
                        BEGIN SELECT RAISE(ABORT, 'unavailable publication'); END""")
                saved = f.program.dispatch(f.request, f.host)
                self.assertIn('owner_receiving_error', saved)
                with investment.transaction(f.program.database) as db:
                    db.execute('DROP TRIGGER fail_publication')
                f.program.returned(f.request, saved, notify=True)
                row, = f.program.pending_returns()
                self.assertNotIn('owner_receiving_error', row['outcome'])
                f.program.receive_return(f.request, row['token'])
                if mode != 'absent':
                    position = search.status()
                    before = search.decide(revision=position['revision'],
                        reason='Receive the saved original.', disposition=mode,
                        received=[position['returns'][0]['return']])
                f.program.dispatch(f.request, f.host, notify_owner=True)
                self.assertEqual(f.program.pending_returns(), [])
                self.assertEqual(len(f.notices()), 1)
                self.assertEqual(len(f.fixture.calls), 1)
                if mode != 'absent':
                    self.assertEqual(search.status(), before)

    def test_adoption_keeps_scientific_fields_and_compares_prior_diagnostics(self):
        outcome = {'status': 'stage_incomplete', 'error_type': 'ScientificReadError',
                   'details': {'owner_receiving_error': 'part of the supplied evidence',
                               'owner_receiving_receipt': 'a scientific evidence locator'},
                   'owner_receiving_errors': ['an opaque result field']}
        self.program.returned(self.request, outcome, notify=True)
        row, = self.program.pending_returns()
        self.program.receive_return(self.request, row['token'])
        # An older receiver may have stored its own diagnostic with the result.
        # Read it without rewriting history or minting another obligation.
        with investment.transaction(self.program.database) as db:
            old = {**row['outcome'], 'owner_receiving_error': {'error_type': 'OSError'}}
            db.execute('UPDATE investment_return SET outcome=? WHERE ordinal=?',
                       (json.dumps(old), row['ordinal']))
        self.program.returned(self.request, {**outcome, 'owner_receiving_error': {'error_type': 'OSError'}}, notify=True)
        self.program.returned(self.request, outcome, notify=True)
        self.assertEqual(self.program.pending_returns(), [])
        self.assertEqual(len(self.notices()), 1)
        self.program.returned(self.request, {**outcome, 'error_type': 'ChangedScientificReadError'}, notify=True,
                              expected_receipt=self.program.return_receipt(self.request))
        changed, = self.program.pending_returns()
        self.assertNotEqual(changed['token'], row['token'])
        self.assertEqual(changed['outcome']['details'], outcome['details'])
        self.assertEqual(changed['outcome']['owner_receiving_errors'], outcome['owner_receiving_errors'])
        self.assertEqual(len(self.notices()), 2)

    def test_changed_return_requires_current_receiving_and_can_recover_old_product(self):
        product = self.program.dispatch(self.request, self.host, notify_owner=True)
        old, = self.program.pending_returns()
        self.program.returned(self.request, {'status': 'stage_incomplete', 'reason': 'Original observation unavailable.'}, notify=True,
                              expected_receipt=self.program.return_receipt(self.request))
        with self.assertRaisesRegex(ValueError, 'superseded'):
            self.program.receive_return(self.request, old['token'])
        self.program.returned(self.request, product, notify=True,
                              expected_receipt=self.program.return_receipt(self.request))
        current, = self.program.pending_returns()
        self.assertNotEqual(old['token'], current['token'])
        self.assertEqual(current['outcome']['status'], 'delivered')
        self.program.receive_return(self.request, current['token'])
        self.assertEqual(self.program.pending_returns(), [])

    def test_caller_failure_notifies_without_replacing_its_exception(self):
        with patch.object(self.host, 'receive', side_effect=OSError('Original transport failure')):
            with self.assertRaisesRegex(OSError, 'Original transport failure'):
                self.program.dispatch(self.request, self.host, notify_owner=True)
        row, = self.program.pending_returns()
        self.assertEqual(row['outcome']['status'], 'stage_incomplete')
        self.assertEqual(len(self.notices()), 1)
        self.assertEqual(self.fixture.calls, [])

    def test_search_position_is_published_before_owner_notification(self):
        search = research_search.Search.create(self.program)
        search.decide(revision=0, reason='Select the original premise.', requests=[self.request])
        inspected = []
        def receive(*args, **kwargs):
            inspected.append(search.status())
            return subprocess.CompletedProcess(args, 0, '', '')
        with patch.object(subprocess, 'run', side_effect=receive):
            search.run(self.request, self.host)
            self.assertEqual(inspected, [])
            self.program.notify_returns()
        self.assertEqual(inspected[0]['status'], 'search_decision_required')
        self.assertEqual(inspected[0]['entries'][self.request]['outcome']['status'], 'delivered')

    def test_common_boundary_covers_category_and_ordinary_episode_returns(self):
        for ordinary in (False, True):
            with self.subTest(ordinary=ordinary):
                f = episodes.ResearchHostTest(); f.setUp(); self.addCleanup(f.doCleanups)
                episode = f.prepare()
                request = self.program.request('numerical-episode', episode,
                    purpose='Receive an independent finite inquiry '+str(ordinary))['request']
                self.fixture.accept(request)
                if ordinary:
                    def ordinary_episode(root, *, follow=True, retry_inference=False):
                        self.assertFalse(retry_inference)
                        f.host.bind_investment(root); f.host.bind_allocation(root)
                        selection = json.loads((root/'episode.json').read_text())
                        inputs = [episodes.research_host.checked_file(r) for r in selection['inputs'].values()]
                        numerical = f.host._files_role(root, 'numerical', inputs, 'Read the physical input.')
                        comparison = f.host._files_role(root, 'comparison', [*inputs, root/'numerical', f.root/'brief.md'],
                                                       'Receive original physical observations.')
                        return {'status': 'physical_comparison_ready', 'episode': str(root),
                                'numerical': numerical, 'comparison': comparison}
                    f.host.episode = ordinary_episode
                result = self.program.dispatch(request, f.host, notify_owner=True)
                self.assertEqual(result['status'], 'physical_comparison_ready' if ordinary else 'feedback_ready')
                self.assertEqual(f.calls, ['numerical', 'comparison']+([] if ordinary else ['lattice']))
                self.assertEqual(len(self.notices()), 1+int(ordinary))
                row = next(r for r in self.program.pending_returns() if r['request'] == request)
                self.assertEqual(row['outcome']['status'], result['status'])

    def test_search_notification_storage_failure_preserves_original_return_or_error(self):
        for caller_fails in (False, True):
            with self.subTest(caller_fails=caller_fails):
                # Distinct requests keep the success and failure controls independent.
                request = self.fixture.request('Notification storage control '+str(caller_fails))
                self.fixture.accept(request)
                search = research_search.Search(self.program) if caller_fails else research_search.Search.create(self.program)
                search.decide(revision=search.status()['revision'], reason='Select the original inquiry.', requests=[request])
                with patch.object(research_receiving, 'publish', side_effect=OSError('Receiver storage unavailable')):
                    if caller_fails:
                        with patch.object(self.host, 'receive', side_effect=ValueError('Original caller problem')):
                            with self.assertRaisesRegex(ValueError, 'Original caller problem'):
                                search.run(request, self.host)
                    else:
                        result = search.run(request, self.host)
                        self.assertIn('owner_receiving_error', result)
                        self.assertTrue(result['entries'][request]['ready'])
                        self.assertIsNone(result['entries'][request]['outcome'])
                self.assertFalse(any(r['request'] == request for r in self.program.pending_returns()))
                # The shared Search path must recover too, without relying on
                # a direct Program dispatch chosen by an operator.
                search.run(request, self.host)
                self.program.notify_returns()
                row = next(r for r in self.program.pending_returns() if r['request'] == request)
                self.assertEqual(row['outcome']['status'], 'stage_incomplete' if caller_fails else 'delivered')

    def test_external_notification_cannot_race_search_state_publication(self):
        search = research_search.Search.create(self.program)
        search.decide(revision=0, reason='Select the original premise.', requests=[self.request])
        publish = research_receiving.publish
        def publish_then_external_poll(*args, **kwargs):
            publish(*args, **kwargs)
            self.program.notify_returns()
            row, = self.program.pending_returns()
            self.assertIsNotNone(row['attempted_at'])
            self.assertEqual(search.status()['entries'][self.request]['outcome'], row['outcome'])
        with patch.object(research_receiving, 'publish', side_effect=publish_then_external_poll):
            search.run(self.request, self.host)
        self.assertEqual(len(self.notices()), 1)
        self.program.notify_returns()
        self.assertEqual(len(self.notices()), 1)
        self.assertEqual(search.status()['status'], 'search_decision_required')

    def test_program_and_search_publications_roll_back_together_and_cold_receive(self):
        for table in ('continuing_search', 'investment_return'):
            with self.subTest(table=table):
                f = ReceivingTest(); f.setUp(); self.addCleanup(f.doCleanups)
                search = research_search.Search.create(f.program)
                search.decide(revision=0, reason='Selected original.', requests=[f.request])
                receive = f.host.receive
                operation = 'UPDATE' if table == 'continuing_search' else 'INSERT'
                def fail_after_observation(*args, **kwargs):
                    result = receive(*args, **kwargs)
                    with investment.transaction(f.program.database) as db:
                        db.execute(f'''CREATE TRIGGER fail_receiving BEFORE {operation} ON {table}
                            BEGIN SELECT RAISE(ABORT, 'injected publication failure'); END''')
                    return result
                with patch.object(f.host, 'receive', side_effect=fail_after_observation):
                    result = search.run(f.request, f.host)
                self.assertIn('owner_receiving_error', result)
                self.assertTrue(result['entries'][f.request]['ready'])
                self.assertIsNone(result['entries'][f.request]['outcome'])
                f.program.notify_returns()
                self.assertEqual(f.program.pending_returns(), [])
                self.assertEqual(f.notices(), [])
                with investment.transaction(f.program.database) as db:
                    db.execute('DROP TRIGGER fail_receiving')
                cold = research_search.Search(research_investment.Program(f.program.root))
                result = cold.advance(lambda request: f.host)
                f.program.notify_returns()
                row, = f.program.pending_returns()
                self.assertEqual(result['entries'][f.request]['outcome'], row['outcome'])
                self.assertEqual(len(f.notices()), 1)
                self.assertEqual(len(f.fixture.calls), 1)

    def test_uncommitted_search_position_does_not_consume_a_notice(self):
        search = research_search.Search.create(self.program)
        search.decide(revision=0, reason='Selected original.', requests=[self.request])
        self.program.dispatch(self.request, self.host)
        # Retain the broken position from an interrupted previous caller. A
        # free lock alone does not qualify this return for notification.
        with search.state() as (db, state):
            state['entries'][self.request].update(outcome=None, ready=True, review=None)
            db.execute('UPDATE continuing_search SET state=? WHERE id=1', (json.dumps(state),))
        self.program.notify_returns()
        row, = self.program.pending_returns()
        self.assertIsNone(row['attempted_at'])
        self.assertEqual(self.notices(), [])
        search.run(self.request, self.host)
        self.program.notify_returns()
        self.assertEqual(len(self.notices()), 1)
        self.assertEqual(len(self.fixture.calls), 1)

    def test_advance_retains_publication_diagnostic_and_other_originals_progress(self):
        second = self.fixture.request('Another independently accepted original.')
        self.fixture.accept(second)
        search = research_search.Search.create(self.program)
        search.decide(revision=0, reason='Select both originals.', requests=[self.request, second])
        publish = research_receiving.publish
        def unavailable(program, request, outcome, **options):
            if request == self.request:
                raise OSError('Selected original publication unavailable')
            return publish(program, request, outcome, **options)
        with patch.object(research_receiving, 'publish', side_effect=unavailable):
            result = search.advance(lambda request: self.host)
        self.assertEqual(set(result['owner_receiving_errors']), {self.request})
        self.assertEqual(result['owner_receiving_errors'][self.request]['error_type'], 'OSError')
        self.assertIn('error_message', result['owner_receiving_errors'][self.request])
        self.assertTrue(result['entries'][self.request]['ready'])
        self.assertEqual(result['entries'][second]['outcome']['status'], 'delivered')
        recovered = search.advance(lambda request: self.host)
        self.assertNotIn('owner_receiving_errors', recovered)
        self.assertEqual(recovered['entries'][self.request]['outcome']['status'], 'delivered')
        self.assertEqual(len(self.fixture.calls), 2)

    def test_dispatch_serializes_observation_through_return_publication(self):
        launch = self.host.launch
        def interrupted(*args, **kwargs):
            launch(*args, **kwargs)
            return 130
        self.host.launch = interrupted
        reached, release = threading.Event(), threading.Event()
        returned = self.program._publish_return
        def delayed(request, outcome, **kwargs):
            if outcome.get('status') == 'host_interrupted':
                reached.set()
                if not release.wait(10):
                    raise TimeoutError('Review publication was not released.')
            returned(request, outcome, **kwargs)
        with patch.object(self.program, '_publish_return', side_effect=delayed):
            with ThreadPoolExecutor(max_workers=1) as pool:
                first = pool.submit(self.program.dispatch, self.request, self.host)
                try:
                    self.assertTrue(reached.wait(10))
                    second = research_investment.Program(self.program.root).dispatch(self.request, self.host)
                    self.assertEqual(second['status'], 'host_active')
                    independent = self.fixture.request('An independently accepted physical question.')
                    self.fixture.accept(independent)
                    other = fixtures.InvestmentTest(); other.setUp(); self.addCleanup(other.doCleanups)
                    self.assertEqual(self.program.dispatch(independent, other.host)['status'], 'delivered')
                    self.assertEqual(len(other.calls), 1)
                finally:
                    release.set()
                self.assertEqual(first.result(timeout=10)['status'], 'host_interrupted')
        self.assertEqual(self.program.dispatch(self.request, self.host)['status'], 'delivered')
        row = next(r for r in self.program.pending_returns() if r['request'] == self.request)
        self.assertEqual(row['outcome']['status'], 'delivered')
        self.assertEqual(len(self.fixture.calls), 1)

    def test_cold_receiving_does_not_reopen_an_acknowledged_search_return(self):
        search = research_search.Search.create(self.program)
        search.decide(revision=0, reason='Selected original.', requests=[self.request])
        state = search.run(self.request, self.host)
        row, = self.program.pending_returns()
        self.program.receive_return(self.request, row['token'])
        state = search.decide(revision=state['revision'], reason='Received the original result.',
                              received=[state['returns'][0]['return']])
        self.program.dispatch(self.request, self.host)
        self.program.notify_returns()
        self.assertEqual(search.status(), state)
        self.assertEqual(self.program.pending_returns(), [])
        self.assertEqual(self.notices(), [])
        self.assertEqual(len(self.fixture.calls), 1)

    def test_unstarted_aliases_have_one_original_return(self):
        alias = self.fixture.request('An alias for the same original inquiry.')
        self.program.associate(alias, self.request, reason='Receive the same inquiry.')
        self.program.dispose(self.work, 'ended', reason='End investment before role entry.')
        tokens = []
        for request in (self.request, alias, self.request):
            self.program.dispatch(request, self.host, notify_owner=True)
            tokens.append(self.program.pending_returns()[0]['token'])
        self.assertEqual(len(set(tokens)), 1)
        self.assertEqual(len(self.notices()), 1)
        self.assertEqual(self.fixture.calls, [])

    def test_related_requests_do_not_reopen_received_or_completed_search(self):
        for complete in (False, True):
            for association in (False, True):
                with self.subTest(complete=complete, association=association):
                    f = ReceivingTest(); f.setUp(); self.addCleanup(f.doCleanups)
                    search = research_search.Search.create(f.program)
                    search.decide(revision=0, reason='Select original.', requests=[f.request])
                    f.program.dispose(f.work, 'ended', reason='No role entry is needed.')
                    search.run(f.request, f.host)
                    f.program.notify_returns()
                    row, = f.program.pending_returns()
                    f.program.receive_return(f.request, row['token'])
                    before = search.decide(revision=1, reason='Receive closure.',
                        received=[row['token']], disposition='complete' if complete else 'active')
                    related = f.fixture.request('Another request on the same physical subject.')
                    if association:
                        f.program.associate(related, f.request, reason='The original already covers it.')
                    f.program.dispatch(related if association else f.request, f.host, notify_owner=True)
                    self.assertEqual(search.status(), before)
                    self.assertEqual(f.program.pending_returns(), [])
                    self.assertEqual(len(f.notices()), 1)
                    self.assertEqual(f.fixture.calls, [])
                    self.assertTrue(f.program.inspect(f.request)['related_originals'])

    def test_late_program_information_preserves_completed_search(self):
        for complete in (False, True):
            for kind in ('annotation', 'read_failure'):
                with self.subTest(complete=complete, kind=kind):
                    f = ReceivingTest(); f.setUp(); self.addCleanup(f.doCleanups)
                    search = research_search.Search.create(f.program)
                    search.decide(revision=0, reason='Select original.', requests=[f.request])
                    if kind == 'annotation':
                        f.program.dispose(f.work, 'ended', reason='No role entry is needed.')
                    search.run(f.request, f.host)
                    f.program.notify_returns()
                    first, = f.program.pending_returns()
                    f.program.receive_return(f.request, first['token'])
                    before = search.decide(revision=1, reason='Receive original.',
                        received=[first['token']], disposition='complete' if complete else 'active')
                    if kind == 'annotation':
                        f.program.dispose(f.work, 'answered', reason='Retain a later answer without new work.')
                        f.program.dispatch(f.request, f.host)
                    else:
                        report, _ = materials.location(f.fixture.calls[0]/'checks', 'report.json')
                        report.rename(report.with_suffix('.unavailable'))
                        with self.assertRaises(ValueError):
                            f.program.dispatch(f.request, f.host)
                    f.program.notify_returns()
                    late, = f.program.pending_returns()
                    self.assertEqual(late['outcome']['status'], 'answered' if kind == 'annotation' else 'stage_incomplete')
                    self.assertIsNotNone(late['notified_at'])
                    self.assertNotEqual(late['token'], first['token'])
                    self.assertEqual(len(f.notices()), 2)
                    f.program.receive_return(f.request, late['token'])
                    self.assertEqual(f.program.pending_returns(), [])
                    if complete:
                        self.assertEqual(search.status(), before)
                        with self.assertRaisesRegex(ValueError, 'completed search'):
                            search.decide(revision=before['revision'], reason='Cannot reopen by receiving.')
                    else:
                        after = search.status()
                        self.assertEqual(after['returns'][0]['return'], late['token'])
                        search.decide(revision=after['revision'], reason='Receive later information.',
                                      received=[late['token']])
                    self.assertEqual(len(f.fixture.calls), int(kind == 'read_failure'))

    def failing_worker(self):
        def launch(program, task, run, **options):
            self.fixture.calls.append(run)
            worker = Worker(run, program, check_task=task, check_context=options.get('resume'),
                investment={'binding': self.host.investment, 'root': str(self.host.investment_root)})
            worker.checkpoint()  # A real retained Worker with no scientific product.
            return 1
        self.host.launch = launch

    def test_failure_publication_recovery_never_reenters_worker(self):
        for table in ('continuing_search', 'investment_return'):
            with self.subTest(table=table):
                f = ReceivingTest(); f.setUp(); self.addCleanup(f.doCleanups)
                f.failing_worker()
                search = research_search.Search.create(f.program)
                search.decide(revision=0, reason='Select original.', requests=[f.request])
                with investment.transaction(f.program.database) as db:
                    if table == 'investment_return':
                        db.execute("CREATE TRIGGER fail_receiving BEFORE INSERT ON investment_return BEGIN SELECT RAISE(ABORT,'injected'); END")
                    else:
                        db.execute("CREATE TRIGGER fail_receiving BEFORE UPDATE ON continuing_search WHEN json_extract(NEW.state, '$.entries.' || '"+f.request+"' || '.outcome') IS NOT NULL BEGIN SELECT RAISE(ABORT,'injected'); END")
                result = search.run(f.request, f.host)
                self.assertIn('owner_receiving_error', result)
                self.assertEqual(len(f.fixture.calls), 1)
                with investment.transaction(f.program.database) as db:
                    db.execute('DROP TRIGGER fail_receiving')
                cold = research_search.Search(research_investment.Program(f.program.root))
                with patch.object(f.host, 'receive', side_effect=AssertionError('Publishing must not enter Host.')):
                    recovered = cold.advance(lambda request: f.host)
                self.assertEqual(recovered['entries'][f.request]['outcome']['status'], 'stage_incomplete')
                self.assertFalse(recovered['entries'][f.request]['ready'])
                self.assertEqual(recovered['revision'], 1)
                self.assertEqual(len(f.fixture.calls), 1)
                f.program.notify_returns()
                row, = f.program.pending_returns()
                f.program.receive_return(f.request, row['token'])
                cold.decide(revision=1, reason='Explicitly retry the original after receiving failure.',
                            requests=[f.request], received=[row['token']])
                cold.run(f.request, f.host)
                f.program.notify_returns()
                self.assertEqual(len(f.fixture.calls), 2)
                self.assertEqual(len(f.notices()), 2)

    def test_committed_receipt_does_not_consume_a_new_explicit_retry(self):
        self.failing_worker()
        search = research_search.Search.create(self.program)
        search.decide(revision=0, reason='Select original.', requests=[self.request])
        returned = self.program._publish_return
        def committed_then_lost(*args, **kwargs):
            returned(*args, **kwargs)
            raise OSError('Lost caller reply after the joint commit.')
        with patch.object(self.program, '_publish_return', side_effect=committed_then_lost):
            search.run(self.request, self.host)
        row, = self.program.pending_returns()
        self.program.receive_return(self.request, row['token'])
        search.decide(revision=1, reason='Explicitly retry the failed original.',
                      requests=[self.request], received=[row['token']])
        cold = research_search.Search(research_investment.Program(self.program.root))
        cold.advance(lambda request: self.host)
        self.assertEqual(len(self.fixture.calls), 2)
        self.assertNotEqual(self.program.pending_returns()[0]['token'], row['token'])

    def test_external_receiver_never_uses_return_identifiers_as_paths(self):
        self.program.dispatch(self.request, self.host)
        outside = self.fixture.root/'outside-program'; outside.mkdir()
        for invalid in (str(outside), '../outside-program', 'not-a-request'):
            with self.subTest(request=invalid):
                with investment.transaction(self.program.database) as db:
                    db.execute('UPDATE investment_return SET request=?', (invalid,))
                self.program.notify_returns()
                row, = self.program.pending_returns()
                self.assertIn('identifier', row['notification_error'])
                self.assertIsNone(row['attempted_at'])
                self.assertFalse((outside/'.research-host.lock').exists())
        self.assertEqual(self.notices(), [])

    def test_external_receiver_lock_refuses_directory_and_leaf_symlinks(self):
        self.program.dispatch(self.request, self.host)
        outside = self.fixture.root/'outside-program'; outside.mkdir()
        lock_root = self.program.root/'owner-receiving'
        lock_root.symlink_to(outside, target_is_directory=True)
        with self.assertRaises(OSError):
            self.program.notify_returns()
        self.assertFalse((outside/'.research-host.lock').exists())
        lock_root.unlink(); lock_root.mkdir()
        target = outside/'lock-target'; target.write_text('Original bytes.')
        (lock_root/'.research-host.lock').symlink_to(target)
        with self.assertRaises(OSError):
            self.program.notify_returns()
        self.assertEqual(target.read_text(), 'Original bytes.')
        self.assertEqual(self.notices(), [])

    def test_directory_substitution_cannot_redirect_a_scoped_lock(self):
        outside = self.fixture.root/'outside-program'; outside.mkdir()
        lock_root = self.program.root/'owner-receiving'
        mkdir = os.mkdir
        def substitute(path, *args, **kwargs):
            result = mkdir(path, *args, **kwargs)
            if Path(path).name == 'owner-receiving':
                lock_root.rename(lock_root.with_name('retained-receiving'))
                lock_root.symlink_to(outside, target_is_directory=True)
            return result
        with patch.object(os, 'mkdir', side_effect=substitute):
            with self.assertRaises(OSError):
                self.program.notify_returns()
        self.assertFalse((outside/'.research-host.lock').exists())

    def test_construction_decision_uses_the_same_original_receiver(self):
        f = episodes.ResearchHostTest(); f.setUp(); self.addCleanup(f.doCleanups)
        calls = []
        def launch(program, task, run, **options):
            calls.append(run)
            worker = fixtures.Worker(run, program, lattice_task=task,
                investment={'binding': host.investment, 'root': str(host.investment_root)})
            self.addCleanup(worker.close)
            worker.dispatch('lattice-proposal.decide', {'action': 'stop',
                'stop_kind': 'complete_episode', 'sources': ['inputs/brief.md'],
                'reason': 'Construction receiving control; no phase or novelty claim.'})
            worker.checkpoint()
            return 0
        host = episodes.research_host.Host(launch=launch)
        request = self.program.request('lattice-proposal', f.root/'task',
                                        purpose='Receive the construction decision.')['request']
        self.fixture.accept(request)
        result = self.program.dispatch(request, host, notify_owner=True)
        self.assertEqual(result['status'], 'delivered')
        self.program.dispatch(request, host, notify_owner=True)
        self.assertEqual(len(calls), 1)
        self.assertEqual(len(self.notices()), 1)
        row, = self.program.pending_returns()
        self.assertEqual(row['request'], request)


if __name__ == '__main__':
    unittest.main()
