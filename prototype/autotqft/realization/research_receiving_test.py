"""Actual Program/Host returns, owner acknowledgement and notification failures."""
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import patch

from autotqft.execution import investment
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
            self.program.returned(self.request, result, notify=True)
        self.assertEqual(self.program.pending_returns(), [])
        self.assertEqual(self.notices(), [])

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
                                            'reason': 'New original observation failed.'}, notify=True)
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
        self.program.dispatch(self.request, self.host, notify_owner=True)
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

    def test_changed_return_requires_current_receiving_and_can_recover_old_product(self):
        product = self.program.dispatch(self.request, self.host, notify_owner=True)
        old, = self.program.pending_returns()
        self.program.returned(self.request, {'status': 'stage_incomplete', 'reason': 'Original observation unavailable.'}, notify=True)
        with self.assertRaisesRegex(ValueError, 'superseded'):
            self.program.receive_return(self.request, old['token'])
        self.program.returned(self.request, product, notify=True)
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
                    def ordinary_episode(root, *, follow=True):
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
                        self.assertIn('owner_receiving_error', result['entries'][request]['outcome'])
                        self.assertEqual(result['entries'][request]['outcome']['status'], 'delivered')
                self.assertFalse(any(r['request'] == request for r in self.program.pending_returns()))

    def test_external_notification_cannot_race_search_state_publication(self):
        search = research_search.Search.create(self.program)
        search.decide(revision=0, reason='Select the original premise.', requests=[self.request])
        publish = research_receiving.publish
        def publish_then_external_poll(*args, **kwargs):
            publish(*args, **kwargs)
            self.program.notify_returns()
            row, = self.program.pending_returns()
            self.assertIsNone(row['attempted_at'])
        with patch.object(research_receiving, 'publish', side_effect=publish_then_external_poll):
            search.run(self.request, self.host)
        self.assertEqual(self.notices(), [])
        self.program.notify_returns()
        self.assertEqual(len(self.notices()), 1)
        self.assertEqual(search.status()['status'], 'search_decision_required')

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
