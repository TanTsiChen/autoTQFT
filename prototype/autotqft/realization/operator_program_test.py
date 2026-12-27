"""Operator role controls: current-format inventory, confined transitions, code-assembled dispatch."""

from __future__ import annotations

import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from autotqft.lattice.materials_test import fixture_file
from autotqft.dshworker import Worker
from autotqft.realization import operator_program as OP
from autotqft.realization.lattice_task import binding, json_text
from autotqft.realization.study_handoff_test import CATEGORY, setup_fixture

ROOT = Path(__file__).resolve().parents[3]


def write(path, document):
    path.parent.mkdir(parents=True, exist_ok=True)
    fixture_file(path).write_text(json_text(document) if not isinstance(document, str) else document, encoding="utf-8")


def synthetic_run(root, program, *, manifest=True, terminal="completed", ledger=None):
    """A run root in the current launch/manifest format, without any science."""
    write(root / "launch.json", {"mode": "run", "profile": "autotqft-run", "program": program, "route": "r", "model": "m",
                                 "started_utc": "2026-09-16T00:00:00Z", "tmux_session": "t"})
    if manifest:
        write(root / "autotqft-dsh-run.json", {"schema": "autotqft-dsh-run@v1", "run_record_id": "x",
                                               "body": {"run_kind": "proposing", "terminal": {"state": terminal},
                                                        "program": {"name": program}, "session": {"policy_denials": 0}}})
    if ledger is not None:
        write(root / "worker" / "ledger.json", ledger)


class InventoryTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)

    def test_supplied_target_reaches_the_proposer_through_operator_inventory(self):
        roots = self.root / 'inputs'
        target = roots / 'physical.json'
        write(target, {'target': 'Two-sector hypothesis', 'source': 'Independent count',
                       'physical_scope': {'type': 'bosonic_unitary_modular'},
                       'predictions': {'closed_surface_ground_space': {
                           'examples': [{'genus': 1, 'dimension': 2}]}}})
        write(roots / 'note.json', {'target': 'Only a note'})
        write(self.root / 'briefs' / 'finite.md', 'Investigate the supplied torus count.')
        worker = Worker(self.root / 'operator-run', 'operator',
                        operator_roots=str(roots), operator_briefs=str(self.root / 'briefs'))
        self.addCleanup(worker.close)
        inventory = worker.dispatch('operator.inventory', {'kind': 'supplied_target'})
        row, = inventory['rows']
        self.assertEqual(row['path'], str(target))
        inspection = worker.dispatch('operator.inspect', {'path': str(target)})
        option, = [o for o in inspection['transitions'] if o['transition'] == 'lattice_task']
        with patch('autotqft.realization.lattice_task.read_category_input', side_effect=AssertionError):
            record = worker.dispatch('operator.prepare', {
                'transition': option['transition'], **option['given'], 'brief': 'finite.md'})['prepared']
        self.assertEqual(worker.dispatch('operator.inspect', {'path': record['task']})['row']['thread'],
                         row['thread'])
        proposer = Worker(self.root / 'proposal-run', 'lattice-proposal', record['task'])
        self.addCleanup(proposer.close)
        description = proposer.dispatch('lattice-proposal.describe', {})
        self.assertEqual(description['supplied_target']['target'], 'Two-sector hypothesis')
        self.assertEqual(description['tqft_predictions'], {})
        self.assertEqual(proposer.lattice_session.resources['inputs/target.json'], target.read_bytes())

    def test_classifies_current_formats_and_lists_everything_else_as_unreadable(self):
        roots = self.root / "roots"
        synthetic_run(roots / "category", "finite-symmetry", ledger={
            "program": "finite-symmetry", "candidates": [{"ordinal": 1}],
            "validations": [{"ordinal": 1, "outcome": "verifier_positive_identity_terminal", "retained_root": "validations/0001"}],
            "errors": []})
        synthetic_run(roots / "web-only", "stacking", manifest=False)
        write(roots / "old-schema" / "launch.json", {"program": "finite-symmetry"})
        write(roots / "old-schema" / "autotqft-dsh-run.json", {"schema": "autotqft-dsh-run@v0", "body": {}})
        (roots / "allocations").mkdir()
        write(roots / "broken" / "launch.json", "{not json")
        write(roots / "receipt.json", {"pool": "/p", "session_id": "s", "input_bindings": {"model.json": {"sha256": "a" * 64}}, "jobs": {"j1": {}}})
        (roots / "loop").symlink_to(roots / "category")
        rows = OP.scan([roots, self.root / "absent"])
        by_name = {r["name"]: r for r in rows}
        self.assertEqual(set(by_name), {"category", "web-only", "old-schema", "allocations", "broken", "receipt.json"})
        self.assertEqual(by_name["category"]["kind"], "dsh_run")
        self.assertEqual(by_name["category"]["terminal"], "completed")
        self.assertEqual(by_name["category"]["stage"]["validations"][0]["retained_root"], "validations/0001")
        self.assertEqual(by_name["web-only"]["kind"], "dsh_run")
        self.assertIsNone(by_name["web-only"]["terminal"])
        self.assertEqual(by_name["web-only"]["stage"], {"program": "stacking", "ledger": "absent"})
        for name in ("old-schema", "allocations", "broken"):
            self.assertEqual(by_name[name]["kind"], "unreadable", name)
            self.assertFalse(by_name[name]["readable"])
        self.assertIn("not autotqft-dsh-run@v1", by_name["old-schema"]["reason"])
        self.assertEqual(by_name["receipt.json"]["kind"], "execution_receipt")
        self.assertEqual(by_name["receipt.json"]["jobs"], ["j1"])
        options = {o["transition"] for o in OP.transitions_for(by_name["category"])}
        self.assertEqual(options, {"category_search", "lattice_task"})
        self.assertEqual(OP.transitions_for(by_name["allocations"]), [{"transition": "category_search", "missing": ["program"]}])

    def test_reads_real_role_records_and_groups_them_by_category_binding(self):
        fixture = self.root / "fixture"
        setup_fixture(fixture)
        for name in ("proposal", "numerical"):
            write(fixture / name / "launch.json", {"mode": "run", "program": "lattice-proposal" if name == "proposal" else "numerical-study",
                                                   "started_utc": "2026-09-16T00:0%d:00Z" % (1 if name == "proposal" else 2)})
        rows = {r["name"]: r for r in OP.scan([fixture])}
        self.assertEqual(rows["proposal-input"]["kind"], "prepared_task")
        self.assertEqual(rows["proposal-input"]["role"], "lattice_proposer")
        category_sha = binding(json_text(CATEGORY).encode())["sha256"]
        self.assertEqual(rows["proposal-input"]["thread"], category_sha)
        self.assertEqual(rows["proposal"]["kind"], "dsh_run")
        self.assertEqual(rows["proposal"]["thread"], category_sha)
        self.assertEqual(rows["proposal"]["stage"]["revisions"], [{"revision": "r0001", "status": "definition_valid_proposal"}])
        self.assertEqual(rows["numerical-input"]["kind"], "numerical_task")
        self.assertEqual(rows["numerical"]["stage"]["analysis"], True)
        self.assertEqual([r["status"] for r in rows["numerical"]["stage"]["runs"]], ["computed", "unavailable"])
        self.assertEqual(rows["numerical"]["bindings"]["model_sha256"], rows["numerical-input"]["bindings"]["model_sha256"])
        transitions = {o["transition"] for o in OP.transitions_for(rows["proposal"])}
        self.assertEqual(transitions, {"category_search", "proposal_check", "check_feedback", "comparison"})
        self.assertIn("comparison", {o["transition"] for o in OP.transitions_for(rows["numerical"])})


class SessionTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.fixture = self.root / "fixture"
        setup_fixture(self.fixture)
        # Transport-only category join: the public exporter is mocked in both consumers, never a fabricated verifier receipt.
        for target in ("autotqft.realization.study_handoff.export_category_input",
                       "autotqft.realization.category_handoff.export_category_input"):
            mocked = patch(target, return_value=json.loads(json.dumps(CATEGORY)))
            mocked.start(); self.addCleanup(mocked.stop)
        selected = patch("autotqft.realization.category_handoff.select_category",
                         side_effect=lambda category_root=None, **_: ({"source_scope": "fixture join"}, Path(category_root)))
        selected.start(); self.addCleanup(selected.stop)
        self.spawned = []
        for name, program in (("proposal", "lattice-proposal"), ("numerical", "numerical-study")):
            write(self.fixture / name / "launch.json", {"mode": "run", "program": program, "started_utc": "2026-09-16T00:00:00Z"})

        def spawn(plan):
            self.spawned.append(plan)
            return {"backend": "fake", "session": plan["session"]}
        self.session = OP.Session(self.root / "run", [self.fixture], spawn=spawn,
                                  settings={"route": "relay-openai", "model": "gpt-6-astra", "effort": "max", "dsh_bin": "",
                                            "identity_budget": ""})

    def check_run(self, name):
        """A check run root in the current format around a routing-control report."""
        run = self.fixture / name
        record = json.loads((fixture_file(self.fixture / "proposal/lattice/revisions/r0001/record.json")).read_bytes())
        report = {"subject": {k: record[k] for k in ("model_binding", "source_binding")},
                  "checker": {"name": "routing control", "source_binding": binding(fixture_file(Path(__file__)).read_bytes())},
                  "checks": [{"id": "source", "area": "source_fidelity", "status": "unsupported",
                              "claim": "No scientific claim in this control.", "scope": "Transport only.", "findings": {}}],
                  "phase_assessment": "not_assessed"}
        write(run / "launch.json", {"mode": "run", "program": "proposal-check", "started_utc": "2026-09-16T00:03:00Z"})
        write(run / "checks" / "report.json", report)
        write(run / "worker" / "ledger.json", {"program": "proposal-check", "candidates": [], "validations": [], "errors": [],
                                                "proposal_check": {"input_binding": {}, "calculations": [], "report": {"resource": "report.json"}}})
        return run

    def test_confines_paths_and_refuses_free_text_and_unknown_catalogue_entries(self):
        outside = self.root / "outside"
        outside.mkdir()
        with self.assertRaisesRegex(ValueError, "outside"):
            self.session.row(os.fspath(outside))
        with self.assertRaisesRegex(ValueError, "absolute"):
            self.session.row("fixture/proposal")
        ignored = self.session.prepare({"transition": "proposal_check", "proposal_run": os.fspath(self.fixture / "proposal"),
                                        "revision": "r0001", "brief": "anything", "policy": "whatever.json"})
        self.assertEqual(ignored["ignored_inputs"], ["brief", "policy"])
        self.assertEqual(sorted(ignored["inputs"]), ["proposal_run", "revision"])
        with self.assertRaisesRegex(ValueError, "missing"):
            self.session.prepare({"transition": "proposal_check", "proposal_run": os.fspath(self.fixture / "proposal")})
        with self.assertRaisesRegex(ValueError, "catalogued brief"):
            self.session.prepare({"transition": "lattice_task", "category_root": os.fspath(self.fixture / "proposal"), "brief": "nope.md"})
        with self.assertRaisesRegex(ValueError, "retired transition"):
            self.session.prepare({"transition": "numerical_initial", "proposal_run": os.fspath(self.fixture / "proposal"), "revision": "r0001",
                                  "category_root": os.fspath(self.fixture / "proposal-input"), "checks": [os.fspath(self.check_run("check"))], "policy": "other.json"})
        self.assertEqual(len(self.session.ledger["prepared"]), 1)
        self.assertEqual(sorted(self.session.briefs), ["first-open-lattice-proposal-task.md"])

    def test_interpretation_inputs_use_confined_paths_and_the_existing_task_owner(self):
        witness = self.fixture/'metric.json'; fixture_file(witness).write_text('{}')
        params = {'transition': 'lattice_task', 'category_root': str(self.fixture/'proposal'),
                  'brief': 'first-open-lattice-proposal-task.md',
                  'interpretation_profile': 'matrix-supplied-unitary-ribbon@v1',
                  'interpretation_witness': str(witness), 'interpretation_seconds': 9,
                  'preference': 'exact'}
        with patch.object(OP, 'prepare_lattice_task') as prepare:
            result = self.session.prepare(params)
            self.assertEqual(result['ignored_inputs'], [])
            self.assertEqual(prepare.call_args.kwargs['interpretation_witness'], str(witness.resolve()))
            self.assertEqual(prepare.call_args.kwargs['interpretation_seconds'], 9)
            self.assertEqual(prepare.call_args.kwargs['preference'], 'exact')
            self.assertTrue(prepare.call_args.kwargs['allow_uninterpreted'])
            outside = self.root/'outside-metric.json'; fixture_file(outside).write_text('{}')
            with self.assertRaisesRegex(ValueError, 'outside'):
                self.session.prepare({**params, 'interpretation_witness': str(outside)})
            self.assertEqual(prepare.call_count, 1)

    def test_qualification_and_spin_selections_remain_inside_the_inventory(self):
        selection = self.fixture/'selection.json'
        selection.write_text('{"fermion":"f","embedding":{"f":"f"}}')
        params = {'transition': 'lattice_task', 'category_root': str(self.fixture/'proposal'),
                  'brief': 'first-open-lattice-proposal-task.md', 'qualify': True,
                  'spin_extension_root': str(self.fixture/'proposal-input'), 'spin_selection': str(selection)}
        with patch.object(OP, 'prepare_lattice_task') as prepare:
            result = self.session.prepare(params)
            self.assertEqual(result['ignored_inputs'], [])
            self.assertTrue(prepare.call_args.kwargs['qualify'])
            self.assertEqual(prepare.call_args.kwargs['spin_selection'], str(selection.resolve()))
            for key in ('spin_selection', 'spin_extension_root', 'spin_extension_properties', 'category_properties'):
                with self.assertRaisesRegex(ValueError, 'outside'):
                    self.session.prepare({**params, key: str(self.root)})
            with self.assertRaisesRegex(ValueError, 'outside'):
                self.session.prepare({**params, 'tqft_reports': [str(self.root/'tqft/0001.json')]})
            self.assertEqual(prepare.call_count, 1)

    def test_prepares_through_existing_writers_and_dispatches_a_code_assembled_command(self):
        proposal = os.fspath(self.fixture / "proposal")
        prepared = self.session.prepare({"transition": "proposal_check", "proposal_run": proposal, "revision": "r0001"})
        task = Path(prepared["task"])
        self.assertTrue(task.is_relative_to(self.root / "run" / "operator" / "tasks"))
        manifest = json.loads((fixture_file(task / "inputs.json")).read_bytes())
        self.assertEqual(manifest["role"], "proposal_check")
        names = {e["name"] for e in manifest["files"]}
        self.assertTrue({"brief.md", "subject.json", "model.json", "source.md"} <= names)
        self.assertEqual((fixture_file(task / "model.json")).read_bytes(), (fixture_file(self.fixture / "proposal/lattice/revisions/r0001/model.json")).read_bytes())
        # The prepared task is itself inventory now, and the ledger record is immutable on disk.
        rows = {r["name"]: r for r in self.session.rows()}
        self.assertEqual(rows[task.name]["kind"], "prepared_task")
        self.assertTrue((self.root / "run/operator/tasks/0001-proposal_check.json").is_file())
        dispatched = self.session.dispatch({"prepared": 1})
        self.assertEqual(len(self.spawned), 1)
        argv = dispatched["argv"]
        self.assertEqual(argv[:6], ["node", os.fspath(OP.LAUNCHER), "--mode", "run", "--program", "proposal-check"])
        self.assertEqual(argv[6:8], ["--check-task", os.fspath(task)])
        self.assertIn("--run-root", argv)
        run_root = Path(argv[argv.index("--run-root") + 1])
        self.assertTrue(run_root.is_relative_to(self.root / "run" / "operator" / "runs"))
        self.assertEqual(argv[argv.index("--route") + 1], "relay-openai")
        self.assertEqual(argv[argv.index("--model") + 1], "gpt-6-astra")
        self.assertEqual(argv[argv.index("--effort") + 1], "max")
        self.assertNotIn("--no-tmux-check", argv)
        self.assertTrue(all(isinstance(a, str) for a in argv))
        self.assertEqual(dispatched["environment"], {})
        self.assertTrue((self.root / "run/operator/dispatches/0001.json").is_file())
        with self.assertRaisesRegex(ValueError, "already dispatched"):
            self.session.dispatch({"prepared": 1})
        with self.assertRaisesRegex(ValueError, "unknown prepared"):
            self.session.dispatch({"prepared": 7})
        status = self.session.status(1)
        self.assertEqual(status["run_root"], os.fspath(run_root))
        self.assertFalse(status["launch_recorded"])
        self.assertIsNone(status["terminal"])

    def test_category_search_and_numerical_transitions_use_fixed_text_and_catalogued_policy(self):
        prepared = self.session.prepare({"transition": "category_search", "program": "finite-symmetry", "slots": 2})
        dispatched = self.session.dispatch({"prepared": prepared["ordinal"]})
        argv = dispatched["argv"]
        self.assertEqual(argv[argv.index("--slots") + 1], "2")
        self.assertEqual(argv[-1], OP.CATEGORY_TASK)
        with self.assertRaisesRegex(ValueError, "constructor-backed"):
            self.session.prepare({"transition": "category_search", "program": "rings"})
        with self.assertRaisesRegex(ValueError, 'retired transition'):
            self.session.prepare({'transition': 'numerical_initial'})

    def test_retired_numerical_transitions_cannot_prepare_or_dispatch(self):
        before = json.loads(json.dumps(self.session.ledger))
        for name in ('numerical_initial', 'followup'):
            with self.subTest(transition=name), self.assertRaisesRegex(ValueError, 'retired transition'):
                self.session.prepare({'transition': name})
        self.assertEqual(self.session.ledger, before)
        with self.assertRaisesRegex(ValueError, 'Fresh Study dispatch is retired'):
            self.session.command({'program': 'numerical-study', 'ordinal': 1})
        self.assertEqual(self.spawned, [])

    def test_tmux_spawn_assembles_a_quoted_shell_command_without_model_text(self):
        plan = {"program": "proposal-check", "run_root": os.fspath(self.root / "runs/0001-proposal-check"),
                "argv": ["node", "launch.js", "--program", "proposal-check", "--check-task", "/t/x y"],
                "environment": {"AUTOTQFT_NUMERICAL_EXECUTION": "/r/e.json"}, "session": "autotqft-test"}
        calls = []

        class Done:
            returncode = 0
            stderr = b""

        def fake_run(argv, **kwargs):
            calls.append(argv)
            return Done()
        with patch.object(OP.shutil, "which", return_value="/usr/bin/tmux"), \
                patch.object(OP.subprocess, "run", side_effect=fake_run), \
                patch.object(OP, "ENV_LOCAL", self.root / "env.local"), patch.object(OP, "LAUNCHER", self.root / "launch.js"):
            (fixture_file(self.root / "env.local")).write_text("export X=1\n")
            (fixture_file(self.root / "launch.js")).write_text("")
            observation = OP.tmux_spawn(plan)
        self.assertEqual(observation["backend"], "tmux")
        self.assertEqual(calls[0][:6], ["/usr/bin/tmux", "new-session", "-d", "-s", "autotqft-test", "-n"])
        script = calls[0][-1]
        self.assertTrue(script.startswith("cd " + os.fspath(OP._REPO) + " && source " + os.fspath(self.root / "env.local")))
        self.assertIn("sleep 86400", script)
        self.assertIn("export AUTOTQFT_NUMERICAL_EXECUTION=/r/e.json;", script)
        self.assertIn("'/t/x y'", script)
        self.assertIn("2>&1 | tee ", script)
        self.assertEqual(calls[1][1:3], ["new-window", "-d"])
        self.assertIn("tail -F", calls[1][-1])

    def test_worker_serves_the_operator_ledger(self):
        worker = Worker(self.root / "worker-run", "operator", operator_roots=os.fspath(self.fixture))
        listed = worker.dispatch("operator.describe", {})
        self.assertEqual(listed["role"], "operator")
        self.assertIn(os.fspath(self.fixture), listed["roots"])
        page = worker.dispatch("operator.inventory", {"kind": "prepared_task"})
        self.assertEqual({r["role"] for r in page["rows"]}, {"lattice_proposer"})
        inspected = worker.dispatch("operator.inspect", {"path": os.fspath(self.fixture / "proposal")})
        self.assertEqual(inspected["details"]["revisions"][0]["revision"], "r0001")
        worker.checkpoint()
        on_disk = json.loads((fixture_file(self.root / "worker-run/worker/ledger.json")).read_bytes())
        self.assertEqual(on_disk["operator"]["prepared"], [])


if __name__ == "__main__":
    unittest.main()
