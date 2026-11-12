"""Bounded waiting at a native host's HTTP inference boundary.

The native host owns retries, goals, tools, credentials and cancellation. This
adapter paces transient failures before forwarding them. It never issues a
second request, resumes a goal or replays a response stream.
"""
from __future__ import annotations

import argparse
from contextlib import contextmanager
from email.utils import parsedate_to_datetime
from http.client import HTTPException
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import math
import os
from pathlib import Path
import select
import queue
import signal
import socket
import ssl
import stat
import subprocess
import sys
import threading
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def retry_after(value: str | None) -> float:
    if value is None:
        return 0
    try:
        delay = float(value)
    except ValueError:
        try:
            delay = parsedate_to_datetime(value).timestamp() - time.time()
        except (ValueError, TypeError, OverflowError):
            return 0
    return max(0, delay) if math.isfinite(delay) else 0


class InferenceWait(ThreadingHTTPServer):
    daemon_threads = True

    def __init__(self, upstream: str, *, delay: float = 10,
                 max_delay: float = 60, timeout: float = 300, observe=None):
        url = urlsplit(upstream)
        if (url.scheme not in ('http', 'https') or not url.hostname
                or url.username or url.password or url.query or url.fragment
                or (url.scheme == 'http' and url.hostname not in ('127.0.0.1', '::1', 'localhost'))):
            raise ValueError('Select the original HTTPS inference base URL (or a loopback control).')
        if any(not math.isfinite(v) or v <= 0 for v in (delay, max_delay, timeout)):
            raise ValueError('Wait/timeout values must be positive and finite.')
        self.upstream = upstream.rstrip('/')
        self.base_path = url.path.rstrip('/')
        self.delay, self.max_delay, self.timeout = delay, max_delay, timeout
        self.backoff = min(delay, max_delay)
        self.failures = 0
        self.pacing_lock = threading.Lock()
        self.observe = observe or (lambda event: print(json.dumps(event), file=sys.stderr, flush=True))
        self.opener = build_opener(NoRedirect())
        self.stopping = threading.Event()
        super().__init__(('127.0.0.1', 0), Forward)

    @property
    def endpoint(self) -> str:
        host, port = self.server_address
        return f'http://{host}:{port}{self.base_path}'

    def server_close(self):
        self.stopping.set()
        super().server_close()


