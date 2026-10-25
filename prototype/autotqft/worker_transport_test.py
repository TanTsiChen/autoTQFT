"""Real serial Worker controls with short stalls, not expensive mathematics."""

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import unittest
from unittest import mock

from autotqft import dshworker, worker_transport


ROOT = Path(dshworker.__file__).resolve().parents[2]
SCRIPT = '''
import os, subprocess, sys, time
from pathlib import Path
from autotqft import dshworker, worker_transport
original = dshworker.Worker.dispatch
original_close = dshworker.Worker.close
original_checkpoint = dshworker.Worker.checkpoint
original_create_time = worker_transport.psutil.Process.create_time
def create_time(self):
    root = Path(os.environ['AUTOTQFT_RUN_ROOT'])
    if self.pid != os.getpid() and (root/'fail-client-observation').exists():
        raise worker_transport.psutil.AccessDenied(self.pid)
    return original_create_time(self)
worker_transport.psutil.Process.create_time = create_time
def checkpoint(self):
    if (self.run_root/'fail-checkpoint').exists():
        raise OSError('controlled checkpoint failure')
    original_checkpoint(self)
dshworker.Worker.checkpoint = checkpoint
def close(self):
    if (self.run_root/'slow-close').exists():
        (self.run_root/'closing').touch()
        time.sleep(.4)
    original_close(self)
    if (self.run_root/'fail-close').exists():
        raise RuntimeError('controlled cleanup failure')
def dispatch(self, method, params):
    if method == 'control.partial':
        original(self, 'finite-symmetry.propose', {'slots': 1})
        (self.run_root / 'prefix-retained').touch()
        if params.get('fail'):
            raise RuntimeError('controlled failure after retained proposal')
        time.sleep(30)
        return {'ok': True}
    if method == 'control.slow':
        time.sleep(params.get('seconds', .2))
        return {'integer': 59604644775390625}
    if method == 'control.native':
        import ctypes
        (self.run_root / 'native-started').touch()
        ctypes.PyDLL(None).sleep(2)
        return {'ok': True}
    if method == 'control.child':
        process = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(30)'])
        (self.run_root / 'child.pid.tmp').write_text(str(process.pid))
        (self.run_root / 'child.pid.tmp').replace(self.run_root / 'child.pid')
        try:
            process.wait()
        finally:
            (self.run_root / 'child-cleanup').touch()
            time.sleep(.15)
            process.kill()
            process.wait()
        return {'ok': True}
    return original(self, method, params)
dshworker.Worker.dispatch = dispatch
dshworker.Worker.close = close
root = Path(os.environ['AUTOTQFT_RUN_ROOT'])
try:
    worker_transport.serve(dshworker.configured_worker, root)
finally:
    if (root/'slow-exit').exists():
        (root/'exit-pending').touch()
        time.sleep(.5)
'''


