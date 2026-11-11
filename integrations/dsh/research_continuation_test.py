"""Native DSH -> detached C -> host review -> original results -> lattice feedback.

Only model choices and the mathematical fixture are scripted. Both inference
hosts and C commands are real processes. These are operational qualifications.
"""

import json
import os
from pathlib import Path
import subprocess
import sys
import time
import unittest
from unittest.mock import patch

from autotqft.execution import local
from autotqft.realization import research_host
from autotqft.realization import research_host_test
from autotqft.realization import research_loop, study_handoff
from autotqft.realization import proposal_check_feedback_test
from autotqft.realization import proposal_check_program_test


class NativeInvestmentTest(unittest.TestCase):
    def test_cold_local_receiving_during_authority_outage(self):
        self.authority_outage_control(remote=False)

    def test_cold_remote_receiving_during_authority_outage(self):
        self.authority_outage_control(remote=True)

    def authority_outage_control(self, *, remote):
        from autotqft.execution import investment
        from autotqft.realization.research_investment import Program
        from autotqft.realization.research_investment_test import SCOPE
        from research_files import Files
        fixture = research_host_test.ResearchHostTest(); fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        selected = fixture.root/'selected.txt'; selected.write_text('selected original')
        pool = local.configure(fixture.root/'execution', memory_bytes=512*1024**2, threads=2)
        runtime = {**fixture.runtime, 'python': sys.executable, 'pool': str(pool),
                   'runtime_paths': [sys.prefix, sys.base_prefix], 'read_paths': [str(selected)],
                   'environment': {'PATH': '/usr/bin:/bin', 'PYTHONPATH': ''}}
        if remote:
            science = fixture.root/'remote-science'; science.mkdir()
            owner = fixture.root/'remote-owner.json'
            owner.write_text(json.dumps({**runtime, 'workspace': str(science)}))
            runtime['remote'] = {'workspace': str(science), 'read_paths': [str(selected)],
                'command': [sys.executable, '-B', str(research_host.REPO/'integrations/dsh/research_files.py'), str(owner)]}
        program = Program.create(fixture.root/'control', owner='consumption owner', purpose='Native receiving control.')
        host = research_host.Host(runtime)
        root = host.prepare(fixture.root/'outage-episode', fixture.candidate, None, fixture.category)
        request = program.request('numerical-episode', root, purpose=SCOPE['purpose'])['request']
        program.accept([request], scope=SCOPE, reason='One original native inquiry.')
        invocations = []
        def attach(caller):
            native = caller.launch_native
            def launch(role, task, run, **options):
                invocations.append((run, options))
                execute = subprocess.run
                def selected_command(command, **kwargs):
                    command = [*command, '--route', 'autotqft-mock', '--model', 'mock', '--effort', '',
                        '--dsh-patch', str(research_host.REPO/'integrations/dsh/packages/bundle/tests/fixtures/mock-files.patch.yml')]
                    kwargs['env'] = {**kwargs['env'], 'AUTOTQFT_MOCK_FILES_CONTEXT': 'investment-outage',
                                     'AUTOTQFT_MOCK_FILES_INPUT': str(selected)}
                    kwargs['timeout'] = 60
                    return execute(command, **kwargs)
                with patch.object(research_host.subprocess, 'run', side_effect=selected_command):
                    return native(role, task, run, **options)
            caller.launch = launch
        attach(host)
        first = program.dispatch(request, host, follow=False)
        self.assertEqual(first['status'], 'research_pending', first)
        original = invocations[0][0]
        pause = (original/'pending.json').read_bytes()
        if remote:
            files = Files(json.loads(owner.read_bytes()))
        else:
            files = Files(json.loads((root/'numerical-0001-grants.json').read_bytes()))
        deadline = time.monotonic()+20
        while files.job('control')['status'] != 'completed':
            if time.monotonic() >= deadline:
                files.job('control', stop=True)
                self.fail('Original command did not complete.')
            time.sleep(.05)
        program.database.rename(program.database.with_suffix('.offline'))
        if remote:
            program.database.write_bytes(b'Unreadable SQLite authority control.')
        cold = research_host.Host(runtime); attach(cold)
        # The original NUM delivery succeeds; the unstarted comparison is refused.
        with self.assertRaises(investment.InvestmentUnavailable):
            cold.episode(root, follow=False)
        self.assertTrue((root/'numerical-report.json').is_file(), {
            'calls': len(invocations), 'log': invocations[-1][0].with_suffix('.log').read_text()[-6000:]})
        self.assertEqual(len(invocations), 2)
        self.assertEqual(invocations[1][1]['resume'], original)
        self.assertEqual((original/'pending.json').read_bytes(), pause)
        self.assertEqual(files.read('executions.txt')['text'], 'once\n')
        self.assertEqual(len(files.job()['jobs']), 1)
        self.assertEqual(files.job('control')['status'], 'completed')
        self.assertFalse(any(p.name.startswith('comparison-') for p in (root/'hosts').iterdir()))
        if remote:
            self.assertNotIn('investment', json.loads(owner.read_bytes()))

    def test_native_worker_receives_withdrawal_and_delivers_original_calculation(self):
        self.native_investment_control(retry=False)

    def test_explicit_retry_reenters_native_worker_then_receives_owner_withdrawal(self):
        self.native_investment_control(retry=True)

    def native_investment_control(self, *, retry):
        from autotqft.realization.research_investment import Program
        from autotqft.realization.research_investment_test import SCOPE
        fixture = proposal_check_program_test.CheckRoleTest()
        fixture.setUp(); self.addCleanup(fixture.doCleanups)
        program = Program.create(fixture.root/'control', owner='consumption owner',
                                 purpose='Native authority transport control.')
        program.configure_receiving()
        request = program.request('proposal-check', fixture.root/'task', purpose=SCOPE['purpose'])['request']
        self.assertEqual(program.dispatch(request, research_host.Host())['status'], 'investment_pending')
        self.assertFalse((program.root/'calls').exists())
        work = program.accept([request], scope=SCOPE, reason='Actual native boundary control.')
        host = research_host.Host()
        unavailable = [retry]
        native, calls = host.launch_native, []
        def launch(role, task, run, **options):
            calls.append(run)
            execute = subprocess.run
            def selected(command, **kwargs):
                command = [*command, '--route', 'autotqft-mock', '--model', 'mock', '--effort', '',
                    '--dsh-patch', str(research_host.REPO/'integrations/dsh/packages/bundle/tests/fixtures/mock-investment.patch.yml')]
                kwargs['env'] = {**kwargs['env'], 'AUTOTQFT_MOCK_PROGRAM_ROOT': str(program.root),
                                 'AUTOTQFT_MOCK_WORK': work,
                                 'AUTOTQFT_MOCK_INVESTMENT_UNAVAILABLE': '1' if unavailable[0] else '0'}
                kwargs['timeout'] = 60
                return execute(command, **kwargs)
            with patch.object(research_host.subprocess, 'run', side_effect=selected):
                return native(role, task, run, **options)
        host.launch = launch
        failed_receipt = None
        if retry:
            host.review_seconds = .001
            failure = program.dispatch(request, host)
            self.assertEqual(failure['status'], 'host_unavailable')
            self.assertEqual(len(calls), 6)
            failed_receipt = failure['owner_receiving_receipt']
            original = program.inspect(request)['original_root']
            row, = program.pending_returns()
            program.receive_return(request, row['token'])
            unavailable[0] = False
        result = program.dispatch(request, host, follow=False, retry_inference=retry)
        self.assertEqual(result['status'], 'delivered',
                         {'result': result, 'log': calls[-1].with_suffix('.log').read_text()[-6000:]})
        ledger = json.loads((calls[-1]/'worker/ledger.json').read_bytes())
        self.assertEqual(len(ledger['proposal_check']['calculations']), 1)
        self.assertTrue(any(e['class'] == 'investment_required' for e in ledger['errors']), ledger['errors'])
        manifest = json.loads((calls[-1]/'autotqft-dsh-run.json').read_bytes())['body']
        self.assertNotIn('bash', manifest['dsh']['registered_tools'])
        tools = json.loads((calls[-1]/'session/tool-ledger.json').read_bytes())['tool_calls']
        denied = [call for call in tools if call['tool'] == 'bash']
        self.assertEqual(len(denied), 1)
        self.assertTrue(denied[0]['is_error'])
        authority_reads = [call for call in tools if call['tool'] == 'autotqft_proposal_check_read']
        self.assertEqual(len(authority_reads), 1)
        self.assertTrue(authority_reads[0]['is_error'])
        self.assertEqual(list(fixture.root.rglob('shell-bypass')), [])
        self.assertEqual(program.inspect(request)['status'], 'ended')
        if retry:
            self.assertNotEqual(result['owner_receiving_receipt'], failed_receipt)
            self.assertEqual(program.inspect(request)['original_root'], original)
        original = (calls[-1]/'worker/ledger.json').read_bytes()
        self.assertEqual(program.dispatch(request, research_host.Host())['status'], 'delivered')
        self.assertEqual((calls[-1]/'worker/ledger.json').read_bytes(), original)
        self.assertEqual(len(calls), 7 if retry else 1)


