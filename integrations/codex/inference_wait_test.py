"""Native request boundary controls; no model response or tool is replayed."""
from contextlib import contextmanager, redirect_stderr
from http.client import HTTPConnection, IncompleteRead
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import io
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from unittest.mock import patch

from integrations.codex.inference_wait import InferenceWait, NativeReceivingQueue, retry_after, main


class NativeQueueTest(unittest.TestCase):
    def test_explicit_native_command_and_complete_queue_pages(self):
        self.assertIsNone(NativeReceivingQueue.selected(['custom-receiver', 'send']))
        native = NativeReceivingQueue.selected(['operator-wrapper', '-c', 'profile="test"',
                                               'queue', '--thread', 'original', '--message'])
        self.assertEqual(native.command, ['operator-wrapper', '-c', 'profile="test"'])
        def item(identifier, inputs):
            return {'id': identifier, 'input': inputs}
        pages = [{'data': [item('one', [{'type': 'text', 'text': 'first'}]),
                            item('mixed', [{'type': 'text', 'text': 'same'}, {'type': 'image', 'url': 'fixture'}])],
                  'nextCursor': 'next'},
                 {'data': [item('two', [{'type': 'text', 'text': 'second', 'text_elements': []}]),
                            item('annotated', [{'type': 'text', 'text': 'third', 'text_elements': ['fixture']}])],
                  'nextCursor': None}]
        with patch.object(native, 'call', side_effect=pages) as call:
            self.assertEqual(native.messages(), {'one': 'first', 'two': 'second'})
            self.assertEqual(call.call_args_list[1].args[1], {'threadId': 'original', 'cursor': 'next'})
        with patch.object(native, 'call', return_value={'deleted': False}) as call:
            native.discard(['one'])
            call.assert_called_once_with('thread/queue/delete',
                {'threadId': 'original', 'queuedSubmissionId': 'one'})


@contextmanager
def upstream(replies):
    calls = []

    class Handler(BaseHTTPRequestHandler):
        def do_POST(self):
            calls.append({'at': time.monotonic(), 'path': self.path,
                          'body': self.rfile.read(int(self.headers.get('Content-Length', '0'))),
                          'authorization': self.headers.get('Authorization')})
            code, headers, body = replies[min(len(calls)-1, len(replies)-1)]
            self.send_response(code)
            for key, value in headers.items():
                self.send_header(key, value)
            self.end_headers()
            self.wfile.write(body)

        do_GET = do_POST

        def log_message(self, *args):
            pass

    host = ThreadingHTTPServer(('127.0.0.1', 0), Handler)
    thread = threading.Thread(target=host.serve_forever, daemon=True)
    thread.start()
    try:
        address, port = host.server_address
        yield f'http://{address}:{port}/v1', calls
    finally:
        host.shutdown(); host.server_close(); thread.join()


@contextmanager
def adapter(url, **options):
    events = []
    host = InferenceWait(url, observe=events.append, delay=.01, max_delay=.04, **options)
    thread = threading.Thread(target=host.serve_forever, daemon=True)
    thread.start()
    try:
        yield host, events
    finally:
        host.stopping.set()
        host.shutdown(); host.server_close(); thread.join()


def request(host, path='/responses', method='POST'):
    connection = HTTPConnection('127.0.0.1', host.server_port, timeout=5)
    connection.request(method, host.base_path+path, b'{"model":"control","input":"same context"}',
                       {'Authorization': 'Bearer synthetic-test-value', 'Content-Type': 'application/json'})
    response = connection.getresponse()
    try:
        return response.status, response.read()
    finally:
        connection.close()


