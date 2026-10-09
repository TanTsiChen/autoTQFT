"""Independent tiny action checks, exact feedback joins and actual revisions.

The category value is transport-only; public retained-category reopening is
qualified separately and in the retained actual-model episode. No synthetic
positive category receipt or phase evidence is created here.
"""

from copy import deepcopy
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from autotqft.backends import confined
from autotqft.dshworker import Worker, WorkerRefused
from autotqft.lattice.expressions import load
from autotqft.lattice.model import interpret
from autotqft.realization import honeycomb_proposal_check as honeycomb
from autotqft.realization import study_handoff as handoff
from autotqft.realization import research_loop, lattice_research
from autotqft.realization.lattice_task import (
    binding, freeze_task, json_text, read_proposal_check, read_task)


ROOT = Path(__file__).resolve().parents[3]
CATEGORY = {"fixture": "transport only; not verified category evidence"}
SOURCE = "H/E0 = 2*n_A + 5*n_B + 3*n_A*n_B on one cell; n=diag(0,1).\n"


def density_check(model_path, source_path):
    """Independent fixed-formula action on all four states; no eigensolve."""
    model = interpret(load(model_path))
    if Path(source_path).read_text() != SOURCE or model.dimension != 4:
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
    return {"subject": {"model_binding": binding(Path(model_path).read_bytes()),
                        "source_binding": binding(Path(source_path).read_bytes())},
            "checker": {"name": "independent density-formula test control",
                        "source_binding": binding(Path(__file__).read_bytes())},
            "checks": [{"id": "density_action", "area": "source_fidelity",
                        "status": "failed" if witnesses else "passed",
                        "claim": "The model expresses H/E0=2*n_A+5*n_B+3*n_A*n_B.",
                        "scope": "Every basis state in the four-dimensional one-cell space.",
                        "findings": {"states_checked": 4, "counterexamples": witnesses}}],
            "phase_assessment": "not_assessed"}


def setup_fixture(root, *, literature_access=None, physical_conditions=None):
    """Freeze a definition-valid transcription error using the ordinary writer."""
    root = Path(root)
    files = {
        "category.json": ("category", json_text(CATEGORY).encode()),
        "brief.md": ("brief", b"Explicit transcription-repair control; not a model-discovery experiment.")}
    if literature_access is not None:
        files["access.json"] = ("research_policy", json_text({"literature_access": literature_access}).encode())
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
    (root / "check.json").write_text(json_text(review))
    return worker, review


