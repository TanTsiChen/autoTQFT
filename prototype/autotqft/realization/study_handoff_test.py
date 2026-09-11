"""Actual tiny numerical joins and separate comparison/proposer continuation.

The category fixture is transport-only; actual retained-category reopening is
qualified separately. No simulated analysis establishes a physical phase.
"""

from copy import deepcopy
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from autotqft.dshworker import Worker, WorkerRefused
from autotqft.realization import study_handoff as handoff
from autotqft.realization.lattice_task import binding, freeze_task, json_text
from autotqft.realization.numerical_program import prepare_task
from autotqft.realization import numerical_program
from autotqft.realization.dense_reference import ReferenceUnavailable


ROOT = Path(__file__).resolve().parents[3]
CATEGORY = {"fixture": "category transport only; public-reader join mocked"}


def setup_fixture(root, *, literature_access=None, policy_name="access.json"):
    """Create real proposal and numerical records using their existing writers."""
    root = Path(root)
    files = {"category.json": ("category", json_text(CATEGORY).encode()),
             "brief.md": ("brief", b"A scoped interface control."),
             "interpretation.json": ("physical_interpretation", b'{"fixture":"conditional target data"}')}
    if literature_access is not None:
        files[policy_name] = ("research_policy", json_text({"literature_access": literature_access}).encode())
    freeze_task(root / "proposal-input", role="lattice_proposer", files=files)
    author = Worker(root / "proposal", "lattice-proposal", lattice_task=root / "proposal-input")
    model = (ROOT / "harness/contracts/examples/lattice-v2/binary-cell.json").read_text()
    author.dispatch("lattice-proposal.write", {"name": "model.json", "text": model})
    author.dispatch("lattice-proposal.write", {"name": "source.md", "text": "Fixture density Hamiltonian; no independent source-conformance claim."})
    author.dispatch("lattice-proposal.propose", {"model": "model.json", "source": "source.md", "assembly_notes": ["Transport control."]})
    author.checkpoint()
    prepare_task(root / "proposal/lattice/revisions/r0001/model.json", root / "numerical-input",
                 {"max_dimension": 256, "max_cells": 8, "max_runs": 2, "quality_tolerance": 1e-9})
    numerical = Worker(root / "numerical", "numerical-study", numerical_task=root / "numerical-input")
    numerical.dispatch("numerical-study.plan", {"shape": [1, 1], "reason": "Complete tiny reference spectrum."})
    numerical.dispatch("numerical-study.run", {"plan": "p0001"})
    numerical.dispatch("numerical-study.plan", {"shape": [1, 1], "reason": "A separately recorded unavailable-attempt control."})
    with patch("autotqft.realization.numerical_program.dense_reference.solve", side_effect=ReferenceUnavailable("Synthetic unavailable capability.")):
        numerical.dispatch("numerical-study.run", {"plan": "p0002"})
    numerical.dispatch("numerical-study.analyze", {"observations": "One full finite spectrum and one operational nonresult.",
                       "limitations": "No scaling or phase discrimination.", "next_questions": "Further qualified evidence."})
    numerical.checkpoint()
    return numerical


def comparison_args():
    return {"comparisons": [{"claim": "A thermodynamic target has not been identified.",
            "assumptions": "A finite spectrum alone is insufficient.", "relation": "unresolved",
            "reasoning": "The tiny computed case and unavailable attempt remain distinct.",
            "limitations": "Synthetic interpretation; no scientific classification.",
            "target_resources": ["inputs/interpretation.json"],
            "evidence_resources": ["inputs/blind-analysis.json"]}],
            "alternatives": "Ordinary mechanisms remain unresolved.", "missing_evidence": "Scaling and discriminating observations.",
            "feedback": "Review the candidate without rewriting the original study."}


class StudyHandoffTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.numerical = setup_fixture(self.root)
        patched = patch.object(handoff, "export_category_input", return_value=deepcopy(CATEGORY))
        patched.start()
        self.addCleanup(patched.stop)

    def prepare(self, output="comparison-input"):
        return handoff.prepare_comparison_task(self.root / output, proposal_run=self.root / "proposal",
                    revision="r0001", category_root=self.root / "category", numerical_run=self.root / "numerical")

    def snapshot(self):
        return {str(p.relative_to(self.root)): p.read_bytes() for name in ("proposal", "numerical")
                for p in (self.root / name).rglob('*') if p.is_file()}

    def test_comparison_feedback_keeps_research_policy_outside_numerical_inputs(self):
        root = self.root / "closed"
        # The active kind determines permission even when its name was once a reference.
        setup_fixture(root, literature_access="disabled", policy_name="authoring.md")
        handoff.prepare_comparison_task(root / "comparison-input", proposal_run=root / "proposal",
            revision="r0001", category_root=self.root / "category", numerical_run=root / "numerical")
        comparison = Worker(root / "comparison", "target-comparison", comparison_task=root / "comparison-input")
        comparison.dispatch("target-comparison.assess", comparison_args())
        comparison.checkpoint()
        handoff.prepare_feedback_task(root / "feedback-input", comparison_run=root / "comparison")
        author = Worker(root / "feedback", "lattice-proposal", lattice_task=root / "feedback-input")
        self.assertEqual(author.dispatch("lattice-proposal.describe", {})["research_policy"], {"literature_access": "disabled"})
        for path in (root / "numerical/numerical/inputs").iterdir():
            self.assertNotIn(b'literature_access', path.read_bytes())
        self.assertEqual((root / "numerical/numerical/inputs/model.json").read_bytes(),
                         (self.root / "numerical/numerical/inputs/model.json").read_bytes())

    def test_policy_collision_is_refused_before_comparison_inputs_are_written(self):
        root = self.root / "collision"
        setup_fixture(root, literature_access="disabled", policy_name="handoff.json")
        with self.assertRaisesRegex(ValueError, "overwrite the research policy"):
            handoff.prepare_comparison_task(root / "comparison-input", proposal_run=root / "proposal",
                revision="r0001", category_root=self.root / "category", numerical_run=root / "numerical")
        self.assertFalse((root / "comparison-input").exists())

    def test_complete_join_comparison_and_old_candidate_response_preserve_upstream(self):
        before = self.snapshot()
        self.prepare()
        self.assertEqual((self.root / "comparison-input/blind-inputs-model.md").read_bytes(),
                         (self.root / "numerical/numerical/inputs/model.md").read_bytes())
        comparison = Worker(self.root / "comparison", "target-comparison", comparison_task=self.root / "comparison-input")
        result = comparison.dispatch("target-comparison.assess", comparison_args())
        self.assertEqual(result["status"], "frozen")
        comparison.checkpoint()
        record = json.loads((self.root / "comparison/comparison/assessment.json").read_text())
        self.assertEqual(len(record["all_numerical_runs"]), 2)
        handoff.prepare_feedback_task(self.root / "feedback-input", comparison_run=self.root / "comparison")
        author = Worker(self.root / "feedback", "lattice-proposal", lattice_task=self.root / "feedback-input")
        description = author.dispatch("lattice-proposal.describe", {})
        self.assertEqual(description["predecessor"]["revision"], "previous")
        guidance = description["response_guidance"]
        self.assertEqual(set(guidance["previous"]["feedback_resources"]),
                         {"inputs/blind-analysis.json", "inputs/comparison.json"})
        self.assertTrue(set(guidance["previous"]["feedback_resources"]) <= set(guidance["available_feedback_resources"]))
        response = author.dispatch("lattice-proposal.respond", {**guidance["previous"], "decision": "continue",
                    "reason": "Retain both the numerical nonresult and the distinct comparison.",
                    })
        self.assertEqual(response["subject"]["model_binding"], description["predecessor"]["model_binding"])
        self.assertEqual(author.ledger["lattice_proposal"]["revisions"], [])
        self.assertEqual(self.snapshot(), before)
        with self.assertRaisesRegex(WorkerRefused, "both"):
            author.dispatch("lattice-proposal.respond", {"revision": "previous", "decision": "stop", "reason": "Incomplete citation control.",
                            "feedback_resources": ["inputs/comparison.json"]})

    def test_comparison_cannot_execute_or_edit_and_only_freezes_once(self):
        self.prepare()
        worker = Worker(self.root / "comparison", "target-comparison", comparison_task=self.root / "comparison-input")
        for method in ("numerical-study.plan", "numerical-study.run", "lattice-proposal.write", "finite-symmetry.propose"):
            with self.assertRaises(WorkerRefused): worker.dispatch(method, {})
        for name in ("../worker/ledger.json", "inputs/blind-analysis.json#/observations", "file:///unregistered"):
            with self.assertRaises(WorkerRefused): worker.dispatch("target-comparison.read", {"resource": name})
        bad = comparison_args(); bad["comparisons"][0]["evidence_resources"] = ["inputs/interpretation.json"]
        with self.assertRaises(WorkerRefused): worker.dispatch("target-comparison.assess", bad)
        bad = comparison_args(); bad["comparisons"][0]["relation"] = "phase_verified"
        with self.assertRaises(WorkerRefused): worker.dispatch("target-comparison.assess", bad)
        worker.dispatch("target-comparison.assess", comparison_args())
        with self.assertRaisesRegex(WorkerRefused, "frozen"):
            worker.dispatch("target-comparison.assess", comparison_args())

    def test_changed_numeric_model_cannot_be_joined_to_the_original_proposal(self):
        physical = handoff.reopen_proposal(self.root / "proposal", "r0001", self.root / "category")["physical"]
        physical["instance"]["shape"] = [1, 1]
        with self.assertRaisesRegex(ValueError, "different physical"):
            handoff.reopen_numerical(self.root / "numerical", physical)

    def test_missing_failed_attempt_is_not_a_complete_frozen_analysis(self):
        worker = self.numerical
        worker.ledger["numerical_study"]["runs"].pop()
        worker.checkpoint()
        with self.assertRaisesRegex(ValueError, "every attempted"):
            self.prepare()

    def test_rebinding_cannot_hide_a_failed_attempt_directory(self):
        worker = self.numerical
        worker.ledger["numerical_study"]["runs"].pop()
        p = self.root / "numerical/numerical/analysis.json"
        analysis = json.loads(p.read_text()); analysis["runs"].pop()
        p.write_text(json_text(analysis))
        worker.ledger["numerical_study"]["analysis"].update(binding(p.read_bytes()))
        worker.checkpoint()
        with self.assertRaisesRegex(ValueError, "attempt directory"):
            self.prepare()

    def test_rebound_plan_cannot_change_microscopic_terms(self):
        directory = self.root / "numerical/numerical/plans/p0001"
        p = directory / "model.json"
        model = json.loads(p.read_text()); model["terms"][0]["coefficient"] = 2
        p.write_text(json_text(model))
        request = json.loads((directory / "request.json").read_text())
        request["model"].update(binding(p.read_bytes()))
        (directory / "request.json").write_text(json_text(request))
        self.numerical.ledger["numerical_study"]["plans"][0].update(binding((directory / "request.json").read_bytes()))
        self.numerical.checkpoint()
        with self.assertRaisesRegex(ValueError, "microscopic"):
            self.prepare()

    def test_changed_output_and_unfrozen_analysis_are_refused(self):
        p = self.root / "numerical/numerical/runs/p0001/spectrum.json"
        p.write_bytes(p.read_bytes() + b" ")
        with self.assertRaisesRegex(ValueError, "Changed research"):
            self.prepare()
        self.numerical.ledger["numerical_study"]["analysis"] = None
        self.numerical.checkpoint()
        with self.assertRaisesRegex(ValueError, "freeze"):
            self.prepare()

    def test_changed_target_and_reference_escape_are_refused(self):
        with patch.object(handoff, "export_category_input", return_value={"another": "category"}):
            with self.assertRaisesRegex(ValueError, "target"):
                self.prepare()
        for path in ("../proposal-input/category.json", "/private", "inputs/../analysis.json"):
            with self.assertRaises(ValueError): handoff.read_file(self.root, path)

    def test_new_revision_retains_cross_session_predecessor(self):
        self.prepare()
        comparison = Worker(self.root / "comparison", "target-comparison", comparison_task=self.root / "comparison-input")
        comparison.dispatch("target-comparison.assess", comparison_args()); comparison.checkpoint()
        handoff.prepare_feedback_task(self.root / "feedback-input", comparison_run=self.root / "comparison")
        author = Worker(self.root / "feedback", "lattice-proposal", lattice_task=self.root / "feedback-input")
        for name, resource in (("model.json", "proposal-model.json"), ("source.md", "proposal-source.md")):
            author.dispatch("lattice-proposal.write", {"name": name, "text": (self.root / "feedback-input" / resource).read_text()})
        revision = author.dispatch("lattice-proposal.propose", {"model": "model.json", "source": "source.md",
                    "assembly_notes": ["Mechanism-note refinement control; Hamiltonian unchanged."], "predecessor": "previous",
                    "change_reason": "Record the refined scope separately without replacing the prior proposal."})
        self.assertEqual(revision["predecessor"], "previous")
        self.assertEqual(revision["predecessor_origin"], author.lattice_session.predecessor["origin"])


