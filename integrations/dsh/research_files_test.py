"""Actual host grants, detached commands and ordinary scientific file reuse."""

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time
import unittest

from research_files import Files
from autotqft.execution import local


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
    except PermissionError:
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

    def test_shared_pool_does_not_grant_other_jobs(self):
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
        self.files.run('own', 'own.py', 32*1024**2, 1)
        self.wait('own')
        restarted = Files({'workspace': str(self.workspace), 'read_paths': [str(self.input)],
            'python': sys.executable, 'pool': str(self.pool), 'runtime_paths': [sys.prefix, sys.base_prefix],
            'environment': {'PATH': '/usr/bin:/bin', 'PYTHONPATH': ''}})
        jobs = restarted.job()['jobs']
        self.assertEqual(len(jobs), 1)
        self.assertEqual(jobs[0]['status'], 'completed')
        self.assertIn('retained computation', jobs[0]['output_tail'])
        with self.assertRaises(ValueError):
            restarted.job(stop=True)


if __name__ == '__main__':
    unittest.main()
