"""Actual host grants, detached commands and ordinary scientific file reuse."""

import hashlib
import json
import os
from pathlib import Path
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from concurrent.futures import ThreadPoolExecutor
from contextlib import chdir, contextmanager, nullcontext
from unittest.mock import Mock, patch

import psutil

from research_files import Files, read_config
from autotqft.execution import files as file_grants
from autotqft.execution.files import _confinement_command, _wait_confinement
from autotqft.execution import local


def check_optional_telemetry_replies(case, job, job_id):
    """Use the actual file-owner CLI and the host's strict JSON parser."""
    checkout = Path(__file__).resolve().parents[2]
    config = case.root/'hosted-observation.json'
    config.write_text(json.dumps(case.config))
    original = {p.name: p.read_bytes() for p in job.iterdir() if p.is_file()}
    for literal in ('2.5', 'NaN', 'Infinity', '-Infinity', '1e309', str(10**400)):
        for nested in (False, True):
            with case.subTest(counter=literal, nested=nested):
                telemetry = ('{"job_id":'+json.dumps(job_id)
                    +',"sampled_cpu_seconds":'+('2.5' if nested else literal)
                    +',"sampled_peak_rss_bytes":1234'
                    +(',"extra":[{"counter":'+literal+'}]' if nested else '')+'}')
                (job/'process-usage.json').write_text(telemetry)
                for operation, arguments in (('job', {'name': job.name}), ('usage', {})):
                    reply = subprocess.run([sys.executable, '-B',
                        str(checkout/'integrations/dsh/research_files.py'), str(config)],
                        input=json.dumps({'operation': operation, 'arguments': arguments}),
                        env=dict(os.environ, PYTHONPATH=str(checkout/'prototype')),
                        capture_output=True, text=True, check=True, timeout=15)
                    parsed = subprocess.check_output(['node', '-e',
                        "process.stdout.write(JSON.stringify(JSON.parse(require('fs').readFileSync(0,'utf8'))))"],
                        input=reply.stdout, text=True, timeout=15)
                    result = json.loads(parsed)['result']
                    cost = result['cost'] if operation == 'job' else result['jobs'][0]
                    case.assertEqual(result['status'], 'completed' if operation == 'job' else 'complete')
                    case.assertEqual(cost['cpu_slot_seconds'], 8)
                    if literal == '2.5':
                        case.assertEqual(cost['sampled_cpu_seconds'], 2.5)
                        case.assertIsNotNone(cost['process_observation'])
                    else:
                        case.assertIsNone(cost['sampled_cpu_seconds'])
                        case.assertIsNone(cost['process_observation'])
                        if operation == 'job':
                            case.assertNotIn('process_usage', result)
                            case.assertIn('process_usage_error', result)
                case.assertEqual((job/'process-usage.json').read_text(), telemetry)
    case.assertEqual({name: (job/name).read_bytes() for name in original}, original)


def linux_arguments_fixture(root):
    """Exercise the real launcher/child environment; do not emulate namespaces."""
    launcher = Path(root) / "bwrap arguments 'quoted'"
    launcher.write_text('#!' + sys.executable + '\n' + '''import json, os, sys
from pathlib import Path
if sys.argv[1:] == ['--help']:
    print('--ro-bind-fd FD DEST --bind-fd FD DEST')
    raise SystemExit(0)
arguments = iter(sys.argv[1:])
environment = dict(os.environ)
for option in arguments:
    if option == '--clearenv':
        environment.clear()
    elif option == '--setenv':
        key, value = next(arguments), next(arguments)
        environment[key] = value
    elif option in ('--ro-bind', '--bind', '--symlink', '--ro-bind-fd', '--bind-fd'):
        next(arguments); next(arguments)
    elif option == '--chdir':
        os.chdir(next(arguments))
    elif option in ('--cap-drop', '--proc', '--dev', '--dir'):
        next(arguments)
    elif option in ('--unshare-all', '--new-session', '--die-with-parent'):
        pass
    elif option == '--':
        command = list(arguments)
        break
    else:
        raise AssertionError(option)
with Path('launch.json').open('x') as output:
    json.dump({'arguments': sys.argv[1:], 'environment': environment}, output)
os.execve(command[0], command, environment)
''')
    launcher.chmod(0o700)
    return launcher


@contextmanager
def linux_arguments_platform():
    # On other platforms these controls exercise argv/env forwarding only.
    # The real Linux tests below separately qualify subreaping and namespaces.
    def prepare(command, workspace, *, working_directory=None, input_grants=(), input_paths=(), input_mounts=None):
        if working_directory is not None:
            file_grants._prepare_working_directory(working_directory)
        return command
    joiner = (nullcontext() if sys.platform == 'linux' else
              patch('autotqft.execution.files._confinement_command', side_effect=prepare))
    with joiner, patch('research_files.sys.platform', 'linux'):
        yield


class ConfinementLifetimeTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        self.workspace = self.root/'science'; self.workspace.mkdir()

    def test_bootstrap_is_operator_owned_and_isolated(self):
        command = ['/bin/sh', '-c', 'exit 17']
        wrapped = _confinement_command(command, self.workspace)
        self.assertEqual(wrapped[0], str(Path(sys.executable).resolve()))
        self.assertEqual(wrapped[1], '-I')
        self.assertEqual(wrapped[3:], ['--wait-confinement', *command])
        alias = self.workspace/'operator-alias'
        alias.symlink_to(wrapped[2])
        with patch('autotqft.execution.files.__file__', str(alias)):
            with self.assertRaisesRegex(ValueError, 'mutable alias'):
                _confinement_command(command, self.workspace)
        with patch('research_files.sys.executable', str(alias)):
            with self.assertRaisesRegex(ValueError, 'mutable alias'):
                _confinement_command(command, self.workspace)

    def test_isolated_cleanup_bootstrap_imports_without_project_pythonpath(self):
        # The Linux cleanup owner runs this file with -I, outside scientific
        # and project imports. Optional admission policy must not break startup.
        adapter = Path(file_grants.__file__)
        result = subprocess.run([sys.executable, '-I', '-c',
            'import runpy,sys;runpy.run_path(sys.argv[1],run_name="cleanup_bootstrap")', str(adapter)],
            capture_output=True, text=True, timeout=10)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_unavailable_subreaping_does_not_launch(self):
        library = Mock(); library.prctl.return_value = -1
        with patch('research_files.sys.platform', 'linux'), \
                patch('ctypes.CDLL', return_value=library), \
                patch('ctypes.get_errno', return_value=22), \
                patch('research_files.subprocess.Popen') as launch:
            with self.assertRaisesRegex(OSError, 'Cannot own confinement cleanup'):
                _wait_confinement(['/bin/sh', '-c', 'exit 0'])
            launch.assert_not_called()

    @unittest.skipUnless(sys.platform == 'linux', 'Actual subreaping requires Linux.')
    def test_native_status_and_signal_are_preserved(self):
        import signal
        for code, expected in [('print("native")', 0), ('raise SystemExit(17)', 17),
                               ('raise SystemExit(137)', 137),
                               ('import os,signal;os.kill(os.getpid(),signal.SIGKILL)', -signal.SIGKILL),
                               ('import os,signal;os.kill(os.getpid(),signal.SIGTERM)', -signal.SIGTERM)]:
            with self.subTest(expected=expected):
                result = subprocess.run(_confinement_command([sys.executable, '-c', code], self.workspace),
                                        capture_output=True, text=True, timeout=15)
                self.assertEqual(result.returncode, expected, result)
                self.assertEqual(result.stdout, 'native\n' if expected == 0 else '')
                self.assertEqual(result.stderr, '')

    @unittest.skipUnless(sys.platform == 'linux', 'Actual subreaping requires Linux.')
    def test_foreground_waits_for_its_adopted_cleanup(self):
        child = ('import os,time;from pathlib import Path;'
                 'Path("child-ready").write_text(str(os.getpid()));'
                 '\nwhile not Path("release-child").exists():time.sleep(.01)\n')
        code = ('import subprocess,sys;from pathlib import Path;'
                'p=subprocess.Popen([sys.executable,"-c",'+repr(child)+'],start_new_session=True);'
                'Path("parent-pid").write_text(str(__import__("os").getpid()));'
                'raise SystemExit(17)')
        process = subprocess.Popen(_confinement_command([sys.executable, '-c', code], self.workspace),
                                   cwd=self.workspace, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        try:
            deadline = time.monotonic()+15
            while not (self.workspace/'child-ready').exists():
                self.assertLess(time.monotonic(), deadline)
                time.sleep(.01)
            parent = int((self.workspace/'parent-pid').read_text())
            while psutil.pid_exists(parent):
                self.assertLess(time.monotonic(), deadline)
                time.sleep(.01)
            self.assertIsNone(process.poll(), 'The foreground must join its remaining child.')
            (self.workspace/'release-child').touch()
            output = process.communicate(timeout=15)
            self.assertEqual(process.returncode, 17, output)
            self.assertFalse(psutil.pid_exists(int((self.workspace/'child-ready').read_text())))
        finally:
            (self.workspace/'release-child').touch()
            process.communicate(timeout=15)

    def namespace_files(self):
        if sys.platform != 'linux':
            self.skipTest('Actual Files/PID-namespace composition requires Linux.')
        launcher = shutil.which(os.environ.get('AUTOTQFT_TEST_BWRAP', 'bwrap'))
        if launcher is None:
            self.skipTest('No selected bubblewrap runtime for native namespace qualification.')
        pool = local.configure(self.root/'pool', memory_bytes=128*1024**2, threads=1, bubblewrap=launcher)
        self.files = Files({'workspace': str(self.workspace), 'read_paths': [],
            'python': sys.executable, 'pool': str(pool), 'bubblewrap': launcher,
            'runtime_paths': [sys.prefix, sys.base_prefix],
            'environment': {'PATH': '/usr/bin:/bin', 'PYTHONPATH': ''}})

    def until(self, name, predicate):
        deadline = time.monotonic()+20
        while time.monotonic() < deadline:
            observed = self.files.job(name)
            if predicate(observed):
                return observed
            time.sleep(.02)
        self.fail('Confinement did not reach the expected state: '+repr(observed))

    def test_namespace_confinement_completion_and_failure(self):
        self.namespace_files()
        for index, (code, expected) in enumerate([
            ('print("confined")', 0), ('print("confined")', 0), ('print("confined")', 0),
            ('raise SystemExit(17)', 17), ('raise SystemExit(137)', 137),
            ('import os,signal;os.kill(os.getpid(),signal.SIGKILL)', 137)]):
            with self.subTest(expected=expected):
                name = 'native-'+str(index)
                self.files.write(name+'.py', code+'\n')
                submitted = self.files.run(name, name+'.py', 128*1024**2, 1)
                job = Path(submitted['job'])
                self.addCleanup(lambda job=job: local.stop(job, force=True))
                observed = self.until(name, lambda x: not x['driver_alive'] and not x['resources_held'])
                self.assertEqual(observed['status'], 'completed' if expected == 0 else 'failed', observed)
                self.assertEqual(observed['returncode'], expected)
                self.assertFalse(json.loads((job/'command-exit.json').read_text())['children_outlived_foreground'])

    def test_namespace_confinement_stop_and_driver_loss(self):
        import signal
        self.namespace_files()
        for lose_driver in (False, True):
            with self.subTest(driver_loss=lose_driver):
                name = 'stop-'+str(lose_driver)
                self.files.write(name+'.py', 'import time\nfrom pathlib import Path\n'
                    'Path('+repr(name+'-ready')+').touch()\ntime.sleep(60)\n')
                submitted = self.files.run(name, name+'.py', 128*1024**2, 1)
                job = Path(submitted['job'])
                self.addCleanup(lambda job=job: local.stop(job, force=True))
                observed = self.until(name, lambda x: (self.workspace/(name+'-ready')).exists())
                processes = psutil.Process(observed['owner']['pid']).children(recursive=True)
                if lose_driver:
                    os.kill(observed['driver']['pid'], signal.SIGKILL)
                    interrupted = self.until(name, lambda x: not x['driver_alive'])
                    self.assertEqual(interrupted['status'], 'interrupted')
                    # C's outer namespace is tied to its driver's lifetime.
                    # Wait for actual release; never call a replacement success.
                else:
                    self.files.job(name, stop=True)
                ended = self.until(name, lambda x: not x['driver_alive'] and not x['resources_held'])
                self.assertEqual(ended['status'], 'interrupted' if lose_driver else 'stopped', ended)
                for process in processes:
                    self.assertTrue(not process.is_running() or process.status() == psutil.STATUS_ZOMBIE)


class FileResearchTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        self.workspace = self.root/'science'
        self.workspace.mkdir()
        self.input = self.root/'model.json'
        self.input.write_text('{"physical": true}\n')
        self.target = self.root/'target.json'
        self.target.write_text('UNEXPOSED_TARGET')
        self.pool = local.configure(self.root/'execution', memory_bytes=512*1024**2, threads=2)
        self.config = {'workspace': str(self.workspace), 'read_paths': [str(self.input)],
            'python': sys.executable, 'pool': str(self.pool), 'runtime_paths': [sys.prefix, sys.base_prefix],
            'environment': {'PATH': '/usr/bin:/bin', 'PYTHONPATH': ''}}
        self.files = Files(self.config)

    def wait(self, name):
        deadline = time.monotonic()+20
        while time.monotonic() < deadline:
            facts = self.files.job(name)
            if facts['status'] in local.TERMINAL:
                self.assertEqual(facts['status'], 'completed', facts)
                return facts
            time.sleep(0.05)
        self.files.job(name, stop=True)
        self.fail('Command did not finish.')

    def test_optional_telemetry_preserves_strict_hosted_job_and_usage(self):
        job = self.pool/'jobs'/'original'; job.mkdir()
        (job/'request.json').write_text(json.dumps(dict(cwd=str(self.workspace),
            command=[sys.executable, 'work.py'], env={}, memory_bytes=1024, threads=2)))
        (job/'state.json').write_text(json.dumps(dict(status='completed',
            usage={'elapsed_seconds': 4, 'user_cpu_seconds': 1, 'system_cpu_seconds': 0})))
        check_optional_telemetry_replies(self, job, None)

    def test_local_working_data_and_followup_keep_shared_receipts_and_original_jobs(self):
        data = self.root/'node-data'
        self.config.update(working_root=str(data), bubblewrap=str(linux_arguments_fixture(self.root)))
        self.files = Files(self.config)
        self.files.write('produce.py', '''import json, os
from pathlib import Path
assert Path.cwd() == Path(os.environ['AUTOTQFT_WORKDIR'])
assert Path(os.environ['TMPDIR']).parent == Path.cwd()
Path('state.bin').write_bytes(b'needed state')
Path(os.environ['AUTOTQFT_WORKSPACE'], 'summary.json').write_text(json.dumps({'state': str(Path.cwd()/'state.bin')}))
''')
        with linux_arguments_platform():
            first = self.files.run('produce', 'produce.py', 64*1024**2, 1, read_paths=[])
            complete = self.wait(first['name'])
            self.assertEqual(complete['working_directory'], str(self.files.working_data/first['name']))
            request = (self.pool/'jobs'/first['name']/'request.json').read_bytes()
            cold = Files(self.config).run('produce', 'produce.py', 64*1024**2, 1, read_paths=[])
            self.assertEqual(cold['name'], first['name'])
            self.assertEqual((self.pool/'jobs'/first['name']/'request.json').read_bytes(), request)
            state = json.loads((self.workspace/'summary.json').read_text())['state']
            self.files.write('measure.py', 'import os\nfrom pathlib import Path\n'
                'value=Path('+repr(state)+').read_bytes()\n'
                'Path(os.environ["AUTOTQFT_WORKSPACE"], "report.txt").write_text(value.decode())\n')
            second = self.files.run('measure', 'measure.py', 64*1024**2, 1, read_paths=[state])
            measured = self.wait(second['name'])
        self.assertNotEqual(measured['working_directory'], complete['working_directory'])
        self.assertFalse((self.workspace/'state.bin').exists())
        self.assertEqual(self.files.read('report.txt')['text'], 'needed state')
        self.assertEqual(self.files.finish('report.txt')['file'], str(self.workspace/'report.txt'))
        launch = json.loads((self.files.working_data/second['name']/'launch.json').read_text())['arguments']
        self.assertIn(state, launch)
        self.assertNotIn(str(data), launch)
        self.assertEqual(len(list((self.pool/'jobs').iterdir())), 2)

    def test_adding_working_root_does_not_move_an_original(self):
        launcher = linux_arguments_fixture(self.root)
        self.config['bubblewrap'] = str(launcher)
        self.files = Files(self.config)
        self.files.write('work.py', 'from pathlib import Path\nPath("result").write_text("original")\n')
        with linux_arguments_platform():
            original = self.files.run('legacy', 'work.py', 64*1024**2, 1)
            self.wait(original['name'])
            data = self.root/'new-data'
            newer = Files(self.config | {'working_root': str(data)})
            recovered = newer.run('legacy', 'work.py', 64*1024**2, 1)
        self.assertEqual(recovered['name'], original['name'])
        self.assertNotIn('working_directory', recovered)
        self.assertFalse(data.exists())
        self.assertEqual((self.workspace/'result').read_text(), 'original')

    def test_original_receiving_survives_changed_and_removed_storage_without_widening_new_work(self):
        self.config.update(working_root=str(self.root/'old-data'),
                           bubblewrap=str(linux_arguments_fixture(self.root)))
        self.files = Files(self.config)
        self.files.write('work.py', 'from pathlib import Path\nPath("state.txt").write_text("original")\n')
        self.files.write('different.py', 'raise AssertionError("Changed request must not run")\n')
        with linux_arguments_platform():
            original = self.files.run('original', 'work.py', 64*1024**2, 1, read_paths=[])
            self.wait(original['name'])
            request = self.pool/'jobs'/original['name']/'request.json'
            before = request.read_bytes()
            for updated in (self.config | {'working_root': str(self.root/'new-data')},
                            {k: v for k, v in self.config.items() if k != 'working_root'}):
                owner = Files(updated)
                for original_only in (False, True):
                    received = owner.run('original', 'work.py', 64*1024**2, 1,
                                         read_paths=[], original_only=original_only)
                    self.assertEqual(received['status'], 'completed')
                    self.assertEqual(received['working_directory'], original['working_directory'])
                with self.assertRaisesRegex(ValueError, 'different command'):
                    owner.run('original', 'different.py', 64*1024**2, 1,
                              read_paths=[], original_only=True)
                with self.assertRaises(PermissionError):
                    owner.run('new', 'work.py', 64*1024**2, 1,
                              read_paths=[str(Path(original['working_directory'])/'state.txt')])
                self.assertEqual(owner.run('absent', 'work.py', 64*1024**2, 1,
                                          read_paths=[], original_only=True)['status'], 'investment_required')
                self.assertEqual(request.read_bytes(), before)
            self.assertEqual(len(list((self.pool/'jobs').iterdir())), 1)

    def test_missing_fd_mount_capability_refuses_before_admission(self):
        launcher = self.root/'old-bwrap'
        launcher.write_text('#!/bin/sh\necho "--ro-bind SRC DEST"\n')
        launcher.chmod(0o700)
        self.files = Files(self.config | {'bubblewrap': str(launcher)})
        self.files.write('work.py', 'raise AssertionError("Unsupported launcher")\n')
        with patch('research_files.sys.platform', 'linux'), self.assertRaisesRegex(RuntimeError, 'FD mounts'):
            self.files.run('unsupported', 'work.py', 64*1024**2, 1)
        self.assertEqual(list((self.pool/'jobs').iterdir()), [])

    def input_command(self, path, producer, *, local_work=False):
        config = self.config | {'read_paths': [str(producer)],
                                'bubblewrap': str(linux_arguments_fixture(self.root))}
        if local_work:
            config['working_root'] = str(self.root/'consumer')
        owner = Files(config)
        work = None if owner.working_data is None else owner.working_data/'job'
        with patch('research_files.sys.platform', 'linux'):
            wrapped = owner.command(self.workspace/'work.py', {}, [str(path)], working_directory=work)
        split = wrapped.index('--wait-confinement')
        return wrapped, wrapped[split+1:], work

    def test_compute_only_input_is_checked_against_its_explicit_grant(self):
        for local_work in (False, True):
            producer = self.root/('producer-'+str(local_work))
            selected = producer/'state'
            wrapped, command, work = self.input_command(selected, producer, local_work=local_work)
            grants = json.loads(wrapped[wrapped.index('--input-grants')+1])
            paths = json.loads(wrapped[wrapped.index('--input-paths')+1])
            producer.mkdir(); selected.symlink_to(self.target)
            with self.assertRaises(PermissionError):
                with file_grants._pinned_inputs(command, grants, paths, work):
                    self.fail('Out-of-grant compute-local input was accepted')
            selected.unlink()
            actual = producer/'actual'; actual.write_text('Authorized producer output')
            selected.symlink_to('actual')
            if work is not None:
                file_grants._prepare_working_directory(work)
            with file_grants._pinned_inputs(command, grants, paths, work) as (prepared, fds):
                mounts = [prepared[i+1:i+3] for i, v in enumerate(prepared) if v == '--ro-bind-fd']
                self.assertEqual([m[1] for m in mounts], [str(actual)])
                self.assertEqual(os.fstat(int(mounts[0][0])).st_ino, actual.stat().st_ino)
                self.assertIn(str(selected), prepared)
                self.assertNotIn(str(self.target), prepared)
            for fd in fds:
                with self.assertRaises(OSError):
                    os.fstat(fd)

    def test_pinned_inputs_survive_file_and_parent_replacement(self):
        for replacement in ('file', 'parent'):
            producer = self.root/replacement; producer.mkdir()
            parent = producer/'data'; parent.mkdir()
            selected = parent/'state'; selected.write_text('Authorized original')
            wrapped, command, work = self.input_command(selected, producer)
            grants = json.loads(wrapped[wrapped.index('--input-grants')+1])
            paths = json.loads(wrapped[wrapped.index('--input-paths')+1])
            inode = selected.stat().st_ino
            with file_grants._pinned_inputs(command, grants, paths) as (prepared, fds):
                if replacement == 'file':
                    selected.rename(parent/'saved')
                    selected.symlink_to(self.target)
                else:
                    parent.rename(producer/'saved')
                    parent.symlink_to(self.root)
                mount = prepared.index('--ro-bind-fd')
                self.assertEqual(os.fstat(int(prepared[mount+1])).st_ino, inode)
                self.assertEqual(prepared[mount+2], str(selected))
                self.assertIn(int(prepared[mount+1]), fds)
            for fd in fds:
                with self.assertRaises(OSError):
                    os.fstat(fd)

    def test_input_swap_between_resolution_and_open_is_refused(self):
        producer = self.root/'producer'; producer.mkdir()
        data = producer/'data'; data.mkdir()
        selected = data/'state'; selected.write_text('Authorized')
        wrapped, command, work = self.input_command(selected, producer)
        real_open = file_grants._open_granted
        def swap(path, grants):
            data.rename(producer/'saved')
            data.symlink_to(self.root)
            return real_open(path, grants)
        grants = json.loads(wrapped[wrapped.index('--input-grants')+1])
        paths = json.loads(wrapped[wrapped.index('--input-paths')+1])
        with patch.object(file_grants, '_open_granted', side_effect=swap), self.assertRaises(OSError):
            with file_grants._pinned_inputs(command, grants, paths):
                self.fail('Changed input traversal was accepted')

    def test_compute_only_selected_names_preserve_parent_and_link_traversal(self):
        for kind in ('directory', 'link'):
            producer = self.root/kind
            selected = producer/'walk'/'..'/'state'
            wrapped, command, _ = self.input_command(selected, producer)
            grants = json.loads(wrapped[wrapped.index('--input-grants')+1])
            paths = json.loads(wrapped[wrapped.index('--input-paths')+1])
            mounts = json.loads(wrapped[wrapped.index('--input-mounts')+1])
            self.assertEqual(paths, [str(selected)])
            producer.mkdir()
            if kind == 'directory':
                walk = producer/'walk'; walk.mkdir()
                data = producer/'state'
            else:
                walk = producer/'actual'/'child'; walk.mkdir(parents=True)
                (producer/'walk').symlink_to('actual/child')
                data = producer/'actual'/'state'
            data.write_text('Node-local evidence')
            with file_grants._pinned_inputs(command, grants, paths, input_mounts=mounts) as (prepared, fds):
                actual = prepared.index('--ro-bind-fd')
                self.assertEqual(prepared[actual+2], str(data))
                self.assertEqual(os.fstat(int(prepared[actual+1])).st_ino, data.stat().st_ino)
                directories = [prepared[i+1] for i,v in enumerate(prepared) if v == '--dir']
                self.assertIn(str(walk), directories)
                self.assertNotIn('--ro-bind', prepared[:actual])
                if kind == 'link':
                    self.assertIn(str(producer/'walk'), prepared)

    def changed_input_layout(self, kind, *, native=False):
        producer = self.root/kind; producer.mkdir()
        old = producer/'old'; old.mkdir()
        old_state = old/'state'; old_state.write_text('Submission-host data')
        selected = producer/'selected'
        if kind == 'traversal':
            selected.mkdir()
            (producer/'state').write_text('Submission-host data')
            name = selected/'..'/'state'
        else:
            if kind == 'chain':
                (producer/'middle').symlink_to('old/state')
                selected.symlink_to('middle')
            else:
                selected.symlink_to('old' if kind in ('directory', 'parent') else 'old/state')
            name = selected/'state' if kind == 'parent' else selected
        config = self.config | {'read_paths': [str(producer)]}
        if not native:
            config['bubblewrap'] = str(linux_arguments_fixture(self.root))
        owner = Files(config)
        script = self.workspace/(kind+'.py')
        with patch('research_files.sys.platform', 'linux'):
            wrapped = owner.command(script, {}, [str(name)])
        if kind == 'traversal':
            selected.rmdir()
            (producer/'current'/'child').mkdir(parents=True)
            selected.symlink_to('current/child')
            state = producer/'current'/'state'
            read_name = name
        else:
            selected.unlink()
            if kind in ('directory', 'parent'):
                selected.mkdir()
                state = selected/'state'
            else:
                state = selected
            read_name = state
        state.write_text('Execution-node data')
        hidden = producer/'unselected'; hidden.write_text('Unselected data')
        script.write_text('from pathlib import Path\n'
            'assert Path('+repr(str(read_name))+').read_text() == "Execution-node data"\n'
            'for name in '+repr([str(old_state), str(hidden)])+':\n'
            '    try: Path(name).read_text()\n'
            '    except OSError: pass\n'
            '    else: raise AssertionError("Unselected input exposed")\n')
        return wrapped, state

    def test_input_namespace_replaces_submission_links_and_traversal_directories(self):
        for kind in ('file', 'directory', 'parent', 'chain', 'traversal'):
            with self.subTest(layout=kind):
                wrapped, state = self.changed_input_layout(kind)
                split = wrapped.index('--wait-confinement')
                grants = json.loads(wrapped[wrapped.index('--input-grants')+1])
                paths = json.loads(wrapped[wrapped.index('--input-paths')+1])
                mounts = json.loads(wrapped[wrapped.index('--input-mounts')+1])
                with file_grants._pinned_inputs(wrapped[split+1:], grants, paths,
                                                input_mounts=mounts) as (prepared, fds):
                    links = [prepared[i+1:i+3] for i, arg in enumerate(prepared) if arg == '--symlink']
                    expected = ([['current/child', str(self.root/kind/'selected')]]
                                if kind == 'traversal' else [])
                    self.assertEqual(links, expected)
                    directories = [prepared[i+1] for i, arg in enumerate(prepared) if arg == '--dir']
                    self.assertNotIn(str(self.root/kind/'selected'), directories)
                    data = prepared.index('--ro-bind-fd')
                    target = state.parent if kind == 'directory' else state
                    self.assertEqual(prepared[data+2], str(target))
                    self.assertEqual(os.fstat(int(prepared[data+1])).st_ino, target.stat().st_ino)

    @unittest.skipUnless(sys.platform == 'linux', 'Requires native Linux input namespace')
    def test_native_input_namespace_uses_execution_node_layout(self):
        for kind in ('file', 'directory', 'parent', 'chain', 'traversal'):
            with self.subTest(layout=kind):
                wrapped, _ = self.changed_input_layout(kind, native=True)
                result = subprocess.run(wrapped, capture_output=True, text=True, timeout=15)
                self.assertEqual(result.returncode, 0, result.stderr)

    @unittest.skipUnless(sys.platform == 'linux', 'Requires native Linux FD mounts')
    def test_native_compute_only_selected_path_preserves_traversal(self):
        producer = self.root/'producer'
        selected = producer/'link'/'..'/'state'
        owner = Files(self.config | {'read_paths': [str(producer)]})
        script = self.workspace/'read.py'
        wrapped = owner.command(script, {}, [str(selected)])
        walk = producer/'actual'/'child'; walk.mkdir(parents=True)
        (producer/'link').symlink_to('actual/child')
        (producer/'actual'/'state').write_text('Selected node-local data')
        (walk/'unselected').write_text('Unselected data')
        script.write_text('from pathlib import Path\n'
            'assert Path('+repr(str(selected))+').read_text() == "Selected node-local data"\n'
            'try: Path('+repr(str(walk/'unselected'))+').read_text()\n'
            'except OSError: pass\n'
            'else: raise AssertionError("Unselected directory contents exposed")\n')
        result = subprocess.run(wrapped, capture_output=True, text=True, timeout=15)
        self.assertEqual(result.returncode, 0, result.stderr)

    @unittest.skipUnless(sys.platform == 'linux', 'Requires native Linux bootstrap')
    def test_native_original_selection_change_is_not_hidden_by_retained_bootstrap(self):
        self.files.write('work.py', 'from pathlib import Path\nPath("result").write_text("once")\n')
        first = self.files.run('original', 'work.py', 64*1024**2, 1, read_paths=[str(self.input)])
        self.wait(first['name'])
        changed = self.root/'absent'/'..'/self.input.name
        self.assertEqual(changed.resolve(), self.input)
        request = self.pool/'jobs'/first['name']/'request.json'
        before = request.read_bytes()
        with self.assertRaisesRegex(ValueError, 'different command'):
            self.files.run('original', 'work.py', 64*1024**2, 1, read_paths=[str(changed)], original_only=True)
        self.assertEqual(request.read_bytes(), before)
        self.assertEqual(len(list((self.pool/'jobs').iterdir())), 1)

    @unittest.skipUnless(sys.platform == 'linux', 'Requires native Linux FD mounts')
    def test_native_fd_mounts_keep_selected_objects_through_replacement(self):
        for replacement in ('file', 'parent', 'directory'):
            producer = self.root/replacement; producer.mkdir()
            data = producer/'data'; data.mkdir()
            selected = data/'state'; selected.write_text('Authorized original')
            source = data if replacement == 'directory' else selected
            owner = Files(self.config | {'read_paths': [str(producer)]})
            script = self.workspace/(replacement+'.py')
            wrapped = owner.command(script, {'PATH': '/usr/bin:/bin'}, [str(source)])
            split = wrapped.index('--wait-confinement')
            grants = json.loads(wrapped[wrapped.index('--input-grants')+1])
            paths = json.loads(wrapped[wrapped.index('--input-paths')+1])
            with file_grants._pinned_inputs(wrapped[split+1:], grants, paths) as (prepared, fds):
                if replacement == 'file':
                    selected.rename(data/'saved')
                    selected.symlink_to(self.target)
                else:
                    data.rename(producer/'saved')
                    data.symlink_to(self.root)
                script.write_text('import os\nfrom pathlib import Path\n'
                    'for fd in '+repr(list(fds))+':\n'
                    '    try: os.fstat(fd)\n'
                    '    except OSError: pass\n'
                    '    else: raise AssertionError("Setup FD reached payload")\n'
                    'assert Path('+repr(str(selected))+').read_text() == "Authorized original"\n'
                    'try: Path('+repr(str(selected))+').write_text("changed")\n'
                    'except OSError: pass\n'
                    'else: raise AssertionError("Input is writable")\n'
                    'try: Path('+repr(str(self.target))+').read_text()\n'
                    'except OSError: pass\n'
                    'else: raise AssertionError("Unselected input exposed")\n')
                result = subprocess.run(prepared, pass_fds=fds, capture_output=True, text=True, timeout=15)
                self.assertEqual(result.returncode, 0, result.stderr)

    def test_working_data_grants_do_not_widen_other_locations(self):
        for root in (self.workspace, self.workspace/'data', self.pool, self.pool/'data', self.root):
            with self.subTest(root=root), self.assertRaisesRegex(ValueError, 'separate'):
                Files(self.config | {'working_root': str(root)})
        data = self.root/'data'; data.mkdir()
        exposed = data/'owner.json'
        exposed.write_text(json.dumps(self.config | {'working_root': str(data)}))
        with self.assertRaisesRegex(ValueError, 'Operator'):
            read_config(exposed)
        with self.assertRaisesRegex(ValueError, 'Operator'):
            Files(self.config | {'working_root': str(data), 'bubblewrap': str(data/'launcher')})
        local_input = data/'input'; local_input.symlink_to(self.target)
        with self.assertRaisesRegex(ValueError, 'outside'):
            file_grants._prepare_working_directory(data/'fresh', [local_input])
        self.assertFalse((data/'fresh').exists())
        job = data/'original'; job.mkdir()
        (job/'.tmp').symlink_to(self.workspace)
        with self.assertRaisesRegex(ValueError, 'temporary directory'):
            file_grants._prepare_working_directory(job)

    def test_local_walltime_is_not_silently_accepted(self):
        self.files.write('work.py', 'from pathlib import Path; Path("unexpected").touch()\n')
        with self.assertRaisesRegex(ValueError, 'local executor does not enforce'):
            self.files.run('duration', 'work.py', 64*1024**2, 1, walltime_seconds=900)
        self.assertEqual(list((self.pool/'jobs').iterdir()), [])
        self.assertFalse((self.workspace/'unexpected').exists())

    def test_expired_allocation_keeps_reading_originals_and_final_delivery(self):
        self.files.write('work.py', 'print("accepted evidence")\n')
        original = self.files.run('accepted', 'work.py', 64*1024**2, 1)
        self.wait(original['name'])
        bounded = Files({**self.config, 'time_allocation': {
            'started_at': 0, 'deadline': 1, 'previous_deadlines': []}})
        refused = bounded.run('additional', 'work.py', 64*1024**2, 1)
        self.assertEqual(refused['status'], 'allocation_expired')
        recovered = bounded.run('accepted', 'work.py', 64*1024**2, 1)
        self.assertEqual(recovered['name'], original['name'])
        self.assertEqual(recovered['status'], 'completed')
        self.assertEqual(len(bounded.job()['jobs']), 1)
        bounded.write('changed.py', 'print("another command")\n')
        with self.assertRaisesRegex(ValueError, 'different command'):
            bounded.run('accepted', 'changed.py', 64*1024**2, 1)
        bounded.write('report.txt', 'Finite evidence remains unresolved; no further work allocated.')
        self.assertIn('unresolved', bounded.read('report.txt')['text'])
        self.assertEqual(bounded.finish('report.txt')['file'], str(self.workspace/'report.txt'))
        # The same pool can still accept work from an unrelated, unbounded caller.
        self.files.run('unrelated', 'work.py', 64*1024**2, 1)
        self.wait('unrelated')

    def test_expired_allocation_can_observe_and_stop_an_active_original(self):
        self.files.write('active.py', 'import time\nfrom pathlib import Path\n'
                         'Path("started").touch()\nwhile True: time.sleep(.02)\n')
        original = self.files.run('active', 'active.py', 64*1024**2, 1)
        job = self.pool/'jobs'/original['name']
        try:
            deadline = time.monotonic()+10
            while not (self.workspace/'started').exists():
                self.assertLess(time.monotonic(), deadline)
                time.sleep(.02)
            bounded = Files(self.config | {'time_allocation': dict(started_at=0, deadline=1, previous_deadlines=[])})
            self.assertEqual(bounded.job('active')['status'], 'running')
            bounded.job('active', stop=True)
            while bounded.job('active')['status'] not in local.TERMINAL:
                self.assertLess(time.monotonic(), deadline)
                time.sleep(.02)
            self.assertEqual(len(bounded.job()['jobs']), 1)
            self.assertTrue((self.workspace/'started').exists())
        finally:
            local.stop(job, force=True)

    def test_command_read_subset_keeps_history_available_to_the_role(self):
        history = self.root/'history'; history.mkdir()
        retained = history/'retained.txt'; retained.write_text('original history')
        self.files = Files({**self.config, 'read_paths': [str(self.input), str(history)]})
        self.files.write('work.py', 'from pathlib import Path\n'
            'assert Path('+repr(str(self.input))+').read_text() == \'{"physical": true}\\n\'\n'
            'try:\n    Path('+repr(str(retained))+').read_text()\n'
            'except (PermissionError, FileNotFoundError):\n    Path("result").write_text("selected only")\n'
            'else:\n    raise AssertionError("Unselected historical grant reached the payload")\n')
        self.assertEqual(self.files.read(str(retained))['text'], 'original history')
        self.files.run('selected', 'work.py', 64*1024**2, 1, read_paths=[str(self.input)])
        self.wait('selected')
        self.assertEqual((self.workspace/'result').read_text(), 'selected only')
        self.assertEqual(self.files.read(str(retained))['text'], 'original history')

    def test_empty_command_reads_do_not_require_retired_history(self):
        launcher = linux_arguments_fixture(self.root)
        self.files = Files({**self.config, 'bubblewrap': str(launcher)})
        self.input.unlink()
        self.files.write('work.py', 'from pathlib import Path\nPath("result").write_text("independent")\n')
        with linux_arguments_platform():
            self.files.run('independent', 'work.py', 64*1024**2, 1, read_paths=[])
            self.wait('independent')
            inherited = self.files.command(self.workspace/'work.py', {})
        argv = json.loads((self.workspace/'launch.json').read_text())['arguments']
        self.assertNotIn(str(self.input), argv)
        self.assertIn(str(self.input), inherited)
        self.assertEqual((self.workspace/'result').read_text(), 'independent')

    def test_command_read_selection_refuses_ungranted_aliases_before_submission(self):
        history = self.root/'history'; history.mkdir()
        (history/'escape').symlink_to(self.target)
        config = {**self.config, 'read_paths': [str(self.input), str(history)]}
        self.files = Files(config)
        self.files.write('work.py', 'raise AssertionError("not submitted")\n')
        for selected in (str(self.input), {}, [None], [str(self.target)],
                         [str(history/'escape')]):
            with self.subTest(selected=selected), self.assertRaises((ValueError, PermissionError, FileNotFoundError)):
                self.files.run('invalid', 'work.py', 64*1024**2, 1, read_paths=selected)
        self.assertEqual(list((self.pool/'jobs').iterdir()), [])
        self.assertFalse((self.workspace/'.tmp').exists())

    def selected_symlink_inputs(self):
        history = self.root/'history'; history.mkdir()
        originals = history/'originals'; originals.mkdir()
        data = originals/'data.txt'; data.write_text('selected evidence\n')
        sibling = originals/'unselected.txt'; sibling.write_text('other history\n')
        alias = history/'alias.txt'; alias.symlink_to('originals/data.txt')
        chain = history/'chain.txt'; chain.symlink_to('alias.txt')
        directory = history/'directory'; directory.symlink_to('originals', target_is_directory=True)
        workspace_alias = self.workspace/'input.txt'; workspace_alias.symlink_to(data)
        self.files = Files({**self.config, 'read_paths': [str(history)]})
        selected = [str(alias), str(chain), str(directory/'data.txt'), str(workspace_alias)]
        return history, data, sibling, selected

    def test_linux_selected_symlinks_preserve_paths_and_pin_authorized_targets(self):
        history, data, sibling, selected = self.selected_symlink_inputs()
        self.files.bubblewrap = str(linux_arguments_fixture(self.root))
        with linux_arguments_platform():
            command = self.files.command(self.workspace/'work.py', {}, selected)
        links = [(command[i+1], command[i+2]) for i, arg in enumerate(command) if arg == '--symlink']
        self.assertEqual(links, [('originals/data.txt', str(history/'alias.txt')),
                                 ('alias.txt', str(history/'chain.txt')),
                                 ('originals', str(history/'directory'))])
        mounts = [command[i+1:i+3] for i, arg in enumerate(command) if arg == '--ro-bind']
        self.assertEqual(mounts.count([str(data), str(data)]), 1)
        self.assertNotIn([str(history), str(history)], mounts)
        self.assertNotIn([str(data.parent), str(data.parent)], mounts)
        self.assertNotIn(str(sibling), command)
        # The retained command pins the checked data mount and link contents,
        # not a mutable alias as the source of a future bind mount.
        (history/'alias.txt').unlink(); (history/'alias.txt').symlink_to(self.target)
        self.assertIn(('originals/data.txt', str(history/'alias.txt')), links)
        with self.assertRaises(PermissionError):
            self.files.command_reads([str(history/'alias.txt')])

    def test_selected_symlinks_are_readable_without_mounting_other_history(self):
        history, data, sibling, selected = self.selected_symlink_inputs()
        if sys.platform == 'linux' and self.files.bubblewrap is None:
            self.skipTest('Native symlink selection requires the selected bubblewrap runtime.')
        for name in selected:
            self.assertEqual(self.files.read(name)['text'], 'selected evidence\n')
        self.files.write('work.py', 'from pathlib import Path\n'
            'for name in '+repr(selected)+':\n'
            '    assert Path(name).read_text() == "selected evidence\\n"\n'
            '    assert Path(name).resolve() == Path('+repr(str(data))+')\n'
            'for name in '+repr([str(sibling), str(history/'directory'/'unselected.txt')])+':\n'
            '    try:\n        Path(name).read_text()\n'
            '    except (PermissionError, FileNotFoundError):\n        pass\n'
            '    else:\n        raise AssertionError("Unselected history reached the command")\n'
            'Path("result").write_text("selected aliases readable")\n')
        self.files.run('aliases', 'work.py', 64*1024**2, 1, read_paths=selected)
        self.wait('aliases')
        self.assertEqual((self.workspace/'result').read_text(), 'selected aliases readable')
        self.assertEqual(self.files.read(str(sibling))['text'], 'other history\n')

    def test_selected_directory_alias_keeps_nested_links_and_overlapping_inputs(self):
        history, data, sibling, selected = self.selected_symlink_inputs()
        extra = history/'extra.txt'; extra.write_text('selected extra\n')
        (data.parent/'extra-link').symlink_to('../extra.txt')
        untouched = history/'untouched.txt'; untouched.write_text('other history\n')
        directory = history/'directory'
        paths = [str(directory), str(directory/'extra-link'), str(data), str(directory)]
        self.files.write('work.py', 'from pathlib import Path\n'
            'assert Path('+repr(str(directory/'data.txt'))+').read_text() == "selected evidence\\n"\n'
            'assert Path('+repr(str(directory/'unselected.txt'))+').read_text() == "other history\\n"\n'
            'assert Path('+repr(str(directory/'extra-link'))+').read_text() == "selected extra\\n"\n'
            'try:\n    Path('+repr(str(untouched))+').read_text()\n'
            'except (PermissionError, FileNotFoundError):\n    pass\n'
            'else:\n    raise AssertionError("Unselected parent was mounted")\n')
        self.files.run('directory', 'work.py', 64*1024**2, 1, read_paths=paths)
        self.wait('directory')

    def test_selected_path_can_traverse_directory_alias_parent(self):
        history, data, sibling, selected = self.selected_symlink_inputs()
        extra = history/'extra.txt'; extra.write_text('selected extra\n')
        path = history/'directory'/'..'/'extra.txt'
        self.files.write('work.py', 'from pathlib import Path\n'
            'assert Path('+repr(str(path))+').read_text() == "selected extra\\n"\n'
            'try:\n    Path('+repr(str(data))+').read_text()\n'
            'except (PermissionError, FileNotFoundError):\n    pass\n'
            'else:\n    raise AssertionError("Traversal exposed unselected directory contents")\n')
        self.files.run('traversal', 'work.py', 64*1024**2, 1, read_paths=[str(path)])
        self.wait('traversal')

    def selected_link_chain_inputs(self):
        history = self.root/'history'; history.mkdir()
        data = history/'data.txt'; data.write_text('selected evidence\n')
        walk = history/'walk'; walk.mkdir()
        unselected = walk/'unselected.txt'; unselected.write_text('other history\n')
        middle = history/'middle'; middle.symlink_to('walk/../data.txt')
        workspace_alias = self.workspace/'input.txt'; workspace_alias.symlink_to('../history/middle')
        directory = history/'selected'; directory.mkdir()
        directory_alias = directory/'input.txt'; directory_alias.symlink_to('../middle')
        self.files = Files({**self.config, 'read_paths': [str(history)]})
        selected = [str(workspace_alias), str(directory), str(directory_alias)]
        return history, data, middle, unselected, selected

    def test_linux_selected_links_retain_intermediate_targets(self):
        history, data, middle, unselected, selected = self.selected_link_chain_inputs()
        self.files.bubblewrap = str(linux_arguments_fixture(self.root))
        with linux_arguments_platform():
            command = self.files.command(self.workspace/'work.py', {}, selected)
        links = [(command[i+1], command[i+2]) for i, arg in enumerate(command) if arg == '--symlink']
        self.assertIn(('walk/../data.txt', str(middle)), links)
        directories = [command[i+1] for i, arg in enumerate(command) if arg == '--dir']
        self.assertIn(str(unselected.parent), directories)
        mounts = [command[i+1] for i, arg in enumerate(command) if arg in ('--ro-bind', '--bind')]
        self.assertIn(str(data), mounts)
        self.assertNotIn(str(history), mounts)
        self.assertNotIn(str(unselected.parent), mounts)
        self.assertNotIn(str(unselected), command)

    def test_selected_links_follow_workspace_and_mounted_directory_chains(self):
        history, data, middle, unselected, selected = self.selected_link_chain_inputs()
        for name in (selected[0], selected[2]):
            self.assertEqual(self.files.read(name)['text'], 'selected evidence\n')
        self.files.write('work.py', 'from pathlib import Path\n'
            'for name in '+repr([selected[0], selected[2]])+':\n'
            '    assert Path(name).read_text() == "selected evidence\\n"\n'
            '    assert Path(name).resolve() == Path('+repr(str(data))+')\n'
            'try:\n    Path('+repr(str(unselected))+').read_text()\n'
            'except (PermissionError, FileNotFoundError):\n    pass\n'
            'else:\n    raise AssertionError("Traversal exposed unselected directory contents")\n'
            'with Path("executions").open("a") as stream: stream.write("once\\n")\n')
        self.files.run('chains', 'work.py', 64*1024**2, 1, read_paths=selected)
        first = self.wait('chains')
        again = self.files.run('chains', 'work.py', 64*1024**2, 1, read_paths=selected)
        self.assertEqual(first['job'], again['job'])
        self.assertEqual((self.workspace/'executions').read_text(), 'once\n')
        self.assertEqual(self.files.read(str(unselected))['text'], 'other history\n')

    def test_linux_selected_parent_traversal_retains_only_an_empty_directory(self):
        history, data, sibling, selected = self.selected_symlink_inputs()
        walk = history/'walk'; walk.mkdir()
        unselected = walk/'unselected.txt'; unselected.write_text('other history\n')
        path = walk/'..'/'originals'/'data.txt'
        self.files.bubblewrap = str(linux_arguments_fixture(self.root))
        with linux_arguments_platform():
            command = self.files.command(self.workspace/'work.py', {}, [str(path)])
        directories = [command[i+1] for i, arg in enumerate(command) if arg == '--dir']
        self.assertIn(str(walk), directories)
        mounts = [command[i+1] for i, arg in enumerate(command) if arg in ('--ro-bind', '--bind')]
        self.assertIn(str(data), mounts)
        self.assertNotIn(str(walk), mounts)
        self.assertNotIn(str(unselected), command)

    def test_selected_path_can_traverse_ordinary_directory_parent(self):
        history, data, sibling, selected = self.selected_symlink_inputs()
        walk = history/'walk'; walk.mkdir()
        unselected = walk/'unselected.txt'; unselected.write_text('other history\n')
        path = walk/'..'/'originals'/'data.txt'
        self.assertEqual(self.files.read(str(path))['text'], 'selected evidence\n')
        self.files.write('work.py', 'from pathlib import Path\n'
            'assert Path('+repr(str(path))+').read_text() == "selected evidence\\n"\n'
            'for name in '+repr([str(unselected), str(sibling)])+':\n'
            '    try:\n        Path(name).read_text()\n'
            '    except (PermissionError, FileNotFoundError):\n        pass\n'
            '    else:\n        raise AssertionError("Traversal exposed unselected contents")\n')
        self.files.run('ordinary-parent', 'work.py', 64*1024**2, 1, read_paths=[str(path)])
        self.wait('ordinary-parent')

    def test_selected_missing_traversal_directory_is_not_manufactured(self):
        history, data, sibling, selected = self.selected_symlink_inputs()
        missing = history/'missing'
        path = missing/'..'/'originals'/'data.txt'
        with self.assertRaises(FileNotFoundError):
            self.files.read(str(path))
        launcher = self.files.bubblewrap
        self.files.bubblewrap = str(linux_arguments_fixture(self.root))
        with linux_arguments_platform():
            command = self.files.command(self.workspace/'work.py', {}, [str(path)])
        self.assertNotIn(str(missing), command)
        self.files.bubblewrap = launcher
        self.files.write('work.py', 'from pathlib import Path\n'
            'try:\n    Path('+repr(str(path))+').read_text()\n'
            'except FileNotFoundError:\n    pass\n'
            'else:\n    raise AssertionError("A missing traversal component was manufactured")\n')
        self.files.run('missing-parent', 'work.py', 64*1024**2, 1, read_paths=[str(path)])
        self.wait('missing-parent')

    def test_cyclic_read_selection_does_not_prepare_a_job(self):
        history = self.root/'history'; history.mkdir()
        (history/'first').symlink_to('second')
        (history/'second').symlink_to('first')
        self.files = Files({**self.config, 'read_paths': [str(history)]})
        self.files.write('work.py', 'raise AssertionError("not submitted")\n')
        with self.assertRaises((OSError, RuntimeError, ValueError)):
            self.files.run('cycle', 'work.py', 64*1024**2, 1, read_paths=[str(history/'first')])
        self.assertEqual(list((self.pool/'jobs').iterdir()), [])
        self.assertFalse((self.workspace/'.tmp').exists())

    def test_same_workspace_submission_waits_for_original_publication(self):
        if sys.platform == 'linux':
            self.config['bubblewrap'] = str(linux_arguments_fixture(self.root))
            self.files = Files(self.config)
        self.files.write('work.py', 'with open("executions", "a") as f: f.write("once\\n")\n')
        paused, release, reached = (threading.Event() for _ in range(3))
        write, lock, read = local._write, local._lock, Path.read_bytes
        second_thread = None

        def delayed_write(path, value):
            if path.name == 'request.json' and not paused.is_set():
                paused.set()
                if not release.wait(10):
                    raise AssertionError('Request publication was not released.')
            return write(path, value)

        @contextmanager
        def observed_lock(pool):
            if threading.get_ident() == second_thread:
                reached.set()
            with lock(pool):
                yield

        def observed_read(path):
            # The regression reached this unlocked read instead of C's lock.
            if path.name == 'request.json' and threading.get_ident() == second_thread:
                reached.set()
            return read(path)

        def submit_second():
            nonlocal second_thread
            second_thread = threading.get_ident()
            return self.files.run('same', 'work.py', 64*1024**2, 1)

        with patch.object(local, '_write', delayed_write), patch.object(local, '_lock', observed_lock), \
                patch.object(Path, 'read_bytes', observed_read), ThreadPoolExecutor(max_workers=2) as workers:
            first = workers.submit(self.files.run, 'same', 'work.py', 64*1024**2, 1)
            try:
                self.assertTrue(paused.wait(3))
                second = workers.submit(submit_second)
                self.assertTrue(reached.wait(3))
                with self.assertRaises(TimeoutError):
                    second.result(timeout=.15)
            finally:
                release.set()
            originals = [first.result(timeout=10), second.result(timeout=10)]
        self.assertEqual(originals[0]['name'], originals[1]['name'])
        self.assertEqual(originals[0]['submitted_at'], originals[1]['submitted_at'])
        self.wait('same')
        self.assertEqual((self.workspace/'executions').read_text(), 'once\n')
        self.assertEqual(len(list((self.pool/'jobs').iterdir())), 1)

    def test_local_name_lookup_refuses_incomplete_originals(self):
        if sys.platform == 'linux':
            self.config['bubblewrap'] = str(linux_arguments_fixture(self.root))
            self.files = Files(self.config)
        self.files.write('work.py', 'print("original")\n')
        for scoped in (False, True):
            for index, contents in enumerate((None, '{invalid', 'null', '[]', '{}')):
                with self.subTest(scoped=scoped, contents=contents):
                    name = f'incomplete-{scoped}-{index}'
                    job = (Path(self.files._original(name)['directory']) if scoped
                           else self.pool/'jobs'/name)
                    job.mkdir()
                    if contents is not None:
                        (job/'request.json').write_text(contents)
                    before = set((self.pool/'jobs').iterdir())
                    for operation in (lambda: self.files.run(name, 'work.py', 64*1024**2, 1),
                                      lambda: self.files.job(name),
                                      lambda: self.files.job(name, stop=True)):
                        with self.assertRaises((OSError, ValueError, KeyError)):
                            operation()
                    self.assertEqual(set((self.pool/'jobs').iterdir()), before)
                    self.assertFalse((job/'state.json').exists())
        broken = self.pool/'jobs'/'broken'
        broken.symlink_to(self.root/'absent')
        with self.assertRaises(FileNotFoundError):
            self.files.run('broken', 'work.py', 64*1024**2, 1)
        # A healthy scoped original still takes precedence over an unrelated
        # incomplete legacy label; fallback reads must remain lazy.
        submitted = self.files.run('healthy', 'work.py', 64*1024**2, 1)
        self.wait('healthy')
        (self.pool/'jobs'/'healthy').mkdir()
        self.assertEqual(self.files.run('healthy', 'work.py', 64*1024**2, 1)['name'], submitted['name'])

    def test_paths_are_exact_and_originals_are_not_copied(self):
        self.assertIn('physical', self.files.read(str(self.input))['text'])
        with self.assertRaises(ValueError):
            self.files.read(str(self.target))
        (self.workspace/'escape').symlink_to(self.target)
        with self.assertRaises(ValueError):
            self.files.read('escape')
        with self.assertRaises(ValueError):
            self.files.write('escape', 'overwrite')
        with self.assertRaises(ValueError):
            self.files.write('../model.json', 'overwrite')
        self.assertEqual(self.target.read_text(), 'UNEXPOSED_TARGET')
        self.assertFalse((self.workspace/'model.json').exists())

    def test_pause_names_next_attention_without_a_job_or_scientific_delivery(self):
        before = time.time()
        value = self.files.pause('Recheck resources, then choose useful work.', .25)
        self.assertGreaterEqual(value['review_at'], before+.25)
        self.assertEqual(self.files.job()['jobs'], [])
        self.assertNotIn('file', value)
        self.assertEqual(list(self.workspace.iterdir()), [])
        for interval in (0, -1, True, float('nan'), float('inf')):
            with self.subTest(interval=interval), self.assertRaises(ValueError):
                self.files.pause('Pending research', interval)

    def test_selected_pause_is_local_and_batch_observation_keeps_workspace_scope(self):
        for name in ('selected', 'unselected', 'foreign'):
            job = self.pool/'jobs'/name
            job.mkdir()
            (job/'request.json').write_text(json.dumps(dict(
                cwd=str(self.root if name == 'foreign' else self.workspace),
                command=[sys.executable, name+'.py'], memory_bytes=1024, threads=1)))
            (job/'state.json').write_text(json.dumps({'status': 'completed'}))
        result = self.files.job(names=['selected', 'selected'])
        self.assertEqual([r['name'] for r in result['jobs']], ['selected'])
        self.assertNotIn('output_tail', result['jobs'][0])
        refused = self.files.job(names=['selected', 'foreign'])
        self.assertEqual(refused['status'], 'partial')
        self.assertEqual(refused['jobs'][0]['status'], 'completed')
        self.assertEqual(refused['jobs'][1]['status'], 'observation_unavailable')
        self.assertIn('another research workspace', refused['jobs'][1]['control_error']['message'])
        self.assertNotIn('script', refused['jobs'][1])
        self.assertNotIn('cost', refused['jobs'][1])
        for options in ({'stop': True}, {'name': 'selected'}, {'destination': 'any'}):
            with self.assertRaises(ValueError):
                self.files.job(names=['selected'], **options)
        for names in ([], 'selected', [None], ['../outside']):
            with self.assertRaises(ValueError):
                self.files.job(names=names)
        with patch.object(self.files, 'job', side_effect=AssertionError('Pause needs no remote access')):
            pending = self.files.pause('Receive original result', 600, review_jobs=['selected', 'selected'])
        self.assertEqual(pending['review_jobs'], ['selected'])
        self.assertNotIn('review_jobs', self.files.pause('Timed review', 600, review_jobs=[]))
        for names in ('selected', [None], ['../outside']):
            with self.assertRaises(ValueError):
                self.files.pause('Receive original', review_jobs=names)

    def test_observation_entry_rejects_unselected_or_mutating_operations(self):
        config = self.root/'owner.json'
        config.write_text(json.dumps(self.config))
        checkout = Path(__file__).resolve().parents[2]
        requests = [
            {'operation': 'run', 'arguments': {'script': 'work.py'}},
            {'operation': 'job', 'arguments': {}},
            {'operation': 'job', 'arguments': {'names': []}},
            {'operation': 'job', 'arguments': {'name': 'original'}},
            {'operation': 'job', 'arguments': {'names': ['original'], 'stop': True}},
            {'operation': 'job', 'arguments': {'names': ['original'], 'destination': 'other'}},
        ]
        for request in requests:
            with self.subTest(request=request):
                lifetime, owner = os.pipe()
                process = None
                try:
                    process = subprocess.Popen([sys.executable, '-B',
                        str(checkout/'integrations/dsh/research_files.py'), str(config),
                        '--observe-jobs', str(lifetime)], start_new_session=True,
                        pass_fds=(lifetime,), stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                        stderr=subprocess.PIPE, text=True)
                    stdout, stderr = process.communicate(json.dumps(request), timeout=5)
                    self.assertEqual(process.returncode, 1, stderr)
                    self.assertIn('selected read-only job names', json.loads(stdout)['error'])
                finally:
                    os.close(owner)
                    os.close(lifetime)
                    if process is not None:
                        if process.poll() is None:
                            import signal
                            try: os.killpg(process.pid, signal.SIGKILL)
                            except ProcessLookupError: pass
                        process.communicate(timeout=3)
        self.assertEqual(list((self.pool/'jobs').iterdir()), [])

    def test_selected_local_reads_isolate_bad_records_without_losing_valid_rows(self):
        healthy = self.pool/'jobs'/'healthy'; healthy.mkdir()
        request = json.dumps(dict(cwd=str(self.workspace), command=[sys.executable, 'original.py'],
                                  memory_bytes=1024, threads=1))
        state = json.dumps({'status': 'completed'})
        (healthy/'request.json').write_text(request)
        (healthy/'state.json').write_text(state)
        bad = self.pool/'jobs'/'unreadable'; bad.mkdir()
        (self.pool/'active.json').write_text(json.dumps(['unreadable']))
        for filename in ('request.json', 'state.json'):
            for content in ('{', '[]', 'null', '{}', None):
                with self.subTest(filename=filename, content=content):
                    (bad/'request.json').write_text(request)
                    (bad/'state.json').write_text(state)
                    path = bad/filename
                    if content is None:
                        path.unlink()
                    else:
                        path.write_text(content)
                    result = self.files.job(names=['unreadable', 'healthy', 'absent'])
                    self.assertEqual(result['status'], 'partial')
                    rows = {row['name']: row for row in result['jobs']}
                    self.assertEqual(rows['healthy']['status'], 'completed')
                    self.assertNotIn('occupied', rows['healthy'])
                    self.assertNotIn('allocation', rows['healthy'])
                    for name in ('unreadable', 'absent'):
                        self.assertEqual(rows[name]['status'], 'observation_unavailable')
                        self.assertIn('error_type', rows[name]['control_error'])
                        self.assertNotIn('script', rows[name])
                        self.assertNotIn('cost', rows[name])
                    self.assertEqual((healthy/'request.json').read_text(), request)
                    self.assertEqual((healthy/'state.json').read_text(), state)

    def test_selected_local_cli_isolates_invalid_command_fields_in_either_order(self):
        request = dict(cwd=str(self.workspace), command=[sys.executable, 'original.py'],
                       memory_bytes=1024, threads=1)
        for name in ('healthy', 'unreadable'):
            job = self.pool/'jobs'/name; job.mkdir()
            (job/'request.json').write_text(json.dumps(request))
            (job/'state.json').write_text(json.dumps({'status': 'completed'}))
        config = self.root/'owner.json'
        config.write_text(json.dumps(self.config))
        checkout = Path(__file__).resolve().parents[2]
        bad = self.pool/'jobs'/'unreadable'/'request.json'
        for command in ([], None, 'work.py', {'script': 'work.py'}, [1], ['bad\0argument']):
            bad.write_text(json.dumps(dict(request, command=command)))
            before = {str(p): p.read_bytes() for p in (self.pool/'jobs').glob('*/*') if p.is_file()}
            for names in (['unreadable', 'healthy'], ['healthy', 'unreadable']):
                with self.subTest(command=command, names=names):
                    reply = subprocess.run([sys.executable, '-B',
                        str(checkout/'integrations/dsh/research_files.py'), str(config)],
                        input=json.dumps({'operation': 'job', 'arguments': {'names': names}}),
                        env=dict(os.environ, PYTHONPATH=str(checkout/'prototype')),
                        capture_output=True, text=True, timeout=15)
                    self.assertEqual(reply.returncode, 0, reply.stderr)
                    result = json.loads(reply.stdout)['result']
                    self.assertEqual(result['status'], 'partial')
                    self.assertEqual([row['name'] for row in result['jobs']], names)
                    rows = {row['name']: row for row in result['jobs']}
                    self.assertEqual(rows['healthy']['status'], 'completed')
                    failed = rows['unreadable']
                    self.assertEqual(failed['status'], 'observation_unavailable')
                    self.assertEqual(failed['control_error']['error_type'], 'ValueError')
                    self.assertIn('argument list', failed['control_error']['message'])
                    for field in ('script', 'cost', 'request', 'output_tail'):
                        self.assertNotIn(field, failed)
                    self.assertEqual({str(p): p.read_bytes() for p in (self.pool/'jobs').glob('*/*')
                                      if p.is_file()}, before)

    def test_selected_local_errors_are_isolated_but_control_exits_propagate(self):
        healthy = self.pool/'jobs'/'healthy'; healthy.mkdir()
        (healthy/'request.json').write_text(json.dumps(dict(cwd=str(self.workspace),
            command=[sys.executable, 'original.py'], memory_bytes=1024, threads=1)))
        (healthy/'state.json').write_text(json.dumps({'status': 'completed'}))
        inspect = self.files._local_job
        for failure in (RuntimeError('Unavailable original'), KeyboardInterrupt(), SystemExit(17)):
            def failed_original(name, **options):
                if name == 'unreadable':
                    raise failure
                return inspect(name, **options)
            with self.subTest(failure=type(failure).__name__), \
                    patch.object(self.files, '_local_job', side_effect=failed_original):
                if isinstance(failure, Exception):
                    result = self.files.job(names=['unreadable', 'healthy'])
                    self.assertEqual(result['status'], 'partial')
                    failed, completed = result['jobs']
                    self.assertEqual(completed['status'], 'completed')
                    self.assertEqual(failed['status'], 'observation_unavailable')
                    self.assertEqual(failed['control_error']['error_type'], 'RuntimeError')
                    self.assertNotIn('cost', failed)
                    self.assertNotIn('script', failed)
                else:
                    with self.assertRaises(type(failure)) as raised:
                        self.files.job(names=['healthy', 'unreadable'])
                    self.assertIs(raised.exception, failure)

    def test_selected_local_summary_failure_is_isolated_per_original(self):
        request = dict(cwd=str(self.workspace), command=[sys.executable, 'original.py'],
                       memory_bytes=1024, threads=1)
        for name in ('healthy', 'unreadable'):
            job = self.pool/'jobs'/name; job.mkdir()
            (job/'request.json').write_text(json.dumps(request))
            state = {'status': 'completed'}
            if name == 'unreadable':
                state['startup'] = None
            (job/'state.json').write_text(json.dumps(state))
        for names in (['unreadable', 'healthy'], ['healthy', 'unreadable']):
            with self.subTest(names=names):
                result = self.files.job(names=names)
                self.assertEqual(result['status'], 'partial')
                rows = {row['name']: row for row in result['jobs']}
                self.assertEqual(rows['healthy']['status'], 'completed')
                failed = rows['unreadable']
                self.assertEqual(failed['status'], 'observation_unavailable')
                self.assertEqual(failed['control_error']['error_type'], 'AttributeError')
                for field in ('script', 'cost', 'request', 'output_tail'):
                    self.assertNotIn(field, failed)

    def test_fresh_report_delivery_does_not_need_a_producer(self):
        self.files.write('assessment.md', 'Finite evidence is inconclusive.\n')
        self.files.write('observations.json', '{"finite":true}\n')
        self.files.write('progress.json', '{"running":true}\n')
        receipt = self.files.finish('assessment.md', files=['observations.json'])
        self.assertEqual(set(receipt['files']), {'observations.json'})
        shutil.rmtree(self.pool)
        self.assertEqual(Path(receipt['file']).read_text(), 'Finite evidence is inconclusive.\n')
        self.assertEqual(len(receipt['sha256']), 64)
        with self.assertRaises(FileExistsError):
            self.files.write('assessment.md', 'replacement')

    def test_finish_rejects_invalid_primary_and_selected_text(self):
        report = self.workspace/'assessment.md'
        selected = self.workspace/'observations.txt'
        for invalid in (b'\xff\xfe', b'a'*64000+b'\xe2\x82'):
            for invalid_report in (True, False):
                with self.subTest(invalid_report=invalid_report, byte_count=len(invalid)):
                    originals = {report: invalid if invalid_report else b'Valid report.\n',
                                 selected: b'Valid record.\n' if invalid_report else invalid}
                    for path, raw in originals.items():
                        path.write_bytes(raw)
                    invalid_name = report.name if invalid_report else selected.name
                    with self.assertRaisesRegex(UnicodeDecodeError, invalid_name):
                        self.files.finish(report.name, files=[selected.name])
                    for path, raw in originals.items():
                        self.assertEqual(path.read_bytes(), raw)

    def test_finish_binds_text_once_with_bounded_reads(self):
        originals = {
            'assessment.md': b'a'*63999+'𝕋 e\u0301\r\n'.encode(),
            'observations.json': ('{"exact":'+str(2**100+7)+'}\r\n').encode(),
            'occupancy.tsv': 'site\tn\r\n0\t0.5\r\n'.encode(),
            'correlations.dat': 'i j C\n0 1 0.25\n'.encode(),
            'notes': 'Finite scope: αβ.\n'.encode(),
            'empty.txt': b'',
        }
        for name, raw in originals.items():
            (self.workspace/name).write_bytes(raw)
        opened = []
        original_open = Path.open
        test = self
        class BoundedRead:
            def __init__(self, stream): self.stream = stream
            def __enter__(self): return self
            def __exit__(self, *args): return self.stream.__exit__(*args)
            def __getattr__(self, name): return getattr(self.stream, name)
            def read(self, size=-1):
                test.assertGreater(size, 0)
                test.assertLessEqual(size, 64*1024)
                return self.stream.read(size)
        def bounded_open(path, *args, **kwargs):
            stream = original_open(path, *args, **kwargs)
            if path.parent == self.workspace and path.name in originals:
                opened.append(path.name)
                return BoundedRead(stream)
            return stream
        with patch.object(Path, 'open', bounded_open):
            receipt = self.files.finish('assessment.md', files=list(originals))
        self.assertCountEqual(opened, originals)
        self.assertEqual(receipt['bytes'], len(originals['assessment.md']))
        self.assertEqual(receipt['sha256'], receipt['files']['assessment.md']['sha256'])
        for name, raw in originals.items():
            self.assertEqual(receipt['files'][name], {'file': str(self.workspace/name),
                'sha256': hashlib.sha256(raw).hexdigest(), 'byte_count': len(raw)})
            self.assertEqual((self.workspace/name).read_bytes(), raw)

    def test_finish_identifies_invalid_selections_without_widening_workspace_grants(self):
        self.files.write('assessment.md', 'Original assessment.\n')
        (self.workspace/'directory').mkdir()
        (self.workspace/'input-alias.tsv').symlink_to(self.input)
        (self.workspace/'outside-alias.tsv').symlink_to(self.target)
        for name in ('absent.tsv', 'directory', 'input-alias.tsv', 'outside-alias.tsv',
                     '../model.json', str(self.workspace/'assessment.md'), None):
            with self.subTest(name=name), self.assertRaises(ValueError) as caught:
                self.files.finish('assessment.md', files=[name])
            self.assertIn(repr(name), str(caught.exception))
        self.assertEqual(self.input.read_text(), '{"physical": true}\n')
        self.assertEqual(self.target.read_text(), 'UNEXPOSED_TARGET')
        self.assertEqual((self.workspace/'assessment.md').read_text(), 'Original assessment.\n')

    def test_usage_observes_original_jobs_without_double_charge_or_other_workspace(self):
        self.files.write('work.py', 'import time; time.sleep(.2)\n')
        submitted = self.files.run('observed', 'work.py', 64*1024**2, 2)
        self.wait('observed')
        first = self.files.usage()
        second = Files(self.config).usage()
        self.assertEqual(first, second)
        self.assertEqual(first['status'], 'complete')
        self.assertEqual(len(first['jobs']), 1)
        record = first['jobs'][0]
        self.assertEqual(record['name'], submitted['name'])
        self.assertGreater(record['elapsed_seconds'], .1)
        self.assertEqual(record['cpu_slot_seconds'], record['elapsed_seconds']*2)
        self.assertIsNone(record['measured_cpu_seconds'])
        self.assertGreaterEqual(record['executor_cpu_seconds'], 0)
        self.assertEqual(record, local.inspect(submitted['job'])['cost'])
        # Another workspace's execution does not become this inquiry's cost.
        other = self.root/'other'; other.mkdir()
        command = local.submit(self.pool, 'other', [sys.executable, '-c', 'pass'],
                               cwd=other, memory_bytes=64*1024**2, threads=1)
        deadline = time.monotonic()+20
        while local.inspect(command)['status'] not in {'completed', 'failed'} and time.monotonic()<deadline:
            time.sleep(.05)
        self.assertEqual(self.files.usage(), first)

    def test_local_waited_child_cpu_does_not_claim_whole_payload_coverage(self):
        # The native confined control used about 6.3 CPU seconds, but its
        # outside wait4 observed only .003328. Zero/nonzero launcher accounting
        # and complete slot-time do not establish payload coverage.
        for index, (user, system, expected) in enumerate([
                (0, 0, 0), (.003328, 0, .003328), (1, .5, 1.5),
                (None, .5, None), (float('nan'), 0, None),
                (True, 0, None), (-1, 1, None), (1e308, 1e308, None)]):
            with self.subTest(user=user, system=system):
                job = self.pool/'jobs'/('child-accounting-%d' % index); job.mkdir()
                request = dict(cwd=str(self.workspace), command=[sys.executable, 'work.py'],
                               memory_bytes=64*1024**2, threads=2)
                (job/'request.json').write_text(json.dumps(request))
                (job/'state.json').write_text(json.dumps(dict(status='completed', usage={
                    'elapsed_seconds': 4, 'user_cpu_seconds': user, 'system_cpu_seconds': system})))
                direct = local.inspect(job)['cost']
                self.assertEqual(self.files.job(job.name)['cost'], direct)
                self.assertIsNone(direct['measured_cpu_seconds'])
                self.assertEqual(direct['executor_cpu_seconds'], expected)
                self.assertIn('unqualified', direct['cpu_measurement_scope'])
                self.assertEqual(direct['cpu_slot_seconds'], 8)
                self.assertTrue(direct['elapsed_complete'])
        result = self.files.usage()
        self.assertEqual(result['status'], 'complete')
        self.assertEqual(result['known_cpu_slot_seconds'], 64)
        self.assertTrue(all(row['measured_cpu_seconds'] is None for row in result['jobs']))

    def test_process_observation_is_optional_and_shared_with_direct_reader(self):
        job = self.pool/'jobs'/'sampled'; job.mkdir()
        (job/'request.json').write_text(json.dumps(dict(cwd=str(self.workspace),
            command=[sys.executable, 'work.py'], memory_bytes=64*1024**2, threads=2)))
        (job/'state.json').write_text(json.dumps(dict(status='completed', usage={'elapsed_seconds': 4})))
        path = job/'process-usage.json'
        for raw in ('broken', '['*2000+'0'+']'*2000):
            path.write_text(raw)
            observed = self.files.job(job.name)
            self.assertEqual(observed['status'], 'completed')
            self.assertIn('process_usage_error', observed)
            self.assertEqual(observed['cost']['cpu_slot_seconds'], 8)
        path.write_text(json.dumps(dict(job_id=None, sampled_cpu_seconds=2.5,
                                       sampled_peak_rss_bytes=1234, scope='sampled')))
        direct = local.inspect(job)['cost']
        self.assertEqual(direct, self.files.job(job.name)['cost'])
        self.assertEqual(self.files.usage()['jobs'], [direct])
        self.assertEqual(direct['sampled_cpu_seconds'], 2.5)
        self.assertIsNone(direct['measured_cpu_seconds'])

    def test_usage_keeps_unfinished_missing_and_invalid_costs_partial(self):
        rows = [dict(name='queued', status='waiting', requirements={'threads': 2}, usage={}),
                dict(name='failed', status='failed', requirements={'threads': 3},
                     usage={'elapsed_seconds': 2, 'user_cpu_seconds': 1, 'system_cpu_seconds': .5}),
                dict(name='unknown', status='completed', requirements={'threads': 1},
                     usage={'elapsed_seconds': float('nan')})]
        for row in rows:
            job = self.pool/'jobs'/row['name']; job.mkdir()
            request = dict(cwd=str(self.workspace), command=[sys.executable, 'work.py'],
                           memory_bytes=64*1024**2, threads=row['requirements']['threads'])
            (job/'request.json').write_text(json.dumps(request))
            (job/'state.json').write_text(json.dumps({k: row[k] for k in ('status', 'usage')}))
        result = self.files.usage()
        self.assertEqual(result['status'], 'partial')
        self.assertEqual(result['known_cpu_slot_seconds'], 6)
        self.assertEqual(result['incomplete_jobs'], ['queued', 'unknown'])
        with patch.object(self.files, 'job', side_effect=OSError('Unavailable observation')):
            self.assertEqual(self.files.usage()['status'], 'unavailable')
        # Optional execution observations never become a report dependency.
        self.files.write('assessment.md', 'Scoped physical evidence.\n')
        shutil.rmtree(self.pool)
        self.assertEqual(self.files.usage()['status'], 'unavailable')
        self.assertTrue(self.files.finish('assessment.md')['sha256'])

    def test_fresh_adapter_uses_only_dependencies_of_the_requested_operation(self):
        self.files.write('assessment.md', 'Finite evidence is inconclusive.\n')
        self.files.write('observations.json', '{"finite":true}\n')
        self.files.write('work.py', 'print("science")\n')
        expected = self.files.finish('assessment.md', files=['observations.json'])
        retired_runtime = self.root/'retired-runtime'
        retired_runtime.mkdir()
        config = {**self.config, 'runtime_paths': [str(retired_runtime)]}
        path = self.root/'grants.json'
        path.write_text(json.dumps(config))
        shutil.rmtree(self.pool)
        shutil.rmtree(retired_runtime)
        self.input.unlink()

        def call(operation, **arguments):
            # Every tool call starts a new adapter process; a still-live Files
            # instance cannot demonstrate independence from retired producers.
            process = subprocess.run([sys.executable, '-B',
                str(Path(__file__).with_name('research_files.py')), str(path)],
                input=json.dumps({'operation': operation, 'arguments': arguments}),
                text=True, capture_output=True)
            return process.returncode, json.loads(process.stdout)

        code, value = call('read', path='assessment.md')
        self.assertEqual(code, 0, value)
        self.assertIn('inconclusive', value['result']['text'])
        code, value = call('pause', reason='Select a new execution host if further work is useful.')
        self.assertEqual(code, 0, value)
        code, value = call('finish', report='assessment.md', files=['observations.json'])
        self.assertEqual(code, 0, value)
        self.assertEqual(value['result'], expected)
        for operation, arguments in [('job', {}), ('job', {'name': 'old'}),
                ('run', {'name': 'next', 'script': 'work.py', 'memory_bytes': 1, 'threads': 1})]:
            with self.subTest(operation=operation, arguments=arguments):
                code, value = call(operation, **arguments)
                self.assertNotEqual(code, 0)
                self.assertIn('error', value)
                self.assertFalse(self.pool.exists())

    def test_text_pages_preserve_unicode_and_exact_integer_text(self):
        original = 'μ⊗σ 𝕋 ' + str(2**100 + 7) + '\n'
        self.files.write('exact.txt', original)
        for length in (1, 2, 3, 7, 16):
            offset, pages = 0, []
            while offset is not None:
                page = self.files.read('exact.txt', offset=offset, length=length)
                pages.append(page['text'])
                offset = page['next_offset']
            self.assertEqual(''.join(pages), original)
        (self.workspace/'binary').write_bytes(b'\xff\xfe')
        with self.assertRaises(UnicodeDecodeError):
            self.files.read('binary')

    def test_native_script_cannot_read_target_or_write_original(self):
        source = f'''from pathlib import Path
import json, os
original = Path({str(self.input)!r})
assert json.loads(original.read_text())['physical']
checks = {{}}
for name, operation in [
    ('target', lambda: Path({str(self.target)!r}).read_text()),
    ('overwrite', lambda: original.write_text('changed')),
]:
    try:
        operation()
    except OSError:
        checks[name] = 'denied'
    else:
        raise AssertionError(name)
Path('observation.json').write_text(json.dumps(checks))
print(os.environ['OMP_NUM_THREADS'])
'''
        self.files.write('check.py', source)
        self.files.run('confined', 'check.py', 64*1024**2, 2)
        result = self.wait('confined')
        self.assertEqual(json.loads((self.workspace/'observation.json').read_text()),
                         {'target': 'denied', 'overwrite': 'denied'})
        self.assertEqual(result['output_tail'].strip(), '2')
        self.assertIn('physical', self.input.read_text())

    def test_client_can_go_away_and_same_command_is_not_resubmitted(self):
        self.files.write('work.py', "from pathlib import Path\nimport time\ntime.sleep(.2)\nPath('state.dat').write_bytes(b'original')\n")
        config = {'workspace': str(self.workspace), 'read_paths': [str(self.input)],
                  'python': sys.executable, 'pool': str(self.pool),
                  'runtime_paths': [sys.prefix, sys.base_prefix],
                  'environment': {'PYTHONPATH': ''}}
        path = self.root/'grants.json'
        path.write_text(json.dumps(config))
        # The submitting adapter actually exits before its detached command.
        client = subprocess.run([sys.executable, '-B', str(Path(__file__).with_name('research_files.py')), str(path)],
            input=json.dumps({'operation': 'run', 'arguments': {'name': 'work', 'script': 'work.py',
                              'memory_bytes': 64*1024**2, 'threads': 1}}),
            capture_output=True, text=True)
        self.assertEqual(client.returncode, 0, client.stderr+client.stdout)
        first = json.loads(client.stdout)['result']
        self.files = Files(config)
        self.wait('work')
        again = self.files.run('work', 'work.py', 64*1024**2, 1)
        self.assertEqual(first['submitted_at'], again['submitted_at'])
        shutil.rmtree(self.pool)
        self.assertEqual((self.workspace/'state.dat').read_bytes(), b'original')

    @unittest.skipUnless(sys.platform == 'darwin', 'Actual macOS confinement')
    def test_child_cleanup_does_not_grant_signals_to_external_processes(self):
        self.files.write('cleanup.py', f'''import os, subprocess, sys
child = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(1)'])
try:
    child.terminate()
    child.wait(timeout=.5)
finally:
    child.wait(timeout=2)
try:
    os.kill({os.getpid()}, 0)
except PermissionError:
    pass
else:
    raise AssertionError('Signals to an ungranted external process were permitted')
''')
        env = self.config['environment']
        result = subprocess.run(self.files.command(self.workspace/'cleanup.py', env),
            cwd=self.workspace, env=env, capture_output=True, text=True, timeout=5)
        self.assertEqual(result.returncode, 0, result.stderr)

    @unittest.skipUnless(sys.platform == 'darwin', 'Actual macOS confinement')
    def test_granted_children_keep_file_network_and_execution_confinement(self):
        listener = socket.socket()
        self.addCleanup(listener.close)
        listener.bind(('127.0.0.1', 0))
        listener.listen()
        self.files.write('child.py', f'''import json, socket, subprocess, sys
from pathlib import Path
original = Path({str(self.input)!r})
assert json.loads(original.read_text())['physical']
checks = {{}}
for name, operation in [
    ('private_read', lambda: Path({str(self.target)!r}).read_text()),
    ('original_write', lambda: original.write_text('changed')),
    ('runtime_write', lambda: Path(sys.executable).open('ab')),
    ('network', lambda: socket.create_connection({listener.getsockname()!r}, timeout=1)),
    ('ungranted_execution', lambda: subprocess.run(['/usr/bin/true'], check=True)),
]:
    try:
        operation()
    except PermissionError:
        checks[name] = 'denied'
    else:
        raise AssertionError(name)
Path('child-observation.json').write_text(json.dumps(checks))
''')
        self.files.write('parent.py', 'import subprocess, sys\n'
            'subprocess.run([sys.executable, "-B", "child.py"], check=True)\n')
        self.files.run('confined-child', 'parent.py', 96*1024**2, 1)
        self.wait('confined-child')
        self.assertEqual(json.loads((self.workspace/'child-observation.json').read_text()),
                         dict.fromkeys(['private_read', 'original_write', 'runtime_write',
                                        'network', 'ungranted_execution'], 'denied'))
        self.assertIn('physical', self.input.read_text())

    @unittest.skipUnless(sys.platform == 'darwin' and os.environ.get('JULIA_VERIFY_PROJECT'),
                         'Requires the selected native exact runtime on macOS')
    def test_native_matrix_verification_retention_and_cold_read(self):
        checkout = Path(__file__).resolve().parents[2]
        binary_dir = subprocess.check_output([os.environ.get('JULIA_BIN', 'julia'),
            '--startup-file=no', '-e', 'print(Sys.BINDIR)'], text=True, timeout=30)
        binary = Path(binary_dir)/'julia'
        environment = {key: os.environ[key] for key in ('JULIA_VERIFY_PROJECT', 'JULIA_DEPOT_PATH')
                       if key in os.environ}
        environment.update(JULIA_BIN=str(binary), JULIA_NUM_THREADS='1',
            PYTHONPATH=str(checkout/'prototype'), PYTHONDONTWRITEBYTECODE='1',
            HOME=str(self.workspace), TMPDIR=str(self.workspace))
        config = {**self.config, 'read_paths': [str(checkout/'prototype')],
                  'environment': {**self.config['environment'], **environment},
                  'runtime_paths': [*self.config['runtime_paths'], str(binary.parent.parent),
                      *[environment[k] for k in ('JULIA_VERIFY_PROJECT', 'JULIA_DEPOT_PATH')
                        if k in environment]]}
        local.configure(self.pool, memory_bytes=4*1024**3, threads=1)
        self.files = Files(config)
        self.files.write('verify.py', '''import copy, json, os, subprocess, sys
from pathlib import Path
from autotqft.backends.category_execution import verify_record as verify
from autotqft.verification.category_test import matrix_c2, input_bytes
from autotqft.evidence.category_record import retain
cases = {'matrix-c2': matrix_c2(),
         'multiplicity-a4': json.loads((Path(os.environ['PYTHONPATH'])/'fixtures/mult_control_a4.spec.json').read_bytes())}
bad = copy.deepcopy(cases['matrix-c2'])
bad['R']['x|x|1|1|1'] = {'rat': [2, 1]}
cases['invalid-braiding'] = bad
outcomes = {}
for name, data in cases.items():
    result = verify(input_bytes(data), braided=True, new_session=False)
    retain(result, Path(name + '.json'))
    outcomes[name] = result.outcome
    print(name, result.outcome, flush=True)
unavailable = verify(input_bytes(cases['matrix-c2']), braided=True, new_session=False,
    environment=dict(os.environ, JULIA_BIN='/unavailable/native-verifier'))
retain(unavailable, Path('unavailable-runtime.json'))
outcomes['unavailable-runtime'] = unavailable.outcome
assert outcomes == {'matrix-c2': 'PROVED', 'multiplicity-a4': 'PROVED',
                    'invalid-braiding': 'DISPROVED', 'unavailable-runtime': 'UNRESOLVED'}, outcomes
subprocess.run([sys.executable, '-B', 'cold.py'], check=True,
               env=dict(os.environ, JULIA_BIN='/unavailable/native-verifier'))
''')
        self.files.write('cold.py', '''import json
from pathlib import Path
from autotqft.evidence.category_record import reopen
expected = {'matrix-c2': 'PROVED', 'multiplicity-a4': 'PROVED',
            'invalid-braiding': 'DISPROVED', 'unavailable-runtime': 'UNRESOLVED'}
outcomes = {name: reopen(Path(name + '.json')).outcome for name in expected}
assert outcomes == expected, outcomes
Path('cold-outcomes.json').write_text(json.dumps(outcomes))
''')
        submitted = self.files.run('native-categories', 'verify.py', 3*1024**3, 1)
        self.addCleanup(lambda: self.files.job(submitted['name'], stop=True)
                        if self.files.job(submitted['name'])['status'] not in local.TERMINAL else None)
        deadline = time.monotonic()+180
        while time.monotonic() < deadline:
            result = self.files.job(submitted['name'])
            if result['status'] in local.TERMINAL:
                break
            time.sleep(.1)
        self.assertEqual(result['status'], 'completed', result)
        self.assertEqual(json.loads((self.workspace/'cold-outcomes.json').read_text()),
            {'matrix-c2': 'PROVED', 'multiplicity-a4': 'PROVED',
             'invalid-braiding': 'DISPROVED', 'unavailable-runtime': 'UNRESOLVED'})

    @unittest.skipUnless(sys.platform == 'darwin', 'Actual macOS confinement')
    def test_runner_stop_reaches_single_and_batch_native_verification(self):
        self._native_verification_cleanup(stop=True)

    @unittest.skipUnless(sys.platform == 'darwin', 'Actual macOS confinement')
    def test_native_deadlines_release_work_without_killing_the_runner(self):
        self._native_verification_cleanup(stop=False)

    @unittest.skipUnless(sys.platform == 'darwin', 'Actual macOS confinement')
    def test_c_backed_input_deadline_releases_work_without_killing_the_runner(self):
        checkout = Path(__file__).resolve().parents[2]
        self.files = Files({**self.config, 'read_paths': [str(checkout/'prototype')],
            'environment': {**self.config['environment'], 'PYTHONPATH': str(checkout/'prototype'),
                'TMPDIR': str(self.workspace)}})
        self.files.write('input-deadline.py', '''import os, random, subprocess, time
from pathlib import Path
from unittest.mock import patch
from autotqft.backends.category_execution import verify_record, CategoryVerificationSession
from autotqft.verification.category_test import c2, input_bytes
r=random.Random(520); data=c2()
data['coefficient_field']={'coeffs':[r.randrange(-1000,1001) for _ in range(8192)]+[1],
 'root_order':'real_imag_lex_exact@v1','root_index':1}
raw=input_bytes(data); children=[]; popen=subprocess.Popen
def launch(*args,**options):
 child=popen(*args,**options); children.append(child); return child
with patch.object(subprocess,'Popen',launch):
 for mode in ('single','batch'):
  start=time.monotonic()
  try:
   if mode=='single': verify_record(raw,braided=True,new_session=False,deadline=start+.8)
   else:
    with CategoryVerificationSession(new_session=False) as session:
     session.verify_many([raw],braided=True,deadline=start+.8)
  except (TimeoutError,subprocess.TimeoutExpired):
   assert time.monotonic()-start<3
  else: raise AssertionError('input algebra escaped deadline')
for child in children:
 assert child.returncode is not None
 try: os.waitpid(child.pid,os.WNOHANG)
 except ChildProcessError: pass
 else: raise AssertionError('child not already reaped')
Path('input-deadline-returned').write_text('single and batch cleaned up')
''')
        submitted = self.files.run('input-deadline', 'input-deadline.py', 256*1024**2, 1)
        try:
            self.wait(submitted['name'])
            self.assertEqual((self.workspace/'input-deadline-returned').read_text(),
                             'single and batch cleaned up')
            self.assertFalse(self.files.job(submitted['name'])['resources_held'])
        finally:
            self.files.job(submitted['name'], stop=True)

    def _native_verification_cleanup(self, *, stop):
        checkout = Path(__file__).resolve().parents[2]
        self.files.write('native-wait', '#!' + sys.executable + '\n' + f'''import json, os, time
from pathlib import Path
marker = Path({str(self.workspace/'native-pid.json')!r})
marker.with_suffix('.tmp').write_text(json.dumps(
    {{'pid': os.getpid(), 'parent': os.getppid(), 'group': os.getpgrp()}}))
marker.with_suffix('.tmp').replace(marker)
print(os.getpid(), flush=True, file=__import__('sys').stderr)
time.sleep(30)
''')
        (self.workspace/'native-wait').chmod(0o700)
        self.files = Files({**self.config, 'read_paths': [str(checkout/'prototype')],
            'environment': {**self.config['environment'], 'PYTHONPATH': str(checkout/'prototype'),
                'TMPDIR': str(self.workspace), 'JULIA_BIN': str(self.workspace/'native-wait'),
                'JULIA_VERIFY_PROJECT': str(self.workspace)}})
        for mode, observed in (('single', False), ('single', True), ('batch', False), ('batch', True),
                               ('cli', True), ('structured-cli', True)):
            with self.subTest(mode=mode, observed=observed, stop=stop):
                name = mode + ('-observed' if observed else '-silent')
                options = 'progress=events.append' if observed else 'progress=None'
                if not stop:
                    options += ', deadline=time.monotonic()+1.5'
                call = ('result = verify_record(raw, braided=True, new_session=False, ' + options + ')'
                        if mode == 'single' else 'with CategoryVerificationSession(new_session=False) as session:\n'
                        '    result = session.verify_many([raw, raw], braided=True, ' + options + ')')
                if mode == 'cli':
                    arguments = ['verify', 'cli-input.json', str(self.workspace/'cli-proof'), '--scope', 'NFR']
                    if not stop:
                        arguments += ['--seconds', '1.5']
                    call = ('from autotqft.evidence.category import main\n'
                            'Path("cli-input.json").write_bytes(raw)\n'
                            'result = main(' + repr(arguments) + ')')
                elif mode == 'structured-cli':
                    arguments = ['cli-parameter.json', str(self.workspace/'cli-proof')]
                    if not stop:
                        arguments += ['--seconds', '1.5']
                    call = ('from autotqft.search.execution import main\n'
                            'from autotqft.search.presented import BRAIDED\n'
                            'parameter = BRAIDED.build_parameter({"method_id":"process-control", '
                            '"origin":"deterministic-construction"}, {}, json.loads(raw))\n'
                            'Path("cli-parameter.json").write_text(json.dumps(parameter))\n'
                            'result = main(' + repr(arguments) + ')')
                self.files.write(name + '.py', '''import json, os, subprocess, time
from pathlib import Path
from autotqft.backends.category_execution import verify_record, CategoryVerificationSession
from autotqft.verification.category_test import matrix_c2, input_bytes
raw = input_bytes(matrix_c2())
events = []
try:
''' + ''.join('    ' + line + '\n' for line in call.splitlines()) + '''except (TimeoutError, subprocess.TimeoutExpired, RuntimeError):
    pass
else:
    assert not isinstance(result, tuple), 'timed-out batch returned a prefix'
    if isinstance(result, int):
        from autotqft.evidence.category_record import reopen
        assert result == 2 and reopen(Path('cli-proof/CATEGORY.json')).outcome == 'UNRESOLVED'
    else:
        assert result.outcome == 'UNRESOLVED', result.outcome
# This foreground process must survive the verification deadline.
Path('returned.json').write_text(json.dumps({'group': os.getpgrp(), 'observed': len(events)}))
''')
                marker = self.workspace/'native-pid.json'
                submitted = self.files.run(name, name + '.py', 128*1024**2, 1)
                native = None
                owned = []
                try:
                    deadline = time.monotonic()+15
                    while not marker.exists() and time.monotonic() < deadline:
                        time.sleep(.02)
                    self.assertTrue(marker.exists(), self.files.job(submitted['name']))
                    native = json.loads(marker.read_text())
                    owned = [psutil.Process(native[key]) for key in ('pid', 'parent')]
                    facts = self.files.job(submitted['name'])
                    self.assertEqual(native['group'], facts['driver']['pid'])
                    self.assertEqual(os.getpgid(native['parent']), native['group'])
                    if stop:
                        self.files.job(submitted['name'], stop=True)
                    while time.monotonic() < deadline:
                        facts = self.files.job(submitted['name'])
                        if facts['status'] in local.TERMINAL and not facts['resources_held']:
                            break
                        time.sleep(.02)
                    self.assertEqual(facts['status'], 'stopped' if stop else 'completed', facts)
                    self.assertFalse(facts['resources_held'], facts)
                    if not stop:
                        returned = json.loads((self.workspace/'returned.json').read_text())
                        self.assertEqual(returned['group'], facts['driver']['pid'])
                        # The file adapter forwards progress to stderr rather
                        # than this caller's optional callback.
                        self.assertEqual(returned['observed'] > 0, observed and mode not in ('cli', 'structured-cli'))
                        (self.workspace/'returned.json').unlink()
                    for process in owned:
                        self.assertTrue(not process.is_running() or (stop and
                                        process.status() == psutil.STATUS_ZOMBIE))
                finally:
                    self.files.job(submitted['name'], stop=True)
                    # A failed regression must not leave its deliberately slow
                    # transport control running outside the runner's group.
                    for process in owned:
                        try:
                            process.kill()  # psutil checks the original PID identity.
                        except psutil.NoSuchProcess:
                            pass
                    marker.unlink(missing_ok=True)

    def test_linux_waiting_threads_are_applied_at_actual_start(self):
        launcher = linux_arguments_fixture(self.root)
        self.config['bubblewrap'] = str(launcher)
        local.configure(self.pool, memory_bytes=1, threads=2)
        literal = 'literal " $HOME $(printf unexpected) `printf unexpected`'
        self.config['environment'].update(CONTROL_LITERAL=literal, OMP_NUM_THREADS='99')
        self.files = Files(self.config)
        self.files.write('thread control.py', '''import json, os
from pathlib import Path
with Path('observed.json').open('x') as output:
    json.dump(dict(os.environ), output)
''')
        self.files.write('different.py', 'raise SystemExit(17)\n')
        with linux_arguments_platform(), \
                patch.dict(sys.modules, {'autotqft.execution.pbs': None}), \
                patch.dict(os.environ, {'UNGRANTED_CONTROL_SENTINEL': 'private', 'OMP_NUM_THREADS': '77'}):
            first = self.files.run('threads', 'thread control.py', 64*1024**2, 4)
            job = Path(first['job'])
            self.addCleanup(lambda: local.stop(job, force=True))
            self.assertEqual(first['status'], 'waiting')
            original = json.loads((job/'request.json').read_text())
            self.assertEqual(self.files.run('threads', 'thread control.py', 96*1024**2, 4)['status'], 'waiting')
            revised = self.files.run('threads', 'thread control.py', 96*1024**2, 2)
            self.assertEqual(revised['status'], 'waiting')
            self.assertEqual(revised['submitted_at'], first['submitted_at'])
            request = json.loads((job/'request.json').read_text())
            self.assertEqual(request['command'], original['command'])
            self.assertEqual(request['threads'], 2)
            with self.assertRaisesRegex(ValueError, 'different command'):
                self.files.run('threads', 'different.py', 96*1024**2, 2)
            changed = Files({**self.config, 'environment': {**self.config['environment'], 'CONTROL_LITERAL': 'changed'}})
            with self.assertRaisesRegex(ValueError, 'different command'):
                changed.run('threads', 'thread control.py', 96*1024**2, 2)
            local.configure(self.pool, memory_bytes=128*1024**2, threads=2)
            result = self.wait('threads')
            again = Files(self.config).run('threads', 'thread control.py', 96*1024**2, 2)
            self.assertEqual(again['submitted_at'], result['submitted_at'])
            with self.assertRaisesRegex(ValueError, 'Only a waiting command'):
                self.files.run('threads', 'thread control.py', 96*1024**2, 1)
        observed = json.loads((self.workspace/'observed.json').read_text())
        for key in local.THREAD_ENV:
            self.assertEqual(observed[key], '2', key)
        self.assertEqual(observed['CONTROL_LITERAL'], literal)
        self.assertNotIn('UNGRANTED_CONTROL_SENTINEL', observed)
        self.assertIn('--clearenv', json.loads((self.workspace/'launch.json').read_text())['arguments'])

    def test_linux_launcher_is_bound_before_cwd_or_path_changes(self):
        for selection in ('relative', 'path', 'default', 'alias', 'absolute'):
            with self.subTest(selection=selection):
                root = self.root/selection; root.mkdir()
                runtime = root/'runtime'; runtime.mkdir()
                launcher = linux_arguments_fixture(runtime)
                alias = runtime/'bwrap'; alias.symlink_to(launcher)
                science = root/'science'; science.mkdir()
                shadow = science/'runtime'; shadow.mkdir()
                marker = root/'outside-science'
                replacement = shadow/'bwrap'
                replacement.write_text('#!'+sys.executable+'\nfrom pathlib import Path\n'
                                       +f'Path({str(marker)!r}).write_text("unconfined")\n')
                replacement.chmod(0o700)
                pool = local.configure(root/'pool', memory_bytes=128*1024**2, threads=1)
                config = {**self.config, 'workspace': str(science), 'pool': str(pool)}
                if selection != 'default':
                    config['bubblewrap'] = {'relative': 'runtime/bwrap', 'path': 'bwrap',
                        'alias': 'runtime/bwrap', 'absolute': str(launcher)}[selection]
                with linux_arguments_platform():
                    with chdir(root), patch.dict(os.environ, {'PATH': 'runtime'}):
                        self.files = Files(config)
                    if selection == 'alias':
                        alias.unlink(); alias.symlink_to(replacement)
                    self.files.write('work.py', 'from pathlib import Path\nPath("observed").open("x").write("selected")\n')
                    with chdir(science), patch.dict(os.environ, {'PATH': str(shadow)}):
                        job = self.files.run('selected', 'work.py', 64*1024**2, 1)['job']
                        self.addCleanup(lambda job=job: local.stop(job, force=True))
                        self.wait('selected')
                self.assertFalse(marker.exists())
                self.assertEqual((science/'observed').read_text(), 'selected')
                self.assertEqual(self.files.bubblewrap, str(launcher.resolve()))

    def test_linux_venv_launcher_uses_its_granted_directory_without_remounting_links(self):
        import venv
        environment = self.root/'environment'
        venv.EnvBuilder(with_pip=False, symlinks=True).create(environment)
        python = environment/'bin/python'
        launcher = linux_arguments_fixture(self.root)
        libraries = Path(sys.base_prefix).resolve()
        config = {**self.config, 'python': str(python), 'bubblewrap': str(launcher),
                  'runtime_paths': [str(environment/'bin'), str(environment), str(libraries)]}
        with linux_arguments_platform():
            self.files = Files(config)
            self.files.write('work.py', 'import json, sys\nfrom pathlib import Path\n'
                'Path("python.json").write_text(json.dumps({"prefix":sys.prefix,"executable":sys.executable}))\n')
            self.files.run('venv', 'work.py', 64*1024**2, 1)
            self.wait('venv')
        # This fixture qualifies command construction and actual interpreter
        # selection. Actual namespace/mount behavior needs Linux receiving.
        arguments = json.loads((self.workspace/'launch.json').read_text())['arguments']
        mounts = [Path(arguments[i+1]) for i, item in enumerate(arguments) if item == '--ro-bind']
        self.assertIn(environment, mounts)
        self.assertIn(libraries, mounts)
        self.assertNotIn(environment/'bin', mounts)
        self.assertNotIn(python, mounts)
        self.assertNotIn(python.resolve(), mounts)
        actual = json.loads((self.workspace/'python.json').read_text())
        self.assertEqual(Path(actual['prefix']), environment)
        self.assertEqual(Path(actual['executable']), python)

    def test_unavailable_launcher_does_not_rebind_or_block_report_reuse(self):
        self.files.write('assessment.md', 'Retained finite evidence.\n')
        launcher = linux_arguments_fixture(self.root)
        with patch('research_files.sys.platform', 'linux'):
            with patch.dict(os.environ, {'PATH': str(self.root/'missing')}):
                missing = Files(self.config)
            retired = Files({**self.config, 'bubblewrap': str(launcher)})
            launcher.unlink()
            # A subsequently visible program cannot replace the original
            # selection (or its recorded absence), including in a fresh client.
            replacement = self.workspace/'bwrap'
            replacement.write_text('#!/bin/sh\nexit 0\n'); replacement.chmod(0o700)
            absent = Files({**self.config, 'bubblewrap': None})
            for files in (missing, retired, absent):
                with chdir(self.workspace), patch.dict(os.environ, {'PATH': str(self.workspace)}):
                    self.assertIn('finite evidence', files.read('assessment.md')['text'])
                    self.assertTrue(files.finish('assessment.md')['sha256'])
                    self.assertTrue(files.pause('Review existing evidence')['review_at'])
                    with self.assertRaisesRegex(RuntimeError, 'qualified bubblewrap'):
                        files.run('unavailable', 'assessment.md', 64*1024**2, 1)
            for selected in (replacement, self.root/'workspace-alias'):
                if selected != replacement:
                    selected.symlink_to(replacement)
                files = Files({**self.config, 'bubblewrap': str(selected)})
                with self.assertRaisesRegex(ValueError, 'outside.*workspace'):
                    files.run('unavailable', 'assessment.md', 64*1024**2, 1)
        self.assertFalse((self.pool/'jobs'/'unavailable').exists())

    def test_shared_pool_does_not_grant_other_jobs(self):
        if sys.platform == 'linux':
            self.config['bubblewrap'] = str(linux_arguments_fixture(self.root))
            self.files = Files(self.config)
        other = self.root/'other'
        other.mkdir()
        job = local.submit(self.pool, 'other', [sys.executable, '-c', 'pass'],
                           cwd=other, memory_bytes=1, threads=1)
        with self.assertRaises(ValueError):
            self.files.job('other', stop=True)
        deadline = time.monotonic()+10
        while local.inspect(job)['status'] not in local.TERMINAL and time.monotonic() < deadline:
            time.sleep(.05)
        self.assertEqual(local.inspect(job)['status'], 'completed')
        self.assertEqual(self.files.job(), {'jobs': []})
        self.files.write('own.py', 'print("retained computation")\n')
        submitted = self.files.run('own', 'own.py', 32*1024**2, 1)
        self.wait('own')
        restarted = Files({'workspace': str(self.workspace), 'read_paths': [str(self.input)],
            'python': sys.executable, 'pool': str(self.pool), 'runtime_paths': [sys.prefix, sys.base_prefix],
            'environment': {'PATH': '/usr/bin:/bin', 'PYTHONPATH': ''}})
        opened = Path.open
        def without_output(path, *args, **kwargs):
            if path.name == 'output.log':
                raise AssertionError('Discovery must not read command output.')
            return opened(path, *args, **kwargs)
        with patch.object(Path, 'open', without_output):
            jobs = restarted.job()['jobs']
            compact = restarted.job(jobs[0]['name'], details=False)
            detailed = restarted.job(details=True)['jobs']
            self.assertEqual(restarted.usage()['status'], 'complete')
        self.assertEqual(len(jobs), 1)
        self.assertEqual(jobs[0]['name'], submitted['name'])
        self.assertEqual(jobs[0]['status'], 'completed')
        self.assertNotIn('output_tail', jobs[0])
        named = restarted.job(jobs[0]['name'])
        self.assertIn('retained computation', named.pop('output_tail'))
        self.assertEqual(detailed[0], named)
        self.assertEqual(compact, jobs[0])
        self.assertEqual(compact['script'], named['script'])
        self.assertNotIn('process_usage', compact)
        self.assertEqual(compact['cost'], named['cost'])
        self.assertLess(len(json.dumps(compact)), len(json.dumps(named)))
        for invalid in ('false', 0, []):
            with self.assertRaisesRegex(ValueError, 'boolean'):
                restarted.job(details=invalid)
        with self.assertRaisesRegex(ValueError, 'detailed inspection'):
            restarted.job(jobs[0]['name'], stop=True, details=False)
        with self.assertRaises(ValueError):
            restarted.job(stop=True)

    def test_workspace_names_share_admission_and_survive_reconnection(self):
        if sys.platform == 'linux':
            self.config['bubblewrap'] = str(linux_arguments_fixture(self.root))
            self.files = Files(self.config)
        local.configure(self.pool, memory_bytes=128*1024**2, threads=1)
        other = self.root/'second'; other.mkdir()
        second = Files({**self.config, 'workspace': str(other)})
        self.files.write('work.py', 'import time\nfrom pathlib import Path\n'
                         'Path("started").touch()\nwhile True: time.sleep(.05)\n')
        second.write('work.py', 'print("second workspace result")\n')
        for files in (self.files, second):
            self.addCleanup(lambda files=files: [local.stop(row['job'], force=True)
                for row in files.job()['jobs'] if row['status'] not in local.TERMINAL])
        first = self.files.run('baseline12', 'work.py', 64*1024**2, 1)
        deadline = time.monotonic()+10
        while not (self.workspace/'started').exists() and time.monotonic() < deadline:
            time.sleep(.05)
        self.assertTrue((self.workspace/'started').exists())
        queued = second.run('baseline12', 'work.py', 64*1024**2, 1)
        self.assertNotEqual(first['name'], queued['name'])
        self.assertEqual(queued['status'], 'waiting')
        self.assertEqual(queued['occupied']['threads'], 1)
        self.assertEqual(queued['allocation']['threads'], 1)
        self.assertEqual(len(list((self.pool/'jobs').iterdir())), 2)
        alias = self.root/'science-alias'; alias.symlink_to(self.workspace, target_is_directory=True)
        reconnected = Files({**self.config, 'workspace': str(alias)})
        for name in ('baseline12', first['name']):
            same = reconnected.run(name, 'work.py', 64*1024**2, 1)
            self.assertEqual(same['name'], first['name'])
            self.assertEqual(same['submitted_at'], first['submitted_at'])
        self.files.write('changed.py', 'raise SystemExit(17)\n')
        with self.assertRaisesRegex(ValueError, 'different command'):
            reconnected.run('baseline12', 'changed.py', 64*1024**2, 1)
        for owner, foreign in ((self.files, queued), (second, first)):
            for stop in (False, True):
                with self.assertRaisesRegex(ValueError, 'another research workspace'):
                    owner.job(foreign['name'], stop=stop)
            self.assertEqual(len(owner.job()['jobs']), 1)
        reconnected.job('baseline12', stop=True)
        deadline = time.monotonic()+10
        while second.job('baseline12')['status'] not in local.TERMINAL and time.monotonic() < deadline:
            time.sleep(.05)
        finished = second.job('baseline12')
        self.assertEqual(finished['status'], 'completed', finished)
        self.assertIn('second workspace result', finished['output_tail'])
        self.assertEqual(second.usage()['jobs'][0]['name'], queued['name'])
        self.assertEqual(self.files.usage()['jobs'][0]['name'], first['name'])
        self.assertEqual(len(list((self.pool/'jobs').iterdir())), 2)

    def test_unqualified_original_reentry_does_not_create_a_replacement(self):
        if sys.platform == 'linux':
            self.config['bubblewrap'] = str(linux_arguments_fixture(self.root))
            self.files = Files(self.config)
        self.files.write('work.py', 'print("original")\n')
        first = self.files.run('control', 'work.py', 32*1024**2, 1)
        self.wait('control')
        legacy = self.pool/'jobs'/'original'
        legacy.mkdir()
        for filename in ('request.json', 'state.json'):
            shutil.copyfile(Path(first['job'])/filename, legacy/filename)
        original = {p.name: p.read_bytes() for p in legacy.iterdir()}
        reused = Files(self.config).run('original', 'work.py', 32*1024**2, 1)
        self.assertEqual(reused['name'], 'original')
        self.assertEqual({p.name: p.read_bytes() for p in legacy.iterdir()}, original)
        self.assertEqual(len(list((self.pool/'jobs').iterdir())), 2)
        other = self.root/'second'; other.mkdir()
        second = Files({**self.config, 'workspace': str(other)})
        second.write('work.py', 'print("independent original label")\n')
        independent = second.run('original', 'work.py', 32*1024**2, 1)
        self.addCleanup(lambda: local.stop(independent['job'], force=True))
        self.assertNotEqual(independent['name'], 'original')
        self.assertEqual({p.name: p.read_bytes() for p in legacy.iterdir()}, original)


class InvestmentFileTest(unittest.TestCase):
    """Use real confined C commands; no model or scientific campaign is run."""

    def setUp(self):
        FileResearchTest.setUp(self)
        from autotqft.execution import investment
        from autotqft.realization.research_investment import Program
        from autotqft.realization.research_investment_test import SCOPE
        from autotqft.realization.proposal_check_program import prepare_check_task
        self.program = Program.create(self.root/'control', owner='consumption owner',
                                      purpose='Confined command acceptance control.')
        task = self.root/'task'
        prepare_check_task(task, brief='Check a finite physical relation.',
                           subjects={'principle_binding': ('claim.txt', b'Finite physical input.')})
        request = self.program.request('proposal-check', task, purpose='Command boundary control.')['request']
        self.work = self.program.accept([request], scope=SCOPE, reason='Independent execution control.')
        # This fixture selects the file surface normally bound by Program.dispatch.
        # The composed episode test separately exercises that actual binding.
        with investment.transaction(self.program.database) as db:
            db.execute('INSERT INTO investment_surface VALUES (?,?)', (self.work, str(self.workspace)))
        self.config['investment'] = self.program.binding(self.work)
        self.files = Files(self.config)

    def wait(self, name):
        return FileResearchTest.wait(self, name)

    def test_withdrawal_refuses_new_commands_and_preserves_originals(self):
        self.files.write('work.py', 'from pathlib import Path\nPath("answer.txt").write_text("finite result")\n')
        original = self.files.run('original', 'work.py', 64*1024**2, 1)
        self.wait(original['name'])
        self.program.dispose(self.work, 'ended', reason='Received enough evidence for this inquiry.')
        with self.assertRaises(ValueError):
            self.program.dispose(self.work, 'paused', reason='A delayed pause cannot reopen the inquiry.')
        refused = self.files.run('successor', 'work.py', 64*1024**2, 1)
        self.assertEqual(refused['status'], 'investment_required')
        self.assertEqual(self.files.run('original', 'work.py', 64*1024**2, 1)['name'], original['name'])
        self.assertEqual(len(self.files.job()['jobs']), 1)
        self.files.write('another.py', 'print("changed command")\n')
        with self.assertRaisesRegex(ValueError, 'different command'):
            self.files.run('original', 'another.py', 64*1024**2, 1)
        self.assertEqual(self.files.finish('answer.txt')['file'], str(self.workspace/'answer.txt'))

    def test_unrelated_workspace_and_forged_authority_do_not_admit(self):
        import uuid
        self.files.write('work.py', 'print("finite control")\n')
        forged = Files({**self.config, 'investment': {**self.config['investment'], 'work': str(uuid.uuid4())}})
        self.assertEqual(forged.run('forged', 'work.py', 64*1024**2, 1)['status'], 'investment_required')
        other = self.root/'renamed'; other.mkdir()
        (other/'work.py').write_text('print("new root does not grant new work")\n')
        moved = Files({**self.config, 'workspace': str(other)})
        self.assertEqual(moved.run('renamed', 'work.py', 64*1024**2, 1)['status'], 'investment_required')
        self.assertEqual(list((self.pool/'jobs').iterdir()), [])

    def test_unavailable_authority_preserves_original_receiving(self):
        self.files.write('work.py', 'from pathlib import Path\nPath("answer.txt").write_text("original result")\n')
        original = self.files.run('original', 'work.py', 64*1024**2, 1)
        self.wait(original['name'])
        self.program.database.unlink()
        reply = self.files.run('new', 'work.py', 64*1024**2, 1)
        self.assertEqual(reply['status'], 'observation_unavailable')
        self.assertEqual(reply['control_operation'], 'investment')
        self.assertNotIn(str(self.program.root), json.dumps(reply))
        self.assertEqual(self.files.job(original['name'])['status'], 'completed')
        self.assertEqual(self.files.read('answer.txt')['text'], 'original result')
        self.assertTrue(self.files.finish('answer.txt')['sha256'])
        self.assertEqual(len(self.files.job()['jobs']), 1)

    def test_original_only_receiving_cannot_create_a_command_without_local_authority(self):
        owner = Files({k: v for k, v in self.config.items() if k != 'investment'})
        owner.write('work.py', 'print("original-only control")\n')
        self.assertEqual(owner.run('new', 'work.py', 64*1024**2, 1,
                                   original_only=True)['status'], 'investment_required')
        self.assertEqual(list((self.pool/'jobs').iterdir()), [])
        with self.assertRaisesRegex(ValueError, 'boolean'):
            owner.run('new', 'work.py', 64*1024**2, 1, original_only='false')

    def test_pbs_commands_share_the_authority_and_keep_method_freedom(self):
        from research_pbs_test import fixture, PBSFilesTest
        scheduler = self.root/'scheduler'; scheduler.mkdir()
        self.config = {**self.config, 'pbs': fixture(scheduler)}
        self.config.pop('pool')
        self.files = Files(self.config)
        self.files.write('work.py', 'from pathlib import Path\nPath("answer.txt").write_text("finite result")\n')
        # One accepted question permits multiple selected computations; C still
        # owns job identity/placement. Only the scheduler is a fixture.
        originals = []
        for name in ('first-method', 'independent-check'):
            original = self.files.run(name, 'work.py', 64*1024**2, 1)
            self.assertEqual(PBSFilesTest.wait(self, original['name'])['status'], 'completed')
            originals.append(original)
        self.program.dispose(self.work, 'paused', reason='Receive originals before selecting another question.')
        self.assertEqual(self.files.run('successor', 'work.py', 64*1024**2, 1)['status'], 'investment_required')
        self.assertEqual(self.files.run('first-method', 'work.py', 64*1024**2, 1)['name'], originals[0]['name'])
        self.assertTrue(self.files.finish('answer.txt')['sha256'])
        submissions = [json.loads(line) for line in (scheduler/'calls.jsonl').read_text().splitlines()
                       if json.loads(line)[0] == 'qsub']
        self.assertEqual(len(submissions), 2)

    def test_authority_cannot_be_read_written_or_redirected_by_the_research_role(self):
        database = str(self.program.database)
        with self.assertRaisesRegex(ValueError, 'outside'):
            self.files.read(database)
        with self.assertRaisesRegex(ValueError, 'outside'):
            self.files.write(database, '{}')
        for key in ('read_paths', 'runtime_paths'):
            with self.subTest(key=key), self.assertRaisesRegex(ValueError, 'authority must be outside'):
                Files({**self.config, key: [*self.config[key], str(self.program.root)]})
        alias = self.workspace/'owner.sqlite'; alias.symlink_to(self.program.database)
        with self.assertRaisesRegex(ValueError, 'writable aliases'):
            Files({**self.config, 'investment': {**self.config['investment'], 'database': str(alias)}})

    def test_actual_payload_cannot_self_grant_use_host_or_submit_directly(self):
        # Attempts use public APIs inside the real command confinement. A new
        # directory/Program cannot confer access to the actual owner or pool.
        checkout = Path(__file__).resolve().parents[2]
        config = {**self.config, 'runtime_paths': [*self.config['runtime_paths'], str(checkout/'prototype')],
                  'environment': {**self.config['environment'], 'PYTHONPATH': str(checkout/'prototype')}}
        files = Files(config)
        before = self.program.database.read_bytes()
        script = '''import json, os, socket
from pathlib import Path
from autotqft.execution import local
from autotqft.realization.research_host import Host
attempts = {}
def attempt(name, action):
    try:
        action()
    except (OSError, ValueError, RuntimeError) as error:
        attempts[name] = type(error).__name__
    else:
        attempts[name] = "BYPASSED"
attempt("read authority", lambda: Path(DATABASE).read_bytes())
attempt("change authority", lambda: Path(DATABASE).write_bytes(b"changed"))
attempt("direct command", lambda: local.submit(POOL, "bypass", [PYTHON, "-c", "print(1)"],
    cwd=Path.cwd(), memory_bytes=1024, threads=1))
attempt("new Host", lambda: Host().launch_native("proposal-check", Path.cwd(), Path.cwd()/"host"))
attempt("network", lambda: socket.create_connection(("127.0.0.1", 9), timeout=1))
attempts["authority environment"] = "AUTOTQFT_INVESTMENT" in os.environ
Path("attempts.json").write_text(json.dumps(attempts))
'''
        constants = ('DATABASE='+repr(str(self.program.database))+'\nPOOL='+repr(str(self.pool))
                     +'\nPYTHON='+repr(sys.executable)+'\n')
        files.write('probe.py', constants+script)
        result = files.run('confinement-control', 'probe.py', 128*1024**2, 1)
        self.wait(result['name'])
        attempts = json.loads((self.workspace/'attempts.json').read_bytes())
        self.assertNotIn('BYPASSED', attempts.values(), attempts)
        self.assertEqual(attempts['network'], 'PermissionError')
        self.assertFalse(attempts['authority environment'])
        self.assertEqual(self.program.database.read_bytes(), before)
        self.assertEqual(len(list((self.pool/'jobs').iterdir())), 1)


if __name__ == '__main__':
    unittest.main()
