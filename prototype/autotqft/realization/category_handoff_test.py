"""Real category-program to lattice-input controls, with explicit fault injection."""

import contextlib
import io
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from autotqft.completion import ConstructionUnsupported
from autotqft.dshworker import Worker, WorkerRefused
from autotqft.evidence import finite_symmetry
from autotqft.realization import category_handoff, category_input, lattice_task, tqft_interpretation, research_loop


class LedgerShapeTest(unittest.TestCase):
    def test_optional_dsh_accounting_preserves_its_actual_record_key_and_denials(self):
        fixture = (Path(__file__).resolve().parents[3] / "integrations/dsh/contracts/examples/"
                   "v4_s1_fake_provider.autotqft-dsh-run.json")
        manifest = json.loads(fixture.read_text())
        # The historical scripted accounting fixture uses an older program label.
        manifest["body"]["program"]["name"] = "finite-symmetry"
        denial = dict(manifest["body"]["validation_requests"][0], policy_decision="deny",
                      outcome="budget_exhausted", verification_proved=False)
        manifest["body"]["validation_requests"] = [denial]
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            worker = Worker(root, "finite-symmetry")
            worker.checkpoint()
            path = root / "autotqft-dsh-run.json"
            path.write_text(json.dumps(manifest))
            inspected = category_handoff.inspect_category_run(root)
            self.assertEqual(inspected["positive_validation_ordinals"], [])
            accounting = inspected["run_accounting"]
            self.assertEqual(accounting["run_record_id"], manifest["run_record_id"])
            self.assertEqual(accounting["policy_denials"], [denial])
            self.assertEqual(accounting["source_binding"], lattice_task.binding(path.read_bytes()))
            manifest["body"]["program"]["name"] = "rings"
            path.write_text(json.dumps(manifest))
            with self.assertRaisesRegex(ValueError, "accounting"):
                category_handoff.inspect_category_run(root)

    def test_malformed_ledger_fields_are_input_errors(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "worker").mkdir()
            for ledger in (
                {"program": [], "candidates": [], "validations": [], "errors": []},
                {"program": "finite-symmetry", "candidates": [], "errors": [],
                 "validations": [{"ordinal": 1, "outcome": {}}]},
            ):
                with self.subTest(ledger=ledger):
                    (root / "worker/ledger.json").write_text(json.dumps(ledger))
                    with self.assertRaises(ValueError):
                        category_handoff.inspect_category_run(root)


class CategoryHandoffTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temporary = tempfile.TemporaryDirectory(prefix="autotqft-category-handoff-")
        cls.addClassCleanup(cls.temporary.cleanup)
        cls.root = Path(cls.temporary.name)
        cls.category_run = cls.root / "category-run"
        cls.brief = cls.root / "brief.md"
        cls.brief.write_text("Research a microscopic realization of the supplied interpreted target.\n")
        cls.worker = Worker(cls.category_run, "finite-symmetry")
        cls.proposed = cls.worker.dispatch("finite-symmetry.propose", {
            "slots": 5, "matrix_codes": ["invalid", "0010", "0100", "1011", "1101"]})
        cls.results = []
        for row in cls.proposed["candidates"][1:3]:
            cls.results.append(cls.worker.dispatch("finite-symmetry.validate", {
                "candidate_record_id": row["candidate_record_id"]}))
        # No synthetic positive evidence: only nonresult paths are injected.
        for row, failure in zip(cls.proposed["candidates"][3:], (
                MemoryError("injected resource stop"),
                ConstructionUnsupported("outside the covered construction domain"))):
            with patch.object(finite_symmetry, "_resolve", side_effect=failure):
                cls.results.append(cls.worker.dispatch("finite-symmetry.validate", {
                    "candidate_record_id": row["candidate_record_id"]}))
        cls.worker.checkpoint()
        cls.source_bytes = {p.relative_to(cls.category_run): p.read_bytes() for p in cls.category_run.rglob("*") if p.is_file()}

    def output(self, name):
        return self.root / (self._testMethodName + "-" + name)

    def test_feedback_reaches_the_proposer_before_session_end(self):
        self.assertEqual(self.proposed["candidates"][0]["outcome"], "malformed_or_off_stratum")
        first, duplicate, resource, unsupported = self.results
        self.assertEqual(first["outcome"], category_handoff.POSITIVE)
        self.assertEqual(first["identity_comparison"]["status"], "first_observed")
        self.assertEqual(duplicate["identity_comparison"]["status"], "duplicate")
        self.assertEqual(duplicate["identity_comparison"]["prior_validation_ordinals"], [1])
        self.assertFalse(duplicate["identity_comparison"]["novelty_assessed"])
        self.assertEqual(resource["outcome"], "unresolved")
        self.assertEqual(unsupported["outcome"], "unsupported")
        self.assertEqual(resource["stage_reached"], "completion")
        self.assertEqual(unsupported["stage_reached"], "completion")
        self.assertEqual(resource["identity_comparison"]["status"], "not_computed")

    def test_matrix_witness_reaches_both_research_entries_without_rejecting_category(self):
        archive = self.category_run/'validations/0001'
        category = category_input.export_category_input(archive)
        witness = {'complete_presentation_reference': category['construction_context']['subject'],
                   'gram': {}, 'twists': {}}
        raw = json.dumps(witness).encode()
        supplied = self.output('witness.json'); supplied.write_bytes(raw)
        # This actual scalar parent is outside the matrix profile. Its complete
        # data and optional nonprediction must still reach a real lattice Worker.
        def launch(program, task, run):
            self.assertEqual(program, 'lattice-proposal')
            worker = Worker(run, program, lattice_task=task)
            try:
                resources = worker.lattice_session.resources
                self.assertEqual(json.loads(resources['inputs/interpretation.json'])['status'], 'unsupported')
                self.assertEqual(resources['inputs/interpretation-witness.json'], raw)
                self.assertEqual(json.loads(resources['inputs/category.json']), category)
                worker.checkpoint()
            finally:
                worker.close()
            return 0
        for ordinal, sources in enumerate(({'category_root': archive},
                {'category_run': self.category_run, 'validation': 1})):
            with self.subTest(sources=tuple(sources)), patch.object(tqft_interpretation,
                    'interpret_category_input', wraps=tqft_interpretation.interpret_category_input) as produce:
                result = research_loop.run_loop(self.output('matrix-loop-'+str(ordinal)), sources=sources,
                    initial=True, max_rounds=0, max_check_rounds=1, policy={}, launch=launch,
                    proposal_brief='Explore this complete parent; absent physical structure is not rejection.',
                    interpretation_profile=tqft_interpretation.MATRIX_PROFILE,
                    interpretation_witness=supplied, interpretation_seconds=6)
                self.assertEqual(result['status'], 'candidate_not_submitted', result)
                produce.assert_called_once()
                self.assertEqual(produce.call_args.kwargs['witness'], witness)
                self.assertEqual(produce.call_args.kwargs['seconds'], 6)
        for command in ('task', 'category'):
            output = self.output('matrix-cli-'+command)
            arguments = ['--brief', str(self.brief), '--output', str(output),
                '--interpretation-witness', str(supplied), '--interpretation-seconds', '6', '--allow-uninterpreted']
            with contextlib.redirect_stdout(io.StringIO()):
                if command == 'task':
                    result = lattice_task.main(['--category-root', str(archive),
                        '--interpretation-profile', tqft_interpretation.MATRIX_PROFILE, *arguments])
                else:
                    result = category_handoff.main(['prepare', str(self.category_run), '--validation', '1',
                        '--profile', tqft_interpretation.MATRIX_PROFILE, *arguments])
            self.assertEqual(result, 0)
            self.assertEqual((output/'interpretation-witness.json').read_bytes(), raw)

    def test_actual_program_output_becomes_a_complete_readable_lattice_task(self):
        output = self.output("task")
        with patch.object(subprocess, "Popen", side_effect=AssertionError("handoff starts no backend")):
            summary = category_handoff.prepare_category_run_task(
                output, run_root=self.category_run, validation=1, brief=self.brief)
        self.assertEqual(summary["status"], "proposal_input_ready")
        manifest, files, _ = lattice_task.read_task(output)
        self.assertEqual({e["kind"] for e in manifest["files"]},
                         {"category", "brief", "reference", "physical_interpretation"})
        category = json.loads(files["category.json"])
        target = json.loads(files["interpretation.json"])
        self.assertEqual(target["retained_result_reference"], category["retained_result_reference"])
        self.assertEqual(category["source_candidate"]["candidate_record_id"], self.results[0]["candidate_record_id"])
        self.assertEqual(category["source_parameter"]["body"]["matrix_code"], "0010")
        self.assertEqual(set(category["complete_presentation"]) & {"N", "F", "R"}, {"N", "F", "R"})
        self.assertEqual(target["status"], "interpreted")
        feedback = json.loads(files["category-feedback.json"])
        self.assertEqual(len(feedback["proposals"]), 5)
        self.assertEqual(len(feedback["validations"]), 4)
        self.assertEqual(feedback["positive_validation_ordinals"], [1, 2])
        lattice = Worker(self.output("lattice-run"), "lattice-proposal", output)
        reply = lattice.dispatch("lattice-proposal.read", {"resource": "inputs/interpretation.json"})
        self.assertIn("bosonic_unitary_modular", reply["text"])
        with self.assertRaises(WorkerRefused):
            lattice.dispatch("finite-symmetry.validate", {"candidate_record_id": self.results[0]["candidate_record_id"]})
        self.assertEqual({p.relative_to(self.category_run): p.read_bytes() for p in self.category_run.rglob("*") if p.is_file()},
                         self.source_bytes)

    def test_real_category_target_reference_and_operator_thread_remain_joined(self):
        from autotqft.realization import operator_program, study_handoff
        from autotqft.realization.lattice_task import json_text, binding
        root = self.category_run/'validations/0001'
        task = self.output('reference-task')
        lattice_task.prepare_lattice_task(task, category_root=root, brief=self.brief)
        worker = Worker(self.output('reference-run'), 'lattice-proposal', task)
        repo = Path(__file__).resolve().parents[3]
        model = (repo/'harness/contracts/examples/lattice-v2/binary-cell.json').read_text()
        worker.dispatch('lattice-proposal.write', {'name': 'model.json', 'text': model})
        worker.dispatch('lattice-proposal.write', {'name': 'source.md',
            'text': 'Density-model transport control, not a realization claim.'})
        worker.dispatch('lattice-proposal.propose', {'model': 'model.json', 'source': 'source.md',
            'assembly_notes': ['Check category and model transport, not the phase.']})
        worker.checkpoint()
        (worker.run_root/'launch.json').write_text(json_text({'program': 'lattice-proposal', 'mode': 'run'}))
        with patch.object(subprocess, 'Popen', side_effect=AssertionError('Receiving starts no backend')):
            reopened = study_handoff.reopen_proposal(worker.run_root, 'r0001', root)
            rows = {str(Path(row['path']).resolve()): row
                    for row in operator_program.scan([root.parent, self.root])}
        expected = binding(reopened['inputs']['category.json'])['sha256']
        for path in (root, task, worker.run_root):
            self.assertEqual(rows[str(path.resolve())]['thread'], expected)
        proposal = json.loads(reopened['files']['proposal.json'])
        self.assertEqual(proposal['category_resource']['sha256'], expected)
        self.assertNotIn('category_input', proposal)
        self.assertEqual({p.relative_to(self.category_run): p.read_bytes()
                          for p in self.category_run.rglob('*') if p.is_file()}, self.source_bytes)

    def test_duplicate_is_still_a_usable_known_target(self):
        summary = category_handoff.prepare_category_run_task(
            self.output("duplicate"), run_root=self.category_run, validation=2, brief=self.brief)
        self.assertTrue(summary["task_created"])
        self.assertEqual(summary["category_feedback"]["validations"][1]["identity_comparison"]["status"], "duplicate")

    def test_retained_target_and_prepared_task_need_no_worker_or_inference(self):
        root = self.category_run / "validations/0001"
        task = self.output("supplied-task")
        lattice_task.prepare_lattice_task(task, category_root=root, brief=self.brief,
            interpretation_profile=tqft_interpretation.PROFILE,
            resources=[("retained-note.md", "reference", b"Explicit input resource; no new scientific claim.")])
        expected = lattice_task.read_task(task)
        launches = []

        def launch(program, prepared, run):
            launches.append(program)
            self.assertEqual(lattice_task.read_task(prepared), expected)
            Worker(run, program, lattice_task=prepared).checkpoint()
            return 0

        with patch.object(category_handoff, "inspect_category_run", side_effect=AssertionError("no worker required")), \
                patch.object(subprocess, "Popen", side_effect=AssertionError("retained reads launch no backend")):
            category, selected = category_handoff.select_category(category_root=root)
            self.assertEqual(selected, root.resolve())
            self.assertEqual(category["source_scope"], "explicit_retained_category")
            self.assertNotIn("validations", category)
            result = research_loop.run_loop(self.output("prepared-loop"), sources={"category_root": root},
                policy={}, max_rounds=0, max_check_rounds=1, initial=True, proposal_task=task, launch=launch)
        self.assertEqual(result["status"], "candidate_not_submitted", result)
        self.assertEqual(launches, ["lattice-proposal"])
        self.assertEqual(lattice_task.read_task(task), expected)

    def test_prepared_task_cannot_substitute_target_even_with_rebound_manifest(self):
        root = self.category_run / "validations/0001"
        task = self.output("supplied-task")
        lattice_task.prepare_lattice_task(task, category_root=root, brief=self.brief)
        manifest, inputs, _ = lattice_task.read_task(task)
        category = json.loads(inputs["category.json"])
        category["source_candidate"]["candidate_record_id"] = "substituted-candidate"
        inputs["category.json"] = lattice_task.json_text(category).encode()
        changed = self.output("changed")
        lattice_task.freeze_task(changed, role="lattice_proposer", files={
            e["name"]: (e["kind"], inputs[e["name"]]) for e in manifest["files"]})
        result = research_loop.run_loop(self.output("refused"), sources={"category_root": root},
            policy={}, max_rounds=0, max_check_rounds=1, initial=True, proposal_task=changed,
            launch=lambda *a: self.fail("A changed target reached a role launch."))
        self.assertEqual((result["status"], result["stage"], result["error_type"]),
                         ("stage_incomplete", "prepare_proposal", "ValueError"))

    def test_prepared_task_reaches_lattice_worker_when_optional_diagnostic_is_unavailable(self):
        root = self.category_run / "validations/0001"
        task = self.output("diagnostic-task")
        lattice_task.prepare_lattice_task(task, category_root=root, brief=self.brief,
            resources=[("category-reopen.json", "reference", b"Original research resource; preserve it.")])
        expected = lattice_task.read_task(task)
        output = self.output("diagnostic-loop")

        def launch(program, prepared, run):
            _, inputs, _ = lattice_task.read_task(prepared)
            self.assertTrue(all(inputs[name] == raw for name, raw in expected[1].items()))
            additions = set(inputs) - set(expected[1])
            self.assertEqual(len(additions), 1)
            name, = additions
            record = json.loads(inputs[name])
            self.assertEqual(record["source_task_binding"], lattice_task.binding(expected[2]))
            self.assertEqual(record["uncomputed_category_diagnostics"][0]["status"], "uncomputed")
            worker = Worker(run, program, lattice_task=prepared)
            self.assertEqual(json.loads(worker.dispatch("lattice-proposal.read", {
                "resource": "inputs/" + name})["text"]), record)
            worker.checkpoint()
            return 0

        with patch.object(category_input, "braiding_transparency",
                          side_effect=category_input.ExactProductRequiresNative("local arithmetic unavailable")), \
                patch.object(subprocess, "Popen", side_effect=AssertionError("native read")):
            result = research_loop.run_loop(output, sources={"category_root": root}, policy={},
                max_rounds=0, max_check_rounds=1, initial=True, proposal_task=task, launch=launch)
        self.assertEqual(result["status"], "candidate_not_submitted", result)
        self.assertEqual(lattice_task.read_task(task), expected)

    def test_category_source_selection_is_explicit_and_preserves_nonresults(self):
        root = self.category_run / "validations/0001"
        for sources in ({}, {"category_root": root, "validation": 1},
                        {"category_root": root, "category_run": self.category_run},
                        {"category_run": self.category_run}, {"category_run": self.category_run, "validation": True}):
            with self.subTest(sources=sources), self.assertRaises(ValueError):
                category_handoff.select_category(**sources)
        category, selected = category_handoff.select_category(category_run=self.category_run, validation=3)
        self.assertIsNone(selected)
        self.assertEqual(category["validations"][2]["outcome"], "unresolved")

    def test_automatic_generation_uses_the_original_public_task_preparer(self):
        calls = []
        brief = self.brief.read_text()

        def launch(program, task, run):
            calls.append(program)
            self.assertEqual(program, "lattice-proposal")
            _, files, _ = lattice_task.read_task(task)
            self.assertEqual(files["brief.md"], brief.encode())
            category = json.loads(files["category.json"])
            self.assertEqual(set(category["complete_presentation"]) & {"N", "F", "R"}, {"N", "F", "R"})
            worker = Worker(run, program, lattice_task=task)
            worker.dispatch("lattice-proposal.write", {"name": "research.md", "freeze": True,
                "text": "Explicit research-only routing control; no microscopic candidate is submitted."})
            worker.checkpoint()
            return 0

        output = self.output("automatic")
        with patch.object(subprocess, "Popen", side_effect=AssertionError("No category recomputation or numerical solve.")):
            result = research_loop.run_loop(output, sources={"category_run": self.category_run, "validation": 1},
                policy={}, initial=True, proposal_brief=brief, max_rounds=0, max_check_rounds=1, launch=launch)
        self.assertEqual(result["status"], "candidate_not_submitted", result)
        self.assertEqual(calls, ["lattice-proposal"])
        self.assertFalse(result["initial_study_completed"])
        self.assertIsNone(result["candidate_summary"])
        self.assertEqual((output / "proposal-brief.md").read_bytes(), self.brief.read_bytes())
        self.assertEqual({p.relative_to(self.category_run): p.read_bytes() for p in self.category_run.rglob("*") if p.is_file()},
                         self.source_bytes)

    def test_unresolved_and_unsupported_never_create_a_task(self):
        for ordinal, expected in ((3, "unresolved"), (4, "unsupported")):
            output = self.output(str(ordinal))
            result = category_handoff.prepare_category_run_task(output, run_root=self.category_run,
                                                               validation=ordinal, brief=self.brief)
            self.assertEqual(result["status"], "category_not_ready")
            self.assertEqual(result["category_feedback"]["validations"][ordinal - 1]["outcome"], expected)
            self.assertFalse(output.exists())

    def test_unavailable_interpretation_preserves_verified_category_status(self):
        output = self.output("unsupported-profile")
        result = category_handoff.prepare_category_run_task(
            output, run_root=self.category_run, validation=1, brief=self.brief, profile="unimplemented-profile")
        self.assertEqual(result["status"], "interpretation_unavailable")
        self.assertEqual(result["interpretation"]["status"], "unsupported")
        self.assertEqual(result["category_feedback"]["validations"][0]["outcome"], category_handoff.POSITIVE)
        self.assertFalse(output.exists())

    def test_source_substitution_and_changed_positive_evidence_are_rejected(self):
        for case in ("candidate", "result", "ordinal", "escape"):
            copied = self.output(case)
            shutil.copytree(self.category_run, copied)
            ledger_path = copied / "worker/ledger.json"
            ledger = json.loads(ledger_path.read_text())
            if case == "candidate":
                a, b = ledger["candidates"][1:3]
                (copied / a["artifact"]).write_bytes((copied / b["artifact"]).read_bytes())
            elif case == "result":
                p = copied / "validations/0001/RESULT.json"
                p.write_bytes(p.read_bytes() + b"\n")
            elif case == "ordinal":
                ledger["validations"][0]["ordinal"] = 2
                ledger_path.write_text(json.dumps(ledger))
            else:
                ledger["candidates"][1]["artifact"] = "../outside.json"
                ledger_path.write_text(json.dumps(ledger))
            with self.subTest(case=case), self.assertRaises(ValueError):
                category_handoff.inspect_category_run(copied)

    def test_symlinked_sources_and_output_under_the_run_are_rejected(self):
        copied = self.output("linked")
        shutil.copytree(self.category_run, copied)
        p = copied / "validations/0001"
        shutil.rmtree(p)
        p.symlink_to(self.category_run / "validations/0001", target_is_directory=True)
        with self.assertRaises(ValueError):
            category_handoff.inspect_category_run(copied)
        with self.assertRaises(ValueError):
            category_handoff.prepare_category_run_task(self.category_run / "new-task", run_root=self.category_run,
                                                       validation=1, brief=self.brief)

    def test_explicit_selection_and_interpretation_inputs_cannot_be_ambiguous(self):
        for ordinal in (True, 0, 99):
            with self.assertRaises(ValueError):
                category_handoff.prepare_category_run_task(self.output(str(ordinal)), run_root=self.category_run,
                                                           validation=ordinal, brief=self.brief)
        with self.assertRaises(ValueError):
            lattice_task.prepare_lattice_task(self.output("both"), category_root=self.category_run / "validations/0001",
                                              brief=self.brief, interpretation=self.brief,
                                              interpretation_profile=tqft_interpretation.PROFILE)

    def test_cli_keeps_nonresults_machine_readable(self):
        stream = io.StringIO()
        with contextlib.redirect_stdout(stream):
            status = category_handoff.main(["prepare", str(self.category_run), "--validation", "3",
                                             "--brief", str(self.brief), "--output", str(self.output("cli"))])
        self.assertEqual(status, 3)
        self.assertEqual(json.loads(stream.getvalue())["status"], "category_not_ready")


if __name__ == "__main__":
    unittest.main()
