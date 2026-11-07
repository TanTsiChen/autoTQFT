"""Opt-in original Program -> installed native owner receiving controls.

Only fresh isolated threads are touched. The native CLI is unmodified, while
model replies and scientific roles are scripted; this is not scientific yield
or real-agent decision qualification.
"""
import os
import shutil
import threading
import time
import unittest

from integrations.codex.native_wait_test import control, FINAL
from autotqft.realization import research_receiving_test as receiving
from autotqft.realization import research_host_test as episodes


@unittest.skipUnless(os.environ.get('AUTOTQFT_NATIVE_CONTROL') == '1' and shutil.which('codex'),
                     'Opt in to installed native-host controls.')
class NativeReceivingTest(unittest.TestCase):
    def fixture(self):
        f = receiving.ReceivingTest(); f.setUp(); self.addCleanup(f.doCleanups)
        return f

    @staticmethod
    def configure(program, thread):
        # No --resume: queue in this already owned native runtime, without
        # loading another owner instance or changing model/account settings.
        program.configure_receiving(command=[shutil.which('codex'), 'queue',
                                             '--thread', thread, '--message'])

    @staticmethod
    def initial(native):
        native.call('turn/start', {'threadId': native.thread,
            'input': [{'type': 'text', 'text': 'Initial isolated owner control; no scientific computation.'}]})
        native.until(lambda e: e.get('method') == 'turn/completed')

    def test_ended_owner_receives_check_and_distinct_episode_without_status_nudge(self):
        f = self.fixture()
        with control([(200, FINAL)]) as (native, calls, _):
            self.initial(native)
            self.configure(f.program, native.thread)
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

        with control(SlowFirst([(200, FINAL), (200, FINAL)])) as (native, calls, _):
            try:
                native.call('turn/start', {'threadId': native.thread,
                    'input': [{'type': 'text', 'text': 'Active isolated owner control.'}]})
                self.assertTrue(entered.wait(10))
                self.configure(f.program, native.thread)
                result = f.program.dispatch(f.request, f.host)
                f.program.returned(f.request, result)
                self.assertEqual(len(calls), 1)
                self.assertEqual(len(native.call('thread/queue/list', {'threadId': native.thread})['data']), 1)
            finally:
                release.set()
            native.until(lambda e: e.get('method') == 'turn/completed')
            native.until(lambda e: e.get('method') == 'turn/completed')
            self.assertEqual(len(calls), 2)
            self.assertEqual(len(f.fixture.calls), 1)
            self.assertEqual(len(f.program.pending_returns()), 1)


if __name__ == '__main__':
    unittest.main()