class NativeAccessWaitTest(unittest.TestCase):
    def test_lost_reply_waits_without_inference_and_resumes_original_context(self):
        self.access_wait_control()

    def test_provider_failures_and_access_waits_share_one_retry_allowance(self):
        self.access_wait_control(provider_failures=True)

    def test_explicit_receiving_of_an_old_long_pause_preserves_context_and_files(self):
        self.access_wait_control(earlier_pause=True)

    def access_wait_control(self, *, provider_failures=False, earlier_pause=False):
        # Shorten wall time only; production fixes this cadence independently
        # of both the model's pause and the scientific fallback interval.
        cadence = patch.object(research_host.research_invocation, 'ACCESS_RETRY_SECONDS', .01)
        cadence.start()
        self.addCleanup(cadence.stop)
        fixture = research_host_test.ResearchHostTest()
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        science = fixture.root/'remote-science'
        science.mkdir()
        owner = fixture.root/'owner.json'
        owner.write_text(json.dumps({'workspace': str(science), 'read_paths': [],
            'runtime_paths': [], 'python': sys.executable, 'pool': str(fixture.root/'unused-pool')}))
        calls, outage, count = (fixture.root/name for name in ('calls.jsonl', 'outage', 'inference.txt'))
        adapter = research_host.REPO/'integrations/dsh/research_files.py'
        transport = fixture.root/'transport.py'
        transport.write_text('''import json,subprocess,sys
from pathlib import Path
owner,adapter,calls,outage = map(Path,sys.argv[1:])
request=sys.stdin.read();value=json.loads(request)
with calls.open('a') as out: out.write(json.dumps(value)+'\\n')
if outage.exists():
    sys.stderr.write('Connection timed out');sys.exit(255)
result=subprocess.run([sys.executable,'-B',str(adapter),str(owner)],input=request,text=True,capture_output=True)
if value['operation']=='write' and value['arguments']['path']=='original.txt':
    assert result.returncode==0,result.stdout
    outage.touch();sys.stderr.write('Lost reply after writing original');sys.exit(255)
sys.stdout.write(result.stdout);sys.stderr.write(result.stderr);sys.exit(result.returncode)
''')
        runtime = {**fixture.runtime, 'python': sys.executable, 'review_interval_seconds': .01,
            'remote': {'workspace': str(science), 'read_paths': [],
                       'command': [sys.executable, '-B', str(transport), str(owner), str(adapter), str(calls), str(outage)]}}
        host = research_host.Host(runtime)
        invocations, fail_inference = [], [False]
        native = host.launch_native
        def launch(program, task, run, **options):
            invocations.append((run, options.get('resume')))
            execute = subprocess.run
            def selected(command, **kwargs):
                command = [*command, '--route', 'autotqft-mock', '--model', 'mock', '--effort', '',
                    '--dsh-patch', str(research_host.REPO/'integrations/dsh/packages/bundle/tests/fixtures/mock-files.patch.yml')]
                kwargs['env'] = {**kwargs['env'], 'AUTOTQFT_MOCK_FILES_CONTEXT': 'access-loss',
                                 'AUTOTQFT_MOCK_FILES_RETURN': 'failure' if fail_inference[0] else '',
                                 'AUTOTQFT_MOCK_FILES_EARLIER_PAUSE': '1' if earlier_pause and len(invocations) == 1 else '',
                                 'AUTOTQFT_MOCK_FILES_INFERENCE_COUNT': str(count)}
                kwargs['timeout'] = 60
                return execute(command, **kwargs)
            with patch.object(research_host.subprocess, 'run', side_effect=selected):
                return native(program, task, run, **options)
        host.launch = launch
        root = host.prepare(fixture.root/'access-episode', fixture.candidate, None, fixture.category)
        step = lambda: host._files_role(root, 'numerical', [], 'Receive the original file.')
        state = root/'continuation.json'
        result = research_host.research_invocation.supervise(step, state, follow=False)
        self.assertEqual(result['status'], 'research_pending',
                         {'result': result, 'log': invocations[-1][0].with_suffix('.log').read_text()[-5000:]})
        earlier = None
        if earlier_pause:
            earlier = invocations[0][0]
            saved_pause = (earlier/'pending.json').read_bytes()
            self.assertGreater(result['review_at']-time.time(), 7100)
            # An operator explicitly receives the diagnosed old access pause
            # through the existing native resume entry. Do not infer its cause
            # from prose, alter its bytes or globally shorten scientific waits.
            run = root/'hosts/numerical-0002'
            code = launch('research-files', root/'numerical-0001-grants.json', run,
                          resume=earlier, prompt='Access is being restored; inspect original work.')
            result = research_host.research_invocation.supervise(
                lambda: research_host.research_invocation.returned(run, code), state, follow=False)
            self.assertEqual((earlier/'pending.json').read_bytes(), saved_pause)
        initial_count = 2 if earlier_pause else 1
        self.assertEqual(count.read_text().splitlines(), ['inference']*initial_count)
        original = invocations[-1][0]
        self.assertTrue((original/'native-session.json').is_file())
        self.assertTrue((original/'access-failure.json').is_file())
        self.assertFalse((original/'pending.json').exists())
        self.assertEqual(result['wait_for'], 'remote_access')
        raw = (science/'original.txt').read_bytes()
        # Reconstruct the caller while access is still absent. Its ordinary
        # timer revisits only the read-only probe, never another model turn.
        host = research_host.Host(runtime, launch=launch)
        step = lambda: host._files_role(root, 'numerical', [], 'Receive the original file.')
        for _ in range(3):
            result = research_host.research_invocation.supervise(step, state, follow=False)
            self.assertEqual(result['status'], 'research_pending')
        self.assertEqual(count.read_text().splitlines(), ['inference']*initial_count)
        self.assertEqual(len(invocations), initial_count)
        outage.unlink()
        if provider_failures:
            fail_inference[0] = True
            for failure in (1, 2):
                host = research_host.Host(runtime, launch=launch)
                time.sleep(max(0, result['review_at']-time.time()))
                result = research_host.research_invocation.supervise(
                    step, state, follow=False, max_inference_retries=1)
                self.assertEqual(result['inference_retry']['failures'], failure)
                self.assertEqual(len(invocations), 1+failure)
                if failure == 2:
                    self.assertEqual(result['status'], 'host_unavailable')
                    self.assertEqual(research_host.research_invocation.supervise(
                        step, state, follow=False), result)
                    break
                retry = result['inference_retry']
                streams = count.read_bytes()
                outage.touch()
                for _ in range(3):
                    host = research_host.Host(runtime, launch=launch)
                    time.sleep(max(0, result['review_at']-time.time()))
                    result = research_host.research_invocation.supervise(step, state, follow=False)
                    self.assertFalse(result['inference_attempted'])
                    self.assertEqual(result['inference_retry'], retry)
                    self.assertEqual(count.read_bytes(), streams)
                outage.unlink()
            fail_inference[0] = False
        last_context = invocations[-1][0]
        streams_before_resume = len(count.read_text().splitlines())
        result = research_host.research_invocation.supervise(
            step, state, follow=False, retry_inference=provider_failures)
        self.assertEqual(result['status'], 'delivered', result)
        self.assertNotIn('inference_retry', result)
        self.assertEqual(len(invocations), 4 if provider_failures else initial_count+1)
        self.assertEqual(invocations[-1][1], last_context)
        before = json.loads((original/'native-session.json').read_bytes())
        after = json.loads((invocations[-1][0]/'native-session.json').read_bytes())
        self.assertEqual(before['session_id'], after['session_id'])
        if earlier is not None:
            self.assertEqual((earlier/'pending.json').read_bytes(), saved_pause)
            self.assertEqual(before['session_id'], json.loads((earlier/'native-session.json').read_bytes())['session_id'])
        requests = [json.loads(line) for line in calls.read_text().splitlines()]
        self.assertEqual(sum(r['operation']=='write' and r['arguments']['path']=='original.txt' for r in requests), 1)
        self.assertEqual((science/'original.txt').read_bytes(), raw)
        self.assertEqual(count.read_text().splitlines(), ['inference']*(streams_before_resume+3))
        self.assertFalse((fixture.root/'unused-pool').exists())