class InferenceWaitTest(unittest.TestCase):
    def test_literal_operands_do_not_become_transport_configuration(self):
        operand = '-cmodel_provider="literal prompt"'
        with patch('integrations.codex.inference_wait.subprocess.Popen') as start:
            start.return_value.wait.return_value = 0
            result = main(['--upstream', 'https://example.invalid/v1', '--',
                           'codex', '-C', '/tmp', 'exec', '--', operand, '--remote=literal'])
        self.assertEqual(result, 0)
        command = start.call_args.args[0]
        self.assertEqual(command[command.index('--'):], ['--', operand, '--remote=literal'])
        self.assertLess(command.index('exec'), command.index('model_provider="autotqft_wait"'))

    def test_native_provider_override_cannot_bypass_selected_transport(self):
        for provider in ('openai', 'selected_control'):
            for option in (['-c', 'model_provider="other"'],
                           ['--config=model_provider="other"'],
                           ['-cmodel_provider="other"']):
                with self.subTest(provider=provider, option=option), redirect_stderr(io.StringIO()), \
                        patch('integrations.codex.inference_wait.InferenceWait',
                              side_effect=AssertionError('Reject the override before creating a transport.')):
                    with self.assertRaises(SystemExit) as stopped:
                        main(['--upstream', 'https://example.invalid/v1', '--provider', provider,
                              '--', 'codex', 'app-server', '--stdio', *option])
                    self.assertEqual(stopped.exception.code, 2)

    def test_repeated_failure_waits_and_preserves_bytes(self):
        final = b'data: {"type":"response.completed","response":{"id":"one"}}\n\n'
        with upstream([(503, {}, b'capacity'), (503, {}, b'capacity'), (200, {}, final)]) as (url, calls):
            with adapter(url) as (host, events):
                self.assertEqual(request(host), (503, b'capacity'))
                self.assertEqual(request(host), (503, b'capacity'))
                self.assertEqual(request(host), (200, final))
        self.assertEqual(len(calls), 3)
        self.assertGreaterEqual(calls[1]['at']-calls[0]['at'], .009)
        self.assertGreaterEqual(calls[2]['at']-calls[1]['at'], .019)
        self.assertEqual([e['delay_seconds'] for e in events], [.01, .02])
        self.assertEqual(len({c['body'] for c in calls}), 1)
        self.assertEqual({c['path'] for c in calls}, {'/v1/responses'})
        self.assertEqual({c['authorization'] for c in calls}, {'Bearer synthetic-test-value'})
        self.assertNotIn('synthetic-test-value', json.dumps(events))

    def test_forwarder_never_issues_another_request(self):
        with upstream([(503, {}, b'capacity')]) as (url, calls), adapter(url) as (host, events):
            self.assertEqual(request(host), (503, b'capacity'))
            self.assertEqual(len(calls), 1)
            self.assertEqual(len(events), 1)

    def test_success_resets_the_failure_wait(self):
        replies = [(503, {}, b'capacity'), (200, {}, b'done'),
                   (502, {}, b'connection'), (200, {}, b'done')]
        with upstream(replies) as (url, calls), adapter(url) as (host, events):
            for status, headers, body in replies:
                self.assertEqual(request(host), (status, body))
            self.assertEqual([event['delay_seconds'] for event in events], [.01, .01])
            self.assertEqual([event['consecutive_failures'] for event in events], [1, 1])

    def test_auth_quota_unknown_and_non_inference_requests_pass_through(self):
        for status, method, path in [(401, 'POST', '/responses'), (403, 'POST', '/responses'),
                                     (429, 'POST', '/responses'), (400, 'POST', '/responses'),
                                     (503, 'POST', '/responses/compact'), (503, 'GET', '/models')]:
            with self.subTest(status=status, method=method, path=path):
                with upstream([(status, {}, b'original')]) as (url, calls), adapter(url) as (host, events):
                    self.assertEqual(request(host, path, method), (status, b'original'))
                    self.assertEqual(len(calls), 1)
                    self.assertEqual(events, [])

    def test_partial_response_is_never_replayed(self):
        with upstream([(200, {'Content-Length': '100'}, b'partial original')]) as (url, calls):
            with adapter(url) as (host, events):
                with self.assertRaises(IncompleteRead):
                    request(host)
                self.assertEqual(len(calls), 1)
                self.assertFalse(any(e['status'] == 'waiting' for e in events))

    def test_cancellation_during_backoff_stops_retries(self):
        with upstream([(503, {'Retry-After': '1'}, b'capacity')]) as (url, calls):
            with adapter(url) as (host, events):
                connection = HTTPConnection('127.0.0.1', host.server_port, timeout=3)
                connection.request('POST', host.base_path+'/responses', b'{}')
                deadline = time.monotonic()+2
                while not events and time.monotonic() < deadline:
                    time.sleep(.005)
                self.assertTrue(events)
                connection.close()
                deadline = time.monotonic()+2
                while not any(e['status'] == 'cancelled' for e in events) and time.monotonic() < deadline:
                    time.sleep(.005)
                self.assertEqual(events[-1]['status'], 'cancelled')
                self.assertEqual(len(calls), 1)

    def test_retry_after_is_a_lower_bound(self):
        with upstream([(503, {'Retry-After': '.04'}, b'capacity'), (200, {}, b'done')]) as (url, calls):
            with adapter(url) as (host, events):
                self.assertEqual(request(host), (503, b'capacity'))
                self.assertEqual(request(host), (200, b'done'))
                self.assertGreaterEqual(calls[1]['at']-calls[0]['at'], .039)
                self.assertEqual(events[0]['delay_seconds'], .04)

    def test_redirect_never_forwards_credentials_to_another_origin(self):
        with upstream([(200, {}, b'wrong')]) as (target, other_calls):
            with upstream([(302, {'Location': target}, b'redirect')]) as (url, calls):
                with adapter(url) as (host, events):
                    self.assertEqual(request(host), (302, b'redirect'))
                    self.assertEqual(other_calls, [])

    def test_invalid_configuration_and_retry_after(self):
        for value in ('http://example.invalid', 'https://name:secret@example.invalid',
                      'https://example.invalid?q=secret', 'file:///tmp/control'):
            with self.subTest(value=value), self.assertRaises(ValueError):
                InferenceWait(value)
        for value in (None, 'nonsense', '-1', 'inf', 'nan'):
            self.assertEqual(retry_after(value), 0)