class Forward(BaseHTTPRequestHandler):
    server: InferenceWait

    def log_message(self, *args):
        pass  # Never put request URLs, response bodies or credentials in diagnostics.

    def connected(self) -> bool:
        if self.server.stopping.is_set():
            return False
        try:
            readable, _, _ = select.select([self.connection], [], [], 0)
            return not readable or bool(self.connection.recv(1, socket.MSG_PEEK))
        except OSError:
            return False

    def wait(self, seconds: float) -> bool:
        deadline = time.monotonic() + seconds
        while self.connected():
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                return True
            self.server.stopping.wait(min(.1, remaining))
        self.server.observe({'status': 'cancelled'})
        return False

    def do_GET(self):
        self.forward()

    def do_POST(self):
        self.forward()

    @staticmethod
    def headers_without_hops(headers):
        excluded = {'connection', 'proxy-connection', 'keep-alive', 'te', 'trailer',
                    'transfer-encoding', 'upgrade', 'host'}
        excluded.update(x.strip().lower() for x in headers.get('Connection', '').split(','))
        return {key: value for key, value in headers.items() if key.lower() not in excluded}

    def forward(self):
        path = urlsplit(self.path)
        if path.scheme or path.netloc or not self.path.startswith('/'):
            self.send_error(400)
            return
        if self.server.base_path and not path.path.startswith(self.server.base_path+'/'):
            self.send_error(404)
            return
        relative = self.path[len(self.server.base_path):]
        if self.headers.get('Transfer-Encoding'):
            self.send_error(400, 'A content length is required for request forwarding.')
            return
        try:
            length = int(self.headers.get('Content-Length', '0'))
            if length < 0:
                raise ValueError
        except ValueError:
            self.send_error(400)
            return
        body = self.rfile.read(length) if length else None
        if length and len(body) != length:
            return
        request = Request(self.server.upstream + relative, data=body,
                          headers=self.headers_without_hops(self.headers), method=self.command)
        retryable_request = self.command == 'POST' and urlsplit(relative).path == '/responses'
        if not self.connected():
            return
        response = None
        try:
            response = self.server.opener.open(request, timeout=self.server.timeout)
            status = response.code
        except HTTPError as error:
            response, status = error, error.code
        except (URLError, OSError, HTTPException) as error:
            reason = error.reason if isinstance(error, URLError) else error
            status = ('connection_unavailable' if isinstance(reason, (ConnectionError, TimeoutError))
                      and not isinstance(reason, ssl.SSLError) else 'connection_failed')
        try:
            transient = status in (500, 502, 503, 504, 'connection_unavailable')
            if retryable_request and transient:
                with self.server.pacing_lock:
                    delay = self.server.backoff
                    self.server.backoff = min(2*delay, self.server.max_delay)
                    self.server.failures += 1
                    failures = self.server.failures
                if response is not None:
                    delay = max(delay, retry_after(response.headers.get('Retry-After')))
                self.server.observe({'status': 'waiting', 'failure': status,
                                     'consecutive_failures': failures, 'delay_seconds': delay})
                if not self.wait(delay):
                    return
            elif retryable_request and status == 200:
                with self.server.pacing_lock:
                    self.server.backoff = min(self.server.delay, self.server.max_delay)
                    self.server.failures = 0
            if response is None:
                self.server.observe({'status': 'unavailable', 'failure': status})
                self.send_error(502, 'Inference connection unavailable.')
                return
            self.send_response(response.code)
            for key, value in self.headers_without_hops(response.headers).items():
                self.send_header(key, value)
            self.send_header('Connection', 'close')
            self.end_headers()
            # read1 preserves streaming; read(n) can wait for n bytes.
            while self.connected():
                chunk = response.read1(65536)
                if not chunk:
                    break
                self.wfile.write(chunk)
                self.wfile.flush()
        except (OSError, ValueError, HTTPException):
            self.server.observe({'status': 'stream_closed'})
        finally:
            if response is not None:
                response.close()
            self.close_connection = True


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--upstream', required=True, help='The already selected inference base URL.')
    parser.add_argument('--provider', default='openai', help='The existing native provider ID to select.')
    parser.add_argument('--retries', type=int, default=5)
    parser.add_argument('--delay', type=float, default=10)
    parser.add_argument('--max-delay', type=float, default=60)
    parser.add_argument('--timeout', type=float, default=300, help='Upstream socket timeout in seconds.')
    parser.add_argument('--receiving-root', help='This owner\'s existing Program root; notify from the external host.')
    parser.add_argument('--receiving-command-json', help='Operator-selected argv JSON, read once before starting the host.')
    parser.add_argument('command', nargs=argparse.REMAINDER, help='-- codex [native arguments]')
    args = parser.parse_args(argv)
    command = args.command[1:] if args.command[:1] == ['--'] else args.command
    if not command or not args.provider.replace('_', '').replace('-', '').isalnum():
        parser.error('Provide a native command and an alphanumeric provider ID.')
    if args.retries < 0:
        parser.error('The native retry count must be nonnegative.')
    receiver = None
    if bool(args.receiving_root) != bool(args.receiving_command_json):
        parser.error('Select both the Program root and an operator-owned notification command file.')
    if args.receiving_root:
        # Optional and explicit. Do not import the scientific framework for
        # ordinary native inference, discover peers or create another Program.
        receiver = receiving_selection(args.receiving_root)
        receiving_command = json.loads(Path(args.receiving_command_json).read_text())
        if (not isinstance(receiving_command, list) or not receiving_command or
                any(not isinstance(arg, str) or not arg or '\0' in arg for arg in receiving_command)):
            parser.error('The notification command must be a nonempty argv list.')
    # Only tokens before the native option terminator are configuration. Keep
    # prompt/script operands literal, including ones resembling native flags.
    boundary = command.index('--', 1) if '--' in command[1:] else len(command)
    native_options = command[1:boundary]
    if '--remote' in native_options or any(arg.startswith('--remote=') for arg in native_options):
        parser.error('This local adapter needs an owned local native host.')
    provider = 'autotqft_wait' if args.provider == 'openai' else args.provider
    for index, arg in enumerate(native_options):
        value = (native_options[index+1] if arg in ('-c', '--config') and index+1 < len(native_options)
                 else arg[len('--config='):] if arg.startswith('--config=')
                 else arg[2:] if arg.startswith('-c') and arg != '-c' else '')
        key = value.partition('=')[0].strip()
        if key == 'model_provider' or any(
                key == f'model_providers.{provider}.{field}'
                for field in ('base_url', 'supports_websockets', 'request_max_retries', 'stream_max_retries')):
            parser.error('Select the transport with adapter options; native overrides would bypass it.')
    server = InferenceWait(args.upstream, delay=args.delay,
                           max_delay=args.max_delay, timeout=args.timeout)
    serving = threading.Thread(target=server.serve_forever, daemon=True)
    serving.start()
    options = ['-c', f'model_provider={json.dumps(provider)}',
               '-c', f'model_providers.{provider}.base_url={json.dumps(server.endpoint)}',
               '-c', f'model_providers.{provider}.supports_websockets=false',
               '-c', f'model_providers.{provider}.request_max_retries=0',
               '-c', f'model_providers.{provider}.stream_max_retries={args.retries}']
    if args.provider == 'openai':
        # Built-in provider IDs cannot be overridden. A supported custom
        # Responses provider keeps the original native OpenAI authentication.
        options += ['-c', 'model_providers.autotqft_wait.name="OpenAI"',
                    '-c', 'model_providers.autotqft_wait.wire_api="responses"',
                    '-c', 'model_providers.autotqft_wait.requires_openai_auth=true',
                    '-c', 'model_providers.autotqft_wait.env_http_headers.OpenAI-Organization="OPENAI_ORGANIZATION"',
                    '-c', 'model_providers.autotqft_wait.env_http_headers.OpenAI-Project="OPENAI_PROJECT"']
    # Only the transport is selected here. Native model, permissions, account,
    # goals, tools and input remain the caller's original choices.
    # Append to the selected native parser, before literal operands. This works
    # with leading global options and nested subcommands without reimplementing
    # Codex's argument grammar. The root flag keeps any TUI endpoint local.
    launch = [command[0], '--no-daemon', *command[1:boundary], *options, *command[boundary:]]
    try:
        child = subprocess.Popen(launch)
        receiving = None
        if receiver is not None:
            receiving = threading.Thread(target=receive_owner_returns,
                args=(receiver, receiving_command, server.stopping, server.observe), daemon=True)
            receiving.start()
        previous = signal.signal(signal.SIGTERM, lambda signum, frame: child.send_signal(signum))
        while True:
            try:
                return child.wait()
            except KeyboardInterrupt:
                # The terminal sends this to the native child too. Let its
                # ordinary pause/exit handling finish; do not kill that host.
                continue
    finally:
        if 'previous' in locals():
            signal.signal(signal.SIGTERM, previous)
        server.stopping.set()
        if 'receiving' in locals() and receiving is not None:
            receiving.join()
        server.shutdown()
        server.server_close()
        serving.join()


