"""Opt-in controls using the installed, unmodified native host.

AUTOTQFT_NATIVE_CONTROL=1 python -m unittest integrations.codex.native_wait_test
Only newly created control threads are touched. Model responses here are
scripted; real-agent qualification is recorded separately.
"""
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import queue
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from urllib.parse import urlsplit

from integrations.codex.inference_wait import InferenceWait


def response_item(item):
    response = {'id': 'resp_control', 'status': 'completed', 'output': [item],
                'usage': {'input_tokens': 1, 'output_tokens': 1, 'total_tokens': 2}}
    events = [{'type': 'response.created', 'response': {'id': 'resp_control'}},
              {'type': 'response.output_item.done', 'output_index': 0, 'item': item},
              {'type': 'response.completed', 'response': response}]
    return ''.join('data: '+json.dumps(event)+'\n\n' for event in events).encode()


def goal_response(status):
    return response_item({'type': 'custom_tool_call', 'id': 'fc_control', 'call_id': 'call_control',
                          'name': 'exec', 'namespace': 'functions',
                          'input': 'text(await tools.update_goal({status: '+json.dumps(status)+'}));'})


FINAL = response_item({'type': 'message', 'id': 'msg_control', 'role': 'assistant',
                       'status': 'completed', 'content': [{'type': 'output_text', 'text': 'Control finished.'}]})


class Native:
    def __init__(self, command, cwd, *, environment=None):
        self.events = []
        self.messages = queue.Queue()
        self.counter = 0
        self.thread = None
        self.stderr = (Path(cwd)/'native.stderr').open('w')
        self.process = subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                        stderr=self.stderr, text=True, bufsize=1, env=environment)
        threading.Thread(target=self.receive, daemon=True).start()

    def receive(self):
        for line in self.process.stdout:
            event = json.loads(line)
            self.events.append(event)
            self.messages.put(event)
        self.messages.put({'closed': self.process.poll()})

    def call(self, method, params):
        self.counter += 1
        request_id = self.counter
        self.process.stdin.write(json.dumps({'id': request_id, 'method': method, 'params': params})+'\n')
        self.process.stdin.flush()
        result = self.until(lambda e: e.get('id') == request_id)
        if 'error' in result:
            raise RuntimeError(result['error'])
        return result.get('result')

    def until(self, predicate, timeout=30):
        deadline = time.monotonic()+timeout
        while True:
            event = self.messages.get(timeout=max(.01, deadline-time.monotonic()))
            if 'closed' in event:
                raise RuntimeError('Native host exited; inspect its private stderr.')
            if predicate(event):
                return event
            if time.monotonic() >= deadline:
                raise TimeoutError('Native control deadline reached.')

    def start(self, cwd, **options):
        self.call('initialize', {'clientInfo': {'name': 'autotqft_native_control', 'version': '0'},
                                'capabilities': {'experimentalApi': True}})
        self.process.stdin.write('{"method":"initialized"}\n'); self.process.stdin.flush()
        self.started_thread = self.call('thread/start', {'cwd': str(cwd), 'ephemeral': False,
                                               'approvalPolicy': 'never', 'sandbox': 'read-only',
                                               **options})['thread']
        self.thread = self.started_thread['id']

    def goal(self, status='active', objective='Isolated native inference control. Finish the control.'):
        return self.call('thread/goal/set', {'threadId': self.thread, 'status': status,
                                           'objective': objective, 'origin': 'user'})

    def snapshot(self):
        return self.call('thread/goal/get', {'threadId': self.thread})['goal']

    def close(self):
        try:
            if self.thread and self.process.poll() is None:
                self.call('thread/goal/clear', {'threadId': self.thread, 'origin': 'user'})
                self.call('thread/archive', {'threadId': self.thread})
        finally:
            self.process.terminate()
            self.process.wait(timeout=10)
            self.stderr.close()
            self.process.stdin.close(); self.process.stdout.close()