@unittest.skipUnless(sys.platform == 'darwin' and Path('/usr/bin/sandbox-exec').is_file()
                     or sys.platform == 'linux' and shutil.which('bwrap'),
                     'Requires the qualified native file-confinement backend.')
class OwnerReceivingLifetimeTest(unittest.TestCase):
    """Real adapter/confinement, scripted native command; no model inference."""
    def fixture(self):
        from autotqft.realization.research_receiving_test import ReceivingTest
        fixture = ReceivingTest(); fixture.setUp(); self.addCleanup(fixture.doCleanups)
        return fixture

    def until(self, predicate, timeout=10):
        deadline = time.monotonic()+timeout
        while not predicate():
            self.assertLess(time.monotonic(), deadline, 'Bounded receiving control did not complete.')
            time.sleep(.05)

    @staticmethod
    def processes():
        rows = subprocess.check_output(['ps', '-axo', 'pid=,ppid=,stat='], text=True)
        return {int(pid): (int(parent), state) for pid, parent, state in
                (line.split() for line in rows.splitlines())}

    @contextmanager
    def owner(self, f):
        from autotqft.execution import investment
        source = Path(__file__).resolve().with_name('inference_wait.py')
        with tempfile.TemporaryDirectory(prefix='receiving-entry-', dir=Path.home()) as tmp:
            root = Path(tmp)
            native = root/'native'
            native.write_text('#!'+sys.executable+'\nimport os,time\nfrom pathlib import Path\n'
                +'Path('+repr(str(root/'pid'))+').write_text(str(os.getpid()))\n'
                +'while not Path('+repr(str(root/'stop'))+').exists(): time.sleep(.02)\n')
            native.chmod(0o700)
            with investment.transaction(f.program.database) as db:
                command = db.execute('SELECT command FROM investment_receiver WHERE id=1').fetchone()['command']
            config = root/'receiver.json'; config.write_text(command)
            errors = root/'stderr'
            with errors.open('w') as stream:
                process = subprocess.Popen([sys.executable, str(source),
                    '--upstream', 'https://example.invalid/v1', '--receiving-root', str(f.program.root),
                    '--receiving-command-json', str(config), '--', str(native), 'app-server', '--stdio'],
                    env={**os.environ, 'PYTHONPATH': str(source.parents[2]/'prototype')}, cwd=root,
                    stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=stream, start_new_session=True)
                try:
                    self.until(lambda: 'owner_receiving_available' in errors.read_text()
                               or process.poll() is not None)
                    self.assertIsNone(process.poll(), errors.read_text())
                    self.until(lambda: (root/'pid').is_file())
                    yield process, errors, int((root/'pid').read_text())
                finally:
                    (root/'stop').touch()
                    # This is the fresh fixture's process group only. It also
                    # cleans the scripted native child after parent-only loss.
                    try:
                        os.killpg(process.pid, signal.SIGKILL)
                    except ProcessLookupError:
                        pass
                    process.wait(timeout=5)

    def helpers(self, process, native_pid):
        rows = self.processes()
        descendants = {process.pid}
        while True:
            expanded = descendants | {pid for pid, (parent, _) in rows.items() if parent in descendants}
            if expanded == descendants:
                break
            descendants = expanded
        helpers = descendants - {process.pid, native_pid}
        self.assertTrue(helpers)
        return helpers

    def exited(self, pids):
        rows = self.processes()
        return all(pid not in rows or rows[pid][1].startswith('Z') for pid in pids)

    def test_documented_script_entry_receives_from_an_external_cwd(self):
        f = self.fixture()
        with self.owner(f) as (_, errors, _):
            f.program.dispatch(f.request, f.host)
            self.until(lambda: len(f.notices()) == 1)
            self.until(lambda: f.program.pending_returns()[0]['notified_at'] is not None)
            self.assertNotIn('owner_receiving_unavailable', errors.read_text())
            self.assertEqual(len(f.fixture.calls), 1)

    def test_parent_and_group_loss_leave_later_returns_unattempted(self):
        for whole_group in (False, True):
            with self.subTest(whole_group=whole_group):
                f = self.fixture()
                with self.owner(f) as (process, _, native_pid):
                    helpers = self.helpers(process, native_pid)
                    (os.killpg if whole_group else os.kill)(process.pid, signal.SIGKILL)
                    process.wait(timeout=5)
                    self.until(lambda: self.exited(helpers), timeout=5)
                    f.program.returned(f.request, {'status': 'stage_incomplete', 'reason': 'Returned after owner loss.'})
                    time.sleep(.15)
                    row, = f.program.pending_returns()
                    self.assertIsNone(row['attempted_at'])
                    self.assertEqual(f.notices(), [])
                with self.owner(f):
                    self.until(lambda: len(f.notices()) == 1)
                self.assertEqual(f.fixture.calls, [])

    def test_owner_loss_during_a_send_preserves_uncertainty(self):
        f = self.fixture()
        started = f.fixture.root/'send-started'
        f.program.configure_receiving(command=[sys.executable, '-c',
            'import time; from pathlib import Path; '
            f'Path({str(started)!r}).open("a").write("attempt\\n"); time.sleep(30)'])
        with self.owner(f) as (process, _, native_pid):
            helpers = self.helpers(process, native_pid)
            f.program.returned(f.request, {'status': 'stage_incomplete', 'reason': 'A fixture failure.'})
            self.until(started.exists)
            os.killpg(process.pid, signal.SIGKILL)
            process.wait(timeout=5)
            self.until(lambda: self.exited(helpers), timeout=5)
        row, = f.program.pending_returns()
        self.assertIsNotNone(row['attempted_at'])
        self.assertIsNone(row['notified_at'])
        with self.owner(f):
            time.sleep(.2)
            self.assertEqual(started.read_text(), 'attempt\n')
        self.assertEqual(f.fixture.calls, [])


if __name__ == '__main__':
    unittest.main()
