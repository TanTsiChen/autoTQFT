"""Independent tiny action checks, exact feedback joins and actual revisions.

The category value is transport-only; public retained-category reopening is
qualified separately and in the retained actual-model episode. No synthetic
positive category receipt or phase evidence is created here.
"""

from autotqft.lattice.materials_test import fixture_tree, fixture_file
from autotqft.lattice import materials
from autotqft.realization.lattice_program_test import candidate_ref
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from autotqft.backends import confined
from autotqft.dshworker import Worker, WorkerRefused
from autotqft.lattice.expressions import load
from autotqft.lattice.model import interpret
from autotqft.realization import honeycomb_proposal_check as honeycomb
from autotqft.realization import study_handoff as handoff
from autotqft.realization import research_loop, lattice_research, research_host
from autotqft.realization.lattice_task import (
    TASK_SETTINGS, binding, freeze_task, json_text, read_proposal_check, read_task)


ROOT = Path(__file__).resolve().parents[3]
CATEGORY = {"fixture": "transport only; not verified category evidence"}
SOURCE = "H/E0 = 2*n_A + 5*n_B + 3*n_A*n_B on one cell; n=diag(0,1).\n"


def density_check(model_path, source_path):
    """Independent fixed-formula action on all four states; no eigensolve."""
    model = interpret(load(fixture_file(model_path)))
    if fixture_file(Path(source_path)).read_text() != SOURCE or model.dimension != 4:
        raise ValueError("Outside this test checker's source and finite scope.")
    witnesses = []
    for state in model.full_basis():
        a, b = state
        energy = 2*a + 5*b + 3*a*b
        expected = {state: energy} if energy else {}
        actual = model.column(state)
        if actual != expected:
            witnesses.append({"state": list(state), "expected_energy": energy,
                              "actual_diagonal": str(actual.get(state, 0))})
    return {"subject": {"model_binding": binding(fixture_file(Path(model_path)).read_bytes()),
                        "source_binding": binding(fixture_file(Path(source_path)).read_bytes())},
            "checker": {"name": "independent density-formula test control",
                        "source_binding": binding(fixture_file(Path(__file__)).read_bytes())},
            "checks": [{"id": "density_action", "area": "source_fidelity",
                        "status": "failed" if witnesses else "passed",
                        "claim": "The model expresses H/E0=2*n_A+5*n_B+3*n_A*n_B.",
                        "scope": "Every basis state in the four-dimensional one-cell space.",
                        "findings": {"states_checked": 4, "counterexamples": witnesses}}],
            "phase_assessment": "not_assessed"}


def setup_fixture(root, *, literature_access=None, physical_conditions=None, preference=None):
    """Freeze a definition-valid transcription error using the ordinary writer."""
    root = Path(root)
    files = {
        "category.json": ("category", json_text(CATEGORY).encode()),
        "brief.md": ("brief", b"Explicit transcription-repair control; not a model-discovery experiment.")}
    if literature_access is not None:
        files["access.json"] = ("research_policy", json_text({"literature_access": literature_access}).encode())
    if preference is not None:
        files['preference.txt'] = ('research_preference', preference.encode())
    freeze_task(root / "input", role="lattice_proposer", files=files)
    worker = Worker(root / "proposal", "lattice-proposal", root / "input")
    model = load(ROOT / "harness/contracts/examples/lattice-v2/binary-cell.json")
    model["instance"]["shape"] = [1, 1]
    model["terms"][-1]["coefficient"] = -3
    worker.dispatch("lattice-proposal.write", {"name": "model.json", "text": json_text(model)})
    worker.dispatch("lattice-proposal.write", {"name": "source.md", "text": SOURCE})
    condition_input = {}
    if physical_conditions is not None:
        worker.dispatch('lattice-proposal.write', {'name':'conditions.json', 'text':json_text(physical_conditions)})
        condition_input['physical_conditions'] = 'conditions.json'
    worker.dispatch("lattice-proposal.propose", {"model": "model.json", "source": "source.md",
                    "assembly_notes": ["Deliberately introduced transcription defect for a feedback control."], **condition_input})
    worker.checkpoint()
    revision = root / "proposal/lattice/revisions/r0001"
    review = density_check(revision / "model.json", revision / "source.md")
    (fixture_file(root / "check.json")).write_text(json_text(review))
    return worker, review