@contextmanager
def control(replies, *, wrapped=False, default_provider=False, global_options=False,
            receiving_root=None, receiving_command=None, workspace=None, sandbox='read-only',
            environment=None):
    calls = []

    class Provider(BaseHTTPRequestHandler):
        def do_POST(self):
            self.rfile.read(int(self.headers.get('Content-Length', '0')))
            calls.append(time.monotonic())
            status, payload = replies[min(len(calls)-1, len(replies)-1)]
            self.send_response(status)
            self.send_header('Content-Type', 'text/event-stream' if status == 200 else 'application/json')
            self.send_header('Content-Length', str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)

        def log_message(self, *args):
            pass

    with tempfile.TemporaryDirectory(prefix='autotqft-native-wait-') as tmp:
        upstream = ThreadingHTTPServer(('127.0.0.1', 0), Provider)
        serving = threading.Thread(target=upstream.serve_forever, daemon=True); serving.start()
        events = []
        address, port = upstream.server_address
        url = f'http://{address}:{port}/v1'
        bridge = InferenceWait(url, delay=.1, max_delay=.2, observe=events.append)
        forwarding = threading.Thread(target=bridge.serve_forever, daemon=True); forwarding.start()
        config = {'model_provider': 'autotqft_control', 'model': 'gpt-6-astra',
                  'model_providers.autotqft_control.name': 'Isolated control',
                  'model_providers.autotqft_control.wire_api': 'responses',
                  'model_providers.autotqft_control.requires_openai_auth': False,
                  'model_providers.autotqft_control.supports_websockets': False,
                  'model_providers.autotqft_control.request_max_retries': 0,
                  'model_providers.autotqft_control.stream_max_retries': 2,
                  'features.goals': True}
        if not wrapped:
            config['model_providers.autotqft_control.base_url'] = bridge.endpoint
        else:
            # The adapter must select this provider itself. Preselecting it here
            # would conceal a bypass through the native default provider.
            del config['model_provider']
            del config['model_providers.autotqft_control.supports_websockets']
            del config['model_providers.autotqft_control.request_max_retries']
            del config['model_providers.autotqft_control.stream_max_retries']
        if default_provider:
            config = {'model': 'gpt-6-astra', 'features.goals': True}
        command = [shutil.which('codex'), *(['-C', tmp] if global_options else []), 'app-server', '--stdio']
        for key, value in config.items():
            command += ['-c', f'{key}={json.dumps(value)}']
        if wrapped:
            command = [sys.executable, str(Path(__file__).with_name('inference_wait.py')),
                       '--upstream', url, '--provider', 'openai' if default_provider else 'autotqft_control', '--delay', '.1',
                       '--max-delay', '.2', '--retries', '2',
                       *(['--receiving-root', str(receiving_root), '--receiving-command-json', str(receiving_command)]
                         if receiving_root else []), '--', *command]
        native = Native(command, tmp, environment=environment)
        try:
            native.start(workspace or tmp, sandbox=sandbox)
            yield native, calls, events
        finally:
            native.close()
            bridge.stopping.set(); bridge.shutdown(); bridge.server_close(); forwarding.join()
            upstream.shutdown(); upstream.server_close(); serving.join()


@unittest.skipUnless(os.environ.get('AUTOTQFT_NATIVE_CONTROL') == '1' and shutil.which('codex'),
                     'Opt in to installed native-host controls.')