class ProposalCheckFeedbackTest(unittest.TestCase):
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
        model = load(root/'proposal/lattice/revisions/r0001/model.json')
        model['terms'][-1]['coefficient']=3
        repair.dispatch('lattice-proposal.write',{'name':'model.json','text':json_text(model)})
        result=repair.dispatch('lattice-proposal.propose',{'model':'model.json',
            'source':previous['source_resource'], 'physical_conditions':reference,
            'assembly_notes':['Repair the source coefficient; keep the physical question.'],
            'predecessor':'previous', 'change_reason':'Correct the independently checked sign.'})
        self.assertEqual(result['physical_conditions_binding'],previous['physical_conditions_binding'])
        repair.dispatch('lattice-proposal.respond',{'revision':'previous','decision':'revise',
            'successor_revision':result['revision'], 'reason':'Correct H; retain fixed number.',
            'feedback_resources':previous['required_feedback']})
        repair.checkpoint()
        handoff.reopen_check_feedback(repair.run_root,proposal_run=root/'proposal',revision='r0001',
            category_root=self.root/'category',checks=[root/'check.json'])
        candidate=handoff.reopen_proposal(repair.run_root,result['revision'],self.root/'category')
        self.assertEqual(candidate['physical_conditions'],conditions)
        self.assertEqual(candidate['files']['physical_conditions.json'],
                         (root/'proposal/lattice/revisions/r0001/physical_conditions.json').read_bytes())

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

    def routing_launcher(self, calls, *, revise=True, select=True, stop=False, failure=None, status=None, action=False):
        def launch(program, task, run):
            calls.append(program)
            if program == failure:
                return 19
            worker = Worker(run, program, **{("check_task" if program == "proposal-check" else "lattice_task"): task})
            if program == "proposal-check":
                self.assertFalse((task / "category.json").exists())
                self.assertFalse((task / "proposal.json").exists())
                report = density_check(task / "model.json", task / "source.md")
                if action:
                    result = worker.dispatch("proposal-check.action", {"model": "inputs/model.json",
                        "states": [[0, 0], [0, 1], [1, 0], [1, 1]]})
                    self.assertEqual(result["status"], "completed")
                for row in report["checks"]:
                    row["role"] = "subject_claim"
                if status is not None:
                    report["checks"][0]["status"] = status
                worker.dispatch("proposal-check.write", {"name": "checker.txt", "text": Path(__file__).read_text()})
                worker.dispatch("proposal-check.write", {"name": "report.json", "text": json_text({
                    "checks": report["checks"], "phase_assessment": "not_assessed"})})
                worker.dispatch("proposal-check.report", {"report": "report.json", "checker": "drafts/checker.txt",
                    "evidence": ["inputs/model.json", "inputs/source.md"]})
            else:
                previous = worker.dispatch("lattice-proposal.describe", {})["predecessor"]
                report = json.loads((task / "check-0001.json").read_bytes())
                args = {"revision": "previous", "reason": "Respond to the independently calculated finite action.",
                        "feedback_resources": previous["required_feedback"], "decision": "continue"}
                if stop:
                    args.update(decision="stop", stop_kind="pause")
                elif revise and report["checks"][0]["status"] == "failed":
                    model = json.loads((task / "proposal-model.json").read_bytes())
                    model["terms"][-1]["coefficient"] = 3
                    worker.dispatch("lattice-proposal.write", {"name": "repair.json", "text": json_text(model)})
                    worker.dispatch("lattice-proposal.propose", {"model": "repair.json", "source": previous["source_resource"],
                        "assembly_notes": ["Restore the source coefficient."], "predecessor": "previous", "change_reason": "Finite action counterexample."})
                    args["decision"] = "revise"
                    if select:
                        args["successor_revision"] = "r0001"
                worker.dispatch("lattice-proposal.respond", args)
            worker.checkpoint()
            return 0
        return launch

    def route(self, name, *, rounds=2, **options):
        calls = []
        result = research_loop.run_candidate_checks(self.root / name, category_root=self.root / "category",
            proposal_run=self.root / "proposal", revision="r0001", max_rounds=rounds,
            launch=self.routing_launcher(calls, **options))
        return result, calls

    def test_automatic_check_feedback_repairs_and_rechecks_the_exact_successor(self):
        before = {p: p.read_bytes() for p in (self.root / "proposal").rglob("*") if p.is_file()}
        result, calls = self.route("automatic")
        self.assertEqual(result["status"], "candidate_ready", result)
        self.assertEqual(calls, ["proposal-check", "lattice-proposal"] * 2)
        candidate = result["candidate"]
        self.assertEqual(candidate["proposal_run"], str((self.root / "automatic/check-0001/feedback-run").resolve()))
        reports = [json.loads((self.root / ("automatic/check-%04d/check-run/checks/report.json" % n)).read_bytes()) for n in (1, 2)]
        self.assertEqual([r["checks"][0]["status"] for r in reports], ["failed", "passed"])
        self.assertTrue(all(r["qualification"] == "required_separately" for r in reports))
        self.assertNotEqual(reports[0]["subject"], reports[1]["subject"])
        handoff.reopen_check_feedback(result["research_run"], category_root=self.root / "category", **candidate)
        self.assertEqual(before, {p: p.read_bytes() for p in before})
        old_report = json_text(reports[0]).encode()
        _, final_inputs, _ = read_task(self.root / "automatic/check-0002/feedback-input")
        self.assertIn(old_report, final_inputs.values())
        evidence = json.loads(final_inputs["check-evidence.json"])["resources"]
        self.assertIn("materials/checker.txt", evidence)
        reader = Worker(self.root / "evidence-reader", "lattice-proposal", self.root / "automatic/check-0002/feedback-input")
        for original, ref in evidence.items():
            expected = (self.root / "automatic/check-0002/check-run/checks" / original).read_bytes()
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
            ("unselected", {"select": False}, "revision_required", 2),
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
                self.assertTrue(ref['resource'].endswith('.txt'))
                self.assertEqual(inputs[ref['resource'].removeprefix('inputs/')],
                                 (step / 'check-run/checks' / original).read_bytes())

    def test_completed_first_check_is_received_once_and_changed_candidate_is_rechecked(self):
        failed, _ = self.route('interrupted-check', failure='lattice-proposal')
        self.assertEqual((failed['status'], failed['stage']), ('stage_incomplete', 'lattice-proposal'))
        old = self.root / 'interrupted-check/check-0001/check-run'
        before = {p: p.read_bytes() for p in old.rglob('*') if p.is_file()}
        calls = []
        result = research_loop.run_candidate_checks(self.root / 'received-check',
            category_root=self.root / 'category', proposal_run=self.root / 'proposal', revision='r0001',
            max_rounds=2, completed_check_run=old, launch=self.routing_launcher(calls))
        self.assertEqual(result['status'], 'candidate_ready', result)
        self.assertEqual(calls, ['lattice-proposal', 'proposal-check', 'lattice-proposal'])
        request = json.loads((self.root / 'received-check/check-0001/proposal-check.json').read_bytes())
        self.assertTrue(request['completed_input'])
        self.assertEqual(request['run'], str(old.resolve()))
        self.assertEqual(before, {p: p.read_bytes() for p in before})
        _, files, _ = read_task(self.root / 'received-check/check-0001/feedback-input')
        self.assertEqual(files['check-0001.json'], (old / 'checks/report.json').read_bytes())

        changed = json.loads((self.root / 'proposal/lattice/revisions/r0001/model.json').read_bytes())
        changed['terms'][-1]['coefficient'] = 3
        self.worker.dispatch('lattice-proposal.write', {'name': 'changed.json', 'text': json_text(changed)})
        self.worker.dispatch('lattice-proposal.propose', {'model': 'changed.json', 'source': 'source.md',
            'assembly_notes': ['Changed candidate receiving control.'], 'predecessor': 'r0001',
            'change_reason': 'The original check cannot stand in for this different model.'})
        self.worker.checkpoint()
        calls = []
        refused = research_loop.run_candidate_checks(self.root / 'wrong-completed-check',
            category_root=self.root / 'category', proposal_run=self.root / 'proposal', revision='r0002',
            max_rounds=1, completed_check_run=old, launch=self.routing_launcher(calls))
        self.assertEqual((refused['status'], refused['stage']), ('stage_incomplete', 'proposal-check'))
        self.assertEqual(calls, [])
        self.assertEqual(before, {p: p.read_bytes() for p in before})

    def test_selected_successor_must_be_submitted_directly_and_reopened_unchanged(self):
        self.prepare()
        worker = Worker(self.root / "repair", "lattice-proposal", self.root / "feedback-input")
        args = {"revision": "previous", "decision": "revise", "reason": "Repair the transcription.",
                "feedback_resources": ["inputs/check-0001.json"], "successor_revision": "r0001"}
        with self.assertRaises(WorkerRefused):
            worker.dispatch("lattice-proposal.respond", args)
        worker.dispatch("lattice-proposal.write", {"name": "same.json", "text": (self.root / "feedback-input/proposal-model.json").read_text()})
        worker.dispatch("lattice-proposal.propose", {"model": "same.json", "source": "inputs/proposal-source.md",
            "assembly_notes": ["Direct revision control."], "predecessor": "previous", "change_reason": "Routing control."})
        for decision in ("continue", "stop"):
            with self.assertRaises(WorkerRefused):
                worker.dispatch("lattice-proposal.respond", {**args, "decision": decision})
        worker.dispatch("lattice-proposal.respond", args); worker.checkpoint()
        handoff.reopen_check_feedback(self.root / "repair", proposal_run=self.root / "proposal", revision="r0001",
                                     category_root=self.root / "category", checks=[self.root / "check.json"])
        path = self.root / "repair/lattice/revisions/r0001/model.json"
        path.write_bytes(path.read_bytes() + b" ")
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

    def test_injected_checker_failures_preserve_nonresults_per_requested_case(self):
        # Fault-injection control only; no honeycomb conformance is asserted.
        path = self.root / "proposal/lattice/revisions/r0001"
        cases = [{"shape": [2, 2], "periodic": [True, True]},
                 {"shape": [3, 2], "periodic": [False, True]}]
        with patch.object(honeycomb, "SOURCE_SHA256", binding(SOURCE.encode())["sha256"]):
            with patch.object(honeycomb, "interpret", side_effect=MemoryError):
                report = honeycomb.review_candidate(path / "model.json", path / "source.md", instances=cases)
            self.assertEqual(report["checks"][0]["status"], "unresolved")
            with patch.object(honeycomb, "check_action", side_effect=[TimeoutError, RuntimeError]):
                report = honeycomb.review_candidate(path / "model.json", path / "source.md", instances=cases)
            action = next(c for c in report["checks"] if c["id"] == "finite_source_action")
            self.assertEqual(action["status"], "implementation_failure")
            self.assertEqual([c["status"] for c in action["findings"]["instances"]],
                             ["unresolved", "implementation_failure"])
            self.assertEqual([c["status"] for c in report["checks"] if c["area"] == "mechanism"],
                             ["not_checked", "not_checked"])
            read_proposal_check(json_text(report), report["subject"])

    def test_failed_action_feedback_drives_a_revision_and_independent_recheck(self):
        before = {p.relative_to(self.root): p.read_bytes() for p in (self.root / "proposal").rglob('*') if p.is_file()}
        self.assertEqual(self.review["checks"][0]["findings"]["counterexamples"],
                         [{"state": [1, 1], "expected_energy": 10, "actual_diagonal": "4"}])
        with patch.object(subprocess, "Popen", side_effect=AssertionError("No solver or model in preparation.")):
            self.prepare()
        author = Worker(self.root / "repair", "lattice-proposal", self.root / "feedback-input")
        previous = author.dispatch("lattice-proposal.describe", {})["predecessor"]
        self.assertEqual(previous["feedback_stage"], "proposal_checks")
        author.dispatch("lattice-proposal.respond", {"revision": "previous", "decision": "revise",
                        "reason": "The independent |11> action is 4 rather than 10; restore the density coefficient.",
                        "feedback_resources": previous["required_feedback"]})
        model = json.loads((self.root / "feedback-input/proposal-model.json").read_text())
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
        with self.assertRaisesRegex(WorkerRefused, "bind this model/source"):
            author.dispatch("lattice-proposal.respond", {"revision": "r0001", "decision": "continue",
                            "reason": "A stale check must not apply to the changed candidate.",
                            "feedback_resources": previous["required_feedback"]})
        response = author.dispatch("lattice-proposal.respond", {"revision": "r0001", "decision": "continue",
                        "reason": "The new definition is valid; independent source conformance still needs a fresh check.",
                        "feedback_resources": ["revisions/r0001/record.json"]})
        self.assertEqual(response["subject"]["model_binding"], revised["model_binding"])
        author.checkpoint()
        path = self.root / "repair/lattice/revisions/r0001"
        recheck = density_check(path / "model.json", path / "source.md")
        self.assertEqual(recheck["checks"][0]["status"], "passed")
        (self.root / "recheck.json").write_text(json_text(recheck))
        self.prepare("rechecked-input", [self.root / "recheck.json"], "repair")
        _, inputs, _ = read_task(self.root / "rechecked-input")
        self.assertEqual(json.loads(inputs["check-0001.json"])["subject"], recheck["subject"])
        self.assertEqual(json.loads(inputs["prior-check-0001.json"])["subject"], self.review["subject"])
        self.assertEqual(before, {p.relative_to(self.root): p.read_bytes() for p in (self.root / "proposal").rglob('*') if p.is_file()})

    def test_every_supplied_check_is_required_including_nonresults(self):
        second = deepcopy(self.review)
        second["checks"] = [{"id": "resource_control", "area": "mechanism", "status": "unresolved",
                             "claim": "Explicitly injected nonresult transport control.", "scope": "Fixture only.",
                             "findings": {"reason": "Injected resource exhaustion, not physical counterevidence."}}]
        (self.root / "nonresult.json").write_text(json_text(second))
        self.prepare(checks=[self.root / "check.json", self.root / "nonresult.json"])
        author = Worker(self.root / "feedback", "lattice-proposal", self.root / "feedback-input")
        args = {"revision": "previous", "decision": "stop", "reason": "Retain failure and the separate nonresult.",
                "stop_kind": "pause",
                "feedback_resources": ["inputs/check-0001.json"]}
        with self.assertRaisesRegex(WorkerRefused, "every required"):
            author.dispatch("lattice-proposal.respond", args)
        args["feedback_resources"].append("inputs/check-0002.json")
        result = author.dispatch("lattice-proposal.respond", args)
        self.assertEqual(result["decision_authority"], "proposer_research_decision_not_a_scientific_verdict")
        self.assertEqual(author.ledger["lattice_proposal"]["revisions"], [])

    def test_unavailable_source_checker_remains_explicit_feedback(self):
        path = self.root / "proposal/lattice/revisions/r0001"
        with patch.object(honeycomb, "interpret", side_effect=AssertionError("No calculation for an unsupported source.")):
            unavailable = honeycomb.review_candidate(path / "model.json", path / "source.md")
        self.assertEqual(unavailable["checks"][0]["status"], "unsupported")
        (self.root / "unavailable.json").write_text(json_text(unavailable))
        self.prepare(checks=[self.root / "unavailable.json"])
        author = Worker(self.root / "feedback", "lattice-proposal", self.root / "feedback-input")
        result = author.dispatch("lattice-proposal.respond", {"revision": "previous", "decision": "continue",
                    "reason": "This checker cannot interpret the source; the candidate is not refuted.",
                    "feedback_resources": ["inputs/check-0001.json"]})
        self.assertEqual(result["decision"], "continue")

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
            path = self.root / (case + ".json"); path.write_text(json_text(value))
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
        with self.assertRaisesRegex(ValueError, "Linked"):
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
        author.dispatch("lattice-proposal.write", {"name": "same.json", "text": (self.root / "feedback-input/proposal-model.json").read_text()})
        with self.assertRaises(WorkerRefused):
            author.dispatch("lattice-proposal.propose", {"model": "same.json", "source": previous["source_resource"],
                            "assembly_notes": ["Must name the predecessor before source reuse."]})
        for method in ("numerical-study.run", "finite-symmetry.validate", "target-comparison.assess"):
            with self.assertRaises(WorkerRefused): author.dispatch(method, {})


if __name__ == "__main__":
    unittest.main()