class NativeCheckRecoveryTest(unittest.TestCase):
    def check_recovery(self, startup_failures=0, restored_startup=False):
        fixture = proposal_check_program_test.CheckRoleTest()
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        host = research_host.Host({'python': sys.executable, 'runtime_paths': [],
            'read_paths': [], 'review_interval_seconds': .01})
        native, calls, contexts, originals = host.launch_native, [], [], {}
        def launch(program, task, run, **options):
            calls.append(run)
            contexts.append(options.get('resume'))
            if 1 < len(calls) <= 1 + startup_failures:
                if restored_startup:
                    from autotqft.dshworker import Worker
                    from autotqft.worker_transport import serve
                    # Exercise the real restore/checkpoint/owner lifetime, then
                    # fail before native session restoration (no new RPC).
                    import multiprocessing
                    def start():
                        with patch.dict(os.environ, {'AUTOTQFT_WORKER_CLIENT_PID': str(os.getppid())}):
                            with patch('autotqft.worker_transport._observe_process', return_value=(None, {'state': 'absent'})):
                                serve(lambda: Worker(run, program, check_task=task,
                                      check_context=options['resume']), run)
                    process = multiprocessing.get_context('fork').Process(target=start)
                    process.start()
                    process.join(10)
                    self.assertEqual(process.exitcode, 0)
                    (run/'launch.json').write_text(json.dumps({
                        'program': program, 'resume_run': str(options['resume'])}))
                    self.assertEqual((run/'worker/ledger.json').read_bytes(), originals['worker/ledger.json'])
                else:
                    run.mkdir(parents=True)
                (run/'startup.log').write_text('Controlled failure before native session startup.')
                return 17
            execute = subprocess.run
            def selected(command, **kwargs):
                command = [*command, '--route', 'autotqft-mock', '--model', 'mock', '--effort', '',
                    '--dsh-patch', str(research_host.REPO/'integrations/dsh/packages/bundle/tests/fixtures/mock-check-resume.patch.yml')]
                kwargs['env'] = {**kwargs['env'], 'AUTOTQFT_MOCK_RESUME': '1' if options.get('resume') else '0',
                    'AUTOTQFT_MOCK_FAILURE': 'websocket', 'AUTOTQFT_MOCK_DROP_ACK': '0', 'AUTOTQFT_MOCK_FINAL_REPORT': '0'}
                kwargs['timeout'] = 90
                return execute(command, **kwargs)
            with patch.object(research_host.subprocess, 'run', side_effect=selected):
                code = native(program, task, run, **options)
            self.assertTrue((run/'autotqft-dsh-run.json').is_file(), run.with_suffix('.log').read_text()[-5000:])
            if len(calls) == 1:
                for name in ('worker/ledger.json', 'session/session.jsonl', 'autotqft-dsh-run.json'):
                    originals[name] = (run/name).read_bytes()
                body = json.loads(originals['autotqft-dsh-run.json'])['body']
                self.assertEqual(body['terminal']['state'], 'failed')
                self.assertEqual(body['session']['inference_failure']['cause']['close_code'], 1012)
                self.assertFalse((run/'session/contract-violations.json').exists())
            else:
                self.assertEqual(options['resume'], calls[-2] if restored_startup else calls[0])
            return code
        host.launch = launch
        def receive():
            # Reentry must work for a different caller object as well.
            nonlocal native
            current = research_host.Host(host.runtime, launch=launch)
            native = current.launch_native
            return current.receive('proposal-check', fixture.root/'task', fixture.root/'receiving',
                lambda run: research_loop._check_delivery(run, fixture.root/'task'))
        for failed in range(startup_failures):
            product, result = receive()
            self.assertIsNone(product)
            self.assertEqual(result['status'], 'stage_incomplete', result)
            self.assertEqual(len(calls), failed + 2, result)
        product, result = receive()
        self.assertEqual(result['status'], 'delivered', result)
        self.assertEqual(len(calls), startup_failures + 2)
        if restored_startup:
            self.assertEqual(contexts, [None, calls[0], calls[1], calls[2]])
        else:
            self.assertEqual(contexts, [None] + [calls[0]] * (startup_failures + 1))
        self.assertEqual(result['host'], str(calls[-1]))
        if restored_startup:
            launch_record = json.loads((calls[-1]/'launch.json').read_bytes())
            self.assertEqual(launch_record['resume_requested_run'], str(calls[-2]))
            self.assertEqual(Path(launch_record['resume_run']).resolve(), calls[0].resolve())
        self.assertEqual(product['report']['qualification'], 'required_separately')
        original = json.loads(originals['worker/ledger.json'])['proposal_check']
        current = json.loads((calls[-1]/'worker/ledger.json').read_bytes())['proposal_check']
        self.assertEqual(current['calculations'], original['calculations'])
        self.assertEqual(len(current['calculations']), 1)
        self.assertEqual(current['drafts']['notes.md'], 'Original unfinished reasoning.')
        before = json.loads(originals['autotqft-dsh-run.json'])['body']['session']
        after = json.loads((calls[-1]/'autotqft-dsh-run.json').read_bytes())['body']['session']
        self.assertEqual(before['session_id'], after['session_id'])
        self.assertTrue((calls[-1]/'session/session.jsonl').read_bytes().startswith(originals['session/session.jsonl']))
        self.assertFalse((calls[-1]/'checks/calculations/0002').exists())
        for name, raw in originals.items():
            self.assertEqual((calls[0]/name).read_bytes(), raw)

    def test_worker_error_recovers_through_the_host_and_delivers_original_check(self):
        self.check_recovery()

    def test_worker_context_survives_repeated_startup_failures_and_caller_reentry(self):
        self.check_recovery(startup_failures=2)

    def test_restored_worker_without_native_startup_keeps_original_session(self):
        self.check_recovery(startup_failures=2, restored_startup=True)


