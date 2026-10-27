"""Authoring, provenance and tool-access controls; no mathematical or phase verdicts."""

from __future__ import annotations
from autotqft.lattice.materials_test import fixture_tree, fixture_file

from copy import deepcopy
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from autotqft.dshworker import Worker, WorkerRefused
from autotqft.lattice.expressions import load
from autotqft.lattice.model import interpret
from autotqft.realization import lattice_task
from autotqft.lattice.numerical_input import prepare_numerical_input
from autotqft.search.programs import PROGRAM_SCHEMA, Program, contract_errors


REPO = Path(__file__).resolve().parents[3]
EXAMPLE = REPO / "harness/contracts/examples/lattice-v2/square-fermion.json"


def candidate_ref(worker, revision):
    """Resolve the fixture's explicit choice through the public catalogue."""
    choices = worker.dispatch('lattice-proposal.describe', {})['decision_guidance']['candidates']
    return next((key for key, row in choices.items() if row['revision'] == revision),
                'revisions/' + revision + '/record.json')


def read_feedback(worker):
    """Scripted consumer follows the public locator and lossless read pages."""
    ref = worker.dispatch('lattice-proposal.describe', {})['research_feedback']
    if ref is None:
        return None
    offset, parts = 0, []
    while offset is not None:
        page = worker.dispatch('lattice-proposal.read', {'resource': ref['resource'], 'offset': offset})
        parts.append(page['text'])
        offset = page['next_offset']
    return {'resource': ref['resource'], **json.loads(''.join(parts))}