class NativeWaitTest(unittest.TestCase):
    def test_native_cli_waits_without_a_failed_turn(self):
        for wrapped in (False, True):
            with self.subTest(wrapped=wrapped):
                with control([(503, b'{}'), (503, b'{}'), (200, goal_response('complete')), (200, FINAL)],
                             wrapped=wrapped) as (native, calls, waits):
                    native.goal()
                    event = native.until(lambda e: e.get('method') == 'turn/completed')
                    self.assertEqual(event['params']['turn']['status'], 'completed', event['params']['turn'].get('error'))
                    self.assertEqual(native.snapshot()['status'], 'complete')
                    self.assertFalse(any(e.get('method') == 'error' and not e['params']['willRetry'] for e in native.events))
                    self.assertEqual(len(calls), 4)
                    self.assertGreaterEqual(calls[1]-calls[0], .09)
                    self.assertGreaterEqual(calls[2]-calls[1], .19)

    def test_agent_block_is_not_reactivated_after_capacity_error(self):
        with control([(200, goal_response('blocked')), (503, b'{}'), (200, FINAL)]) as (native, calls, waits):
            native.goal()
            native.until(lambda e: e.get('method') == 'turn/completed')
            self.assertEqual(native.snapshot()['status'], 'blocked')
            self.assertEqual(len([e for e in native.events if e.get('method') == 'turn/started']), 1)

    def test_native_interrupt_cancels_the_wait(self):
        with control([(503, b'{}')]) as (native, calls, waits):
            native.goal()
            started = native.until(lambda e: e.get('method') == 'turn/started')
            deadline = time.monotonic()+5
            while not waits and time.monotonic() < deadline:
                time.sleep(.005)
            self.assertTrue(waits)
            native.goal('paused')
            native.call('turn/interrupt', {'threadId': native.thread, 'turnId': started['params']['turn']['id']})
            time.sleep(.35)
            self.assertEqual(native.snapshot()['status'], 'paused')
            self.assertEqual(len(calls), 1)
            self.assertTrue(any(e['status'] == 'cancelled' for e in waits))

    def test_native_unknown_quota_and_exhaustion_remain_stopped(self):
        for status, count in ((418, 3), (429, 1), (503, 3)):
            with self.subTest(status=status), control([(status, b'{}')]) as (native, calls, waits):
                native.goal()
                finished = native.until(lambda e: e.get('method') == 'turn/completed')
                self.assertEqual(finished['params']['turn']['status'], 'failed')
                self.assertNotEqual(native.snapshot()['status'], 'active')
                self.assertEqual(len(calls), count)
                if status != 503:
                    self.assertEqual(waits, [])  # Native classification and retry policy remain native.

    def test_native_token_budget_remains_a_stop(self):
        with control([(200, FINAL)]) as (native, calls, waits):
            native.call('thread/goal/set', {'threadId': native.thread, 'status': 'active',
                'objective': 'Isolated native budget control.', 'tokenBudget': 1, 'origin': 'user'})
            native.until(lambda e: e.get('method') == 'turn/completed')
            self.assertEqual(native.snapshot()['status'], 'budgetLimited')
            self.assertEqual(len(calls), 1)
            self.assertEqual(waits, [])

    def test_wrapper_selects_the_provider_without_native_preselection(self):
        for default in (False, True):
            for global_options in (False, True):
                with self.subTest(default_provider=default, global_options=global_options), \
                        control([], wrapped=True, default_provider=default,
                                global_options=global_options) as (native, calls, waits):
                    config = native.call('config/read', {'includeLayers': False})['config']
                    expected = 'autotqft_wait' if default else 'autotqft_control'
                    self.assertEqual(config['model_provider'], expected)
                    self.assertEqual(native.started_thread['modelProvider'], expected)
                    self.assertEqual(config['model'], 'gpt-6-astra')
                    endpoint = urlsplit(config['model_providers'][expected]['base_url'])
                    self.assertEqual((endpoint.scheme, endpoint.hostname), ('http', '127.0.0.1'))
                    self.assertIsNotNone(endpoint.port)
                    self.assertFalse(config['model_providers'][expected]['supports_websockets'])
                    self.assertEqual(config['model_providers'][expected]['stream_max_retries'], 2)
                    if not default:
                        self.assertEqual(config['model_providers'][expected]['name'], 'Isolated control')
                        self.assertFalse(config['model_providers'][expected]['requires_openai_auth'])
                    self.assertEqual(calls, [])

    def test_default_openai_wrapper_exhaustion_is_bounded(self):
        with control([(503, b'{}')], wrapped=True, default_provider=True) as (native, calls, waits):
            native.goal()
            finished = native.until(lambda e: e.get('method') == 'turn/completed')
            self.assertEqual(finished['params']['turn']['status'], 'failed')
            self.assertNotEqual(native.snapshot()['status'], 'active')
            self.assertEqual(len(calls), 3)


if __name__ == '__main__':
    unittest.main()