class NativeContinuationTest(unittest.TestCase):
    def control(self, mode):
        if not os.environ.get('AUTOTQFT_DSH_BIN'):
            self.fail('Use the qualified pinned DSH runtime for this native test.')
        fixture = research_host_test.ResearchHostTest()
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        pool = local.configure(fixture.root/'pool', memory_bytes=256*1024**2, threads=1)
        fixture.runtime = {'read_paths': [], 'python': sys.executable, 'pool': str(pool),
            'runtime_paths': [sys.prefix, sys.base_prefix], 'review_interval_seconds': .05,
            'environment': {'PATH': '/usr/bin:/bin', 'PYTHONPATH': ''}}
        fixture.host = research_host.Host(fixture.runtime)
        if mode == 'completion-review':
            cadence = patch.object(research_host.research_invocation, 'JOB_OBSERVATION_SECONDS', .05)
            cadence.start(); self.addCleanup(cadence.stop)
        native = fixture.host.launch_native
        numerical_calls = []
        contexts = []
        quiet_outputs = []
        terminal_returns = []
        retry_deadlines = []
        def launch(program, task, run, **options):
            nonlocal job
            if not run.name.startswith('numerical-'):
                return fixture.launch(program, task, run, **options)
            numerical_calls.append(run.name)
            contexts.append(options.get('resume'))
            checkpoint = run.parent.parent/'continuation.json'
            if checkpoint.exists():
                previous = json.loads(checkpoint.read_bytes())
                if previous.get('inference_retry'):
                    retry_deadlines.append(previous)
                if mode == 'quiet-review':
                    self.assertGreaterEqual(time.time(), previous['review_at'])
                elif mode == 'completion-review':
                    self.assertLess(time.time(), previous['review_at'])
                    self.assertIn('finished before the saved review time', options['prompt'])
            if mode == 'quiet-review':
                grants = json.loads(task.read_bytes())
                question_path = root/'input/question.json'
                self.assertIn(str(question_path), grants['read_paths'])
                self.assertEqual(question_path.read_bytes(), question_bytes)
                self.assertNotIn('TARGET_CONTEXT', options['prompt'])
                self.assertFalse((root/'numerical-report.json').exists())
                self.assertFalse((root/'feedback-input').exists())
                if len(numerical_calls) in (2, 3):
                    # The command cannot finish until the third visit writes
                    # continue.txt. Unchanged output must not suppress review.
                    observed = local.inspect(job)
                    self.assertEqual(observed['status'], 'running', observed)
                    self.assertTrue((job/'output.log').exists(), list(job.iterdir()))
                    quiet_outputs.append((job/'output.log').read_bytes())
            # Keep the actual Host launch/lock plumbing; only append a mock
            # provider to its normal native command.
            execute = subprocess.run
            def selected(command, **kwargs):
                command = [*command, '--route', 'autotqft-mock', '--model', 'mock', '--effort', '',
                    '--dsh-patch', str(research_host.REPO/'integrations/dsh/packages/bundle/tests/fixtures/mock-continuation.patch.yml')]
                kwargs['env'] = {**kwargs['env'], 'AUTOTQFT_MOCK_RETURN': mode,
                                 'AUTOTQFT_MOCK_ATTEMPT': str(len(numerical_calls)),
                                 'AUTOTQFT_MOCK_QUESTION': str(root/'input/question.json')}
                kwargs['timeout'] = 75
                return execute(command, **kwargs)
            with patch.object(research_host.subprocess, 'run', side_effect=selected):
                code = native(program, task, run, **options)
            terminal = run/'turn.json'
            terminal_returns.append({'code': code,
                'turn': json.loads(terminal.read_bytes()) if terminal.exists() else None})
            if job is None:
                originals = list((pool/'jobs').glob('*/request.json'))
                self.assertEqual(len(originals), 1)
                job = originals[0].parent
                self.assertEqual(Path(json.loads(originals[0].read_bytes())['cwd']), root/'numerical')
            if mode == 'quiet-review' and len(numerical_calls) == 1:
                deadline = time.monotonic() + 5
                while not (root/'numerical/executions.txt').exists() and time.monotonic() < deadline:
                    time.sleep(.02)
                self.assertTrue((root/'numerical/executions.txt').exists())
            return code
        fixture.host.launch = launch
        root = fixture.prepare()
        question_bytes = (root/'input/question.json').read_bytes()
        job = None
        def stop():
            for request in (pool/'jobs').glob('*/request.json'):
                original = request.parent
                if local.inspect(original)['status'] not in local.TERMINAL:
                    local.stop(original, force=True)
                    for _ in range(100):
                        if local.inspect(original)['status'] in local.TERMINAL:
                            break
                        time.sleep(.02)
        self.addCleanup(stop)
        result = fixture.host.episode(root)
        if mode in ('unavailable', 'interrupted'):
            self.assertEqual(result['status'],
                'host_unavailable' if mode == 'unavailable' else 'host_interrupted',
                {'result': result, 'returns': terminal_returns})
            self.assertEqual(len(numerical_calls), 1)
            self.assertFalse((root/'feedback-input').exists())
            # Explicit repaired-host re-entry preserves and observes the job.
            result = fixture.host.episode(root)
        self.assertEqual(result['status'], 'feedback_ready', result)
        self.assertGreater(len(numerical_calls), 1)
        if mode == 'websocket':
            self.assertEqual(terminal_returns[0]['turn']['code'], 'PI_AI_ERROR')
            self.assertEqual(terminal_returns[0]['turn']['cause'], {
                'kind': 'incomplete_response', 'transport': 'websocket', 'close_code': 1000})
            self.assertTrue(terminal_returns[0]['turn']['retryable'])
        self.assertEqual((root/'numerical/executions.txt').read_text().splitlines(), ['once'])
        self.assertEqual((root/'numerical/observation.txt').read_text(), 'original command completed')
        self.assertEqual(local.inspect(job)['status'], 'completed')
        self.assertEqual(len(list((pool/'jobs').iterdir())), 1)
        self.assertEqual(fixture.calls, ['comparison', 'lattice'])
        self.assertFalse(any(p.name == 'worker' for p in (root/'hosts').glob('numerical-*/*')))
        if mode == 'quiet-review':
            self.assertGreaterEqual(len(numerical_calls), 3)
            self.assertEqual(quiet_outputs, [b'', b''])
            self.assertEqual(contexts, [None] + [root/'hosts'/name for name in numerical_calls[:-1]])
            identities = [json.loads((root/'hosts'/name/'native-session.json').read_bytes())['session_id']
                          for name in numerical_calls]
            self.assertEqual(len(set(identities)), 1)
            self.assertEqual((root/'input/question.json').read_bytes(), question_bytes)
        if mode == 'completion-review':
            self.assertEqual(len(numerical_calls), 2)
            self.assertEqual(contexts, [None, root/'hosts'/numerical_calls[0]])
            identities = [json.loads((root/'hosts'/name/'native-session.json').read_bytes())['session_id']
                          for name in numerical_calls]
            self.assertEqual(len(set(identities)), 1)
            self.assertEqual((root/'input/question.json').read_bytes(), question_bytes)
        if mode == 'repeated-failure':
            self.assertEqual([r['inference_retry']['failures'] for r in retry_deadlines], [1, 2, 3])
            self.assertEqual([r['inference_retry']['backoff_seconds'] for r in retry_deadlines],
                             [.05, .1, .2])

    def test_explicit_pause_reenters_and_delivers_without_resubmitting(self):
        self.control('pause')

    def test_selected_completion_reenters_before_deadline_in_the_same_native_role(self):
        self.control('completion-review')

    def test_quiet_original_is_reviewed_before_completion_with_unchanged_question(self):
        self.control('quiet-review')

    def test_normal_return_without_delivery_reenters(self):
        self.control('return')

    def test_native_transport_failure_reenters(self):
        self.control('failure')

    def test_repeated_native_failures_wait_then_receive_the_original_command(self):
        self.control('repeated-failure')

    def test_native_unfinished_websocket_response_reenters(self):
        self.control('websocket')

    def test_native_account_failure_preserves_jobs_for_explicit_reentry(self):
        self.control('unavailable')

    def test_native_interruption_requires_explicit_reentry_and_keeps_the_command(self):
        self.control('interrupted')

    def test_native_committed_feedback_survives_late_exit_and_respects_interruption(self):
        if not os.environ.get('AUTOTQFT_DSH_BIN'):
            self.fail('Use the qualified pinned DSH runtime for this native test.')
        for code in (17, 130):
            with self.subTest(outer_returncode=code):
                fixture = proposal_check_feedback_test.ProposalCheckFeedbackTest()
                fixture.setUp()
                self.addCleanup(fixture.doCleanups)
                calls, native_runs = [], []
                ordinary = fixture.routing_launcher(calls)
                def launch(program, task, run):
                    if program != 'lattice-proposal' or native_runs:
                        return ordinary(program, task, run)
                    command = ['node', str(research_host.REPO/'integrations/dsh/packages/bundle/lib/launch.js'),
                        '--program', program, '--lattice-task', str(task), '--run-root', str(run),
                        '--route', 'autotqft-mock', '--model', 'mock', '--effort', '',
                        '--dsh-patch', str(research_host.REPO/'integrations/dsh/packages/bundle/tests/fixtures/mock-proposal-check.patch.yml'),
                        '--keep-home', '--no-tmux-check', 'Read the original check feedback and deliver your research decision.']
                    with (fixture.root/'native-feedback.log').open('a') as log:
                        result = subprocess.run(command, stdout=log, stderr=subprocess.STDOUT, timeout=100)
                    self.assertEqual(result.returncode, 0)
                    self.assertIsNotNone(study_handoff.read_lattice_decision(run, task=task))
                    native_runs.append(run)
                    return code
                result = research_loop.run_lattice_research(fixture.root/'native-routing',
                    candidate={'proposal_run': fixture.root/'proposal', 'revision': 'r0001', 'checks': []},
                    category_root=fixture.root/'category', max_check_rounds=2, launch=launch)
                self.assertEqual(result['status'], 'candidate_ready' if code == 17 else 'host_interrupted', result)
                self.assertEqual(len(native_runs), 1)
                before = study_handoff.read_lattice_decision(native_runs[0])
                received = research_loop.run_lattice_research(fixture.root/'explicit-reentry',
                    research_run=native_runs[0], candidate=result['candidate'],
                    category_root=fixture.root/'category', max_check_rounds=2,
                    launch=fixture.routing_launcher([]))
                self.assertEqual(received['status'], 'candidate_ready', received)
                self.assertEqual(before, study_handoff.read_lattice_decision(native_runs[0]))


if __name__ == '__main__':
    unittest.main()
