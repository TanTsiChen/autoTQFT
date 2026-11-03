"""Real-process continuation compositions; no scripted physical acceptance."""

import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

from autotqft.execution import local
from autotqft.realization import research_invocation as invocation


class InvocationTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.science = self.root / 'science'
        self.science.mkdir()
        self.pool = local.configure(self.root / 'pool', memory_bytes=128*1024**2, threads=1)

    def submit(self, name, code):
        job = local.submit(self.pool, name, [sys.executable, '-c', code],
                           cwd=self.science, memory_bytes=64*1024**2, threads=1)
        def cleanup():
            if local.inspect(job)['status'] not in local.TERMINAL:
                local.stop(job, force=True)
            for _ in range(100):
                if local.inspect(job)['status'] in local.TERMINAL:
                    break
                time.sleep(.02)
        self.addCleanup(cleanup)
        return job

    def test_quiet_running_and_failed_commands_receive_review_without_resubmission(self):
        for name, code, expected in [('quiet', "import time;time.sleep(.5);print('done')", 'completed'),
                                     ('failure', "raise RuntimeError('compute failure')", 'failed')]:
            with self.subTest(command=name):
                job = self.submit(name, code)
                calls = []
                def step():
                    facts = local.inspect(job)
                    calls.append(facts['status'])
                    if facts['status'] not in local.TERMINAL:
                        return {'status': 'research_pending', 'review_at': time.time()+.04,
                                'reason': 'Review the original command even without new output.'}
                    return {'status': 'delivered', 'execution': facts['status']}
                result = invocation.supervise(step, self.root / (name+'.json'))
                self.assertEqual(result['execution'], expected)
                self.assertGreater(len(calls), 1)
                self.assertEqual(len(list((self.pool / 'jobs').glob(name))), 1)

    def test_no_submitted_job_still_has_a_next_caller_after_capacity_frees(self):
        occupying = self.submit('occupying', 'import time;time.sleep(.5)')
        visits = []
        def step():
            visits.append(time.monotonic())
            if local.inspect(occupying)['status'] not in local.TERMINAL:
                self.assertFalse((self.pool / 'jobs/next').exists())
                return {'status': 'research_pending', 'review_at': time.time()+.04,
                        'reason': 'No next job has been submitted; review availability.'}
            job = self.submit('next', "from pathlib import Path;Path('observed').write_text('once')")
            return {'status': 'delivered', 'job': str(job)}
        result = invocation.supervise(step, self.root / 'waiting.json')
        self.assertGreater(len(visits), 1)
        self.assertEqual(Path(result['job']).name, 'next')

    def test_manual_return_and_restart_preserve_review_time(self):
        deadline = time.time()+.15
        state = self.root / 'continuation.json'
        result = invocation.supervise(lambda: {'status': 'research_pending', 'review_at': deadline},
                                      state, follow=False)
        self.assertEqual(result['review_at'], deadline)
        visits = []
        def step():
            visits.append(time.time())
            return {'status': 'delivered'}
        self.assertEqual(invocation.supervise(step, state)['status'], 'delivered')
        self.assertGreaterEqual(visits[0], deadline)

    def test_allocation_expiry_and_renewal_preserve_provider_wait_and_retry_count(self):
        clock, visits = [10.0], []
        state = self.root/'allocated.json'
        def step():
            visits.append(clock[0])
            return {'status': 'research_pending', 'host': 'original', 'stage': 'numerical',
                    'review_at': clock[0]+100, 'retry_delay_seconds': 100,
                    'failure': {'retryable': True}}
        def sleep(seconds): clock[0] += seconds
        with patch.object(invocation.time, 'time', side_effect=lambda: clock[0]), \
             patch.object(invocation.time, 'sleep', side_effect=sleep):
            expired = invocation.supervise(step, state, admit_before=20)
            self.assertEqual(expired['status'], 'research_allocation_expired')
            self.assertEqual(visits, [10])
            self.assertEqual(clock[0], 20)
            self.assertEqual(expired['pending']['review_at'], 110)
            self.assertEqual(expired['pending']['inference_retry']['failures'], 1)
            # Re-entry and renewal do not reset or shorten Retry-After.
            self.assertEqual(invocation.supervise(step, state, admit_before=20), expired)
            second = invocation.supervise(step, state, admit_before=120)
            self.assertEqual(visits, [10, 110])
            self.assertEqual(second['pending']['inference_retry']['failures'], 2)
            self.assertEqual(second['pending']['inference_retry']['first_failed_at'], 10)
            self.assertEqual(second['pending']['review_at'], 310)

    def test_expiry_receives_one_existing_work_review_without_automatic_followup(self):
        clock, visits = [10.0], []
        state = self.root/'scientific-pause.json'
        def step():
            visits.append(clock[0])
            return {'status': 'research_pending', 'review_at': 1000,
                    'reason': 'Original calculation remains running; no delivery yet.'}
        def sleep(seconds): clock[0] += seconds
        with patch.object(invocation.time, 'time', side_effect=lambda: clock[0]), \
             patch.object(invocation.time, 'sleep', side_effect=sleep):
            result = invocation.supervise(step, state, admit_before=20)
        self.assertEqual(result['status'], 'research_allocation_expired')
        self.assertEqual(visits, [10, 20])
        self.assertEqual(result['pending']['review_at'], 1000)

    def test_access_failure_is_not_an_agent_selected_research_pause(self):
        run = self.root/'access'; run.mkdir()
        failure = {'operation': 'run', 'error': 'Lost submission reply', 'observed_at': 1000}
        (run/'access-failure.json').write_text(json.dumps(failure))
        # Even a concurrent long scientific pause cannot hide lost access.
        (run/'pending.json').write_text(json.dumps({'reason': 'Later review', 'review_at': 8200}))
        with patch.object(invocation.time, 'time', return_value=1000):
            outcome = invocation.returned(run, 0, review_seconds=7200)
        self.assertEqual(outcome['wait_for'], 'remote_access')
        self.assertEqual(outcome['review_at'], 1030)
        self.assertEqual(outcome['control_error'], failure)
        self.assertEqual(invocation.returned(run, 0, delivered=True)['status'], 'delivered')
        self.assertEqual(invocation.returned(run, 130)['status'], 'host_interrupted')

    def test_distinct_review_intervals_survive_a_real_caller_restart(self):
        state = self.root/'continuation.json'
        visits = self.root/'visits.jsonl'
        script = """
import json, pathlib, sys, time
from autotqft.realization.research_invocation import supervise
state, visits = map(pathlib.Path, sys.argv[1:])
count = len(visits.read_text().splitlines()) if visits.exists() else 0
def step():
    global count
    now = time.time()
    delay = [.03, .17][count] if count < 2 else None
    with visits.open('a') as stream:
        stream.write(json.dumps({'at': now, 'delay': delay})+'\\n')
    count += 1
    return ({'status': 'research_pending', 'review_at': now+delay, 'reason': 'Review original output'}
            if delay is not None else {'status': 'delivered'})
supervise(step, state, follow=count > 0)
"""
        # First process leaves its pending record. A different caller resumes
        # before that time and then follows the next, different requested time.
        subprocess.run([sys.executable, '-c', script, str(state), str(visits)], check=True, timeout=5)
        self.assertEqual(json.loads(state.read_text())['status'], 'research_pending')
        subprocess.run([sys.executable, '-c', script, str(state), str(visits)], check=True, timeout=5)
        rows = [json.loads(line) for line in visits.read_text().splitlines()]
        self.assertEqual(len(rows), 3)
        for previous, current in zip(rows, rows[1:]):
            self.assertGreaterEqual(current['at'], previous['at']+previous['delay'])
        self.assertEqual(json.loads(state.read_text())['status'], 'delivered')

    def test_overdue_review_runs_without_waiting_for_new_output(self):
        state = self.root/'overdue.json'
        state.write_text(json.dumps({'status': 'research_pending', 'review_at': time.time()-60}))
        with patch.object(invocation.time, 'sleep', side_effect=AssertionError('Already due')):
            result = invocation.supervise(lambda: {'status': 'delivered'}, state)
        self.assertEqual(result['status'], 'delivered')

    def test_observation_deadlines_do_not_move_scientific_review_or_provider_backoff(self):
        for retry in (False, True):
            with self.subTest(retry=retry):
                state = self.root/'observing.json'
                first = {'status': 'research_pending', 'stage': 'numerical',
                         'review_at': 110., 'observe_at': 20.}
                if retry:
                    first['inference_retry'] = {'failures': 2, 'first_failed_at': 0., 'backoff_seconds': 100.}
                state.write_text(json.dumps(first))
                clock, visits = [10.], []
                def sleep(seconds): clock[0] += seconds
                def step():
                    visits.append(clock[0])
                    if clock[0] < 110:
                        return {'status': 'research_pending', 'stage': 'numerical',
                                'review_at': 110., 'observe_at': clock[0]+30,
                                'inference_attempted': False}
                    return {'status': 'delivered'}
                with patch.object(invocation.time, 'time', side_effect=lambda: clock[0]), \
                     patch.object(invocation.time, 'sleep', side_effect=sleep):
                    self.assertEqual(invocation.supervise(step, state)['status'], 'delivered')
                self.assertEqual(visits, [110.] if retry else [20., 50., 80., 110.])

    def test_selected_review_jobs_survive_return_and_malformed_selection_is_diagnostic(self):
        run = self.root/'selected'; run.mkdir()
        pending = run/'pending.json'
        for jobs in (['original'], [], 'original', [None], ['../outside']):
            with self.subTest(jobs=jobs):
                pending.write_text(json.dumps({'reason': 'Review original work', 'review_at': time.time()+100,
                                               'review_jobs': jobs}))
                raw = pending.read_bytes()
                result = invocation.returned(run, 0)
                if jobs == ['original']:
                    self.assertEqual(result['review_jobs'], jobs)
                    self.assertLess(result['observe_at'], result['review_at'])
                elif jobs == []:
                    self.assertNotIn('observe_at', result)
                else:
                    self.assertIn('attention_error', result)
                self.assertEqual(pending.read_bytes(), raw)

    def test_suspended_controller_rechecks_absolute_deadline_after_wake(self):
        state = self.root/'suspended.json'
        state.write_text(json.dumps({'status': 'research_pending', 'review_at': 1600.}))
        clock, sleeps, visits = [1000.], [], []
        def sleep(seconds):
            sleeps.append(seconds)
            # The relative timer runs only while awake; wall time additionally
            # advances through one hour of system suspend during its first wait.
            clock[0] += seconds + (3600. if len(sleeps) == 1 else 0.)
        def step():
            visits.append(clock[0])
            return {'status': 'delivered'}
        with patch.object(invocation.time, 'time', side_effect=lambda: clock[0]), \
                patch.object(invocation.time, 'sleep', side_effect=sleep):
            result = invocation.supervise(step, state)
        self.assertEqual(result['status'], 'delivered')
        self.assertEqual(len(visits), 1)
        self.assertLessEqual(visits[0] - 4600., 30.)
        self.assertEqual(len(sleeps), 1)

    def test_backward_clock_change_does_not_review_before_saved_deadline(self):
        state = self.root/'clock-adjusted.json'
        state.write_text(json.dumps({'status': 'research_pending', 'review_at': 1060.}))
        clock, sleeps, visits = [1000.], [], []
        def sleep(seconds):
            sleeps.append(seconds)
            clock[0] += seconds - (120. if len(sleeps) == 1 else 0.)
        def step():
            visits.append(clock[0])
            return {'status': 'delivered'}
        with patch.object(invocation.time, 'time', side_effect=lambda: clock[0]), \
                patch.object(invocation.time, 'sleep', side_effect=sleep):
            result = invocation.supervise(step, state)
        self.assertEqual(result['status'], 'delivered')
        self.assertEqual(visits, [1060.])
        self.assertGreater(len(sleeps), 1)

    def test_callback_failure_replaces_stale_pending_without_stopping_original_job(self):
        job = self.submit('surviving-review', "import time;time.sleep(.15);print('original completed')")
        path = self.root/'continuation.json'
        path.write_text(json.dumps({'status': 'research_pending', 'review_at': time.time()-1}))
        def step():
            raise ValueError('Invalid retained delivery; do not accept it.')
        with self.assertRaisesRegex(ValueError, 'Invalid retained delivery'):
            invocation.supervise(step, path)
        saved = json.loads(path.read_text())
        self.assertEqual(saved['status'], 'stage_incomplete')
        self.assertEqual(saved['error_type'], 'ValueError')
        self.assertIn('Invalid retained delivery', saved['error_message'])
        self.assertNotIn('review_at', saved)
        deadline = time.monotonic()+5
        while local.inspect(job)['status'] not in local.TERMINAL and time.monotonic() < deadline:
            time.sleep(.02)
        self.assertEqual(local.inspect(job)['status'], 'completed')
        self.assertEqual(len(list((self.pool/'jobs').iterdir())), 1)

    def test_real_process_diagnostics_survive_without_command_or_stdout(self):
        path = self.root/'failed-preparation.json'
        command = [sys.executable, '-c',
            "import sys;print('stdout-not-for-diagnostics');"
            "sys.stderr.write('x'*5000+'staging destination is read-only');sys.exit(17)",
            'private-command-argument']
        with self.assertRaises(subprocess.CalledProcessError) as caught:
            invocation.supervise(lambda: subprocess.run(command, capture_output=True, check=True), path)
        self.assertEqual(caught.exception.returncode, 17)
        saved = json.loads(path.read_bytes())
        self.assertEqual(saved['status'], 'stage_incomplete')
        self.assertEqual(saved['exit_code'], 17)
        self.assertTrue(saved['error_message'].endswith('staging destination is read-only'))
        self.assertLessEqual(len(saved['error_message']), 4000)
        self.assertNotIn('private-command-argument', path.read_text())
        self.assertNotIn('stdout-not-for-diagnostics', path.read_text())
        self.assertNotIn('review_at', saved)

    def test_launch_and_delivery_failures_keep_distinct_diagnostics(self):
        run = self.root/'unstarted'; run.mkdir()
        def launch():
            raise FileNotFoundError(2, 'Selected interpreter is unavailable', '/private/runtime/python')
        def read():
            raise ValueError('Original report binding changed.')
        delivery, outcome = invocation.invoke(run, launch, read, .01)
        self.assertIsNone(delivery)
        self.assertEqual(outcome['status'], 'stage_incomplete')
        self.assertEqual(outcome['launch_error_type'], 'FileNotFoundError')
        self.assertEqual(outcome['launch_error_message'], 'Selected interpreter is unavailable')
        self.assertEqual(outcome['launch_errno'], 2)
        self.assertEqual(outcome['error_message'], 'Original report binding changed.')
        self.assertNotIn('/private/runtime/python', json.dumps(outcome))

    def test_explicit_process_interruption_does_not_depend_on_readable_terminal_metadata(self):
        run = self.root/'broken-terminal'; run.mkdir()
        (run/'turn.json').write_text('{')
        for code in (130, 143, -signal.SIGTERM):
            with self.subTest(code=code):
                self.assertEqual(invocation.returned(run, code, delivered=True)['status'], 'host_interrupted')

    def test_terminal_cause_not_historical_words_decides_recovery(self):
        run = self.root / 'run'
        run.mkdir()
        (run / 'history.txt').write_text('Earlier research discussed a network and credit.')
        for code in (2, 17, -signal.SIGTERM, 143):
            result = invocation.returned(run, code, .02)
            self.assertNotEqual(result['status'], 'research_pending')
        for kind, retryable, expected in [('TRANSPORT', True, 'research_pending'),
                                          ('AUTH', False, 'host_unavailable'),
                                          ('QUOTA', False, 'host_unavailable')]:
            (run / 'turn.json').write_text(json.dumps({'kind': 'error', 'code': kind,
                'retryable': retryable, 'retry_after_ms': 80}))
            before = time.time()
            result = invocation.returned(run, 1, .02)
            self.assertEqual(result['status'], expected)
            if retryable:
                self.assertGreaterEqual(result['review_at'], before+.08)
        (run / 'turn.json').write_text('{"kind":"error","code":"TRANSPORT","retryable":true}')
        self.assertEqual(invocation.returned(run, -signal.SIGTERM)['status'], 'host_interrupted')

    def test_normal_return_does_not_deliver_and_transient_failure_reenters(self):
        run = self.root / 'run'
        run.mkdir()
        calls = []
        def step():
            calls.append(1)
            if len(calls) == 1:
                return invocation.returned(run, 0, .01)
            if len(calls) == 2:
                (run / 'turn.json').write_text('{"kind":"error","code":"TRANSPORT","retryable":true}')
                return invocation.returned(run, 1, .01)
            (run / 'delivered.json').write_text('{"file":"assessment.md"}')
            _, outcome = invocation.invoke(run, lambda: 0,
                lambda: json.loads((run / 'delivered.json').read_bytes()), .01)
            return outcome
        self.assertEqual(invocation.supervise(step, self.root/'resume.json')['status'], 'delivered')
        self.assertEqual(len(calls), 3)

    def test_repeated_failures_wait_longer_across_restarts_and_one_step_calls(self):
        state = self.root/'backoff.json'
        clock = [1000.0]
        calls = []
        def step():
            run = self.root/('failure-%d' % len(calls)); run.mkdir()
            calls.append(clock[0])
            (run/'turn.json').write_text(json.dumps(
                {'kind': 'error', 'code': 'SERVER', 'status': 503, 'retryable': True}))
            return invocation.returned(run, 1, 2)
        with patch.object(invocation.time, 'time', side_effect=lambda: clock[0]):
            for count, delay in enumerate([2, 4, 4], 1):
                result = invocation.supervise(step, state, follow=False, max_retry_seconds=4)
                self.assertEqual(result['inference_retry']['failures'], count)
                self.assertEqual(result['review_at'], clock[0]+delay)
                before = state.read_bytes()
                self.assertEqual(invocation.supervise(step, state, follow=False), result)
                self.assertEqual(invocation.supervise(step, state, follow=False,
                                                       retry_inference=True), result)
                self.assertEqual(len(calls), count)
                self.assertEqual(state.read_bytes(), before)
                clock[0] = result['review_at']
        self.assertEqual(calls, [1000, 1002, 1006])

    def test_access_waits_preserve_retries_across_restarts(self):
        state = self.root/'access-backoff.json'
        clock, calls = [1000.0], []
        def fail():
            calls.append(clock[0])
            return {'status': 'research_pending', 'stage': 'numerical',
                    'failure': {'retryable': True}, 'retry_delay_seconds': 2,
                    'review_at': clock[0]+2}
        def wait():
            return {'status': 'research_pending', 'stage': 'numerical',
                    'inference_attempted': False, 'review_at': clock[0]+1}
        with patch.object(invocation.time, 'time', side_effect=lambda: clock[0]):
            for count in (1, 2):
                result = invocation.supervise(fail, state, follow=False, max_inference_retries=2)
                retry = result['inference_retry']
                self.assertEqual(retry, {'failures': count, 'first_failed_at': 1000.0,
                                         'backoff_seconds': 2**count})
                for _ in range(3):
                    # Even explicit re-entry cannot shorten a pending wait.
                    self.assertEqual(invocation.supervise(wait, state, follow=False,
                                                         retry_inference=True), result)
                    clock[0] = result['review_at']
                    result = invocation.supervise(wait, state, follow=False)
                    self.assertEqual(result['inference_retry'], retry)
                    self.assertNotIn('failure', result)
                    self.assertEqual(len(calls), count)
                clock[0] = result['review_at']
            result = invocation.supervise(fail, state, follow=False, max_inference_retries=2)
            self.assertEqual(result['status'], 'host_unavailable')
            self.assertEqual(result['inference_retry']['failures'], 3)
            self.assertEqual(result['inference_retry']['backoff_seconds'], 8)
            self.assertEqual(len(calls), 3)
            # Access observation cannot revive an exhausted allowance.
            self.assertEqual(invocation.supervise(wait, state, follow=False), result)

    def test_access_observation_keeps_deadline_and_respects_stage_boundary(self):
        retry = {'failures': 2, 'first_failed_at': 1000.0, 'backoff_seconds': 4}
        previous = {'stage': 'numerical', 'inference_retry': retry, 'review_at': 1050.0}
        observation = {'status': 'research_pending', 'stage': 'numerical',
                       'inference_attempted': False, 'review_at': 1002.0}
        for stage in ('numerical', 'comparison'):
            with self.subTest(stage=stage):
                result = invocation.inference_backoff({**observation, 'stage': stage}, previous,
                                                     max_retries=5, max_delay_seconds=4)
                if stage == 'numerical':
                    self.assertEqual(result['inference_retry'], retry)
                    self.assertEqual(result['review_at'], 1050.0)
                else:
                    self.assertNotIn('inference_retry', result)
                    self.assertEqual(result['review_at'], 1002.0)

    def test_exhausted_retry_allowance_requires_explicit_reentry(self):
        state = self.root/'exhausted.json'
        calls = []
        def step():
            run = self.root/('failed-%d' % len(calls)); run.mkdir()
            calls.append(run)
            # Alternating retryable codes cannot evade the shared allowance.
            code = ['TRANSPORT', 'SERVER'][len(calls) % 2]
            (run/'turn.json').write_text(json.dumps(
                {'kind': 'error', 'code': code, 'retryable': True}))
            return invocation.returned(run, 1, .01)
        result = invocation.supervise(step, state, max_inference_retries=1)
        self.assertEqual(result['status'], 'host_unavailable')
        self.assertEqual(len(calls), 2)
        self.assertEqual(result['inference_retry']['failures'], 2)
        self.assertNotIn('review_at', result)
        # A process manager restart or a one-step poll must not renew the limit.
        for follow in [True, False]:
            self.assertEqual(invocation.supervise(step, state, follow=follow), result)
            self.assertEqual(len(calls), 2)
        resumed = invocation.supervise(lambda: {'status': 'delivered'}, state, retry_inference=True)
        self.assertEqual(resumed['status'], 'delivered')
        self.assertNotIn('inference_retry', json.loads(state.read_text()))

    def test_retry_after_and_normal_research_attention_keep_their_meaning(self):
        state = self.root/'attention.json'
        run = self.root/'provider-failure'; run.mkdir()
        (run/'turn.json').write_text(json.dumps(
            {'kind': 'error', 'code': 'RATE_LIMIT', 'retryable': True, 'retry_after_ms': 50000}))
        with patch.object(invocation.time, 'time', return_value=1000.0):
            result = invocation.supervise(lambda: invocation.returned(run, 1, 2),
                                          state, follow=False, max_retry_seconds=4)
            self.assertEqual(result['review_at'], 1050)
        # A completed research turn can request a short next review. Its pause
        # must not be inflated by the previous inference failure.
        with patch.object(invocation.time, 'time', return_value=1050.0):
            result = invocation.supervise(
                lambda: {'status': 'research_pending', 'inference_attempted': False, 'review_at': 1052.0},
                state, follow=False)
            self.assertEqual(result['inference_retry']['failures'], 1)
        with patch.object(invocation.time, 'time', return_value=1052.0):
            result = invocation.supervise(
                lambda: {'status': 'research_pending', 'review_at': 1053.0},
                state, follow=False)
            self.assertEqual(result['review_at'], 1053.0)
            self.assertNotIn('inference_retry', result)
        with patch.object(invocation.time, 'time', return_value=1053.0):
            result = invocation.supervise(lambda: invocation.returned(run, 1, 2), state, follow=False)
            self.assertEqual(result['inference_retry']['failures'], 1)

    def test_delivery_and_interruption_remain_separate_even_after_keyboard_interrupt(self):
        run = self.root/'delivery'
        run.mkdir()
        def launch():
            (run/'result.json').write_text('{"claim":"unresolved"}')
            raise KeyboardInterrupt()
        read = lambda: json.loads((run/'result.json').read_bytes())
        delivery, outcome = invocation.invoke(run, launch, read)
        self.assertEqual(delivery, {'claim': 'unresolved'})
        self.assertEqual(outcome['status'], 'host_interrupted')
        self.assertTrue(outcome['delivery_available'])
        self.assertEqual(read(), delivery)

    def test_delivery_marker_is_not_itself_an_accepted_product(self):
        run = self.root/'bad-delivery'
        run.mkdir()
        (run/'delivered.json').write_text('{"file":"missing"}')
        self.assertNotEqual(invocation.returned(run, 0)['status'], 'delivered')
        def read():
            raise ValueError('Changed original evidence.')
        for code in (0, 17, 130):
            delivery, outcome = invocation.invoke(run, lambda: code, read)
            self.assertIsNone(delivery)
            self.assertFalse(outcome['delivery_available'])
            self.assertEqual(outcome['status'], 'host_interrupted' if code == 130 else 'stage_incomplete')

    def test_worker_terminal_interruption_blocks_dispatch_even_with_zero_exit(self):
        run = self.root/'worker-delivery'
        run.mkdir()
        (run/'autotqft-dsh-run.json').write_text(json.dumps({'body': {
            'terminal': {'state': 'interrupted'}, 'session': {'turn_end_kind': 'interrupted'}}}))
        value, outcome = invocation.invoke(run, lambda: 0, lambda: {'record': 'checked'})
        self.assertEqual(value, {'record': 'checked'})
        self.assertEqual(outcome['status'], 'host_interrupted')
        self.assertTrue(outcome['delivery_available'])

    def test_worker_and_file_failures_preserve_the_same_continuation_authority(self):
        run = self.root/'equivalent-failure'; run.mkdir()
        for failure in [
            {'code': 'PI_AI_ERROR', 'retryable': True, 'retry_after_ms': 80,
             'cause': {'kind': 'incomplete_response', 'transport': 'websocket', 'close_code': 1012}},
            {'code': 'SERVER', 'status': 503, 'retryable': True},
            {'code': 'AUTH', 'status': 401, 'retryable': False},
            {'code': 'QUOTA_EXCEEDED', 'retryable': False},
            {'code': 'PI_AI_ERROR', 'retryable': False},
        ]:
            with self.subTest(failure=failure), patch.object(invocation.time, 'time', return_value=1000):
                (run/'turn.json').write_text(json.dumps({'kind': 'error', **failure}))
                ordinary = invocation.returned(run, 1, .01)
                (run/'turn.json').unlink()
                (run/'autotqft-dsh-run.json').write_text(json.dumps({'body': {
                    'terminal': {'state': 'failed'}, 'session': {
                        'turn_end_kind': 'error', 'inference_failure': failure}}}))
                self.assertEqual(invocation.returned(run, 1, .01), ordinary)
                self.assertEqual(invocation.returned(run, 1, delivered=True)['status'], 'delivered')
                self.assertEqual(invocation.returned(run, 130, delivered=True)['status'], 'host_interrupted')
                (run/'pending.json').write_text('{"reason":"Review original work", "review_at":1010}')
                pending = invocation.returned(run, 1, .01)
                self.assertEqual(pending['status'], 'research_pending')
                self.assertNotIn('failure', pending)
                (run/'pending.json').unlink()

    def test_worker_operator_action_preserves_failure_and_durable_decisions(self):
        run = self.root/'worker-action'; run.mkdir()
        manifest = run/'autotqft-dsh-run.json'
        for retryable in (True, False):
            failure = {'code': 'PI_AI_ERROR', 'retryable': retryable,
                       'recovery': 'operator_action_required'}
            original = json.dumps({'body': {'terminal': {'state': 'failed'},
                'session': {'turn_end_kind': 'error', 'inference_failure': failure}}})
            manifest.write_text(original)
            with self.subTest(retryable=retryable):
                result = invocation.returned(run, 1)
                self.assertEqual(result['status'], 'host_unavailable')
                self.assertEqual(result['failure'], {**failure, 'kind': 'error'})
                self.assertNotIn('review_at', result)
                self.assertEqual(invocation.returned(run, 1, delivered=True)['status'], 'delivered')
                self.assertEqual(invocation.returned(run, 130, delivered=True)['status'], 'host_interrupted')
                (run/'pending.json').write_text('{"reason":"Review original work", "review_at":1010}')
                pending = invocation.returned(run, 1)
                self.assertEqual(pending['status'], 'research_pending')
                self.assertNotIn('failure', pending)
                (run/'pending.json').unlink()
                self.assertEqual(manifest.read_text(), original)
        body = json.loads(original)
        body['body']['terminal']['state'] = 'interrupted'
        manifest.write_text(json.dumps(body))
        self.assertEqual(invocation.returned(run, 0, delivered=True)['status'], 'host_interrupted')

    def test_pending_survives_native_shutdown_failure_and_never_becomes_delivery(self):
        run = self.root / 'run'
        run.mkdir()
        pending = {'reason': 'Still working', 'review_at': time.time()+.02}
        (run/'pending.json').write_text(json.dumps(pending))
        result = invocation.returned(run, 17)
        self.assertEqual(result['status'], 'research_pending')
        self.assertFalse((run/'delivered.json').exists())
        self.assertEqual(invocation.returned(run, -signal.SIGTERM)['status'], 'host_interrupted')
        (run/'turn.json').write_text('{"kind":"aborted"}')
        self.assertEqual(invocation.returned(run, 0)['status'], 'host_interrupted')

    def test_structured_pause_notes_preserve_attention_and_original_bytes(self):
        run = self.root/'structured-pause'; run.mkdir()
        reason = {'latest_observation': {'iteration': 20, 'converged': 0},
                  'next_decision': 'Inspect the original solve; iterates are not a spectrum.'}
        path = run/'pending.json'
        path.write_text(json.dumps({'reason': reason, 'review_at': time.time()+.04}))
        before = path.read_bytes()
        result = invocation.returned(run, 0)
        self.assertEqual(result['status'], 'research_pending')
        self.assertEqual(json.loads(result['reason']), reason)
        self.assertEqual(result['review_at'], json.loads(before)['review_at'])
        self.assertEqual(path.read_bytes(), before)
        state = self.root/'attention.json'
        invocation.supervise(lambda: result, state, follow=False)
        self.assertEqual(invocation.supervise(lambda: {'status': 'delivered'}, state)['status'], 'delivered')

    def test_bad_attention_record_remains_actionable_without_stranding_research(self):
        run = self.root/'bad-pause'; run.mkdir()
        path = run/'pending.json'
        for raw in ['{', '[]', '{}', '{"reason":"Waiting", "review_at":"later"}',
                    '{"reason":"Waiting", "review_at":true}',
                    '{"reason":"Waiting", "review_at":NaN}']:
            with self.subTest(record=raw):
                path.write_text(raw)
                before = time.time()
                result = invocation.returned(run, 0, .01)
                self.assertEqual(result['status'], 'research_pending')
                self.assertGreaterEqual(result['review_at'], before+.01)
                self.assertIn('attention_error', result)
                self.assertIn('pending.json', result['reason'])
                self.assertEqual(path.read_text(), raw)
                self.assertEqual(invocation.returned(run, 130, .01)['status'], 'host_interrupted')
                self.assertEqual(invocation.returned(run, 0, .01, delivered=True)['status'], 'delivered')

    def test_completed_worker_without_decision_does_not_schedule_unsupported_session_recovery(self):
        run = self.root/'completed'
        run.mkdir()
        (run/'autotqft-dsh-run.json').write_text(json.dumps({'body': {
            'session': {'turn_end_kind': 'completed'}, 'terminal': {'state': 'completed'}}}))
        calls = []
        def step():
            calls.append(1)
            return invocation.invoke(run, lambda: 0, lambda: None, .01)[1]
        result = invocation.supervise(step, self.root/'continuation.json')
        self.assertEqual(result['status'], 'stage_incomplete')
        self.assertFalse(result['delivery_available'])
        self.assertNotIn('review_at', result)
        self.assertEqual(calls, [1])

    def test_one_owner_and_surviving_inference_child_keep_the_lock(self):
        with invocation.exclusive(self.root) as fd:
            self.assertIsNotNone(fd)
            with invocation.exclusive(self.root) as second:
                self.assertIsNone(second)
            child = subprocess.Popen([sys.executable, '-c', 'import time;time.sleep(.3)'], pass_fds=(fd,))
        try:
            with invocation.exclusive(self.root) as second:
                self.assertIsNone(second)
            child.wait(timeout=5)
        finally:
            if child.poll() is None:
                child.kill(); child.wait()
        with invocation.exclusive(self.root) as fd:
            self.assertIsNotNone(fd)

    def test_interruption_of_wait_does_not_cancel_accepted_science(self):
        job = self.submit('survivor', "import time;from pathlib import Path;time.sleep(.8);Path('done').write_text('original')")
        path = self.root / 'pending.json'
        path.write_text(json.dumps({'status': 'research_pending', 'review_at': time.time()+60}))
        process = subprocess.Popen([sys.executable, '-c',
            'import sys;from autotqft.realization.research_invocation import supervise;'
            'supervise(lambda: {"status":"delivered"},sys.argv[1])', str(path)])
        time.sleep(.1)
        process.terminate(); process.wait(timeout=5)
        deadline = time.monotonic()+10
        while local.inspect(job)['status'] not in local.TERMINAL and time.monotonic() < deadline:
            time.sleep(.04)
        self.assertEqual(local.inspect(job)['status'], 'completed')
        self.assertEqual((self.science/'done').read_text(), 'original')
        self.assertEqual(json.loads(path.read_text())['status'], 'research_pending')


if __name__ == '__main__':
    unittest.main()