class EpisodeHandoffTest(unittest.TestCase):
    """Routing controls use a mocked category join and real tiny numerical output."""

    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.numerical = setup_fixture(self.root)
        for target, value in (("autotqft.realization.study_handoff.export_category_input", CATEGORY),
                              ("autotqft.realization.category_handoff.inspect_category_run", {
                                  "validations": [{"outcome": "verifier_positive_identity_terminal",
                                                   "retained_root": "validations/0001"}],
                                  "fixture": "Transport-only category join, not fabricated category evidence."})):
            mocked = patch(target, return_value=deepcopy(value))
            mocked.start(); self.addCleanup(mocked.stop)
        self.check = self.check_report(self.root / "proposal", "r0001", "check.json")
        self.sources = {"category_run": self.root / "category-run", "validation": 1,
                        "proposal_run": self.root / "proposal", "revision": "r0001",
                        "numerical_run": self.root / "numerical", "checks": [self.check]}
        self.author = self.compare_and_respond("first", "continue")

    def check_report(self, run, revision, name, status="unsupported"):
        root = Path(run) / "lattice/revisions" / revision
        record = json.loads((root / "record.json").read_bytes())
        report = {"subject": {k: record[k] for k in ("model_binding", "source_binding")},
                  "checker": {"name": "explicit nonresult routing control",
                              "source_binding": binding(Path(__file__).read_bytes())},
                  "checks": [{"id": "source", "area": "source_fidelity", "status": status,
                              "claim": "No scientific source-conformance proof in this transport control.",
                              "scope": "Synthetic checker outcome only.", "findings": {}},
                             {"id": "mechanism", "area": "mechanism", "status": "failed",
                              "claim": "An optional mechanism may fail without excluding numerical study.",
                              "scope": "Injected routing counterexample, not a physical theorem.", "findings": {}}],
                  "phase_assessment": "not_assessed"}
        path = self.root / name
        path.write_text(json_text(report))
        return path

    def compare_and_respond(self, stem, decision):
        comparison_input = self.root / (stem + "-comparison-input")
        comparison_run = self.root / (stem + "-comparison")
        feedback_input = self.root / (stem + "-feedback-input")
        feedback_run = self.root / (stem + "-feedback")
        handoff.prepare_comparison_task(comparison_input, proposal_run=self.sources["proposal_run"],
            revision=self.sources["revision"], category_root=self.root / "category-run/validations/0001",
            numerical_run=self.sources["numerical_run"], reviews=self.sources["checks"])
        comparison = Worker(comparison_run, "target-comparison", comparison_task=comparison_input)
        args = comparison_args()
        args["feedback"] = "TARGET_AWARE_COMPARISON_CANARY: retain uncertainty."
        comparison.dispatch("target-comparison.assess", args); comparison.checkpoint()
        handoff.prepare_feedback_task(feedback_input, comparison_run=comparison_run)
        author = Worker(feedback_run, "lattice-proposal", lattice_task=feedback_input)
        self.respond(author, decision)
        self.sources.update(comparison_run=comparison_run, feedback_run=feedback_run)
        return author

    def respond(self, author, decision):
        author.dispatch("lattice-proposal.respond", {
            "revision": "previous", "decision": decision,
            "reason": "TARGET_AWARE_PROPOSER_CANARY: scoped research decision, not a numerical instruction.",
            "feedback_resources": ["inputs/blind-analysis.json", "inputs/comparison.json"]})
        author.checkpoint()

    def prepare(self, name="next-input", **kwargs):
        return handoff.prepare_followup_task(self.root / name,
            policy={"max_dimension": 256, "max_cells": 8, "max_runs": 2, "quality_tolerance": 1e-9},
            **self.sources, **kwargs)

    def execute(self, task="next-input", run="next", unavailable=False, derived=False):
        worker = Worker(self.root / run, "numerical-study", numerical_task=self.root / task)
        worker.dispatch("numerical-study.plan", {"shape": [2, 1], "reason": "A distinct tiny physical instance."})
        if unavailable:
            with patch.object(numerical_program.dense_reference, "solve", side_effect=ReferenceUnavailable("Injected nonresult.")):
                worker.dispatch("numerical-study.run", {"plan": "p0001"})
        else:
            worker.dispatch("numerical-study.run", {"plan": "p0001"})
        if derived:
            worker.dispatch("numerical-study.measure", {"plan": "p0001", "kind": "local", "qs": [1, 2],
                "factor_indices": [0], "pairs": [], "memory_bytes": 256*1024**2, "reason": "Selected retained-state control."})
            worker.dispatch("numerical-study.plan", {"shape": [1, 1], "reason": "A separate small comparison size."})
            worker.dispatch("numerical-study.run", {"plan": "p0002"})
            worker.dispatch("numerical-study.compare_sizes", {"plans": ["p0001", "p0002"], "qs": [1, 2],
                "reason": "Preserve two finite-size observations, without a scaling claim."})
        worker.dispatch("numerical-study.analyze", {"observations": "The current attempt is retained with its actual status.",
                        "limitations": "No phase or size-scaling claim.", "next_questions": "Further independent diagnostics."})
        worker.checkpoint()
        return worker

    def test_independent_observations_survive_comparison_feedback_and_continuation(self):
        self.prepare()
        worker = self.execute(derived=True)
        original = {p: raw for p, raw in worker.numerical_session.resources.items()
                    if p.startswith(("measurements/", "size-analyses/"))}
        self.assertEqual(len(original), 2)
        self.sources["numerical_run"] = worker.run_root
        self.compare_and_respond("derived", "continue")
        handoff.inspect_episode(**self.sources)
        self.prepare("derived-next-input")
        later = Worker(self.root / "derived-next", "numerical-study", numerical_task=self.root / "derived-next-input")
        for path, raw in original.items():
            self.assertEqual(later.numerical_session.resources["history/s0002/" + path], raw)
        self.assertNotIn(b"TARGET_AWARE_COMPARISON_CANARY", b"\n".join(later.numerical_session.resources.values()))

    def test_actual_followup_uses_complete_blind_history_without_target_feedback(self):
        episode = handoff.inspect_episode(**self.sources)
        self.assertEqual(episode["decision"], "continue")
        route = self.prepare()
        self.assertTrue(route["task_created"])
        self.assertEqual(route["blind_history_studies"], 1)
        worker = self.execute()
        history = worker.dispatch("numerical-study.describe", {})["history"]
        self.assertEqual(history[0]["attempts"], [{"plan": "p0001", "status": "computed"},
                                                 {"plan": "p0002", "status": "unavailable"}])
        self.assertEqual(worker.numerical_session.resources[history[0]["analysis_resource"]],
                         self.numerical.numerical_session.resources["analysis.json"])
        exposed = b"\n".join(worker.numerical_session.resources.values())
        self.assertNotIn(b"TARGET_AWARE_", exposed)
        self.assertNotIn(b"Fixture density Hamiltonian", exposed)
        for name in ("inputs/comparison.json", "inputs/category.json", "inputs/predecessor.json"):
            with self.assertRaises(WorkerRefused):
                worker.dispatch("numerical-study.read", {"resource": name})
        done = handoff.reopen_followup(route, self.root / "next")
        self.assertEqual(done["status"], "followup_study_frozen")
        self.assertEqual(done["attempts"], [{"plan": "p0001", "status": "computed"}])
        self.assertEqual(self.author.ledger["lattice_proposal"]["revisions"], [])

    def test_second_continuation_preserves_both_studies_without_nested_history(self):
        self.prepare(); self.execute()
        self.sources["numerical_run"] = self.root / "next"
        self.author = self.compare_and_respond("second", "continue")
        route = self.prepare("second-next-input")
        self.assertEqual(route["blind_history_studies"], 2)
        history = json.loads((self.root / "second-next-input/history.json").read_bytes())
        self.assertEqual([len(s["attempts"]) for s in history["studies"]], [2, 1])
        self.assertTrue(all("inputs/history.json" not in s["files"] for s in history["studies"]))
        worker = Worker(self.root / "second-next", "numerical-study", numerical_task=self.root / "second-next-input")
        self.assertEqual(len(worker.dispatch("numerical-study.describe", {})["history"]), 2)
        history["studies"].pop(0)
        with self.assertRaisesRegex(ValueError, "earlier studies"):
            numerical_program.validate_history(history, worker.numerical_session.document)

    def test_stop_and_unsubmitted_revision_do_not_create_numerical_tasks(self):
        for decision, status in (("stop", "stopped_by_proposer"), ("revise", "revision_required")):
            self.respond(self.author, decision)
            result = self.prepare(decision)
            self.assertEqual(result["status"], status)
            self.assertFalse(result["task_created"])
            self.assertFalse((self.root / decision).exists())
        self.assertEqual(len(result["episode"]["feedback"]["responses"]), 3)

    def test_revised_model_needs_its_own_checks_and_starts_fresh_blind_history(self):
        self.respond(self.author, "revise")
        original = self.root / "proposal/lattice/revisions/r0001"
        model = json.loads((original / "model.json").read_bytes())
        model["terms"][-1]["coefficient"] = 4
        self.author.dispatch("lattice-proposal.write", {"name": "model.json", "text": json_text(model)})
        self.author.dispatch("lattice-proposal.write", {"name": "source.md", "text": "Revised density formula, separately checked scope required."})
        self.author.dispatch("lattice-proposal.propose", {"model": "model.json", "source": "source.md",
            "assembly_notes": ["A changed-operator routing control."], "predecessor": "previous",
            "change_reason": "Change the density coefficient; prior numerical evidence belongs to the original H."})
        self.author.checkpoint()
        with self.assertRaisesRegex(ValueError, "model/source"):
            self.prepare(successor_revision="r0001", successor_checks=[self.check])
        revised_check = self.check_report(self.sources["feedback_run"], "r0001", "revised-check.json")
        result = self.prepare(successor_revision="r0001", successor_checks=[revised_check])
        self.assertEqual(result["blind_history_studies"], 0)
        self.assertFalse((self.root / "next-input/history.json").exists())
        worker = self.execute()
        self.assertEqual(worker.numerical_session.document["terms"][-1]["coefficient"], 4)
        self.assertEqual(handoff.reopen_followup(result, self.root / "next")["attempts"][0]["status"], "computed")

    def test_source_counterexample_blocks_continuation_but_mechanism_failure_does_not(self):
        self.assertTrue(self.prepare("mechanism-failure-input")["task_created"])
        self.check_report(self.root / "proposal", "r0001", "source-failed.json", status="failed")
        self.sources["checks"] = [self.root / "source-failed.json"]
        self.compare_and_respond("source-failed", "continue")
        result = self.prepare()
        self.assertEqual(result["status"], "definition_or_source_repair_required")
        self.assertFalse((self.root / "next-input").exists())

    def test_old_run_and_unprepared_inputs_are_not_an_executed_followup(self):
        result = self.prepare()
        with self.assertRaisesRegex(ValueError, "prepared numerical input"):
            handoff.reopen_followup(result, self.root / "numerical")
        worker = self.execute(unavailable=True)
        done = handoff.reopen_followup(result, self.root / "next")
        self.assertEqual(done["attempts"], [{"plan": "p0001", "status": "unavailable"}])
        worker.ledger["numerical_study"]["analysis"] = None; worker.checkpoint()
        with self.assertRaisesRegex(ValueError, "freeze"):
            handoff.reopen_followup(result, self.root / "next")

    def test_target_payload_missing_failure_and_changed_history_are_refused(self):
        self.prepare()
        raw = (self.root / "next-input/history.json").read_bytes()
        physical = json.loads((self.root / "next-input/model.json").read_bytes())
        cases = []
        item = json.loads(raw); item["studies"][0]["files"]["comparison.json"] = "TARGET_AWARE_CANARY"; cases.append(item)
        item = json.loads(raw); item["studies"][0]["runs"].pop(); cases.append(item)
        item = json.loads(raw); item["studies"][0]["files"]["analysis.json"] += " "; cases.append(item)
        item = json.loads(raw); item["studies"].append(deepcopy(item["studies"][0])); cases.append(item)
        for item in cases:
            with self.subTest(case=len(json_text(item))):
                with self.assertRaises(ValueError): numerical_program.validate_history(item, physical)

    def test_episode_rejects_omitted_checks_altered_response_and_wrong_category(self):
        self.sources["checks"] = []
        with self.assertRaisesRegex(ValueError, "scoped checks"):
            handoff.inspect_episode(**self.sources)
        self.sources["checks"] = [self.check]
        self.sources["validation"] = 2
        with self.assertRaisesRegex(ValueError, "validation"):
            handoff.inspect_episode(**self.sources)
        self.sources["validation"] = 1
        response = self.sources["feedback_run"] / "lattice/responses/0001.json"
        row = json.loads(response.read_bytes()); row["decision"] = "stop"
        response.write_text(json_text(row))
        with self.assertRaisesRegex(ValueError, "differs from its ledger"):
            handoff.inspect_episode(**self.sources)

    def test_feedback_research_payloads_are_reopened_and_stay_target_aware(self):
        self.author.dispatch("lattice-proposal.write", {
            "name": "rationale.md", "text": "TARGET_AWARE_RESEARCH_NOTE: supporting argument, not evidence.",
            "freeze": True})
        self.author.checkpoint()
        episode = handoff.inspect_episode(**self.sources)
        self.assertEqual(len(episode["feedback"]["research"]), 1)
        self.assertEqual(episode["feedback"]["request_errors"], [])
        self.prepare()
        for path in (self.root / "next-input").iterdir():
            self.assertNotIn(b"TARGET_AWARE_RESEARCH_NOTE", path.read_bytes())
        note = self.sources["feedback_run"] / "lattice/research/0001/rationale.md"
        note.write_text("Changed argument after feedback.")
        with self.assertRaisesRegex(ValueError, "Changed research artifact"):
            handoff.inspect_episode(**self.sources)
        note.unlink()
        with self.assertRaisesRegex(ValueError, "Missing research artifact"):
            self.prepare("missing-note-input")


if __name__ == "__main__":
    unittest.main()
