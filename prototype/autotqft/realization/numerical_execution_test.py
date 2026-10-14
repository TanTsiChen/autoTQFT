"""Actual local-backend lifetime, allocation, control and numerical handoff checks."""

from autotqft.realization import legacy_study_test_support

import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import time
from types import SimpleNamespace
import unittest
from unittest.mock import patch
import uuid

from autotqft.realization import numerical_execution as execution


REPO = Path(__file__).resolve().parents[3]
MIB = 1024 ** 2


def wait_for(predicate, seconds=20):
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        value = predicate()
        if value:
            return value
        time.sleep(.1)
    raise AssertionError("The bounded backend control did not reach its expected state.")


class ExecutionTest(unittest.TestCase):
    def setUp(self):
        parent = os.environ.get("AUTOTQFT_C_TEST_OUTPUT")
        self.root = Path(tempfile.mkdtemp(prefix=self._testMethodName + "-", dir=parent)).resolve()
        if parent is None:
            self.addCleanup(lambda: __import__("shutil").rmtree(self.root))
        self.pool = execution.LocalExecution.create(self.root / "pool", threads=2, memory_bytes=1024 * MIB)
        self.source = self.root / "source"
        self.source.mkdir()
        self.jobs = []

    def tearDown(self):
        for job in self.jobs:
            view = self.pool.inspect(job, log_bytes=0)
            if view["backend"] == "running":
                self.intervene(job, "cancel")
                try:
                    self.done(job)
                except AssertionError:
                    # Only this test's dedicated backend is eligible for fault cleanup.
                    subprocess.run([self.pool.config["tmux"], "kill-session", "-t", "=" + job],
                                   capture_output=True, timeout=5)
            subprocess.run([self.pool.config["tmux"], "kill-session", "-t", "=" + job],
                           capture_output=True, timeout=5)

    def prepare(self, code="from pathlib import Path\nPath('answer').write_text('ok')\n", *,
                stages=None, threads=1, memory=256 * MIB, wall=15, review=None):
        name = uuid.uuid4().hex + ".py"
        (self.source / name).write_text(code)
        if stages is None:
            stages = [{"id": "calculate", "argv": ["python", "../source/" + name],
                       "required_outputs": ["answer"]}]
        request = self.pool.prepare(source_root=self.source, source_paths=[name], inputs={}, stages=stages,
                                    threads=threads, memory_bytes=memory, wall_seconds=wall,
                                    review_after_seconds=review)
        self.jobs.append(request["job"])
        return request["job"]

    def done(self, job):
        def ready():
            view = self.pool.reconcile(job)
            state = view["last_observation"]["state"]
            return view if state in execution.TERMINAL and not view["reservation_held"] else None
        return wait_for(ready)

    def work(self, job):
        return self.pool._job(job) / "work"

    def test_inspection_keeps_dispatched_authorization_and_grant(self):
        job = self.prepare("from pathlib import Path\nimport time\nwhile not Path('release').exists(): time.sleep(.01)\nPath('answer').touch()\n",
                           memory=128*MIB)
        update = {'memory_bytes': 256*MIB, 'threads': 1, 'reason': 'Explicit original grant ceiling.'}
        self.pool.submit(job, authorization=update)
        changed = {'memory_bytes': 64*MIB, 'threads': 2, 'reason': 'A later connection applies only to pending work.'}
        view = self.pool.inspect(job, authorization=changed)
        self.assertEqual(view['execution_authorization']['limits']['memory_bytes'], 256*MIB)
        self.assertEqual(view['execution_authorization']['scope'], 'dispatched_execution')
        self.assertEqual(view['allocation']['memory_bytes'], 128*MIB)
        (self.work(job)/'release').touch()
        self.done(job)
        view = self.pool.inspect(job, authorization=changed)
        self.assertEqual(view['execution_authorization']['scope'], 'completed_execution')
        self.assertEqual(view['memory_capacity_bytes'], 256*MIB)
        self.assertEqual(view['allocation']['memory_bytes'], 128*MIB)

    def test_revised_requirements_reuse_the_frozen_waiting_request(self):
        job = self.prepare(memory=2*1024*MIB)
        original = (self.pool._job(job)/'request.json').read_bytes()
        view = self.pool.submit(job)
        self.assertEqual(view['last_observation']['state'], 'PREPARED')
        self.assertEqual(view['last_observation']['reason'], 'memory_requirements_need_review')
        self.assertFalse((self.pool._job(job)/'result.json').exists())
        self.pool.submit(job, memory_bytes=256*MIB)
        terminal = self.done(job)
        self.assertEqual(terminal['last_observation']['state'], 'SUCCEEDED')
        self.assertEqual(terminal['allocation']['memory_bytes'], 256*MIB)
        self.assertEqual(terminal['initial_memory_estimate_bytes'], 2*1024*MIB)
        self.assertEqual((self.pool._job(job)/'request.json').read_bytes(), original)
        self.assertEqual(self.work(job).joinpath('answer').read_text(), 'ok')
        dispatch = execution._read(self.pool._job(job)/'dispatch.json')
        self.assertEqual(len(dispatch['memory_estimate_revisions']), 1)
        with self.assertRaisesRegex(ValueError, 'before dispatch'):
            self.pool.submit(job, memory_bytes=512*MIB)

    def test_changed_pool_capacity_preserves_and_later_admits_prepared_science(self):
        job = self.prepare(threads=2)
        before = self.pool.prepared(job)['request']
        settings = self.pool.config
        settings['threads'] = 1
        execution._write(self.pool.root/'pool.json', settings, replace=True)
        self.assertEqual(self.pool.resources()['pool_capacity']['threads'], 1)
        view = self.pool.submit(job)
        self.assertEqual(view['last_observation']['state'], 'PREPARED')
        self.assertEqual(view['last_observation']['reason'], 'thread_requirements_need_review')
        self.assertFalse((self.pool._job(job)/'result.json').exists())
        settings['threads'] = 4
        execution._write(self.pool.root/'pool.json', settings, replace=True)
        self.assertEqual(self.pool.resources()['pool_capacity']['threads'], 4)
        self.pool.submit(job)
        self.assertEqual(self.done(job)['last_observation']['state'], 'SUCCEEDED')
        self.assertEqual(self.pool.prepared(job)['request'], before)
        self.assertEqual(self.pool.collect(job)['result']['state'], 'SUCCEEDED')

    def test_running_numerical_stages_keep_their_runtime_when_pool_capacity_changes(self):
        import numpy as np
        calculation = """import json,os,sys,time
from pathlib import Path
import numpy as np
h = np.array([[1.,1j],[-1j,-1.]], dtype=np.complex128)
energies, states = np.linalg.eigh(h)
assert energies.dtype == np.float64 and states.dtype == np.complex128
assert np.linalg.norm(h@states-states*energies) < 1e-12
record = {'energies':energies.tolist(), 'python':sys.executable,
          'threads':os.environ['OPENBLAS_NUM_THREADS']}
"""
        (self.source/'first.py').write_text(calculation + """
Path('first.json').write_text(json.dumps(record))
while not Path('continue').exists(): time.sleep(.05)
""")
        (self.source/'second.py').write_text(calculation + "Path('second.json').write_text(json.dumps(record))\n")
        for threads in (2, None):
            with self.subTest(threads=threads):
                self.pool = execution.LocalExecution.create(
                    self.root/('stage-pool-'+str(threads)), threads=2, memory_bytes=1024*MIB)
                self.jobs = []
                identity = self.pool.prepare(source_root=self.source, source_paths=['first.py', 'second.py'], inputs={},
                    stages=[{'id': name, 'argv': ['python', '../source/'+name+'.py'],
                             'required_outputs': [name+'.json']} for name in ('first', 'second')],
                    threads=threads, memory_bytes=256*MIB)
                job = identity['job']
                self.jobs.append(job)
                self.pool.submit(job)
                wait_for(lambda: (self.work(job)/'first.json').exists())
                settings = self.pool.config
                settings.update(threads=1, memory_bytes=128*MIB, python='/unused-pool-interpreter')
                with execution._lock(self.pool.root/'admission.lock'):
                    execution._write(self.pool.root/'pool.json', settings, replace=True)
                resources = self.pool.resources()
                self.assertEqual(resources['reserved'], {'threads': 2, 'memory_bytes': 256*MIB})
                self.assertEqual(resources['available']['threads'], 0)
                (self.work(job)/'continue').touch()
                self.assertEqual(self.done(job)['last_observation']['state'], 'SUCCEEDED')
                result = execution.LocalExecution(self.pool.root).collect(job)['result']
                self.assertEqual(result['allocation'], {'threads': 2, 'memory_bytes': 256*MIB})
                self.assertEqual([row['returncode'] for row in result['stages']], [0, 0])
                for name in ('first', 'second'):
                    observed = json.loads((self.work(job)/(name+'.json')).read_text())
                    np.testing.assert_allclose(observed['energies'], [-np.sqrt(2.), np.sqrt(2.)], atol=1e-14, rtol=0.)
                    self.assertEqual(observed['threads'], '2')
                    self.assertEqual(Path(observed['python']), Path(os.path.abspath(sys.executable)))
                self.assertEqual(self.pool.prepared(job)['request'], identity['request'])

    def test_memory_ceiling_survives_pool_growth_without_changing_the_request(self):
        (self.source/'small.py').write_text("from pathlib import Path\nPath('answer').write_text('ok')\n")
        for ceiling in (None, 512*MIB, 128*MIB):
            with self.subTest(ceiling=ceiling):
                settings = self.pool.config
                settings['memory_bytes'] = 128*MIB
                execution._write(self.pool.root/'pool.json', settings, replace=True)
                identity = self.pool.prepare(source_root=self.source, source_paths=['small.py'], inputs={},
                    stages=[{'id': 'small', 'argv': ['python', '../source/small.py'], 'required_outputs': ['answer']}],
                    threads=1, memory_bytes=256*MIB, memory_capacity_bytes=ceiling)
                job = identity['job']
                self.jobs.append(job)
                self.assertEqual(self.pool.submit(job)['last_observation']['state'], 'PREPARED')
                settings['memory_bytes'] = 512*MIB
                execution._write(self.pool.root/'pool.json', settings, replace=True)
                view = self.pool.submit(job)
                if ceiling == 128*MIB:
                    self.assertEqual(view['last_observation']['state'], 'PREPARED')
                    self.assertFalse((self.pool._job(job)/'dispatch.json').exists())
                else:
                    self.assertNotEqual(view['last_observation']['state'], 'PREPARED')
                    self.assertEqual(self.done(job)['last_observation']['state'], 'SUCCEEDED')
                    self.assertEqual(self.work(job).joinpath('answer').read_text(), 'ok')
                self.assertEqual(self.pool.prepared(job)['request'], identity['request'])

    def test_runtime_guard_applies_to_execution_but_not_completed_reads(self):
        job = self.prepare()
        with patch.object(execution, '_runtime', return_value={'different': 'runtime'}):
            with self.assertRaisesRegex(ValueError, 'environment changed'):
                self.pool.submit(job)
        self.assertFalse((self.pool._job(job)/'reservation.json').exists())
        self.pool.submit(job)
        self.assertEqual(self.done(job)['last_observation']['state'], 'SUCCEEDED')
        with patch.object(execution, '_runtime', side_effect=AssertionError('Completed reads do not inspect the current runtime.')):
            self.assertEqual(self.pool.collect(job)['result']['state'], 'SUCCEEDED')

    def test_retained_file_input_is_streamed_and_frozen(self):
        archive = self.root/'state.bin'
        archive.write_bytes(b'original retained state')
        (self.source/'read.py').write_text("from pathlib import Path\nPath('answer').write_bytes(Path('../input/state.bin').read_bytes())\n")
        original_read = Path.read_bytes
        with patch.object(Path, 'read_bytes', autospec=True) as read:
            # Inspect calls without intercepting ordinary source reads.
            def read_small(path):
                if path == archive:
                    raise AssertionError('Archive loaded into a byte string')
                return original_read(path)
            read.side_effect = read_small
            identity = self.pool.prepare(source_root=self.source, source_paths=['read.py'], inputs={'state.bin': archive},
                stages=[{'id': 'read', 'argv': ['python', '../source/read.py'], 'required_outputs': ['answer']}],
                threads=2, memory_bytes=128*MIB)
        self.jobs.append(identity['job'])
        original_open, archive_reads = Path.open, []
        def count_archive_reads(path, *args, **kwargs):
            if path.name == 'state.bin':
                archive_reads.append(path)
            return original_open(path, *args, **kwargs)
        with patch.object(Path, 'open', count_archive_reads):
            frozen = self.pool.prepared(identity['job'], load_inputs=False)['inputs']['state.bin']
        self.assertEqual(archive_reads, [frozen])
        self.assertIsInstance(frozen, Path)
        archive.write_bytes(b'changed original source')
        self.pool.submit(identity['job'])
        terminal = self.done(identity['job'])
        self.assertEqual(terminal['last_observation']['state'], 'SUCCEEDED')
        self.assertEqual(self.work(identity['job']).joinpath('answer').read_bytes(), b'original retained state')

    def intervene(self, job, action, identity=None):
        view = self.pool.inspect(job, log_bytes=0)
        return self.pool.control(job, control_id=identity or uuid.uuid4().hex, action=action,
                                 expected_request=view["request"],
                                 observed_at=view["last_observation"]["observed_at"])

    def test_submitter_death_clean_environment_and_dependent_stages(self):
        first = """import os,time,json
from pathlib import Path
assert not any(k in os.environ for k in ('HOME','CODEX_HOME','OPENAI_API_KEY','HTTPS_PROXY','AUTOTQFT_NUMERICAL_TASK'))
assert all(os.environ[k]=='1' for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS'))
Path('entered').write_text('one invocation')
print('first stage entered',flush=True)
time.sleep(.8)
Path('answer').write_text('provider-independent')
"""
        first_name = "first.py"
        (self.source / first_name).write_text(first)
        stages = [{"id": "first", "argv": ["python", "../source/first.py"], "required_outputs": ["answer"]},
                  {"id": "dependent", "argv": ["python", "-c", "from pathlib import Path; assert Path('answer').read_text()=='provider-independent'; Path('dependent').write_text('checked')"],
                   "required_outputs": ["dependent"]}]
        request = self.pool.prepare(source_root=self.source, source_paths=[first_name], inputs={}, stages=stages,
                                    threads=1, memory_bytes=256 * MIB, wall_seconds=15)
        job = request["job"]
        self.jobs.append(job)
        # A real disposable client is killed after admission without returning an acknowledgement.
        client = "from autotqft.realization.numerical_execution import LocalExecution; import os,signal,sys; LocalExecution(sys.argv[1]).submit(sys.argv[2]); os.kill(os.getpid(),signal.SIGKILL)"
        result = subprocess.run([sys.executable, "-B", "-c", client, str(self.pool.root), job],
                                env={**os.environ, "PYTHONPATH": str(REPO / "prototype"),
                                     "OPENAI_API_KEY": "TEST_ONLY",
                                     "HTTPS_PROXY": "https://provider-unavailable.invalid"},
                                capture_output=True, timeout=15)
        self.assertEqual(result.returncode, -signal.SIGKILL, result.stderr.decode())
        self.pool.submit(job)
        self.assertEqual(self.done(job)["last_observation"]["state"], "SUCCEEDED")
        first_collect = self.pool.collect(job)
        second_collect = execution.LocalExecution(self.pool.root).collect(job)
        self.assertEqual(first_collect, second_collect)
        self.assertEqual([r["id"] for r in first_collect["result"]["stages"]], ["first", "dependent"])
        self.assertEqual(self.work(job).joinpath("dependent").read_text(), "checked")
        before = (self.pool._job(job) / "started.json").read_bytes()
        self.pool.submit(job)
        self.assertEqual(before, (self.pool._job(job) / "started.json").read_bytes())

    def test_actual_launch_acknowledgement_loss_does_not_redispatch(self):
        job = self.prepare()
        original = subprocess.run
        launches = []
        def lose(argv, **kwargs):
            result = original(argv, **kwargs)
            if "new-session" in argv:
                launches.append(argv)
                raise subprocess.TimeoutExpired(argv, 5)
            return result
        with patch.object(execution.subprocess, "run", side_effect=lose):
            self.pool.submit(job)
            self.pool.submit(job)
        self.assertEqual(len(launches), 1)
        self.assertEqual(self.done(job)["last_observation"]["state"], "SUCCEEDED")

    def test_unknown_dispatch_is_not_retried_or_released_from_empty_backend_query(self):
        job = self.prepare()
        original = subprocess.run
        launches = []
        def absent(argv, **kwargs):
            if "new-session" in argv:
                launches.append(argv)
                raise subprocess.TimeoutExpired(argv, 5)
            return original(argv, **kwargs)
        with patch.object(execution.subprocess, "run", side_effect=absent):
            self.pool.submit(job)
            view = self.pool.submit(job)
        self.assertEqual(len(launches), 1)
        self.assertEqual(view["last_observation"]["state"], "SUBMISSION_UNKNOWN")
        self.assertTrue(view["reservation_held"])
        with self.assertRaises(ValueError):
            self.pool.collect(job)

    def test_interruption_between_reservation_and_dispatch_remains_unknown(self):
        job = self.prepare()
        original = execution._write
        def interrupted(path, value, **kwargs):
            if path.name == 'dispatch.json':
                raise OSError('interrupted after reservation')
            return original(path, value, **kwargs)
        with patch.object(execution, '_write', side_effect=interrupted):
            with self.assertRaises(OSError):
                self.pool.submit(job)
        reserved = (self.pool._job(job)/'reservation.json').read_bytes()
        original_run = subprocess.run
        def no_launch(argv, **kwargs):
            self.assertNotIn('new-session', argv)
            return original_run(argv, **kwargs)
        with patch.object(execution.subprocess, 'run', side_effect=no_launch):
            view = self.pool.submit(job)
        self.assertEqual(view['last_observation']['state'], 'SUBMISSION_UNKNOWN')
        self.assertTrue(view['reservation_held'])
        self.assertEqual((self.pool._job(job)/'reservation.json').read_bytes(), reserved)

    def test_foreign_dependencies_and_queued_jobs_keep_their_original_owner(self):
        job = self.prepare()
        directory = self.pool._job(job)
        request = execution._read(directory/'request.json')
        execution._write(directory/'request.json', {**request, 'dependencies': [{'job': 'unavailable'}]}, replace=True)
        with self.assertRaisesRegex(ValueError, 'original backend'):
            self.pool.submit(job)
        self.assertFalse((directory/'reservation.json').exists())
        execution._write(directory/'queue.json', {'submitted_at': 1.})
        execution._write(directory/'state.json', {'state': 'QUEUED', 'observed_at': 1.}, replace=True)
        before = execution._inventory(directory)
        self.assertEqual(self.pool.submit(job)['last_observation']['state'], 'QUEUED')
        after = execution._inventory(directory)
        self.assertEqual(before, after)

    def test_stop_and_cancel_retain_reason_without_scheduling_another_review(self):
        for action, state in (('stop', 'STOPPED'), ('cancel', 'CANCELLED')):
            with self.subTest(action=action):
                job = self.prepare(memory=2*1024*MIB)
                waiting = self.pool.submit(job)
                kwargs = {'action': action, 'control_id': uuid.uuid4().hex,
                          'expected_request': waiting['request'],
                          'observed_at': waiting['last_observation']['observed_at'],
                          'review_notes': 'Inspected requirements; defer this unstarted attempt and retain its question.'}
                for invalid in ({'review_notes': ' '}, {'review_after_seconds': 60}):
                    with self.assertRaises(ValueError):
                        self.pool.control(job, **{**kwargs, **invalid})
                accepted = self.pool.control(job, **kwargs)
                self.assertEqual(accepted['result']['outcome'], 'applied')
                self.assertEqual(self.pool.control(job, **kwargs), accepted)
                self.assertEqual(self.pool.collect(job)['result']['state'], state)
                self.assertEqual(self.pool.inspect(job)['controls'][0]['request']['review_notes'], kwargs['review_notes'])
                self.assertFalse((self.pool._job(job)/'dispatch.json').exists())

    def test_cancel_before_dispatch_and_final_review_do_not_launch_or_rewrite_outputs(self):
        job = self.prepare()
        self.assertEqual(self.intervene(job, 'cancel')['result']['outcome'], 'applied')
        self.assertEqual(self.pool.submit(job)['last_observation']['state'], 'CANCELLED')
        self.assertFalse((self.pool._job(job)/'dispatch.json').exists())
        done = self.prepare()
        self.pool.submit(done)
        view = self.done(done)
        before = self.pool.collect(done)
        result_raw = (self.pool._job(done)/'result.json').read_bytes()
        review = self.pool.control(done, control_id=uuid.uuid4().hex, action='review',
            expected_request=view['request'], observed_at=view['last_observation']['observed_at'],
            review_notes='Read the completed stage and answer output; execution is complete. Numerical quality remains separately assessed.')
        self.assertEqual(review['result']['outcome'], 'applied')
        self.assertIsNone(review['result']['next_review_at'])
        self.assertFalse(self.pool.inspect(done)['review']['due'])
        self.assertEqual(self.pool.collect(done), before)
        self.assertEqual((self.pool._job(done)/'result.json').read_bytes(), result_raw)

    def test_failed_poll_preserves_observation_and_reservation(self):
        job = self.prepare("import time\nfrom pathlib import Path\nwhile not Path('release').exists():\n time.sleep(.01)\nPath('answer').touch()")
        self.pool.submit(job)
        # A child-side marker can precede the driver's first published state.
        # Hold the stage until observation loss is checked against RUNNING.
        wait_for(lambda: self.pool.inspect(job)['last_observation']['state'] == 'RUNNING')
        original = execution._read
        observed = []
        def capture(path):
            value = original(path)
            if path.name == "state.json":
                observed.append(value)
            return value
        with patch.object(execution, "_read", side_effect=capture), \
                patch.object(execution, "_backend", side_effect=OSError("unavailable observation")):
            view = self.pool.inspect(job)
        self.assertEqual(view["observation"], "unavailable")
        self.assertEqual(view["last_observation"], observed[0])
        self.assertTrue(view["reservation_held"])
        (self.work(job) / 'release').touch()
        self.assertEqual(self.done(job)["last_observation"]["state"], "SUCCEEDED")

    def test_intermediate_progress_is_readable_without_a_live_log_consumer(self):
        job = self.prepare("import time\nfrom pathlib import Path\nprint('stage diagnostic',flush=True)\ntime.sleep(1)\nPath('answer').touch()")
        self.pool.submit(job)
        view = wait_for(lambda: (v if 'stage diagnostic' in v['log_tail'] else None)
                        if (v := self.pool.inspect(job)) else None)
        self.assertEqual(view['last_observation']['state'], 'RUNNING')
        self.assertEqual(view['last_observation']['stage'], 'calculate')
        self.assertEqual(view['last_observation']['completed_stages'], 0)
        self.assertEqual(view['allocation']['threads'], 1)
        self.assertGreater(view['last_observation']['sampled_rss_bytes'], 0)
        (self.root / 'intermediate-observation.json').write_bytes(execution._encoded(view))
        self.assertEqual(self.done(job)['last_observation']['state'], 'SUCCEEDED')

    def test_dispatch_transition_during_backend_poll_keeps_fresh_stage_observation(self):
        job = self.prepare()
        directory = self.pool._job(job)
        def transition(*args):
            state = execution._read(directory / "state.json")
            state.update(state="RUNNING", stage="calculate", completed_stages=0,
                         sampled_rss_bytes=1024, observed_at=time.time())
            execution._write(directory / "state.json", state, replace=True)
            (directory / "logs" / "0000.log").write_text("stage diagnostic\n")
            return "running"
        with patch.object(execution, "_backend", side_effect=transition):
            view = self.pool.inspect(job)
        self.assertIn("stage diagnostic", view["log_tail"])
        self.assertEqual(view["last_observation"]["state"], "RUNNING")
        self.assertEqual(view["last_observation"]["stage"], "calculate")

    def test_lost_compute_driver_holds_capacity_until_explicit_stopped_cancel(self):
        job = self.prepare("import time\nfrom pathlib import Path\nPath('entered').touch()\ntime.sleep(30)")
        self.pool.submit(job)
        wait_for(lambda: (self.work(job) / 'entered').exists())
        state = self.pool.inspect(job)['last_observation']
        try:
            os.kill(state['driver_pid'], signal.SIGKILL)
            view = wait_for(lambda: (v if v['backend'] != 'running' else None)
                            if (v := self.pool.reconcile(job)) else None)
            self.assertEqual(view['last_observation']['state'], 'EXECUTION_UNRESOLVED')
            self.assertTrue(view['reservation_held'])
            reservation = (self.pool._job(job) / 'reservation.json').read_bytes()
            with patch.object(execution, 'host_headroom', return_value={
                    'threads': 2, 'available_memory_bytes': 1024 * MIB, 'observed_at': 1.0}):
                resources = self.pool.resources()
            self.assertEqual(resources['reserved'], {'threads': 1, 'memory_bytes': 256 * MIB})
            self.assertEqual(resources['available'], {'threads': 1, 'memory_bytes': 768 * MIB})
            self.assertEqual((self.pool._job(job) / 'reservation.json').read_bytes(), reservation)
            self.assertFalse((self.pool._job(job) / 'released.json').exists())
            with self.assertRaises(ValueError):
                self.pool.collect(job)
            self.assertTrue(self.pool.submit(job)['reservation_held'])
            control = dict(control_id=uuid.uuid4().hex, action='cancel',
                           expected_request=view['request'], observed_at=view['last_observation']['observed_at'])
            self.assertEqual(self.pool.control(job, **control)['result']['outcome'], 'requested')
            self.assertFalse((self.pool._job(job)/'result.json').exists())
            self.assertTrue(self.pool.reconcile(job)['reservation_held'])
        finally:
            # Fault cleanup is explicit and restricted to this disposable stage.
            try:
                os.killpg(state['stage_process_group'], signal.SIGKILL)
            except ProcessLookupError:
                pass
            wait_for(lambda: not any(g == state['stage_process_group'] for _, g, _ in execution._processes()))
        # An unavailable poll, a held execution lock or even a reused recorded
        # PID cannot be taken as proof that all original processes stopped.
        with patch.object(execution, '_backend', side_effect=OSError('poll unavailable')):
            self.assertEqual(self.pool.control(job, **control)['result']['outcome'], 'requested')
        with execution._lock(self.pool._job(job)/'driver.lock'):
            self.assertEqual(self.pool.control(job, **control)['result']['outcome'], 'requested')
        with patch.object(execution, '_processes', return_value=[(state['driver_pid'], 1, 1024)]):
            self.assertEqual(self.pool.control(job, **control)['result']['outcome'], 'requested')
        self.assertFalse((self.pool._job(job)/'result.json').exists())
        self.assertEqual(self.pool.control(job, **control)['result']['outcome'], 'applied')
        self.assertEqual(self.done(job)['last_observation']['state'], 'CANCELLED')
        result = self.pool.collect(job)['result']
        self.assertEqual(result['stages'], [])
        self.assertEqual(result['outputs'], execution._inventory(self.work(job)))
        self.assertIn('entered', result['outputs'])
        self.assertEqual(result['reason'], 'explicit_cancel_after_driver_exit')
        before = (self.pool._job(job)/'result.json').read_bytes()
        self.assertEqual(self.pool.control(job, **control)['result']['outcome'], 'applied')
        self.assertEqual(self.pool.submit(job)['last_observation']['state'], 'CANCELLED')
        self.assertEqual((self.pool._job(job)/'result.json').read_bytes(), before)
        next_job = self.prepare(threads=2)
        self.pool.submit(next_job)
        self.assertEqual(self.done(next_job)['last_observation']['state'], 'SUCCEEDED')

    def test_concurrent_admission_counts_threads_and_releases_after_exit(self):
        from concurrent.futures import ThreadPoolExecutor
        jobs = [self.prepare("import time\nfrom pathlib import Path\ntime.sleep(1.5)\nPath('answer').touch()", threads=2)
                for _ in range(2)]
        with ThreadPoolExecutor(2) as clients:
            views = list(clients.map(self.pool.submit, jobs))
        self.assertEqual(sum(v["reservation_held"] for v in views), 1)
        active = next(job for job, view in zip(jobs, views) if view['reservation_held'])
        deferred = next(job for job in jobs if job != active)
        before = (self.pool._job(deferred)/'request.json').read_bytes()
        self.assertEqual(self.pool.inspect(deferred)['last_observation']['state'], 'PREPARED')
        self.assertEqual(self.done(active)['last_observation']['state'], 'SUCCEEDED')
        # Inspection and released capacity never dispatch prepared work.
        self.assertEqual(self.pool.reconcile(deferred)['last_observation']['state'], 'PREPARED')
        self.assertFalse((self.pool._job(deferred)/'dispatch.json').exists())
        self.pool.submit(deferred)
        self.assertEqual(self.done(deferred)['last_observation']['state'], 'SUCCEEDED')
        self.assertEqual((self.pool._job(deferred)/'request.json').read_bytes(), before)
        self.assertFalse(list(self.pool.root.glob('queue*')))

    def test_lost_multi_stage_driver_does_not_assume_complete_process_accounting(self):
        (self.source/'first.py').write_text(
            "import time\nfrom pathlib import Path\nPath('entered').touch()\ntime.sleep(30)\n")
        (self.source/'second.py').write_text("from pathlib import Path\nPath('answer').touch()\n")
        request = self.pool.prepare(source_root=self.source, source_paths=['first.py', 'second.py'], inputs={},
            stages=[{'id': 'first', 'argv': ['python', '../source/first.py'], 'required_outputs': ['entered']},
                    {'id': 'second', 'argv': ['python', '../source/second.py'], 'required_outputs': ['answer']}],
            threads=1, memory_bytes=256*MIB)
        job = request['job']; self.jobs.append(job)
        self.pool.submit(job)
        state = wait_for(lambda: (v['last_observation'] if v['last_observation']['state']=='RUNNING' else None)
                         if (v := self.pool.inspect(job)) else None)
        try:
            os.kill(state['driver_pid'], signal.SIGKILL)
            wait_for(lambda: self.pool.inspect(job)['backend'] != 'running')
        finally:
            try:
                os.killpg(state['stage_process_group'], signal.SIGKILL)
            except ProcessLookupError:
                pass
            wait_for(lambda: not any(g == state['stage_process_group'] for _, g, _ in execution._processes()))
        # The last durable stage is not an inventory of every possible later
        # stage after a write failure. Explicit cancellation cannot fill it in.
        self.assertEqual(self.intervene(job, 'cancel')['result']['outcome'], 'requested')
        self.assertTrue(self.pool.reconcile(job)['reservation_held'])
        self.assertFalse((self.pool._job(job)/'result.json').exists())
        with self.assertRaises(ValueError):
            self.pool.collect(job)

    def test_memory_reservation_and_fresh_host_headroom_are_independent(self):
        job = self.prepare(memory=1025 * MIB)
        self.assertEqual(self.pool.submit(job)["last_observation"]["state"], "PREPARED")
        second = self.prepare()
        with patch.object(execution, "host_headroom", return_value={"threads": 8, "available_memory_bytes": 1,
                                                                  "observed_at": time.time()}):
            self.assertEqual(self.pool.submit(second)["last_observation"]["state"], "PREPARED")
        self.assertFalse((self.pool._job(second) / "dispatch.json").exists())

    def test_thread_request_is_rechecked_and_reaches_the_compute_process(self):
        code = """import json,os
from pathlib import Path
keys = ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS',
        'VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS')
Path('answer').write_text(json.dumps({key:os.environ[key] for key in keys}))
"""
        job = self.prepare(code, threads=2)
        with patch.object(execution, 'host_headroom', return_value={
                'threads': 1, 'available_memory_bytes': 1024*MIB, 'observed_at': time.time()}):
            self.assertEqual(self.pool.resources()['available']['threads'], 1)
            self.assertEqual(self.pool.submit(job)['last_observation']['state'], 'PREPARED')
        self.assertFalse((self.pool._job(job)/'dispatch.json').exists())
        # Restored capacity permits the same unmodified request.
        before = self.pool.prepared(job)['request']
        self.pool.submit(job)
        self.assertEqual(self.done(job)['last_observation']['state'], 'SUCCEEDED')
        values = json.loads((self.work(job)/'answer').read_text())
        self.assertEqual(values, dict.fromkeys(execution.THREAD_ENV, '2'))
        self.assertEqual(self.pool.prepared(job)['request'], before)

    def test_mixed_job_thread_allocations_share_one_pool(self):
        self.pool = execution.LocalExecution.create(self.root/'mixed-pool', threads=3,
                                                   memory_bytes=1024*MIB)
        code = """import json,os,subprocess,sys,time
from pathlib import Path
keys = ('AUTOTQFT_EXECUTION_THREADS','OMP_NUM_THREADS','OPENBLAS_NUM_THREADS',
        'MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS')
Path('entered').write_text(json.dumps({key:os.environ[key] for key in keys}))
while not Path('release').exists():
    time.sleep(.05)
descendant = subprocess.check_output([sys.executable, '-B', '-c',
    "import json,os; print(json.dumps({key:os.environ[key] for key in " + repr(keys) + "}))"],
    text=True, timeout=5)
Path('answer').write_text(json.dumps({'current':{key:os.environ[key] for key in keys},
                                     'descendant':json.loads(descendant)}))
"""
        keys = ('AUTOTQFT_EXECUTION_THREADS', *execution.THREAD_ENV)
        caller_threads = {key:str(index+7) for index,key in enumerate(keys)}
        # Conflicting caller values must neither select grants nor be overwritten.
        with patch.dict(os.environ, caller_threads):
            jobs = [self.prepare(code, threads=threads) for threads in (1, 2)]
            for job in jobs:
                self.pool.submit(job)
                wait_for(lambda: (self.work(job)/'entered').exists())
            resources = self.pool.resources()
            self.assertEqual(resources['reserved']['threads'], 3)
            self.assertEqual(resources['available']['threads'], 0)
            overflow = self.prepare(threads=None)
            original = self.pool.prepared(overflow)['request']
            self.assertIsNone(self.pool.prepared(overflow)['specification']['threads'])
            self.assertEqual(self.pool.submit(overflow)['last_observation']['state'], 'PREPARED')
            self.assertEqual({key:os.environ[key] for key in keys}, caller_threads)
            for job in jobs:
                (self.work(job)/'release').touch()
            for job, threads in zip(jobs, (1, 2)):
                self.assertEqual(self.done(job)['last_observation']['state'], 'SUCCEEDED')
                expected = dict.fromkeys(keys, str(threads))
                self.assertEqual(self.pool.prepared(job)['specification']['threads'], threads)
                self.assertEqual(json.loads((self.work(job)/'entered').read_text()), expected)
                self.assertEqual(json.loads((self.work(job)/'answer').read_text()),
                                 {'current':expected, 'descendant':expected})
            self.assertEqual(self.pool.resources()['reserved']['threads'], 0)
            self.assertEqual(self.pool.submit(overflow)['allocation']['threads'], 3)
            self.assertEqual(self.done(overflow)['last_observation']['state'], 'SUCCEEDED')
            self.assertEqual(self.pool.prepared(overflow)['request'], original)
            # A later unrelated invocation still inherits only the caller's values.
            unrelated = subprocess.check_output([sys.executable, '-B', '-c',
                "import json,os; print(json.dumps({key:os.environ[key] for key in " + repr(keys) + "}))"],
                text=True, timeout=5)
            self.assertEqual(json.loads(unrelated), caller_threads)
            self.assertEqual({key:os.environ[key] for key in keys}, caller_threads)

    def test_failed_cpu_observation_cannot_admit_or_invent_resources(self):
        job = self.prepare()
        with patch.object(execution, 'host_headroom', side_effect=OSError('unavailable observation')):
            with self.assertRaises(OSError):
                self.pool.resources()
            view = self.pool.submit(job)
            self.assertEqual(view['last_observation']['reason'], 'host_observation_unavailable')
        self.assertFalse((self.pool._job(job)/'dispatch.json').exists())
        self.assertFalse((self.pool._job(job)/'reservation.json').exists())
        self.assertEqual(self.pool.inspect(job)['last_observation']['state'], 'PREPARED')

    def test_default_thread_allocation_uses_the_current_pool_budget(self):
        with patch.object(execution, 'host_headroom', side_effect=AssertionError('Preparation must not sample capacity')):
            job = self.prepare(threads=None)
        original = self.pool.prepared(job)
        self.assertIsNone(original['specification']['threads'])
        self.assertFalse((self.pool._job(job)/'reservation.json').exists())
        # Resolve the request from the capacity at admission, not an earlier
        # sample or an invented permanent single-thread fallback.
        with patch.object(execution, 'host_headroom', return_value={
                'threads': 1, 'available_memory_bytes': 1024*MIB, 'observed_at': time.time()}):
            self.assertEqual(self.pool.submit(job)['allocation']['threads'], 1)
        self.assertEqual(self.done(job)['last_observation']['state'], 'SUCCEEDED')
        self.assertEqual(self.pool.prepared(job)['request'], original['request'])

    def test_initial_default_thread_request_survives_observation_failure(self):
        failures = (OSError('Unavailable observer'), ValueError('Invalid host sample'),
                    subprocess.TimeoutExpired('observer', 1))
        for failure in failures:
            with self.subTest(failure=type(failure).__name__):
                with patch.object(execution, 'host_headroom', side_effect=failure):
                    job = self.prepare(threads=None)
                    original = self.pool.prepared(job)['request']
                    waiting = self.pool.submit(job)
                    self.assertEqual(waiting['last_observation']['reason'], 'host_observation_unavailable')
                    self.assertIsNone(waiting['allocation']['threads'])
                    self.assertFalse(waiting['reservation_held'])
                with patch.object(execution, 'host_headroom', return_value={
                        'threads': 2, 'available_memory_bytes': 1024*MIB, 'observed_at': time.time()}):
                    self.assertEqual(self.pool.submit(job)['allocation']['threads'], 2)
                self.assertEqual(self.done(job)['last_observation']['state'], 'SUCCEEDED')
                self.assertEqual(self.pool.prepared(job)['request'], original)

    def test_cpu_measurements_cannot_rewrite_explicit_allocations(self):
        with patch.object(execution, 'host_headroom', return_value={
                'threads': 8, 'sampled_owned_cpu_cores': 2.2,
                'available_memory_bytes': 1024*MIB, 'observed_at': time.time()}):
            report = self.pool.resources()
            self.assertEqual(report['charged_threads'], 0)
            self.assertEqual(report['available']['threads'], 2)
            job = self.prepare(threads=2)
            self.pool.submit(job)
        self.assertEqual(self.done(job)['last_observation']['state'], 'SUCCEEDED')
        self.assertEqual(self.pool.prepared(job)['specification']['threads'], 2)

    def test_transient_cpu_load_is_not_a_hardware_or_single_thread_gate(self):
        job = self.prepare(threads=2)
        with patch.object(execution, 'host_headroom', return_value={
                'threads': 1, 'usable_logical_threads': 4,
                'sampled_external_cpu_cores': 2.5, 'available_memory_bytes': 1024*MIB,
                'observed_at': time.time()}):
            resource = self.pool.resources()
            self.assertEqual(resource['available']['threads'], 2)
            self.assertEqual(resource['admissible_threads'], 2)
            self.pool.submit(job)
        self.assertEqual(self.done(job)['last_observation']['state'], 'SUCCEEDED')
        self.assertTrue(execution._read(self.pool._job(job)/'dispatch.json')['cpu_contention_observed'])

    def test_cpu_observation_discounts_owned_work_without_exposing_processes(self):
        import psutil
        with patch.object(execution, '_cpu_sample', side_effect=[{(42, 1.): (0., 2)}, {(42, 1.): (2., 2)}]), \
             patch.object(execution.time, 'monotonic', side_effect=[0., 1.]), \
             patch.object(psutil, 'cpu_percent', return_value=[100., 100., 50., 0.]), \
             patch.object(psutil, 'Process', return_value=SimpleNamespace(cpu_affinity=lambda: [0, 1, 2, 3])), \
             patch.object(psutil, 'virtual_memory', return_value=SimpleNamespace(total=2048*MIB, available=1024*MIB)):
            report = execution.host_headroom(owned_groups={17})
        self.assertEqual(report['sampled_external_cpu_cores'], .5)
        self.assertEqual(report['threads'], 3)
        self.assertEqual(report['usable_logical_threads'], 4)
        self.assertNotIn('pid', json.dumps(report))
        self.assertNotIn('groups', report)

    def test_cpu_observer_failure_preserves_completed_numerical_output(self):
        job = self.prepare("import numpy as np\nfrom pathlib import Path\n"
                           "a=np.diag(np.arange(8,dtype=np.float64))\n"
                           "Path('answer').write_bytes(np.linalg.eigvalsh(a).tobytes())", threads=2)
        root = self.pool._job(job)
        request = execution._read(root/'request.json')
        execution._write(root/'reservation.json', {k: request[k] for k in ('threads', 'memory_bytes')})
        execution._write(root/'dispatch.json', {'request': execution._binding(root/'request.json')})
        with patch.object(execution, '_cpu_sample', side_effect=OSError('Synthetic CPU observer failure')):
            execution._drive(self.pool.root, job)
        result = execution._read(root/'result.json')
        self.assertEqual(result['state'], 'SUCCEEDED')
        self.assertGreater(result['stages'][0]['incomplete_cpu_samples'], 0)
        import numpy as np
        self.assertEqual((root/'work/answer').read_bytes(), np.arange(8,dtype=np.float64).tobytes())

    def test_actual_numerical_job_reports_cpu_and_thread_observations(self):
        job = self.prepare("""import time
import numpy as np
from pathlib import Path
a=np.ones((1024,1024), dtype=np.float64)
b=np.eye(1024, dtype=np.float64)
started=time.monotonic()
while time.monotonic()-started < 1.5:
    c=a@b
assert c.dtype == np.float64 and np.array_equal(c,a)
Path('answer').write_text('double matrix multiplication checked')
""", threads=2, memory=512*MIB)
        self.pool.submit(job)
        view = wait_for(lambda: (v if v['last_observation'].get('sampled_stage_cpu_seconds', 0.) > .05 else None)
                        if (v := self.pool.inspect(job, log_bytes=0)) else None)
        self.assertEqual(view['last_observation']['allocated_threads'], 2)
        self.assertGreater(view['last_observation']['sampled_stage_process_threads'], 0)
        self.assertEqual(self.done(job)['last_observation']['state'], 'SUCCEEDED')
        record = self.pool.collect(job)['result']
        self.assertGreater(record['sampled_cpu_seconds'], 0.)
        self.assertGreater(record['stages'][0]['sampled_peak_cpu_cores'], 0.)

    def test_cooperative_stop_retains_outputs_without_automatic_estimate_stop(self):
        code = """import os, time
from pathlib import Path
signal = Path(os.environ['AUTOTQFT_EXECUTION_STOP_REQUEST'])
Path('entered').touch()
while not signal.is_file():
    time.sleep(.01)
Path('answer').write_text('complete retained candidate')
"""
        job = self.prepare(code, wall=.001)
        self.pool.submit(job)
        wait_for(lambda: (self.work(job)/'entered').exists())
        self.assertFalse((self.pool._job(job)/'controls/stop.requested').exists())
        self.assertFalse((self.work(job)/'answer').exists())
        self.intervene(job, 'stop')
        terminal = self.done(job)
        self.assertEqual(terminal['last_observation']['state'], 'SUCCEEDED')
        self.assertEqual((self.work(job)/'answer').read_text(), 'complete retained candidate')
        self.assertEqual(terminal['controls'][0]['result']['safe_point'], 'stage_boundary')
        self.pool.collect(job)

    def test_last_stage_return_fulfils_stop_without_claiming_worker_cooperation(self):
        job = self.prepare("from pathlib import Path\nimport time\nPath('entered').touch()\ntime.sleep(.5)\nPath('answer').touch()")
        self.pool.submit(job)
        wait_for(lambda: (self.work(job)/'entered').exists())
        self.intervene(job, 'stop')
        terminal = self.done(job)
        control = terminal['controls'][0]['result']
        self.assertEqual(terminal['last_observation']['state'], 'SUCCEEDED')
        self.assertEqual(control['outcome'], 'applied')
        self.assertEqual(control['safe_point'], 'stage_boundary')
        self.assertEqual(control['reason'], 'all_declared_stages_returned_and_required_files_present')

    def test_unavailable_cooperative_signal_keeps_the_accepted_stage_stop(self):
        job = self.prepare()
        root = self.pool._job(job)
        import uuid
        request = {'action': 'stop', 'request': self.pool.prepared(job)['request'], 'observed_at': time.time()}
        execution._write(root/'controls'/(uuid.uuid4().hex+'.request.json'), request)
        original = execution._write
        def fail_signal(path, *args, **kwargs):
            if Path(path).name == 'stop.requested':
                raise OSError('Optional signal storage unavailable')
            return original(path, *args, **kwargs)
        with patch.object(execution, '_write', side_effect=fail_signal):
            self.assertEqual(execution._pending(root)[0][1]['action'], 'stop')
        self.assertFalse((root/'controls/stop.requested').exists())
        self.assertEqual(execution._pending(root)[0][1]['action'], 'stop')
        with patch.dict(os.environ, {'AUTOTQFT_EXECUTION_STOP_REQUEST': str(root/'controls/stop.requested')}):
            self.assertTrue(execution.stop_requested())
            with patch.object(Path, 'is_file', side_effect=OSError('Unreadable signal')):
                self.assertFalse(execution.stop_requested())

    def test_safe_stop_and_lost_control_acknowledgement(self):
        stages = [{"id": "first", "argv": ["python", "-c", "from pathlib import Path; import time; Path('entered').touch(); time.sleep(1); Path('answer').touch()"],
                   "required_outputs": ["answer"]},
                  {"id": "second", "argv": ["python", "-c", "from pathlib import Path; Path('forbidden').touch()"],
                   "required_outputs": ["forbidden"]}]
        job = self.prepare(stages=stages)
        self.pool.submit(job)
        wait_for(lambda: (self.work(job) / "entered").exists())
        view = self.pool.inspect(job)
        kwargs = {"control_id": uuid.uuid4().hex, "action": "stop", "expected_request": view["request"],
                  "observed_at": view["last_observation"]["observed_at"]}
        self.pool.control(job, **kwargs)  # The first acknowledgement is deliberately discarded.
        self.pool.control(job, **kwargs)
        state = self.done(job)
        self.assertEqual(state["last_observation"]["state"], "STOPPED")
        self.assertTrue((self.work(job) / "answer").exists())
        self.assertFalse((self.work(job) / "forbidden").exists())
        self.assertEqual(state["controls"][0]["result"]["outcome"], "applied")
        self.assertEqual(state["controls"][0]["acceptance"]["outcome"], "accepted")
        self.assertEqual(state["controls"][0]["result"]["safe_point"], "stage_boundary")
        self.assertEqual(len(state["controls"]), 1)
        self.assertEqual(self.pool.collect(job)["result"]["state"], "STOPPED")
        with self.assertRaises(ValueError):
            self.pool.control(job, **{**kwargs, "action": "cancel"})

    def test_existing_reservations_are_charged_against_fresh_headroom(self):
        running = self.prepare("import time\nfrom pathlib import Path\nPath('entered').touch()\ntime.sleep(1.5)\nPath('answer').touch()")
        self.pool.submit(running)
        wait_for(lambda: (self.work(running) / 'entered').exists())
        # Each request fits alone; outstanding promises exhaust the new host observation.
        for threads, memory in ((8, 384 * MIB), (1, 1024 * MIB)):
            second = self.prepare()
            with patch.object(execution, 'host_headroom', return_value={
                    'threads': threads, 'available_memory_bytes': memory, 'observed_at': time.time()}):
                self.assertEqual(self.pool.submit(second)['last_observation']['state'], 'PREPARED')
            self.assertFalse((self.pool._job(second) / 'dispatch.json').exists())
        self.assertEqual(self.done(running)['last_observation']['state'], 'SUCCEEDED')

    def test_host_memory_does_not_double_charge_owned_private_resident_pages(self):
        headroom = {'available_memory_bytes': 700*MIB, 'owned_private_memory_bytes': 600*MIB}
        # Of an 800 MiB promise, 600 MiB is already excluded by OS available
        # RAM. Reserve the remaining 200 MiB growth, leaving 500 MiB for work.
        self.assertEqual(execution._available_memory(1400*MIB, 800*MIB, headroom), 500*MIB)
        self.assertEqual(execution._available_memory(1000*MIB, 800*MIB, headroom), 200*MIB)
        self.assertEqual(execution._available_memory(1400*MIB, 800*MIB, {'available_memory_bytes':700*MIB}), 0)
        self.assertEqual(execution._available_memory(1400*MIB, 800*MIB, {**headroom, 'owned_private_memory_bytes':900*MIB}), 600*MIB)

    def test_unique_memory_measurements_exclude_shared_rss_and_unknown_processes(self):
        import psutil
        fake = SimpleNamespace(cpu_affinity=lambda: [0,1], memory_full_info=lambda: SimpleNamespace(uss=20*MIB))
        with patch.object(execution, '_processes', return_value=[(42,17,80*MIB),(43,18,100*MIB)]), \
             patch.object(execution, '_cpu_sample', return_value={}), \
             patch.object(psutil, 'Process', return_value=fake), \
             patch.object(psutil, 'cpu_percent', return_value=[0.,0.]), \
             patch.object(psutil, 'virtual_memory', return_value=SimpleNamespace(total=2048*MIB, available=1024*MIB)):
            report=execution.host_headroom(owned_groups={17})
        self.assertEqual(report['owned_private_memory_bytes'],20*MIB)
        self.assertEqual(report['incomplete_private_memory_samples'],0)

    def test_self_memory_fallback_binds_live_identity_freshness_and_resident_drop(self):
        import psutil
        directory = self.root / 'observations'
        directory.mkdir()
        record = {'pid': 42, 'process_group': 17, 'created_at': 100.,
                  'sampled_monotonic': time.monotonic(), 'uss_bytes': 60*MIB, 'rss_bytes': 80*MIB}
        def denied():
            raise psutil.AccessDenied(42)
        fake = SimpleNamespace(cpu_affinity=lambda: [0,1], memory_full_info=denied,
                               create_time=lambda: 100.)
        execution._write(directory/'42.json', record)
        with patch.object(psutil, 'Process', return_value=fake):
            self.assertEqual(execution._worker_private_memory(directory,42,17,70*MIB),50*MIB)
            self.assertEqual(execution._worker_private_memory(directory,42,17,100*MIB),60*MIB)
            for field, value in [('pid',43),('process_group',18),('created_at',101.),
                                 ('sampled_monotonic',time.monotonic()-60),
                                 ('sampled_monotonic',float('nan')),('uss_bytes',81*MIB)]:
                altered = {**record, field:value}
                # NaN is rejected by the reader even if an external source
                # bypasses the normal finite JSON writer.
                (directory/'42.json').write_text(json.dumps(altered))
                with self.assertRaises(ValueError):
                    execution._worker_private_memory(directory,42,17,80*MIB)
            execution._write(directory/'42.json',record,replace=True)
            with patch.object(execution,'_processes',return_value=[(42,17,80*MIB),(43,17,30*MIB)]), \
                 patch.object(execution,'_cpu_sample',return_value={}), \
                 patch.object(psutil,'cpu_percent',return_value=[0.,0.]), \
                 patch.object(psutil,'virtual_memory',return_value=SimpleNamespace(total=2048*MIB,available=1024*MIB)):
                result=execution.host_headroom(owned_groups={17},observation_dirs={17:directory})
        self.assertEqual(result['owned_private_memory_bytes'],60*MIB)
        self.assertEqual(result['compute_side_private_memory_samples'],1)
        self.assertEqual(result['incomplete_private_memory_samples'],1)

    def test_actual_worker_self_observation_without_cross_process_uss_permission(self):
        job=self.prepare("""from pathlib import Path
import time
import numpy as np
from driver import observe_worker_memory
array=np.full(8*2**20, 1., dtype=np.float64)
with observe_worker_memory():
    Path('entered').touch()
    while not Path('release').exists():
        time.sleep(.05)
    assert array.sum()==8*2**20
    Path('answer').write_text('unchanged computation')
""",threads=2,memory=256*MIB)
        self.pool.submit(job)
        wait_for(lambda:(self.work(job)/'entered').exists())
        directory=self.pool._job(job)/'observations'
        paths=wait_for(lambda:list(directory.glob('*.json')))
        sample=execution._read(paths[0])
        import psutil
        process=psutil.Process(sample['pid'])
        credit=execution._worker_private_memory(directory,process.pid,os.getpgid(process.pid),process.memory_info().rss)
        self.assertGreater(credit,64*MIB)
        observed=self.pool.resources()['host_observation']
        self.assertGreater(observed['owned_private_memory_bytes'],64*MIB)
        self.assertEqual(observed['incomplete_private_memory_samples'],0)
        try:
            process.memory_full_info()
        except psutil.AccessDenied:
            self.assertGreaterEqual(observed['compute_side_private_memory_samples'],1)
        (self.work(job)/'release').touch()
        self.assertEqual(self.done(job)['last_observation']['state'],'SUCCEEDED')
        self.assertEqual((self.work(job)/'answer').read_text(),'unchanged computation')
        self.assertFalse(any(thread.name=='numerical-memory-observer' for thread in __import__('threading').enumerate()))

    def test_worker_telemetry_failure_and_absent_configuration_preserve_computation(self):
        with patch.dict(os.environ,{},clear=True),patch.object(execution.threading,'Thread',side_effect=AssertionError('no observer outside C')):
            with execution.observe_worker_memory():
                value=7
        self.assertEqual(value,7)
        with patch.dict(os.environ,{'AUTOTQFT_EXECUTION_OBSERVATIONS':str(self.root/'missing')}):
            with execution.observe_worker_memory():
                value+=1
            with patch.object(execution.threading.Thread,'start',side_effect=RuntimeError('unavailable observer')):
                with execution.observe_worker_memory():
                    value+=1
        self.assertEqual(value,9)

    def test_cancel_stops_descendants_and_does_not_claim_a_checkpoint(self):
        job = self.prepare("""import subprocess,sys,time
from pathlib import Path
child=subprocess.Popen([sys.executable,'-c','import time;time.sleep(30)'])
Path('child').write_text(str(child.pid))
while True: time.sleep(.1)
""")
        self.pool.submit(job)
        wait_for(lambda: (self.work(job) / "child").exists())
        child = int((self.work(job) / "child").read_text())
        self.intervene(job, "cancel")
        view = self.done(job)
        self.assertEqual(view["last_observation"]["state"], "CANCELLED")
        self.assertNotIn(child, [pid for pid, _, _ in execution._processes()])
        self.assertFalse(view["reservation_held"])
        self.assertEqual(self.pool.collect(job)["result"]["state"], "CANCELLED")

    def test_unsupported_changes_and_wrong_configuration_are_rejected(self):
        job = self.prepare()
        answer = self.intervene(job, "change_threads")
        self.assertEqual(answer["result"]["outcome"], "rejected")
        with self.assertRaises(ValueError):
            self.pool.control(job, control_id=uuid.uuid4().hex, action="cancel", expected_request={}, observed_at=0)
        self.pool.submit(job)
        self.assertEqual(self.done(job)["last_observation"]["state"], "SUCCEEDED")

    def test_memory_and_time_estimates_cannot_interrupt_science_or_later_stages(self):
        solve = """import numpy as np,time
from pathlib import Path
a=np.diag(np.arange(8,dtype=np.float64))
e,v=np.linalg.eigh(a)
assert e.dtype == v.dtype == np.float64
assert np.array_equal(a@v,v*e)
time.sleep(.5)
Path('answer').write_bytes(e.tobytes())
"""
        check = """import numpy as np
from pathlib import Path
assert Path('answer').read_bytes()==np.arange(8,dtype=np.float64).tobytes()
Path('checked').touch()
"""
        stages = [{"id": "solve", "argv": ["python", "-c", solve], "required_outputs": ["answer"]},
                  {"id": "check", "argv": ["python", "-c", check], "required_outputs": ["checked"]}]
        job = self.prepare(stages=stages, threads=2, memory=16*MIB, wall=.1)
        request = self.pool.prepared(job)['request']
        self.pool.submit(job)
        self.assertEqual(self.done(job)['last_observation']['state'], 'SUCCEEDED')
        result = self.pool.collect(job)['result']
        self.assertEqual([r['id'] for r in result['stages']], ['solve', 'check'])
        self.assertEqual(result['estimate_exceeded'], {'memory_bytes': True, 'wall_seconds': True})
        self.assertEqual(result['request'], request)
        self.assertTrue(result['processes_stopped'])
        self.assertEqual(self.pool.inspect(job)['estimate_policy'], 'requirements_only')

    def test_waiting_review_survives_reconnect_without_delaying_startup(self):
        job = self.prepare("""from pathlib import Path
import time
Path('entered').touch()
while not Path('release').exists(): time.sleep(.02)
Path('answer').write_text('same accepted calculation')
""", review=60)
        request = self.pool.prepared(job)['request']
        with patch.object(execution, 'host_headroom', return_value={
                'threads': 2, 'available_memory_bytes': 0, 'observed_at': time.time()}):
            waiting = self.pool.submit(job)
            self.assertEqual(waiting['review']['kind'], 'waiting_for_resources')
            reviewed = self.pool.control(job, control_id=uuid.uuid4().hex, action='review',
                expected_request=request, observed_at=waiting['last_observation']['observed_at'],
                review_after_seconds=3600,
                review_notes='No dispatch or solver output. Retain the request; review waiting cost and independent work again.')
            self.assertEqual(reviewed['result']['outcome'], 'applied')
            reopened = execution.LocalExecution(self.pool.root)
            unchanged = reopened.submit(job)
            self.assertFalse(unchanged['review']['due'])
            self.assertEqual(unchanged['review']['interval_seconds'], 3600)
            self.assertEqual(unchanged['review']['next_review_at'], reviewed['result']['next_review_at'])
            self.assertFalse(unchanged['reservation_held'])
            with patch.object(execution.time, 'time', return_value=reviewed['result']['next_review_at'] + 1):
                due = reopened.inspect(job)
            self.assertTrue(due['review']['due'])
            self.assertEqual(due['last_observation'], unchanged['last_observation'])
            self.assertEqual(due['logs'], [])
        self.pool.submit(job)
        wait_for(lambda: (self.work(job)/'entered').exists())
        startup = wait_for(lambda: v if (v := self.pool.inspect(job))['last_observation']['state'] == 'RUNNING' else None)
        self.assertTrue(startup['review']['due'])
        self.assertEqual(startup['review']['kind'], 'startup')
        self.assertEqual(startup['review']['interval_seconds'], 60)
        self.assertEqual(self.pool.prepared(job)['request'], request)
        (self.work(job)/'release').touch()
        self.assertEqual(self.done(job)['last_observation']['state'], 'SUCCEEDED')

    def test_review_reminder_does_not_require_an_agent_to_keep_computing(self):
        job = self.prepare("""from pathlib import Path
import time
Path('entered').touch()
while not Path('release').exists(): time.sleep(.02)
Path('answer').write_text('completed without heartbeat')
""", threads=2, wall=None, review=.1)
        self.pool.submit(job)
        wait_for(lambda: (self.work(job)/'entered').exists())
        view = wait_for(lambda: v if (v := self.pool.inspect(job))['review']['due'] and
                        v['last_observation']['state'] == 'RUNNING' else None)
        self.assertEqual(view['last_observation']['state'], 'RUNNING')
        self.assertIsNone(view['allocation']['wall_seconds'])
        self.assertEqual(view['review']['kind'], 'startup')
        self.assertTrue(view['startup']['driver_started'])
        self.assertTrue(view['startup']['stage_started'])
        request = view['request']
        kwargs = {'control_id': uuid.uuid4().hex, 'action': 'review', 'expected_request': request,
                  'observed_at': view['last_observation']['observed_at'], 'review_after_seconds': .15,
                  'review_notes': 'Startup entered marker exists; the controlled job awaits release. Continue and check again.'}
        first = self.pool.control(job, **kwargs)
        self.assertEqual(self.pool.control(job, **kwargs), first)
        reviewed = self.pool.inspect(job)
        self.assertFalse(reviewed['review']['due'])
        self.assertEqual(reviewed['review']['next_review_at'], first['result']['next_review_at'])
        self.assertEqual(reviewed['review']['interval_seconds'], .15)
        self.assertTrue(reviewed['reservation_held'])
        # The reminder clock and the driver's sampling clock are independent.
        # Due attention does not itself manufacture a new observation. Wait
        # for both, so the test still requires real unattended progress.
        periodic = wait_for(lambda: v if (v := self.pool.inspect(job))['review']['due'] and
                            v['last_observation']['observed_at'] > view['last_observation']['observed_at'] else None)
        self.assertEqual(periodic['review']['kind'], 'periodic')
        self.assertEqual(periodic['last_observation']['state'], 'RUNNING')
        self.assertGreater(periodic['last_observation']['observed_at'], view['last_observation']['observed_at'])
        with self.assertRaises(ValueError):
            self.pool.control(job, **{**kwargs, 'control_id': uuid.uuid4().hex, 'review_notes': ' '})
        with self.assertRaises(ValueError):
            self.pool.control(job, **{**kwargs, 'review_after_seconds': 120.})
        (self.work(job)/'release').touch()
        self.assertEqual(self.done(job)['last_observation']['state'], 'SUCCEEDED')
        self.assertEqual(self.pool.prepared(job)['request'], request)
        self.assertFalse(self.pool.inspect(job)['review']['due'])
        self.assertIsNone(self.pool.inspect(job)['review']['next_review_at'])

    def test_memory_estimation_error_is_charged_for_new_jobs_without_killing_the_current_one(self):
        self.pool = execution.LocalExecution.create(self.root/'estimate-pool', threads=4, memory_bytes=256*MIB)
        job = self.prepare("""import numpy as np,time
from pathlib import Path
a=np.ones(8*1024**2,dtype=np.float64)
Path('entered').touch()
while not Path('release').exists(): time.sleep(.02)
assert a.sum() == 8*1024**2
Path('answer').touch()
""", threads=2, memory=16*MIB)
        self.pool.submit(job)
        wait_for(lambda: (self.work(job)/'entered').exists())
        wait_for(lambda: self.pool.inspect(job)['last_observation'].get('sampled_peak_rss_bytes', 0) > 64*MIB)
        request = self.pool.prepared(job)['request']
        with patch.object(execution, 'host_headroom', return_value={
                'threads': 4, 'available_memory_bytes': 1024*MIB, 'observed_at': time.time()}):
            resources = self.pool.resources()
            self.assertEqual(resources['reserved']['memory_bytes'], 16*MIB)
            self.assertGreater(resources['charged_memory_bytes'], 64*MIB)
            second = self.prepare(memory=200*MIB, threads=2)
            self.assertEqual(self.pool.submit(second)['last_observation']['state'], 'PREPARED')
        self.assertEqual(self.pool.inspect(job)['last_observation']['state'], 'RUNNING')
        self.assertEqual(self.pool.prepared(job)['request'], request)
        (self.work(job)/'release').touch()
        self.assertEqual(self.done(job)['last_observation']['state'], 'SUCCEEDED')
        self.assertEqual(self.pool.resources()['charged_memory_bytes'], 0)

    def test_memory_telemetry_and_observation_write_failures_preserve_numerical_bytes(self):
        import numpy as np
        job = self.prepare("import numpy as np\nfrom pathlib import Path\n"
                           "a=np.diag(np.arange(8,dtype=np.float64))\n"
                           "Path('answer').write_bytes(np.linalg.eigvalsh(a).tobytes())", threads=2)
        root = self.pool._job(job)
        request = execution._read(root/'request.json')
        execution._write(root/'reservation.json', {k: request[k] for k in ('threads', 'memory_bytes')})
        execution._write(root/'dispatch.json', {'request': execution._binding(root/'request.json')})
        original = execution._write
        def fail_observation(path, value, **kwargs):
            if path.name == 'state.json' and value['state'] == 'RUNNING':
                raise OSError('Synthetic observation write failure')
            return original(path, value, **kwargs)
        with patch.object(execution, '_processes', side_effect=OSError('Synthetic process telemetry failure')), \
             patch.object(execution, '_write', side_effect=fail_observation):
            execution._drive(self.pool.root, job)
        result = execution._read(root/'result.json')
        self.assertEqual(result['state'], 'SUCCEEDED')
        self.assertIsNone(result['processes_stopped'])
        self.assertIsNone(result['sampled_peak_rss_bytes'])
        self.assertIsNone(result['estimate_exceeded']['memory_bytes'])
        self.assertGreater(result['stages'][0]['incomplete_memory_samples'], 0)
        self.assertGreater(result['observation_write_failures'], 0)
        self.assertEqual((root/'work/answer').read_bytes(), np.arange(8,dtype=np.float64).tobytes())

    def test_failure_and_missing_outputs_remain_failures(self):
        for code, outcome in [("raise RuntimeError('controlled failure')", "FAILED"), ("pass", "OUTPUT_INVALID")]:
            with self.subTest(outcome=outcome):
                job = self.prepare(code)
                self.pool.submit(job)
                self.assertEqual(self.done(job)["last_observation"]["state"], outcome)
                self.assertEqual(self.pool.collect(job)["result"]["state"], outcome)

    def test_orphaned_group_is_stopped_before_release(self):
        job = self.prepare("""import subprocess,sys
from pathlib import Path
subprocess.Popen([sys.executable,'-c','import time; time.sleep(30)'])
Path('answer').touch()
""")
        self.pool.submit(job)
        self.assertEqual(self.done(job)["last_observation"]["state"], "FAILED")

    def test_input_and_output_corruption_never_reopen_as_success(self):
        changed = self.prepare()
        frozen = self.pool._job(changed) / "source" / "driver.py"
        frozen.chmod(0o644)
        frozen.write_bytes(frozen.read_bytes() + b"\n# changed\n")
        with self.assertRaises(ValueError):
            self.pool.submit(changed)
        self.assertFalse((self.pool._job(changed) / "reservation.json").exists())
        job = self.prepare()
        self.pool.submit(job)
        self.done(job)
        self.work(job).joinpath("answer").write_text("corrupt")
        with self.assertRaises(ValueError):
            self.pool.collect(job)
        for relative in ('source/driver.py', 'request.json', 'result.json'):
            with self.subTest(changed=relative):
                completed = self.prepare()
                self.pool.submit(completed)
                self.done(completed)
                path = self.pool._job(completed) / relative
                path.chmod(0o644)
                path.write_bytes(path.read_bytes() + b'\n')
                with self.assertRaises(ValueError):
                    self.pool.collect(completed)

    def test_unsafe_paths_and_invalid_estimates_are_rejected(self):
        with self.assertRaises(ValueError):
            self.prepare(stages=[{"id": "bad", "argv": ["python", "-c", "pass"], "required_outputs": ["../escape"]}])
        with self.assertRaises(ValueError):
            self.prepare(threads=True)
        with self.assertRaises(ValueError):
            self.prepare(wall=float("inf"))
        with self.assertRaises(ValueError):
            self.pool.inspect("../outside")

    def test_numerical_execution_closure_boots_without_category_readers(self):
        code = """import json,sys
from pathlib import Path
from autotqft.realization import numerical_program
assert not any(name in sys.modules for name in (
    'autotqft.realization.lattice_task', 'autotqft.realization.category_input',
    'autotqft.evidence.finite_symmetry'))
Path('read-capabilities.json').write_text(json.dumps(sorted(numerical_program.read.parameters['properties'])))
"""
        job = self.pool.prepare(source_root=REPO, source_paths=execution.numerical_sources(REPO),
            inputs={}, stages=[{'id': 'import-numerical', 'argv': ['python', '-c', code],
                               'required_outputs': ['read-capabilities.json']}],
            threads=2, memory_bytes=256*MIB, wall_seconds=15)['job']
        self.jobs.append(job)
        self.pool.submit(job)
        self.assertEqual(self.done(job)['last_observation']['state'], 'SUCCEEDED')
        result = self.pool.collect(job)
        capabilities = json.loads((result['output_root']/'read-capabilities.json').read_bytes())
        self.assertIn('json_path', capabilities)
        self.assertIn('json_paths', capabilities)

    def test_selected_experiment_uses_unchanged_numerical_writers_and_readers(self):
        from autotqft.realization.legacy_study_test_support import Worker
        from autotqft.realization import numerical_program as numerical, numerical_jobs
        from autotqft.realization.observables_test import two_spins
        from autotqft.realization.study_handoff import reopen_numerical
        document = two_spins()
        source = self.root / "physical.json"
        source.write_bytes(numerical.encoded(document))
        task = self.root / "task"
        legacy_study_test_support.prepare_task(source, task, {"max_dimension": 16, "max_cells": 2,
            "max_runs": 2, "quality_tolerance": 1e-9})
        worker = Worker(self.root / "selection", "numerical-study", numerical_task=task)
        worker.dispatch("numerical-study.create_experiment", {"reason": "Explicit finite execution control."})
        physical, request = worker.numerical_session.experiments["p0001"]
        inputs = {"task/" + p.name: p.read_bytes() for p in task.iterdir()}
        inputs["experiment.json"] = numerical.encoded({"document": physical, "request": request})
        job = self.pool.prepare(source_root=REPO, source_paths=execution.numerical_sources(REPO),
            inputs=inputs, stages=numerical_jobs.EXPERIMENT_STAGES, threads=2,
            memory_bytes=512*MIB, wall_seconds=30)["job"]
        self.jobs.append(job)
        self.pool.submit(job)
        self.assertEqual(self.done(job)["last_observation"]["state"], "SUCCEEDED")
        collection = self.pool.collect(job)
        run = collection["output_root"] / "study"
        before = execution._inventory(run)
        reopened = reopen_numerical(run, worker.numerical_session.document, stage="computation")
        self.assertEqual(reopened["attempts"], [{"plan": "p0001", "status": "computed"}])
        import numpy as np
        from autotqft.realization.dense_reference import validate_eigensystem
        with np.load(run / "numerical/runs/p0001/arrays.npz") as data:
            validate_eigensystem(data["hamiltonian"], data["energies"], data["states"], tolerance=1e-9)
        self.assertIsNone(reopened["analysis"])
        self.assertEqual(before, execution._inventory(run))
        self.assertEqual(collection, self.pool.collect(job))

    def test_frozen_numerical_closure_executes_topological_measurement_owner(self):
        driver = b'''import json
from pathlib import Path
import numpy as np
from autotqft.realization import topological_observables as topo
frame = np.eye(2)[:, :1]
preserved = topo.mapping_class_matrix(frame, frame)
leaking = topo.mapping_class_matrix(frame, np.eye(2)[:, 1:])
assert preserved['status'] == 'computed_conditional'
assert preserved['leakage_frobenius'] == 0.
assert leaking['status'] == 'failed_subspace_checks'
assert leaking['leakage_frobenius'] == 1.
Path('measurement.json').write_text(json.dumps([preserved, leaking]))
'''
        job = self.pool.prepare(source_root=REPO, source_paths=execution.numerical_sources(REPO),
            inputs={'measure.py': driver}, stages=[{'id': 'measurement',
                'argv': ['python', '-B', '../input/measure.py'], 'required_outputs': ['measurement.json']}],
            threads=2, memory_bytes=512*MIB, wall_seconds=30)['job']
        self.jobs.append(job)
        self.pool.submit(job)
        self.assertEqual(self.done(job)['last_observation']['state'], 'SUCCEEDED')
        values = json.loads((self.pool.collect(job)['output_root']/'measurement.json').read_text())
        self.assertEqual([v['status'] for v in values], ['computed_conditional', 'failed_subspace_checks'])

    def test_numerical_preflight_refusal_does_not_create_analysis(self):
        from autotqft.realization.legacy_study_test_support import Worker
        from autotqft.realization import numerical_program as numerical, numerical_jobs
        from autotqft.realization.observables_test import two_spins
        from autotqft.realization.study_handoff import reopen_numerical
        document = two_spins()
        source = self.root / "physical.json"
        source.write_bytes(numerical.encoded(document))
        task = self.root / "task"
        legacy_study_test_support.prepare_task(source, task, {"max_dimension": 1, "max_cells": 2,
            "max_runs": 2, "quality_tolerance": 1e-9})
        worker = Worker(self.root / "selection", "numerical-study", numerical_task=task)
        worker.dispatch("numerical-study.create_experiment", {"reason": "Explicit finite execution control."})
        physical, request = worker.numerical_session.experiments["p0001"]
        inputs = {"task/" + p.name: p.read_bytes() for p in task.iterdir()}
        inputs["experiment.json"] = numerical.encoded({"document": physical, "request": request})
        job = self.pool.prepare(source_root=REPO, source_paths=execution.numerical_sources(REPO),
            inputs=inputs, stages=numerical_jobs.EXPERIMENT_STAGES, threads=2,
            memory_bytes=512*MIB, wall_seconds=30)["job"]
        self.jobs.append(job)
        self.pool.submit(job)
        self.assertEqual(self.done(job)["last_observation"]["state"], "SUCCEEDED")
        collection = self.pool.collect(job)
        run = collection["output_root"] / "study"
        reopened = reopen_numerical(run, worker.numerical_session.document, stage="computation")
        self.assertEqual(reopened["attempts"], [{"plan": "p0001", "status": "unavailable"}])
        self.assertFalse(reopened["raw_arrays"])
        self.assertFalse((run / "numerical/analysis.json").exists())
        with self.assertRaises(ValueError):
            reopen_numerical(run, worker.numerical_session.document)


if __name__ == "__main__":
    unittest.main()
