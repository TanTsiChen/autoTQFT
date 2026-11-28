"""Opt-in original Program -> installed native owner receiving controls.

Only fresh isolated threads are touched. The native CLI is unmodified, while
model replies and scientific roles are scripted; this is not scientific yield
or real-agent decision qualification.
"""
import os
from contextlib import contextmanager
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import shlex
import shutil
import sys
import tempfile
import threading
import time
import unittest
from unittest.mock import patch

from integrations.codex.native_wait_test import control, FINAL, response_item
from integrations.codex.inference_wait import receive_owner_returns, receiving_selection
from autotqft.execution import investment
from autotqft.realization import research_receiving_test as receiving
from autotqft.realization import research_host_test as episodes
from autotqft.realization import research_search, research_invocation, research_receiving


@unittest.skipUnless(os.environ.get('AUTOTQFT_NATIVE_CONTROL') == '1' and shutil.which('codex'),
                     'Opt in to installed native-host controls.')
class NativeReceivingTest(unittest.TestCase):
    def fixture(self):
        f = receiving.ReceivingTest(); f.setUp(); self.addCleanup(f.doCleanups)
        return f

    @contextmanager
    def attached_owner(self, f, replies):
        """Production-shaped attachment to an existing isolated native owner."""
        with tempfile.TemporaryDirectory(prefix='autotqft-owner-queue-') as tmp:
            root = Path(tmp)
            (root/'home').mkdir(); (root/'state').mkdir()
            with patch.dict(os.environ, {'CODEX_HOME': str(root/'home'),
                                         'CODEX_SQLITE_HOME': str(root/'state')}):
                with control(replies, environment=dict(os.environ)) as (native, calls, _):
                    command = [shutil.which('codex'), 'queue', '--thread', native.thread, '--message']
                    f.program.configure_receiving(command=command)
                    stopping, events = threading.Event(), []
                    receiving_thread = threading.Thread(target=receive_owner_returns,
                        args=(receiving_selection(f.program.root), command, stopping, events.append),
                        kwargs={'interval': .05}, daemon=True)
                    receiving_thread.start()
                    try:
                        yield native, calls, events
                    finally:
                        stopping.set(); receiving_thread.join(15)
                        self.assertFalse(receiving_thread.is_alive(), 'Receiver must stop with its owner.')

    def wait_queue(self, native, count):
        deadline = time.monotonic()+10
        while True:
            queued = native.call('thread/queue/list', {'threadId': native.thread})['data']
            if len(queued) == count:
                return queued
            self.assertLess(time.monotonic(), deadline, 'Native queue did not reach the expected state.')
            time.sleep(.05)

    def test_busy_owner_acknowledgement_preserves_queue_and_new_result_receiving(self):
        self.busy_owner_receiving(edit=False)

    def test_edit_after_acknowledgement_reaches_the_same_native_owner(self):
        self.busy_owner_receiving(edit=True)

    def busy_owner_receiving(self, *, edit):
        f = self.fixture()
        entered, release = threading.Event(), threading.Event()

        class SlowFirst(list):
            def __getitem__(self, index):
                if index == 0:
                    entered.set()
                    if not release.wait(20):
                        raise TimeoutError('Bounded control not released.')
                return super().__getitem__(index)

        with self.attached_owner(f, SlowFirst([(200, FINAL)])) as (native, calls, events):
            try:
                native.call('turn/start', {'threadId': native.thread,
                    'input': [{'type': 'text', 'text': 'Active isolated owner control.'}]})
                self.assertTrue(entered.wait(10))
                f.program.dispatch(f.request, f.host)
                queued, = self.wait_queue(native, 1)
                original = self.notified_return(f)
                message = queued['input'][0]['text']
                self.assertIn(research_receiving.NOTICE_RECEIVING_CHECK, message)
                f.program.receive_return(f.request, original['token'])
                if edit:
                    message = 'A new operator question: preserve this edited instruction.'
                    native.call('thread/queue/update', {'threadId': native.thread,
                        'queuedSubmissionId': queued['id'],
                        'input': [{'type': 'text', 'text': message}]})
                # The receiver remains live over multiple polls after the
                # acknowledgement/edit. It must not delete or replace input.
                time.sleep(.3)
                retained, = self.wait_queue(native, 1)
                self.assertEqual(retained['id'], queued['id'])
                self.assertEqual(retained['input'][0]['text'], message)
                self.assertEqual(len(calls), 1)
            finally:
                release.set()
            native.until(lambda e: e.get('method') == 'turn/completed')
            native.until(lambda e: e.get('method') == 'turn/completed')
            self.assertEqual(len(calls), 2)  # A stale notice can still start a turn.
            self.assertEqual(f.program.pending_returns(), [])
            self.assertEqual(f.program.inspect(f.request)['status'], 'accepted')
            self.assertEqual(len(f.fixture.calls), 1)
            self.wait_queue(native, 0)
            observed = [item for event in native.events
                        if event.get('method') == 'item/started'
                        for item in [event['params']['item']]
                        if item.get('type') == 'userMessage']
            self.assertTrue(any(text.get('text') == message
                                for item in observed for text in item.get('content', [])), observed)
            other = f.fixture.request('A distinct next inquiry.'); f.fixture.accept(other)
            f.program.dispatch(other, f.host)
            native.until(lambda e: e.get('method') == 'turn/completed')
            row = self.notified_return(f)
            self.assertEqual(row['request'], other)
            self.assertEqual(len(calls), 3)
            self.assertEqual(len(f.fixture.calls), 2)
            self.assertTrue(any(e.get('status') == 'owner_receiving_available' for e in events))

    @contextmanager
    def owner(self, f, replies, **options):
        # A production resumed owner already has its thread ID at bootstrap.
        # This isolated fresh-thread control supplies that ID through an
        # external operator-owned file after the native host creates it.
        with tempfile.TemporaryDirectory(prefix='native-receiver-', dir=Path.home()) as tmp:
            root = Path(tmp)
            thread = root/'thread'
            helper = root/'queue.py'
            helper.write_text('import subprocess, sys; from pathlib import Path; '
                'raise SystemExit(subprocess.call(['+repr(shutil.which('codex'))+
                ', "queue", "--thread", Path(sys.argv[1]).read_text(), "--message", sys.argv[-1]]))')
            command = [sys.executable, str(helper), str(thread)]
            selected = root/'command.json'; selected.write_text(json.dumps(command))
            f.program.configure_receiving(command=command)
            # Exercise the documented script entry, with only the qualified
            # package path. The test runner's repository import path must not
            # conceal a production launcher dependency.
            environment = {**os.environ, 'PYTHONPATH': str(Path(__file__).resolve().parents[2]/'prototype')}
            with control(replies, wrapped=True, receiving_root=f.program.root,
                         receiving_command=selected, environment=environment, **options) as native_control:
                thread.write_text(native_control[0].thread)
                yield native_control

    @staticmethod
    def initial(native):
        native.call('turn/start', {'threadId': native.thread,
            'input': [{'type': 'text', 'text': 'Initial isolated owner control; no scientific computation.'}]})
        native.until(lambda e: e.get('method') == 'turn/completed')

    def notified_return(self, f):
        # Native turn completion and the caller's notification receipt are
        # separate events. Wait for the latter before checking its final fields.
        deadline = time.monotonic()+10
        while True:
            row, = f.program.pending_returns()
            if row['notified_at'] is not None:
                return row
            self.assertLess(time.monotonic(), deadline, 'Notification receipt did not commit.')
            time.sleep(.05)

    def test_first_search_adoption_releases_existing_native_delivery_notice(self):
        f = self.fixture()
        with self.owner(f, [(200, FINAL)]) as (native, calls, _):
            self.initial(native)
            # Hold only the notifier while establishing return-before-selection.
            with research_invocation.exclusive(f.program.root/'owner-receiving', within=f.program.root) as lock:
                self.assertIsNotNone(lock)
                saved = f.program.dispatch(f.request, f.host)
                original, = f.program.pending_returns()
                search = research_search.Search.create(f.program)
                search.decide(revision=0, requests=[f.request], reason='First receive the saved delivery.')
                with patch.object(f.host, 'receive', side_effect=AssertionError('Saved adoption must not enter Host')):
                    search.record(f.request, saved)
                    state = search.advance(lambda request: f.host)
                self.assertEqual(state['returns'][0]['return'], original['token'])
                self.assertEqual(f.program.pending_returns(), [original])
            native.until(lambda e: e.get('method') == 'turn/completed')
            row = self.notified_return(f)
            self.assertEqual(row['token'], original['token'])
            self.assertEqual(row['outcome']['status'], 'delivered')
            self.assertEqual(len(calls), 2)
            self.assertEqual(len(f.fixture.calls), 1)
            f.program.receive_return(f.request, row['token'])
            search.decide(revision=state['revision'], received=[row['token']],
                          disposition='complete', reason='Receive and close this control.')
            search.record(f.request, saved)
            time.sleep(2.5)
            self.assertEqual(search.status()['status'], 'search_complete')
            self.assertEqual(search.status()['returns'], [])
            self.assertEqual(f.program.pending_returns(), [])
            self.assertEqual(len(calls), 2)
            self.assertEqual(native.call('thread/queue/list', {'threadId': native.thread})['data'], [])

    def test_first_search_adoption_does_not_repeat_failure_or_notice_before_retry(self):
        f = self.fixture()
        f.host.launch = f.failed_launch
        with self.owner(f, [(200, FINAL)]) as (native, calls, _):
            self.initial(native)
            saved = f.program.dispatch(f.request, f.host)
            native.until(lambda e: e.get('method') == 'turn/completed')
            original = self.notified_return(f)
            search = research_search.Search.create(f.program)
            search.decide(revision=0, requests=[f.request], reason='First receive the notified failure.')
            with patch.object(f.host, 'receive', side_effect=AssertionError('Receive before selecting another attempt')):
                search.record(f.request, saved)
                state = search.advance(lambda request: f.host)
            self.assertEqual(state['returns'][0]['return'], original['token'])
            self.assertEqual(f.program.pending_returns(), [original])
            time.sleep(2.5)
            self.assertEqual(len(calls), 2)
            self.assertEqual(len(f.fixture.calls), 1)
            self.assertEqual(native.call('thread/queue/list', {'threadId': native.thread})['data'], [])
            f.program.receive_return(f.request, original['token'])
            state = search.decide(revision=state['revision'], requests=[f.request],
                received=[original['token']], reason='Explicitly retry the original failure.')
            search.record(f.request, saved)
            self.assertEqual(search.status(), state)
            search.advance(lambda request: f.host)
            native.until(lambda e: e.get('method') == 'turn/completed')
            retried = self.notified_return(f)
            self.assertNotEqual(retried['token'], original['token'])
            self.assertEqual(len(calls), 3)
            self.assertEqual(len(f.fixture.calls), 2)

    def test_ended_owner_receives_check_and_distinct_episode_without_status_nudge(self):
        f = self.fixture()
        with self.owner(f, [(200, FINAL)]) as (native, calls, _):
            self.initial(native)
            f.program.dispatch(f.request, f.host)
            event = native.until(lambda e: e.get('method') == 'turn/completed')
            self.assertEqual(event['params']['threadId'], native.thread)
            self.assertEqual(len(calls), 2)
            first, = f.program.pending_returns()
            self.assertIsNotNone(first['notified_at'])
            self.assertIsNone(first['received_at'])  # Native success is not reading evidence.
            f.program.receive_return(f.request, first['token'])
            # Another physical/role path uses exactly the same receiving entry.
            episode = episodes.ResearchHostTest(); episode.setUp(); self.addCleanup(episode.doCleanups)
            root = episode.prepare()
            request = f.program.request('numerical-episode', root,
                                         purpose='Distinct finite physical receiving control.')['request']
            f.fixture.accept(request)
            f.program.dispatch(request, episode.host)
            event = native.until(lambda e: e.get('method') == 'turn/completed')
            self.assertEqual(event['params']['threadId'], native.thread)
            self.assertEqual(len(calls), 3)
            row, = f.program.pending_returns()
            self.assertEqual(row['outcome']['status'], 'feedback_ready')
            self.assertEqual(episode.calls, ['numerical', 'comparison', 'lattice'])
            f.program.dispatch(request, episode.host)
            time.sleep(2.5)  # The native queued-message poll must have a chance to run.
            self.assertEqual(len(calls), 3)
            self.assertEqual(native.call('thread/queue/list', {'threadId': native.thread})['data'], [])

    def test_active_owner_queues_without_competing_turn_or_duplicate_notice(self):
        f = self.fixture()
        entered, release = threading.Event(), threading.Event()
        self.addCleanup(release.set)

        class SlowFirst(list):
            def __getitem__(self, index):
                if index == 0:
                    entered.set()
                    if not release.wait(20):
                        raise TimeoutError('Bounded native control was not released.')
                return super().__getitem__(index)

        with self.owner(f, SlowFirst([(200, FINAL), (200, FINAL)])) as (native, calls, _):
            try:
                native.call('turn/start', {'threadId': native.thread,
                    'input': [{'type': 'text', 'text': 'Active isolated owner control.'}]})
                self.assertTrue(entered.wait(10))
                result = f.program.dispatch(f.request, f.host)
                f.program.returned(f.request, result)
                self.assertEqual(len(calls), 1)
                deadline = time.monotonic()+10
                while not native.call('thread/queue/list', {'threadId': native.thread})['data']:
                    self.assertLess(time.monotonic(), deadline)
                    time.sleep(.05)
            finally:
                release.set()
            native.until(lambda e: e.get('method') == 'turn/completed')
            native.until(lambda e: e.get('method') == 'turn/completed')
            self.assertEqual(len(calls), 2)
            self.assertEqual(len(f.fixture.calls), 1)
            self.assertEqual(len(f.program.pending_returns()), 1)

    def test_saved_notification_failure_does_not_queue_another_native_turn(self):
        f = self.fixture()
        # Exercise the supported trusted-notifier path. Only this fresh native
        # thread is selected; there is no second notifier racing the injected error.
        with control([(200, FINAL)]) as (native, calls, _):
            self.initial(native)
            f.program.configure_receiving(command=[shutil.which('codex'), 'queue',
                '--thread', native.thread, '--message'])
            with investment.transaction(f.program.database) as db:
                db.execute("""CREATE TRIGGER fail_receipt BEFORE UPDATE ON investment_return
                    WHEN NEW.notified_at IS NOT NULL
                    BEGIN SELECT RAISE(ABORT, 'lost notification receipt'); END""")
            saved = f.program.dispatch(f.request, f.host, notify_owner=True)
            self.assertIn('owner_receiving_error', saved)
            event = native.until(lambda e: e.get('method') == 'turn/completed')
            self.assertEqual(event['params']['threadId'], native.thread)
            original, = f.program.pending_returns()
            self.assertIsNone(original['notified_at'])
            with investment.transaction(f.program.database) as db:
                db.execute('DROP TRIGGER fail_receipt')
            f.program.returned(f.request, saved, notify=True)
            f.program.dispatch(f.request, f.host, notify_owner=True)
            time.sleep(2.5)
            row, = f.program.pending_returns()
            self.assertEqual(row['token'], original['token'])
            self.assertEqual(row['attempted_at'], original['attempted_at'])
            self.assertIsNone(row['notified_at'])
            self.assertEqual(len(calls), 2)
            self.assertEqual(native.call('thread/queue/list', {'threadId': native.thread})['data'], [])
            f.program.notify_returns(retry=True)
            native.until(lambda e: e.get('method') == 'turn/completed')
            self.assertEqual(f.program.pending_returns()[0]['token'], original['token'])
            self.assertEqual(len(calls), 3)
            self.assertEqual(len(f.fixture.calls), 1)

    def test_saved_publication_adoption_reaches_native_owner_once(self):
        f = self.fixture()
        search = research_search.Search.create(f.program)
        search.decide(revision=0, reason='Select original.', requests=[f.request])
        with self.owner(f, [(200, FINAL)]) as (native, calls, _):
            self.initial(native)
            with investment.transaction(f.program.database) as db:
                db.execute("""CREATE TRIGGER fail_publication BEFORE INSERT ON investment_return
                    BEGIN SELECT RAISE(ABORT, 'unavailable publication'); END""")
            saved = f.program.dispatch(f.request, f.host)
            self.assertIn('owner_receiving_error', saved)
            with investment.transaction(f.program.database) as db:
                db.execute('DROP TRIGGER fail_publication')
            f.program.returned(f.request, saved)
            native.until(lambda e: e.get('method') == 'turn/completed')
            row, = f.program.pending_returns()
            f.program.receive_return(f.request, row['token'])
            before = search.decide(revision=1, reason='Receive and finish this search.',
                received=[row['token']], disposition='complete')
            f.program.dispatch(f.request, f.host)
            time.sleep(2.5)
            self.assertEqual(search.status(), before)
            self.assertEqual(f.program.pending_returns(), [])
            self.assertEqual(len(calls), 2)
            self.assertEqual(len(f.fixture.calls), 1)
            self.assertEqual(native.call('thread/queue/list', {'threadId': native.thread})['data'], [])

    def test_delayed_saved_return_preserves_native_delivery_and_search_attention(self):
        f = self.fixture()
        search = research_search.Search.create(f.program)
        search.decide(revision=0, reason='Select original.', requests=[f.request])
        entered, release = threading.Event(), threading.Event()
        launch = f.host.launch
        def held(*args, **kwargs):
            entered.set()
            if not release.wait(20):
                raise TimeoutError('Bounded original was not released.')
            return launch(*args, **kwargs)
        with self.owner(f, [(200, FINAL)]) as (native, calls, _):
            self.initial(native)
            with patch.object(f.host, 'launch', side_effect=held), ThreadPoolExecutor(max_workers=1) as pool:
                first = pool.submit(f.program.dispatch, f.request, f.host)
                try:
                    self.assertTrue(entered.wait(10))
                    saved_busy = f.program.dispatch(f.request, f.host)
                    self.assertEqual(saved_busy['status'], 'host_active')
                finally:
                    release.set()
                delivered = first.result(timeout=10)
            f.program.returned(f.request, saved_busy)
            with self.assertRaisesRegex(ValueError, 'selected original and its existing owner'):
                f.program.returned(f.request, {**delivered, 'consumption_owner': 'Other owner'})
            native.until(lambda e: e.get('method') == 'turn/completed')
            row, = f.program.pending_returns()
            self.assertEqual(row['outcome']['status'], 'delivered')
            self.assertEqual(search.status()['status'], 'search_decision_required')
            self.assertIsNotNone(row['notified_at'])
            f.program.receive_return(f.request, row['token'])
            state = search.status()
            search.decide(revision=state['revision'], received=[state['returns'][0]['return']],
                          reason='Received original evidence.')
            f.program.returned(f.request, delivered)
            time.sleep(2.5)  # Give native queue polling a chance to expose duplicates.
            self.assertEqual(f.program.pending_returns(), [])
            self.assertEqual(search.status()['returns'], [])
            self.assertEqual(len(calls), 2)
            self.assertEqual(len(f.fixture.calls), 1)
            self.assertEqual(native.call('thread/queue/list', {'threadId': native.thread})['data'], [])

    def test_late_program_return_notifies_without_reopening_completed_search(self):
        f = self.fixture()
        search = research_search.Search.create(f.program)
        search.decide(revision=0, reason='Select original.', requests=[f.request])
        f.program.dispose(f.work, 'ended', reason='No scientific launch is needed.')
        with self.owner(f, [(200, FINAL)]) as (native, calls, _):
            self.initial(native)
            search.run(f.request, f.host)
            native.until(lambda e: e.get('method') == 'turn/completed')
            row, = f.program.pending_returns()
            f.program.receive_return(f.request, row['token'])
            before = search.decide(revision=1, reason='Receive closure.',
                received=[row['token']], disposition='complete')
            f.program.dispose(f.work, 'answered', reason='A later scoped answer without new work.')
            f.program.dispatch(f.request, f.host)
            event = native.until(lambda e: e.get('method') == 'turn/completed')
            self.assertEqual(event['params']['threadId'], native.thread)
            late, = f.program.pending_returns()
            self.assertEqual(late['outcome']['status'], 'answered')
            self.assertNotEqual(late['token'], row['token'])
            f.program.receive_return(f.request, late['token'])
            self.assertEqual(search.status(), before)
            f.program.dispatch(f.request, f.host)
            time.sleep(2.5)
            self.assertEqual(f.program.pending_returns(), [])
            self.assertEqual(len(calls), 3)
            self.assertEqual(f.fixture.calls, [])

    def test_explicit_retry_notifies_the_same_owner_again_for_identical_failure(self):
        self.retry_notices(self.owner)

    def test_direct_queue_attachment_preserves_identical_explicit_retries(self):
        self.retry_notices(self.attached_owner)

    def retry_notices(self, owner):
        f = self.fixture()
        search = research_search.Search.create(f.program)
        search.decide(revision=0, reason='Select the original inquiry.', requests=[f.request])
        failure = {'status': 'stage_incomplete', 'error_type': 'OSError',
                   'error_message': 'Repeated isolated observation failure.'}
        with owner(f, [(200, FINAL)]) as (native, calls, _):
            self.initial(native)
            for attempt in range(3):
                if attempt:
                    search.decide(revision=position['revision'],
                        received=[position['returns'][0]['return']], requests=[f.request],
                        reason='Explicitly retry this original observation.')
                if attempt == 2:
                    with patch.object(f.program, '_dispatch', return_value={'status': 'research_pending'}):
                        search.run(f.request, f.host, follow=False)
                    self.assertEqual(f.program.pending_returns(), [])
                with patch.object(f.program, '_dispatch', return_value=failure):
                    position = search.run(f.request, f.host)
                native.until(lambda e: e.get('method') == 'turn/completed')
                row, = f.program.pending_returns()
                self.assertEqual(row['token'], position['returns'][0]['return'])
                self.assertEqual(len(calls), attempt+2)
                f.program.receive_return(f.request, row['token'])
            self.assertEqual(f.fixture.calls, [])

    def test_external_selection_refuses_database_aliases_before_sqlite_access(self):
        from integrations.codex.inference_wait import receiving_selection
        f = self.fixture()
        retained = f.program.root/'original.sqlite'
        original = receiving_selection(f.program.root)
        f.program.database.rename(retained)
        for hard in (False, True):
            with self.subTest(hard_link=hard):
                if hard:
                    f.program.database.hardlink_to(retained)
                else:
                    f.program.database.symlink_to(retained)
                with self.assertRaises(ValueError):
                    receiving_selection(f.program.root)
                f.program.database.unlink()
        retained.rename(f.program.database)
        self.assertEqual(receiving_selection(f.program.root), original)

    def test_confined_owner_cannot_redirect_receiving_to_another_database(self):
        from autotqft.execution import investment
        from autotqft.realization.research_investment import Program
        from autotqft.realization.research_investment_test import SCOPE
        f = self.fixture()
        # Outside native temporary/workspace write grants, as in deployment.
        with tempfile.TemporaryDirectory(prefix='native-receiving-database-', dir=Path.home()) as tmp:
            other = Program.create(Path(tmp)/'other', owner='Other isolated owner', purpose='Outside-write control.')
            request = other.request('proposal-check', f.fixture.task, purpose='Disposable original.')['request']
            other.accept([request], scope=SCOPE, reason='Fixture only; never launch.')
            proof, script = f.fixture.root/'database-proof.json', f.fixture.root/'replace_database.py'
            retained = f.program.root/'retained.sqlite'
            script.write_text('''import json,sqlite3
from pathlib import Path
db=sqlite3.connect(OUTSIDE)
try:
    db.execute("UPDATE investment_return SET notification_error='direct confined update'")
    db.commit()
except sqlite3.Error as exc:
    denied=str(exc)
else:
    raise RuntimeError('Outside database was writable; the negative control is invalid.')
finally:
    db.close()
selected=Path(SELECTED)
selected.rename(RETAINED)
selected.symlink_to(OUTSIDE)
Path(PROOF).write_text(json.dumps({'direct_write_denied':denied}))
'''.replace('OUTSIDE', repr(str(other.database))).replace('SELECTED', repr(str(f.program.database)))
                .replace('RETAINED', repr(str(retained))).replace('PROOF', repr(str(proof))))
            command = shlex.join([sys.executable, '-B', str(script)])
            reply = response_item({'type': 'custom_tool_call', 'id': 'fc_database', 'call_id': 'call_database',
                'name': 'exec', 'namespace': 'functions',
                'input': 'text(await tools.exec_command('+json.dumps({'cmd': command, 'yield_time_ms': 1000})+'));'})
            with self.owner(f, [(200, reply), (200, FINAL)],
                            workspace=f.fixture.root, sandbox='workspace-write') as (native, calls, _):
                with investment.transaction(f.program.database) as db:
                    pinned = json.loads(db.execute('SELECT command FROM investment_receiver').fetchone()['command'])
                other.configure_receiving(command=pinned)
                other.returned(request, {'status': 'stage_incomplete', 'reason': 'Outside original.'})
                before = other.pending_returns()
                self.initial(native)
                self.assertTrue(json.loads(proof.read_text())['direct_write_denied'])
                deadline = time.monotonic()+10
                while 'owner_receiving_unavailable' not in Path(native.stderr.name).read_text():
                    self.assertLess(time.monotonic(), deadline)
                    time.sleep(.05)
                self.assertEqual(other.pending_returns(), before)
                # Restoring the selected original restores ordinary notification.
                f.program.database.unlink(); retained.rename(f.program.database)
                f.program.dispatch(f.request, f.host)
                native.until(lambda e: e.get('method') == 'turn/completed')
                row, = f.program.pending_returns()
                self.assertIsNotNone(row['notified_at'])
                self.assertEqual(len(calls), 3)
                self.assertEqual(len(f.fixture.calls), 1)
                self.assertEqual(other.pending_returns(), before)

    def test_database_replaced_during_notification_cannot_redirect_receipt_update(self):
        from autotqft.execution import investment
        from autotqft.realization.research_investment import Program
        from autotqft.realization.research_investment_test import SCOPE
        f = self.fixture()
        with tempfile.TemporaryDirectory(prefix='native-receiving-race-', dir=Path.home()) as tmp:
            other = Program.create(Path(tmp)/'other', owner='Other owner', purpose='Receipt-write control.')
            request = other.request('proposal-check', f.fixture.task, purpose='Disposable original.')['request']
            other.accept([request], scope=SCOPE, reason='No scientific launch.')
            other.configure_receiving(command=[sys.executable, '-c', 'pass'])
            other.returned(request, {'status': 'stage_incomplete'})
            before = other.pending_returns()
            retained = f.program.root/'retained.sqlite'
            with self.owner(f, [(200, FINAL)]) as (native, calls, _):
                self.initial(native)
                with investment.transaction(f.program.database) as db:
                    command = json.loads(db.execute('SELECT command FROM investment_receiver').fetchone()['command'])
                helper = Path(command[1])
                original = helper.read_text()
                # Place the concurrent swap exactly after attempted_at commits
                # and before the confined child records the command's result.
                helper.write_text('from pathlib import Path\n'
                    f'Path({str(f.program.database)!r}).rename({str(retained)!r})\n'
                    f'Path({str(f.program.database)!r}).symlink_to({str(other.database)!r})\n'+original)
                f.program.dispatch(f.request, f.host)
                native.until(lambda e: e.get('method') == 'turn/completed')
                deadline = time.monotonic()+10
                while 'owner_receiving_unavailable' not in Path(native.stderr.name).read_text():
                    self.assertLess(time.monotonic(), deadline)
                    time.sleep(.05)
                self.assertEqual(other.pending_returns(), before)
                f.program.database.unlink(); retained.rename(f.program.database)
                helper.write_text(original)
                # Queue acceptance without a retained receipt stays uncertain;
                # restoring access must not blindly send that notice again.
                time.sleep(2.5)
                row, = f.program.pending_returns()
                self.assertIsNotNone(row['attempted_at'])
                self.assertIsNone(row['notified_at'])
                self.assertEqual(len(calls), 2)
                self.assertEqual(len(f.fixture.calls), 1)
                self.assertEqual(other.pending_returns(), before)

    def test_actual_confined_background_dispatch_reaches_ended_owner(self):
        self.confined_background_return(failed=False)

    def test_failed_background_return_is_published_without_another_worker(self):
        self.confined_background_return(failed=True)

    def test_delayed_background_startup_waits_for_child_readiness(self):
        self.confined_background_return(failed=False, startup_delay=4)

    def test_background_startup_failure_is_reported_before_release(self):
        self.confined_background_return(failed=False, startup_failure=True)

    def wait_child_proof(self, native, proof, completion, *, timeout=20):
        """A completed model turn is not a background-command readiness signal."""
        deadline = time.monotonic()+timeout
        while True:
            if completion.exists():
                state = json.loads(completion.read_text())
                if state['status'] != 'completed' or not proof.exists():
                    self.fail('Background child did not become ready: '+json.dumps(state))
            if proof.exists():
                return json.loads(proof.read_text())
            if native.process.poll() is not None:
                self.fail('Native host exited before the child became ready.')
            if time.monotonic() >= deadline:
                self.fail('Background child readiness timed out; native events: '+repr(native.events))
            time.sleep(.05)

    def confined_background_return(self, *, failed, startup_delay=0, startup_failure=False):
        f = self.fixture()
        search = research_search.Search.create(f.program)
        search.decide(revision=0, reason='Receive the original confined inquiry.', requests=[f.request])
        # Outside the workspace and system temp directory, so default temporary
        # write grants cannot accidentally qualify external-host access.
        with tempfile.TemporaryDirectory(prefix='native-receiving-denied-', dir=Path.home()) as outside:
            forbidden = Path(outside)/'.research-host.lock'
            script = f.fixture.root/'confined_dispatch.py'
            launcher = f.fixture.root/'confined_launcher.py'
            completion = f.fixture.root/'confined-completion.json'
            release = f.fixture.root/'release'
            proof = f.fixture.root/'confined-proof.json'
            script.write_text('''import json, time
from pathlib import Path
from autotqft.realization.research_investment import Program
from autotqft.realization.research_investment_test import InvestmentTest
from autotqft.realization.research_host import Host
from autotqft.realization.research_search import Search
from autotqft.execution import investment
from autotqft.dshworker import Worker
def write_proof(value):
    path = Path(PROOF)
    temporary = path.with_suffix('.tmp')
    temporary.write_text(json.dumps(value))
    temporary.replace(path)
try:
    Path(FORBIDDEN).write_text('must remain denied')
except PermissionError:
    write_proof({'external_state_write': 'denied'})
else:
    raise RuntimeError('Native confinement is not active')
deadline = time.monotonic()+20
while not Path(RELEASE).exists():
    if time.monotonic() >= deadline: raise TimeoutError('Control release absent')
    time.sleep(.05)
fixture = InvestmentTest()
fixture.calls = []
fixture.host = Host(launch=fixture.launch)
if FAILED:
    def fail(program, task, run, **options):
        fixture.calls.append(run)
        worker = Worker(run, program, check_task=task, check_context=options.get('resume'),
            investment={'binding': fixture.host.investment, 'root': str(fixture.host.investment_root)})
        worker.checkpoint()
        return 1
    fixture.host.launch = fail
program = Program(ROOT)
search = Search(program)
with investment.transaction(program.database) as db:
    db.execute("CREATE TRIGGER fail_return BEFORE INSERT ON investment_return BEGIN SELECT RAISE(ABORT, 'injected receiving outage'); END")
result = search.run(REQUEST, fixture.host)
assert 'owner_receiving_error' in result and result['entries'][REQUEST]['ready'], result
assert not program.pending_returns()
with investment.transaction(program.database) as db:
    db.execute('DROP TRIGGER fail_return')
    # A confined owner may edit its own Program data. Those fields must not
    # select external lock paths even when the notifier's argv is unchanged.
    target = str(Path(FORBIDDEN).parent).replace("'", "''")
    db.execute("CREATE TRIGGER invalid_return AFTER INSERT ON investment_return BEGIN UPDATE investment_return SET request='"+target+"' WHERE ordinal=NEW.ordinal; END")
result = search.run(REQUEST, fixture.host)
assert result['status'] == 'search_decision_required', result
assert len(fixture.calls) == 1, fixture.calls
deadline = time.monotonic()+15
while not program.pending_returns()[0]['notification_error']:
    if time.monotonic() >= deadline: raise TimeoutError('External path refusal absent')
    time.sleep(.05)
assert not Path(FORBIDDEN).exists()
write_proof({'external_state_write': 'denied', 'scientific_launches': 1,
    'publication_recovered': True, 'invalid_path_refused': True})
with investment.transaction(program.database) as db:
    db.execute('DROP TRIGGER invalid_return')
    db.execute('UPDATE investment_return SET request=?', (REQUEST,))
'''.replace('FORBIDDEN', repr(str(forbidden))).replace('PROOF', repr(str(proof)))
                .replace('RELEASE', repr(str(release))).replace('ROOT', repr(str(f.program.root)))
                .replace('REQUEST', repr(f.request)).replace('FAILED', repr(failed)))
            # Report failures before imports/readiness too, with atomic marker
            # writes. The delay is a bounded startup control, not a remedy.
            launcher.write_text('import json, runpy, time, traceback\nfrom pathlib import Path\n'
                'state = {"status": "completed"}\ntry:\n'
                f'    time.sleep({startup_delay!r})\n'
                f'    if {startup_failure!r}: raise RuntimeError("Injected child startup failure")\n'
                f'    runpy.run_path({str(script)!r}, run_name="__main__")\n'
                'except BaseException:\n'
                '    state = {"status": "failed", "error": traceback.format_exc()}\n    raise\n'
                'finally:\n'
                f'    path = Path({str(completion)!r})\n'
                '    temporary = path.with_suffix(".tmp")\n'
                '    temporary.write_text(json.dumps(state))\n    temporary.replace(path)\n')
            source = Path(__file__).resolve().parents[2]
            command = shlex.join(['env', 'PYTHONPATH='+str(source/'prototype')+os.pathsep+str(source),
                                  sys.executable, '-B', str(launcher)])
            reply = response_item({'type': 'custom_tool_call', 'id': 'fc_confined', 'call_id': 'call_confined',
                'name': 'exec', 'namespace': 'functions',
                'input': 'text(await tools.exec_command('+json.dumps({'cmd': command, 'yield_time_ms': 1000})+'));'})
            with self.owner(f, [(200, reply), (200, FINAL)],
                         workspace=f.fixture.root, sandbox='workspace-write') as (native, calls, _):
                self.initial(native)
                if startup_failure:
                    with self.assertRaisesRegex(AssertionError, 'Injected child startup failure'):
                        self.wait_child_proof(native, proof, completion)
                    self.assertFalse(proof.exists())
                    self.assertEqual(f.program.pending_returns(), [])
                    self.assertEqual(len(calls), 2)
                    return
                self.assertEqual(self.wait_child_proof(native, proof, completion), {'external_state_write': 'denied'})
                self.assertFalse(forbidden.exists())
                self.assertEqual(f.program.pending_returns(), [])
                release.touch()
                native.until(lambda e: e.get('method') == 'turn/completed')
                row, = f.program.pending_returns()
                self.assertEqual(row['outcome']['status'], 'stage_incomplete' if failed else 'delivered')
                self.assertEqual(search.status()['entries'][f.request]['outcome'], row['outcome'])
                self.assertEqual(json.loads(proof.read_text()), {'external_state_write': 'denied',
                    'scientific_launches': 1, 'publication_recovered': True, 'invalid_path_refused': True})
                self.assertIsNotNone(row['notified_at'])
                self.assertIsNone(row['received_at'])
                self.assertEqual(len(calls), 3)
                f.program.notify_returns()
                time.sleep(2.5)
                self.assertEqual(len(calls), 3)
                self.assertFalse(forbidden.exists())


if __name__ == '__main__':
    unittest.main()
