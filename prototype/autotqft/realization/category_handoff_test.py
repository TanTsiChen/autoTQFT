"""Real category-program to lattice-input controls, with explicit fault injection."""

from autotqft.realization import legacy_study_test_support

import contextlib
import io
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from autotqft.lattice.materials_test import fixture_tree, fixture_file
from autotqft.completion import ConstructionUnsupported
from autotqft.dshworker import Worker, WorkerRefused
from autotqft.evidence import construction, exact_json
from autotqft.verification import tqft as TQFT
from autotqft.search import execution
from autotqft.realization import category_handoff, category_input, lattice_task, tqft_interpretation, research_loop
from autotqft.evidence import category as CATEGORY_PROOF


class LedgerShapeTest(unittest.TestCase):
    def test_optional_dsh_accounting_preserves_its_actual_record_key_and_denials(self):
        fixture = (Path(__file__).resolve().parents[3] / "integrations/dsh/contracts/examples/"
                   "v4_s1_fake_provider.autotqft-dsh-run.json")
        manifest = json.loads(fixture_file(fixture).read_text())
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
            fixture_file(path).write_text(json.dumps(manifest))
            inspected = category_handoff.inspect_category_run(root)
            self.assertEqual(inspected["positive_validation_ordinals"], [])
            accounting = inspected["run_accounting"]
            self.assertEqual(accounting["run_record_id"], manifest["run_record_id"])
            self.assertEqual(accounting["policy_denials"], [denial])
            self.assertEqual(accounting["source_binding"], lattice_task.binding(fixture_file(path).read_bytes()))
            manifest["body"]["program"]["name"] = "rings"
            fixture_file(path).write_text(json.dumps(manifest))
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
                    (fixture_file(root / "worker/ledger.json")).write_text(json.dumps(ledger))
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
        fixture_file(cls.brief).write_text("Research a microscopic realization of the supplied interpreted target.\n")
        cls.worker = Worker(cls.category_run, "finite-symmetry")
        cls.proposed = cls.worker.dispatch("finite-symmetry.propose", {
            "slots": 5, "matrix_codes": ["invalid", "0010", "0100", "1011", "1101"]})
        cls.results = []
        for row in cls.proposed["candidates"][1:3]:
            verified = cls.worker.dispatch("finite-symmetry.validate", {
                "candidate_record_id": row["candidate_record_id"]})
            cls.results.append(cls.worker.dispatch("finite-symmetry.identify", {
                "validation_ordinal": verified["validation_ordinal"]}))
        # No synthetic positive evidence: only nonresult paths are injected.
        for row, failure in zip(cls.proposed["candidates"][3:], (
                MemoryError("injected resource stop"),
                ConstructionUnsupported("outside the covered construction domain"))):
            with patch.object(execution, "resolve_parameter", side_effect=failure):
                cls.results.append(cls.worker.dispatch("finite-symmetry.validate", {
                    "candidate_record_id": row["candidate_record_id"]}))
        cls.worker.checkpoint()
        cls.source_bytes = {p.relative_to(cls.category_run): fixture_file(p).read_bytes() for p in fixture_tree(cls.category_run) }

    def output(self, name):
        return self.root / (self._testMethodName + "-" + name)

    def test_selected_occurrence_needs_no_other_result_or_live_host(self):
        producer = self.output('selected-producer')
        shutil.copytree(self.category_run, producer)
        shutil.rmtree(producer/'verification/0002')
        (fixture_file(producer/'autotqft-dsh-run.json')).write_text('{incomplete unrelated host accounting')
        ledger = json.loads((fixture_file(producer/'worker/ledger.json')).read_bytes())
        ledger['program'] = 'retired-research-program'
        (fixture_file(producer/'worker/ledger.json')).write_text(json.dumps(ledger))
        from autotqft.search import programs
        with patch.object(programs, 'registry', side_effect=AssertionError('No current host registration')):
            selected, proof = category_handoff.select_category(category_run=producer, validation=1)
            prepared = category_handoff.prepare_category_run_task(self.output('selected-task'),
                run_root=producer, validation=1, brief=self.brief)
        self.assertEqual(selected['validation']['ordinal'], 1)
        self.assertEqual(selected['validation']['identity_comparison']['status'], 'not_compared')
        self.assertEqual(proof, (producer/'verification/0001').resolve())
        self.assertTrue(prepared['task_created'])
        with self.assertRaises(ValueError):
            category_handoff.inspect_category_run(producer)
        (fixture_file(proof/'CATEGORY.json')).write_text('{}')
        with self.assertRaises(ValueError):
            category_handoff.select_category(category_run=producer, validation=1)

    def test_loop_releases_the_category_run_after_selection(self):
        producer = self.output('loop-producer')
        shutil.copytree(self.category_run, producer)
        def launch(program, task, run):
            self.assertEqual(program, 'lattice-proposal')
            shutil.rmtree(producer/'worker')
            worker = Worker(run, program, lattice_task=task)
            try:
                worker.dispatch('lattice-proposal.decide', {'action':'stop', 'stop_kind':'pause',
                    'reason':'The selected proof is usable independently; further research is not allocated.',
                    'sources':['inputs/category.json']})
                worker.checkpoint()
            finally:
                worker.close()
            return 0
        result = legacy_study_test_support.run_loop(self.output('loop'), sources={'category_run':producer,'validation':1},
            initial=True, proposal_brief=fixture_file(self.brief).read_text(), max_rounds=0, max_check_rounds=1,
            policy={}, launch=launch)
        self.assertEqual(result['status'], 'research_paused', result)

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
        archive = self.category_run/'verification/0001'
        category = category_input.export_category_input(archive)
        witness = {'complete_presentation_reference': category['construction_context']['subject'],
                   'gram': {}, 'twists': {}}
        raw = json.dumps(witness).encode()
        supplied = self.output('witness.json'); fixture_file(supplied).write_bytes(raw)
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
                result = legacy_study_test_support.run_loop(self.output('matrix-loop-'+str(ordinal)), sources=sources,
                    initial=True, max_rounds=0, max_check_rounds=1, policy={}, launch=launch,
                    proposal_brief='Explore this complete parent; absent physical structure is not rejection.',
                    interpretation_profile=TQFT.MATRIX_PROFILE,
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
                        '--interpretation-profile', TQFT.MATRIX_PROFILE, *arguments])
                else:
                    result = category_handoff.main(['prepare', str(self.category_run), '--validation', '1',
                        '--profile', TQFT.MATRIX_PROFILE, *arguments])
            self.assertEqual(result, 0)
            self.assertEqual((fixture_file(output/'interpretation-witness.json')).read_bytes(), raw)

    def test_actual_program_output_becomes_a_complete_readable_lattice_task(self):
        output = self.output("task")
        with patch.object(subprocess, "Popen", side_effect=AssertionError("handoff starts no backend")):
            summary = category_handoff.prepare_category_run_task(
                output, run_root=self.category_run, validation=1, brief=self.brief,
                profile=TQFT.PROFILE)
        self.assertEqual(summary["status"], "proposal_input_ready")
        manifest, files, _ = lattice_task.read_task(output)
        self.assertEqual({e["kind"] for e in manifest["files"]},
                         {"category", "brief", "reference", "topological_qualification"})
        category = json.loads(files["category.json"])
        target = json.loads(files["interpretation.json"])
        self.assertEqual(target["retained_result_reference"], category["retained_result_reference"])
        self.assertIsNone(category["source_candidate"])
        self.assertIsNone(category["source_parameter"])
        self.assertEqual(set(category["complete_presentation"]) & {"N", "F", "R"}, {"N", "F", "R"})
        self.assertEqual(target["status"], "interpreted")
        feedback = json.loads(files["category-feedback.json"])
        self.assertEqual(feedback["validation"]["candidate_record_id"], self.results[0]["candidate_record_id"])
        self.assertNotIn('proposals', feedback)
        self.assertNotIn('validations', feedback)
        self.assertEqual(feedback["validation"]["ordinal"], 1)
        self.assertEqual(feedback["source_scope"], "selected_category_validation")
        lattice = Worker(self.output("lattice-run"), "lattice-proposal", output)
        catalogue = lattice.dispatch("lattice-proposal.describe", {})
        self.assertIsNone(catalogue["supplied_target"])
        self.assertEqual(catalogue["tqft_predictions"]["inputs/interpretation.json"]["status"], "interpreted")
        reply = lattice.dispatch("lattice-proposal.read", {"resource": "inputs/interpretation.json"})
        self.assertIn("bosonic_unitary_modular", reply["text"])
        with self.assertRaises(WorkerRefused):
            lattice.dispatch("finite-symmetry.validate", {"candidate_record_id": self.results[0]["candidate_record_id"]})
        self.assertEqual({p.relative_to(self.category_run): fixture_file(p).read_bytes() for p in fixture_tree(self.category_run) },
                         self.source_bytes)

    def test_api_and_cli_omit_interpretation_unless_requested(self):
        for entry in ('api', 'cli'):
            output = self.output('uninterpreted-' + entry)
            with self.subTest(entry=entry), patch.object(tqft_interpretation,
                    'interpret_category_input', side_effect=AssertionError('No implicit mathematical scope')):
                if entry == 'api':
                    result = category_handoff.prepare_category_run_task(
                        output, run_root=self.category_run, validation=1, brief=self.brief)
                    self.assertTrue(result['task_created'])
                else:
                    with contextlib.redirect_stdout(io.StringIO()):
                        self.assertEqual(category_handoff.main(['prepare', str(self.category_run),
                            '--validation', '1', '--brief', str(self.brief), '--output', str(output)]), 0)
                manifest, files, _ = lattice_task.read_task(output)
                self.assertNotIn('physical_interpretation', {row['kind'] for row in manifest['files']})
                self.assertNotIn('interpretation.json', files)
                self.assertIn('R', json.loads(files['category.json'])['complete_presentation'])
        self.assertEqual({p.relative_to(self.category_run): fixture_file(p).read_bytes()
                          for p in fixture_tree(self.category_run)}, self.source_bytes)

    def test_real_category_target_reference_and_operator_thread_remain_joined(self):
        from autotqft.realization import operator_program, study_handoff
        from autotqft.realization.lattice_task import json_text, binding
        root = self.category_run/'verification/0001'
        task = self.output('reference-task')
        lattice_task.prepare_lattice_task(task, category_root=root, brief=self.brief)
        worker = Worker(self.output('reference-run'), 'lattice-proposal', task)
        repo = Path(__file__).resolve().parents[3]
        model = (fixture_file(repo/'harness/contracts/examples/lattice-v2/binary-cell.json')).read_text()
        worker.dispatch('lattice-proposal.write', {'name': 'model.json', 'text': model})
        worker.dispatch('lattice-proposal.write', {'name': 'source.md',
            'text': 'Density-model transport control, not a realization claim.'})
        worker.dispatch('lattice-proposal.propose', {'model': 'model.json', 'source': 'source.md',
            'assembly_notes': ['Check category and model transport, not the phase.']})
        worker.checkpoint()
        (fixture_file(worker.run_root/'launch.json')).write_text(json_text({'program': 'lattice-proposal', 'mode': 'run'}))
        with patch.object(subprocess, 'Popen', side_effect=AssertionError('Receiving starts no backend')):
            reopened = study_handoff.reopen_proposal(worker.run_root, 'r0001', root)
            rows = {str(Path(row['path']).resolve()): row
                    for row in operator_program.scan([root.parent, self.root])}
        expected = binding(reopened['context']['category.json'][1])['sha256']
        for path in (root, task, worker.run_root):
            self.assertEqual(rows[str(path.resolve())]['thread'], expected)
        proposal = json.loads(reopened['files']['proposal.json'])
        self.assertEqual(proposal['category_resource']['sha256'], expected)
        self.assertNotIn('category_input', proposal)
        self.assertEqual({p.relative_to(self.category_run): fixture_file(p).read_bytes()
                          for p in fixture_tree(self.category_run) }, self.source_bytes)

    def test_duplicate_is_still_a_usable_known_target(self):
        summary = category_handoff.prepare_category_run_task(
            self.output("duplicate"), run_root=self.category_run, validation=2, brief=self.brief)
        self.assertTrue(summary["task_created"])
        self.assertEqual(summary["category_feedback"]["validation"]["ordinal"], 2)
        self.assertEqual(summary["category_feedback"]["validation"]["identity_comparison"]["status"], "not_compared")
        self.assertEqual(category_handoff.inspect_category_run(self.category_run)["validations"][1]
                         ["identity_comparison"]["status"], "duplicate")

    def test_run_selected_task_survives_retirement_of_its_producer(self):
        producer = self.output("retired-producer")
        shutil.copytree(self.category_run, producer)
        task = self.output("independent-selected-task")
        with patch.object(subprocess, "Popen", side_effect=AssertionError("handoff starts no backend")):
            prepared = category_handoff.prepare_category_run_task(
                task, run_root=producer, validation=1, brief=self.brief)
        self.assertEqual(prepared["status"], "proposal_input_ready")
        _manifest, before, _ = lattice_task.read_task(task)
        selected = json.loads(before["category.json"])
        self.assertEqual(selected["retained_result_reference"],
                         prepared["category_feedback"]["validation"]["retained_result_reference"])
        shutil.rmtree(producer)  # Only this test's copied producer is retired.
        with patch.object(subprocess, "Popen", side_effect=AssertionError("task read starts no backend")):
            _manifest, after, _ = lattice_task.read_task(task)
            lattice = Worker(self.output("independent-lattice"), "lattice-proposal", task)
            pieces, offset = [], 0
            while offset is not None:
                reply = lattice.dispatch("lattice-proposal.read",
                                         {"resource": "inputs/category.json", "offset": offset})
                pieces.append(reply["text"])
                offset = reply["next_offset"]
            lattice.close()
        self.assertEqual(after, before)
        self.assertEqual(json.loads("".join(pieces))["complete_presentation"],
                         selected["complete_presentation"])
        self.assertIsNone(selected["source_candidate"])
        self.assertEqual(prepared["category_feedback"]["validation"]["outcome"],
                         self.results[0]["outcome"])


    def test_independent_product_reads_without_research_or_constructor_imports(self):
        product = self.output("independent-category")
        shutil.copytree(self.category_run / "verification/0001", product)
        expected, artifacts = category_input.read_category_input(product)
        self.assertFalse((self.category_run / "validations").exists())
        self.assertNotIn("RESULT.json", {p.name for p in product.iterdir()})
        information = json.loads((fixture_file(product / construction.FILE)).read_bytes())
        self.assertNotIn("spec", information["information"])
        # An unbound old summary must not select a different proof or load the
        # retired archive protocol in this fresh consumer process.
        (fixture_file(product / "RESULT.json")).write_bytes(b'{"note":"unbound research summary"}')
        script = """
import importlib.abc, json, subprocess, sys
class NoResearch(importlib.abc.MetaPathFinder):
    def find_spec(self, fullname, path=None, target=None):
        if (fullname == 'autotqft.dshworker' or fullname.startswith('autotqft.search') or
                fullname == 'autotqft.evidence.finite_symmetry' or
                fullname.startswith('autotqft.completion')):
            raise AssertionError('category product imported research/construction: ' + fullname)
sys.meta_path.insert(0, NoResearch())
def forbidden(*args, **kwargs):
    raise AssertionError('category read launched a backend')
subprocess.Popen = forbidden
from autotqft.realization.category_input import read_category_input, read_category_artifacts
view, artifacts = read_category_input(sys.argv[1])
refs = list(view['construction_context']['recorded_construction']['references'].values())
assert refs
assert read_category_artifacts(sys.argv[1], refs) == [artifacts[r['artifact_id']] for r in refs]
print(json.dumps(view))
"""
        result = subprocess.run([sys.executable, "-B", "-c", script, str(product)],
                                capture_output=True, text=True, timeout=20)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout), expected)
        task = self.output("independent-task")
        lattice_task.prepare_lattice_task(task, category_root=product, brief=self.brief)
        _manifest, files, _raw = lattice_task.read_task(task)
        references = expected["construction_context"]["recorded_construction"]["references"]
        for reference in references.values():
            self.assertIn(artifacts[reference["artifact_id"]], files.values())

    def test_optional_construction_failure_does_not_erase_an_independent_proof(self):
        product = self.output("optional-record")
        shutil.copytree(self.category_run / "verification/0001", product)
        saved = CATEGORY_PROOF.read(product)
        subject = saved["complete_presentation_reference"]
        original = construction.read(product, subject)
        (product / construction.FILE).unlink()
        with patch.object(construction.os, "link", side_effect=OSError("publication interrupted")):
            with self.assertRaises(OSError):
                construction.retain(product, subject, original[0]["information"], source=original[0]["source"])
        self.assertFalse((product / construction.FILE).exists())
        self.assertFalse(list(product.glob(".construction-*")))
        self.assertEqual(category_input.export_category_input(product)["retained_result"], saved["result"])
        construction.retain(product, subject, original[0]["information"], source=original[0]["source"])
        before = (product / construction.FILE).read_bytes()
        with self.assertRaises(FileExistsError):
            construction.retain(product, subject, {})
        self.assertEqual((product / construction.FILE).read_bytes(), before)
        changed = json.loads(before)
        changed["subject"]["sha256"] = "0" * 64
        (fixture_file(product / construction.FILE)).write_bytes(exact_json.canonical_bytes(changed))
        view, artifacts = category_input.read_category_input(product)
        self.assertEqual(view["retained_result"], saved["result"])
        self.assertEqual(view["construction_context"]["recorded_construction"]["availability"], "unavailable")
        self.assertEqual(view["construction_context"]["recorded_construction"]["references"], {})
        self.assertNotIn("construction", view["retained_members"])
        self.assertNotIn(original[1]["artifact_id"], artifacts)
        # Optional discovery preserves the independent proof. Selecting the
        # original construction still requires its correct subject and bytes.
        with self.assertRaises(ValueError):
            construction.read(product, subject)
        with self.assertRaises(ValueError):
            category_input.read_category_artifacts(product, [original[1]])
        from autotqft.evidence import category_record
        self.assertEqual(category_record.reopen(product / category_record.FILE).raw, saved["record"].raw)

    def test_retained_target_and_prepared_task_need_no_worker_or_inference(self):
        root = self.category_run / "verification/0001"
        task = self.output("supplied-task")
        lattice_task.prepare_lattice_task(task, category_root=root, brief=self.brief,
            interpretation_profile=TQFT.PROFILE,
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
            result = legacy_study_test_support.run_loop(self.output("prepared-loop"), sources={"category_root": root},
                policy={}, max_rounds=0, max_check_rounds=1, initial=True, proposal_task=task, launch=launch)
        self.assertEqual(result["status"], "candidate_not_submitted", result)
        self.assertEqual(launches, ["lattice-proposal"])
        self.assertEqual(lattice_task.read_task(task), expected)

    def test_prepared_task_cannot_substitute_target_even_with_rebound_manifest(self):
        root = self.category_run / "verification/0001"
        task = self.output("supplied-task")
        lattice_task.prepare_lattice_task(task, category_root=root, brief=self.brief)
        manifest, inputs, _ = lattice_task.read_task(task)
        category = json.loads(inputs["category.json"])
        category["complete_presentation"]["R"]["0,0,0"] = "-1"
        inputs["category.json"] = lattice_task.json_text(category).encode()
        changed = self.output("changed")
        lattice_task.freeze_task(changed, role="lattice_proposer", files={
            e["name"]: (e["kind"], inputs[e["name"]]) for e in manifest["files"]})
        result = legacy_study_test_support.run_loop(self.output("refused"), sources={"category_root": root},
            policy={}, max_rounds=0, max_check_rounds=1, initial=True, proposal_task=changed,
            launch=lambda *a: self.fail("A changed target reached a role launch."))
        self.assertEqual((result["status"], result["stage"], result["error_type"]),
                         ("stage_incomplete", "prepare_proposal", "ValueError"))

    def test_prepared_task_reaches_lattice_worker_when_optional_diagnostic_is_unavailable(self):
        root = self.category_run / "verification/0001"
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
            result = legacy_study_test_support.run_loop(output, sources={"category_root": root}, policy={},
                max_rounds=0, max_check_rounds=1, initial=True, proposal_task=task, launch=launch)
        self.assertEqual(result["status"], "candidate_not_submitted", result)
        self.assertEqual(lattice_task.read_task(task), expected)

    def test_category_source_selection_is_explicit_and_preserves_nonresults(self):
        root = self.category_run / "verification/0001"
        for sources in ({}, {"category_root": root, "validation": 1},
                        {"category_root": root, "category_run": self.category_run},
                        {"category_run": self.category_run}, {"category_run": self.category_run, "validation": True}):
            with self.subTest(sources=sources), self.assertRaises(ValueError):
                category_handoff.select_category(**sources)
        category, selected = category_handoff.select_category(category_run=self.category_run, validation=3)
        self.assertIsNone(selected)
        self.assertEqual(category["validation"]["outcome"], "unresolved")

    def test_automatic_generation_uses_the_original_public_task_preparer(self):
        calls = []
        brief = fixture_file(self.brief).read_text()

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
            result = legacy_study_test_support.run_loop(output, sources={"category_run": self.category_run, "validation": 1},
                policy={}, initial=True, proposal_brief=brief, max_rounds=0, max_check_rounds=1, launch=launch)
        self.assertEqual(result["status"], "candidate_not_submitted", result)
        self.assertEqual(calls, ["lattice-proposal"])
        self.assertFalse(result["initial_study_completed"])
        self.assertIsNone(result["candidate_summary"])
        self.assertEqual((fixture_file(output / "proposal-brief.md")).read_bytes(), fixture_file(self.brief).read_bytes())
        self.assertEqual({p.relative_to(self.category_run): fixture_file(p).read_bytes() for p in fixture_tree(self.category_run) },
                         self.source_bytes)

    def test_unresolved_and_unsupported_never_create_a_task(self):
        for ordinal, expected in ((3, "unresolved"), (4, "unsupported")):
            output = self.output(str(ordinal))
            result = category_handoff.prepare_category_run_task(output, run_root=self.category_run,
                                                               validation=ordinal, brief=self.brief)
            self.assertEqual(result["status"], "category_not_ready")
            self.assertEqual(result["category_feedback"]["validation"]["outcome"], expected)
            self.assertFalse(output.exists())

    def test_unavailable_interpretation_preserves_verified_category_status(self):
        # Verification without identification is an independently usable result.
        ordinary = Worker(self.output("ordinary-producer"), "finite-symmetry")
        self.addCleanup(ordinary.close)
        proposed = ordinary.dispatch("finite-symmetry.propose", {"slots": 1, "matrix_codes": ["0010"]})
        verified = ordinary.dispatch("finite-symmetry.validate", {
            "candidate_record_id": proposed["candidates"][0]["candidate_record_id"]})
        self.assertEqual(verified["outcome"], "verifier_positive")
        ordinary.checkpoint()
        # The shared fixture attempts optional identification. Preserve its real
        # receipt, including an ordinary positive if that separate step failed.
        for name, producer in (("ordinary", ordinary), ("optional-identity", self.worker)):
            with self.subTest(name=name):
                original = producer.ledger["validations"][0]
                self.assertIn(original["outcome"], {"verifier_positive", category_handoff.POSITIVE})
                output = self.output(name + "-unsupported-profile")
                with patch.object(subprocess, "Popen", side_effect=AssertionError("No recomputation during receiving.")):
                    result = category_handoff.prepare_category_run_task(
                        output, run_root=producer.run_root, validation=1, brief=self.brief,
                        profile="unimplemented-profile")
                self.assertEqual(result["status"], "interpretation_unavailable")
                self.assertEqual(result["interpretation"]["status"], "unsupported")
                feedback = result["category_feedback"]["validation"]
                self.assertTrue(feedback["verification_proved"])
                self.assertTrue(feedback["complete_category_input_ready"])
                self.assertEqual(feedback["outcome"], original["outcome"])
                self.assertEqual(feedback["identity"], original.get("identity"))
                self.assertFalse(result["task_created"])
                self.assertFalse(output.exists())

    def test_source_substitution_and_changed_positive_evidence_are_rejected(self):
        for case in ("candidate", "result", "ordinal", "escape"):
            copied = self.output(case)
            shutil.copytree(self.category_run, copied)
            ledger_path = copied / "worker/ledger.json"
            ledger = json.loads(fixture_file(ledger_path).read_text())
            if case == "candidate":
                a, b = ledger["candidates"][1:3]
                (fixture_file(copied / a["artifact"])).write_bytes((fixture_file(copied / b["artifact"])).read_bytes())
            elif case == "result":
                p = copied / "verification/0001/CATEGORY.json"
                p.write_bytes(p.read_bytes() + b"\n")
            elif case == "ordinal":
                ledger["validations"][0]["ordinal"] = 2
                fixture_file(ledger_path).write_text(json.dumps(ledger))
            else:
                ledger["candidates"][1]["artifact"] = "../outside.json"
                fixture_file(ledger_path).write_text(json.dumps(ledger))
            with self.subTest(case=case), self.assertRaises(ValueError):
                category_handoff.inspect_category_run(copied)

    def test_symlinked_sources_and_output_under_the_run_are_rejected(self):
        copied = self.output("linked")
        shutil.copytree(self.category_run, copied)
        p = copied / "verification/0001"
        shutil.rmtree(p)
        p.symlink_to(self.category_run / "verification/0001", target_is_directory=True)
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
            lattice_task.prepare_lattice_task(self.output("both"), category_root=self.category_run / "verification/0001",
                                              brief=self.brief, interpretation=self.brief,
                                              interpretation_profile=TQFT.PROFILE)
        supplied = self.output('interpretation.json')
        supplied.write_text(json.dumps(tqft_interpretation.interpret_retained_category(
            self.category_run / 'verification/0001', profile=TQFT.PROFILE)))
        with self.assertRaisesRegex(ValueError, 'interpretation'):
            category_handoff.prepare_category_run_task(self.output('both-selected'),
                run_root=self.category_run, validation=1, brief=self.brief,
                interpretation=supplied, profile=TQFT.POINTED_PROFILE)

    def test_cli_keeps_nonresults_machine_readable(self):
        stream = io.StringIO()
        with contextlib.redirect_stdout(stream):
            status = category_handoff.main(["prepare", str(self.category_run), "--validation", "3",
                                             "--brief", str(self.brief), "--output", str(self.output("cli"))])
        self.assertEqual(status, 3)
        self.assertEqual(json.loads(stream.getvalue())["status"], "category_not_ready")


if __name__ == "__main__":
    unittest.main()
