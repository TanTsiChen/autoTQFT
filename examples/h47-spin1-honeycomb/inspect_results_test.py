"""Public CLI coverage on retained records, with isolated adverse copies."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[1]
THIN = 'evidence/02-compact24/compact12_entropy/thin_three_cut_branches.json'


class PublicReplayTest(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix='h47-replay-')
        self.addCleanup(self.temporary.cleanup)
        self.package = Path(self.temporary.name)
        shutil.copy2(ROOT / 'inspect_results.py', self.package / 'inspect_results.py')
        # These are small ordinary file copies, not links to immutable evidence.
        shutil.copytree(ROOT / 'evidence', self.package / 'evidence')

    def run_reader(self, *arguments):
        env = os.environ.copy()
        env['PYTHONPATH'] = str(REPO / 'prototype')
        return subprocess.run([sys.executable, str(self.package / 'inspect_results.py'), *arguments],
                              cwd=self.package, env=env, capture_output=True, text=True, timeout=30)

    def test_public_command_replays_all_records_and_preserves_display(self):
        result = self.run_reader()
        self.assertEqual(result.returncode, 0, result.stderr)
        summary = json.loads(result.stdout)
        self.assertIn('three_cut_replay', summary)
        self.assertEqual(summary['three_cut_replay']['total_branches'], 40)
        self.assertEqual([x['replayed_branches'] for x in summary['three_cut_replay']['files']], [16, 16, 8])
        self.assertEqual(summary, json.loads((ROOT / 'results.json').read_text()))
        displayed = summary['conditional_three_cut_S']
        self.assertEqual([x['geometry'] for x in displayed], ['4x3 cells', 'compact 12 cells'])
        for row in displayed:
            original = json.loads((ROOT / row['source']).read_text())
            self.assertEqual(row['S'], original['branches'][0]['extraction']['S'])

    def test_missing_narrow_cut_record_fails_without_publishing_output(self):
        (self.package / THIN).unlink()
        output = self.package / 'derived.json'
        result = self.run_reader('--output', str(output))
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('thin_three_cut_branches.json', result.stderr)
        self.assertFalse(output.exists())

    def test_changed_narrow_cut_matrix_fails_without_overwriting_output(self):
        path = self.package / THIN
        record = json.loads(path.read_text())
        record['branches'][0]['extraction']['S'][0][0]['real'] += .25
        path.write_text(json.dumps(record))
        output = self.package / 'derived.json'
        output.write_text('previous result\n')
        result = self.run_reader('--output', str(output))
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('Three-cut replay differs', result.stderr)
        self.assertIn('thin_three_cut_branches.json', result.stderr)
        self.assertEqual(output.read_text(), 'previous result\n')


if __name__ == '__main__':
    unittest.main()