def receiving_selection(root):
    """Select filesystem identity without opening any mutable SQLite database."""
    root = Path(root).resolve(strict=True)
    identities = []
    for path, check in ((root, stat.S_ISDIR), (root/'investment.sqlite', stat.S_ISREG)):
        value = path.lstat()
        if not check(value.st_mode) or path != root and value.st_nlink != 1:
            raise ValueError('Select an original Program directory and regular database.')
        identities.append([value.st_dev, value.st_ino])
    return {'root': str(root), 'identities': identities}


def receiving_helper():
    """Database access runs inside the existing Files namespace, never outside it.

    The parent alone executes its fixed notification command. The child can
    propose a message and receive that command's result, not select executable
    code or paths for the external host. SQLite and all its sidecars retain the
    same write grant even if a path changes after an identity check.
    """
    from autotqft.realization.research_investment import Program
    config = json.loads(sys.stdin.readline())
    root = Path(config['root'])
    replies = queue.Queue()

    def receive_replies():
        # This pipe has exactly one writer: the external owner process. Listen
        # while idle as well as during a send. EOF also arrives after SIGKILL,
        # without relying on that owner's Python cleanup or another DB poll.
        try:
            for line in sys.stdin:
                replies.put(line)
        finally:
            os._exit(0)

    threading.Thread(target=receive_replies, daemon=True).start()

    def deliver(command, message):
        print(json.dumps({'notice': message}), flush=True)
        return json.loads(replies.get())['error']

    previous = object()
    while True:
        try:
            # Refuse pre-existing aliases and replacement files. Confinement,
            # rather than this check, closes concurrent pathname substitution.
            if receiving_selection(root) != config['selection']:
                raise ValueError('The selected Program or database was replaced.')
            program = Program(root)
            program.notify_returns(expected_command=config['command'], deliver=deliver)
            status = None
        except EOFError:
            return
        except Exception as exc:
            status = type(exc).__name__
        if status != previous:
            print(json.dumps({'status': 'owner_receiving_unavailable' if status else 'owner_receiving_available',
                              'error': status}), flush=True)
            previous = status
        time.sleep(config['interval'])