class TransportTest(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory(prefix='autotqft-transport-')
        self.root = Path(self.directory.name)
        self.log = (self.root/'process.log').open('wb')
        self.process = subprocess.Popen([sys.executable, '-B', '-c', SCRIPT], cwd=ROOT,
            env={**os.environ, 'PYTHONPATH': str(ROOT/'prototype'), 'AUTOTQFT_RUN_ROOT': str(self.root),
                 'AUTOTQFT_PROGRAM': 'finite-symmetry'}, start_new_session=True,
            stdin=subprocess.DEVNULL, stdout=self.log, stderr=self.log)
        self.until(lambda: (self.root/'worker/owner.json').exists())
        self.endpoint = json.loads((self.root/'worker/owner.json').read_text())
        self.connection = 'first'
        self.request(action='attach', pid=os.getpid())

    def tearDown(self):
        if self.process.poll() is None:
            self.request(action='detach', pid=os.getpid())
            try:
                self.process.wait(timeout=3)
            except subprocess.TimeoutExpired:
                self.process.kill()
                self.process.wait()
        self.log.close()
        self.directory.cleanup()

    def until(self, predicate):
        deadline = time.monotonic()+5
        while not predicate():
            if self.process.poll() is not None:
                self.fail((self.root/'process.log').read_text())
            if time.monotonic() > deadline:
                self.fail('Controlled operation did not reach its expected boundary.')
            time.sleep(.01)

    def request(self, **request):
        try:
            return {'result': worker_transport.control(self.root, dict(connection=self.connection, **request))}
        except worker_transport.Refused as error:
            return {'error': {'message': str(error), 'data': {'class': error.classification}}}

    def submit(self, identifier, method='control.slow', **params):
        return self.request(action='submit', operation=identifier, method=method, params=params)

    def completed(self, identifier):
        def ready():
            return self.request(action='status', operation=identifier)['result']['state'] == 'completed'
        self.until(ready)
        return self.request(action='status', operation=identifier)['result']

    def test_busy_refuses_without_queue_and_result_is_repeatable(self):
        self.assertEqual(self.submit('one')['result']['state'], 'running')
        refused = self.submit('two')
        self.assertIn('no new operation', refused['error']['message'])
        self.assertFalse((self.root/'worker/operations/two.json').exists())
        completed = self.completed('one')
        self.assertEqual(completed['reply']['result']['integer'], 59604644775390625)
        self.assertEqual(self.submit('one')['result'], completed)
        self.assertIn('different request', self.submit('one', seconds=.3)['error']['message'])
        self.submit('after', method='finite-symmetry.describe')
        self.assertIn('result', self.completed('after')['reply'])

    def test_detach_does_not_stop_and_completed_reply_outlives_process(self):
        self.submit('one')
        self.request(action='detach', pid=os.getpid())
        self.process.wait(timeout=3)
        reply = json.loads((self.root/'worker/operations/one.json').read_text())
        self.assertEqual(reply['state'], 'completed')
        self.assertIn('result', reply['reply'])
        self.assertEqual(self.process.returncode, 0)
        closure = json.loads((self.root/'worker/owner.json').read_text())['closure']
        self.assertEqual(closure['reason'], 'connection_released')
        self.assertEqual(closure['connection']['connection'], self.connection)
        self.assertTrue(closure['connection']['released'])

    def test_reconnect_during_computation_keeps_one_writer(self):
        self.submit('one')
        self.request(action='detach', pid=os.getpid())
        self.connection = 'second'
        self.request(action='attach', pid=os.getpid())
        self.completed('one')
        self.submit('two', seconds=0)
        self.completed('two')
        self.assertEqual(len(list((self.root/'worker/operations').glob('*.json'))), 2)

    def test_closing_fences_admission_but_keeps_completed_results_readable(self):
        self.submit('finished', seconds=0)
        original = self.completed('finished')['reply']
        (self.root/'slow-close').touch()
        self.request(action='detach', pid=os.getpid())
        self.until(lambda: (self.root/'closing').exists())
        closure = json.loads((self.root/'worker/owner.json').read_text())['closure']
        self.connection = 'late-reader'
        self.request(action='attach', pid=os.getpid())
        refused = self.submit('never-dispatched', seconds=0)
        self.assertIn('error', refused)
        self.assertFalse((self.root/'worker/active.json').exists())
        self.assertEqual(self.request(action='status')['result']['owner_state'], 'closing')
        self.process.wait(timeout=3)
        result = self.request(action='status')['result']
        self.assertEqual(result['owner_state'], 'closed')
        self.assertEqual(result['reply'], original)
        self.assertEqual(json.loads((self.root/'worker/owner.json').read_text())['closure'], closure)
        self.assertNotEqual(closure['connection']['connection'], self.connection)

    def test_replaced_connection_cannot_stop_the_new_connections_operation(self):
        self.submit('original', seconds=1)
        old = self.connection
        self.request(action='detach', pid=os.getpid())
        self.connection = 'replacement'
        self.request(action='attach', pid=os.getpid())
        with self.assertRaises(worker_transport.Refused):
            worker_transport.control(self.root, dict(connection=old, action='stop', operation='original'))
        self.assertEqual(self.request(action='status')['result']['state'], 'running')
        self.request(action='stop', operation='original')
        self.assertEqual(self.completed('original')['reply']['error']['data']['class'], 'unresolved')

    def test_idle_owner_loss_is_independent_of_operation_state(self):
        self.submit('finished', seconds=0)
        original = self.completed('finished')['reply']
        self.process.kill()
        self.process.wait(timeout=3)
        result = self.request(action='status')['result']
        self.assertEqual(result['state'], 'completed')
        self.assertEqual(result['reply'], original)
        self.assertEqual(result['owner_state'], 'failed')

    def test_cleanup_failure_is_not_an_orderly_exit(self):
        (self.root/'fail-close').touch()
        (self.root/'slow-exit').touch()
        self.request(action='detach', pid=os.getpid())
        self.until(lambda: (self.root/'exit-pending').exists())
        status = self.request(action='status')['result']
        self.assertEqual(status['owner_state'], 'failed')
        self.assertTrue(status['owner_alive'])
        self.process.wait(timeout=3)
        self.assertNotEqual(self.process.returncode, 0)
        status = self.request(action='status')['result']
        self.assertEqual(status['owner_state'], 'failed')
        self.assertFalse(status['owner_alive'])
        closure = json.loads((self.root/'worker/owner.json').read_text())['closure']
        self.assertEqual(closure['reason'], 'connection_released')
        self.assertEqual(closure['cleanup_error'], 'RuntimeError')

    def test_identity_change_retains_the_rejected_client_before_later_attach(self):
        self.submit('finished', seconds=0)
        original = self.completed('finished')['reply']
        with worker_transport.lock(self.root/'worker'):
            connection = worker_transport.read(self.root/'worker/connection.json')
            rejected = dict(connection, created_at=connection['created_at']-1)
            worker_transport.write(self.root/'worker/connection.json', rejected)
        self.process.wait(timeout=3)
        closure = json.loads((self.root/'worker/owner.json').read_text())['closure']
        self.assertEqual(closure['reason'], 'client_unavailable')
        self.assertEqual(closure['connection'], rejected)
        self.assertEqual(closure['observation'], dict(created_at=connection['created_at'], state='identity_changed'))
        self.assertIsNotNone(worker_transport.process(connection))
        self.connection = 'later-reader'
        self.request(action='attach', pid=os.getpid())
        self.assertEqual(self.request(action='status')['result']['reply'], original)
        self.assertEqual(json.loads((self.root/'worker/owner.json').read_text())['closure'], closure)
        self.assertIn('error', self.submit('never-dispatched'))

    def test_client_observation_failure_retains_its_cause_and_completed_reply(self):
        self.submit('finished', seconds=0)
        original = self.completed('finished')['reply']
        (self.root/'fail-client-observation').touch()
        self.process.wait(timeout=3)
        self.assertNotEqual(self.process.returncode, 0)
        status = self.request(action='status')['result']
        self.assertEqual(status['owner_state'], 'failed')
        self.assertEqual(status['reply'], original)
        closure = json.loads((self.root/'worker/owner.json').read_text())['closure']
        self.assertEqual(closure['reason'], 'client_observation_failed')
        self.assertEqual(closure['error'], 'AccessDenied')
        self.assertFalse(closure['connection']['released'])
        self.assertIsNotNone(worker_transport.process(closure['connection']))
        self.assertIn('error', self.submit('never-dispatched'))

    def test_worker_failure_keeps_the_interrupted_operation_without_a_completed_reply(self):
        (self.root/'fail-checkpoint').touch()
        self.submit('unfinished', seconds=0)
        self.process.wait(timeout=3)
        status = self.request(action='status')['result']
        self.assertEqual(status['owner_state'], 'failed')
        self.assertEqual(status['state'], 'interrupted')
        self.assertNotIn('reply', status)
        self.assertFalse((self.root/'worker/operations/unfinished.json').exists())
        closure = json.loads((self.root/'worker/owner.json').read_text())['closure']
        self.assertEqual(closure['reason'], 'worker_failed')
        self.assertEqual(closure['error'], 'OSError')

    def test_closed_record_does_not_claim_process_exit(self):
        self.submit('retained', seconds=0)
        original = self.completed('retained')['reply']
        (self.root/'slow-exit').touch()
        self.request(action='detach', pid=os.getpid())
        self.until(lambda: (self.root/'exit-pending').exists())
        status = self.request(action='status')['result']
        self.assertEqual(status['owner_state'], 'closed')
        self.assertTrue(status['owner_alive'])
        self.assertEqual(status['reply'], original)
        with mock.patch.object(worker_transport, 'process', side_effect=worker_transport.psutil.AccessDenied()):
            with self.assertRaises(worker_transport.psutil.AccessDenied):
                self.request(action='status')
        self.process.wait(timeout=3)
        status = self.request(action='status')['result']
        self.assertEqual(status['owner_state'], 'closed')
        self.assertFalse(status['owner_alive'])
        self.assertEqual(status['reply'], original)

    def test_explicit_stop_waits_for_child_cleanup_and_next_request(self):
        self.submit('child', method='control.child')
        self.until(lambda: (self.root/'child.pid').exists())
        pid = int((self.root/'child.pid').read_text())
        self.assertEqual(self.request(action='stop', operation='child')['result']['state'], 'stopping')
        self.until(lambda: (self.root/'child-cleanup').exists())
        self.assertEqual(self.request(action='stop', operation='child')['result']['state'], 'stopping')
        completed = self.completed('child')
        self.assertEqual(completed['reply']['error']['data']['class'], 'unresolved')
        self.assertEqual(completed['slots_charged'], 0)
        with self.assertRaises(ProcessLookupError):
            os.kill(pid, 0)
        self.submit('after', seconds=0)
        self.completed('after')

    def test_stop_after_completion_keeps_exact_reply(self):
        self.submit('one', seconds=0)
        original = self.completed('one')
        self.assertEqual(self.request(action='stop', operation='one')['result'], original)
        self.assertEqual(self.request(action='status', operation='one')['result'], original)

    def test_role_firewall_still_rejects_another_domains_operation(self):
        self.submit('wrong', method='numerical-study.measure')
        result = self.completed('wrong')
        self.assertEqual(result['reply']['error']['data']['class'], 'invalid_request')

    def test_status_and_stop_do_not_need_a_native_call_to_release_the_gil(self):
        self.submit('native', method='control.native')
        self.until(lambda: (self.root/'native-started').exists())
        self.assertEqual(self.request(action='status', operation='native')['result']['state'], 'running')
        self.assertEqual(self.request(action='stop', operation='native')['result']['state'], 'stopping')
        self.assertEqual(self.completed('native')['reply']['error']['data']['class'], 'unresolved')

    def test_completed_result_survives_unobserved_acknowledgement(self):
        self.submit('lost')
        self.until(lambda: (self.root/'worker/active.json').exists())
        self.assertEqual(self.completed('lost')['reply']['result']['integer'], 59604644775390625)

    def test_admission_and_bound_receipts_do_not_require_post_commit_health(self):
        original = worker_transport.process
        def unavailable_after_admission(identity):
            if (self.root/'worker/active.json').exists():
                raise worker_transport.psutil.AccessDenied(identity['pid'])
            return original(identity)
        with mock.patch.object(worker_transport, 'process', side_effect=unavailable_after_admission):
            self.assertEqual(self.submit('accepted')['result']['state'], 'running')
            receipt = self.request(action='status', operation='accepted', method='control.slow', params={})['result']
            self.assertEqual(receipt['operation'], 'accepted')
            changed = self.request(action='status', operation='accepted', method='control.slow', params={'seconds': 1})
            self.assertEqual(changed['error']['data']['class'], 'invalid_request')
        completed = self.completed('accepted')
        receipt = self.request(action='status', operation='accepted', method='control.slow', params={})['result']
        self.assertEqual(receipt['reply'], completed['reply'])

    def test_stop_delivery_failure_is_retryable_without_interrupting_cleanup(self):
        original = worker_transport.process
        for failure in ('observation', 'signal'):
            with self.subTest(failure=failure):
                (self.root/'child-cleanup').unlink(missing_ok=True)
                (self.root/'child.pid').unlink(missing_ok=True)
                self.submit(failure, method='control.child')
                self.until(lambda: (self.root/'child.pid').exists())
                child_pid = int((self.root/'child.pid').read_text())
                def fail_delivery(identity):
                    if json.loads((self.root/'worker/active.json').read_text())['state'] == 'stopping':
                        if failure == 'observation':
                            raise worker_transport.psutil.AccessDenied(identity['pid'])
                        observed = mock.Mock(wraps=original(identity))
                        observed.send_signal.side_effect = OSError('Controlled interruption delivery failure')
                        return observed
                    return original(identity)
                with mock.patch.object(worker_transport, 'process', side_effect=fail_delivery):
                    with self.assertRaises((worker_transport.psutil.AccessDenied, OSError)):
                        self.request(action='stop', operation=failure)
                self.assertEqual(self.request(action='status')['result']['state'], 'stopping')
                self.request(action='stop', operation=failure)
                self.until(lambda: (self.root/'child-cleanup').exists())
                for _ in range(3):
                    self.request(action='stop', operation=failure)
                    time.sleep(.02)
                completed = self.completed(failure)
                self.assertEqual(completed['reply']['error']['data']['class'], 'unresolved')
                self.assertEqual(completed['slots_charged'], 0)
                with self.assertRaises(ProcessLookupError):
                    os.kill(child_pid, 0)
        self.submit('after-recovered-stops', seconds=0)
        self.assertIn('result', self.completed('after-recovered-stops')['reply'])

    def test_completed_candidate_prefix_is_charged_after_stop_or_failure(self):
        for failure in (False, True):
            with self.subTest(failure=failure):
                identifier = 'prefix-' + str(failure)
                (self.root/'prefix-retained').unlink(missing_ok=True)
                self.submit(identifier, method='control.partial', fail=failure)
                self.until(lambda: (self.root/'prefix-retained').exists())
                if not failure:
                    self.request(action='stop', operation=identifier)
                result = self.completed(identifier)
                self.assertIn('error', result['reply'])
                self.assertEqual(result['slots_charged'], 1)
                self.assertEqual(self.request(action='status', operation=identifier)['result'], result)
        self.assertEqual(len(json.loads((self.root/'worker/ledger.json').read_text())['candidates']), 2)

    def test_method_candidate_is_one_attempt_not_two_products(self):
        from autotqft.search.programs.method_development_test import SOURCE_OK, STATEMENT
        worker = dshworker.Worker(self.root/'method', 'method-development')
        try:
            worker.dispatch('method-development.propose_method', dict(name='one-attempt',
                statement=STATEMENT, python_source=SOURCE_OK, rationale='Count one complete candidate attempt.'))
            result = worker.dispatch('method-development.run_method', dict(name='one-attempt',
                slots=1, parameters=[dict(n=2)]))
            self.assertEqual(result['slots_charged'], 1)
            self.assertEqual(len(worker.ledger['candidates']), 1)
            self.assertEqual(len(worker.ledger['method_development']['experiments']), 1)
            self.assertEqual(worker.proposal_slots(), 1)
        finally:
            worker.close()

    def test_host_process_loss_finishes_the_admitted_operation_before_exiting(self):
        host = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(30)'])
        try:
            self.request(action='detach', pid=os.getpid())
            self.connection = 'host-process'
            self.request(action='attach', pid=host.pid)
            self.submit('survivor')
            host.terminate()
            host.wait(timeout=3)
            self.process.wait(timeout=3)
            result = self.request(action='status')['result']
            self.assertEqual(result['operation'], 'survivor')
            self.assertEqual(result['reply']['result']['integer'], 59604644775390625)
            self.assertEqual(self.process.returncode, 0)
            closure = json.loads((self.root/'worker/owner.json').read_text())['closure']
            self.assertEqual(closure['reason'], 'client_unavailable')
            self.assertEqual(closure['connection']['pid'], host.pid)
            self.assertIn(closure['observation']['state'], {'absent', 'zombie', 'not_running'})
            self.assertFalse(closure['connection']['released'])
        finally:
            if host.poll() is None:
                host.kill()
                host.wait()


if __name__ == '__main__':
    unittest.main()
