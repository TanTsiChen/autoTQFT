"""Real process controls for the thin ordinary-command execution boundary."""

import json
import importlib.util
import os
from pathlib import Path
import signal
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import patch

import psutil

from autotqft.execution import local


class LocalCommandTest(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix='autotqft-command-')
        self.root = Path(self.temporary.name)
        self.pool = local.configure(self.root/'pool', memory_bytes=100, threads=2)
        self.jobs = []

    def tearDown(self):
        for job in self.jobs:
            local.stop(job, force=True)
        for job in self.jobs:
            self.until(job, lambda x: not x['resources_held'] and
                       (x['status'] in local.TERMINAL or x['status'] == 'interrupted'))
        self.temporary.cleanup()

    def submit(self, name, code, *, memory_bytes=60, threads=1, env=None):
        job = local.submit(self.pool, name, [sys.executable, '-c', code], cwd=self.root,
                           memory_bytes=memory_bytes, threads=threads, env=env)
        self.jobs.append(job)
        return job

    def until(self, job, condition):
        deadline = time.monotonic()+15
        while time.monotonic() < deadline:
            state = local.inspect(job)
            if condition(state):
                return state
            time.sleep(.04)
        self.fail(f'Command did not reach expected state: {local.inspect(job)}')

    def complete(self, job):
        state = self.until(job, lambda x: x['status'] in local.TERMINAL)
        self.assertEqual(state['status'], 'completed', state)
        return state

    def wait_file(self, name):
        deadline = time.monotonic()+15
        while not (self.root/name).exists():
            self.assertLess(time.monotonic(), deadline, name)
            time.sleep(.02)

    def lose_driver(self, job):
        state = local.inspect(job)
        os.kill(state['driver']['pid'], signal.SIGKILL)
        return self.until(job, lambda x: not x['driver_alive'])

    def test_same_command_reconnects_without_second_execution(self):
        code = "from pathlib import Path; p=Path('calls'); p.write_text(p.read_text()+'x' if p.exists() else 'x')"
        job = self.submit('once', code)
        self.complete(job)
        again = self.submit('once', code)
        self.assertEqual(job, again)
        self.complete(again)
        self.assertEqual((self.root/'calls').read_text(), 'x')

    def test_original_only_inspection_survives_an_unreadable_active_peer(self):
        job = self.submit('original', 'print("completed evidence")')
        completed = self.complete(job)
        original = {p.name: p.read_bytes() for p in job.iterdir() if p.is_file()}
        bad = self.pool/'jobs'/'unreadable'; bad.mkdir()
        (bad/'state.json').write_text('{')
        active = self.pool/'active.json'
        saved = active.read_bytes()
        active.write_text(json.dumps(['unreadable']))
        try:
            result = local.inspect(job, include_pool=False)
            self.assertEqual(result['status'], 'completed')
            self.assertEqual(result['cost'], completed['cost'])
            self.assertNotIn('occupied', result)
            self.assertNotIn('allocation', result)
            self.assertEqual({p.name: p.read_bytes() for p in job.iterdir() if p.is_file()}, original)
            # The ordinary resource view still refuses unavailable accounting.
            with self.assertRaises(ValueError):
                local.inspect(job)
        finally:
            active.write_bytes(saved)

    def test_inspection_rejects_the_same_invalid_commands_as_submission(self):
        job = self.submit('original', 'print("retained evidence")')
        self.complete(job)
        path = job/'request.json'
        saved = path.read_bytes()
        try:
            for command in ([], None, 'work.py', {'script': 'work.py'}, [1], ['bad\0argument']):
                with self.subTest(command=command):
                    with self.assertRaisesRegex(ValueError, 'argument list'):
                        local.submit(self.pool, 'refused', command, cwd=self.root,
                                     memory_bytes=60, threads=1)
                    self.assertFalse((self.pool/'jobs'/'refused').exists())
                    path.write_text(json.dumps(dict(json.loads(saved), command=command)))
                    before = {p.name: p.read_bytes() for p in job.iterdir() if p.is_file()}
                    for include_pool in (False, True):
                        with self.assertRaisesRegex(ValueError, 'argument list'):
                            local.inspect(job, include_pool=include_pool)
                    self.assertEqual({p.name: p.read_bytes() for p in job.iterdir() if p.is_file()}, before)
        finally:
            path.write_bytes(saved)

    def test_expired_admission_preserves_original_command_and_diagnostics(self):
        from autotqft.execution.grants import AdmissionExpired
        command = [sys.executable, '-c', 'print("original")']
        args = dict(cwd=self.root, memory_bytes=60, threads=1)
        job = local.submit(self.pool, 'allocated', command, **args, submit_before=time.time()+60)
        self.jobs.append(job)
        self.complete(job)
        self.assertEqual(local.submit(self.pool, 'allocated', command, **args, submit_before=0), job)
        with self.assertRaisesRegex(ValueError, 'different command'):
            local.submit(self.pool, 'allocated', [sys.executable, '-c', 'print("different")'],
                         **args, submit_before=0)
        with self.assertRaises(AdmissionExpired):
            local.submit(self.pool, 'new', command, **args, submit_before=0)
        self.assertFalse((self.pool/'jobs/new').exists())
        self.assertEqual(local.inspect(job)['status'], 'completed')

    def test_admission_is_rechecked_after_waiting_for_pool_publication(self):
        from autotqft.execution.grants import AdmissionExpired
        # Simulate a blocked caller crossing the deadline before it owns the
        # existing publication lock; no sleep or process is needed.
        entered = threading.Event()
        clock = [10]
        original = local._lock
        def delayed(*args, **kwargs):
            entered.set()
            return original(*args, **kwargs)
        with ThreadPoolExecutor(1) as workers, patch.object(local, '_lock', side_effect=delayed), \
             patch('autotqft.execution.grants.time.time', side_effect=lambda: clock[0]):
            with original(self.pool):
                pending = workers.submit(local.submit, self.pool, 'late', [sys.executable, '-c', 'pass'],
                    cwd=self.root, memory_bytes=60, threads=1, submit_before=20)
                self.assertTrue(entered.wait(5))
                clock[0] = 20
            with self.assertRaises(AdmissionExpired): pending.result(timeout=5)
        self.assertFalse((self.pool/'jobs/late').exists())

    def test_wait_releases_without_client_resubmission(self):
        a = self.submit('a', "from pathlib import Path; import time; Path('a-start').touch();\nwhile not Path('release').exists(): time.sleep(.02)")
        self.until(a, lambda x: x['status'] == 'running')
        b = self.submit('b', "from pathlib import Path; Path('b-start').touch()")
        state = self.until(b, lambda x: x.get('waiting_for') == 'occupied_resources')
        self.assertEqual(state['occupied'], {'memory_bytes': 60, 'threads': 1})
        self.assertFalse((self.root/'b-start').exists())
        (self.root/'release').touch()
        self.complete(a)
        self.complete(b)
        self.assertTrue((self.root/'b-start').exists())
        self.assertEqual(local.inspect(b)['occupied'], {'memory_bytes': 0, 'threads': 0})

    def test_caller_can_explicitly_submit_independent_commands(self):
        code = "from pathlib import Path; import time;\nwhile not Path('release').exists(): time.sleep(.02)"
        a = self.submit('a', code, memory_bytes=40)
        b = self.submit('b', code, memory_bytes=40)
        self.until(a, lambda x: x['status'] == 'running')
        state = self.until(b, lambda x: x['status'] == 'running')
        self.assertEqual(state['occupied'], {'memory_bytes': 80, 'threads': 2})
        (self.root/'release').touch()
        self.complete(a); self.complete(b)

    def test_complete_requirement_fits_exactly_without_execution_margin(self):
        code = "from pathlib import Path; import time;\nwhile not Path('release').exists(): time.sleep(.02)"
        first = self.submit('exact', code, memory_bytes=100)
        state = self.until(first, lambda x: x['status'] == 'running')
        self.assertEqual(state['request']['memory_bytes'], 100)
        self.assertEqual(state['occupied']['memory_bytes'], 100)
        following = self.submit('following', 'print(1)', memory_bytes=1)
        self.until(following, lambda x: x.get('waiting_for') == 'occupied_resources')
        (self.root/'release').touch()
        self.complete(first)
        self.complete(following)
        self.assertEqual(local.inspect(following)['occupied']['memory_bytes'], 0)

    def test_pending_estimate_correction_preserves_one_command(self):
        code = "from pathlib import Path; Path('ran').write_text('once')"
        job = self.submit('correct', code, memory_bytes=101)
        self.until(job, lambda x: x.get('waiting_for') == 'request_exceeds_allocation')
        self.submit('correct', code, memory_bytes=90)
        self.complete(job)
        self.assertEqual((self.root/'ran').read_text(), 'once')
        self.assertEqual(local.inspect(job)['request']['memory_bytes'], 90)

    def test_allocation_change_is_visible_and_unblocks_waiting(self):
        job = self.submit('larger', 'print(1)', memory_bytes=120)
        self.until(job, lambda x: x.get('waiting_for') == 'request_exceeds_allocation')
        local.configure(self.pool, memory_bytes=150, threads=2)
        state = self.complete(job)
        self.assertEqual(state['allocation']['memory_bytes'], 150)
        self.assertEqual(state['request']['memory_bytes'], 120)

    def test_thread_environment_is_set_before_child_imports(self):
        code = 'import json,os; print(json.dumps({k:os.environ[k] for k in '+repr(local.THREAD_ENV)+'}))'
        job = self.submit('threads', code, threads=2,
                          env={'OMP_NUM_THREADS':'99', 'NUMBA_NUM_THREADS':'99'})
        result = self.complete(job)
        self.assertEqual(set(json.loads(Path(result['log']).read_text()).values()), {'2'})

    @unittest.skipUnless(importlib.util.find_spec('numba'), 'Optional Numba runtime is absent.')
    def test_child_numba_pool_uses_the_declared_allocation(self):
        job = self.submit('numba-threads',
            'import json; from numba import config,get_num_threads; '
            'print(json.dumps([config.NUMBA_NUM_THREADS,get_num_threads()]))',
            threads=2, env={'NUMBA_NUM_THREADS':'99'})
        result = self.complete(job)
        self.assertEqual(json.loads(Path(result['log']).read_text()), [2, 2])

    def test_thread_occupation_can_wait_even_when_memory_fits(self):
        code = "from pathlib import Path; import time;\nwhile not Path('release').exists(): time.sleep(.02)"
        a = self.submit('threads-a', code, memory_bytes=40, threads=2)
        self.until(a, lambda x: x['status'] == 'running')
        b = self.submit('threads-b', 'print(1)', memory_bytes=40)
        state = self.until(b, lambda x: x.get('waiting_for') == 'occupied_resources')
        self.assertEqual(state['occupied'], {'memory_bytes': 40, 'threads': 2})
        (self.root/'release').touch()
        self.complete(a); self.complete(b)

    def test_release_does_not_require_the_client_to_inspect_the_producer(self):
        # The old host failure left a completed solve charged until a caller
        # could inspect its process tree. Only the consumer is polled here.
        a = self.submit('producer', "from pathlib import Path; import time; Path('started').touch();\nwhile not Path('release').exists(): time.sleep(.02)")
        deadline = time.monotonic()+15
        while not (self.root/'started').exists():
            self.assertLess(time.monotonic(), deadline)
            time.sleep(.04)
        b = self.submit('consumer', "from pathlib import Path; Path('consumed').touch()")
        self.until(b, lambda x: x.get('waiting_for') == 'occupied_resources')
        (self.root/'release').touch()
        self.complete(b)
        self.assertEqual(json.loads((a/'state.json').read_text())['status'], 'completed')
        self.assertTrue((self.root/'consumed').exists())

    def test_unstarted_request_does_not_reserve_or_block_independent_work(self):
        pending = self.submit('needs-review', "raise RuntimeError('must not run')", memory_bytes=120)
        state = self.until(pending, lambda x: x.get('waiting_for') == 'request_exceeds_allocation')
        self.assertEqual(state['occupied'], {'memory_bytes': 0, 'threads': 0})
        self.assertFalse(state['resources_held'])
        self.assertNotIn('usage', state)
        independent = self.submit('independent', "from pathlib import Path; Path('useful-result').touch()")
        self.complete(independent)
        self.assertEqual(local.inspect(pending)['status'], 'waiting')
        self.assertTrue((self.root/'useful-result').exists())

    def test_withdrawn_waiting_work_cannot_start_after_a_priority_change(self):
        running = self.submit('current', "from pathlib import Path; import time;\nwhile not Path('release').exists(): time.sleep(.02)")
        self.until(running, lambda x: x['status'] == 'running')
        withdrawn = self.submit('withdrawn', "from pathlib import Path; Path('unwanted').touch()")
        self.until(withdrawn, lambda x: x.get('waiting_for') == 'occupied_resources')
        local.stop(withdrawn)
        chosen = self.submit('chosen', "from pathlib import Path; Path('chosen-result').touch()")
        (self.root/'release').touch()
        self.complete(running); self.complete(chosen)
        self.until(withdrawn, lambda x: x['status'] == 'stopped')
        self.assertFalse((self.root/'unwanted').exists())
        self.assertTrue((self.root/'chosen-result').exists())

    def test_completed_native_costs_remain_readable_after_client_reconnect(self):
        local.configure(self.pool, memory_bytes=256*2**20, threads=2)
        job = self.submit('measured', 'a=bytearray(32*1024*1024); print(len(a))', memory_bytes=192*2**20)
        result = self.complete(job)
        usage = result['usage']
        self.assertGreaterEqual(usage['max_rss_bytes'], 32*2**20)
        self.assertLess(usage['max_rss_bytes'], result['request']['memory_bytes'])
        self.assertGreater(usage['elapsed_seconds'], 0)
        self.assertGreater(usage['user_cpu_seconds']+usage['system_cpu_seconds'], 0)
        self.assertLessEqual(result['submitted_at'], result['started_at'])
        client = 'import json; from autotqft.execution import local; print(json.dumps(local.inspect('+repr(str(job))+')["usage"]))'
        restored = subprocess.check_output([sys.executable, '-c', client], env=os.environ.copy(), text=True)
        self.assertEqual(json.loads(restored), usage)

    def test_failure_is_process_exit_not_scientific_classification(self):
        job = self.submit('fails', 'raise RuntimeError("native failure")')
        result = self.until(job, lambda x: x['status'] == 'failed')
        self.assertNotEqual(result['returncode'], 0)
        self.assertIn('native failure', Path(result['log']).read_text())
        self.assertEqual(result['occupied']['memory_bytes'], 0)

    def test_stop_waiting_and_running(self):
        pending = self.submit('pending', 'print("must not run")', memory_bytes=101)
        self.until(pending, lambda x: x.get('waiting_for') == 'request_exceeds_allocation')
        local.stop(pending)
        self.until(pending, lambda x: x['status'] == 'stopped')
        self.assertFalse((pending/'output.log').exists())
        running = self.submit('running', 'import time; time.sleep(60)')
        self.until(running, lambda x: x['status'] == 'running')
        local.stop(running)
        self.until(running, lambda x: x['status'] == 'stopped')
        self.assertEqual(local.inspect(running)['occupied']['memory_bytes'], 0)

    def test_new_calculation_requires_new_name(self):
        job = self.submit('fixed', 'print(1)')
        self.complete(job)
        with self.assertRaisesRegex(ValueError, 'different command'):
            self.submit('fixed', 'print(2)')
        self.assertEqual(Path(local.inspect(job)['log']).read_text().strip(), '1')

    def test_results_are_ordinary_files_independent_of_completed_job(self):
        producer = self.submit('producer', "from pathlib import Path; Path('state').write_text('physical data')")
        self.complete(producer)
        self.jobs.remove(producer)
        shutil.rmtree(producer)
        consumer = self.submit('consumer', "from pathlib import Path; print(Path('state').read_text())")
        self.complete(consumer)
        self.assertEqual(Path(local.inspect(consumer)['log']).read_text().strip(), 'physical data')

    def test_submission_outlives_its_client(self):
        code = "from pathlib import Path; import time; time.sleep(.15); Path('finished').touch()"
        client = 'from autotqft.execution import local; local.submit('+repr(str(self.pool))+", 'detached', "+repr([sys.executable,'-c',code])+', cwd='+repr(str(self.root))+', memory_bytes=60, threads=1)'
        subprocess.run([sys.executable, '-c', client], check=True, env=os.environ.copy())
        job=self.pool/'jobs'/'detached'; self.jobs.append(job)
        self.complete(job)
        self.assertTrue((self.root/'finished').exists())

    def test_driver_loss_remains_controllable_and_releases_waiting_work(self):
        job = self.submit('orphan', "import time; from pathlib import Path; Path('native-ready').touch(); time.sleep(60)")
        self.wait_file('native-ready')
        self.until(job, lambda x: x['status'] == 'running')
        other = self.submit('next', "from pathlib import Path; Path('next-result').touch()")
        self.until(other, lambda x: x.get('waiting_for') == 'occupied_resources')
        state = self.lose_driver(job)
        self.assertEqual(state['status'], 'interrupted')
        self.assertTrue(state['resources_held'])
        self.assertEqual(state['occupied']['memory_bytes'], 60)
        # A different client can stop it; no original driver/object is needed.
        code = 'from autotqft.execution import local; local.stop('+repr(str(job))+', force=True)'
        subprocess.run([sys.executable, '-B', '-c', code], check=True)
        self.complete(other)
        state = local.inspect(job)
        self.assertFalse(state['resources_held'])
        self.assertEqual(state['status'], 'stopped')
        self.assertNotIn('returncode', state)
        self.assertNotIn('usage', state)
        self.assertEqual(state['stop_requested'], signal.SIGKILL)

    def test_orphan_natural_exit_releases_without_producer_inspection(self):
        job = self.submit('orphan', "from pathlib import Path; import time; Path('native-ready').touch();\nwhile not Path('release').exists(): time.sleep(.02)")
        self.wait_file('native-ready')
        self.until(job, lambda x: x['status'] == 'running')
        self.lose_driver(job)
        other = self.submit('next', 'print(1)')
        self.until(other, lambda x: x.get('waiting_for') == 'occupied_resources')
        (self.root/'release').touch()
        self.complete(other)
        self.assertEqual(local.inspect(job)['status'], 'interrupted')

    def test_command_closing_inherited_descriptors_keeps_its_occupation(self):
        code = "import os,time; from pathlib import Path; os.closerange(3,256); Path('fds-closed').touch(); time.sleep(60)"
        job = self.submit('closed-fds', code)
        self.wait_file('fds-closed')
        state = self.lose_driver(job)
        try:
            self.assertEqual(state['occupied']['memory_bytes'], 60)
            self.assertTrue(state['resources_held'])
        finally:
            local.stop(job, force=True)

    def test_failed_parent_preserves_and_can_stop_remaining_compute_children(self):
        child = "from pathlib import Path; import os,time; Path('descendant').write_text(str(os.getpid())); time.sleep(60)"
        code = 'import subprocess,sys; p=subprocess.Popen([sys.executable,"-c",'+repr(child)+']); p.wait()'
        job = self.submit('failed-parent', code)
        self.wait_file('descendant')
        state = local.inspect(job)
        child_pid = int((self.root/'descendant').read_text())
        os.kill(state['pid'], signal.SIGKILL)
        try:
            state = self.until(job, lambda x: x['status'] != 'running')
            self.assertEqual(state['occupied']['memory_bytes'], 60)
            local.stop(job, force=True)
            self.until(job, lambda x: not x['resources_held'])
            try:
                self.assertEqual(psutil.Process(child_pid).status(), psutil.STATUS_ZOMBIE)
            except psutil.NoSuchProcess:
                pass
        finally:
            try:
                os.kill(child_pid, signal.SIGKILL)
            except ProcessLookupError:
                pass

    def test_waiting_driver_loss_does_not_restart_science(self):
        code = "from pathlib import Path; Path('unwanted').touch()"
        job = self.submit('waiting', code, memory_bytes=101)
        self.until(job, lambda x: x.get('waiting_for') == 'request_exceeds_allocation')
        self.assertEqual(self.lose_driver(job)['status'], 'interrupted')
        local.configure(self.pool, memory_bytes=200, threads=2)
        self.assertEqual(self.submit('waiting', code, memory_bytes=101), job)
        with self.assertRaisesRegex(ValueError, 'waiting'):
            self.submit('waiting', code, memory_bytes=90)
        self.complete(self.submit('replacement', "from pathlib import Path; Path('replacement').touch()"))
        self.assertFalse((self.root/'unwanted').exists())
        self.assertEqual(local.inspect(job)['occupied']['memory_bytes'], 0)

    def test_client_environment_is_inherited_without_archiving_it(self):
        with patch.dict(os.environ, {'AUTOTQFT_TEST_CLIENT_VALUE': 'current-client'}):
            job = self.submit('environment', "import os; print(os.environ['AUTOTQFT_TEST_CLIENT_VALUE'])")
        result = self.complete(job)
        self.assertEqual(Path(result['log']).read_text().strip(), 'current-client')
        self.assertEqual(json.loads((job/'request.json').read_text())['env'], {})
        self.assertNotIn('current-client', (job/'request.json').read_text())

    def test_force_stop_cannot_be_downgraded_by_later_gentle_stop(self):
        code = "import signal,time; from pathlib import Path; signal.signal(signal.SIGTERM, signal.SIG_IGN); Path('ignoring').touch(); time.sleep(60)"
        job = self.submit('ignores-term', code)
        self.wait_file('ignoring')
        local.stop(job)
        self.assertEqual(self.until(job, lambda x: x.get('stop_requested') == signal.SIGTERM)['status'], 'running')
        local.stop(job, force=True)
        local.stop(job)
        result = self.until(job, lambda x: x['status'] == 'stopped')
        self.assertEqual(result['stop_requested'], signal.SIGKILL)
        self.assertEqual(result['occupied']['memory_bytes'], 0)

    def test_forced_stop_releases_a_paused_running_driver_and_waiting_successor(self):
        job = self.submit('paused', 'import time; time.sleep(60)')
        state = self.until(job, lambda x: x['status'] == 'running')
        following = self.submit('after-paused', 'print(1)')
        self.until(following, lambda x: x.get('waiting_for') == 'occupied_resources')
        driver = state['driver']['pid']
        os.kill(driver, signal.SIGSTOP)
        try:
            local.stop(job, force=True)
            self.complete(following)
            state = self.until(job, lambda x: x['status'] == 'stopped')
            self.assertFalse(state['driver_alive'])
            self.assertFalse(state['resources_held'])
            self.assertNotIn('returncode', state)
            self.assertNotIn('usage', state)
        finally:
            try:
                os.kill(driver, signal.SIGCONT)
            except ProcessLookupError:
                pass

    def test_forced_stop_ends_a_paused_waiting_driver_without_starting_science(self):
        job = self.submit('paused-waiting', "from pathlib import Path; Path('unwanted').touch()", memory_bytes=101)
        state = self.until(job, lambda x: x.get('waiting_for') == 'request_exceeds_allocation')
        driver = state['driver']['pid']
        os.kill(driver, signal.SIGSTOP)
        try:
            local.stop(job, force=True)
            state = self.until(job, lambda x: x['status'] == 'stopped')
            self.assertFalse(state['driver_alive'])
            local.configure(self.pool, memory_bytes=200, threads=2)
            self.complete(self.submit('next', 'print(1)'))
            self.assertFalse((self.root/'unwanted').exists())
        finally:
            try:
                os.kill(driver, signal.SIGCONT)
            except ProcessLookupError:
                pass

    def test_signal_error_is_visible_and_does_not_release_a_live_command(self):
        job = self.submit('stop-error', "import time; from pathlib import Path; Path('native-ready').touch(); time.sleep(60)")
        self.wait_file('native-ready')
        self.until(job, lambda x: x['status'] == 'running')
        self.lose_driver(job)
        native = os.killpg
        def denied(pid, sig):
            if sig:
                raise PermissionError('signal permission control')
            return native(pid, sig)
        with patch.object(local.os, 'killpg', side_effect=denied):
            state = local.stop(job)
        self.assertEqual(state['stop_requested'], signal.SIGTERM)
        self.assertIn('signal permission control', state['stop_error'])
        self.assertEqual(state['occupied']['memory_bytes'], 60)
        local.stop(job, force=True)
        self.until(job, lambda x: not x['resources_held'])

    def test_concurrent_stop_requests_keep_force_and_signal_errors(self):
        job = self.submit('concurrent-stop', "import time; from pathlib import Path; Path('native-ready').touch(); time.sleep(60)")
        self.wait_file('native-ready')
        self.lose_driver(job)
        native = os.killpg
        def denied(pid, sig):
            if sig:
                raise PermissionError('signal permission control')
            return native(pid, sig)
        with patch.object(local.os, 'killpg', side_effect=denied):
            with ThreadPoolExecutor(max_workers=4) as workers:
                observations = list(workers.map(lambda i: local.stop(job, force=i % 3 == 0), range(12)))
        self.assertTrue(all(x['resources_held'] for x in observations))
        state = local.inspect(job)
        self.assertEqual(state['stop_requested'], signal.SIGKILL)
        self.assertIn('signal permission control', state['stop_error'])
        local.stop(job)
        self.until(job, lambda x: x['status'] == 'stopped' and not x['resources_held'])

    def test_another_suspended_lock_owner_cannot_block_observation_or_stop(self):
        running = self.submit('running', "import time; from pathlib import Path; Path('native-ready').touch(); time.sleep(60)")
        self.wait_file('native-ready')
        marker = self.root/'locked'
        wrapper = self.root/'driver.py'
        wrapper.write_text('import os,signal,sys\nfrom pathlib import Path\n'
            'from autotqft.execution import local\noriginal=local._write\n'
            'def scheduled(path,value):\n'
            ' if path.name=="state.json" and "waiting_for" in value:\n'
            f'  Path({str(marker)!r}).touch()\n  os.kill(os.getpid(),signal.SIGSTOP)\n'
            ' original(path,value)\n'
            'local._write=scheduled\nlocal._drive(Path(sys.argv[1]))\n')
        spawn = os.posix_spawn
        with patch.object(local.os, 'posix_spawn',
                lambda executable, argv, env, **kwargs:
                    spawn(executable, [executable, '-B', str(wrapper), argv[-1]], env, **kwargs)):
            locked = self.submit('locked', 'print(1)', memory_bytes=101)
        try:
            self.wait_file(marker)
            result = subprocess.run([sys.executable, '-B', '-c',
                'import sys;from autotqft.execution import local;local.inspect(sys.argv[1]);local.stop(sys.argv[1],force=True)',
                str(running)], capture_output=True, text=True, timeout=5)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.until(running, lambda x: x['status'] == 'stopped' and not x['resources_held'])
            self.assertTrue(local.inspect(locked)['driver_alive'])
        finally:
            local.stop(locked, force=True)
        self.complete(self.submit('next', 'print(1)'))

    def test_forced_stop_does_not_wait_for_its_drivers_pool_lock(self):
        # Pause at semantic writes inside the actual driver, rather than count
        # lock acquisitions (which changes when lifecycle ownership changes).
        spawn = os.posix_spawn
        phases = [('registration', "value['status']=='waiting' and 'waiting_for' not in value", 60),
                  ('waiting', "'waiting_for' in value", 101),
                  ('admission', "value['status']=='starting'", 60),
                  ('command-registration', "value['status']=='running'", 60),
                  ('finalization', "'finished_at' in value", 60)]
        for name, predicate, memory in phases:
            with self.subTest(phase=name):
                marker = self.root/(name+'-locked')
                wrapper = self.root/(name+'-driver.py')
                wrapper.write_text(
                    'import os,signal,sys\nfrom pathlib import Path\n'
                    'from autotqft.execution import local\n'
                    'original=local._write\n'
                    'def scheduled(path,value):\n'
                    f' if path.name=="state.json" and ({predicate}):\n'
                    f'  Path({str(marker)!r}).touch()\n'
                    '  os.kill(os.getpid(),signal.SIGSTOP)\n original(path,value)\n'
                    'local._write=scheduled\nlocal._drive(Path(sys.argv[1]))\n')
                def launch(executable, argv, env, **kwargs):
                    return spawn(executable, [executable, '-B', str(wrapper), argv[-1]], env, **kwargs)
                with patch.object(local.os, 'posix_spawn', launch):
                    job = self.submit(name, 'print("finished")', memory_bytes=memory)
                driver = None
                try:
                    self.wait_file(marker.name)
                    driver = local._process(json.loads((job/'state.json').read_text())['driver'])
                    deadline = time.monotonic()+5
                    while driver.status() != psutil.STATUS_STOPPED:
                        self.assertLess(time.monotonic(), deadline)
                        time.sleep(.01)
                    # A timeout fails the regression without hanging its test
                    # runner or leaving a suspended owner for teardown.
                    stopped = subprocess.run([sys.executable, '-B', '-c',
                        'import sys;from autotqft.execution import local;'
                        'local.inspect(sys.argv[1]);local.stop(sys.argv[1]);'
                        'local.stop(sys.argv[1],force=True)',
                        str(job)], capture_output=True, text=True, timeout=5)
                    self.assertEqual(stopped.returncode, 0, stopped.stderr)
                finally:
                    if driver is not None:
                        try:
                            driver.kill()
                            driver.wait(timeout=5)
                        except psutil.NoSuchProcess:
                            pass
                state = self.until(job, lambda x: x['status'] == 'stopped' and not x['resources_held'])
                self.assertNotIn('usage', state)
                self.assertNotIn('returncode', state)
                self.complete(self.submit(name+'-next', 'print("next")'))

    def test_accepted_cancellation_cannot_be_undone_by_estimate_correction(self):
        code = "from pathlib import Path; Path('unwanted').touch()"
        job = self.submit('cancel-first', code, memory_bytes=101)
        state = self.until(job, lambda x: x.get('waiting_for') == 'request_exceeds_allocation')
        driver = state['driver']['pid']
        os.kill(driver, signal.SIGSTOP)
        try:
            local.stop(job)
            with self.assertRaisesRegex(ValueError, 'waiting'):
                self.submit('cancel-first', code, memory_bytes=90)
        finally:
            os.kill(driver, signal.SIGCONT)
        self.until(job, lambda x: x['status'] == 'stopped')
        self.assertFalse((self.root/'unwanted').exists())

    def test_environment_change_is_not_a_reconnect_to_an_old_command(self):
        job = self.submit('environment-fixed', 'print(1)', env={'TEST_EXPLICIT': 'one'})
        self.complete(job)
        with self.assertRaisesRegex(ValueError, 'different command'):
            self.submit('environment-fixed', 'print(1)', env={'TEST_EXPLICIT': 'two'})
        self.assertEqual(local.inspect(job)['request']['env'], {'TEST_EXPLICIT': 'one'})

    def test_invalid_submission_does_not_leave_a_job_or_reservation(self):
        for options in ({'memory_bytes': 0}, {'threads': True}, {'env': {'bad=name':'value'}}):
            with self.subTest(options=options), self.assertRaises((ValueError, TypeError)):
                self.submit('invalid', 'print(1)', **options)
        self.assertFalse((self.pool/'jobs'/'invalid').exists())
        self.complete(self.submit('valid', 'print(1)'))

    def test_stopping_foreground_command_reaches_its_compute_children(self):
        child = "from pathlib import Path; import os,time; Path('descendant').write_text(str(os.getpid())); time.sleep(60)"
        code = 'import subprocess,sys; p=subprocess.Popen([sys.executable,"-c",'+repr(child)+']); p.wait()'
        job = self.submit('family', code)
        self.wait_file('descendant')
        pid = int((self.root/'descendant').read_text())
        self.lose_driver(job)
        local.stop(job, force=True)
        self.until(job, lambda x: not x['resources_held'])
        try:
            self.assertEqual(psutil.Process(pid).status(), psutil.STATUS_ZOMBIE)
        except psutil.NoSuchProcess:
            pass

    def test_concurrent_clients_repeat_one_name_exactly_once(self):
        command = [sys.executable, '-c', "from pathlib import Path; p=Path('calls'); p.write_text(p.read_text()+'x' if p.exists() else 'x')"]
        code = ('from autotqft.execution import local; local.submit('+repr(str(self.pool))+
                ", 'same', "+repr(command)+', cwd='+repr(str(self.root))+', memory_bytes=60, threads=1)')
        clients = [subprocess.Popen([sys.executable, '-B', '-c', code]) for _ in range(8)]
        for client in clients:
            self.assertEqual(client.wait(timeout=15), 0)
        job = self.pool/'jobs'/'same'; self.jobs.append(job)
        self.complete(job)
        self.assertEqual((self.root/'calls').read_text(), 'x')

    def test_concurrent_submissions_never_over_admit(self):
        code = "from pathlib import Path; import os,time; p=Path(str(os.getpid())); p.write_text(str(time.time()));\nwhile not Path('release-all').exists(): time.sleep(.02)\np.write_text(p.read_text()+' '+str(time.time()))"
        with ThreadPoolExecutor(max_workers=8) as workers:
            jobs = list(workers.map(lambda i: self.submit('parallel-'+str(i), code, memory_bytes=45), range(8)))
        deadline = time.monotonic()+15
        while True:
            states = [local.inspect(job) for job in jobs]
            self.assertTrue(all(x['occupied']['memory_bytes'] <= 100 and x['occupied']['threads'] <= 2 for x in states))
            if sum(x['status'] == 'running' for x in states) == 2:
                break
            self.assertLess(time.monotonic(), deadline)
            time.sleep(.03)
        (self.root/'release-all').touch()
        for job in jobs:
            self.complete(job)
        events = []
        for path in self.root.iterdir():
            if path.name.isdigit():
                a, b = map(float, path.read_text().split()); events.extend([(a, 1), (b, -1)])
        occupied = peak = 0
        for _, delta in sorted(events):
            occupied += delta; peak = max(peak, occupied)
        self.assertEqual(len(events), 16)
        self.assertLessEqual(peak, 2)

    def test_lowering_allocation_does_not_kill_or_release_running_work(self):
        job = self.submit('running', "from pathlib import Path; import time;\nwhile not Path('release').exists(): time.sleep(.02)")
        self.until(job, lambda x: x['status'] == 'running')
        local.configure(self.pool, memory_bytes=50, threads=1)
        other = self.submit('small', 'print(1)', memory_bytes=40)
        state = self.until(other, lambda x: x.get('waiting_for') == 'occupied_resources')
        self.assertEqual(state['occupied']['memory_bytes'], 60)
        self.assertEqual(local.inspect(job)['status'], 'running')
        (self.root/'release').touch()
        self.complete(job); self.complete(other)

    def test_stopped_submission_reconnects_without_rerunning(self):
        code = "from pathlib import Path; Path('unwanted').touch()"
        job = self.submit('cancelled', code, memory_bytes=101)
        self.until(job, lambda x: x.get('waiting_for') == 'request_exceeds_allocation')
        local.stop(job)
        self.until(job, lambda x: x['status'] == 'stopped')
        local.configure(self.pool, memory_bytes=200, threads=2)
        self.submit('cancelled', code, memory_bytes=101)
        self.complete(self.submit('control', 'print(1)'))
        self.assertFalse((self.root/'unwanted').exists())

    def test_missing_executable_releases_resources_for_next_command(self):
        job = local.submit(self.pool, 'missing', [str(self.root/'no-such-program')],
                           cwd=self.root, memory_bytes=60, threads=1)
        self.jobs.append(job)
        other = self.submit('next', 'print(1)')
        state = self.until(job, lambda x: x['status'] == 'failed')
        self.assertNotEqual(state['returncode'], 0)
        self.complete(other)
        self.assertEqual(local.inspect(job)['occupied']['memory_bytes'], 0)

    def test_disappearing_work_directory_fails_without_stranding_occupation(self):
        working = self.root/'working'; working.mkdir()
        job = local.submit(self.pool, 'directory', [sys.executable, '-c', 'print(1)'],
                           cwd=working, memory_bytes=101, threads=1)
        self.jobs.append(job)
        self.until(job, lambda x: x.get('waiting_for') == 'request_exceeds_allocation')
        working.rmdir()
        local.configure(self.pool, memory_bytes=150, threads=2)
        self.until(job, lambda x: x['status'] == 'failed')
        self.complete(self.submit('next', 'print(1)'))
        self.assertEqual(local.inspect(job)['occupied']['memory_bytes'], 0)

    def test_completed_submission_reconnects_after_work_directory_retirement(self):
        working = self.root/'retired'; working.mkdir()
        command = [sys.executable, '-c', 'print(1)']
        job = local.submit(self.pool, 'retired', command, cwd=working, memory_bytes=60, threads=1)
        self.jobs.append(job); self.complete(job)
        working.rmdir()
        self.assertEqual(local.submit(self.pool, 'retired', command, cwd=working,
                                      memory_bytes=60, threads=1), job)
        self.assertEqual(local.inspect(job)['status'], 'completed')

    def test_successful_parent_exit_is_not_complete_while_children_compute(self):
        child = "import time; from pathlib import Path; Path('detached-child').touch(); time.sleep(60)"
        code = 'import subprocess,sys; subprocess.Popen([sys.executable,"-c",'+repr(child)+'])'
        job = self.submit('bad-foreground-wrapper', code)
        self.wait_file('detached-child')
        state = self.until(job, lambda x: x['status'] == 'interrupted')
        self.assertEqual(state['returncode'], 0)
        self.assertTrue(state['resources_held'])
        local.stop(job, force=True)
        self.until(job, lambda x: not x['resources_held'])

    def test_submission_survives_abrupt_client_process_group_loss(self):
        command = [sys.executable, '-c', "from pathlib import Path; import time;\nwhile not Path('release').exists(): time.sleep(.02)\nPath('science-finished').touch()"]
        code = ('from autotqft.execution import local; from pathlib import Path; import time; local.submit('+repr(str(self.pool))+
                ", 'detached-kill', "+repr(command)+', cwd='+repr(str(self.root))+', memory_bytes=60, threads=1); Path('+
                repr(str(self.root/'submitted'))+').touch(); time.sleep(60)')
        client = subprocess.Popen([sys.executable, '-B', '-c', code], start_new_session=True)
        try:
            self.wait_file('submitted')
        finally:
            os.killpg(client.pid, signal.SIGKILL); client.wait(timeout=5)
        job = self.pool/'jobs'/'detached-kill'; self.jobs.append(job)
        (self.root/'release').touch()
        self.complete(job)
        self.assertTrue((self.root/'science-finished').exists())

    def test_stop_during_command_startup_never_executes_science(self):
        site = self.root/'bootstrap'; site.mkdir()
        (site/'sitecustomize.py').write_text("import sys,time\nfrom pathlib import Path\nif '--command' in sys.argv:\n Path('launcher-ready').touch()\n while not Path('launcher-release').exists(): time.sleep(.02)\n")
        code = "from pathlib import Path; Path('unwanted').touch()"
        with patch.dict(os.environ,{'PYTHONPATH': str(site)+os.pathsep+os.environ.get('PYTHONPATH', '')}):
            job = self.submit('startup', code)
        self.wait_file('launcher-ready')
        state = self.lose_driver(job)
        self.assertNotIn('command_process', state)
        self.assertTrue(state['resources_held'])
        local.stop(job, force=True)
        (self.root/'launcher-release').touch()
        self.until(job, lambda x: not x['resources_held'])
        self.assertFalse((self.root/'unwanted').exists())
        self.complete(self.submit('next', 'print(1)'))

    def test_force_stop_owns_bootstrap_before_and_after_command_pid_publication(self):
        spawn = os.posix_spawn
        for before_publication in (True, False):
            with self.subTest(before_publication=before_publication):
                name = 'before-pid' if before_publication else 'after-pid'
                site = self.root/name; site.mkdir()
                ready = site/'bootstrap-ready'
                driver_ready = site/'driver-paused'
                unwanted = site/'science-ran'
                (site/'sitecustomize.py').write_text(
                    'import os,signal,sys\nfrom pathlib import Path\n'
                    "if '--command' in sys.argv:\n"
                    f' Path({str(ready)!r}).write_text(str(os.getpid()))\n'
                    ' os.kill(os.getpid(),signal.SIGSTOP)\n')
                wrapper = site/'driver.py'
                wrapper.write_text(
                    'import os,signal,sys,time\nfrom pathlib import Path\n'
                    'from autotqft.execution import local\n'
                    'original=local.subprocess.Popen\n'
                    'def scheduled(*args,**kwargs):\n p=original(*args,**kwargs)\n'
                    f' while not Path({str(ready)!r}).exists(): time.sleep(.01)\n'
                    f' Path({str(driver_ready)!r}).touch()\n'
                    ' os.kill(os.getpid(),signal.SIGSTOP)\n return p\n'
                    'local.subprocess.Popen=scheduled\nlocal._drive(Path(sys.argv[1]))\n')
                def launch(executable, argv, env, **kwargs):
                    if before_publication:
                        argv = [executable, '-B', str(wrapper), argv[-1]]
                    return spawn(executable, argv, env, **kwargs)
                with patch.object(local.os, 'posix_spawn', launch), \
                        patch.dict(os.environ,{'PYTHONPATH': str(site)+os.pathsep+os.environ.get('PYTHONPATH', '')}):
                    job = self.submit(name, f'from pathlib import Path; Path({str(unwanted)!r}).touch()')
                try:
                    self.wait_file(ready)
                    if before_publication:
                        self.wait_file(driver_ready)
                    else:
                        self.until(job, lambda x: x['status'] == 'running')
                    state = local.inspect(job)
                    self.assertEqual('pid' in state, not before_publication)
                    self.assertEqual(os.getpgid(int(ready.read_text())), state['driver']['pid'])
                    self.assertTrue(state['resources_held'])
                    result = subprocess.run([sys.executable, '-B', '-c',
                        'import sys;from autotqft.execution import local;local.stop(sys.argv[1],force=True)',
                        str(job)], capture_output=True, text=True, timeout=5)
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.until(job, lambda x: x['status'] == 'stopped' and not x['resources_held'])
                    self.assertFalse(unwanted.exists())
                    self.complete(self.submit(name+'-next', 'print(1)'))
                finally:
                    identity = json.loads((job/'state.json').read_text())['driver']
                    try:
                        os.killpg(identity['pid'], signal.SIGKILL)
                    except ProcessLookupError:
                        pass

    def test_driver_loss_before_native_exec_does_not_start_science(self):
        site = self.root/'bootstrap'; site.mkdir()
        (site/'sitecustomize.py').write_text(
            "import sys,time\nfrom pathlib import Path\nif '--command' in sys.argv:\n"
            " Path('launcher-ready').touch()\n while not Path('launcher-release').exists(): time.sleep(.02)\n")
        with patch.dict(os.environ,{'PYTHONPATH': str(site)+os.pathsep+os.environ.get('PYTHONPATH', '')}):
            job = self.submit('lost-before-exec', "from pathlib import Path; Path('unwanted').touch()")
        self.wait_file('launcher-ready')
        self.assertTrue(self.lose_driver(job)['resources_held'])
        following = self.submit('next', 'print(1)')
        self.until(following, lambda x: x.get('waiting_for') == 'occupied_resources')
        (self.root/'launcher-release').touch()
        self.complete(following)
        state = local.inspect(job)
        self.assertEqual(state['status'], 'interrupted')
        self.assertFalse(state['resources_held'])
        self.assertFalse((self.root/'unwanted').exists())

    def test_unreaped_driver_does_not_keep_resources_in_another_client(self):
        job = self.submit('unreaped', 'print(1)')
        # Do not inspect/reap the producer: test the other client's admission,
        # including systems returning EPERM for killpg(0) on a zombie group.
        deadline = time.monotonic()+15
        pid = json.loads((job/'state.json').read_text())['driver']['pid']
        while psutil.Process(pid).status() != psutil.STATUS_ZOMBIE:
            self.assertLess(time.monotonic(), deadline)
            time.sleep(.02)
        client = subprocess.run([sys.executable, '-B', '-c',
            'import sys,json;from autotqft.execution import local;print(json.dumps(local.inspect(sys.argv[1])))',
            str(job)], capture_output=True, text=True, timeout=5, check=True)
        state = json.loads(client.stdout)
        self.assertEqual(state['status'], 'completed')
        self.assertFalse(state['resources_held'])
        self.complete(self.submit('next', 'print(1)'))

    def test_wrong_process_birth_binding_does_not_signal_another_command(self):
        old = self.submit('old', 'print(1)'); self.complete(old)
        other = self.submit('other', 'import time; time.sleep(60)', memory_bytes=40)
        state = self.until(other, lambda x: x['status'] == 'running')
        saved = json.loads((old/'state.json').read_text())
        saved.update(status='running', driver=dict(state['driver'], created_at=0))
        (old/'state.json').write_text(json.dumps(saved))
        local.stop(old, force=True)
        self.assertEqual(local.inspect(other)['status'], 'running')
        self.assertEqual(local.inspect(old)['status'], 'stopped')

    def test_logs_and_stdin_do_not_depend_on_a_live_client(self):
        job = self.submit('io', "import sys; print(len(sys.stdin.read())); sys.stdout.write('x'*2000000)")
        state = self.complete(job)
        self.assertEqual((job/'output.log').stat().st_size, 2000002)
        self.assertNotIn('x'*100, json.dumps(state))

    def test_declared_estimate_is_not_a_process_memory_kill_limit(self):
        job = self.submit('estimate', "a=bytearray(4*1024*1024); print(len(a))", memory_bytes=1)
        state = self.complete(job)
        self.assertGreater(state['usage']['max_rss_bytes'], state['request']['memory_bytes'])

    def test_configured_capacity_has_no_repository_fixed_ceiling(self):
        local.configure(self.pool, memory_bytes=96*2**30, threads=2)
        job = self.submit('declared-large', 'print(1)', memory_bytes=48*2**30)
        state = self.complete(job)
        self.assertEqual(state['request']['memory_bytes'], 48*2**30)

    def test_running_request_cannot_silently_change_occupation(self):
        code = 'import time; time.sleep(60)'
        job = self.submit('fixed', code)
        self.until(job, lambda x: x['status'] == 'running')
        with self.assertRaisesRegex(ValueError, 'waiting'):
            self.submit('fixed', code, memory_bytes=20)
        self.assertEqual(local.inspect(job)['occupied']['memory_bytes'], 60)

    def test_command_arguments_are_not_shell_code(self):
        argument = "spaces ; $(touch unwanted) `touch unwanted` ' \""
        command = (sys.executable, '-c', 'import json,sys; print(json.dumps(sys.argv[1:]))', argument, '')
        job = local.submit(self.pool, 'argv', command,
                           cwd=self.root, memory_bytes=60, threads=1)
        self.jobs.append(job); self.complete(job)
        self.assertEqual(json.loads((job/'output.log').read_text()), [argument, ''])
        self.assertEqual(local.inspect(job)['request']['command'], list(command))
        self.assertFalse((self.root/'unwanted').exists())

    def test_native_command_preserves_subprocess_signal_defaults(self):
        command = ['/bin/sh', '-c', 'kill -PIPE $$; printf survived']
        reference = subprocess.run(command, capture_output=True)
        self.assertEqual(reference.returncode, -signal.SIGPIPE)
        job = local.submit(self.pool, 'native-signals', command, cwd=self.root,
                           memory_bytes=60, threads=1)
        self.jobs.append(job)
        state = self.until(job, lambda x: x['status'] in local.TERMINAL)
        self.assertEqual(state['returncode'], reference.returncode)
        self.assertEqual((job/'output.log').read_bytes(), reference.stdout)

    def test_native_locale_matches_inherited_and_explicit_environment(self):
        command=['/bin/sh','-c',
            'printf "%s\\n" "${LANG+x}:$LANG" "${LC_CTYPE+x}:$LC_CTYPE" "${LC_ALL+x}:$LC_ALL"']
        cases=[(None,{}), ('',{}), ('C',{}), ('POSIX',{}),
               (None,{'LC_CTYPE':'C'}), ('C',{'LC_CTYPE':''}),
               (None,{'LANG':'C'}), ('C',{'LC_ALL':'C','LANG':'POSIX'})]
        for index,(inherited,overrides) in enumerate(cases):
            with self.subTest(case=index):
                with patch.dict(os.environ,{'LANG':'C'}):
                    os.environ.pop('LC_ALL',None)
                    if inherited is None: os.environ.pop('LC_CTYPE',None)
                    else: os.environ['LC_CTYPE']=inherited
                    reference=subprocess.run(command,env=dict(os.environ,**overrides),capture_output=True)
                    job=local.submit(self.pool,f'locale-{index}',command,cwd=self.root,
                                     memory_bytes=60,threads=1,env=overrides)
                    self.jobs.append(job)
                state=self.until(job,lambda x:x['status'] in local.TERMINAL and not x['resources_held'])
                self.assertEqual(state['returncode'],reference.returncode)
                self.assertEqual((job/'output.log').read_bytes(),reference.stdout)

    def test_scientific_python_settings_do_not_configure_the_command_bootstrap(self):
        command=['/bin/sh','-c','printf "%s\\n" "$PYTHONHOME" "$PYTHONPATH" "$OMP_NUM_THREADS"; exit 17']
        job=local.submit(self.pool,'non-python',command,cwd=self.root,memory_bytes=60,threads=1,
                         env={'PYTHONHOME':'not-a-python-home','PYTHONPATH':'not-a-python-path',
                              'OMP_NUM_THREADS':'99'})
        self.jobs.append(job)
        state=self.until(job,lambda x:x['status'] in local.TERMINAL and not x['resources_held'])
        self.assertEqual(state['returncode'],17)
        self.assertEqual((job/'output.log').read_text().splitlines(),
                         ['not-a-python-home','not-a-python-path','1'])

    def test_owner_selection_does_not_change_originals_or_disappear_on_resize(self):
        job = self.submit('original-owner', 'print("original")')
        before = self.until(job, lambda x: not x['resources_held'] and not x['driver_alive'])
        # Configuration/old-original semantics are portable. Native namespace
        # execution is exercised separately on an actual qualified Linux host.
        with patch.object(local.sys, 'platform', 'linux'):
            local.configure(self.pool, memory_bytes=100, threads=2, bubblewrap=sys.executable)
        selected = json.loads((self.pool/'execution.json').read_text())
        local.configure(self.pool, memory_bytes=200, threads=2)
        self.assertEqual(json.loads((self.pool/'execution.json').read_text()), selected)
        repeated = self.submit('original-owner', 'print("original")')
        self.assertEqual(repeated, job)
        after = local.inspect(job)
        self.assertEqual(after['driver'], before['driver'])
        self.assertEqual(after['request'], before['request'])
        self.assertFalse(after['driver_alive'])
        self.assertEqual((job/'output.log').read_text(), 'original\n')

    def test_waiting_corrections_keep_original_owner_after_pool_reconfiguration(self):
        for key, before, corrected in [('memory_bytes', 101, 102), ('threads', 3, 4)]:
            with self.subTest(requirement=key):
                with patch.object(local.sys, 'platform', 'linux'):
                    local.configure(self.pool, memory_bytes=100, threads=2, bubblewrap=sys.executable)
                requirements = {'memory_bytes': 60, 'threads': 1, key: before}
                job = self.submit('keep-owner-'+key, 'print(1)', **requirements)
                initial = self.until(job, lambda x: x.get('waiting_for') == 'request_exceeds_allocation')
                original = local.request(self.pool, job.name)
                # The pool's next-job selection changes, not this original's.
                with patch.object(local.sys, 'platform', 'linux'):
                    local.configure(self.pool, memory_bytes=100, threads=2, bubblewrap='/bin/sh')
                self.assertEqual(self.submit(job.name, 'print(1)', **requirements), job)
                self.assertEqual(local.request(self.pool, job.name), original)
                requirements[key] = corrected
                self.assertEqual(self.submit(job.name, 'print(1)', **requirements), job)
                self.assertEqual(local.request(self.pool, job.name), dict(original, **requirements))
                self.assertEqual(local.inspect(job)['driver'], initial['driver'])

    def test_legacy_waiting_correction_does_not_adopt_new_pool_owner(self):
        job = self.submit('legacy-owner', 'print("legacy")', memory_bytes=101)
        initial = self.until(job, lambda x: x.get('waiting_for') == 'request_exceeds_allocation')
        with local._lock(self.pool):
            original = json.loads((job/'request.json').read_text())
            original.pop('execution')  # Retained request from before owner selection existed.
            local._write(job/'request.json', original)
        with patch.object(local.sys, 'platform', 'linux'):
            local.configure(self.pool, memory_bytes=100, threads=2, bubblewrap=sys.executable)
        self.assertEqual(self.submit(job.name, 'print("legacy")', memory_bytes=90), job)
        completed = self.complete(job)
        self.assertEqual(completed['request'], dict(original, memory_bytes=90))
        self.assertEqual(completed['driver'], initial['driver'])
        self.assertEqual((job/'output.log').read_text(), 'legacy\n')

    @unittest.skipUnless(sys.platform == 'linux', 'Actual rejecting namespace owner requires Linux.')
    def test_waiting_corrections_cannot_bypass_rejecting_owner(self):
        reject = self.root/'reject-owner'
        reject.write_text('#!/bin/sh\nexit 73\n')
        reject.chmod(0o700)
        for key, value in [('memory_bytes', 101), ('threads', 3)]:
            with self.subTest(requirement=key):
                local.configure(self.pool, memory_bytes=100, threads=2, bubblewrap=reject)
                code = "from pathlib import Path;Path('unwanted-"+key+"').touch()"
                job = self.submit('reject-'+key, code, **{key: value})
                initial = self.until(job, lambda x: x.get('waiting_for') == 'request_exceeds_allocation')
                local.configure(self.pool, memory_bytes=100, threads=2, bubblewrap='/bin/sh')
                self.assertEqual(self.submit(job.name, code), job)
                ended = self.until(job, lambda x: not x['driver_alive'] and not x['resources_held'])
                self.assertEqual(ended['status'], 'failed')
                self.assertEqual(ended['request']['execution'], initial['request']['execution'])
                self.assertEqual(ended['driver'], initial['driver'])
                self.assertFalse((self.root/('unwanted-'+key)).exists())

    def namespace_pool(self):
        if sys.platform != 'linux':
            self.skipTest('Actual PID-namespace qualification requires Linux.')
        launcher = shutil.which(os.environ.get('AUTOTQFT_TEST_BWRAP', 'bwrap'))
        if launcher is None:
            self.skipTest('No selected bubblewrap runtime for native namespace qualification.')
        local.configure(self.pool, memory_bytes=100, threads=2, bubblewrap=launcher)

    def test_unknown_owner_refuses_new_work_but_keeps_original_access(self):
        job = self.submit('retained-original', 'print("retained")')
        before = self.until(job, lambda x: not x['driver_alive'] and not x['resources_held'])
        for execution in [{'ownership':'unsupported-owner'},
                          {'ownership':'pid_namespace','bubblewrap':'bwrap'},
                          {'ownership':'pid_namespace','bubblewrap':None}]:
            with self.subTest(execution=execution):
                (self.pool/'execution.json').write_text(json.dumps(execution))
                with self.assertRaisesRegex(ValueError, 'ownership'):
                    self.submit('unstarted', "from pathlib import Path;Path('unwanted').touch()")
                self.assertFalse((self.pool/'jobs/unstarted').exists())
                self.assertFalse((self.root/'unwanted').exists())
        repeated = self.submit('retained-original', 'print("retained")')
        self.assertEqual(repeated, job)
        self.assertEqual(local.inspect(job)['driver'], before['driver'])

    def test_namespace_owner_preserves_signals_and_ordinary_large_exit(self):
        self.namespace_pool()
        for index, (code, expected) in enumerate([
            ('raise SystemExit(137)', 137),
            ('import os,signal;os.kill(os.getpid(),signal.SIGKILL)', -signal.SIGKILL),
            ('import os,signal;os.kill(os.getpid(),signal.SIGTERM)', -signal.SIGTERM),
        ]):
            with self.subTest(expected=expected):
                job = self.submit('native-exit-'+str(index), code)
                state = self.until(job, lambda x: not x['driver_alive'] and not x['resources_held'])
                self.assertEqual(state['status'], 'failed')
                self.assertEqual(state['returncode'], expected)
                self.assertEqual(state['owner_returncode'], 0)

    def test_namespace_owner_charges_detached_child_until_force_stop(self):
        self.check_namespace_child_occupation('initial')

    def test_corrected_namespace_owner_charges_detached_child_until_force_stop(self):
        for key, value in [('memory_bytes', 101), ('threads', 3)]:
            with self.subTest(requirement=key):
                self.check_namespace_child_occupation(key, **{key: value})

    def check_namespace_child_occupation(self, label, **initial_requirements):
        self.namespace_pool()
        child = ('import signal,time;from pathlib import Path;'
                 'signal.signal(signal.SIGTERM,signal.SIG_IGN);'
                 "Path('namespace-child-ready-"+label+"').touch();time.sleep(60)")
        code = ('import subprocess,sys;p=subprocess.Popen([sys.executable,"-c",'
                +repr(child)+'],start_new_session=True);p.wait()')
        job = self.submit('namespace-parent-'+label, code, **initial_requirements)
        if initial_requirements:
            pending = self.until(job, lambda x: x.get('waiting_for') == 'request_exceeds_allocation')
            local.configure(self.pool, memory_bytes=100, threads=2, bubblewrap='/bin/sh')
            self.assertEqual(self.submit(job.name, code), job)
            self.assertEqual(local.request(self.pool, job.name)['execution'], pending['request']['execution'])
        self.wait_file('namespace-child-ready-'+label)
        before = local.inspect(job)
        if initial_requirements:
            self.assertEqual(before['driver'], pending['driver'])
            self.namespace_pool()  # Restore the qualified choice for the successor.
        identities = [(p.pid, p.create_time()) for p in
                      psutil.Process(before['owner']['pid']).children(recursive=True)]
        self.assertGreaterEqual(len(identities), 2)
        local.stop(job)
        retained = self.until(job, lambda x: x['status'] == 'interrupted')
        self.assertTrue(retained['resources_held'])
        marker = 'successor-ready-'+label
        successor = self.submit('namespace-successor-'+label, "from pathlib import Path;Path("+repr(marker)+").touch()")
        self.until(successor, lambda x: x.get('waiting_for') == 'occupied_resources')
        self.assertFalse((self.root/marker).exists())
        local.stop(job, force=True)
        self.until(job, lambda x: not x['resources_held'] and not x['driver_alive'])
        self.complete(successor)
        for pid, created in identities:
            try:
                process = psutil.Process(pid)
                self.assertTrue(process.create_time() != created or process.status() == psutil.STATUS_ZOMBIE)
            except psutil.NoSuchProcess:
                pass

    def test_namespace_payload_does_not_start_before_owner_publication(self):
        self.namespace_pool()
        launcher = json.loads((self.pool/'execution.json').read_text())['bubblewrap']
        wrapper = self.root/'delayed-owner'
        wrapper.write_text('#!'+sys.executable+'\nimport os,sys,time\nfrom pathlib import Path\n'
            "Path('launcher-ready').touch()\n"
            "while not Path('allow-launch').exists():time.sleep(.01)\n"
            'os.execv('+repr(launcher)+',['+repr(launcher)+',*sys.argv[1:]])\n')
        wrapper.chmod(0o700)
        local.configure(self.pool, memory_bytes=100, threads=2, bubblewrap=wrapper)
        job = self.submit('before-publication', "from pathlib import Path;Path('forbidden-payload').touch()")
        self.wait_file('launcher-ready')
        driver = local.inspect(job)['driver']
        owned = []
        try:
            # Admission is finished. Hold only the next state-publication lock
            # while the real runtime creates its gated namespace.
            with local._lock(self.pool):
                (self.root/'allow-launch').touch()
                deadline = time.monotonic()+10
                while not owned:
                    for process in psutil.Process(driver['pid']).children(recursive=True):
                        try:
                            if os.readlink('/proc/'+str(process.pid)+'/ns/pid') != os.readlink('/proc/self/ns/pid'):
                                owned.append((process.pid, process.create_time()))
                        except (FileNotFoundError, psutil.NoSuchProcess):
                            pass
                    self.assertLess(time.monotonic(), deadline)
                    time.sleep(.01)
                self.assertNotIn('owner', local.inspect(job))
                self.assertFalse((self.root/'forbidden-payload').exists())
                os.kill(driver['pid'], signal.SIGKILL)
            self.until(job, lambda x: not x['driver_alive'] and not x['resources_held'])
            self.assertFalse((self.root/'forbidden-payload').exists())
            repeated = self.submit('before-publication', "from pathlib import Path;Path('forbidden-payload').touch()")
            self.assertEqual(repeated, job)
            self.assertEqual(local.inspect(job)['driver'], driver)
        finally:
            (self.root/'allow-launch').touch()
            local.stop(job, force=True)
            for pid, created in owned:
                try:
                    process = psutil.Process(pid)
                    if process.create_time() == created:
                        process.kill()
                except psutil.NoSuchProcess:
                    pass

    def test_scientific_startup_hook_runs_only_in_the_selected_program(self):
        site=self.root/'science-site'; site.mkdir()
        marker=self.root/'scientific-starts'
        (site/'sitecustomize.py').write_text(
            'from pathlib import Path\nwith Path('+repr(str(marker))+').open("a") as stream: stream.write("started\\n")\n')
        job=self.submit('startup-owner','print("science")',env={'PYTHONPATH':str(site)})
        self.complete(job)
        self.assertEqual(marker.read_text().splitlines(),['started'])
        self.assertEqual((job/'output.log').read_text(),'science\n')