@contextmanager
def receiving_process(selection, command, interval):
    """Reuse host file confinement for one long-lived, non-inference receiver."""
    from autotqft.execution.files import FileGrants, operator_path
    root = Path(selection['root'])
    source = operator_path(__file__, root)
    repository = source.parents[2]
    environment = {'PATH': os.defpath, 'PYTHONSAFEPATH': '1',
                   'PYTHONPATH': os.pathsep.join((str(repository/'prototype'), str(repository)))}
    operator_path(sys.executable, root)  # Validate aliases but preserve venv identity.
    files = FileGrants({'workspace': str(root), 'read_paths': [],
        'python': sys.executable,
        'runtime_paths': [str(repository), sys.prefix, sys.base_prefix]})
    if files.workspace != root:
        raise ValueError('The selected Program root was redirected before confinement.')
    launch = [*files.command(source, environment), '--owner-receiving-helper']
    child = subprocess.Popen(launch, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
        env=environment, cwd=root, bufsize=0)
    config = {'root': str(root), 'selection': selection, 'command': command, 'interval': interval}
    try:
        child.stdin.write((json.dumps(config)+'\n').encode())
        yield child
    finally:
        try:
            if child.poll() is None:
                child.terminate()
            child.wait(timeout=3)
        except subprocess.TimeoutExpired:
            child.kill()
            child.wait()
        except ProcessLookupError:
            child.wait()
        child.stdin.close(); child.stdout.close()


def receive_owner_returns(selection, command, stopping, observe, interval=1):
    """Drain one selected owner's returns in its existing external host.

    No inference runs here. Program owns notification identity, uncertainty and
    acknowledgement; the native host owns queueing and active turns. This loop
    ends with that host and neither dispatches nor recovers scientific work.
    """
    from autotqft.realization.research_receiving import send_notice
    previous = None
    while not stopping.is_set():
        try:
            with receiving_process(selection, command, interval) as child:
                buffered = b''
                while not stopping.is_set():
                    if not select.select([child.stdout], [], [], .1)[0]:
                        continue
                    chunk = os.read(child.stdout.fileno(), 65536)
                    if not chunk:
                        raise RuntimeError('Confined receiving process exited.')
                    buffered += chunk
                    while b'\n' in buffered:
                        line, buffered = buffered.split(b'\n', 1)
                        event = json.loads(line)
                        if 'notice' in event:
                            error = send_notice(command, event['notice'])
                            child.stdin.write((json.dumps({'error': error})+'\n').encode())
                        elif event != previous:
                            observe(event)
                            previous = event
        except Exception as exc:
            event = {'status': 'owner_receiving_unavailable', 'error': type(exc).__name__}
            if event != previous:
                observe(event)
                previous = event
        stopping.wait(interval)


if __name__ == '__main__':
    raise SystemExit(receiving_helper() if sys.argv[1:] == ['--owner-receiving-helper'] else main())