class ProposalCheckFeedbackTest(unittest.TestCase):

    def test_automatic_candidate_checks_receive_the_declared_physical_question(self):
        from autotqft.realization.operator_program import Session
        for i, conditions in enumerate((None, {'charges': []},
                                        {'charges': [{'sum': {'Q': 'n'}, 'value': 1}]})):
            with self.subTest(conditions=conditions):
                root = self.root / ('check-scope-' + str(i))
                author, _ = setup_fixture(root, physical_conditions=conditions)
                self.addCleanup(author.close)
                prepared = []
                def launch(program, task, run):
                    self.assertEqual(program, 'proposal-check')
                    prepared.append(task)
                    return 17  # Stop after real preparation; no inference or solver.
                result = research_loop.run_lattice_research(root/'routing', launch=launch,
                    candidate={'proposal_run': root/'proposal', 'revision': 'r0001', 'checks': []},
                    category_root=self.root/'category', max_check_rounds=1)
                self.assertEqual(result['status'], 'stage_incomplete')
                operator = Session(root/'operator-run', [root])
                prepared.append(Path(operator.prepare({'transition': 'proposal_check',
                    'proposal_run': str(root/'proposal'), 'revision': 'r0001'})['task']))
                self.assertEqual(len(prepared), 2)
                for task in prepared:
                    manifest, files, _ = read_task(task, role='proposal_check')
                    subject = json.loads(files['subject.json'])
                    self.assertNotIn('category.json', files)
                    self.assertNotIn('proposal.json', files)
                    if conditions is None:
                        self.assertNotIn('physical_conditions.json', files)
                        self.assertNotIn('physical_conditions_binding', subject)
                    else:
                        raw = fixture_file(root/'proposal/lattice/revisions/r0001/physical_conditions.json').read_bytes()
                        self.assertEqual(files['physical_conditions.json'], raw)
                        self.assertEqual(json.loads(raw), conditions)
                        self.assertEqual(subject['physical_conditions_binding'],
                                         {'name': 'physical_conditions.json', **binding(raw)})

    def test_condition_question_survives_independent_check_feedback_and_explicit_reuse(self):
        root = self.root/'fixed-charge'
        conditions = {'charges':[{'sum':{'Q':'n'},'value':1}]}
        author, _ = setup_fixture(root, physical_conditions=conditions)
        self.addCleanup(author.close)
        handoff.prepare_check_feedback_task(root/'feedback', proposal_run=root/'proposal', revision='r0001',
            category_root=self.root/'category', checks=[root/'check.json'])
        repair = Worker(root/'repair','lattice-proposal',root/'feedback')
        self.addCleanup(repair.close)
        previous = repair.dispatch('lattice-proposal.describe',{})['predecessor']
        reference = previous['physical_conditions_resource']
        self.assertEqual(json.loads(repair.dispatch('lattice-proposal.read',{'resource':reference})['text']),conditions)
        model = load(fixture_file(root/'proposal/lattice/revisions/r0001/model.json'))
        model['terms'][-1]['coefficient']=3
        repair.dispatch('lattice-proposal.write',{'name':'model.json','text':json_text(model)})
        result=repair.dispatch('lattice-proposal.propose',{'model':'model.json',
            'source':previous['source_resource'], 'physical_conditions':reference,
            'assembly_notes':['Repair the source coefficient; keep the physical question.'],
            'predecessor':'previous', 'change_reason':'Correct the independently checked sign.'})
        self.assertEqual(result['physical_conditions_binding'],previous['physical_conditions_binding'])
        repair.dispatch('lattice-proposal.decide',{'action':'research',
            'candidate':candidate_ref(repair, result['revision']), 'reason':'Correct H; retain fixed number.',
            'sources':previous['required_feedback']})
        repair.checkpoint()
        handoff.reopen_check_feedback(repair.run_root, candidate=handoff.reopen_proposal(
            root/'proposal', 'r0001', self.root/'category'), checks=[root/'check.json'])
        candidate=handoff.reopen_proposal(repair.run_root,result['revision'],self.root/'category')
        self.assertEqual(candidate['physical_conditions'],conditions)
        self.assertEqual(candidate['files']['physical_conditions.json'],
                         fixture_file(root/'proposal/lattice/revisions/r0001/physical_conditions.json').read_bytes())

    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.worker, self.review = setup_fixture(self.root)
        patched = patch.object(handoff, "export_category_input", return_value=deepcopy(CATEGORY))
        patched.start(); self.addCleanup(patched.stop)

    def prepare(self, output="feedback-input", checks=None, proposal="proposal"):
        return handoff.prepare_check_feedback_task(
            self.root / output, proposal_run=self.root / proposal, revision="r0001",
            category_root=self.root / "category", checks=checks or [self.root / "check.json"])

    def test_original_candidate_research_keeps_its_explicit_construction_check(self):
        self.prepare()
        author = Worker(self.root/'original-research', 'lattice-proposal', self.root/'feedback-input')
        self.addCleanup(author.close)
        session = author.lattice_session
        previous = author.dispatch('lattice-proposal.describe', {})['predecessor']
        ref = lambda key: {'resource': key, **binding(session.resources[key])}
        request = {'question': 'Inspect the stated argument before selecting a revised model.',
                   'resources': [ref('inputs/brief.md')]}
        # Original-format specimen: the response and explicit check jointly
        # selected research. The current producer uses one decide call instead.
        principle = session.record_research('construction_principle', {
            'title': 'A retained construction question', 'claims': [],
            'decision': 'propose', 'reason': 'Resolve the original source question.',
            'sources': [ref('inputs/brief.md')], 'feedback': [], 'predecessor': None,
            'input_binding': session.ledger['input_binding'], 'check_request': request,
            'scientific_assessment': 'not_independently_established', 'phase_assessment': 'not_assessed'},
            {'principle.md': b'Transport control; no scientific claim.\n'})
        record = {'revision': 'previous', 'decision': 'research', 'reason': 'Request the retained check.',
            'subject': {k: previous[k] for k in ('model_binding', 'source_binding', 'origin')},
            'feedback': [ref(key) for key in previous['required_feedback']],
            'decision_authority': 'proposer_research_decision_not_a_scientific_verdict'}
        key = 'responses/0001.json'
        session._store(key, json_text(record).encode())
        session.ledger['responses'].append({'resource': key, **record})
        session.commit_output([{'resource': key, **binding(session.resources[key])}])
        author.checkpoint()
        route = research_loop.run_lattice_research(self.root/'original-route',
            research_run=author.run_root, max_rounds=0,
            launch=lambda *args: self.fail('A zero allocation must retain rather than run this request.'))
        self.assertEqual(route['status'], 'research_round_limit_reached')
        self.assertEqual(route['decision']['action'], 'check')
        self.assertEqual(route['decision']['revision'], 'previous')
        self.assertEqual(route['decision']['sources'], record['feedback'])
        self.assertEqual(len(route['pending_requests']), 1)
        pending = route['pending_requests'][0]
        self.assertEqual(pending['subjects']['principle_binding']['resource'], principle['resource'])
        self.assertEqual(pending['question'], request['question'])
        self.assertEqual(pending['resources'], request['resources'])

    def test_original_successor_response_keeps_its_selected_question_subject(self):
        self.prepare()
        author = Worker(self.root/'historical-feedback', 'lattice-proposal', self.root/'feedback-input')
        self.addCleanup(author.close)
        previous = author.dispatch('lattice-proposal.describe', {})['predecessor']
        model = json.loads(author.lattice_session.resources['inputs/proposal-model.json'])
        model['terms'][-1]['coefficient'] = 7
        author.dispatch('lattice-proposal.write', {'name': 'model.json', 'text': json_text(model)})
        successor = author.dispatch('lattice-proposal.propose', {'model': 'model.json',
            'source': previous['source_resource'], 'predecessor': 'previous', 'change_reason': 'A changed physical inquiry.',
            'assembly_notes': ['Historical-reader control only.']})
        question = {'question': 'Investigate the changed physical coupling.', 'target_answers': 'not_supplied',
                    'resources': {}, 'selection_context': 'target_aware_lattice_proposer'}
        # Original-format specimen, not a second production writer.
        record = {'revision': 'previous', 'decision': 'revise', 'reason': 'Select the recorded direct successor.',
            'subject': {k: previous[k] for k in ('model_binding', 'source_binding', 'origin')},
            'successor': {k: successor[k] for k in ('revision', 'model_binding', 'source_binding')},
            'feedback': [{'resource': key, **binding(author.lattice_session.resources[key])} for key in previous['required_feedback']],
            'numerical_research': question, 'decision_authority': 'proposer_research_decision_not_a_scientific_verdict'}
        key = 'responses/0001.json'
        raw = json_text(record).encode()
        author.lattice_session._store(key, raw)
        author.lattice_session.ledger['responses'].append({'resource': key, **record})
        author.lattice_session.commit_output([{'resource': key, **binding(raw)}])
        author.checkpoint()
        view = handoff.reopen_lattice_run(author.run_root)
        self.assertEqual(view['decision']['action'], 'study')
        self.assertEqual(view['decision']['revision'], successor['revision'])
        self.assertEqual(view['decision']['subject'], {k: successor[k] for k in ('model_binding', 'source_binding')})
        self.assertNotEqual(view['decision']['subject']['model_binding'], previous['model_binding'])
        self.assertEqual(view['decision']['numerical_research'], question)
        self.assertEqual(handoff.read_lattice_decision(author.run_root), view['decision'])
        self.assertEqual((fixture_file(author.lattice_session.root/key)).read_bytes(), raw)
        self.assertEqual(view['responses'][0]['subject'], record['subject'])

    def test_archived_continuation_requires_selection_before_numerical_dispatch(self):
        for mode in ('archived_continue', 'archived_successor', 'archived_question', 'current_study'):
            with self.subTest(mode=mode):
                root = self.root / mode
                producer, _ = setup_fixture(root)
                self.addCleanup(producer.close)
                model = load(fixture_file(root / 'proposal/lattice/revisions/r0001/model.json'))
                model['terms'][-1]['coefficient'] = 3
                producer.dispatch('lattice-proposal.write', {'name': 'correct.json', 'text': json_text(model)})
                fixed = producer.dispatch('lattice-proposal.propose', {'model': 'correct.json',
                    'source': 'source.md', 'assembly_notes': ['Correct four-state control.']})
                producer.checkpoint()
                original = root / 'proposal/lattice/revisions' / fixed['revision']
                check = root / 'correct-check.json'
                check.write_text(json_text(density_check(original / 'model.json', original / 'source.md')))
                handoff.prepare_check_feedback_task(root / 'feedback-input', proposal_run=producer.run_root,
                    revision=fixed['revision'], category_root=self.root / 'category', checks=[check])
                author = Worker(root / 'feedback', 'lattice-proposal', root / 'feedback-input')
                self.addCleanup(author.close)
                session = author.lattice_session
                previous = author.dispatch('lattice-proposal.describe', {})['predecessor']
                question = {'question': 'Investigate the retained physical operator.',
                    'target_answers': 'not_supplied', 'resources': {},
                    'selection_context': 'target_aware_lattice_proposer'} if mode == 'archived_question' else None
                raw = None
                if mode == 'current_study':
                    author.dispatch('lattice-proposal.decide', {'action': 'study',
                        'candidate': candidate_ref(author, 'previous'),
                        'reason': 'An explicit current study needs no prescribed numerical method.',
                        'sources': previous['required_feedback']})
                else:
                    record = {'revision': 'previous', 'decision': 'continue',
                        'reason': 'Continue the analytical inquiry; numerical work has not been selected.',
                        'subject': {k: previous[k] for k in ('model_binding', 'source_binding', 'origin')},
                        'feedback': [{'resource': key, **binding(session.resources[key])}
                                     for key in previous['required_feedback']],
                        'decision_authority': 'proposer_research_decision_not_a_scientific_verdict'}
                    if question is not None:
                        record.update(numerical_research=question, reason='Select the retained numerical question.')
                    if mode == 'archived_successor':
                        successor = author.dispatch('lattice-proposal.propose', {
                            'model': 'inputs/proposal-model.json', 'source': previous['source_resource'],
                            'predecessor': 'previous', 'change_reason': 'Reuse the same operator for analytical research.',
                            'assembly_notes': ['Same physical operator; a new record does not select numerical work.']})
                        record.update(decision='revise', successor={k: successor[k]
                            for k in ('revision', 'model_binding', 'source_binding')})
                    # Original-format specimen, confined to this disposable test.
                    key = 'responses/0001.json'
                    raw = json_text(record).encode()
                    session._store(key, raw)
                    session.ledger['responses'].append({'resource': key, **record})
                    session.commit_output([{'resource': key, **binding(raw)}])
                author.checkpoint()
                before = {p: fixture_file(p).read_bytes() for p in fixture_tree(author.run_root)}
                calls = []

                def launch(program, task, run):
                    calls.append(program)
                    self.assertEqual(program, 'lattice-proposal')
                    _, inputs, _ = read_task(task)
                    self.assertIsNotNone(raw)
                    self.assertIn(raw, inputs.values())
                    fresh = Worker(run, program, lattice_task=task)
                    self.addCleanup(fresh.close)
                    described = fresh.dispatch('lattice-proposal.describe', {})
                    fresh.dispatch('lattice-proposal.decide', {'action': 'study',
                        'candidate': candidate_ref(fresh, 'previous'),
                        'reason': 'Now explicitly select the physical study after reviewing the original inquiry.',
                        'sources': described['decision_guidance']['required_sources'] or ['inputs/brief.md']})
                    fresh.checkpoint()
                    return 0

                def study(directory, candidate, selected_question, checks, **kwargs):
                    calls.append('study')
                    self.assertEqual(selected_question, question)
                    self.assertEqual(candidate['record']['model_binding'], fixed['model_binding'])
                    self.assertTrue(checks)
                    return {'status': 'control_received_study'}

                result = research_loop.run_lattice_research(root / 'routing', research_run=author.run_root,
                    candidate={'proposal_run': producer.run_root, 'revision': fixed['revision'], 'checks': [check]},
                    category_root=self.root / 'category', launch=launch, study=study,
                    max_rounds=1, max_check_rounds=0, max_studies=1)
                expected = ['lattice-proposal', 'study'] if mode in ('archived_continue', 'archived_successor') else ['study']
                self.assertEqual(calls, expected, result)
                self.assertEqual(result['status'], 'control_received_study', result)
                self.assertEqual(before, {p: fixture_file(p).read_bytes() for p in before})

    def routing_launcher(self, calls, *, revise=True, select=True, stop=False, failure=None, status=None, action=False):
        def launch(program, task, run):
            calls.append(program)
            if program == failure:
                return 19
            worker = Worker(run, program, **{("check_task" if program == "proposal-check" else "lattice_task"): task})
            if program == "proposal-check":
                manifest, _, _ = read_task(task, role='proposal_check')
                self.assertNotIn('category.json', {row['name'] for row in manifest['files']})
                self.assertNotIn('proposal.json', {row['name'] for row in manifest['files']})
                report = density_check(task / "model.json", task / "source.md")
                evidence = ["inputs/model.json", "inputs/source.md"]
                if action:
                    result = worker.dispatch("proposal-check.action", {"model": "inputs/model.json",
                        "states": [[0, 0], [0, 1], [1, 0], [1, 1]]})
                    self.assertEqual(result["status"], "completed")
                    evidence.append(result["resource"])
                for row in report["checks"]:
                    row["role"] = "subject_claim"
                if status is not None:
                    report["checks"][0]["status"] = status
                worker.dispatch("proposal-check.write", {"name": "checker.txt", "text": fixture_file(Path(__file__)).read_text()})
                worker.dispatch("proposal-check.write", {"name": "report.json", "text": json_text({
                    "checks": report["checks"], "phase_assessment": "not_assessed"})})
                worker.dispatch("proposal-check.report", {"report": "report.json", "checker": "drafts/checker.txt",
                    "evidence": evidence})
            else:
                previous = worker.dispatch("lattice-proposal.describe", {})["predecessor"]
                report = json.loads((fixture_file(task / "check-0001.json")).read_bytes())
                args = {"candidate": candidate_ref(worker, "previous"), "reason": "Respond to the independently calculated finite action.",
                        "sources": previous["required_feedback"], "action": "study"}
                if stop:
                    args.update(action="stop", stop_kind="pause")
                elif revise and report["checks"][0]["status"] == "failed":
                    model = json.loads((fixture_file(task / "proposal-model.json")).read_bytes())
                    model["terms"][-1]["coefficient"] = 3
                    worker.dispatch("lattice-proposal.write", {"name": "repair.json", "text": json_text(model)})
                    worker.dispatch("lattice-proposal.propose", {"model": "repair.json", "source": previous["source_resource"],
                        "assembly_notes": ["Restore the source coefficient."], "predecessor": "previous", "change_reason": "Finite action counterexample."})
                    args["action"] = "research"
                    if select:
                        args.update(action="study", candidate=candidate_ref(worker, "r0001"))
                worker.dispatch("lattice-proposal.decide", args)
            worker.checkpoint()
            return 0
        return launch

    def route(self, name, *, rounds=2, **options):
        calls = []
        result = research_loop.run_lattice_research(self.root / name, category_root=self.root / "category",
            candidate={"proposal_run": self.root / "proposal", "revision": "r0001", "checks": []}, max_check_rounds=rounds,
            launch=self.routing_launcher(calls, **options))
        return result, calls

    def test_checked_products_survive_late_exit_failure_for_each_role(self):
        for failing_role in ('proposal-check', 'lattice-proposal'):
            with self.subTest(role=failing_role):
                calls = []
                ordinary = self.routing_launcher(calls)
                def launch(program, task, run):
                    code = ordinary(program, task, run)
                    return 17 if program == failing_role else code
                result = research_loop.run_lattice_research(self.root/('late-'+failing_role),
                    candidate={'proposal_run': self.root/'proposal', 'revision': 'r0001', 'checks': []},
                    category_root=self.root/'category', max_check_rounds=2, launch=launch)
                self.assertEqual(result['status'], 'candidate_ready', result)
                self.assertEqual(calls, ['proposal-check', 'lattice-proposal']*2)

    def test_host_recovery_returns_actual_check_and_feedback_producers_to_the_loop(self):
        for failing_role in ('proposal-check', 'lattice-proposal'):
            with self.subTest(role=failing_role):
                calls, interrupted, resumed = [], [], []
                ordinary = self.routing_launcher(calls, stop=True)
                def launch(program, task, run, **options):
                    if program == failing_role and not interrupted:
                        worker = Worker(run, program, **{'check_task' if program == 'proposal-check' else 'lattice_task': task})
                        self.addCleanup(worker.close)
                        worker.checkpoint()
                        (run/'turn.json').write_text('{"kind":"error","code":"TRANSPORT","retryable":true}')
                        interrupted.append(run)
                        return 1
                    if program == failing_role:
                        self.assertEqual(options['resume'], interrupted[0])
                        resumed.append(run)
                    return ordinary(program, task, run)
                host = research_host.Host({'python': sys.executable, 'read_paths': [],
                    'runtime_paths': [], 'review_interval_seconds': .001}, launch=launch)
                result = research_loop.run_lattice_research(self.root/('host-retry-'+failing_role),
                    candidate={'proposal_run': self.root/'proposal', 'revision': 'r0001', 'checks': []},
                    category_root=self.root/'category', max_check_rounds=1, launch=launch, receive=host.receive)
                self.assertEqual(result['status'], 'stopped_by_proposer', result)
                self.assertEqual(len(interrupted), 1)
                self.assertEqual(len(resumed), 1)
                self.assertEqual(calls, ['proposal-check', 'lattice-proposal'])
                self.assertNotEqual(result['research_run'], str(interrupted[0]))
                if failing_role == 'proposal-check':
                    self.assertEqual(result['candidate']['checks'], [str(resumed[0]/'checks/report.json')])
                else:
                    self.assertEqual(result['research_run'], str(resumed[0]))

    def test_interrupted_delivery_waits_for_explicit_receiving_without_repeating_it(self):
        for stopped_role in ('proposal-check', 'lattice-proposal'):
            with self.subTest(role=stopped_role):
                calls, selected = [], []
                ordinary = self.routing_launcher(calls)
                def launch(program, task, run):
                    ordinary(program, task, run)
                    if program == stopped_role:
                        selected.append(run)
                        return 130
                    return 0
                candidate = {'proposal_run': self.root/'proposal', 'revision': 'r0001', 'checks': []}
                result = research_loop.run_lattice_research(self.root/('stop-'+stopped_role),
                    candidate=candidate, category_root=self.root/'category',
                    max_check_rounds=2, launch=launch)
                self.assertEqual(result['status'], 'host_interrupted', result)
                self.assertTrue(result['delivery_available'])
                self.assertEqual(calls, ['proposal-check'] if stopped_role == 'proposal-check'
                                 else ['proposal-check', 'lattice-proposal'])
                original = {p: fixture_file(p).read_bytes() for p in fixture_tree(selected[0])}
                resumed_calls = []
                options = ({'completed_check_run': selected[0]} if stopped_role == 'proposal-check'
                           else {'research_run': selected[0]})
                resumed = research_loop.run_lattice_research(self.root/('reuse-'+stopped_role),
                    candidate=candidate, category_root=self.root/'category', max_check_rounds=2,
                    launch=self.routing_launcher(resumed_calls), **options)
                self.assertEqual(resumed['status'], 'candidate_ready', resumed)
                self.assertEqual(resumed_calls,
                    ['lattice-proposal', 'proposal-check', 'lattice-proposal'] if stopped_role == 'proposal-check'
                    else ['proposal-check', 'lattice-proposal'])
                self.assertEqual({p: fixture_file(p).read_bytes() for p in original}, original)

    def test_late_failure_cannot_receive_changed_check_or_decision_bytes(self):
        for corrupted_role in ('proposal-check', 'lattice-proposal'):
            with self.subTest(role=corrupted_role):
                calls = []
                ordinary = self.routing_launcher(calls)
                def launch(program, task, run):
                    ordinary(program, task, run)
                    if program == corrupted_role:
                        ledger = json.loads(materials.read(run, 'worker/ledger.json'))
                        ref = (ledger['proposal_check']['report'] if program == 'proposal-check'
                               else ledger['lattice_proposal']['decision'])
                        part = 'checks' if program == 'proposal-check' else 'lattice'
                        path = materials.select(run/part, ref['resource']).path
                        path.write_bytes(path.read_bytes()+b' ')
                    return 17
                result = research_loop.run_lattice_research(self.root/('bad-'+corrupted_role),
                    candidate={'proposal_run': self.root/'proposal', 'revision': 'r0001', 'checks': []},
                    category_root=self.root/'category', max_check_rounds=2, launch=launch)
                self.assertEqual(result['status'], 'stage_incomplete', result)
                self.assertFalse(result['delivery_available'])

    def test_selected_candidate_survives_analytical_feedback_without_resubmission(self):
        self.worker.dispatch('lattice-proposal.decide', {
            'action': 'check', 'candidate': candidate_ref(self.worker, 'r0001'),
            'sources': ['revisions/r0001/record.json'], 'reason': 'Examine a premise before numerical selection.',
            'checks': [{'subjects': {'model_binding': 'revisions/r0001/model.json',
                                    'source_binding': 'revisions/r0001/source.md'},
                        'question': 'Examine this optional mechanism without claiming a phase.', 'resources': []}]})
        self.worker.checkpoint()
        original = {p: fixture_file(p).read_bytes() for p in fixture_tree(self.worker.run_root) }
        calls = []

        def launch(program, task, run):
            calls.append(program)
            worker = Worker(run, program, **{('check_task' if program == 'proposal-check' else 'lattice_task'): task})
            self.addCleanup(worker.close)
            if program == 'proposal-check':
                worker.dispatch('proposal-check.write', {'name': 'checker.txt', 'text': 'Explicit transport nonresult.'})
                worker.dispatch('proposal-check.write', {'name': 'report.json', 'text': json_text({
                    'phase_assessment': 'not_assessed', 'checks': [{'id': 'question', 'role': 'subject_claim',
                    'area': 'mechanism', 'status': 'unresolved', 'claim': 'The optional premise is unresolved.',
                    'scope': 'Routing only, no physical evidence.', 'findings': 'No phase conclusion.'}]})})
                worker.dispatch('proposal-check.report', {'report': 'report.json', 'checker': 'drafts/checker.txt',
                    'evidence': ['inputs/subject.json']})
            else:
                described = worker.dispatch('lattice-proposal.describe', {})
                self.assertIsNotNone(described['predecessor'])
                self.assertEqual(described['predecessor']['model_binding'], self.worker.lattice_session.ledger['revisions'][0]['model_binding'])
                worker.dispatch('lattice-proposal.decide', {'action': 'study',
                    'candidate': candidate_ref(worker, 'previous'),
                    'sources': described['decision_guidance']['required_sources'],
                    'reason': 'Select the same model; the optional unresolved premise is not an eligibility gate.'})
            worker.checkpoint()
            return 0

        result = research_loop.run_lattice_research(self.root/'selected-analytical',
            research_run=self.worker.run_root, category_root=self.root/'category',
            max_rounds=1, max_check_rounds=1, launch=launch)
        self.assertEqual(result['status'], 'candidate_ready', result)
        self.assertEqual(calls, ['proposal-check', 'lattice-proposal'])
        selected_checks = handoff.proposal_checks(result['candidate']['checks'],
            self.worker.lattice_session.ledger['revisions'][0])
        self.assertEqual(len(selected_checks), 1)
        self.assertEqual(selected_checks[0]['report']['checks'][0]['status'], 'unresolved')
        self.assertEqual(result['candidate']['proposal_run'], str(self.worker.run_root.resolve()))
        self.assertEqual(handoff.reopen_lattice_run(result['research_run'])['revisions'], [])
        self.assertEqual(original, {p: fixture_file(p).read_bytes() for p in original})

    def test_detached_candidate_is_repaired_and_rechecked_without_its_producer(self):
        ref = candidate_ref(self.worker, 'r0001')
        selected = {'candidate_root': self.worker.lattice_session.root,
                    'candidate_reference': {'resource': ref, **binding(self.worker.lattice_session.resources[ref])},
                    'revision': 'r0001', 'checks': []}
        self.worker.close()
        (self.worker.run_root/'worker/ledger.json').rename(self.root/'unused-ledger.json')
        calls = []
        result = research_loop.run_lattice_research(self.root/'detached-feedback',
            category_root=self.root/'category', candidate=selected, max_check_rounds=2,
            launch=self.routing_launcher(calls))
        self.assertEqual(result['status'], 'candidate_ready', result)
        self.assertEqual(calls, ['proposal-check', 'lattice-proposal'] * 2)
        successor = research_loop._selected_candidate(result['candidate'], self.root/'category')
        self.assertEqual(successor['model']['terms'][-1]['coefficient'], 3)
        self.assertNotEqual(successor['record']['model_binding'], self.worker.lattice_session.ledger['revisions'][0]['model_binding'])

    def test_invalid_research_material_can_be_repaired_then_independently_checked(self):
        self.worker.dispatch('lattice-proposal.write', {'name': 'invalid.json', 'text': '{}'})
        bad = self.worker.dispatch('lattice-proposal.propose', {'model': 'invalid.json', 'source': 'source.md',
            'assembly_notes': ['Invalid definition for the repair control.']})
        self.assertEqual(bad['status'], 'definition_invalid')
        self.worker.dispatch('lattice-proposal.decide', {'action': 'research',
            'candidate': candidate_ref(self.worker, bad['revision']),
            'sources': ['revisions/' + bad['revision'] + '/record.json'], 'reason': 'Repair the incomplete definition.'})
        self.worker.checkpoint()
        calls = []
        check_launch = self.routing_launcher(calls, revise=False)

        def launch(program, task, run):
            if calls:
                return check_launch(program, task, run)
            self.assertEqual(program, 'lattice-proposal')
            calls.append(program)
            author = Worker(run, program, lattice_task=task)
            self.addCleanup(author.close)
            self.assertIsNone(author.dispatch('lattice-proposal.describe', {})['predecessor'])
            self.assertIn(b'{}', author.lattice_session.resources.values())
            self.assertIn(SOURCE.encode(), author.lattice_session.resources.values())
            model = json.loads(self.worker.lattice_session.resources['revisions/r0001/model.json'])
            model['terms'][-1]['coefficient'] = 3
            author.dispatch('lattice-proposal.write', {'name': 'repair.json', 'text': json_text(model)})
            author.dispatch('lattice-proposal.write', {'name': 'source.md', 'text': SOURCE})
            good = author.dispatch('lattice-proposal.propose', {'model': 'repair.json', 'source': 'source.md',
                'assembly_notes': ['A complete replacement for the invalid research material.']})
            self.assertEqual(good['status'], 'definition_valid_proposal')
            self.assertIsNone(good['predecessor'])
            author.dispatch('lattice-proposal.decide', {'action': 'study', 'candidate': candidate_ref(author, good['revision']),
                'sources': ['revisions/' + good['revision'] + '/record.json'], 'reason': 'Check the replacement candidate.'})
            author.checkpoint()
            return 0

        for prior in (None, {'proposal_run': self.worker.run_root, 'revision': 'r0001', 'checks': []}):
            with self.subTest(prior_candidate=prior is not None):
                calls.clear()
                result = research_loop.run_lattice_research(self.root/('invalid-repair-%s' % (prior is not None)),
                    research_run=self.worker.run_root, candidate=prior, category_root=self.root/'category',
                    max_rounds=1, max_check_rounds=1, launch=launch)
                self.assertEqual(result['status'], 'candidate_ready', result)
                self.assertEqual(calls, ['lattice-proposal', 'proposal-check', 'lattice-proposal'])

    def test_named_check_counterexample_and_evidence_survive_two_independent_revisions(self):
        self.worker.dispatch('lattice-proposal.decide', {'action': 'check', 'candidate': candidate_ref(self.worker, 'r0001'),
            'sources': ['revisions/r0001/record.json'], 'reason': 'Check the proposed source transcription.',
            'checks': [{'subjects': {'model_binding': 'revisions/r0001/model.json', 'source_binding': 'revisions/r0001/source.md'},
                        'question': 'Compare every finite action with the original source formula.', 'resources': []}]})
        self.worker.checkpoint()
        selected_evidence = {}

        def launch(program, task, run):
            author = Worker(run, program, **{('check_task' if program == 'proposal-check' else 'lattice_task'): task})
            self.addCleanup(author.close)
            if program == 'proposal-check':
                _, inputs, _ = read_task(task, role='proposal_check')
                subjects = json.loads(inputs['subject.json'])
                report = density_check(task/subjects['model_binding']['name'], task/subjects['source_binding']['name'])
                self.assertEqual(report['checks'][0]['status'], 'failed')
                for row in report['checks']:
                    row['role'] = 'subject_claim'
                author.dispatch('proposal-check.write', {'name': 'checker.txt', 'text': 'Independent complete four-state action control.'})
                author.dispatch('proposal-check.write', {'name': 'report.json', 'text': json_text({
                    'phase_assessment': 'not_assessed', 'checks': report['checks']})})
                author.dispatch('proposal-check.report', {'report': 'report.json', 'checker': 'drafts/checker.txt',
                    'evidence': ['inputs/' + ref['name'] for ref in subjects.values()]})
            else:
                guide = author.dispatch('lattice-proposal.describe', {})['research_feedback']
                for ref in [*guide['reports'], *guide['materials']]:
                    selected_evidence[ref['resource']] = author.lattice_session.resources[ref['resource']]
                model = json.loads(self.worker.lattice_session.resources['revisions/r0001/model.json'])
                model['terms'][-1]['coefficient'] = 3
                author.dispatch('lattice-proposal.write', {'name': 'repair.json', 'text': json_text(model)})
                previous = author.dispatch('lattice-proposal.describe', {})['predecessor']
                good = author.dispatch('lattice-proposal.propose', {'model': 'repair.json', 'source': previous['source_resource'],
                    'predecessor': 'previous', 'change_reason': 'Correct the independently detected coefficient.', 'assembly_notes': ['Source repair.']})
                author.dispatch('lattice-proposal.decide', {'action': 'study', 'candidate': candidate_ref(author, good['revision']),
                    'sources': [ref['resource'] for ref in guide['reports']], 'reason': 'Check the repaired candidate afresh.'})
            author.checkpoint()
            return 0

        result = research_loop.run_lattice_research(self.root/'named-repair', research_run=self.worker.run_root,
            category_root=self.root/'category', max_rounds=1, max_check_rounds=0, launch=launch)
        self.assertEqual(result['status'], 'check_round_limit_reached', result)
        candidate = research_loop._selected_candidate(result['candidate'], self.root/'category')
        for raw in selected_evidence.values():
            self.assertIn(raw, [item[1] for item in candidate['context'].values()])
        for ordinal in range(2):
            task, run = self.root/('reuse-input-%d' % ordinal), self.root/('reuse-%d' % ordinal)
            freeze_task(task, role='lattice_proposer', files=handoff.candidate_inputs(candidate=candidate))
            author = Worker(run, 'lattice-proposal', lattice_task=task)
            self.addCleanup(author.close)
            described = author.dispatch('lattice-proposal.describe', {})
            self.assertEqual(described['decision_guidance']['required_sources'], [])
            self.assertIsNone(described['research_feedback'])
            good = author.dispatch('lattice-proposal.propose', {'model': 'inputs/proposal-model.json',
                'source': described['predecessor']['source_resource'], 'predecessor': 'previous',
                'change_reason': 'Independent reuse control.', 'assembly_notes': ['Historical checks do not certify this revision.']})
            author.checkpoint()
            candidate = handoff.reopen_proposal(run, good['revision'], self.root/'category')
            for raw in selected_evidence.values():
                self.assertIn(raw, [item[1] for item in candidate['context'].values()])
        # Required originals still matter after reuse; this is not a cache of validity.
        evidence = next(ref for ref in candidate['proposal']['research_context']
                        if binding(selected_evidence[next(iter(selected_evidence))]) == {k: ref[k] for k in ('sha256', 'byte_count')})
        original = materials.select(author.lattice_session.root, evidence['resource'], evidence)
        original.path.write_bytes(original.raw + b' ')
        with self.assertRaises(ValueError):
            handoff.reopen_proposal(author.run_root, good['revision'], self.root/'category')

    def test_invalid_submission_remains_checkable_before_candidate_repair(self):
        self.worker.dispatch('lattice-proposal.write', {'name': 'invalid.json', 'text': '{}'})
        bad = self.worker.dispatch('lattice-proposal.propose', {'model': 'invalid.json', 'source': 'source.md',
            'assembly_notes': ['Invalid definition control, not a physical claim.']})
        self.worker.dispatch('lattice-proposal.decide', {'action': 'check',
            'candidate': candidate_ref(self.worker, bad['revision']),
            'sources': ['revisions/r0002/record.json'], 'reason': 'Check the failed definition as research material.',
            'checks': [{'subjects': {'invalid_definition': 'revisions/r0002/model.json'},
                        'question': 'Describe the missing physical definitions.', 'resources': []}]})
        self.worker.checkpoint()
        calls = []
        def launch(program, task, run):
            calls.append(program)
            worker = Worker(run, program, **{('check_task' if program == 'proposal-check' else 'lattice_task'): task})
            self.addCleanup(worker.close)
            if program == 'proposal-check':
                worker.dispatch('proposal-check.write', {'name': 'checker.txt', 'text': 'Explicit definition control.'})
                worker.dispatch('proposal-check.write', {'name': 'report.json', 'text': json_text({
                    'phase_assessment': 'not_assessed', 'checks': [{'id': 'definition', 'role': 'subject_claim',
                    'area': 'definition', 'status': 'failed', 'claim': 'The submitted object defines a model.',
                    'scope': 'This empty definition only.', 'findings': 'No lattice or Hamiltonian was supplied.'}]})})
                worker.dispatch('proposal-check.report', {'report': 'report.json', 'checker': 'drafts/checker.txt',
                    'evidence': ['inputs/subject.json']})
            else:
                described = worker.dispatch('lattice-proposal.describe', {})
                worker.dispatch('lattice-proposal.decide', {'action': 'stop', 'stop_kind': 'pause',
                    'sources': described['decision_guidance']['required_sources'],
                    'reason': 'Preserve the definition failure for later repair; no phase rejection.'})
            worker.checkpoint()
            return 0
        result = research_loop.run_lattice_research(self.root/'invalid-analytical',
            research_run=self.worker.run_root, category_root=self.root/'category',
            max_rounds=1, max_check_rounds=1, launch=launch)
        self.assertEqual(result['status'], 'research_paused', result)
        self.assertEqual(calls, ['proposal-check', 'lattice-proposal'])
        self.assertEqual(result['check_rounds_completed'], 0)

    def test_automatic_check_feedback_repairs_and_rechecks_the_exact_successor(self):
        before = {p: fixture_file(p).read_bytes() for p in fixture_tree(self.root / "proposal") }
        result, calls = self.route("automatic")
        self.assertEqual(result["status"], "candidate_ready", result)
        self.assertEqual(calls, ["proposal-check", "lattice-proposal"] * 2)
        candidate = result["candidate"]
        self.assertEqual(candidate["proposal_run"], str((self.root / "automatic/check-0001/feedback-run").resolve()))
        reports = [json.loads((fixture_file(self.root / ("automatic/check-%04d/check-run/checks/report.json" % n))).read_bytes()) for n in (1, 2)]
        self.assertEqual([r["checks"][0]["status"] for r in reports], ["failed", "passed"])
        self.assertTrue(all(r["qualification"] == "required_separately" for r in reports))
        self.assertNotEqual(reports[0]["subject"], reports[1]["subject"])
        handoff.reopen_check_feedback(result["research_run"], candidate=research_loop._selected_candidate(
            candidate, self.root / "category"), checks=candidate["checks"])
        self.assertEqual(before, {p: fixture_file(p).read_bytes() for p in before})
        old_report = json_text(reports[0]).encode()
        _, final_inputs, _ = read_task(self.root / "automatic/check-0002/feedback-input")
        self.assertIn(old_report, final_inputs.values())
        evidence = json.loads(final_inputs["check-evidence.json"])["resources"]
        self.assertIn("check-0001.json/materials/checker.txt", evidence)
        reader = Worker(self.root / "evidence-reader", "lattice-proposal", self.root / "automatic/check-0002/feedback-input")
        for original, ref in evidence.items():
            original = original.split('/', 1)[1]
            expected = (fixture_file(self.root / "automatic/check-0002/check-run/checks" / original)).read_bytes()
            self.assertEqual(final_inputs[ref["resource"].removeprefix("inputs/")], expected)
            chunks, offset = [], 0
            while True:
                page = reader.dispatch("lattice-proposal.read", {"resource": ref["resource"], "offset": offset, "characters": 1000})
                chunks.append(page["text"])
                if page["next_offset"] is None: break
                offset = page["next_offset"]
            self.assertEqual("".join(chunks).encode(), expected)

    def test_automatic_routing_preserves_limits_unavailable_checks_and_missing_choices(self):
        for name, options, expected, count in (
            ("limit", {"rounds": 1}, "check_round_limit_reached", 2),
            ("unselected", {"select": False}, "research_continuation_required", 2),
            ("defect", {"revise": False}, "definition_or_source_repair_required", 2),
            ("pause", {"stop": True}, "stopped_by_proposer", 2),
            ("unavailable", {"status": "unsupported"}, "candidate_ready", 2),
            ("check-failure", {"failure": "proposal-check"}, "stage_incomplete", 1),
            ("feedback-failure", {"failure": "lattice-proposal"}, "stage_incomplete", 2)):
            with self.subTest(name=name):
                result, calls = self.route(name, **options)
                self.assertEqual(result["status"], expected, result)
                self.assertEqual(len(calls), count)
                self.assertTrue((self.root / name / "request.json").is_file())
                self.assertTrue((self.root / name / "result.json").is_file())

    def correction_route(self, name, *, recheck_status='passed', omit=False,
                         physical_defect=False, repeat_study=False, auxiliary_only=False,
                         after_feedback=None, receive_factory=None):
        """Exercise correction through public products, with exact finite controls."""
        model = load(fixture_file(self.root/'proposal/lattice/revisions/r0001/model.json'))
        if not physical_defect:
            model['terms'][-1]['coefficient'] = 3
        self.worker.dispatch('lattice-proposal.write', {'name':name+'.json', 'text':json_text(model)})
        submitted = self.worker.dispatch('lattice-proposal.propose', {
            'model':name+'.json', 'source':'source.md', 'assembly_notes':['Correction-loop control.']})
        self.worker.checkpoint()
        revision = submitted['revision']
        original = self.root/'proposal/lattice/revisions'/revision
        report = density_check(original/'model.json', original/'source.md')
        if not physical_defect:
            report['checks'].append({'id':'factor-count', 'area':'definition', 'status':'failed',
                'claim':'The auxiliary note says this two-factor cell has exactly one factor.',
                'scope':'The supplied one-cell geometry.', 'findings':{'actual_factors':2}})
        failed = self.root/(name+'-check.json')
        failed.write_text(json_text(report))
        task = self.root/(name+'-initial-input')
        handoff.prepare_check_feedback_task(task, proposal_run=self.worker.run_root, revision=revision,
            category_root=self.root/'category', checks=[failed])
        first = Worker(self.root/(name+'-first'), 'lattice-proposal', task)
        self.addCleanup(first.close)
        note = first.dispatch('lattice-proposal.write', {'name':'correction.md',
            'text':'The cell contains two factors. The Hamiltonian and source are unchanged.', 'freeze':True})
        first.dispatch('lattice-proposal.decide', {'action':'study', 'candidate':candidate_ref(first,'previous'),
            'reason':'Premature study selection after an unverified correction note.',
            'sources':['inputs/check-0001.json', note['retained']['resource']]})
        first.checkpoint()
        calls = []
        def launch(program, task, run):
            calls.append(program)
            worker = Worker(run, program, **{('check_task' if program == 'proposal-check' else 'lattice_task'):task})
            self.addCleanup(worker.close)
            _, files, _ = read_task(task, role='proposal_check' if program == 'proposal-check' else 'lattice_proposer')
            if program == 'proposal-check':
                self.assertNotIn('category.json', files)
                questions = json.loads(files.get('repair-questions.json', b'[]'))
                if not auxiliary_only:
                    self.assertEqual(len(questions), 1)
                    self.assertEqual(questions[0]['report'], binding(failed.read_bytes()))
                    self.assertIn(failed.read_bytes(), files.values())
                subject = json.loads(files['subject.json'])
                status = recheck_status
                if not auxiliary_only:
                    actual = density_check(task/subject['model']['name'], task/subject['source']['name'])
                    if actual['checks'][0]['status'] == 'failed':
                        status = 'failed'
                rows = [{'id':q['id'], 'area':q['area'], 'role':'subject_claim', 'status':status,
                         'claim':'The selected correction resolves this original finding.',
                         'scope':'Exact two-factor cell; no phase claim.',
                         'findings':{'actual_factors':len(interpret(model).assignment)}}
                        for q in questions] if not omit else []
                rows.append({'id':'other', 'area':'mechanism', 'role':'subject_claim', 'status':'passed',
                    'claim':'An unrelated finite check.', 'scope':'Routing control only.', 'findings':[]})
                worker.dispatch('proposal-check.write', {'name':'checker.txt','text':Path(__file__).read_text()})
                worker.dispatch('proposal-check.write', {'name':'report.json','text':json_text({
                    'checks':rows, 'phase_assessment':'not_assessed'})})
                worker.dispatch('proposal-check.report', {'report':'report.json', 'checker':'drafts/checker.txt',
                    'evidence':['inputs/'+entry['name'] for entry in subject.values()]})
            else:
                previous = worker.dispatch('lattice-proposal.describe',{})['predecessor']
                feedback = json.loads(files['research-feedback.json'])
                sources = list(dict.fromkeys(previous['required_feedback'] + [r['resource'] for r in feedback['reports']]))
                args = {'action':'study', 'candidate':candidate_ref(worker,'previous'),
                        'reason':'Use independently checked correction, or retain the unresolved task.', 'sources':sources}
                if 'repair-questions.json' in files and not repeat_study and 'proposal-check' not in calls:
                    selected_note = next('inputs/'+key for key, raw in files.items()
                        if raw == b'The cell contains two factors. The Hamiltonian and source are unchanged.')
                    subjects = {'correction':selected_note}
                    if not auxiliary_only:
                        subjects.update(model='inputs/proposal-model.json', source=previous['source_resource'])
                    args.update(action='check', checks=[{'subjects':subjects,
                        'question':'Independently examine this correction and its consequences.', 'resources':sources}])
                worker.dispatch('lattice-proposal.decide', args)
            worker.checkpoint()
            if after_feedback is not None and program == 'lattice-proposal' and 'proposal-check' in calls:
                return after_feedback(worker)
            return 0
        candidate = {'proposal_run':self.worker.run_root, 'revision':revision, 'checks':[failed]}
        before = {p:fixture_file(p).read_bytes() for p in fixture_tree(original)}
        old_report = failed.read_bytes()
        result = research_loop.run_lattice_research(self.root/name, research_run=first.run_root,
            candidate=candidate, category_root=self.root/'category', max_rounds=2, max_check_rounds=2,
            launch=launch, receive=receive_factory(launch) if receive_factory is not None else None)
        self.assertEqual(before,{p:fixture_file(p).read_bytes() for p in before})
        self.assertEqual(failed.read_bytes(),old_report)
        return result, calls, candidate

    def test_analytical_correction_is_checked_without_changing_the_physical_candidate(self):
        result, calls, original = self.correction_route('analytical-correction')
        self.assertEqual(result['status'],'candidate_ready',result)
        self.assertEqual(calls,['lattice-proposal','proposal-check','lattice-proposal'])
        self.assertEqual(result['rounds_completed'],2)
        self.assertEqual(result['candidate']['revision'],original['revision'])
        self.assertNotEqual(result['candidate']['checks'],list(map(str,original['checks'])))
        # A cold reader gets the same active checks; original failures are
        # retained evidence rather than revived current obligations.
        original['checks'] = []
        cold = research_loop.run_lattice_research(self.root/'cold-correction', candidate=original,
            research_run=result['research_run'], category_root=self.root/'category',
            launch=lambda *_:self.fail('The completed correction must not be repeated.'))
        self.assertEqual(cold['status'],'candidate_ready',cold)
        self.assertEqual(cold['candidate']['checks'],result['candidate']['checks'])

    def test_correction_receives_recovered_context_after_failed_startup(self):
        attempts, received = [], []
        def receiving(ordinary):
            def launch(program, task, run, **options):
                attempts.append((program, run, options.get('resume')))
                if len(attempts) == 1:
                    worker = Worker(run, program, lattice_task=task)
                    self.addCleanup(worker.close)
                    worker.dispatch('lattice-proposal.write', {'name':'retained-note.md',
                        'text':'Completed work before inference failed.', 'freeze':True})
                    worker.checkpoint()
                    (run/'turn.json').write_text('{"kind":"error","code":"TRANSPORT","retryable":true}')
                    return 1
                if len(attempts) == 2:
                    run.mkdir(parents=True)
                    (run/'startup.log').write_text('Failed before Worker startup.\n')
                    return 17
                if len(attempts) == 3:
                    self.assertEqual(options.get('resume'), attempts[0][1])
                return ordinary(program, task, run)
            host = research_host.Host({'python':sys.executable,'read_paths':[],
                'runtime_paths':[], 'review_interval_seconds':.001}, launch=launch)
            def receive(program, task, root, read):
                product, outcome = host.receive(program, task, root, read)
                if len(attempts) == 2:
                    self.assertEqual(outcome['status'], 'stage_incomplete', outcome)
                    # Explicit re-entry after the controlled startup failure.
                    product, outcome = host.receive(program, task, root, read)
                received.append(outcome)
                return product, outcome
            return receive
        result, calls, _ = self.correction_route('hosted-correction', receive_factory=receiving)
        self.assertEqual(result['status'], 'candidate_ready', result)
        self.assertEqual(result['rounds_completed'], 2)
        self.assertEqual(len(attempts), 5)
        self.assertEqual(calls, ['lattice-proposal', 'proposal-check', 'lattice-proposal'])
        self.assertEqual(attempts[1][2], attempts[0][1])
        self.assertEqual(result['research_run'], str(attempts[-1][1]))
        self.assertTrue(all(row['status'] == 'delivered' for row in received))
        cold = research_loop.run_lattice_research(self.root/'cold-hosted-correction',
            candidate=result['candidate'], research_run=result['research_run'],
            category_root=self.root/'category', max_rounds=0,
            launch=lambda *_:self.fail('Completed correction must not launch another role.'))
        self.assertEqual(cold['status'], 'candidate_ready', cold)

    def test_correction_note_nonresult_omission_and_unrelated_check_do_not_clear_failure(self):
        for name, kwargs in [('nonresult',{'recheck_status':'unresolved'}), ('omitted',{'omit':True}),
                             ('physical',{'physical_defect':True}), ('unrelated',{'auxiliary_only':True}),
                             ('repeated-study',{'repeat_study':True})]:
            with self.subTest(name=name):
                result, calls, _ = self.correction_route(name,**kwargs)
                self.assertEqual(result['status'],'definition_or_source_repair_required',result)
                self.assertTrue(result['outstanding_checks'])
                self.assertEqual(result['rounds_completed'],2)
                self.assertLessEqual(len(calls),3)

    def test_replacement_checks_survive_interrupted_feedback_and_explicit_reentry(self):
        for code in (130, 143):
            with self.subTest(returncode=code):
                result, calls, original = self.correction_route('interrupted-correction-'+str(code),
                    after_feedback=lambda worker: code)
                self.assertEqual(result['status'], 'host_interrupted', result)
                self.assertTrue(result['delivery_available'])
                self.assertEqual(calls, ['lattice-proposal', 'proposal-check', 'lattice-proposal'])
                self.assertNotEqual(result['candidate']['checks'], [str(path.resolve()) for path in original['checks']])
                retained = json.loads((self.root/('interrupted-correction-'+str(code))/'result.json').read_bytes())
                self.assertEqual(retained, result)
                cold = research_loop.run_lattice_research(self.root/('cold-interrupted-'+str(code)),
                    candidate=retained['candidate'], research_run=retained['host'],
                    category_root=self.root/'category', max_rounds=0,
                    launch=lambda *_: self.fail('Explicit reentry must reuse the completed correction.'))
                self.assertEqual(cold['status'], 'candidate_ready', cold)
                self.assertEqual(cold['candidate']['checks'], retained['candidate']['checks'])

    def test_interrupted_correction_preserves_failed_or_unanswered_checks(self):
        for name, kwargs in [('failed', {'physical_defect':True}),
                             ('unresolved', {'recheck_status':'unresolved'}), ('omitted', {'omit':True})]:
            with self.subTest(name=name):
                result, calls, original = self.correction_route('interrupted-'+name, **kwargs,
                    after_feedback=lambda worker: 130)
                self.assertEqual(result['status'], 'host_interrupted', result)
                self.assertTrue(result['delivery_available'])
                self.assertEqual(len(calls), 3)
                if name != 'failed':
                    self.assertIn(str(original['checks'][0].resolve()), result['candidate']['checks'])
                cold = research_loop.run_lattice_research(self.root/('cold-'+name),
                    candidate=result['candidate'], research_run=result['host'],
                    category_root=self.root/'category', max_rounds=0,
                    launch=lambda *_: self.fail('No automatic work is authorized.'))
                self.assertEqual(cold['status'], 'definition_or_source_repair_required', cold)
                self.assertTrue(cold['outstanding_checks'])

    def test_recheck_reception_is_independent_of_feedback_integrity(self):
        def corrupt_decision(worker):
            ledger = json.loads(materials.read(worker.run_root, 'worker/ledger.json'))
            ref = ledger['lattice_proposal']['decision']
            path = materials.select(worker.run_root/'lattice', ref['resource']).path
            path.write_bytes(path.read_bytes()+b' ')
            return 17
        result, calls, original = self.correction_route('corrupt-correction-feedback',
            after_feedback=corrupt_decision)
        self.assertEqual(result['status'], 'stage_incomplete', result)
        self.assertFalse(result['delivery_available'])
        self.assertEqual(len(calls), 3)
        self.assertNotEqual(result['candidate']['checks'], [str(path.resolve()) for path in original['checks']])
        cold = research_loop.run_lattice_research(self.root/'cold-corrupt-feedback',
            candidate=result['candidate'], research_run=result['host'],
            category_root=self.root/'category', max_rounds=0,
            launch=lambda *_: self.fail('Corrupt feedback cannot authorize more work.'))
        self.assertEqual(cold['status'], 'stage_incomplete', cold)
        self.assertEqual(cold['stage'], 'read_research')

        accepted, _, _ = self.correction_route('late-correction-feedback-error',
            after_feedback=lambda worker: 17)
        self.assertEqual(accepted['status'], 'candidate_ready', accepted)

    def test_complete_model_action_sources_survive_candidate_feedback_as_original_text(self):
        if not confined.execution_capability()['available']:
            self.skipTest('Qualified confined backend unavailable')
        result, calls = self.route('action-feedback', action=True)
        self.assertEqual(result['status'], 'candidate_ready', result)
        self.assertEqual(calls, ['proposal-check', 'lattice-proposal'] * 2)
        for ordinal in (1, 2):
            step = self.root / ('action-feedback/check-%04d' % ordinal)
            _, inputs, _ = read_task(step / 'feedback-input')
            index = json.loads(inputs['check-evidence.json'])['resources']
            source_refs = [(name, ref) for name, ref in index.items() if name.endswith('.py')]
            self.assertTrue(source_refs)
            for original, ref in source_refs:
                original = original.split('/', 1)[1]
                self.assertTrue(ref['resource'].endswith('.txt'))
                self.assertEqual(inputs[ref['resource'].removeprefix('inputs/')],
                                 (fixture_file(step / 'check-run/checks' / original)).read_bytes())
        # The unchanged formula crosses two check/revision/feedback rounds.
        # Count actual selected originals, not identical logical filenames.
        original = materials.select(self.root/'proposal/lattice', 'revisions/r0001/source.md')
        owners, references = set(), 0
        for index in self.root.rglob(materials.INDEX):
            for name, ref in json.loads(index.read_bytes()).items():
                if ref['sha256'] == binding(original.raw)['sha256']:
                    owners.add(materials.select(index.parent, name, ref).path)
                    references += 1
        self.assertGreater(references, 8)
        self.assertEqual(owners, {original.path})

    def test_completed_first_check_is_received_once_and_changed_candidate_is_rechecked(self):
        failed, _ = self.route('interrupted-check', failure='lattice-proposal')
        self.assertEqual((failed['status'], failed['stage']), ('stage_incomplete', 'lattice-proposal'))
        old = self.root / 'interrupted-check/check-0001/check-run'
        before = {p: fixture_file(p).read_bytes() for p in fixture_tree(old) }
        calls = []
        result = research_loop.run_lattice_research(self.root / 'received-check',
            category_root=self.root / 'category', candidate={'proposal_run': self.root / 'proposal', 'revision': 'r0001', 'checks': []},
            max_check_rounds=2, completed_check_run=old, launch=self.routing_launcher(calls))
        self.assertEqual(result['status'], 'candidate_ready', result)
        self.assertEqual(calls, ['lattice-proposal', 'proposal-check', 'lattice-proposal'])
        request = json.loads((fixture_file(self.root / 'received-check/check-0001/proposal-check.json')).read_bytes())
        self.assertTrue(request['completed_input'])
        self.assertEqual(request['run'], str(old.resolve()))
        self.assertEqual(before, {p: fixture_file(p).read_bytes() for p in before})
        _, files, _ = read_task(self.root / 'received-check/check-0001/feedback-input')
        self.assertEqual(files['check-0001.json'], (fixture_file(old / 'checks/report.json')).read_bytes())

        changed = json.loads((fixture_file(self.root / 'proposal/lattice/revisions/r0001/model.json')).read_bytes())
        changed['terms'][-1]['coefficient'] = 3
        self.worker.dispatch('lattice-proposal.write', {'name': 'changed.json', 'text': json_text(changed)})
        self.worker.dispatch('lattice-proposal.propose', {'model': 'changed.json', 'source': 'source.md',
            'assembly_notes': ['Changed candidate receiving control.'], 'predecessor': 'r0001',
            'change_reason': 'The original check cannot stand in for this different model.'})
        self.worker.checkpoint()
        calls = []
        refused = research_loop.run_lattice_research(self.root / 'wrong-completed-check',
            category_root=self.root / 'category', candidate={'proposal_run': self.root / 'proposal', 'revision': 'r0002', 'checks': []},
            max_check_rounds=1, completed_check_run=old, launch=self.routing_launcher(calls))
        self.assertEqual((refused['status'], refused['stage']), ('stage_incomplete', 'proposal-check'))
        self.assertEqual(calls, [])
        self.assertEqual(before, {p: fixture_file(p).read_bytes() for p in before})

    def test_selected_successor_must_be_submitted_directly_and_reopened_unchanged(self):
        self.prepare()
        worker = Worker(self.root / "repair", "lattice-proposal", self.root / "feedback-input")
        args = {"candidate": "revisions/r0001/record.json", "action": "study", "reason": "Repair the transcription.",
                "sources": ["inputs/check-0001.json"]}
        with self.assertRaises(WorkerRefused):
            worker.dispatch("lattice-proposal.decide", args)
        worker.dispatch("lattice-proposal.write", {"name": "same.json", "text": (fixture_file(self.root / "feedback-input/proposal-model.json")).read_text()})
        worker.dispatch("lattice-proposal.propose", {"model": "same.json", "source": "inputs/proposal-source.md",
            "assembly_notes": ["Direct revision control."], "predecessor": "previous", "change_reason": "Routing control."})
        for action in ("accept_phase", "stop"):
            with self.assertRaises(WorkerRefused):
                worker.dispatch("lattice-proposal.decide", {**args, "action": action})
        worker.dispatch("lattice-proposal.decide", args); worker.checkpoint()
        handoff.reopen_check_feedback(self.root / "repair", candidate=handoff.reopen_proposal(
            self.root / "proposal", "r0001", self.root / "category"), checks=[self.root / "check.json"])
        path = self.root / "repair/lattice/revisions/r0001/model.json"
        fixture_file(path).write_bytes(fixture_file(path).read_bytes() + b" ")
        with self.assertRaises(ValueError): handoff.reopen_lattice_run(self.root / "repair")

    def test_independent_check_feedback_preserves_research_permission(self):
        root = self.root / "closed"
        author, _ = setup_fixture(root, literature_access="disabled")
        original = dict(author.lattice_session.resources)
        handoff.prepare_check_feedback_task(root / "feedback", proposal_run=root / "proposal",
            revision="r0001", category_root=self.root / "category", checks=[root / "check.json"])
        next_author = Worker(root / "repair", "lattice-proposal", root / "feedback")
        self.assertEqual(next_author.dispatch("lattice-proposal.describe", {})["research_policy"], {"literature_access": "disabled"})
        self.assertEqual(next_author.lattice_session.resources["inputs/access.json"], original["inputs/access.json"])
        self.assertEqual(author.lattice_session.resources, original)

    def test_current_settings_survive_check_recheck_and_repair_feedback(self):
        transitions = [(None, None, 'disabled', 'exact'),
                       ('enabled', 'exact', 'disabled', 'microscopic'),
                       ('disabled', 'microscopic', 'enabled', 'exact'),
                       ('disabled', 'exact', None, None)]
        for route in ('check', 'repair', 'first_check'):
            for ordinal, (old_policy, old_preference, policy, preference) in enumerate(transitions):
                with self.subTest(route=route, transition=ordinal):
                    root = self.root / (route + str(ordinal))
                    author, _ = setup_fixture(root, literature_access=old_policy, preference=old_preference)
                    self.addCleanup(author.close)
                    candidate = handoff.reopen_proposal(author.run_root, 'r0001', self.root/'category')
                    original = {name: (kind, materials.data(raw))
                                for name, (kind, raw) in candidate['context'].items()}
                    checks = [] if route == 'first_check' else [root/'check.json']
                    files = handoff.candidate_inputs(candidate=candidate, checks=checks)
                    files = {name: (kind, raw) for name, (kind, raw) in files.items() if kind not in TASK_SETTINGS}
                    if policy is not None:
                        files['current-access.json'] = ('research_policy', json_text({'literature_access': policy}).encode())
                    if preference is not None:
                        files['current-preference.txt'] = ('research_preference', preference.encode())
                    freeze_task(root/'current-input', role='lattice_proposer', files=files)
                    current = Worker(root/'current-run', 'lattice-proposal', root/'current-input')
                    self.addCleanup(current.close)
                    observations = []

                    def observe(worker):
                        description = worker.dispatch('lattice-proposal.describe', {})
                        self.assertEqual(description['research_policy']['literature_access'], policy or 'enabled')
                        self.assertEqual(description['research_preference'], preference or 'neutral')
                        with patch.object(lattice_research, 'search_arxiv', return_value=({'status': 'retrieved'}, {})) as search, \
                             patch.object(lattice_research, 'fetch_arxiv', return_value=({'status': 'retrieved'}, {})) as fetch, \
                             patch('autotqft.realization.lattice_program.Session.pace_retrieval'):
                            for name, args in [('search', {'query': 'feedback control'}),
                                               ('fetch', {'arxiv_id': '0001.00001'})]:
                                result = worker.dispatch('lattice-proposal.' + name, args)
                                if policy == 'disabled':
                                    self.assertEqual(result['reason'], 'literature_disabled_by_task_policy')
                                else:
                                    self.assertEqual(result['status'], 'retrieved')
                            self.assertEqual(search.call_count, int(policy != 'disabled'))
                            self.assertEqual(fetch.call_count, int(policy != 'disabled'))
                        observations.append(worker.run_root)
                        return description

                    described = observe(current)
                    previous = described['predecessor']
                    args = {'action': 'check' if route == 'check' else 'study',
                            'candidate': candidate_ref(current, 'previous'),
                            'reason': 'Resolve the retained source question with current task settings.',
                            'sources': described['decision_guidance']['required_sources'] or ['inputs/proposal-model.json']}
                    if route == 'check':
                        args['checks'] = [{'subjects': {'model': 'inputs/proposal-model.json',
                                                       'source': previous['source_resource']},
                                           'question': 'Check the original source-fidelity finding.',
                                           'resources': previous['required_feedback']}]
                    current.dispatch('lattice-proposal.decide', args)
                    current.checkpoint()

                    def launch(program, task, run):
                        worker = Worker(run, program, **{('check_task' if program == 'proposal-check' else 'lattice_task'): task})
                        self.addCleanup(worker.close)
                        if program == 'proposal-check':
                            _, inputs, _ = read_task(task, role='proposal_check')
                            subjects = json.loads(inputs['subject.json'])
                            model_key, source_key = ('model', 'source') if route == 'check' else ('model_binding', 'source_binding')
                            rows = density_check(task/subjects[model_key]['name'],
                                                 task/subjects[source_key]['name'])['checks']
                            for row in rows:
                                row['role'] = 'subject_claim'
                            worker.dispatch('proposal-check.write', {'name': 'checker.txt', 'text': 'Exact four-state source control.'})
                            worker.dispatch('proposal-check.write', {'name': 'report.json',
                                'text': json_text({'checks': rows, 'phase_assessment': 'not_assessed'})})
                            worker.dispatch('proposal-check.report', {'report': 'report.json', 'checker': 'drafts/checker.txt',
                                'evidence': ['inputs/'+ref['name'] for ref in subjects.values()]})
                        else:
                            described = observe(worker)
                            manifest, inputs, _ = read_task(task)
                            for kind, raw in original.values():
                                if kind in TASK_SETTINGS:
                                    self.assertTrue(any(e['kind'] == 'reference' and inputs[e['name']] == raw
                                                        for e in manifest['files']))
                            worker.dispatch('lattice-proposal.decide', {'action': 'stop', 'stop_kind': 'complete_episode',
                                'candidate': candidate_ref(worker, 'previous'), 'reason': 'Finish this routing control.',
                                'sources': described['decision_guidance']['required_sources']})
                        worker.checkpoint()
                        return 0

                    result = research_loop.run_lattice_research(root/'loop', research_run=current.run_root,
                        candidate={'proposal_run': author.run_root, 'revision': 'r0001', 'checks': checks},
                        category_root=self.root/'category', max_rounds=1, max_check_rounds=1, launch=launch)
                    self.assertEqual(result['status'], 'stopped_by_proposer', result)
                    self.assertEqual(len(observations), 2)
                    reopened = handoff.reopen_proposal(author.run_root, 'r0001', self.root/'category')
                    self.assertEqual(original, {name: (kind, materials.data(raw))
                                               for name, (kind, raw) in reopened['context'].items()})

    def test_injected_checker_failures_preserve_nonresults_per_requested_case(self):
        # Fault-injection control only; no honeycomb conformance is asserted.
        path = self.root / "proposal/lattice/revisions/r0001"
        cases = [{"shape": [2, 2], "periodic": [True, True]},
                 {"shape": [3, 2], "periodic": [False, True]}]
        with patch.object(honeycomb, "SOURCE_SHA256", binding(SOURCE.encode())["sha256"]):
            with patch.object(honeycomb, "interpret", side_effect=MemoryError):
                report = honeycomb.review_candidate(fixture_file(path / "model.json"), fixture_file(path / "source.md"), instances=cases)
            self.assertEqual(report["checks"][0]["status"], "unresolved")
            with patch.object(honeycomb, "check_action", side_effect=[TimeoutError, RuntimeError]):
                report = honeycomb.review_candidate(fixture_file(path / "model.json"), fixture_file(path / "source.md"), instances=cases)
            action = next(c for c in report["checks"] if c["id"] == "finite_source_action")
            self.assertEqual(action["status"], "implementation_failure")
            self.assertEqual([c["status"] for c in action["findings"]["instances"]],
                             ["unresolved", "implementation_failure"])
            self.assertEqual([c["status"] for c in report["checks"] if c["area"] == "mechanism"],
                             ["not_checked", "not_checked"])
            read_proposal_check(json_text(report), report["subject"])

    def test_failed_action_feedback_drives_a_revision_and_independent_recheck(self):
        before = {p.relative_to(self.root): fixture_file(p).read_bytes() for p in fixture_tree(self.root / "proposal") }
        self.assertEqual(self.review["checks"][0]["findings"]["counterexamples"],
                         [{"state": [1, 1], "expected_energy": 10, "actual_diagonal": "4"}])
        with patch.object(subprocess, "Popen", side_effect=AssertionError("No solver or model in preparation.")):
            self.prepare()
        author = Worker(self.root / "repair", "lattice-proposal", self.root / "feedback-input")
        previous = author.dispatch("lattice-proposal.describe", {})["predecessor"]
        self.assertEqual(previous["feedback_stage"], "proposal_checks")
        model = json.loads((fixture_file(self.root / "feedback-input/proposal-model.json")).read_text())
        model["terms"][-1]["coefficient"] = 3
        author.dispatch("lattice-proposal.write", {"name": "corrected.json", "text": json_text(model)})
        revised = author.dispatch("lattice-proposal.propose", {"model": "corrected.json", "source": previous["source_resource"],
                    "assembly_notes": ["Correct the model against the unchanged source formula."],
                    "predecessor": "previous", "change_reason": "Independent source-action counterexample."})
        author.checkpoint()
        self.assertEqual(revised["source_binding"], previous["source_binding"])
        self.assertNotEqual(revised["model_binding"], previous["model_binding"])
        self.assertEqual(revised["predecessor_origin"], previous["origin"])
        self.assertEqual(revised["physical_constraints"], "not_checked")
        response = author.dispatch('lattice-proposal.decide', {'action': 'study',
            'reason': 'The new candidate needs a fresh independent source check.',
            'candidate': candidate_ref(author, 'r0001'), 'sources': previous['required_feedback']})
        self.assertEqual(response['candidate']['resource'], 'revisions/r0001/record.json')
        author.checkpoint()
        with self.assertRaisesRegex(ValueError, 'exact subject|bind this model/source'):
            self.prepare('stale-check-input', [self.root / 'check.json'], 'repair')
        author.checkpoint()
        path = self.root / "repair/lattice/revisions/r0001"
        recheck = density_check(path / "model.json", path / "source.md")
        self.assertEqual(recheck["checks"][0]["status"], "passed")
        (fixture_file(self.root / "recheck.json")).write_text(json_text(recheck))
        self.prepare("rechecked-input", [self.root / "recheck.json"], "repair")
        _, inputs, _ = read_task(self.root / "rechecked-input")
        self.assertEqual(json.loads(inputs["check-0001.json"])["subject"], recheck["subject"])
        self.assertIn(json_text(self.review).encode(), inputs.values())
        self.assertEqual(before, {p.relative_to(self.root): fixture_file(p).read_bytes() for p in fixture_tree(self.root / "proposal") })

    def test_every_supplied_check_is_required_including_nonresults(self):
        second = deepcopy(self.review)
        second["checks"] = [{"id": "resource_control", "area": "mechanism", "status": "unresolved",
                             "claim": "Explicitly injected nonresult transport control.", "scope": "Fixture only.",
                             "findings": {"reason": "Injected resource exhaustion, not physical counterevidence."}}]
        (fixture_file(self.root / "nonresult.json")).write_text(json_text(second))
        self.prepare(checks=[self.root / "check.json", self.root / "nonresult.json"])
        author = Worker(self.root / "feedback", "lattice-proposal", self.root / "feedback-input")
        args = {"candidate": candidate_ref(author, "previous"), "action": "stop", "reason": "Retain failure and the separate nonresult.",
                "stop_kind": "pause",
                "sources": ["inputs/check-0001.json"]}
        with self.assertRaisesRegex(WorkerRefused, "every supplied required"):
            author.dispatch("lattice-proposal.decide", args)
        args["sources"].append("inputs/check-0002.json")
        result = author.dispatch("lattice-proposal.decide", args)
        self.assertEqual(result["decision_authority"], "lattice_research_choice_not_a_scientific_verdict")
        self.assertEqual(author.ledger["lattice_proposal"]["revisions"], [])

    def test_unavailable_source_checker_remains_explicit_feedback(self):
        path = self.root / "proposal/lattice/revisions/r0001"
        with patch.object(honeycomb, "interpret", side_effect=AssertionError("No calculation for an unsupported source.")):
            unavailable = honeycomb.review_candidate(fixture_file(path / "model.json"), fixture_file(path / "source.md"))
        self.assertEqual(unavailable["checks"][0]["status"], "unsupported")
        (fixture_file(self.root / "unavailable.json")).write_text(json_text(unavailable))
        self.prepare(checks=[self.root / "unavailable.json"])
        author = Worker(self.root / "feedback", "lattice-proposal", self.root / "feedback-input")
        result = author.dispatch('lattice-proposal.decide', {'action': 'study', 'reason': 'This checker cannot interpret the source; the candidate is not refuted.', 'candidate': candidate_ref(author, 'previous'), 'sources': ['inputs/check-0001.json']})
        self.assertEqual(result["action"], "study")

    def test_mismatched_and_malformed_check_reports_never_prepare_a_task(self):
        for case in ("model", "source", "phase", "status", "empty", "scope", "duplicate_id", "checker"):
            value = deepcopy(self.review)
            if case in ("model", "source"):
                value["subject"][case + "_binding"]["sha256"] = "0"*64
            elif case == "phase": value["phase_assessment"] = "verified"
            elif case == "status": value["checks"][0]["status"] = "phase_verified"
            elif case == "empty": value["checks"] = []
            elif case == "scope": value["checks"][0].pop("scope")
            elif case == "duplicate_id": value["checks"].append(value["checks"][0])
            else: value["checker"]["source_binding"]["byte_count"] = True
            path = self.root / (case + ".json"); fixture_file(path).write_text(json_text(value))
            with self.subTest(case=case), self.assertRaises(ValueError):
                self.prepare(case, [path])
            self.assertFalse((self.root / case).exists())

    def test_ambiguous_json_and_empty_requests_are_refused(self):
        raw = json_text(self.review)
        for bad in (raw.replace('"phase_assessment":', '"phase_assessment":"not_assessed","phase_assessment":'),
                    raw.replace('"states_checked": 4', '"states_checked": NaN')):
            with self.assertRaises(ValueError): read_proposal_check(bad, self.review["subject"])
        with self.assertRaisesRegex(ValueError, "At least one"):
            handoff.prepare_check_feedback_task(self.root / "empty", proposal_run=self.root / "proposal",
                                               revision="r0001", category_root=self.root / "category", checks=[])

    def test_linked_reviews_and_output_inside_evidence_are_refused(self):
        linked = self.root / "linked.json"; linked.symlink_to(self.root / "check.json")
        with self.assertRaisesRegex(ValueError, "Linked|without links"):
            self.prepare(checks=[linked])
        with self.assertRaisesRegex(ValueError, "outside"):
            self.prepare("proposal/new-input")
        self.assertFalse((self.root / "proposal/new-input").exists())

    def test_task_tampering_and_mixed_feedback_do_not_bypass_subject_or_numerical_requirements(self):
        self.prepare()
        root = self.root / "feedback-input"
        manifest, inputs, _ = read_task(root)
        for case in ("subject", "mixed"):
            changed = {e["name"]: (e["kind"], inputs[e["name"]]) for e in manifest["files"]}
            if case == "subject":
                review = deepcopy(self.review); review["subject"]["model_binding"]["sha256"] = "1"*64
                changed["check-0001.json"] = ("proposal_check", json_text(review).encode())
            else:
                parent = json.loads(inputs["predecessor.json"]); parent["required_feedback"].append("blind.json")
                changed["predecessor.json"] = ("predecessor", json_text(parent).encode())
                changed["blind.json"] = ("blind_feedback", b"{}")
            task = self.root / (case + "-input"); freeze_task(task, role="lattice_proposer", files=changed)
            with self.subTest(case=case), self.assertRaises(ValueError):
                Worker(self.root / case, "lattice-proposal", task)

    def test_reuse_requires_the_declared_predecessor_and_other_roles_remain_unavailable(self):
        self.prepare()
        author = Worker(self.root / "feedback", "lattice-proposal", self.root / "feedback-input")
        previous = author.dispatch("lattice-proposal.describe", {})["predecessor"]
        author.dispatch("lattice-proposal.write", {"name": "same.json", "text": (fixture_file(self.root / "feedback-input/proposal-model.json")).read_text()})
        with self.assertRaises(WorkerRefused):
            author.dispatch("lattice-proposal.propose", {"model": "same.json", "source": previous["source_resource"],
                            "assembly_notes": ["Must name the predecessor before source reuse."]})
        for method in ("numerical-study.run", "finite-symmetry.validate", "target-comparison.assess"):
            with self.assertRaises(WorkerRefused): author.dispatch(method, {})


if __name__ == "__main__":
    unittest.main()