class LocalFinalizationTest(unittest.TestCase):
    def drive_with_unavailable_observation(self, code, *, missing_cwd=False):
        with tempfile.TemporaryDirectory(prefix='autotqft-finalization-') as directory:
            root = Path(directory)
            pool = local.configure(root/'pool', memory_bytes=100, threads=2)
            job = pool/'jobs'/'command'
            job.mkdir()
            # A submitted working directory can disappear before admission.
            cwd = root/'missing' if missing_cwd else root
            local._write(job/'request.json', dict(command=[sys.executable, '-c', code],
                cwd=str(cwd), env={}, memory_bytes=60, threads=1))
            local._write(job/'state.json', dict(status='waiting', submitted_at=time.time()))
            # Run the actual driver and command in a new session. Only deny
            # process enumeration at finalization; no liveness check is waived.
            error = ('psutil.AccessDenied(msg="final observation denied")' if missing_cwd
                     else 'PermissionError("final observation denied")')
            driver = ('import runpy,sys,psutil\nfrom pathlib import Path\n'
                      'from unittest.mock import patch\n'
                      'source=sys.argv.pop(1)\nsys.path.insert(0,str(Path(source).parent))\n'
                      'with patch("psutil.pids",side_effect='+error+'):\n'
                      '    runpy.run_path(source,run_name="__main__")\n')
            result = subprocess.run([sys.executable, '-B', '-c', driver,
                str(Path(local.__file__).resolve()), json.dumps(os.environ.get('LC_CTYPE')), str(job)],
                start_new_session=True, capture_output=True, text=True, timeout=15)
            self.assertEqual(result.returncode, 0, result.stderr)
            state_bytes = (job/'state.json').read_bytes()
            state = json.loads(state_bytes)
            self.assertEqual(state['status'], 'interrupted')
            self.assertIn('final observation denied', state['finalization_error'])
            self.assertGreaterEqual(state['finished_at'], state['submitted_at'])
            self.assertEqual(local._read(pool/'active.json'), [job.name])
            # An unavailable later observation still refuses to infer release.
            with patch.object(local, '_group_alive', side_effect=PermissionError('still unavailable')):
                with self.assertRaisesRegex(PermissionError, 'still unavailable'):
                    local.inspect(job)
                with self.assertRaisesRegex(PermissionError, 'still unavailable'):
                    local._occupied(pool)
            self.assertEqual((job/'state.json').read_bytes(), state_bytes)
            observed = local.inspect(job)
            self.assertEqual(observed['status'], 'interrupted')
            self.assertFalse(observed['driver_alive'])
            self.assertFalse(observed['resources_held'])
            self.assertEqual(observed['finalization_error'], state['finalization_error'])
            # Retaining measured facts does not upgrade cost completeness.
            self.assertFalse(observed['cost']['command_finished'])
            self.assertFalse(observed['cost']['elapsed_complete'])
            return state, observed, (job/'output.log').read_text()

    def test_native_exit_and_usage_survive_final_observation_failure(self):
        for code, ending in ((0, 'sys.exit(0)'), (7, 'sys.exit(7)'),
                             (-signal.SIGTERM, 'os.kill(os.getpid(),signal.SIGTERM)')):
            with self.subTest(returncode=code):
                state, observed, output = self.drive_with_unavailable_observation(
                    'import os,signal,sys;print("payload ran",flush=True);'+ending)
                self.assertEqual(output, 'payload ran\n')
                self.assertEqual(state['returncode'], code)
                self.assertEqual(observed['returncode'], code)
                self.assertNotIn('execution_error', state)
                self.assertGreater(state['usage']['elapsed_seconds'], 0)
                for key in ('user_cpu_seconds', 'system_cpu_seconds', 'max_rss_bytes'):
                    self.assertGreaterEqual(state['usage'][key], 0)
                self.assertEqual(observed['usage'], state['usage'])
                self.assertEqual(observed['cost']['elapsed_seconds'], state['usage']['elapsed_seconds'])

    def test_launch_error_survives_separate_final_observation_failure(self):
        state, observed, output = self.drive_with_unavailable_observation(
            'print("must not run")', missing_cwd=True)
        self.assertEqual(output, '')
        self.assertIn('missing', state['execution_error'])
        self.assertEqual(observed['execution_error'], state['execution_error'])
        self.assertNotIn('returncode', state)
        self.assertNotIn('usage', state)
        self.assertIsNone(observed['cost']['elapsed_seconds'])


if __name__ == '__main__':
    unittest.main()