class LatticeProgramTest(unittest.TestCase):

    def test_large_feedback_is_navigable_without_eager_history_expansion(self):
        manifest, inputs, _ = lattice_task.read_task(self.task)
        files = {e['name']: (e['kind'], inputs.selected(e['name'])) for e in manifest['files']}
        refs = []
        for index in range(1004):
            name, raw = 'material-%04d.txt' % index, ('Original material %d.' % index).encode()
            files[name] = ('reference', raw)
            refs.append({'resource': 'inputs/'+name, 'original_resource': 'history/'+'prior-inputs/'*70+name,
                         **lattice_task.binding(raw)})
        raw = lattice_task.json_text({'decision': None, 'reports': [], 'materials': refs}).encode()
        self.assertGreater(len(raw), 1000000)
        files['research-feedback.json'] = ('reference', raw)
        task, run = self.root/'large-task', self.root/'large-run'
        lattice_task.freeze_task(task, role='lattice_proposer', files=files)
        worker = Worker(run, 'lattice-proposal', task)
        self.addCleanup(worker.close)
        for offset in (0, 25, 1000):
            description = worker.dispatch('lattice-proposal.describe', {'offset': offset})
            self.assertLess(len(json.dumps(description)), 20000)
            ref = description['research_feedback']
            self.assertEqual({k: ref[k] for k in ('sha256', 'byte_count')}, lattice_task.binding(raw))
            self.assertEqual((ref['report_count'], ref['material_count']), (0, 1004))
            self.assertNotIn('materials', ref)
        selected = worker.dispatch('lattice-proposal.read', {
            'resource': ref['resource'], 'json_path': ['materials', 1003]})
        self.assertEqual(json.loads(selected['text']), refs[-1])
        last = worker.dispatch('lattice-proposal.read', {'resource': refs[-1]['resource']})
        self.assertEqual(last['text'], 'Original material 1003.')
        self.assertEqual(worker.lattice_session.resources[ref['resource']], raw)

    def test_output_stop_commits_whole_proposal_research_and_decision(self):
        from autotqft.realization.study_handoff import reopen_lattice_run
        from autotqft.worker_transport import OperationStopped

        for operation in ('valid_proposal', 'invalid_proposal', 'research', 'decision'):
            for committed in (False, True):
                with self.subTest(operation=operation, committed=committed):
                    root = self.root/(operation + str(committed))
                    worker = Worker(root, 'lattice-proposal', self.task)
                    self.addCleanup(worker.close)
                    call = lambda verb, **args: worker.dispatch('lattice-proposal.'+verb, args)
                    call('write', name='model.json', text='{}' if operation == 'invalid_proposal' else EXAMPLE.read_text())
                    call('write', name='source.md', text='Selected microscopic Hamiltonian, no phase claim.')
                    session = worker.lattice_session
                    publish = session.commit_output
                    def stopped(*args, **kwargs):
                        if committed:
                            publish(*args, **kwargs)
                        raise OperationStopped()
                    with patch.object(session, 'commit_output', side_effect=stopped):
                        with self.assertRaises(OperationStopped):
                            if operation.endswith('proposal'):
                                call('propose', model='model.json', source='source.md',
                                     assembly_notes=['Output commitment control.'])
                            elif operation == 'research':
                                call('write', name='note.md', text='Unresolved research.', freeze=True)
                            else:
                                call('decide', action='research', reason='Investigate the selected inputs.',
                                     sources=['inputs/brief.md'])
                    worker.checkpoint()
                    original = (root/'worker/ledger.json').read_bytes()
                    restored = Worker(root.with_name(root.name+'-restored'), 'lattice-proposal', self.task,
                                      lattice_context=root)
                    self.addCleanup(restored.close)
                    current = restored.lattice_session
                    self.assertEqual(current.ledger, session.ledger)
                    self.assertEqual(len(current.ledger['revisions']), int(committed and operation.endswith('proposal')))
                    self.assertEqual(len(current.ledger['research']), int(committed and not operation.endswith('proposal')))
                    if committed and operation == 'decision':
                        self.assertEqual(current.ledger['decision'], current.ledger['research'][-1])
                    else:
                        self.assertIsNone(current.ledger['decision'])
                        result = restored.dispatch('lattice-proposal.write',
                            {'name': 'next.md', 'text': 'Next inquiry.', 'freeze': True})
                        expected = 1 + int(committed and operation == 'research')
                        self.assertEqual(result['retained']['resource'], 'research/%04d/record.json' % expected)
                    restored.checkpoint()
                    reopened = reopen_lattice_run(restored.run_root, checkpoint=True)
                    self.assertEqual(len(reopened['revisions']), len(current.ledger['revisions']))
                    self.assertEqual((root/'worker/ledger.json').read_bytes(), original)

    def test_condition_grammar_is_readable_and_executable_from_role_inputs(self):
        from autotqft.lattice.numerical_input import prepare_numerical_study
        from autotqft.lattice.physical_conditions import resolve_charges
        from autotqft.lattice.physical_conditions_test import square
        import re
        described = self.call('describe', count=50)
        resource = 'inputs/physical-conditions.md'
        self.assertIn(resource, [r['resource'] for r in described['resources']])
        guide = self.call('read', resource=resource, characters=200000)['text']
        examples = re.findall(r'```json\n(.*?)\n```', guide, flags=re.S)
        self.assertTrue(examples)
        for example in examples:
            conditions = json.loads(example)
            local = 'domain' in conditions['charges'][0]
            packet = prepare_numerical_study(square() if local else load(EXAMPLE), conditions)
            resolved = resolve_charges(interpret(packet['model']), packet['physical_conditions'])
            self.assertEqual(resolved['target'], [1]*8 if local else [2])
        self.assertIn('modulus', guide)
        self.assertIn('unspecified', guide)

    def test_failed_definition_keeps_original_conditions_through_repair_and_recovery(self):
        from autotqft.realization.study_handoff import reopen_lattice_run
        raw = '{ "charges": [{"sum": {"F": "n"}, "value": 2.0}] }\n'
        self.write('model.json', '{}')
        self.write('source.md', 'Fixed number two; repair the operator definition.')
        self.write('conditions.json', raw)
        failed = self.call('propose', model='model.json', source='source.md',
                           physical_conditions='conditions.json', assembly_notes=['Invalid model control.'])
        self.assertEqual(failed['status'], 'definition_invalid')
        resource = 'revisions/r0001/physical_conditions.json'
        self.assertEqual(self.call('read', resource=resource)['text'], raw)
        self.assertEqual(failed['physical_conditions_binding'], lattice_task.binding(raw.encode()))
        self.write('conditions.json', '{"charges":[]}')
        self.call('decide', action='research', candidate=candidate_ref(self.worker, 'r0001'),
                  reason='Repair H while preserving the question.', sources=['revisions/r0001/record.json'])
        self.worker.checkpoint(); self.worker.close()
        self.worker = Worker(self.root/'resumed', 'lattice-proposal', self.task, lattice_context=self.root/'run')
        self.assertEqual(self.call('read', resource=resource)['text'], raw)
        self.write('model.json', EXAMPLE.read_text())
        repaired = self.call('propose', model='model.json', source='source.md', physical_conditions=resource,
                             assembly_notes=['Repair only H.'], predecessor='r0001', change_reason='Supply the full definition.')
        self.assertEqual(repaired['status'], 'definition_valid_proposal')
        self.assertEqual(repaired['physical_conditions_binding'], failed['physical_conditions_binding'])
        self.assertEqual(fixture_file(self.root/'resumed/lattice'/resource),
                         fixture_file(self.root/'resumed/lattice/revisions/r0002/physical_conditions.json'))
        self.worker.checkpoint()
        self.assertEqual([row['status'] for row in reopen_lattice_run(self.root/'resumed')['revisions']],
                         ['definition_invalid', 'definition_valid_proposal'])

    def test_unparseable_or_nonobject_condition_inputs_are_retained_as_failed_submissions(self):
        from autotqft.realization.study_handoff import reopen_lattice_run
        self.write('model.json', EXAMPLE.read_text())
        self.write('source.md', 'The supplied physical scope must not silently become absent.')
        for ordinal, raw in enumerate(('{', 'null', '[]', '{"charges":[],"charges":[]}'), 1):
            with self.subTest(raw=raw):
                self.write('conditions.json', raw)
                result = self.call('propose', model='model.json', source='source.md',
                                   physical_conditions='conditions.json', assembly_notes=['Malformed input control.'])
                self.assertEqual(result['status'], 'definition_invalid')
                self.assertEqual(result['physical_conditions_binding'], lattice_task.binding(raw.encode()))
                self.assertEqual(self.call('read', resource=f'revisions/r{ordinal:04d}/physical_conditions.json')['text'], raw)
        self.worker.checkpoint(); self.worker.close()
        restored = Worker(self.root/'resumed', 'lattice-proposal', self.task, lattice_context=self.root/'run')
        self.addCleanup(restored.close)
        restored.checkpoint()
        self.assertEqual(len(reopen_lattice_run(self.root/'resumed')['revisions']),4)

    def test_original_condition_bytes_are_required_for_valid_and_invalid_recovery(self):
        from autotqft.realization import study_handoff as handoff
        self.write('source.md', 'Immutable physical question.')
        self.write('conditions.json', '{"charges":[{"sum":{"F":"n"},"value":2}]}')
        for text in ('{}', EXAMPLE.read_text()):
            self.write('model.json', text)
            self.call('propose', model='model.json', source='source.md', physical_conditions='conditions.json',
                      assembly_notes=['Condition integrity control.'])
        self.worker.checkpoint()
        for revision in ('r0001','r0002'):
            path = fixture_file(self.root/'run/lattice/revisions'/revision/'physical_conditions.json')
            original = path.read_bytes()
            for missing in (True,False):
                with self.subTest(revision=revision, missing=missing):
                    path.unlink() if missing else path.write_bytes(b'{"charges":[]}')
                    output = self.root/(revision+str(missing))
                    try:
                        with self.assertRaises(ValueError):
                            handoff.reopen_lattice_run(self.root/'run')
                        with self.assertRaises(ValueError):
                            Worker(output, 'lattice-proposal', self.task, lattice_context=self.root/'run')
                        self.assertFalse(output.exists())
                        if revision == 'r0002':
                            with self.assertRaises(ValueError):
                                handoff.reopen_proposal(self.root/'run', revision, self.category_root)
                    finally:
                        path.write_bytes(original)

    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="autotqft-lattice-program-")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.category_root = self.root / "category"
        self.category_root.mkdir()
        (fixture_file(self.root / "brief.md")).write_text("Propose a general microscopic Hamiltonian.\n")
        (fixture_file(self.root / "blind.json")).write_text('{"fixture":"frozen numerical feedback, no phase claim"}\n')
        (fixture_file(self.root / "aware.json")).write_text('{"fixture":"separate target-aware analysis"}\n')
        self.task = self.root / "task"
        # The task-boundary unit tests substitute a public reader value, never
        # a synthetic positive verifier receipt. The real-reader composition
        # control separately uses an actually retained category.
        with patch.object(lattice_task, "read_category_input", return_value=({"fixture": "transport only", "retained_members": {}}, {})) as reader:
            lattice_task.prepare_lattice_task(
                self.task, category_root=self.category_root, brief=self.root / "brief.md",
                resources=[("blind.json", "blind_feedback", self.root / "blind.json"),
                           ("aware.json", "target_aware_analysis", self.root / "aware.json")])
            reader.assert_called_once_with(self.category_root, properties=None)
        self.worker = Worker(self.root / "run", "lattice-proposal", self.task)

    def call(self, verb, **params):
        return self.worker.dispatch("lattice-proposal." + verb, params)

    def write(self, name, text):
        return self.call("write", name=name, text=text)

    def action_result(self, result):
        self.assertEqual(result["status"], "completed", result)
        resource = next(item["resource"] for item in result["files"]
                        if item["resource"].endswith("/output-action.json"))
        return json.loads(self.call("read", resource=resource, characters=200000)["text"])

    def test_selected_candidate_decision_does_not_audit_unrelated_revisions(self):
        from autotqft.realization import research_loop, study_handoff

        self.write('model.json', fixture_file(EXAMPLE).read_text())
        self.write('source.md', 'Square spinless-fermion candidate; no phase claim.')
        for _ in range(2):
            self.call('propose', model='model.json', source='source.md', assembly_notes=['Selected-subject control.'])
        selected = candidate_ref(self.worker, 'r0001')
        run = self.root / 'run'
        fixture_file(run / 'lattice/revisions/r0002/record.json').write_text('{}')
        for action in ('study', 'research', 'stop'):
            params = {'stop_kind': 'pause'} if action == 'stop' else {}
            if action == 'study':
                params['numerical_research'] = {'question': 'Resolve the finite low-energy spectrum.',
                                               'resources': {}, 'target_answers': 'not_supplied'}
            self.call('decide', action=action, candidate=selected,
                      reason='Investigate only the explicitly selected physical candidate.',
                      sources=['inputs/brief.md'], **params)
            self.worker.checkpoint()
            with self.subTest(action=action):
                choice = study_handoff.read_lattice_decision(run)
                self.assertEqual((choice['revision'], choice['action']), ('r0001', action))
                self.assertEqual(choice['subject']['model_binding'],
                                 self.worker.lattice_session.ledger['revisions'][0]['model_binding'])
                if action == 'study':
                    self.assertEqual(choice['numerical_research']['selection_context'],
                                     'target_aware_lattice_proposer')
        result = research_loop.run_lattice_research(self.root / 'stopped', research_run=run,
            launch=lambda *args: self.fail('A recorded stop must not launch another role.'))
        self.assertEqual((result['status'], result['stop_kind']), ('stopped_by_proposer', 'pause'))
        # Exhaustive audit and invocation recovery still own all registered work.
        for checkpoint in (False, True):
            with self.subTest(checkpoint=checkpoint), self.assertRaises(ValueError):
                study_handoff.reopen_lattice_run(run, checkpoint=checkpoint)

    def test_study_keeps_ordinary_reference_schema_values_without_a_catalogue(self):
        from autotqft.realization import study_handoff

        self.assertEqual(self.call('describe')['research_catalogues'], [])
        self.write('model.json', fixture_file(EXAMPLE).read_text())
        self.write('source.md', 'Physical candidate for a reference-transport control; no phase claim.')
        self.call('propose', model='model.json', source='source.md',
                  assembly_notes=['Study reference transport only.'])
        for schema in ({'type': 'object'}, [{'type': 'number'}], None, 42, False, 'ordinary-reference@1'):
            with self.subTest(schema=schema):
                reference = json.dumps({'schema': schema, 'description': 'Local observable data layout.'}, indent=2)
                research = {'question': 'Study the finite low-energy spectrum.',
                            'target_answers': 'not_supplied',
                            'resources': {'reference.json': {'kind': 'reference', 'text': reference}}}
                result = self.call('decide', action='study', candidate=candidate_ref(self.worker, 'r0001'),
                                   reason='Use the ordinary reference without any catalogue.',
                                   sources=['inputs/brief.md'], numerical_research=research)
                self.assertEqual(result['status'], 'decision_recorded')
                self.worker.checkpoint()
                choice = study_handoff.read_lattice_decision(self.root/'run')
                self.assertEqual(choice['action'], 'study')
                self.assertEqual(choice['numerical_research'],
                                 {**research, 'selection_context': 'target_aware_lattice_proposer'})

    def test_selected_decision_checks_its_own_candidate_payloads(self):
        from autotqft.realization import study_handoff

        self.write('model.json', fixture_file(EXAMPLE).read_text())
        self.write('source.md', 'Retain the original square fermion Hamiltonian.')
        self.write('conditions.json', '{"charges":[{"sum":{"F":"n"},"value":2}]}')
        self.call('propose', model='model.json', source='source.md', physical_conditions='conditions.json',
                  assembly_notes=['Original evidence.'])
        self.call('decide', action='stop', candidate=candidate_ref(self.worker, 'r0001'),
                  reason='Pause pending useful additional evidence.', sources=['inputs/brief.md'], stop_kind='pause')
        self.worker.checkpoint()
        run = self.root / 'run'
        for name in ('record.json', 'proposal.json', 'model.json', 'source.md', 'physical_conditions.json'):
            path = fixture_file(run / 'lattice/revisions/r0001' / name)
            original = path.read_bytes()
            path.write_bytes(original + b'\n')
            with self.subTest(name=name), self.assertRaises(ValueError):
                study_handoff.read_lattice_decision(run)
            path.write_bytes(original)
        self.assertEqual(study_handoff.read_lattice_decision(run)['revision'], 'r0001')

    def test_invalid_candidate_can_be_abandoned_without_a_valid_proposal(self):
        from autotqft.realization import study_handoff

        self.write('model.json', '{"format":"lattice-model@v2"}')
        self.write('source.md', 'An incomplete definition retained for correction or abandonment.')
        self.write('conditions.json', '{"charges":[{"sum":{"F":"n"},"value":2}]}')
        result = self.call('propose', model='model.json', source='source.md', physical_conditions='conditions.json',
                           assembly_notes=['Incomplete trial.'])
        self.assertEqual(result['status'], 'definition_invalid')
        self.call('decide', action='stop', candidate=candidate_ref(self.worker, 'r0001'),
                  reason='Abandon this incomplete definition.', sources=['inputs/brief.md'],
                  stop_kind='abandon_candidate')
        self.worker.checkpoint()
        choice = study_handoff.read_lattice_decision(self.root / 'run')
        self.assertEqual((choice['revision'], choice['stop_kind']), ('r0001', 'abandon_candidate'))
        self.assertEqual(choice['subject']['source_binding'], result['source_binding'])
        conditions = fixture_file(self.root/'run/lattice/revisions/r0001/physical_conditions.json')
        original = conditions.read_bytes()
        for missing in (False, True):
            with self.subTest(missing=missing):
                conditions.unlink() if missing else conditions.write_bytes(b'{"charges":[]}')
                try:
                    with self.assertRaises(ValueError):
                        study_handoff.read_lattice_decision(self.root/'run')
                finally:
                    conditions.write_bytes(original)

    def test_physical_conditions_survive_submission_and_checkpoint_recovery(self):
        from autotqft.lattice.products import read_candidate
        from autotqft.realization.lattice_program import Session
        from autotqft.realization.study_handoff import reopen_lattice_run
        self.write('model.json', fixture_file(EXAMPLE).read_text())
        self.write('source.md', 'Study the specified H at the supplied particle number.\n')
        self.write('conditions.json', '{"charges":[{"sum":{"F":"n"},"value":2.0}]}')
        result = self.call('propose', model='model.json', source='source.md',
                           physical_conditions='conditions.json', assembly_notes=['Explicit canonical scope.'])
        self.assertEqual(result['status'], 'definition_valid_proposal')
        self.worker.checkpoint()
        restored = Session(self.root/'continued', self.task, context=self.root/'run')
        prefix = 'revisions/r0001/'
        original = self.worker.lattice_session.resources[prefix+'proposal.json']
        self.assertEqual(restored.resources[prefix+'proposal.json'], original)
        candidate = read_candidate(original, model=restored.resources[prefix+'model.json'],
                                   source=restored.resources[prefix+'source.md'])
        self.assertEqual(candidate['physical_conditions'],
                         {'charges': [{'sum': {'F': 'n'}, 'value': {'rational': [2, 1]}}]})
        self.assertEqual(reopen_lattice_run(self.root/'run', checkpoint=True)['revisions'][0]['revision'], 'r0001')

    def test_changed_physical_scope_is_a_distinct_candidate_with_same_hamiltonian(self):
        self.write('model.json', fixture_file(EXAMPLE).read_text())
        self.write('source.md', 'The same microscopic operator permits distinct physical questions.\n')
        results = []
        for i, conditions in enumerate((None, {'charges': []}, {'charges': [{'sum': {'F': 'n'}, 'value': 2}]})):
            args = {}
            if conditions is not None:
                self.write(f'conditions-{i}.json', json.dumps(conditions))
                args['physical_conditions'] = f'conditions-{i}.json'
            result = self.call('propose', model='model.json', source='source.md',
                               assembly_notes=['Scope is not inferred from a model parameter.'], **args)
            raw = self.call('read', resource=f"revisions/{result['revision']}/proposal.json", characters=200000)['text']
            proposal = json.loads(raw)
            self.assertEqual('physical_conditions' in proposal, conditions is not None)
            if conditions is not None:
                self.assertEqual(proposal['physical_conditions'], conditions)
            results.append(result)
        self.assertEqual(len({row['model_binding']['sha256'] for row in results}), 1)
        self.assertEqual(len({row['proposal_binding']['sha256'] for row in results}), 3)

    def test_scientific_feedback_accepts_original_names_without_rewriting_evidence(self):
        from autotqft.realization import study_handoff as handoff

        model = json.loads(EXAMPLE.read_bytes())
        evidence = self.root/'original-evidence'; evidence.mkdir()
        for name in ('question.md', 'assessment.md', 'comparison.md'):
            (evidence/name).write_text('Original transport control, not a numerical claim.\n')
        self.write('model.json', json.dumps(model))
        self.write('source.md', 'The supplied explicitly ordered fermion Hamiltonian.\n')
        category = json.loads(self.worker.lattice_session.resources['inputs/category.json'])
        for ordinal, conditions in enumerate((None, {'charges': [{'sum': {'F': 'n'}, 'value': 2}]}), 1):
            with self.subTest(conditions=conditions):
                selected = {}
                if conditions is not None:
                    self.write('conditions.json', json.dumps(conditions))
                    selected['physical_conditions'] = 'conditions.json'
                result = self.call('propose', model='model.json', source='source.md',
                    assembly_notes=['Receive independently supplied physical input.'], **selected)
                self.worker.checkpoint()
                with patch.object(handoff, 'export_category_input', return_value=category):
                    candidate = handoff.reopen_proposal(self.root/'run', result['revision'], self.category_root)
                self.assertNotEqual(model, candidate['physical'])
                (evidence/'model.json').write_text(json.dumps(model))
                arguments = dict(candidate=candidate, model=evidence/'model.json', question=evidence/'question.md',
                    assessment=evidence/'assessment.md', observations={'original-model': evidence/'model.json'},
                    comparison=evidence/'comparison.md')
                if conditions is not None:
                    (evidence/'conditions.json').write_text(json.dumps(conditions))
                    arguments['physical_conditions'] = evidence/'conditions.json'
                output = self.root/f'original-feedback-{ordinal}'
                handoff.prepare_scientific_feedback(output, **arguments)
                _, inputs, _ = lattice_task.read_task(output)
                index = json.loads(inputs['numerical-feedback.json'])
                for key, name in [('model', 'model.json'), *([('physical_conditions', 'conditions.json')]
                                                          if conditions is not None else [])]:
                    ref = index[key]
                    retained = inputs.selected(ref['resource'].removeprefix('inputs/'))
                    self.assertEqual(retained.raw, (evidence/name).read_bytes())
                    self.assertEqual(retained.path, (evidence/name).resolve())
                self.assertEqual(index['model']['sha256'], index['observations']['original-model']['sha256'])

                # Identifier transport must not erase a changed operator,
                # coefficient, geometry, or declared physical restriction.
                variants = []
                changed = deepcopy(model); changed['terms'][0]['coefficient'] = 7; variants.append(changed)
                changed = deepcopy(model); changed['instance']['shape'][0] += 1; variants.append(changed)
                changed = deepcopy(model); changed['instance']['periodic'][0] = False; variants.append(changed)
                changed = deepcopy(model); changed['local_spaces']['F']['operators']['n'] = {
                    'matrix': [[0, 0], [0, 2]]}; variants.append(changed)
                for variant, changed in enumerate(variants):
                    (evidence/'changed-model.json').write_text(json.dumps(changed))
                    with self.subTest(variant=variant), self.assertRaises(ValueError):
                        handoff.prepare_scientific_feedback(self.root/f'changed-{ordinal}-{variant}',
                            **{**arguments, 'model': evidence/'changed-model.json'})
                if conditions is not None:
                    (evidence/'wrong-conditions.json').write_text(json.dumps({'charges': []}))
                    with self.assertRaisesRegex(ValueError, 'physical conditions'):
                        handoff.prepare_scientific_feedback(self.root/'changed-condition',
                            **{**arguments, 'physical_conditions': evidence/'wrong-conditions.json'})

    def test_scientific_feedback_compares_exact_written_coefficients(self):
        from autotqft.realization import study_handoff as handoff

        model = json.loads(EXAMPLE.read_bytes())
        model['terms'][0]['coefficient'] = 'EXACT_COEFFICIENT'
        template = json.dumps(model)
        coefficient = '0.123456789012345678901234567891'
        raw = template.replace('"EXACT_COEFFICIENT"', coefficient)
        self.write('model.json', raw)
        self.write('source.md', 'Retain the exact written Hamiltonian coefficient.\n')
        result = self.call('propose', model='model.json', source='source.md', assembly_notes=['Exact input control.'])
        self.worker.checkpoint()
        category = json.loads(self.worker.lattice_session.resources['inputs/category.json'])
        with patch.object(handoff, 'export_category_input', return_value=category):
            candidate = handoff.reopen_proposal(self.root/'run', result['revision'], self.category_root)
        evidence = self.root/'exact-evidence'; evidence.mkdir()
        (evidence/'model.json').write_text(raw)
        for name in ('question.md', 'assessment.md', 'comparison.md'):
            (evidence/name).write_text('Input control only; no numerical result.\n')
        arguments = dict(candidate=candidate, model=evidence/'model.json', question=evidence/'question.md',
            assessment=evidence/'assessment.md', observations={}, comparison=evidence/'comparison.md')
        handoff.prepare_scientific_feedback(self.root/'exact-feedback', **arguments)
        different = '0.123456789012345678901234567892'
        self.assertEqual(float(coefficient), float(different))
        (evidence/'different.json').write_text(template.replace('"EXACT_COEFFICIENT"', different))
        with self.assertRaisesRegex(ValueError, 'numerical input'):
            handoff.prepare_scientific_feedback(self.root/'different-feedback',
                **{**arguments, 'model': evidence/'different.json'})

    def test_scientific_feedback_requires_original_physical_scope(self):
        from autotqft.lattice.numerical_input import prepare_numerical_study
        from autotqft.realization import study_handoff as handoff
        self.write('model.json', fixture_file(EXAMPLE).read_text())
        self.write('source.md', 'A fixed-N physical research question, with no supplied numerical answer.\n')
        conditions = {'charges': [{'sum': {'F': 'n'}, 'value': 2}]}
        self.write('conditions.json', json.dumps(conditions))
        self.call('propose', model='model.json', source='source.md', physical_conditions='conditions.json',
                  assembly_notes=['Retain the physical restriction independently of computational sectors.'])
        self.worker.checkpoint()
        category = json.loads(self.worker.lattice_session.resources['inputs/category.json'])
        with patch.object(handoff, 'export_category_input', return_value=category):
            candidate = handoff.reopen_proposal(self.root/'run', 'r0001', self.category_root)
        packet = prepare_numerical_study(candidate['model'], conditions)
        evidence = self.root/'evidence'; evidence.mkdir()
        for name, value in (('model.json', packet['model']), ('conditions.json', packet['physical_conditions'])):
            (evidence/name).write_text(json.dumps(value))
        for name in ('question.md', 'assessment.md', 'comparison.md'):
            (evidence/name).write_text('Transport fixture only; no phase or solver-quality claim.\n')
        arguments = dict(candidate=candidate, model=evidence/'model.json', question=evidence/'question.md',
                         assessment=evidence/'assessment.md', observations={}, comparison=evidence/'comparison.md')
        with self.assertRaisesRegex(ValueError, 'physical conditions'):
            handoff.prepare_scientific_feedback(self.root/'missing', **arguments)
        (evidence/'other.json').write_text('{"charges": []}')
        with self.assertRaisesRegex(ValueError, 'physical conditions'):
            handoff.prepare_scientific_feedback(self.root/'wrong', physical_conditions=evidence/'other.json', **arguments)
        handoff.prepare_scientific_feedback(self.root/'feedback', physical_conditions=evidence/'conditions.json', **arguments)
        _, inputs, _ = lattice_task.read_task(self.root/'feedback')
        index = json.loads(inputs['numerical-feedback.json'])
        ref = index['physical_conditions']
        self.assertEqual(inputs[ref['resource'].removeprefix('inputs/')], (evidence/'conditions.json').read_bytes())
        author = Worker(self.root/'feedback-run', 'lattice-proposal', self.root/'feedback')
        self.addCleanup(author.close)
        previous = author.dispatch('lattice-proposal.describe', {})['predecessor']
        original_resource = previous['physical_conditions_resource']
        retained = author.dispatch('lattice-proposal.read', {'resource': original_resource})['text'].encode()
        self.assertEqual(retained, candidate['files']['physical_conditions.json'])
        self.assertEqual(json.loads(retained), conditions)
        self.assertNotEqual(json.loads(retained), packet['physical_conditions'])
        # A later independent candidate carries the numerical question that
        # motivated it, including the normalized original physical conditions.
        # Merely reading the first feedback task cannot check this selection.
        for name, text in (('model.json', fixture_file(EXAMPLE).read_text()),
                           ('source.md', 'Refine the mechanism after scoped finite evidence.\n'),
                           ('conditions.json', json.dumps(conditions))):
            author.dispatch('lattice-proposal.write', {'name': name, 'text': text})
        successor = author.dispatch('lattice-proposal.propose', {
            'model': 'model.json', 'source': 'source.md', 'physical_conditions': 'conditions.json',
            'predecessor': 'previous', 'change_reason': 'Refine the interpretation without changing its physical scope.',
            'assembly_notes': ['Original numerical evidence retains its own conditions.']})
        self.assertEqual(successor['status'], 'definition_valid_proposal')
        author.checkpoint()
        with patch.object(handoff, 'export_category_input', return_value=category):
            selected = handoff.reopen_proposal(author.run_root, successor['revision'], self.category_root)
        lattice_task.freeze_task(self.root/'successor-input', role='lattice_proposer',
                                 files=handoff.candidate_inputs(candidate=selected))
        next_manifest, next_inputs, _ = lattice_task.read_task(self.root/'successor-input')
        raw_guide = author.lattice_session.resources['inputs/numerical-feedback.json']
        prior = json.loads(next_inputs[lattice_task.reference_name('numerical-feedback.json', raw_guide, prefix='history')])
        names = {(ref['sha256'], ref['byte_count']): ref['name'] for ref in next_manifest['files']}
        for key in ('model', 'physical_conditions', 'question', 'assessment', 'comparison'):
            ref = prior[key]
            self.assertEqual(next_inputs[names[(ref['sha256'], ref['byte_count'])]],
                             author.lattice_session.resources[ref['resource']])
        ref = prior['physical_conditions']
        name = names[(ref['sha256'], ref['byte_count'])]
        self.assertEqual(next_inputs.selected(name).path, (evidence/'conditions.json').resolve())
        author.dispatch('lattice-proposal.decide', {'action':'stop', 'candidate':'inputs/proposal-record.json',
            'stop_kind':'complete_episode', 'reason':'The scoped feedback transfer is complete; no phase claim.',
            'sources':previous['required_feedback']})
        author.checkpoint()
        self.assertEqual(handoff.read_lattice_decision(author.run_root)['stop_kind'], 'complete_episode')
        # Retained H-only Study readers cannot silently compare full-space
        # evidence to this restricted problem. The ordinary-file join above works.
        with patch.object(handoff, 'reopen_proposal', return_value=candidate), \
             patch.object(handoff, 'reopen_numerical') as numerical:
            with self.assertRaisesRegex(ValueError, 'ordinary-file'):
                handoff.prepare_comparison_task(self.root/'legacy', proposal_run=self.root/'run', revision='r0001',
                    category_root=self.category_root, numerical_run=self.root/'no-study')
            numerical.assert_not_called()

    def test_incompatible_trial_size_does_not_erase_a_physical_family_declaration(self):
        from autotqft.lattice.numerical_input import prepare_numerical_study
        self.write('model.json', fixture_file(EXAMPLE).read_text())
        self.write('source.md', 'Research this family at one seventh particle per cell.\n')
        conditions = {'charges': [{'sum': {'F': 'n'}, 'value': {
            'multiply': [{'rational': [1, 7]}, {'extent': 0}, {'extent': 1}]}}]}
        self.write('conditions.json', json.dumps(conditions))
        result = self.call('propose', model='model.json', source='source.md', physical_conditions='conditions.json',
                           assembly_notes=['Select a compatible finite instance before numerical work.'])
        self.assertEqual(result['status'], 'definition_valid_proposal')
        with self.assertRaisesRegex(ValueError, 'do not round'):
            prepare_numerical_study(load(fixture_file(EXAMPLE)), conditions)

    def test_selected_candidate_survives_without_its_producer_or_target(self):
        import os
        import shutil
        import subprocess
        import sys
        from autotqft.lattice.products import read_candidate
        from autotqft.realization.dense_reference import solve
        from autotqft.realization.resource_read import read_file

        self.write('model.json', fixture_file(EXAMPLE).read_text())
        self.write('source.md', 'H is the bound interacting fermion Hamiltonian; no phase claim.\n')
        result = self.call('propose', model='model.json', source='source.md',
                           assembly_notes=['Retain the ordered fermion products and nonuniform fields.'])
        self.worker.checkpoint()
        ref = next(r for r in result['read_resources'] if r['resource'].endswith('/proposal.json'))
        selected = self.root / 'selected'
        selected.mkdir()
        for name in ('proposal.json', 'model.json', 'source.md'):
            (fixture_file(selected / name)).write_bytes((fixture_file(self.worker.lattice_session.root / 'revisions/r0001' / name)).read_bytes())
        for path in (self.root / 'run', self.task, self.category_root):
            shutil.rmtree(path)
        # A fresh scientific reader cannot accidentally use already imported
        # producers, the original Worker or its now-absent target/task/history.
        program = '''import importlib.abc, json, sys
from pathlib import Path
class NoHost(importlib.abc.MetaPathFinder):
    def find_spec(self, fullname, path=None, target=None):
        if fullname.startswith(('autotqft.realization', 'autotqft.search', 'autotqft.evidence',
                                'autotqft.completion', 'autotqft.dshworker')):
            raise AssertionError('Candidate read loaded another domain or its host: ' + fullname)
sys.meta_path.insert(0, NoHost())
from autotqft.lattice.products import read_candidate
root = Path(sys.argv[1])
value = read_candidate((root/'proposal.json').read_bytes(),
    model=(root/'model.json').read_bytes(), source=(root/'source.md').read_bytes())
assert value['model']['format'] == 'lattice-model@v2'
assert value['proposal']['assembly']['source_fidelity'] == 'requires_separate_conformance_or_review'
print('selected candidate independently readable')
'''
        read = subprocess.run([sys.executable, '-B', '-c', program, str(selected)],
            env={**os.environ, 'PYTHONPATH': str(REPO / 'prototype')}, capture_output=True, text=True)
        self.assertEqual(read.returncode, 0, read.stderr)
        # The integration boundary binds the original proposal, while its
        # independent reader checks the selected physical payloads only.
        raw = read_file(selected, 'proposal.json', ref)
        model, source = (fixture_file(selected/'model.json')).read_bytes(), (fixture_file(selected/'source.md')).read_bytes()
        with patch('autotqft.lattice.model.interpret', side_effect=AssertionError('read reran science')):
            candidate = read_candidate(raw, model=model, source=source)
        physical = prepare_numerical_input(candidate['model'])
        solved = solve(physical, max_dimension=64, tolerance=1e-9)
        self.assertEqual(solved.quality['status'], 'passed_finite_matrix_checks')
        self.assertEqual(solved.summary()['target_data_consumed'], [])
        self.assertNotIn('category_resource', physical)
        self.assertNotIn('category_input', physical)
        for changed_model, changed_source in ((model+b' ', source), (model, source+b' ')):
            with self.assertRaisesRegex(ValueError, 'source/model binding'):
                read_candidate(raw, model=changed_model, source=changed_source)
        changed = json.loads(raw)
        changed['assembly']['notes'] = ['Altered after selection']
        (fixture_file(selected/'proposal.json')).write_text(json.dumps(changed))
        with self.assertRaisesRegex(ValueError, 'Changed (research artifact|selected candidate resource)'):
            read_file(selected, 'proposal.json', ref)

    def test_continuation_restores_original_resources_drafts_and_research_order(self):
        from autotqft.realization.study_handoff import reopen_lattice_run
        note = self.call("write", name="note.md", text="Unfinished construction, no phase claim.", freeze=True)
        self.write("draft.txt", "Original unfinished calculation")
        self.call("principle", title="Retained scoped question", note="note.md",
                  claims=[dict(id="question", statement="Not established.", assumptions=[], scope="Control")],
                  decision="propose", reason="Independent checking remains necessary.",
                  sources=[note["retained"]["resource"]], feedback=[])
        self.worker.ledger["errors"].append(dict(method="lattice-proposal.read", **{
            "class": "invalid_request", "reason": "Earlier failed read remains recorded."}))
        self.worker.checkpoint()
        original = {p: fixture_file(p).read_bytes() for p in fixture_tree(self.root / "run") }
        first = self.worker
        self.worker = Worker(self.root / "resumed", "lattice-proposal", self.task,
                             lattice_context=self.root / "run")
        self.assertEqual(self.call("read", resource="drafts/draft.txt")["text"], "Original unfinished calculation")
        self.assertEqual(self.call("read", resource="research/0001/note.md")["text"], "Unfinished construction, no phase claim.")
        self.assertEqual(self.worker.ledger, first.ledger)
        self.assertEqual(len(self.worker.lattice_session.principles), 1)
        next_note = self.call("write", name="next.md", text="Continued.", freeze=True)
        self.assertEqual(next_note["retained"]["resource"], "research/0003/record.json")
        self.worker.checkpoint()
        self.assertEqual(len(reopen_lattice_run(self.root / "resumed")["research"]), 3)
        self.assertEqual(original, {p: fixture_file(p).read_bytes() for p in original})

    def test_continuation_refuses_changed_evidence_and_changed_task(self):
        self.call("write", name="note.md", text="Original", freeze=True)
        self.worker.checkpoint()
        with self.assertRaisesRegex(ValueError, "separate output"):
            Worker(self.root / "run" / "child", "lattice-proposal", self.task, lattice_context=self.root / "run")
        manifest, inputs, _ = lattice_task.read_task(self.task)
        files = {entry["name"]: (entry["kind"], inputs[entry["name"]]) for entry in manifest["files"]}
        files["brief.md"] = ("brief", b"Different scientific task.")
        lattice_task.freeze_task(self.root / "changed", role="lattice_proposer", files=files)
        with self.assertRaisesRegex(ValueError, "original task"):
            Worker(self.root / "different", "lattice-proposal", self.root / "changed", lattice_context=self.root / "run")
        (fixture_file(self.root / "run/lattice/research/0001/note.md")).write_text("Corrupted")
        with self.assertRaisesRegex(ValueError, "Changed (research artifact|selected candidate resource)"):
            Worker(self.root / "bad", "lattice-proposal", self.task, lattice_context=self.root / "run")

    def test_continuation_preserves_every_catalogue_cursor_across_interleaved_units(self):
        self.call('write', name='first.md', text='Original research note.', freeze=True)
        self.write('model.json', fixture_file(EXAMPLE).read_text())
        self.write('source.md', 'Original physical formula.')
        self.call('propose', model='model.json', source='source.md', assembly_notes=['No phase claim.'])
        self.call('write', name='second.md', text='Follow-up research note.', freeze=True)
        self.worker.dispatch('lattice-proposal.decide', {'action': 'study', 'reason': 'Test the next question.', 'candidate': candidate_ref(self.worker, 'r0001'), 'sources': ['inputs/blind.json', 'inputs/aware.json']})
        before = self.call('describe', count=50)['resources']
        self.assertNotIn('resources', self.call('describe', count=1)['feedback'])
        self.worker.checkpoint()
        self.worker = Worker(self.root / 'resumed', 'lattice-proposal', self.task,
                             lattice_context=self.root / 'run')
        for offset in range(len(before) + 1):
            with self.subTest(offset=offset):
                after = self.call('describe', offset=offset, count=50)
                self.assertEqual(before[:offset] + after['resources'], before)
                self.assertIsNone(after['next_offset'])
        self.call('write', name='third.md', text='New research after recovery.', freeze=True)
        self.assertEqual(self.call('describe', count=50)['resources'][:len(before)], before)

    def test_full_proposal_binding_rejects_explanation_only_changes(self):
        from autotqft.realization.study_handoff import reopen_lattice_run, reopen_proposal
        self.write('model.json', fixture_file(EXAMPLE).read_text())
        self.write('source.md', 'Original physical formula.')
        self.call('propose', model='model.json', source='source.md', assembly_notes=['Original limitation.'])
        self.worker.checkpoint()
        path = self.root / 'run/lattice/revisions/r0001/proposal.json'
        original = fixture_file(path).read_bytes()
        for field, name in (('source', 'text'), ('assembly', 'notes')):
            with self.subTest(field=field):
                proposal = json.loads(original)
                proposal[field][name] = 'Altered explanation.' if field == 'source' else ['Altered claim.']
                fixture_file(path).write_text(lattice_task.json_text(proposal))
                for read in (lambda: reopen_lattice_run(self.root / 'run'),
                             lambda: reopen_proposal(self.root / 'run', 'r0001', self.category_root),
                             lambda: Worker(self.root / ('rejected-' + field), 'lattice-proposal', self.task,
                                            lattice_context=self.root / 'run')):
                    with self.assertRaisesRegex(ValueError, 'Changed (research artifact|selected candidate resource)'):
                        read()
                self.assertFalse((self.root / ('rejected-' + field)).exists())
        fixture_file(path).write_bytes(original)

    def test_recovery_joins_native_invocation_to_complete_worker_checkpoint(self):
        from autotqft.realization.study_handoff import read_lattice_decision

        self.call('write', name='first.md', text='First committed unit.', freeze=True)
        self.worker.checkpoint()
        path = self.root / 'run/worker/ledger.json'
        earlier = fixture_file(path).read_bytes()
        self.call('write', name='second.md', text='Second committed unit.', freeze=True)
        self.worker.checkpoint()
        latest = fixture_file(path).read_bytes()
        (fixture_file(self.root / 'run/autotqft-dsh-run.json')).write_text(json.dumps({'body': {'session': {
            'worker_ledger_sha256': lattice_task.binding(latest)['sha256']}}}))
        restored = Worker(self.root / 'intact', 'lattice-proposal', self.task, lattice_context=self.root / 'run')
        self.assertEqual(len(restored.lattice_session.ledger['research']), 2)
        fixture_file(path).write_bytes(earlier)
        with self.assertRaisesRegex(ValueError, 'checkpoint differs from its retained invocation'):
            Worker(self.root / 'stale', 'lattice-proposal', self.task, lattice_context=self.root / 'run')
        with self.assertRaisesRegex(ValueError, 'checkpoint differs from its retained invocation'):
            read_lattice_decision(self.root / 'run', checkpoint=True)
        self.assertFalse((self.root / 'stale').exists())
        fixture_file(path).write_bytes(latest)

    def test_continuation_leaves_unregistered_partial_research_in_original_run(self):
        from autotqft.realization.study_handoff import reopen_lattice_run
        self.write("draft.md", "Unfinished reasoning remains editable.")
        self.call("write", name="first.md", text="Completed evidence", freeze=True)
        self.worker.checkpoint()
        # A process may stop after writing the next payload/record, before the
        # completed tool call checkpoints its registration. Neither is resumed.
        orphan = self.root / "run/lattice/research/0002"
        orphan.mkdir()
        (fixture_file(orphan / "second.md")).write_text("Incomplete payload")
        (fixture_file(orphan / "record.json")).write_text('{"unfinished":true}')
        original = {p: fixture_file(p).read_bytes() for p in fixture_tree(self.root / "run") }
        self.worker = Worker(self.root / "resumed", "lattice-proposal", self.task,
                             lattice_context=self.root / "run")
        self.assertFalse((self.root / "resumed/lattice/research/0002").exists())
        self.assertEqual(self.call("read", resource="drafts/draft.md")["text"],
                         "Unfinished reasoning remains editable.")
        result = self.call("write", name="second.md", text="New complete evidence", freeze=True)
        self.assertEqual(result["retained"]["resource"], "research/0002/record.json")
        self.worker.checkpoint()
        self.assertEqual(len(reopen_lattice_run(self.root / "resumed")["research"]), 2)
        self.assertEqual(original, {p: fixture_file(p).read_bytes() for p in original})

    def test_failed_publication_does_not_change_the_visible_catalogue(self):
        self.call('write', name='first.md', text='Original note.', freeze=True)
        before = self.call('describe', count=50)['resources']
        session = self.worker.lattice_session
        store = session._store
        def fail_after_payload(key, raw):
            store(key, raw)
            if key == 'research/0002/second.md':
                raise OSError('Controlled interrupted publication')
        with patch.object(session, '_store', side_effect=fail_after_payload), self.assertRaises(WorkerRefused):
            self.call('write', name='second.md', text='Uncommitted payload.', freeze=True)
        self.assertEqual(self.call('describe', count=50)['resources'], before)
        with self.assertRaises(WorkerRefused):
            self.call('read', resource='research/0002/second.md')
        self.assertTrue(fixture_file(self.root/'run/lattice/research/0002/second.md').exists())
        self.worker.checkpoint()
        self.worker = Worker(self.root/'resumed', 'lattice-proposal', self.task,
                             lattice_context=self.root/'run')
        self.assertEqual(self.call('describe', count=50)['resources'], before)

    def test_continuation_restores_registered_units_after_interrupted_publication(self):
        from autotqft.realization.study_handoff import reopen_lattice_run
        for stop_after in ('revisions/r0002/model.json', 'revisions/r0002/physical_conditions.json',
                           'revisions/r0002/record.json', 'research/0002/record.json'):
            with self.subTest(stop_after=stop_after):
                original = self.root / ('original-' + stop_after.replace('/', '-'))
                self.worker = Worker(original, 'lattice-proposal', self.task)
                self.write('model.json', fixture_file(EXAMPLE).read_text())
                self.write('source.md', 'Physical formula retained for a recovery control.')
                self.write('conditions.json', '{"charges":[]}')
                proposal = dict(model='model.json', source='source.md', physical_conditions='conditions.json',
                                assembly_notes=['No phase claim.'])
                self.call('propose', **proposal)
                self.call('write', name='question.md', text='A retained, unanswered question.', freeze=True)
                choice = dict(action='study', candidate='revisions/r0001/record.json', reason='Study this candidate.',
                              sources=['inputs/blind.json', 'inputs/aware.json'])
                self.worker.checkpoint()
                session = self.worker.lattice_session
                store = session._store
                def interrupted(key, raw):
                    store(key, raw)
                    if key == stop_after:
                        raise KeyboardInterrupt('Interrupted before ledger registration')
                with patch.object(session, '_store', side_effect=interrupted), self.assertRaises(KeyboardInterrupt):
                    self.call('decide', **choice) if stop_after.startswith('research/') else self.call('propose', **proposal)
                before = {p: fixture_file(p).read_bytes() for p in fixture_tree(original) }
                if stop_after.startswith('revisions/'):
                    with self.assertRaisesRegex(ValueError, 'missing from the recorded history'):
                        reopen_lattice_run(original)
                else:
                    self.assertIsNone(reopen_lattice_run(original)['decision'])
                self.worker.close()
                resumed = self.root / ('resumed-' + stop_after.replace('/', '-'))
                self.worker = Worker(resumed, 'lattice-proposal', self.task, lattice_context=original)
                self.assertFalse((resumed / 'lattice' / stop_after).exists())
                self.worker.checkpoint()
                reopened = reopen_lattice_run(resumed)
                self.assertEqual(len(reopened['revisions']), 1)
                self.assertIsNone(reopened['decision'])
                self.assertEqual(self.call('propose', **proposal)['revision'], 'r0002')
                decided = self.call('decide', **{**choice, 'candidate': 'revisions/r0002/record.json'})
                self.assertEqual(decided['resource'], 'research/0002/record.json')
                self.worker.checkpoint()
                complete = reopen_lattice_run(resumed)
                self.assertEqual(len(complete['revisions']), 2)
                self.assertEqual(complete['decision']['candidate']['resource'], 'revisions/r0002/record.json')
                self.assertEqual(before, {p: fixture_file(p).read_bytes() for p in fixture_tree(original) })
                self.worker.close()

    def test_continuation_requires_every_registered_payload_before_writing(self):
        self.write('model.json', fixture_file(EXAMPLE).read_text())
        self.write('source.md', 'Original formula.')
        self.call('propose', model='model.json', source='source.md', assembly_notes=['Recovery control.'])
        self.worker.dispatch('lattice-proposal.decide', {'action': 'study', 'reason': 'Original question.', 'candidate': candidate_ref(self.worker, 'r0001'), 'sources': ['inputs/blind.json', 'inputs/aware.json']})
        self.worker.checkpoint()
        for resource in ('revisions/r0001/model.json', 'revisions/r0001/source.md',
                         'revisions/r0001/proposal.json', 'research/0001/record.json'):
            for missing in (False, True):
                with self.subTest(resource=resource, missing=missing):
                    path = self.root / 'run/lattice' / resource
                    raw = fixture_file(path).read_bytes()
                    if missing:
                        fixture_file(path).unlink()
                    else:
                        fixture_file(path).write_bytes(b'{}')
                    destination = self.root / ('invalid-' + resource.replace('/', '-') + str(missing))
                    try:
                        with self.assertRaises(ValueError):
                            Worker(destination, 'lattice-proposal', self.task, lattice_context=self.root / 'run')
                        self.assertFalse(destination.exists())
                    finally:
                        fixture_file(path).write_bytes(raw)

    def test_continuation_preserves_a_registered_invalid_definition(self):
        from autotqft.realization.study_handoff import reopen_lattice_run
        self.write('model.json', '{}')
        self.write('source.md', 'An explicitly invalid definition is retained evidence.')
        original = self.call('propose', model='model.json', source='source.md', assembly_notes=['Invalid control.'])
        self.worker.checkpoint(); self.worker.close()
        self.worker = Worker(self.root / 'resumed', 'lattice-proposal', self.task, lattice_context=self.root / 'run')
        self.assertEqual(self.worker.lattice_session.ledger['revisions'][0]['status'], 'definition_invalid')
        self.assertEqual(json.loads(self.call('read', resource='revisions/r0001/record.json')['text'])['reason'], original['reason'])
        self.write('model.json', fixture_file(EXAMPLE).read_text())
        self.assertEqual(self.call('propose', model='model.json', source='source.md', assembly_notes=['Corrected.'])['revision'], 'r0002')
        self.worker.checkpoint()
        self.assertEqual([r['status'] for r in reopen_lattice_run(self.root / 'resumed')['revisions']],
                         ['definition_invalid', 'definition_valid_proposal'])

    def test_large_coordinate_keys_use_the_same_bounded_exact_pages(self):
        coordinates = {"coordinate-%05d" % i: {"exact": [i, "1/2"]} for i in range(9360)}
        written = self.write("coordinates.json", json.dumps({"F": coordinates}))
        resource = written["resource"]
        first = self.call("read", resource=resource, json_path=["F"], characters=1)
        self.assertEqual(first["member_count"], len(coordinates))
        self.assertNotIn("member_keys", first)
        self.assertLess(len(json.dumps(first)), 512)
        pages, offset = [], 0
        while offset is not None:
            page = self.call("read", resource=resource, json_path=["F"],
                             keys_only=True, characters=7000, offset=offset)
            self.assertLessEqual(len(page["text"]), 7000)
            self.assertEqual(page["sha256"], first["sha256"])
            pages.append(page["text"])
            offset = page["next_offset"]
        self.assertEqual(json.loads("".join(pages)), list(coordinates))
        exact = self.call("read", resource=resource, json_path=["F", "coordinate-09359"])
        self.assertEqual(json.loads(exact["text"]), coordinates["coordinate-09359"])
        for args in ({"keys_only": True}, {"json_path": ["F", "coordinate-09359", "exact"], "keys_only": True}):
            with self.assertRaises(WorkerRefused):
                self.call("read", resource=resource, **args)

    def test_resource_pages_reuse_only_the_immutable_text_view(self):
        from autotqft.realization import resource_read
        text = "α🙂Z" * 6000
        raw = text.encode()
        expected = hashlib.sha256(raw).hexdigest()
        def page(value, **params):
            return resource_read.text_page(value, params, default_characters=4000, max_characters=8000)
        pieces, offset = [], 0
        with patch.object(resource_read.hashlib, "sha256", wraps=hashlib.sha256) as digest:
            while offset is not None:
                result = page(raw, offset=offset)
                self.assertEqual((result["sha256"], result["byte_count"]), (expected, len(raw)))
                pieces.append(result["text"])
                offset = result["next_offset"]
            self.assertEqual(digest.call_count, 1)
            # A changed payload is not a cache hit, even at identical length.
            changed = page(raw.replace(b"Z", b"Y", 1))
            self.assertNotEqual(changed["sha256"], expected)
            page(raw)  # The intervening resource evicts the single old view.
            self.assertEqual(digest.call_count, 3)
        self.assertEqual("".join(pieces), text)
        mutable = bytearray(b"first")
        self.assertEqual(page(mutable)["text"], "first")
        mutable[:] = b"other"
        self.assertEqual(page(mutable)["text"], "other")
        with self.assertRaises(ValueError):
            page(b"\xff")
        self.assertEqual(resource_read._text_and_digest.cache_info().currsize, 1)

    def test_binary_reference_survives_freeze_confined_use_and_history(self):
        import io
        import numpy as np
        from autotqft.realization.construction_research import prepare_construction_task
        buffer = io.BytesIO()
        np.savez(buffer, values=np.array([1., 2., 3.], dtype=np.float64))
        raw = buffer.getvalue()
        manifest, inputs, _ = lattice_task.read_task(self.task)
        files = {e["name"]: (e["kind"], inputs[e["name"]]) for e in manifest["files"]}
        name = lattice_task.reference_name("original/arrays.npz", raw, prefix="data")
        files[name] = ("reference", raw)
        task = self.root / "binary-task"
        lattice_task.freeze_task(task, role="lattice_proposer", files=files)
        self.worker = Worker(self.root / "binary-run", "lattice-proposal", task)
        with self.assertRaisesRegex(WorkerRefused, "Binary resource"):
            self.call("read", resource="inputs/"+name)
        self.write("inspect.txt", "import json, os, numpy as np\nfrom pathlib import Path\n"
            "with np.load('input.bin', allow_pickle=False) as data:\n"
            "    result = {'sum': float(data['values'].sum()), 'dtype': str(data['values'].dtype)}\n"
            "Path(os.environ['RESEARCH_OUTPUT'], 'summary.json').write_text(json.dumps(result))\n")
        result = self.call("calculate", code="inspect.txt", inputs=[{"name": "input.bin", "resource": "inputs/"+name}],
                           outputs=["summary.json"])
        self.assertEqual(result["status"], "completed")
        key = next(f["resource"] for f in result["files"] if f["resource"].endswith("output-summary.json"))
        self.assertEqual(json.loads(self.call("read", resource=key)["text"]), {"sum": 6., "dtype": "float64"})
        from autotqft.realization.proposal_check_program import prepare_check_task
        check_task = self.root / "binary-check-task"
        prepare_check_task(check_task, brief="Read the original arrays; no physical inference.",
            subjects={"principle_binding": ("principle.json", b"{}")}, references=[(name, raw)])
        checker = Worker(self.root / "binary-check-run", "proposal-check", check_task=check_task)
        code = self.worker.lattice_session.drafts["inspect.txt"].decode()
        checker.dispatch("proposal-check.write", {"name": "inspect.txt", "text": code})
        checked = checker.dispatch("proposal-check.calculate", {"code": "inspect.txt",
            "inputs": [{"name": "input.bin", "resource": "inputs/"+name}], "outputs": ["summary.json"]})
        self.assertEqual(checked["status"], "completed")
        self.worker.checkpoint()
        history = self.root / "binary-history"
        prepare_construction_task(history, base_task=self.task, research_run=self.root / "binary-run")
        _, reopened, _ = lattice_task.read_task(history)
        self.assertIn(raw, reopened.values())
        for kind in ("category", "brief", "proposal_check"):
            with self.assertRaises(ValueError):
                lattice_task.freeze_task(self.root / ("invalid-"+kind), role="lattice_proposer", files={
                    **files, "bad.bin": (kind, raw)})

    def test_exact_arithmetic_source_executes_and_reuses_its_original_embedding(self):
        from autotqft.realization.construction_research import prepare_construction_task
        from autotqft.realization.proposal_check_program import prepare_check_task
        helper = self.worker.lattice_session.resources["inputs/exact-algebraic.txt"]
        self.assertEqual(helper, (fixture_file(REPO / lattice_task.REFERENCES["exact-algebraic.txt"])).read_bytes())
        code = (
            "import json, os, runpy, sympy as s\nfrom pathlib import Path\n"
            "a=runpy.run_path('algebra.txt')\n"
            "rows=json.loads(Path('values.json').read_text())\n"
            "values=[a['decode'](row['literal']) for row in rows]\n"
            "result={'roundtrip':[a['serialize'](v) for v in values],\n"
            " 'residuals':[a['zero_status'](v-s.sympify(row['expected'])) for v,row in zip(values,rows)],\n"
            " 'symbolic':a['zero_status'](s.Symbol('x')),\n"
            " 'approximate':a['zero_status'](s.Float('0.01'))}\n"
            "field=a['Field']([s.sqrt(2),s.I])\n"
            "result['field_identity']=(field(s.sqrt(2)+s.I)*field(s.sqrt(2)-s.I)==field(3))\n"
            "Path(os.environ['RESEARCH_OUTPUT'],'result.json').write_text(json.dumps(result))\n")
        def root(coeffs, index):
            return dict(coeffs=coeffs, root_order="real_imag_lex_exact@v1", root_index=index)
        rows = [
            dict(literal=root([-2, 0, 1], 2), expected="sqrt(2)"),
            dict(literal={"rat": [1, 3]}, expected="1/3"),
            dict(literal=root([1, 1, 1, 1, 1], 1), expected="exp(-4*pi*I/5)"),
            dict(literal=root([1, 0, 0, 0, 1], 1), expected="-(1+I)/sqrt(2)"),
            dict(literal=root([1, 0, 0, 0, 0, 0, 0, 0, 1], 1), expected="exp(-7*pi*I/8)"),
        ]
        self.write("arithmetic.txt", code)

        def calculate(worker, program, source, selected):
            worker.dispatch("lattice-proposal.write", {"name": "values.json", "text": json.dumps(selected)})
            result = worker.dispatch("lattice-proposal.calculate", {"code": program, "seconds": 60,
                "inputs": [{"name": "algebra.txt", "resource": source},
                           {"name": "values.json", "resource": "drafts/values.json"}],
                "outputs": ["result.json"]})
            return result

        first = calculate(self.worker, "arithmetic.txt", "inputs/exact-algebraic.txt", rows)
        self.assertEqual(first["status"], "completed", first)
        expected = {"roundtrip": [row["literal"] for row in rows], "residuals": ["zero"]*5,
                    "symbolic": "unknown", "approximate": "unknown", "field_identity": True}
        output = next(ref["resource"] for ref in first["files"] if ref["resource"].endswith("/output-result.json"))
        self.assertEqual(json.loads(self.worker.lattice_session.resources[output]), expected)
        self.worker.checkpoint()
        original = {p: fixture_file(p).read_bytes() for p in fixture_tree(self.root / "run") }
        manifest, inputs, _ = lattice_task.read_task(self.task)
        files = {e["name"]: (e["kind"], inputs[e["name"]]) for e in manifest["files"]}
        files["exact-algebraic.txt"] = ("reference", b"raise RuntimeError('Different helper must not replace retained code')\n")
        base = self.root / "changed-helper-task"
        lattice_task.freeze_task(base, role="lattice_proposer", files=files)
        history = self.root / "arithmetic-history"
        prepare_construction_task(history, base_task=base, research_run=self.root / "run")
        successor = Worker(self.root / "successor", "lattice-proposal", history)
        program = successor.dispatch("lattice-proposal.recall", {"kind": "programs"})["matches"][0]
        source = next(ref["resource"] for ref in program["attempts"][0]["files"]
                      if ref["original_resource"].endswith("/input-algebra.txt"))
        changed = deepcopy(rows)
        changed[0]["literal"]["root_index"] = 1
        second = calculate(successor, program["code"]["resource"], source, changed)
        self.assertEqual(second["status"], "completed", second)
        output = next(ref["resource"] for ref in second["files"] if ref["resource"].endswith("/output-result.json"))
        self.assertEqual(json.loads(successor.lattice_session.resources[output]),
                         {**expected, "roundtrip": [row["literal"] for row in changed],
                          "residuals": ["nonzero", "zero", "zero", "zero", "zero"]})
        changed[0]["literal"]["root_index"] = 3
        invalid = calculate(successor, program["code"]["resource"], source, changed)
        self.assertEqual(invalid["status"], "execution_failed", invalid)
        self.assertEqual({p: fixture_file(p).read_bytes() for p in original}, original)

        # Explicit sharing reaches the existing check role, without granting
        # independence to its use of the same arithmetic implementation.
        check_task = self.root / "arithmetic-check-task"
        prepare_check_task(check_task, brief="Check the selected exact scalar identities, not a category or phase.",
            subjects={"principle_binding": ("claim.json", b"{}")},
            references=[("algebra.txt", helper), ("values.json", json.dumps(rows).encode()), ("code.txt", code.encode())])
        checker = Worker(self.root / "arithmetic-check", "proposal-check", check_task=check_task)
        checked = checker.dispatch("proposal-check.calculate", {"code": "inputs/code.txt", "seconds": 60,
            "inputs": [{"name": name, "resource": "inputs/"+name} for name in ("algebra.txt", "values.json")],
            "outputs": ["result.json"]})
        self.assertEqual(checked["status"], "completed", checked)
        output = next(ref["resource"] for ref in checked["files"] if ref["resource"].endswith("/output-result.json"))
        self.assertEqual(json.loads(checker.check_session.resources[output]), expected)

    def test_confined_action_preserves_complex_hopping_fermion_sign_and_full_destinations(self):
        import sympy as sp
        model = {"format": "lattice-model@v2", "units": {"energy": "E", "length": "a"},
            "lattice": {"vectors": [[1]], "basis": [{"id": "A", "position": [0]}]},
            "local_spaces": json.loads(fixture_file(EXAMPLE).read_text())["local_spaces"], "assignment": {"A": "F"},
            "domains": {"bond": {"members": ["a", "b"], "records": [{"id": "one", "members": {
                "a": {"basis": "A", "cell": [0]}, "b": {"basis": "A", "cell": [2]}}}]},
                "middle": {"members": ["a"], "records": [{"id": "one", "members": {
                    "a": {"basis": "A", "cell": [1]}}}]}},
            "terms": [{"id": "hop", "domain": "bond", "coefficient": {"complex": [
                {"rational": [1, 3]}, {"rational": [1, 2]}]},
                "operators": [["F", "c_dag", "a"], ["F", "c", "b"]], "hc": True},
                {"id": "onsite", "domain": "middle", "coefficient": {"sqrt": 2},
                 "operators": [["F", "n", "a"]]}],
            "instance": {"shape": [3], "periodic": [False]}}
        raw = json.dumps(model)
        written = self.write("action-model.json", raw)
        result = self.call("action", model=written["resource"], states=[[0, 1, 1], [0, 0, 0]])
        data = self.action_result(result)
        entries = {tuple(e["ket"]): sp.sympify(e["amplitude"]) for e in data["columns"][0]["entries"]}
        self.assertEqual(entries, {(0, 1, 1): sp.sqrt(2), (1, 1, 0): -sp.Rational(1, 3)-sp.I/2})
        self.assertEqual(data["columns"][1]["entries"], [])
        self.assertEqual(data["full_dimension"], 8)
        self.assertEqual([f["cell"] for f in data["factors"]], [[0], [1], [2]])
        reverse = self.action_result(self.call("action", model="action-model.json", states=[[1, 1, 0]]))
        self.assertEqual(sp.sympify(reverse["columns"][0]["entries"][0]["amplitude"]),
                         -sp.Rational(1, 3)+sp.I/2)
        self.assertNotIn("columns", result["action"])
        self.assertEqual(result["model_binding"], lattice_task.binding(raw.encode()))
        self.assertEqual(result["action"]["phase_assessment"], "not_assessed")
        self.assertIn("not_independent", result["research_authority"])
        # The retained physical definition and source closure survive draft edits.
        self.write("action-model.json", "{}")
        frozen = next(f["resource"] for f in result["files"] if f["resource"].endswith("/input-model.json"))
        replay = self.action_result(self.call("action", model=frozen, states=[[0, 1, 1]]))
        self.assertEqual(replay["columns"][0], data["columns"][0])
        from importlib.resources import files
        for name in ("expressions", "geometry", "operators", "couplings", "model"):
            ref = next(f["resource"] for f in result["files"] if f["resource"].endswith("/input-"+name+".py"))
            self.assertEqual(self.worker.lattice_session.resources[ref], fixture_file(files("autotqft.lattice").joinpath(name+".py")).read_bytes())

    def test_unbounded_boson_cannot_become_a_numerical_candidate(self):
        raw = fixture_file(EXAMPLE.parent / "ordinary-boson.json").read_text()
        self.write("boson.json", raw)
        self.write("source.md", "Canonical bosons with unbounded local occupation.")
        checked = self.call("check", model="boson.json")
        self.assertEqual(checked["status"], "definition_invalid")
        self.assertIn("General-boson occupation spaces are unsupported", checked["reason"])
        for conditions in (None, '{"charges":[]}',
                           '{"charges":[{"sum":{"B":"n0"},"value":2}]}'):
            extra = {}
            if conditions is not None:
                self.write("conditions.json", conditions)
                extra["physical_conditions"] = "conditions.json"
            result = self.call("propose", model="boson.json", source="source.md",
                               assembly_notes=["Unbounded-space rejection control."], **extra)
            self.assertEqual(result["status"], "definition_invalid")
            self.assertEqual(result["phase_assessment"], "not_assessed")
            self.assertIn("General-boson occupation spaces are unsupported", result["reason"])
            prefix = "revisions/" + result["revision"] + "/"
            self.assertEqual(self.call("read", resource=prefix + "model.json")["text"], raw)
            if conditions is not None:
                self.assertEqual(self.call("read", resource=prefix + "physical_conditions.json")["text"], conditions)
            with self.assertRaises(WorkerRefused):
                self.call("decide", action="study", candidate=candidate_ref(self.worker, result["revision"]),
                          reason="Unsupported input cannot be dispatched.", sources=["inputs/brief.md"])
        action = self.action_result(self.call("action", model="boson.json", states=[[[0]] * 9]))
        self.assertEqual(action["status"], "unsupported_or_invalid")
        self.assertNotIn("columns", action)

    def test_action_invalid_state_is_not_a_computed_zero_column(self):
        self.write("model.json", fixture_file(EXAMPLE).read_text())
        for states in ([[0]], [[2]*6]):
            result = self.action_result(self.call("action", model="model.json", states=states))
            self.assertEqual(result["status"], "unsupported_or_invalid")
            self.assertNotIn("columns", result)
        self.write("bad.json", "{}")
        self.assertEqual(self.action_result(self.call("action", model="bad.json", states=[[0]]))["status"],
                         "unsupported_or_invalid")
        for states in ([], [[0]]*17, [[True]], [[-1]], [[0.5]]):
            with self.assertRaises(WorkerRefused):
                self.call("action", model="model.json", states=states)

    def test_action_reads_saved_states_without_retyping_or_changing_bytes(self):
        self.write("model.json", fixture_file(EXAMPLE).read_text())
        states = [[0]*6, [1, 0, 0, 0, 0, 0]]
        raw = "\n" + json.dumps(states, indent=2) + "\n"
        draft = self.write("states.json", raw)
        saved = self.call("action", model="model.json", states=draft["resource"])
        direct = self.call("action", model="model.json", states=states)
        self.assertEqual(self.action_result(saved), self.action_result(direct))
        self.assertEqual(saved["states_resource"], draft["resource"])
        ref = next(x["resource"] for x in saved["files"] if x["resource"].endswith("/input-states.json"))
        self.assertEqual(self.worker.lattice_session.resources[ref], raw.encode())
        self.write("states.json", "[]")
        reopened = self.call("action", model="model.json", states=ref)
        self.assertEqual(self.action_result(reopened), self.action_result(saved))
        with patch("autotqft.backends.confined.isolated_python") as execute:
            for invalid in ("[]", "{}", "[", "[[true]]", "[[-1]]", "[[0.5]]", json.dumps([[0]]*17)):
                self.write("states.json", invalid)
                with self.subTest(invalid=invalid), self.assertRaises(WorkerRefused):
                    self.call("action", model="model.json", states="states.json")
            for invalid in (str(EXAMPLE), "../states.json", "inputs/unknown.json"):
                with self.subTest(resource=invalid), self.assertRaises(WorkerRefused):
                    self.call("action", model="model.json", states=invalid)
            execute.assert_not_called()

    def test_action_preserves_execution_nonresults_and_registered_resource_boundary(self):
        self.write("model.json", fixture_file(EXAMPLE).read_text())
        with patch("autotqft.backends.confined.isolated_python") as isolated:
            for status in ("unavailable", "resource_limit", "implementation_failure"):
                isolated.return_value = ({"status": status}, {"output-action.json": b'{"status":"computed"}'})
                result = self.call("action", model="drafts/model.json", states=[[0]*6])
                self.assertEqual(result["status"], status)
                self.assertNotIn("action", result)
            isolated.reset_mock()
            for ref in (str(EXAMPLE), "../model.json", "inputs/unknown.json"):
                with self.assertRaises(WorkerRefused):
                    self.call("action", model=ref, states=[[0]*6])
            isolated.assert_not_called()

    def test_soft_preferences_share_tools_and_physical_candidate_semantics(self):
        capabilities = self.call("describe")["capabilities"]
        model = fixture_file(EXAMPLE).read_text()
        self.assertEqual(self.call("describe")["research_preference"], "neutral")
        for preference in lattice_task.RESEARCH_PREFERENCES:
            with self.subTest(preference=preference):
                task = self.root / (preference + "-task")
                with patch.object(lattice_task, "read_category_input", return_value=({"fixture": "transport only", "retained_members": {}}, {})):
                    lattice_task.prepare_lattice_task(task, category_root=self.category_root,
                        brief=self.root / "brief.md", preference=preference)
                worker = Worker(self.root / (preference + "-run"), "lattice-proposal", task)
                self.addCleanup(worker.close)
                call = lambda verb, **params: worker.dispatch("lattice-proposal." + verb, params)
                description = call("describe")
                self.assertEqual(description["research_preference"], preference)
                self.assertEqual(description["capabilities"], capabilities)
                call("write", name="model.json", text=model)
                call("write", name="source.md", text="The same noncommuting interacting fermion fixture.")
                record = call("propose", model="model.json", source="source.md",
                    assembly_notes=["Same physical input under each soft preference."])
                self.assertEqual(record["status"], "definition_valid_proposal")
                # A preference is lattice research context, never physical input.
                physical = prepare_numerical_input(load(EXAMPLE))
                self.assertNotIn("research_preference", physical)
                manifest, inputs, _ = lattice_task.read_task(task)
                context = lattice_task.candidate_context(manifest, inputs)
                self.assertEqual(context['research-preference.txt'], ('research_preference', (preference+'\n').encode()))
                call("write", name="research-preference.txt", text="neutral")
                self.assertEqual(call("describe")["research_preference"], preference)
                worker.checkpoint()
                resumed = Worker(self.root / (preference + "-resumed"), "lattice-proposal", task,
                                 lattice_context=worker.run_root)
                self.addCleanup(resumed.close)
                self.assertEqual(resumed.dispatch("lattice-proposal.describe", {})["research_preference"], preference)

    def test_task_preference_is_unambiguous_and_not_a_permission(self):
        manifest, inputs, _ = lattice_task.read_task(self.task)
        files = {e['name']: (e['kind'], inputs[e['name']]) for e in manifest['files']}
        for i, additions in enumerate((
                {'preference.txt': ('research_preference', b'unsupported')},
                {'one.txt': ('research_preference', b'exact'), 'two.txt': ('research_preference', b'neutral')})):
            with self.assertRaisesRegex(ValueError, 'preference'):
                lattice_task.freeze_task(self.root / ('invalid-preference-'+str(i)),
                    role='lattice_proposer', files={**files, **additions})
        task = self.root/'preference-and-permission'
        lattice_task.freeze_task(task, role='lattice_proposer', files={**files,
            'preference.txt': ('research_preference', b'exact'),
            'policy.json': ('research_policy', b'{"literature_access":"disabled"}')})
        worker = Worker(self.root/'preference-and-permission-run', 'lattice-proposal', task)
        self.addCleanup(worker.close)
        description = worker.dispatch('lattice-proposal.describe', {})
        self.assertEqual(description['research_preference'], 'exact')
        self.assertEqual(description['research_policy'], {'literature_access': 'disabled'})

    def test_frozen_research_policy_blocks_retrieval_without_blocking_proposals(self):
        task = self.root / "closed-task"
        with patch.object(lattice_task, "read_category_input", return_value=({"fixture": "transport only", "retained_members": {}}, {})):
            lattice_task.prepare_lattice_task(task, category_root=self.category_root,
                brief=self.root / "brief.md", literature_access="disabled")
        worker = Worker(self.root / "closed-run", "lattice-proposal", task)
        description = worker.dispatch("lattice-proposal.describe", {})
        self.assertEqual(description["research_policy"], {"literature_access": "disabled"})
        self.assertNotIn("search and fetch public arXiv sources", description["capabilities"])
        # A same-named draft cannot change the bound task or elevate its permission.
        worker.dispatch("lattice-proposal.write", {"name": "research-policy.json",
                         "text": '{"literature_access":"enabled"}'})
        with patch("autotqft.realization.lattice_research.search_arxiv", side_effect=AssertionError("No retrieval")), \
                patch("autotqft.realization.lattice_research.fetch_arxiv", side_effect=AssertionError("No fetch")), \
                patch("autotqft.realization.lattice_program.Session.pace_retrieval", side_effect=AssertionError("No wait")):
            for name, params in [("search", {"query": "all:lattice"}), ("fetch", {"arxiv_id": "0001.00001"})]:
                result = worker.dispatch("lattice-proposal." + name, params)
                self.assertEqual(result["status"], "unavailable")
                self.assertEqual(result["reason"], "literature_disabled_by_task_policy")
                self.assertEqual(result["request"], params)
                self.assertEqual(result["files"], [])
        worker.dispatch("lattice-proposal.write", {"name": "model.json", "text": fixture_file(EXAMPLE).read_text()})
        worker.dispatch("lattice-proposal.write", {"name": "source.md", "text": "Transport fixture, source fidelity unchecked."})
        candidate = worker.dispatch("lattice-proposal.propose", {"model": "model.json", "source": "source.md",
            "assembly_notes": ["Retrieval permission imposes no exact-solvability requirement."]})
        self.assertEqual(candidate["status"], "definition_valid_proposal")
        self.assertEqual(candidate["phase_assessment"], "not_assessed")
        self.assertEqual(lattice_task.read_task(task)[1]["research-policy.json"],
                         b'{\n  "literature_access": "disabled"\n}\n')

    def test_legacy_and_explicitly_enabled_research_keep_retrieval(self):
        manifest, inputs, raw = lattice_task.read_task(self.task)
        files = {e["name"]: (e["kind"], inputs[e["name"]]) for e in manifest["files"]}
        files["access.json"] = ("research_policy", b'{"literature_access":"enabled"}')
        lattice_task.freeze_task(self.root / "enabled-task", role="lattice_proposer", files=files)
        enabled = Worker(self.root / "enabled-run", "lattice-proposal", self.root / "enabled-task")
        for worker in [self.worker, enabled]:
            self.assertEqual(worker.dispatch("lattice-proposal.describe", {})["research_policy"]["literature_access"], "enabled")
            with patch("autotqft.realization.lattice_research.search_arxiv", return_value=({"status": "retrieved"}, {})) as retrieve:
                self.assertEqual(worker.dispatch("lattice-proposal.search", {"query": "transport fixture"})["status"], "retrieved")
                retrieve.assert_called_once()
        self.assertEqual(lattice_task.read_task(self.task), (manifest, inputs, raw))

    def test_research_policy_rejects_ambiguous_or_malformed_inputs(self):
        manifest, inputs, _ = lattice_task.read_task(self.task)
        original = {e["name"]: (e["kind"], inputs[e["name"]]) for e in manifest["files"]}
        for i, raw in enumerate([b'{}', b'[]', b'{"literature_access":[]}', b'{"literature_access":true}',
                b'{"literature_access":"maybe"}', b'{"literature_access":"disabled","extra":1}',
                b'{"literature_access":"disabled","literature_access":"enabled"}']):
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                lattice_task.freeze_task(self.root / str(i), role="lattice_proposer",
                    files={**original, "access.json": ("research_policy", raw)})
            self.assertFalse((self.root / str(i)).exists())
        with self.assertRaisesRegex(ValueError, "at most one"):
            lattice_task.freeze_task(self.root / "duplicate", role="lattice_proposer", files={**original,
                "one.json": ("research_policy", b'{"literature_access":"enabled"}'),
                "two.json": ("research_policy", b'{"literature_access":"disabled"}')})

    def test_confined_algebra_results_keep_source_scope_and_nonresults(self):
        from autotqft.backends.operator_algebra_test import problem, local
        p = problem(1)
        p['relations'] = [{'left': {'commutator': [local(0,'X'),local(0,'Z')]}, 'right':0}]
        self.write('relation.json',json.dumps(p))
        check = self.call('algebra_check',problem='relation.json')
        self.assertEqual(check['status'],'completed')
        self.assertEqual(check['algebra']['status'],'relations_do_not_hold')
        self.assertEqual(check['algebra']['phase_assessment'],'not_assessed')
        p['unknown'] = {'name':'Q','basis':[local(0,'X'),local(0,'Z')]}
        p['relations'] = [{'left':{'commutator':['Q',local(0,'Z')]},'right':0}]
        self.write('linear.json',json.dumps(p))
        result = self.call('algebra_solve',problem='linear.json')
        self.assertEqual(result['algebra']['operator_freedom_dimension'],1)
        self.assertEqual(self.worker.lattice_session.ledger['revisions'],[])
        frozen = self.worker.lattice_session.resources[check['resource']]
        self.write('relation.json','{}')
        self.assertEqual(self.worker.lattice_session.resources[check['resource']],frozen)

    def test_confined_expansion_preserves_interactions_and_rejects_unchecked_relations(self):
        p = {"spaces": {"f": {"parity": [1, -1], "operators": {"c": [[0, 1], [0, 0]]}}},
             "sites": ["f"]*3, "operators": {
                 "hopping": {"product": [{"adjoint": {"local": [0, "c"]}}, {"local": [2, "c"]}]},
                 "density": {"product": [{"adjoint": {"local": [0, "c"]}}, {"local": [0, "c"]},
                                         {"adjoint": {"local": [2, "c"]}}, {"local": [2, "c"]}]}}}
        self.write("operators.json", json.dumps(p))
        result = self.call("algebra_expand", problem="operators.json")
        self.assertEqual(result["status"], "completed")
        expanded = result["algebra"]
        self.assertEqual(expanded["status"], "expanded")
        self.assertEqual(expanded["operators"]["hopping"]["support"], [0, 1, 2])
        self.assertEqual(expanded["operators"]["density"]["support"], [0, 2])
        self.assertEqual(expanded["phase_assessment"], "not_assessed")
        self.assertEqual(self.worker.lattice_session.ledger["revisions"], [])
        p["relations"] = [{"left": 1, "right": 0}]
        self.write("operators.json", json.dumps(p))
        rejected = self.call("algebra_expand", problem="operators.json")
        self.assertEqual(rejected["algebra"]["status"], "unsupported_or_invalid")
        self.assertNotIn("operators", rejected["algebra"])

    def test_confined_clock_algebra_keeps_positive_and_negative_relations_without_a_model(self):
        from autotqft.backends.operator_algebra_test import clock_problem
        self.write("clock.json", json.dumps(clock_problem(3)))
        result = self.call("algebra_check", problem="clock.json")
        self.assertEqual(result["status"], "completed")
        self.assertEqual(result["algebra"]["status"], "relations_do_not_hold")
        self.assertEqual([r["holds"] for r in result["algebra"]["relations"]], [True, False])
        self.assertEqual(result["algebra"]["phase_assessment"], "not_assessed")
        self.assertEqual(self.worker.lattice_session.ledger["revisions"], [])

    def test_analytical_products_reopen_without_the_worker_or_scientific_reexecution(self):
        import os
        import subprocess
        import sys
        from autotqft.lattice.research import decide
        from autotqft.realization.lattice_task import binding
        source = {'resource': 'inputs/brief.md', **binding(b'Original question')}
        choice = decide(action='research', reason='Resolve a physical assumption.', sources=[source])
        self.assertEqual(choice['action'], 'research')
        self.assertNotIn('candidate', choice)
        self.assertIn('not_a_scientific_verdict', choice['decision_authority'])
        final = self.call('decide', action='stop', stop_kind='complete_episode',
                          reason='Retain the unresolved analytical result.', sources=['inputs/category.json'])
        self.worker.checkpoint()
        read = subprocess.run([sys.executable, '-B', '-c',
            "import sys; from autotqft.realization.study_handoff import reopen_lattice_run; "
            "v=reopen_lattice_run(sys.argv[1]); "
            "assert v['decision']['action']=='stop'; "
            "assert v['decision']['stop_kind']=='complete_episode'; "
            "assert not v['revisions']; "
            "assert 'autotqft.dshworker' not in sys.modules; "
            "assert 'autotqft.realization.lattice_program' not in sys.modules", str(self.worker.run_root)],
            env={**os.environ, 'PYTHONPATH': str(REPO / 'prototype')}, capture_output=True, text=True)
        self.assertEqual(read.returncode, 0, read.stderr)
        from autotqft.realization.study_handoff import reopen_lattice_run
        record = self.worker.lattice_session.root / final['resource']
        fixture_file(record).write_bytes(fixture_file(record).read_bytes() + b' ')
        with self.assertRaisesRegex(ValueError, 'Changed (research artifact|selected candidate resource)'):
            reopen_lattice_run(self.worker.run_root)

    def test_invalid_revision_correction_and_distinct_feedback_survive(self):
        source = "H = the separately reviewed square-fermion source formula.\n"
        self.write("source.md", source)
        self.write("model.json", '{"format":"not-lattice-v2"}')
        self.assertEqual(self.call("check", model="model.json")["status"], "definition_invalid")
        # A model that fills every advertised field sends empty optional arguments; an
        # initial submission must not need a predecessor placeholder.
        bad = self.call("propose", model="model.json", source="source.md", assembly_notes=["Initial attempt."],
                        predecessor="", change_reason="")
        self.assertEqual(bad["status"], "definition_invalid")
        self.assertEqual(bad["revision"], "r0001")
        self.call('write', name='repair.md', text='Repair the invalid definition before selecting a numerical study.', freeze=True)
        self.write("model.json", fixture_file(EXAMPLE).read_text())
        checked = self.call("check", model="model.json", resolved=True)
        self.assertEqual(checked["status"], "definition_valid")
        self.assertEqual(checked["full_dimension"], 64)
        self.assertEqual(checked["source_fidelity"], "not_checked")
        good = self.call("propose", model="model.json", source="source.md",
                         assembly_notes=["Preserve the ordered fermionic products and occurrence fields."],
                         predecessor=bad["revision"], change_reason="Repair the definition format.")
        self.assertEqual(good["status"], "definition_valid_proposal")
        self.assertEqual(good["phase_assessment"], "not_assessed")
        for result, expected in [(bad, 3), (good, 5)]:
            self.assertEqual(len(result["read_resources"]), expected)
            for ref in result["read_resources"]:
                read = self.call("read", resource=ref["resource"])
                self.assertEqual({k: read[k] for k in ("sha256", "byte_count")},
                                 {k: ref[k] for k in ("sha256", "byte_count")})
            stored = json.loads(self.call("read", resource=result["read_resources"][0]["resource"])["text"])
            self.assertEqual(stored, {key: value for key, value in result.items()
                                     if key not in {"read_resources", "authority"}})
        original = self.call("read", resource="revisions/r0001/model.json")["text"]
        self.assertEqual(json.loads(original)["format"], "not-lattice-v2")
        self.write("model.json", "{}")
        good_bytes = self.call("read", resource="revisions/r0002/model.json")["text"]
        self.assertEqual(good_bytes, fixture_file(EXAMPLE).read_text())
        feedback = ["inputs/blind.json", "inputs/aware.json"]
        decision = self.worker.dispatch('lattice-proposal.decide', {'action': 'study', 'stop_kind': 'pause', 'reason': 'Retain both analyses and leave the phase unresolved.', 'candidate': candidate_ref(self.worker, good['revision']), 'sources': feedback})
        self.assertEqual([r["resource"] for r in decision["sources"]], feedback)
        # A stop qualifier on a non-stop decision is recorded as ignored, not refused.
        self.assertEqual(decision["action"], "study")
        self.assertNotIn("stop_kind", decision)
        self.assertEqual(decision["ignored_inputs"], ["stop_kind"])
        self.worker.checkpoint()
        ledger = json.loads((fixture_file(self.root / "run/worker/ledger.json")).read_text())
        self.assertEqual(ledger["candidates"], [])
        self.assertEqual(ledger["validations"], [])
        self.assertEqual(ledger["lattice_proposal"]["responses"], [])
        self.assertIsNotNone(ledger["lattice_proposal"]["decision"])
        proposal = json.loads(self.call("read", resource="revisions/r0002/proposal.json", characters=100000)["text"])
        self.assertNotIn("category_input", proposal)
        category = self.worker.lattice_session.resources["inputs/category.json"]
        self.assertEqual(proposal["category_resource"],
                         {"resource": "inputs/category.json", **lattice_task.binding(category)})
        self.assertEqual(proposal["assembly"]["source_fidelity"], "requires_separate_conformance_or_review")
        # The definition still passes through the existing physical-only
        # numerical input, with exact action unchanged; no solver is called.
        source_model = interpret(load(EXAMPLE))
        consumer = interpret(prepare_numerical_input(load(EXAMPLE)))
        for state in source_model.full_basis():
            self.assertEqual(source_model.column(state), consumer.column(state))

    def test_revisions_reference_complete_category_without_repeating_its_payload(self):
        category = lattice_task.json_text({'fixture': 'transport-only category',
            'data': ['retained exact input '*4096, 2**70+1]}).encode()
        task = self.root/'large-category-input'
        lattice_task.freeze_task(task, role='lattice_proposer', files={
            'category.json': ('category', category), 'brief.md': ('brief', b'Transport control.')})
        worker = Worker(self.root/'large-category-run', 'lattice-proposal', task)
        worker.dispatch('lattice-proposal.write', {'name': 'model.json', 'text': fixture_file(EXAMPLE).read_text()})
        worker.dispatch('lattice-proposal.write', {'name': 'source.md', 'text': 'A formula transport control.'})
        for i in range(3):
            result = worker.dispatch('lattice-proposal.propose', {'model': 'model.json',
                'source': 'source.md', 'assembly_notes': ['Retain this scoped revision.']})
            raw = worker.lattice_session.resources['revisions/'+result['revision']+'/proposal.json']
            proposal = json.loads(raw)
            self.assertNotIn('category_input', proposal)
            self.assertEqual(proposal['category_resource'],
                {'resource': 'inputs/category.json', **lattice_task.binding(category)})
            self.assertLess(len(raw), len(category)//4)
        page = worker.dispatch('lattice-proposal.read', {'resource': 'inputs/category.json',
            'json_path': ['data', 1]})
        self.assertEqual(json.loads(page['text']), 2**70+1)
        self.assertEqual((fixture_file(task/'category.json')).read_bytes(), category)

    def test_generated_model_can_be_checked_and_submitted_without_retyping(self):
        raw = fixture_file(EXAMPLE).read_bytes()
        self.write("seed.json", raw.decode())
        code = self.write("generate.txt", "import os\nfrom pathlib import Path\n"
                   "out = Path(os.environ['RESEARCH_OUTPUT'])\n"
                   "(out / 'model.json').write_bytes(Path('seed.json').read_bytes())\n"
                   "(out / 'source.md').write_text('Transport fixture; source fidelity unresolved.\\n')\n"
                   "(out / 'invalid.json').write_text('{}\\n')\n")
        calculation = self.call("calculate", code=code["resource"],
            inputs=[{"name": "seed.json", "resource": "drafts/seed.json"}],
            outputs=["model.json", "source.md", "invalid.json"])
        self.assertEqual(calculation["status"], "completed")
        self.assertEqual(calculation["code_binding"], {k: code[k] for k in ("sha256", "byte_count")})
        before = len(self.worker.lattice_session.ledger["research"])
        for key in ("../generate.txt", "drafts/../generate.txt", "drafts/drafts/generate.txt",
                    "/generate.txt", "inputs/missing-program.txt"):
            with self.subTest(code=key), self.assertRaises(WorkerRefused):
                self.call("calculate", code=key)
        self.assertEqual(len(self.worker.lattice_session.ledger["research"]), before)
        prefix = calculation["resource"].rsplit("/", 1)[0] + "/"
        model_ref, source_ref = prefix + "output-model.json", prefix + "output-source.md"
        self.write("seed.json", "{}")
        checked = self.call("check", model=model_ref)
        self.assertEqual(checked["status"], "definition_valid")
        self.assertEqual(checked["model_binding"], lattice_task.binding(raw))
        self.assertEqual(checked["physical_constraints"], "not_checked")
        proposal = self.call("propose", model=model_ref, source=source_ref,
                             assembly_notes=["Retain generated bytes directly."])
        self.assertEqual(proposal["status"], "definition_valid_proposal")
        self.assertEqual(proposal["phase_assessment"], "not_assessed")
        self.assertEqual(self.worker.lattice_session.resources["revisions/r0001/model.json"], raw)
        self.assertEqual(self.worker.lattice_session.resources["revisions/r0001/source.md"],
                         self.worker.lattice_session.resources[source_ref])
        self.assertEqual(self.call("check", model=prefix + "output-invalid.json")["status"],
                         "definition_invalid")
        invalid = self.call("propose", model=prefix + "output-invalid.json", source=source_ref,
                            assembly_notes=["Keep the invalid generated attempt."])
        self.assertEqual(invalid["status"], "definition_invalid")
        self.assertEqual(self.worker.lattice_session.resources["revisions/r0002/model.json"], b"{}\n")
        self.write("draft.json", raw.decode())
        self.assertEqual(self.call("check", model="drafts/draft.json")["model_binding"],
                         lattice_task.binding(raw))
        self.write("source.md", "A separate source draft.")
        draft = self.call("propose", model="drafts/draft.json", source="drafts/source.md",
                          assembly_notes=["Explicit draft identifiers are also accepted."])
        self.assertEqual(draft["status"], "definition_valid_proposal")

    def test_document_references_do_not_open_unregistered_files(self):
        session = self.worker.lattice_session
        unregistered = session.root / "unregistered.json"
        fixture_file(unregistered).write_bytes(fixture_file(EXAMPLE).read_bytes())
        self.write("model.json", fixture_file(EXAMPLE).read_text())
        self.write("source.md", "Source fixture.")
        for key in ("unregistered.json", str(unregistered), "../unregistered.json",
                    "drafts/../unregistered.json", "inputs/../category.json",
                    "research/9999/output-model.json"):
            with self.subTest(reference=key):
                with self.assertRaises(WorkerRefused):
                    self.call("check", model=key)
                with self.assertRaises(WorkerRefused):
                    self.call("propose", model=key, source="source.md", assembly_notes=["Unavailable."])
                with self.assertRaises(WorkerRefused):
                    self.call("propose", model="model.json", source=key, assembly_notes=["Unavailable."])
        self.assertEqual(session.ledger["revisions"], [])

    def test_role_cannot_reach_category_verification_or_arbitrary_files(self):
        advertised = self.worker.hello({})["programs"]
        self.assertEqual([(p["name"], p["coordinate"]) for p in advertised], [("lattice-proposal", "lattice")])
        self.assertEqual([p["name"] for p in self.worker.list_programs({})["programs"]], ["lattice-proposal"])
        for method in ("finite-symmetry.describe", "finite-symmetry.validate", "method-development.propose_method", "numerical.solve"):
            with self.subTest(method=method), self.assertRaises(WorkerRefused):
                self.worker.dispatch(method, {})
        for name in ("../brief.md", "/tmp/other.json", "inputs/category.json", "a.py", "a..json"):
            with self.subTest(name=name), self.assertRaises(WorkerRefused):
                self.write(name, "cannot write here")
        for key in ("../inputs.json", str(self.task / "category.json"), "inputs/../category.json", "worker/ledger.json"):
            with self.subTest(key=key), self.assertRaises(WorkerRefused):
                self.call("read", resource=key)
        with self.assertRaises(WorkerRefused):
            self.call("write", name="x.md", text="x", extra="hidden")
        with self.assertRaises(WorkerRefused):
            self.call("read", resource="inputs/category.json", offset=-1)
        category = Worker(self.root / "category-run", "free-exploration")
        self.assertNotIn("lattice-proposal", [p["name"] for p in category.hello({})["programs"]])
        with self.assertRaises(WorkerRefused):
            category.dispatch("lattice-proposal.read", {"resource": "inputs/category.json"})

    def test_snapshot_and_explicit_pagination(self):
        key = "inputs/brief.md"
        original = self.call("read", resource=key)["text"]
        (fixture_file(self.task / "brief.md")).write_text("An external edit after session start.\n")
        pieces, offset = [], 0
        while offset is not None:
            part = self.call("read", resource=key, offset=offset, characters=7)
            pieces.append(part["text"])
            offset = part["next_offset"]
        self.assertEqual("".join(pieces), original)
        with self.assertRaisesRegex(ValueError, "Changed research artifact|bytes changed"):
            lattice_task.read_task(self.task)
        from autotqft.lattice import materials
        with self.assertRaisesRegex(ValueError, "Changed research artifact"):
            materials.read(self.root / "run/lattice", "inputs/brief.md")

    def test_json_navigation_preserves_whole_resource_and_complete_selected_values(self):
        # Real manifest semantics differ from an invented resources/key map.
        manifest = self.call("read", resource="inputs/inputs.json", json_path=[], characters=1)
        self.assertEqual(manifest["member_count"], 2)
        keys = self.call("read", resource="inputs/inputs.json", json_path=[], keys_only=True)
        self.assertEqual(set(json.loads(keys["text"])), {"role", "files"})
        rows = self.call("read", resource="inputs/inputs.json", json_path=["files"])
        first = self.call("read", resource="inputs/inputs.json", json_path=["files", 0, "name"])
        self.assertEqual(json.loads(first["text"]), json.loads(rows["text"])[0]["name"])
        raw = json.dumps({"F": [{"label": "α/0", "value": ["1/2", "-i"], "note": "x"*17000}],
                          "failed_checks": ["counterexample"], "null_value": None}, ensure_ascii=False)
        written = self.write("navigation.json", raw)
        original = self.worker.lattice_session.drafts["navigation.json"]
        pieces, offset = [], 0
        while offset is not None:
            page = self.call("read", resource=written["resource"], json_path=["F", 0],
                             offset=offset, characters=7500)
            self.assertEqual({k: page[k] for k in ("sha256", "byte_count")},
                             {k: written[k] for k in ("sha256", "byte_count")})
            pieces.append(page["text"])
            offset = page["next_offset"]
        self.assertEqual(json.loads("".join(pieces)), json.loads(raw)["F"][0])
        self.assertGreater(len(pieces), 2)
        self.assertEqual(json.loads(self.call("read", resource=written["resource"],
            json_path=["failed_checks"])["text"]), ["counterexample"])
        self.assertIsNone(json.loads(self.call("read", resource=written["resource"],
            json_path=["null_value"])["text"]))
        for path in (["missing"], ["F", "0"], ["F", True], ["F", -1], ["F", 1], ["F", 0, "value", "../outside"]):
            with self.subTest(path=path), self.assertRaises(WorkerRefused):
                self.call("read", resource=written["resource"], json_path=path)
        self.assertEqual(original, self.worker.lattice_session.drafts["navigation.json"])

    def test_multiple_json_paths_keep_each_exact_page_and_refuse_missing_evidence(self):
        value = {"failed_checks": ["counterexample"], "F": [{"note": "α"*18000}],
                 "null_value": None, "path": "inputs/category.json"}
        written = self.write("selections.json", json.dumps(value, ensure_ascii=False))
        key = written["resource"]
        paths = [[], ["F", 0], ["failed_checks"], ["null_value"], ["path"], ["failed_checks"]]
        batch = self.call("read", resource=key, json_paths=paths, characters=7000)
        expected = [self.call("read", resource=key, json_path=path, characters=7000) for path in paths]
        self.assertEqual([{"authority": batch["authority"], "resource": batch["resource"], **page}
                          for page in batch["selections"]], expected)
        self.assertEqual({k: batch[k] for k in ("sha256", "byte_count")},
                         {k: written[k] for k in ("sha256", "byte_count")})
        page = batch["selections"][1]
        parts = [page["text"]]
        while page["next_offset"] is not None:
            page = self.call("read", resource=key, json_path=page["json_path"],
                             offset=page["next_offset"], characters=7000)
            parts.append(page["text"])
        self.assertEqual(json.loads("".join(parts)), value["F"][0])
        self.assertIsNone(json.loads(batch["selections"][3]["text"]))
        self.assertEqual(json.loads(batch["selections"][4]["text"]), "inputs/category.json")
        for extra in ({"json_paths": [["failed_checks"], ["absent"]]},
                      {"json_paths": [[]], "json_path": []}, {"json_paths": []},
                      {"json_paths": [[]]*9}, {"json_paths": [["F", True]]},
                      {"json_paths": [["F", -1]]}, {"json_paths": ["F"]}):
            with self.subTest(extra=extra), self.assertRaises(WorkerRefused):
                self.call("read", resource=key, **extra)
        for hidden in ("../outside.json", "/etc/passwd", "inputs/not-supplied.json"):
            with self.subTest(hidden=hidden), self.assertRaises(WorkerRefused):
                self.call("read", resource=hidden, json_paths=[[]])
        # Unknown/ambiguous JSON cannot yield a successful subset.
        for i, raw in enumerate(('{"x":1,"x":2}', '{"x":NaN}', 'not JSON')):
            bad = self.write("bad-batch-%d.txt" % i, raw)["resource"]
            with self.assertRaises(WorkerRefused):
                self.call("read", resource=bad, json_paths=[[], ["x"]])

    def test_ambiguous_or_invalid_json_remains_readable_as_original_text_only(self):
        for i, raw in enumerate(('{"a":1,"a":2}', '{"a":NaN}', '{"a":Infinity}', 'Not JSON')):
            written = self.write("invalid-%d.txt" % i, raw)
            self.assertEqual(self.call("read", resource=written["resource"])["text"], raw)
            with self.subTest(raw=raw), self.assertRaises(WorkerRefused):
                self.call("read", resource=written["resource"], json_path=[])
        # Navigating a value that happens to name a file never follows it.
        written = self.write("indirect.json", '{"path":"inputs/category.json"}')
        page = self.call("read", resource=written["resource"], json_path=["path"])
        self.assertEqual(json.loads(page["text"]), "inputs/category.json")

    def test_no_symlink_input_or_draft_escape(self):
        path = self.task / "brief.md"
        raw = fixture_file(path).read_bytes()
        fixture_file(path).unlink()
        path.symlink_to(self.root / "brief.md")
        with self.assertRaisesRegex(ValueError, "regular files"):
            lattice_task.read_task(self.task)
        outside = self.root / "untouched.md"
        fixture_file(outside).write_bytes(raw)
        self.write("x.md", "first")
        path = self.root / "run/lattice/drafts/x.md"
        fixture_file(path).unlink()
        path.symlink_to(outside)
        with self.assertRaises(WorkerRefused):
            self.write("x.md", "overwrite")
        self.assertEqual(fixture_file(outside).read_bytes(), raw)
        self.write("Model.json", "{}")
        with self.assertRaises(WorkerRefused):
            self.write("model.json", "case alias")

    def test_exact_json_reader_and_non_verdict_boundaries(self):
        for raw in ('{"format":"lattice-model@v2","format":"x"}', '{"n":NaN}', '[]', '{'):
            self.write("model.json", raw)
            self.assertEqual(self.call("check", model="model.json")["status"], "definition_invalid")
        self.write("model.json", fixture_file(EXAMPLE).read_text())
        self.write("source.md", "A deliberately conflicting formula; source fidelity is not a definition check.")
        record = self.call("propose", model="model.json", source="source.md", assembly_notes=["Fidelity unresolved."])
        self.assertEqual(record["status"], "definition_valid_proposal")
        self.assertEqual(record["physical_constraints"], "not_checked")
        with self.assertRaises(WorkerRefused):
            self.worker.dispatch('lattice-proposal.decide', {'action': 'accept_phase', 'reason': 'wrong authority', 'candidate': candidate_ref(self.worker, record['revision']), 'sources': []})
        with self.assertRaises(WorkerRefused):
            self.worker.dispatch('lattice-proposal.decide', {'action': 'stop', 'reason': 'missing feedback', 'candidate': candidate_ref(self.worker, record['revision']), 'sources': ['drafts/source.md']})
        self.write("source.md", "   ")
        with self.assertRaises(WorkerRefused) as refusal:
            self.call("propose", model="model.json", source="source.md", assembly_notes=["Missing source."])
        self.assertEqual(refusal.exception.cls, "invalid_request")
        self.assertEqual(len(self.worker.ledger["lattice_proposal"]["revisions"]), 1)

    def test_manifest_cannot_mislabel_definition_as_category_verification(self):
        program = Program(REPO / "integrations/dsh/programs/lattice-proposal")
        for mutation in ("coordinate", "output_profile", "verb"):
            manifest = deepcopy(program.manifest)
            if mutation == "coordinate":
                manifest["coordinate"] = "symmetry"
            elif mutation == "output_profile":
                manifest["output_profile"] = "scalar-N/F/R"
            else:
                manifest["verbs"][3]["role"] = "validate"
            self.assertTrue(contract_errors(manifest, PROGRAM_SCHEMA))

    def test_run_accounting_rejects_category_outcomes_in_lattice_sessions(self):
        sample = REPO / "integrations/dsh/contracts/examples/v4_s1_fake_provider.autotqft-dsh-run.json"
        document = json.loads(fixture_file(sample).read_text())
        old_candidates = deepcopy(document["body"]["candidates"])
        body = document["body"]
        body["program"]["coordinate"] = "lattice"
        body["candidates"] = []
        body["validation_requests"] = []
        body["budget"].update(slots=0, max_validation_requests=0, proposal_slots_used=0)
        body["lattice_proposal"] = {
            "input_binding": self.worker.lattice_session.ledger["input_binding"],
            "revisions": [], "response_count": 0, "ledger_artifact": "worker/ledger.json"}
        self.assertTrue(self.worker.validate_run_manifest({"manifest": document})["conforms"])
        body["candidates"] = old_candidates
        self.assertFalse(self.worker.validate_run_manifest({"manifest": document})["conforms"])
        body["candidates"] = []
        del body["lattice_proposal"]
        self.assertFalse(self.worker.validate_run_manifest({"manifest": document})["conforms"])


if __name__ == "__main__":
    unittest.main()
