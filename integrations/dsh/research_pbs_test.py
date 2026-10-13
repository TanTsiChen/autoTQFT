"""Real confined commands with scheduler fixtures; not native site qualification."""

import json
import os
from pathlib import Path
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import unittest
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import patch

from research_files import Files
from research_files_test import linux_arguments_fixture
from autotqft.execution import pbs


def fixture(root):
    """Only the scheduler is replaced. Commands outlive the submitting client."""
    root = Path(root).resolve()
    binaries = root / 'pbs-bin'
    binaries.mkdir()
    jobs = root / 'pbs-jobs'
    jobs.mkdir()
    body = '''import json, os, signal, subprocess, sys
from pathlib import Path
root = Path(__file__).parent.parent
name = Path(sys.argv[0]).name
with (root/'calls.jsonl').open('a') as f:
    f.write(json.dumps([name, *sys.argv[1:]])+'\\n')
if name == 'qsub':
    job = Path(sys.argv[-1]).parent
    # Unique path per submission; repeat qsub would execute a second command.
    process = subprocess.Popen(['sh', sys.argv[-1]],
        env={'PATH': os.defpath, 'PBS_JOBID': '42.server.example.invalid'},
        stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        start_new_session=True)
    (job/'fixture-pid').write_text(str(process.pid))
    print('42.server.example.invalid')
elif name == 'qstat':
    print('qstat: Unknown Job Id', file=sys.stderr)
    sys.exit(153)
elif name == 'qdel':
    for path in (root/'pbs-jobs').glob('*/fixture-pid'):
        try: os.killpg(int(path.read_text()), signal.SIGTERM)
        except ProcessLookupError: pass
'''
    for name in ('qsub', 'qstat', 'qdel'):
        path = binaries / name
        path.write_text('#!' + sys.executable + '\n' + body)
        path.chmod(0o700)
    hostname = subprocess.check_output(['hostname', '-s'], text=True).strip()
    return dict(work_root=str(jobs), pbs_bin=str(binaries), compute_host=hostname,
                login_hosts=['login.example.invalid'], walltime_seconds=600)


class PBSFilesTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='autotqft-file-pbs-')
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        self.workspace = self.root / 'science'
        self.workspace.mkdir()
        self.input = self.root / 'physical.json'
        self.input.write_text('{"physical": true}')
        self.target = self.root / 'target.json'
        self.target.write_text('UNEXPOSED_TARGET')
        self.config = dict(workspace=str(self.workspace), read_paths=[str(self.input)],
            python=sys.executable, runtime_paths=[sys.prefix, sys.base_prefix],
            environment={'PATH': os.defpath, 'PYTHONPATH': ''}, pbs=fixture(self.root))
        self.files = Files(self.config)

    def wait(self, name):
        deadline = time.monotonic() + 20
        while time.monotonic() < deadline:
            result = Files(self.config).job(name)
            if result['status'] in ('completed', 'failed', 'stopped'):
                return result
            time.sleep(.04)
        self.files.job(name, stop=True)
        self.fail('Fixture command did not finish.')

    def submissions(self):
        return [json.loads(s) for s in (self.root/'calls.jsonl').read_text().splitlines()
                if json.loads(s)[0] == 'qsub']

    def test_pbs_keeps_confined_science_and_original_products(self):
        listener = socket.socket()
        self.addCleanup(listener.close)
        listener.bind(('127.0.0.1', 0))
        listener.listen()
        self.files.write('work.py', f'''from pathlib import Path
import json, os, socket
assert json.loads(Path({str(self.input)!r}).read_text())['physical']
for path in ({str(self.target)!r}, {str(self.root / 'pbs-jobs/control/request.json')!r}):
    try: Path(path).read_text()
    except (PermissionError, FileNotFoundError): pass
    else: raise AssertionError('Unexposed original was readable')
try: Path({str(self.input)!r}).write_text('changed')
except (PermissionError, OSError): pass
else: raise AssertionError('Original was writable')
assert not any(k in os.environ for k in ('OPENAI_API_KEY', 'CODEX_HOME', 'SSH_AUTH_SOCK'))
s = socket.socket()
try: s.connect(('127.0.0.1', {listener.getsockname()[1]}))
except OSError: pass
else: raise AssertionError('Unexpected network access')
Path('assessment.md').write_text('Scoped original observation.')
Path('state.dat').write_bytes(b'original state')
print(os.environ['OMP_NUM_THREADS'])
''')
        self.files.run('control', 'work.py', 64*1024**2, 1)
        result = self.wait('control')
        self.assertEqual(result['status'], 'completed', result)
        self.assertEqual(result['output_tail'].strip(), '1')
        self.assertTrue(result['assigned_host_confirmed'])
        for key in ('job_id', 'directory', 'request', 'queue', 'execution_host', 'execution'):
            self.assertNotIn(key, result)
        report = self.files.finish('assessment.md')
        shutil.rmtree(self.root/'pbs-jobs')
        self.assertEqual(Files(self.config).finish('assessment.md'), report)
        self.assertEqual((self.workspace/'state.dat').read_bytes(), b'original state')
        self.assertIn('physical', self.input.read_text())

    def test_reentry_observes_original_after_submitting_client_exits(self):
        self.files.write('work.py', "import time\nfrom pathlib import Path\ntime.sleep(.4)\nPath('once').open('x').write('original')\n")
        path = self.root/'grants.json'
        path.write_text(json.dumps(self.config))
        child = subprocess.run([sys.executable, '-B', str(Path(__file__).with_name('research_files.py')), str(path)],
            input=json.dumps({'operation': 'run', 'arguments': dict(name='control', script='work.py', memory_bytes=64*1024**2, threads=1)}),
            capture_output=True, text=True)
        self.assertEqual(child.returncode, 0, child.stdout+child.stderr)
        result = self.wait('control')
        self.assertEqual(result['status'], 'completed', result)
        again = Files(self.config).run('control', 'work.py', 64*1024**2, 1)
        self.assertEqual(again['command_exit'], result['command_exit'])
        self.assertEqual(len(self.submissions()), 1)
        self.assertEqual(len(self.files.job()['jobs']), 1)

    def test_first_submission_creates_the_pbs_operational_root(self):
        self.files.write('work.py', "from pathlib import Path\nPath('once').open('x').write('original')\n")
        # The shared filesystem exists, but only C owns creation of its small
        # operational directory. File access and empty job listing need no pool.
        self.files.pool.rmdir()
        self.assertEqual(self.files.job(), {'jobs': []})
        path = self.root/'grants.json'
        path.write_text(json.dumps(self.config))
        child = subprocess.run([sys.executable, '-B', str(Path(__file__).with_name('research_files.py')), str(path)],
            input=json.dumps({'operation': 'run', 'arguments': dict(
                name='fresh', script='work.py', memory_bytes=64*1024**2, threads=1)}),
            capture_output=True, text=True)
        self.assertEqual(child.returncode, 0, child.stdout+child.stderr)
        self.assertEqual(self.wait('fresh')['status'], 'completed')
        self.assertEqual((self.workspace/'once').read_text(), 'original')
        self.assertEqual(len(self.submissions()), 1)

    def test_changed_profile_requirements_refuse_run_but_preserve_original_queries(self):
        self.files.write('work.py', 'print("original science")\n')
        self.files.run('original', 'work.py', 64*1024**2, 1)
        original = self.wait('original')
        request = self.files.pool/'original/request.json'
        original_bytes = request.read_bytes()
        for field, value in (('walltime_seconds', 1200),
                             ('compute_host', 'different.example.invalid')):
            with self.subTest(field=field):
                changed = Files({**self.config, 'pbs': {**self.config['pbs'], field: value}})
                with self.assertRaisesRegex(ValueError, 'changed PBS command'):
                    changed.run('original', 'work.py', 64*1024**2, 1)
                observed = changed.job('original')
                self.assertEqual(observed['status'], 'completed')
                self.assertEqual(observed['command_exit'], original['command_exit'])
                self.assertEqual(observed['requirements']['walltime_seconds'], 600)
                self.assertEqual(changed.job()['jobs'], [observed])
                self.assertEqual(request.read_bytes(), original_bytes)
        self.assertEqual(Files(self.config).run('original', 'work.py', 64*1024**2, 1)['command_exit'],
                         original['command_exit'])
        self.assertEqual(len(self.submissions()), 1)

    def test_lost_control_reply_does_not_duplicate_or_refute_science(self):
        self.files.write('work.py', "from pathlib import Path\nPath('once').open('x').write('retained')\n")
        original = pbs.Cluster.run
        def lose_reply(cluster, args, **options):
            result = original(cluster, args, **options)
            if 'qsub' in str(args):
                raise subprocess.TimeoutExpired(['private-transport'], 30)
            return result
        with patch.object(pbs.Cluster, 'run', lose_reply):
            result = self.files.run('control', 'work.py', 64*1024**2, 1)
        self.assertEqual(result['status'], 'observation_unavailable')
        self.assertNotIn('private-transport', json.dumps(result))
        self.assertEqual(self.wait('control')['status'], 'completed')
        self.files.run('control', 'work.py', 64*1024**2, 1)
        self.assertEqual(len(self.submissions()), 1)

    def test_concurrent_reentry_never_submits_a_second_command(self):
        self.files.write('work.py', "from pathlib import Path\nPath('once').open('x').write('original')\n")
        with ThreadPoolExecutor(max_workers=2) as pool:
            values = list(pool.map(lambda _: Files(self.config).run('control', 'work.py', 64*1024**2, 1), range(2)))
        self.assertEqual(self.wait('control')['status'], 'completed', values)
        self.assertEqual(len(self.submissions()), 1)

    def test_missing_submission_identity_is_recovered_without_retry(self):
        self.files.write('work.py', 'print("done")\n')
        self.files.run('control', 'work.py', 64*1024**2, 1)
        self.assertEqual(self.wait('control')['status'], 'completed')
        (self.root/'pbs-jobs/control/job_id').unlink()
        again = self.files.run('control', 'work.py', 64*1024**2, 1)
        self.assertEqual(again['status'], 'completed')
        self.assertEqual(len(self.submissions()), 1)

    def test_other_workspace_and_changed_submission_are_not_reused(self):
        self.files.write('work.py', 'print("done")\n')
        self.files.run('control', 'work.py', 64*1024**2, 1)
        self.assertEqual(self.wait('control')['status'], 'completed')
        other = self.root/'other'; other.mkdir()
        with self.assertRaisesRegex(ValueError, 'another research workspace'):
            Files({**self.config, 'workspace': str(other)}).job('control', stop=True)
        self.files.write('different.py', 'raise SystemExit(17)\n')
        for script, threads in [('different.py', 1), ('work.py', 2)]:
            with self.assertRaisesRegex(ValueError, 'changed PBS command'):
                self.files.run('control', script, 64*1024**2, threads)
        self.assertEqual(len(self.submissions()), 1)

    def test_racing_creation_cannot_replace_workspace_or_command_identity(self):
        self.files.write('original.py', 'print("ORIGINAL_SCIENCE")\n')
        self.files.write('changed.py', 'print("DIFFERENT_SCIENCE")\n')
        other = self.root/'other'; other.mkdir()
        other_files = Files({**self.config, 'workspace': str(other)})
        other_files.write('original.py', 'print("OTHER_WORKSPACE")\n')
        for name, contender, script, threads, error in (
                ('different-owner', other_files, 'original.py', 1, 'another research workspace'),
                ('different-command', self.files, 'changed.py', 1, 'changed PBS command'),
                ('different-resources', self.files, 'original.py', 2, 'changed PBS command')):
            with self.subTest(name=name):
                job = self.root/'pbs-jobs'/name
                original_exists = Path.exists
                raced = False
                def exists(path):
                    nonlocal raced
                    observed = original_exists(path)
                    if path == job and not observed and not raced:
                        raced = True
                        self.files.run(name, 'original.py', 64*1024**2, 1)
                        self.assertEqual(self.wait(name)['status'], 'completed')
                    return observed
                # Publish the original between the contender's existence
                # observation and next step; commands and PBS receipts are real.
                with patch.object(Path, 'exists', exists):
                    result = contender.run(name, script, 64*1024**2, threads)
                self.assertTrue(raced)
                self.assertEqual(result['status'], 'observation_unavailable', result)
                self.assertNotIn('script', result)
                self.assertNotIn('output_tail', result)
                with self.assertRaisesRegex(ValueError, error):
                    contender.run(name, script, 64*1024**2, threads)
        self.assertEqual(len(self.submissions()), 3)

    def test_explicit_stop_preserves_completed_files(self):
        self.files.write('work.py', "import time\nfrom pathlib import Path\nPath('partial.txt').write_text('retained')\ntime.sleep(60)\n")
        self.files.run('control', 'work.py', 64*1024**2, 1)
        deadline = time.monotonic()+10
        while not (self.workspace/'partial.txt').exists() and time.monotonic() < deadline:
            time.sleep(.04)
        # Query/stop concerns the original request, even when future runs have
        # a different selected host or deadline in the operator's profile.
        changed = Files({**self.config, 'pbs': {**self.config['pbs'],
            'walltime_seconds': 1200, 'compute_host': 'different.example.invalid'}})
        result = changed.job('control', stop=True)
        self.assertTrue(result['stop_requested'])
        self.assertNotEqual(self.wait('control')['status'], 'completed')
        self.assertEqual((self.workspace/'partial.txt').read_text(), 'retained')

    def test_backend_selection_is_explicit_and_not_a_local_fallback(self):
        with self.assertRaisesRegex(ValueError, 'either'):
            Files({**self.config, 'pool': str(self.root/'local')})
        self.files.write('work.py', 'print("done")\n')
        with patch.object(pbs.Cluster, 'run', side_effect=OSError('private endpoint')):
            self.assertEqual(self.files.run('control', 'work.py', 64*1024**2, 1)['status'], 'observation_unavailable')
        self.assertFalse((self.root/'calls.jsonl').exists())

    def test_linux_confinement_is_an_explicit_dependency_without_fallback(self):
        self.files.write('work.py', 'print("done")\n')
        with patch('research_files.sys.platform', 'linux'), patch('research_files.shutil.which', return_value=None):
            with self.assertRaisesRegex(RuntimeError, 'qualified bubblewrap'):
                self.files.run('control', 'work.py', 64*1024**2, 1)
        self.assertFalse((self.root/'calls.jsonl').exists())

    def test_linux_launch_receives_threads_but_pbs_requirements_stay_immutable(self):
        launcher = linux_arguments_fixture(self.root)
        self.config['bubblewrap'] = str(launcher)
        self.config['environment']['OMP_NUM_THREADS'] = '99'
        self.files = Files(self.config)
        self.files.write('work.py', '''import json, os
from pathlib import Path
with Path('observed.json').open('x') as output:
    json.dump(dict(os.environ), output)
''')
        with patch('research_files.sys.platform', 'linux'), \
                patch.dict(sys.modules, {'autotqft.execution.local': None}):
            self.files.run('control', 'work.py', 64*1024**2, 2)
            result = self.wait('control')
            self.assertEqual(result['status'], 'completed', result)
            again = Files(self.config).run('control', 'work.py', 64*1024**2, 2)
            self.assertEqual(again['command_exit'], result['command_exit'])
            with self.assertRaisesRegex(ValueError, 'changed PBS command'):
                self.files.run('control', 'work.py', 64*1024**2, 1)
        observed = json.loads((self.workspace/'observed.json').read_text())
        for key in pbs.THREAD_ENV:
            self.assertEqual(observed[key], '2', key)
        self.assertEqual(len(self.submissions()), 1)

    def test_changed_placement_cannot_reuse_an_original_shared_or_exclusive_job(self):
        self.files.write('work.py', 'print("original command")\n')
        for exclusive in (False, True):
            name = 'exclusive' if exclusive else 'shared'
            config = {**self.config, 'pbs': {**self.config['pbs'], 'exclusive_host': exclusive}}
            files = Files(config)
            files.run(name, 'work.py', 64*1024**2, 1)
            result = self.wait(name)
            request = self.root/'pbs-jobs'/name/'request.json'
            original = request.read_bytes()
            self.assertEqual(json.loads(original)['exclusive_host'], exclusive)
            changed = Files({**config, 'pbs': {**config['pbs'], 'exclusive_host': not exclusive}})
            with self.assertRaisesRegex(ValueError, 'changed PBS command or requirement'):
                changed.run(name, 'work.py', 64*1024**2, 1)
            self.assertEqual(changed.job(name)['command_exit'], result['command_exit'])
            self.assertEqual(request.read_bytes(), original)
        self.assertEqual(len(self.submissions()), 2)


    def test_original_job_without_exclusive_field_remains_reusable(self):
        self.files.write('work.py', 'print("original command")\n')
        self.files.run('original', 'work.py', 64*1024**2, 1)
        result = self.wait('original')
        path = self.root/'pbs-jobs/original/request.json'
        # The published pre-extension request has no placement field.
        request = json.loads(path.read_bytes())
        request.pop('exclusive_host')
        path.write_text(json.dumps(request))
        original = path.read_bytes()
        reused = Files(self.config).run('original', 'work.py', 64*1024**2, 1)
        self.assertEqual(reused['command_exit'], result['command_exit'])
        changed = Files({**self.config, 'pbs': {**self.config['pbs'], 'exclusive_host': True}})
        with self.assertRaisesRegex(ValueError, 'changed PBS command or requirement'):
            changed.run('original', 'work.py', 64*1024**2, 1)
        self.assertEqual(changed.job('original')['command_exit'], result['command_exit'])
        self.assertEqual(path.read_bytes(), original)
        self.assertEqual(len(self.submissions()), 1)


if __name__ == '__main__':
    unittest.main()
