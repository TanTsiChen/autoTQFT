"""Prepared owner inputs through CLI, Program originals and Host comparison.

Role replies and category payloads are transport controls, not physics results.
"""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from autotqft.lattice import materials
from autotqft.realization import lattice_task, research_host, research_investment, research_scope
from autotqft.realization.research_investment_test import SCOPE


class OwnerInputTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        self.brief = self.root / 'TASK.txt'
        self.brief.write_text('Investigate a spin-half U(1)_4 construction. No archive is selected.\n')
        self.old = self.root / 'old-acceptance.txt'
        self.old.write_text('Specific scope: SU(3)_2 finite parent. Preserve the original rank-six qualification.\n')

    def prepare(self, name='owner', **kwargs):
        return research_scope.prepare(self.root / name, **(kwargs or {
            'brief': self.brief, 'references': [self.old]}))

    def test_cli_prompt_and_reentry_use_one_current_task(self):
        prepared = json.loads(subprocess.check_output([
            sys.executable, '-m', 'autotqft.realization.research_scope', 'prepare',
            '--output', str(self.root/'owner'), '--brief', str(self.brief),
            '--reference', str(self.old)], env=os.environ, text=True))
        selected = research_scope.read(prepared['task'], expected=prepared)
        command = [sys.executable, '-m', 'autotqft.realization.research_scope', 'prompt',
                   '--task', str(selected.root)]
        first = subprocess.check_output(command, env=os.environ, text=True)
        self.assertIn(research_scope.OPERATING_GUIDANCE, first)
        self.assertIn(self.brief.read_text(), first)
        self.assertNotIn(self.old.read_text(), first)
        self.assertIn(str(self.old), first)
        self.assertIn('do not select a current target or authorize work', first)
        self.assertEqual(selected.references[0].raw, self.old.read_bytes())
        self.brief.write_text('A newly selected different target and mechanism.\n')
        later = self.prepare('later')
        self.assertIn(self.brief.read_text(), later.prompt())
        self.assertEqual(subprocess.check_output(command, env=os.environ, text=True), first)
        self.assertFalse(selected.target)

    def test_bound_target_comes_from_the_same_prepared_task_and_is_not_relabelled(self):
        target = self.root / 'lattice'
        lattice_task.freeze_task(target, role='lattice_proposer', files={
            'category.json': ('category', b'{"fixture":"original target; no proof claim"}'),
            'brief.md': ('brief', b'Investigate this selected target.\n'),
            'old.txt': ('reference', self.old.read_bytes())})
        selected = self.prepare(lattice_task=target, references=[self.old])
        self.assertEqual(selected.scope.raw, materials.read(target, 'brief.md'))
        self.assertEqual(selected.target['category.json'][1].raw, materials.read(target, 'category.json'))
        program = research_investment.Program.create(self.root/'control', owner='owner', purpose='Research.')
        request = program.request('lattice-proposal', target, purpose='One target.', owner_task=selected.root)
        self.assertEqual(program.owner_input(request['request']).manifest.raw, selected.manifest.raw)
        other = self.root/'other-target'
        lattice_task.freeze_task(other, role='lattice_proposer', files={
            'category.json': ('category', b'{"fixture":"different target; no proof claim"}'),
            'brief.md': ('brief', b'Another target.\n')})
        with self.assertRaisesRegex(ValueError, 'original target'):
            program.request('lattice-proposal', other, purpose='Other target.', owner_task=selected.root)
        with self.assertRaisesRegex(ValueError, 'one scientific'):
            self.prepare('two-active-inputs', brief=self.brief, lattice_task=target)

    def test_supplied_target_survives_program_reentry_without_a_category(self):
        target = self.root / 'physical.json'
        task = self.root / 'lattice'
        raw = json.dumps({'target': 'Supplied spin theory', 'source': 'Independent prediction',
            'physical_scope': {'type': 'fermionic_super_modular'},
            'predictions': {'torus_ground_space': {'genus': 1, 'spin_convention': '00 is NS-NS',
                'sectors': {'00': {'dimensions': {'even': 2}}}}}}).encode()
        target.write_bytes(raw)
        lattice_task.prepare_lattice_task(task, target=target, brief=self.brief)
        owner = self.prepare(lattice_task=task)
        target.unlink()
        program = research_investment.Program.create(self.root/'control', owner='owner', purpose='Research.')
        request = program.request('lattice-proposal', task, purpose='Original spin count.', owner_task=owner.root)
        restored = program.owner_input(request['request'])
        self.assertEqual(restored.target['target.json'][1].raw, raw)
        self.assertEqual(set(restored.target), {'target.json'})
        with self.assertRaisesRegex(ValueError, 'original target'):
            restored.check_target({'target.json': ('target', raw.replace(b'"even"', b'"odd"'))})
        for extra in ({'category.json': 'category'}, {'result.json': 'topological_qualification'}):
            with self.assertRaises(ValueError):
                lattice_task.selected_target({'target.json': 'target', **extra})

    def test_prompt_cannot_silently_adopt_a_program_as_continuing_search(self):
        selected = self.prepare()
        program = research_investment.Program.create(self.root/'control', owner='owner', purpose='Research.')
        command = [sys.executable, '-m', 'autotqft.realization.research_scope', 'prompt',
                   '--task', str(selected.root), '--search-root', str(program.root)]
        result = subprocess.run(command, capture_output=True, text=True, env=os.environ)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(result.stdout, '')
        from autotqft.execution import investment
        with investment.transaction(program.database) as db:
            self.assertIsNone(db.execute(
                "SELECT 1 FROM sqlite_master WHERE name='continuing_search'").fetchone())

    def test_changed_prepared_input_is_not_silently_accepted_on_reentry(self):
        selected = self.prepare()
        expected = materials.binding(selected.manifest.raw)
        (selected.root/'scope.txt').write_text('Different active scientific task.\n')
        with self.assertRaises(ValueError):
            research_scope.read(selected.root, expected=expected)

    def test_request_retains_the_checked_manifest_not_a_later_reread(self):
        from autotqft.realization.proposal_check_program import prepare_check_task
        selected = self.prepare()
        task = self.root/'check'
        prepare_check_task(task, brief='Independent finite definition check.',
                           subjects={'principle_binding': ('claim.txt', b'A finite claim.')})
        program = research_investment.Program.create(self.root/'control', owner='owner', purpose='Research.')
        original_read = research_scope.read
        def changing_read(root):
            result = original_read(root)
            changed = json.loads(result.manifest.raw)
            changed['references'] = []
            result.manifest.path.write_text(json.dumps(changed))
            return result
        with patch.object(research_scope, 'read', changing_read):
            request = program.request('proposal-check', task, purpose='Finite check.', owner_task=selected.root)
        self.assertEqual(request['entry']['owner_input'], selected.reference)
        with self.assertRaises(ValueError):
            program.owner_input(request['request'])

    def test_program_cold_receiving_keeps_original_scope_and_blind_inputs(self):
        a = self.prepare('scope-a')
        self.brief.write_text('Different target B; only a new inquiry can select it.\n')
        b = self.prepare('scope-b')
        program = research_investment.Program.create(self.root/'program', owner='owner', purpose='A portfolio.')
        runtime = {'python': sys.executable, 'read_paths': [], 'runtime_paths': [],
                   'pool': str(self.root/'pool'), 'environment': {}}
        calls = []
        fail_comparison = [True]

        class OrdinaryHost(research_host.Host):
            def _episode(host, root):
                numerical = host._files_role(root, 'numerical', [root/'model.json'], 'Neutral finite question.')
                if numerical['status'] != 'delivered':
                    return numerical
                comparison = host._files_role(root, 'comparison', [root/'model.json', root/'numerical'],
                                               'Independent finite comparison; no new solves.')
                return comparison

        def launch(program_name, task, run, **options):
            self.assertEqual(program_name, 'research-files')
            role = run.name.split('-')[0]
            grants = json.loads(task.read_bytes())
            calls.append((role, options['prompt'], grants))
            if role == 'comparison' and fail_comparison[0]:
                run.mkdir(parents=True)
                fail_comparison[0] = False
                return 17
            report = Path(grants['workspace'])/'report.txt'
            report.write_text('Transport result only.\n')
            ref = research_host.selected_file(report)
            research_host.store(run/'delivered.json', {'file': ref['file'], 'sha256': ref['sha256'],
                                                      'bytes': ref['byte_count'], 'files': {}})
            return 0

        def request(name, owner):
            task = self.root/name
            task.mkdir()
            (task/'model.json').write_text('{"fixture":"physical definition"}')
            research_host.store(task/'episode.json', {'inputs': {
                'model.json': research_host.selected_file(task/'model.json')}})
            research_host.store(task/'runtime.json', runtime)
            selected = program.request('numerical-episode', task, purpose='Finite inquiry '+name,
                                       owner_task=owner.root)
            work = program.accept([selected['request']], scope=SCOPE, reason='Explicit selected inquiry.')
            return task, selected['request'], work

        old, request_a, work_a = request('a', a)
        alias = program.request('numerical-episode', old, purpose='Explicit receipt alias.', owner_task=b.root)
        program.associate(alias['request'], request_a, reason='Read the canonical original only, not target B.')
        first = program.dispatch(request_a, OrdinaryHost(runtime, launch=launch), follow=False)
        self.assertNotEqual(first['status'], 'delivered')
        numerical = (old/'numerical-report.json').read_bytes()
        _, request_b, _ = request('b', b)
        self.assertIn('target B', program.owner_input(request_b).prompt())
        self.assertIn('U(1)_4', program.owner_input(request_a).prompt())
        # Direct original Host re-entry must also read the saved selection.
        result = OrdinaryHost(runtime, launch=launch).episode(old, follow=False)
        self.assertEqual(result['status'], 'delivered')
        self.assertEqual((old/'numerical-report.json').read_bytes(), numerical)
        self.assertEqual([role for role, _, _ in calls], ['numerical', 'comparison', 'comparison'])
        for role, prompt, grants in calls:
            self.assertNotIn(research_scope.OPERATING_GUIDANCE, prompt)
            self.assertNotIn('target B', prompt)
            self.assertNotIn(self.old.read_text(), prompt)
            self.assertEqual('U(1)_4' in prompt, role == 'comparison')
            self.assertFalse(any(str(a.root) in path or str(b.root) in path or str(self.old) == path
                                 for path in grants['read_paths']))
        program.dispose(work_a, 'answered', reason='Receive the finite result.')
        self.assertEqual(program.dispatch(request_a, OrdinaryHost(runtime, launch=launch))['status'], 'delivered')
        self.assertEqual(program.owner_input(alias['request']).manifest.raw, a.manifest.raw)
        self.assertEqual(program.dispatch(alias['request'], OrdinaryHost(runtime, launch=launch))['status'], 'delivered')
        self.assertEqual(len(calls), 3)


if __name__ == '__main__':
    unittest.main()
