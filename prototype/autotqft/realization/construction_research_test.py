"""Exact-version feedback and fresh-session reuse; fixtures carry no science authority."""

from copy import deepcopy
import json
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from autotqft.dshworker import Worker, WorkerRefused
from autotqft.realization import construction_research, research_loop, study_handoff
from autotqft.realization.construction_research import prepare_construction_task
from autotqft.realization.lattice_task import binding, freeze_task, json_text, read_task


class ConstructionResearchTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="autotqft-construction-")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.task = self.base("initial")
        self.worker = Worker(self.root / "first", "lattice-proposal", self.task)

    def base(self, name, target="transport fixture, not a verified category"):
        path = self.root / (name + "-input")
        freeze_task(path, role="lattice_proposer", files={
            "category.json": ("category", json_text({"fixture": target}).encode()),
            "brief.md": ("brief", b"A transport test, not a scientific study.\n")})
        return path

    def record(self, worker, **changes):
        worker.dispatch("lattice-proposal.write", {"name": "principle.md", "text": "An explicitly scoped conjecture.\n"})
        params = {"title": "A transport-only construction principle", "note": "principle.md",
                  "claims": [{"id": "c1", "statement": "Fixture statement", "assumptions": ["Fixture domain"], "scope": "No physics claim"}],
                  "decision": "propose", "reason": "Retain a hypothesis for later review.",
                  "sources": ["inputs/brief.md"], "feedback": []}
        params.update(changes)
        result = worker.dispatch("lattice-proposal.principle", params)
        worker.checkpoint()
        return result

    def check(self, record, **changes):
        subject = self.worker.lattice_session.resources[record["resource"]]
        report = {"subject": {"principle_binding": binding(subject)}, "phase_assessment": "not_assessed",
                  "checker": {"name": "scripted transport fixture, not independent evidence",
                              "source_binding": binding(b"transport fixture")},
                  "checks": [{"id": "c1", "area": "mechanism", "status": "failed", "claim": "Fixture statement",
                              "scope": "Transport only", "findings": "Injected counterexample for boundary testing."}]}
        report.update(changes)
        path = self.root / "check.json"
        path.write_text(json_text(report))
        return path

    def handoff(self, record, checks=(), run="first", name="next"):
        output = self.root / (name + "-task")
        prepare_construction_task(output, base_task=self.base(name), research_run=self.root / run,
                                  principle=record["resource"], checks=checks)
        return output

    def test_three_sessions_preserve_old_bytes_feedback_and_new_target(self):
        initial = self.record(self.worker)
        original = dict(self.worker.lattice_session.resources)
        second = Worker(self.root / "second", "lattice-proposal", self.handoff(initial, [self.check(initial)]))
        parent = second.dispatch("lattice-proposal.recall", {})["matches"][0]
        revised = self.record(second, predecessor=parent["resource"], decision="revise",
                              reason="Restrict the failed hypothesis to a narrower domain.",
                              feedback=[{"resource": parent["required_feedback"][0], "response": "Retain the failure; amend the scope."}])
        self.assertEqual(revised["predecessor"]["sha256"], binding(original[initial["resource"]])["sha256"])
        self.assertEqual(revised["scientific_assessment"], "not_independently_established")
        next_task = self.root / "reuse-task"
        prepare_construction_task(next_task, base_task=self.base("reuse", target="a different transport target"),
                                  research_run=self.root / "second", principle=revised["resource"])
        third = Worker(self.root / "third", "lattice-proposal", next_task)
        imported = third.dispatch("lattice-proposal.recall", {})["matches"][0]
        self.assertEqual(imported["decision"], "revise")
        reused = self.record(third, decision="reuse", predecessor=imported["resource"],
                             reason="The new instance needs its own applicability analysis.")
        self.assertEqual(reused["phase_assessment"], "not_assessed")
        self.assertEqual(self.worker.lattice_session.resources, original)
        for name, raw in original.items():
            self.assertEqual((self.root / "first/lattice" / name).read_bytes(), raw)
        # Old checks remain research context; they cannot check a new version.
        kinds = [e["kind"] for e in third.lattice_session.manifest["files"]]
        self.assertNotIn("construction_check", kinds)
        self.assertEqual(third.lattice_session.ledger["revisions"], [])
        with self.assertRaises(WorkerRefused):
            third.dispatch("numerical-study.describe", {})

    def test_research_reuse_keeps_conditions_of_cited_and_failed_predecessor_models(self):
        example = Path(__file__).resolve().parents[3]/'harness/contracts/examples/lattice-v2/square-fermion.json'
        first = b'{"charges":[{"sum":{"F":"n"},"value":1}]}\n'
        second = b'{"charges":[{"sum":{"F":"n"},"value":2}]}\n'
        call = lambda verb, **params: self.worker.dispatch('lattice-proposal.' + verb, params)
        call('write', name='source.md', text='Two distinct number questions; no phase claim.')
        for index, raw in enumerate((first, second)):
            call('write', name='model.json', text='{}' if index == 0 else example.read_text())
            call('write', name='conditions.json', text=raw.decode())
            arguments = {} if index == 0 else {'predecessor':'r0001', 'change_reason':'Repair H and change total number.'}
            result = call('propose', model='model.json', source='source.md', physical_conditions='conditions.json',
                          assembly_notes=['Retain both attempted physical questions.'], **arguments)
            self.assertEqual(result['status'], 'definition_invalid' if index == 0 else 'definition_valid_proposal')
        for cite_condition in (False, True):
            with self.subTest(cite_condition=cite_condition):
                sources = ['revisions/r0002/model.json']
                if cite_condition:
                    sources.append('revisions/r0002/physical_conditions.json')
                principle = self.record(self.worker, sources=sources)
                task = self.handoff(principle, name='conditions-' + str(cite_condition))
                reader = Worker(self.root/('reader-' + str(cite_condition)), 'lattice-proposal', task)
                manifest, inputs, _ = read_task(task)
                for raw in (first, second):
                    retained = [entry['name'] for entry in manifest['files'] if inputs[entry['name']] == raw]
                    self.assertEqual(len(retained), 1)
                    resource = 'inputs/' + retained[0]
                    self.assertEqual(reader.dispatch('lattice-proposal.read', {'resource':resource})['text'].encode(),raw)
                reader.close()
        original = self.worker.run_root/'lattice/revisions/r0001/physical_conditions.json'
        original.unlink()
        with self.assertRaises(ValueError):
            self.handoff(principle, name='missing-original-conditions')
        self.assertFalse((self.root/'missing-original-conditions-task').exists())

    def test_continuations_keep_one_historical_copy_separate_from_current_inputs(self):
        import shutil
        raw = json_text({"fixture": "retained context only", "data": "x" * 131072}).encode()
        task = self.root / "large-input"
        freeze_task(task, role="lattice_proposer", files={
            "category.json": ("category", b'{"fixture":"not scientific category evidence"}'),
            "brief.md": ("brief", b"Preserve all supplied research without repeating its payload."),
            "reference.json": ("reference", raw)})
        original = self.root / "large-input/reference.json"
        sessions = []
        for ordinal in range(4):
            worker = Worker(self.root / ("continuation-%d" % ordinal), "lattice-proposal", task)
            self.record(worker, title="Transport version %d" % ordinal, sources=["inputs/reference.json"])
            code = b"# Unexecuted storage control.\n"
            worker.lattice_session.record_research("proposal_calculation", {
                "status": "unavailable", "code_binding": binding(code),
                "reason": "Storage control; no executed scientific calculation."}, {"code.txt": code})
            worker.checkpoint()
            sessions.append(worker)
            following = self.root / ("continuation-task-%d" % ordinal)
            prepare_construction_task(following, base_task=task, research_run=worker.run_root)
            manifest, inputs, _ = read_task(following)
            matches = [entry for entry in manifest["files"] if inputs[entry["name"]] == raw]
            self.assertEqual(len(matches), 2)
            self.assertIn("reference.json", [entry["name"] for entry in matches])
            self.assertEqual(sum(entry["name"].startswith("history-") for entry in matches), 1)
            history = construction_research.read_history(manifest, {"inputs/" + k: v for k, v in inputs.items()})
            self.assertEqual(len(history), ordinal + 1)
            failed = [json.loads(value) for name, value in inputs.items()
                      if name.startswith("history-") and name.endswith(".json") and
                      json.loads(value).get("operation") == "proposal_calculation"]
            # Identical failures may share bytes, but every original run ledger
            # and every distinct construction-principle version stay available.
            self.assertTrue(failed)
            self.assertTrue(all(record["status"] == "unavailable" for record in failed))
            task = following
        paths = [original, task / "reference.json"] + [w.lattice_session.root / "inputs/reference.json" for w in sessions]
        self.assertEqual(len({p.stat().st_ino for p in paths}), len(paths))
        self.assertTrue(all(p.stat().st_nlink == 1 for p in paths))
        self.assertEqual(original.read_bytes(), raw)
        shutil.rmtree(self.root / "large-input")
        for worker in sessions:
            shutil.rmtree(worker.run_root)
        moved = self.root / "portable-task"
        task.rename(moved)
        # No surviving source path, task-relative alias or hidden cache is needed.
        _, inputs, _ = read_task(moved)
        self.assertEqual(inputs["reference.json"], raw)
        resumed = Worker(self.root / "portable-run", "lattice-proposal", moved)
        self.assertEqual(resumed.dispatch("lattice-proposal.recall", {})["total_matches"], 4)

    def test_program_recall_keeps_one_attempt_despite_a_matching_current_input(self):
        code = b"# retained_program: an unexecuted transport fixture\n"
        retained = self.worker.lattice_session.record_research("proposal_calculation", {
            "status": "unavailable", "code_binding": binding(code)}, {"code.txt": code})
        self.record(self.worker, sources=[retained["resource"]])
        files = {e["name"]: (e["kind"], self.worker.lattice_session.resources["inputs/" + e["name"]])
                 for e in self.worker.lattice_session.manifest["files"]}
        raw = self.worker.lattice_session.resources[retained["resource"]]
        files["existing-calculation.json"] = ("reference", raw)
        base = self.root / "program-base"
        freeze_task(base, role="lattice_proposer", files=files)
        task = self.root / "program-import"
        prepare_construction_task(task, base_task=base, research_run=self.worker.run_root)
        manifest, inputs, _ = read_task(task)
        matches = [e["name"] for e in manifest["files"] if inputs[e["name"]] == raw]
        self.assertEqual(len(matches), 2)
        self.assertIn("existing-calculation.json", matches)
        self.assertEqual(sum(name.startswith("history-") for name in matches), 1)
        successor = Worker(self.root / "program-successor", "lattice-proposal", task)
        found = successor.dispatch("lattice-proposal.recall", {"kind": "programs", "query": "retained_program"})
        self.assertEqual(found["total_matches"], 1)
        self.assertEqual(found["matches"][0]["code"]["sha256"], binding(code)["sha256"])
        self.assertEqual(found["matches"][0]["attempts"][0]["recorded_status"], "unavailable")

    def test_history_survives_changes_to_current_target_brief_and_context(self):
        original = {
            'category.json': ('category', b'{"fixture":"original target, no scientific claim"}'),
            'brief.md': ('brief', b'Original research question.'),
            'stage-context.json': ('reference', b'{"round":1}'),
        }
        base = self.root/'context-input'
        freeze_task(base, role='lattice_proposer', files=original)
        source = Worker(self.root/'context-source', 'lattice-proposal', base)
        self.record(source, sources=['inputs/' + name for name in original])
        imported = self.root/'context-import'
        prepare_construction_task(imported, base_task=source.run_root/'lattice/inputs',
                                  research_run=source.run_root)
        manifest, inputs, _ = read_task(imported)
        files = {entry['name']: (entry['kind'], inputs[entry['name']]) for entry in manifest['files']}
        changed = {
            'category.json': ('category', b'{"fixture":"different target, no scientific claim"}'),
            'brief.md': ('brief', b'A different research question.'),
            'stage-context.json': ('reference', b'{"round":2}'),
        }
        files.update(changed)
        task = self.root/'changed-context'
        freeze_task(task, role='lattice_proposer', files=files)
        successor = Worker(self.root/'context-successor', 'lattice-proposal', task)
        retained = successor.dispatch('lattice-proposal.recall', {})['matches']
        self.assertEqual(len(retained), 1)
        dependencies = {ref['original_resource']: ref['resource']
                        for ref in successor.lattice_session.principles[0]['dependencies']}
        resources = successor.lattice_session.resources
        for name, (_, raw) in original.items():
            self.assertEqual(resources[dependencies['inputs/' + name]], raw)
            self.assertEqual(resources['inputs/' + name], changed[name][1])
            self.assertEqual((base/name).read_bytes(), raw)
        corrupted = dict(resources)
        corrupted[dependencies['inputs/stage-context.json']] = b'Changed historical evidence'
        with self.assertRaisesRegex(ValueError, 'history bytes differ'):
            construction_research.read_history(successor.lattice_session.manifest, corrupted)

    def test_reimported_feedback_run_can_continue_with_a_new_guide(self):
        self.request(self.worker)
        first = research_loop.run_construction_research(self.root/'first-feedback',
            research_run=self.worker.run_root, max_rounds=1, launch=self.research_launcher([]))
        self.assertEqual(first['status'], 'no_check_requested', first)
        original_run = Path(first['research_run'])
        before = {p.relative_to(original_run): p.read_bytes() for p in original_run.rglob('*') if p.is_file()}
        old_guide = (original_run/'lattice/inputs/construction-feedback.json').read_bytes()
        task = self.root/'reimported-feedback'
        prepare_construction_task(task, base_task=original_run/'lattice/inputs', research_run=original_run)
        resumed = Worker(self.root/'resumed-feedback', 'lattice-proposal', task)
        self.decide(resumed)
        calls = []

        def launch(program, task, run):
            calls.append(program)
            self.assertEqual(program, 'lattice-proposal')
            worker = Worker(run, program, task)
            resources = worker.lattice_session.resources
            self.assertNotEqual(resources['inputs/construction-feedback.json'], old_guide)
            self.assertIn(old_guide, resources.values())
            self.assertEqual(len(worker.lattice_session.principles), 2)
            self.decide(worker, 'pause')
            return 0

        continued = research_loop.run_construction_research(self.root/'continued-feedback',
            research_run=resumed.run_root, max_rounds=1, launch=launch)
        self.assertEqual(continued['status'], 'research_paused', continued)
        self.assertEqual(calls, ['lattice-proposal'])
        self.assertEqual(continued['rounds_completed'], 1)
        self.assertEqual({p.relative_to(original_run): p.read_bytes()
                          for p in original_run.rglob('*') if p.is_file()}, before)

    def test_collection_checks_all_sources_before_publishing_one_task(self):
        first = self.record(self.worker)
        self.worker.dispatch('lattice-proposal.research_decision', {
            'decision': 'pause', 'reason': 'Complete this transport-only record.',
            'sources': [first['resource']]})
        self.worker.checkpoint()
        second = Worker(self.root/'second', 'lattice-proposal', self.task)
        record = self.record(second, title='Another retained research input')
        second.dispatch('lattice-proposal.research_decision', {
            'decision': 'pause', 'reason': 'Keep an independent research record.',
            'sources': [record['resource']]})
        second.checkpoint()
        runs = [self.worker.run_root, second.run_root]
        original = construction_research.construction_inputs

        def changed(files, **options):
            result = original(files, **options)
            if Path(options['research_run']).resolve() == second.run_root.resolve():
                ledger = second.run_root/'worker/ledger.json'
                ledger.write_bytes(ledger.read_bytes() + b'\n')
            return result

        destination = self.root/'changed-collection'
        with patch.object(construction_research, 'construction_inputs', side_effect=changed):
            with self.assertRaisesRegex(ValueError, 'changed during collection'):
                construction_research.prepare_research_collection(destination,
                    base_task=self.task, research_runs=runs)
        self.assertFalse(destination.exists())
        with patch.object(construction_research, 'freeze_task', wraps=freeze_task) as publish:
            construction_research.prepare_research_collection(destination,
                base_task=self.task, research_runs=runs)
        self.assertEqual(publish.call_count, 1)
        received = Worker(self.root/'received', 'lattice-proposal', destination)
        self.assertEqual(received.dispatch('lattice-proposal.recall', {})['total_matches'], 2)
        with self.assertRaisesRegex(ValueError, 'outside'):
            construction_research.prepare_research_collection(self.task/'nested',
                base_task=self.task, research_runs=runs)

    def test_research_only_report_preserves_scoped_nonresult_and_check(self):
        from autotqft.realization import research_report
        first = self.record(self.worker)
        self.worker.dispatch('lattice-proposal.write', {'name': 'source.md',
            'text': 'A frozen formula-only trial, not a model submission.', 'freeze': True})
        self.worker.checkpoint()
        task = self.handoff(first, [self.check(first)])
        following = Worker(self.root/'following', 'lattice-proposal', lattice_task=task)
        parent = following.dispatch('lattice-proposal.recall', {})['matches'][0]
        successor = self.record(following, title='Unresolved <claim> [not a link](missing)',
            predecessor=parent['resource'], decision='revise',
            feedback=[{'resource': parent['required_feedback'][0], 'response': 'Preserve the counterexample.'}])
        following.dispatch('lattice-proposal.research_decision', {'decision': 'pause',
            'reason': 'The proposed principle needs further work.', 'sources': [successor['resource']]})
        following.checkpoint()
        result = research_loop.run_construction_research(self.root/'research-route',
            research_run=following.run_root, max_rounds=0, launch=lambda *_: self.fail('No launch'))
        before = {p: p.read_bytes() for p in self.root.rglob('*') if p.is_file()}
        # An ordinary run-loop result embeds the same public research route.
        root = self.root/'loop'; root.mkdir()
        import shutil
        shutil.copytree(self.worker.run_root, root/'proposal-run')
        (root/'result.json').write_text(json_text({'status': result['status'], 'construction_research': result}))
        output = research_report.write_loop_report(root, self.root/'view.md')
        text = output.read_text()
        self.assertIn('Model submissions in this context: 0', text)
        self.assertIn('failed', text)
        self.assertIn('not separately qualified', text)
        self.assertIn('&lt;claim&gt; \\[not a link\\]', text)
        self.assertIn('No completed candidate', text)
        self.assertIn('Initial research context', text)
        self.assertIn('Latest retained research context', text)
        self.assertIn('Research material: [source.md]', text)
        self.assertEqual(before, {p: p.read_bytes() for p in before})

    def test_history_keeps_original_policy_but_destination_controls_retrieval(self):
        for i, (old, new) in enumerate([("enabled", "disabled"), ("disabled", "enabled")]):
            with self.subTest(old=old, new=new):
                tasks = []
                for suffix, access in [("old", old), ("new", new)]:
                    base = self.base(str(i) + suffix)
                    manifest, inputs, _ = read_task(base)
                    files = {e["name"]: (e["kind"], inputs[e["name"]]) for e in manifest["files"]}
                    files["access.json"] = ("research_policy", json_text({"literature_access": access}).encode())
                    task = self.root / (str(i) + suffix + "-policy")
                    freeze_task(task, role="lattice_proposer", files=files)
                    tasks.append(task)
                source = self.root / (str(i) + "-source")
                author = Worker(source, "lattice-proposal", tasks[0])
                record = self.record(author)
                original = dict(author.lattice_session.resources)
                output = self.root / (str(i) + "-handoff")
                prepare_construction_task(output, base_task=tasks[1], research_run=source, principle=record["resource"])
                successor = Worker(self.root / (str(i) + "-successor"), "lattice-proposal", output)
                self.assertEqual(successor.dispatch("lattice-proposal.describe", {})["research_policy"], {"literature_access": new})
                manifest, inputs, _ = read_task(output)
                self.assertEqual(sum(e["kind"] == "research_policy" for e in manifest["files"]), 1)
                self.assertTrue(any(e["kind"] == "reference" and inputs[e["name"]] == original["inputs/access.json"]
                                    for e in manifest["files"]))
                self.assertEqual(author.lattice_session.resources, original)

    def test_required_feedback_cannot_be_omitted_or_self_authored(self):
        initial = self.record(self.worker)
        second = Worker(self.root / "second", "lattice-proposal", self.handoff(initial, [self.check(initial)]))
        parent = second.lattice_session.principles[0]
        with self.assertRaisesRegex(WorkerRefused, "every required"):
            self.record(second, predecessor=parent["resource"], decision="retain")
        with self.assertRaises(WorkerRefused):
            self.record(second, predecessor=parent["resource"], decision="retain", feedback=[
                {"resource": parent["required_feedback"][0], "response": "Read the supplied outcome."},
                {"resource": "drafts/principle.md", "response": "Invented positive"}])
        self.assertEqual(second.lattice_session.ledger["research"], [])

    def request(self, worker, **changes):
        return self.record(worker, check_request={
            "question": "Check the stated finite claim and its premises; no physical phase conclusion.",
            "resources": []}, **changes)

    def research_launcher(self, calls, *, revise=False, acknowledge=True, failure=None):
        def launch(program, task, run):
            calls.append((program, task, run))
            if program == failure:
                return 17
            key = "check_task" if program == "proposal-check" else "lattice_task"
            worker = Worker(run, program, **{key: task})
            if program == "proposal-check":
                exposed = b"\n".join(worker.check_session.resources.values())
                self.assertNotIn(b"transport fixture, not a verified category", exposed)
                self.assertNotIn(b"UNSELECTED_CONTEXT", exposed)
                self.assertIn(b"An explicitly scoped conjecture.", exposed)
                subject = json.loads(worker.check_session.resources["inputs/principle.json"])
                checks = [{"id": name, "role": "subject_claim", "area": "mechanism", "status": status,
                    "claim": "Transport-only " + name, "scope": "No scientific qualification",
                    "findings": {"condition": "Retain every outcome, without phase inference."}}
                    for name, status in [("positive", "passed"), ("negative", "failed"), ("boundary", "unsupported")]]
                worker.dispatch("proposal-check.write", {"name": "checker.txt", "text": "# Unqualified transport control\n"})
                worker.dispatch("proposal-check.write", {"name": "report.json", "text": json_text({
                    "phase_assessment": "not_assessed", "checks": checks})})
                worker.dispatch("proposal-check.report", {"report": "report.json", "checker": "drafts/checker.txt",
                    "evidence": ["inputs/principle.json"]})
                self.assertIn("check_request", subject)
            elif acknowledge:
                session = worker.lattice_session
                guide = json.loads(session.resources["inputs/construction-feedback.json"])
                for obligation in guide["required_responses"]:
                    parent = next(p for p in session.principles if p["sha256"] == obligation["principle"]["sha256"])
                    extra = {"check_request": {"question": "Check this changed scope afresh.", "resources": []}} if revise and len(calls) == 2 else {}
                    self.record(worker, predecessor=parent["resource"], decision="revise" if extra else "retain",
                        feedback=[{"resource": key, "response": "Keep the negative and unsupported outcomes; restrict the claim."}
                                  for key in parent["required_feedback"]], **extra)
                for name, raw in session.resources.items():
                    if name.startswith("inputs/check-evidence-index-"):
                        for ref in json.loads(raw)["resources"].values():
                            self.assertEqual(binding(session.resources[ref["resource"]]),
                                             {k: ref[k] for k in ("sha256", "byte_count")})
            worker.checkpoint()
            return 0
        return launch

    def test_optional_request_binds_immutable_material_and_rejects_drafts(self):
        worker = self.worker
        note = worker.dispatch("lattice-proposal.write", {"name": "selected.md", "text": "Selected definition", "freeze": True})
        ref = note["retained"]["files"][0]["resource"]
        requested = self.record(worker, check_request={"question": "Check this definition.", "resources": [ref]})
        self.assertEqual(requested["check_request"]["resources"][0]["sha256"], binding(b"Selected definition")["sha256"])
        for resource in ["drafts/selected.md", "../auth.json", "inputs/missing.json"]:
            with self.subTest(resource=resource), self.assertRaises(WorkerRefused):
                self.record(worker, check_request={"question": "Check it", "resources": [resource]})

    def test_original_text_and_pdf_sources_survive_check_and_feedback_without_conversion(self):
        session = self.worker.lattice_session
        raw_sources = [
            ('source.html', '<math><mi>\u03b1</mi></math><!-- omitted by extraction -->\n'.encode()),
            ('source.html', b'<article><p>A different source with the same basename.</p></article>\n'),
            ('source.tex', b'\\newcommand{\\assumption}{retained premise}\n'),
            ('source.pdf', b'%PDF-1.7\n\xff\x00 original binary transport control, not a parsed paper'),
        ]
        selected = {}
        for filename, raw in raw_sources:
            record = session.record_research('literature_fetch', {'status': 'transport_fixture_not_fetched'},
                                             {filename: raw, 'text.txt': b'Incomplete extraction fixture.'})
            selected[record['files'][0]['resource']] = raw
        self.record(self.worker, check_request={
            'question': 'Examine the explicitly supplied original sources.',
            'resources': list(selected)})
        before = dict(session.resources)
        calls = []
        route = self.research_launcher(calls)

        def launch(program, task, run):
            _, inputs, _ = read_task(task, role='proposal_check' if program == 'proposal-check' else 'lattice_proposer')
            if program == 'proposal-check':
                index = json.loads(inputs['materials.json'])['resources']
                mapped = {row['original_resource']: row for row in index}
                reader = Worker(run.parent / 'material-reader', program, check_task=task)
                for original, raw in selected.items():
                    ref = mapped[original]
                    self.assertEqual({k: ref[k] for k in ('sha256', 'byte_count')}, binding(raw))
                    if original.endswith('.pdf'):
                        self.assertTrue(ref['resource'].endswith('.pdf'))
                        with patch('autotqft.realization.lattice_research.importlib.util.find_spec', return_value=None):
                            result = reader.dispatch('proposal-check.read', {'resource': ref['resource'], 'pdf_page': 0})
                        self.assertEqual(result['status'], 'unavailable')
                    else:
                        self.assertTrue(ref['resource'].endswith('.txt'))
                        result = reader.dispatch('proposal-check.read', {'resource': ref['resource']})
                        self.assertEqual(result['text'].encode(), raw)
                    self.assertEqual(result['sha256'], binding(raw)['sha256'])
                    self.assertEqual(inputs[ref['resource'].removeprefix('inputs/')], raw)
            else:
                for raw in selected.values():
                    self.assertIn(raw, inputs.values())
            return route(program, task, run)

        result = research_loop.run_construction_research(self.root / 'text-route',
            research_run=self.root / 'first', max_rounds=1, launch=launch)
        self.assertEqual(result['status'], 'no_check_requested', result)
        self.assertEqual([p for p, _, _ in calls], ['proposal-check', 'lattice-proposal'])
        self.assertEqual({name: (self.root / 'first/lattice' / name).read_bytes() for name in before}, before)

    def test_binary_check_material_keeps_original_bytes_and_is_not_treated_as_text(self):
        session = self.worker.lattice_session
        payloads = [b"\xff\xfe not UTF-8", b"Not an original PDF header."]
        for filename, raw in zip(("source.html", "source.pdf"), payloads):
            retained = session.record_research("literature_fetch", {"status": "not_fetched"}, {filename: raw})
            self.record(self.worker, check_request={"question": "Original byte transport control.",
                "resources": [retained["files"][0]["resource"]]})
        calls, seen = [], []
        original_launch = self.research_launcher(calls)
        def launch(program, task, run):
            if program == "proposal-check":
                _, resources, _ = read_task(task, role="proposal_check")
                seen.extend(raw for name, raw in resources.items() if name.endswith(".bin"))
            return original_launch(program, task, run)
        result = research_loop.run_construction_research(self.root / "binary-route",
            research_run=self.root / "first", max_rounds=1, launch=launch)
        self.assertEqual(result["status"], "no_check_requested", result)
        self.assertEqual(seen, payloads)

    def test_requested_research_returns_all_outcomes_without_a_hamiltonian(self):
        self.worker.dispatch("lattice-proposal.write", {"name": "unselected.md", "text": "UNSELECTED_CONTEXT", "freeze": True})
        self.request(self.worker)
        self.request(self.worker, title="Another explicitly requested subject")
        before = dict(self.worker.lattice_session.resources)
        calls = []
        execute_role = self.research_launcher(calls)
        logs = []

        def execute(command, *, stdout, **kwargs):
            program = command[command.index("--program") + 1]
            task_flag = "--check-task" if program == "proposal-check" else "--lattice-task"
            task = Path(command[command.index(task_flag) + 1])
            run = Path(command[command.index("--run-root") + 1])
            logs.append(Path(stdout.name))
            stdout.write(run.name.encode())
            return SimpleNamespace(returncode=execute_role(program, task, run))

        with patch.object(research_loop.subprocess, "run", side_effect=execute):
            result = research_loop.run_construction_research(self.root / "route", research_run=self.root / "first",
                max_rounds=1, launch=research_loop.make_launcher(max_research_rounds=1))
        self.assertEqual(result["status"], "no_check_requested", result)
        self.assertEqual(result["rounds_completed"], 1)
        self.assertEqual([x[0] for x in calls], ["proposal-check", "proposal-check", "lattice-proposal"])
        self.assertEqual(len(set(logs)), 3)
        self.assertEqual([p.read_bytes() for p in logs], [run.name.encode() for _, _, run in calls])
        feedback = study_handoff.reopen_lattice_run(result["research_run"])
        self.assertEqual(feedback["revisions"], [])
        _, inputs, _ = read_task(Path(result["research_run"]) / "lattice/inputs")
        reports = [json.loads(raw) for name, raw in inputs.items() if name.startswith("construction-check-")]
        self.assertEqual(len(reports), 2)
        self.assertTrue(all([c["status"] for c in report["checks"]] == ["passed", "failed", "unsupported"] for report in reports))
        for name, raw in before.items():
            self.assertEqual((self.root / "first/lattice" / name).read_bytes(), raw)

    def test_changed_claim_uses_a_fresh_check_and_retains_the_first_report(self):
        initial = self.request(self.worker)
        calls = []
        result = research_loop.run_construction_research(self.root / "route", research_run=self.root / "first",
            max_rounds=2, launch=self.research_launcher(calls, revise=True))
        self.assertEqual(result["status"], "no_check_requested", result)
        self.assertEqual(result["rounds_completed"], 2)
        subjects = [json.loads((task / "subject.json").read_bytes())["principle_binding"] for program, task, _ in calls
                    if program == "proposal-check"]
        self.assertEqual(len(subjects), 2)
        self.assertNotEqual(subjects[0], subjects[1])
        final = Worker(self.root / "inspect", "lattice-proposal", Path(result["research_run"]) / "lattice/inputs")
        self.assertEqual(len(final.lattice_session.principles), 2)
        self.assertEqual(len(json.loads(final.lattice_session.resources["inputs/construction-feedback.json"])["required_responses"]), 1)
        self.assertTrue(all(p["required_feedback"] for p in final.lattice_session.principles))
        self.assertEqual(initial["scientific_assessment"], "not_independently_established")

    def test_research_allocation_and_missing_feedback_are_nonresults(self):
        self.request(self.worker)
        for name, rounds, kwargs, status in [
                ("zero", 0, {}, "research_round_limit_reached"),
                ("unanswered", 1, {"acknowledge": False}, "research_feedback_required"),
                ("unfinished", 1, {"failure": "proposal-check"}, "stage_incomplete")]:
            with self.subTest(name=name):
                calls = []
                result = research_loop.run_construction_research(self.root / name, research_run=self.root / "first",
                    max_rounds=rounds, launch=self.research_launcher(calls, **kwargs))
                self.assertEqual(result["status"], status, result)
                self.assertEqual(result["rounds_completed"], 0)
                self.assertEqual(len(result["pending_requests"]), 1)
                self.assertFalse(any(c[0] == "numerical-study" for c in calls))
                if not rounds:
                    self.assertEqual(calls, [])

    def test_unrequested_principles_do_not_create_automatic_check_work(self):
        self.record(self.worker)
        calls = []
        result = research_loop.run_construction_research(self.root / "route", research_run=self.root / "first",
            max_rounds=3, launch=self.research_launcher(calls))
        self.assertEqual(result["status"], "no_check_requested", result)
        self.assertEqual(calls, [])

    def decide(self, worker, decision="continue", **changes):
        params = {"decision": decision, "reason": "Choose the next research question from the retained evidence.",
                  "sources": ["inputs/brief.md"]}
        params.update(changes)
        record = worker.dispatch("lattice-proposal.research_decision", params)
        worker.checkpoint()
        return record

    def test_agent_continuation_reuses_exact_program_with_changed_inputs_and_keeps_failure(self):
        # This is an execution/transport control, not agent or physics evidence.
        code = """import json, os
from pathlib import Path
d = json.loads(Path('matrices.json').read_text())
a, b = d['a'], d['b']
c = [[sum(a[i][k]*b[k][j] - b[i][k]*a[k][j] for k in range(2))
      for j in range(2)] for i in range(2)]
Path(os.environ['RESEARCH_OUTPUT'], 'commutator.json').write_text(json.dumps(c))
"""
        retained = self.worker.dispatch("lattice-proposal.write", {"name": "method.txt", "text": code, "freeze": True})
        method = retained["retained"]["files"][0]
        self.worker.dispatch("lattice-proposal.write", {"name": "matrices.json", "text": "{}"})
        failed = self.worker.dispatch("lattice-proposal.calculate", {"code": method["resource"],
            "inputs": [{"name": "matrices.json", "resource": "drafts/matrices.json"}],
            "outputs": ["commutator.json"], "seconds": 5})
        self.assertEqual(failed["status"], "execution_failed")
        self.worker.dispatch("lattice-proposal.write", {"name": "method.txt", "text": "raise AssertionError('changed draft')"})
        initial = self.decide(self.worker, sources=[method["resource"], failed["resource"]],
                              reason="Repair the missing input; compare two new operator pairs with the retained program.")
        before = dict(self.worker.lattice_session.resources)
        calls, results = [], []

        def launch(program, task, run):
            self.assertEqual(program, "lattice-proposal")
            calls.append(run)
            worker = Worker(run, program, task)
            session = worker.lattice_session
            guide = worker.dispatch("lattice-proposal.describe", {})["construction_research"]["current_feedback"]
            self.assertEqual(guide["requests"], [])
            prior = json.loads(session.resources[guide["continuation"]["resource"]])
            self.assertEqual(prior["decision"], "continue")
            if len(calls) == 1:
                self.assertEqual(prior["reason"], initial["reason"])
                mapped = next(r for r in guide["continuation"]["sources"] if r["sha256"] == method["sha256"])
                self.assertEqual(session.resources[mapped["resource"]], code.encode())
                self.assertEqual(mapped["original_resource"], method["resource"])
            self.assertEqual(session.resources["inputs/brief.md"], before["inputs/brief.md"])
            self.assertIn(before[failed["resource"]], session.resources.values())
            self.assertEqual(session.principles, [])
            resource = construction_research.resolve(method, session.resources)
            a = [[0, 1], [1, 0]] if len(calls) == 1 else [[1, 0], [0, 1]]
            worker.dispatch("lattice-proposal.write", {"name": "matrices.json", "text": json_text({"a": a, "b": [[1, 0], [0, -1]]})})
            result = worker.dispatch("lattice-proposal.calculate", {"code": resource,
                "inputs": [{"name": "matrices.json", "resource": "drafts/matrices.json"}],
                "outputs": ["commutator.json"], "seconds": 5})
            self.assertEqual(result["status"], "completed", result)
            self.assertEqual(result["code_binding"], binding(code.encode()))
            output = next(r for r in result["files"] if r["resource"].endswith("/output-commutator.json"))
            results.append(json.loads(session.resources[output["resource"]]))
            self.decide(worker, "continue" if len(calls) == 1 else "complete_episode", sources=[result["resource"]])
            worker.checkpoint()
            return 0

        result = research_loop.run_construction_research(self.root / "autonomous", research_run=self.root / "first",
            max_rounds=3, launch=launch)
        self.assertEqual(result["status"], "research_episode_completed", result)
        self.assertEqual(result["rounds_completed"], 2)
        self.assertEqual(results, [[[0, -2], [2, 0]], [[0, 0], [0, 0]]])
        final = study_handoff.reopen_lattice_run(result["research_run"])
        self.assertEqual(final["responses"], [])
        self.assertEqual(final["revisions"], [])
        self.assertEqual({name: (self.root / "first/lattice" / name).read_bytes() for name in before}, before)

    def test_explicit_research_stop_allocation_and_launch_failure_keep_intent(self):
        self.request(self.worker)
        self.decide(self.worker)
        calls = []
        result = research_loop.run_construction_research(self.root / "zero-research", research_run=self.root / "first",
            max_rounds=0, launch=self.research_launcher(calls))
        self.assertEqual(result["status"], "research_round_limit_reached")
        self.assertEqual(result["research_decision"]["decision"], "continue")
        self.assertEqual(len(result["pending_requests"]), 1)
        self.assertEqual(calls, [])
        # Pausing preserves a pending optional question without launching it.
        self.decide(self.worker, "pause")
        paused = research_loop.run_construction_research(self.root / "paused-research", research_run=self.root / "first",
            max_rounds=2, launch=self.research_launcher(calls))
        self.assertEqual(paused["status"], "research_paused")
        self.assertEqual(len(paused["pending_requests"]), 1)
        self.assertEqual(calls, [])
        fresh = Worker(self.root / "only-intent", "lattice-proposal", self.task)
        self.decide(fresh)
        failed = research_loop.run_construction_research(self.root / "failed-continuation", research_run=self.root / "only-intent",
            max_rounds=3, launch=self.research_launcher(calls, failure="lattice-proposal"))
        self.assertEqual(failed["status"], "stage_incomplete")
        self.assertEqual(failed["rounds_completed"], 0)
        self.assertEqual(failed["research_decision"]["decision"], "continue")
        self.assertEqual([p for p, _, _ in calls], ["lattice-proposal"])

    def test_research_decisions_bind_sources_and_cannot_override_a_selected_model_route(self):
        for changes in [{"reason": " "}, {"sources": []}, {"sources": ["drafts/missing.md"]},
                        {"sources": ["../missing.json"]}, {"decision": "accept_category"}]:
            with self.subTest(changes=changes), self.assertRaises(WorkerRefused):
                self.decide(self.worker, **changes)
        chosen = self.decide(self.worker)
        self.worker.dispatch("lattice-proposal.write", {"name": "model.json", "text": "{}"})
        self.worker.dispatch("lattice-proposal.write", {"name": "source.md", "text": "Invalid transport control"})
        model = self.worker.dispatch("lattice-proposal.propose", {"model": "model.json", "source": "source.md", "assembly_notes": ["Control"]})
        self.worker.dispatch("lattice-proposal.respond", {"revision": model["revision"], "decision": "stop", "stop_kind": "pause",
            "reason": "Pause the explicitly selected invalid control", "feedback_resources": ["revisions/r0001/record.json"]})
        with self.assertRaisesRegex(WorkerRefused, "candidate route"):
            self.decide(self.worker)
        self.worker.checkpoint()
        calls = []
        result = research_loop.run_construction_research(self.root / "selected-control", research_run=self.root / "first",
            max_rounds=3, launch=self.research_launcher(calls))
        self.assertEqual(result["status"], "candidate_response")
        self.assertEqual(calls, [])
        self.assertEqual(result["research_decision"]["reason"], chosen["reason"])

    def test_changed_bound_request_material_is_refused_before_launch(self):
        requested = self.request(self.worker)
        path = self.root / "first/lattice" / requested["files"][0]["resource"]
        path.write_bytes(path.read_bytes() + b"Changed after freezing")
        calls = []
        result = research_loop.run_construction_research(self.root / "route", research_run=self.root / "first",
            max_rounds=1, launch=self.research_launcher(calls))
        self.assertEqual(result["status"], "stage_incomplete", result)
        self.assertEqual(calls, [])

    def test_cited_responses_keep_models_failed_predecessors_and_feedback(self):
        w = self.worker
        w.dispatch("lattice-proposal.write", {"name": "source.md", "text": "Transport fixture formula.\n"})
        w.dispatch("lattice-proposal.write", {"name": "model.json", "text": "{}"})
        bad = w.dispatch("lattice-proposal.propose", {"model": "model.json", "source": "source.md",
                                                     "assembly_notes": ["Invalid transport control."]})
        response = w.dispatch("lattice-proposal.respond", {"revision": bad["revision"], "decision": "revise",
            "reason": "Retain the invalid definition before correction.",
            "feedback_resources": ["revisions/r0001/record.json"]})
        example = Path(__file__).resolve().parents[3] / "harness/contracts/examples/lattice-v2/square-fermion.json"
        w.dispatch("lattice-proposal.write", {"name": "model.json", "text": example.read_text()})
        good = w.dispatch("lattice-proposal.propose", {"model": "model.json", "source": "source.md",
            "assembly_notes": ["Valid transport control, not a phase claim."],
            "predecessor": bad["revision"], "change_reason": "Correct the definition."})
        self.assertEqual(good["status"], "definition_valid_proposal")
        continued = w.dispatch("lattice-proposal.respond", {"revision": good["revision"], "decision": "continue",
            "reason": "Further checks are needed.", "feedback_resources": ["revisions/r0002/record.json"]})
        selected = self.record(w, sources=[continued["resource"], response["resource"]])
        before = dict(w.lattice_session.resources)
        # A later model and note must not leak backward into the selected history.
        w.dispatch("lattice-proposal.write", {"name": "source.md", "text": "Unrelated later formula.\n"})
        w.dispatch("lattice-proposal.propose", {"model": "model.json", "source": "source.md",
                                               "assembly_notes": ["Later work."]})
        later = self.record(w, title="Unrelated later principle")
        imported = Worker(self.root / "second", "lattice-proposal", self.handoff(selected))
        values = list(imported.lattice_session.resources.values())
        for key, raw in before.items():
            if key.startswith("responses/") or key in {
                    "revisions/" + revision + "/" + name for revision in ("r0001", "r0002")
                    for name in ("record.json", "model.json", "source.md")}:
                self.assertIn(raw, values, key)
                self.assertEqual((self.root / "first/lattice" / key).read_bytes(), raw)
        self.assertNotIn(b"Unrelated later formula.\n", values)
        self.assertNotIn(w.lattice_session.resources[later["resource"]], values)
        self.assertEqual(imported.lattice_session.ledger["revisions"], [])
        self.assertEqual(imported.lattice_session.ledger["responses"], [])
        with self.assertRaises(WorkerRefused):
            imported.dispatch("numerical-study.describe", {})
        complete = self.root / "all-including-models"
        prepare_construction_task(complete, base_task=self.task, research_run=self.root / "first")
        all_worker = Worker(self.root / "all-models-run", "lattice-proposal", complete)
        all_values = list(all_worker.lattice_session.resources.values())
        self.assertIn(b"Unrelated later formula.\n", all_values)
        self.assertIn(w.lattice_session.resources[later["resource"]], all_values)
        self.assertIn(w.lattice_session.resources["revisions/r0003/record.json"], all_values)
        self.assertEqual(all_worker.lattice_session.ledger["revisions"], [])

    def test_cited_response_reopens_its_uncited_subject_and_rejects_tampering(self):
        w = self.worker
        for name, text in (("model.json", "{}"), ("source.md", "Original formula.\n")):
            w.dispatch("lattice-proposal.write", {"name": name, "text": text})
        w.dispatch("lattice-proposal.propose", {"model": "model.json", "source": "source.md",
                                               "assembly_notes": ["Invalid transport control."]})
        response = w.dispatch("lattice-proposal.respond", {"revision": "r0001", "decision": "stop",
            "stop_kind": "complete_episode",
            "reason": "Stop the fixture, without a physical refutation.",
            "feedback_resources": ["revisions/r0001/record.json"]})
        selected = self.record(w, sources=[response["resource"]])
        for ordinal, name in enumerate(("revisions/r0001/source.md", response["resource"])):
            path = self.root / "first/lattice" / name
            original = path.read_bytes()
            path.write_bytes(original + b" ")
            with self.assertRaisesRegex(ValueError, "Changed research artifact"):
                self.handoff(selected, name="changed%d" % ordinal)
            path.write_bytes(original)
        ledger_path = self.root / "first/worker/ledger.json"
        ledger = json.loads(ledger_path.read_bytes())
        ledger["lattice_proposal"]["responses"][0]["decision"] = "continue"
        ledger_path.write_text(json_text(ledger))
        with self.assertRaisesRegex(ValueError, "response differs from its ledger"):
            self.handoff(selected, name="changed-ledger")

    def test_stale_check_cannot_be_used_for_a_new_version(self):
        initial = self.record(self.worker)
        second = Worker(self.root / "second", "lattice-proposal", self.handoff(initial, [self.check(initial)]))
        parent = second.lattice_session.principles[0]
        feedback = [{"resource": parent["required_feedback"][0], "response": "Withdraw this argument; no phase refutation."}]
        revised = self.record(second, predecessor=parent["resource"], decision="withdraw", feedback=feedback)
        with self.assertRaisesRegex(WorkerRefused, "exact subject"):
            self.record(second, predecessor=revised["resource"], decision="retain", feedback=feedback)

    def test_wrong_subject_and_phase_verdict_are_refused_before_handoff(self):
        initial = self.record(self.worker)
        for i, changed in enumerate(({"subject": {"principle_binding": binding(b"other version")}},
                                     {"phase_assessment": "realizes_target"})):
            with self.subTest(changed=changed), self.assertRaisesRegex(ValueError, "exact subject"):
                self.handoff(initial, [self.check(initial, **changed)], name="bad%d" % i)

    def test_changed_dependency_is_not_hidden_by_the_top_record(self):
        initial = self.record(self.worker)
        path = self.root / "first/lattice" / initial["files"][0]["resource"]
        path.write_text("Replaced derivation after recording.")
        with self.assertRaisesRegex(ValueError, "Changed research artifact"):
            self.handoff(initial)

    def test_changed_import_and_missing_predecessor_are_refused(self):
        initial = self.record(self.worker)
        task = self.handoff(initial)
        index = json.loads((task / "construction-history.json").read_text())
        path = task / index["principle"]["resource"].removeprefix("inputs/")
        path.write_text("{}")
        with self.assertRaisesRegex(ValueError, "bytes changed"):
            Worker(self.root / "bad", "lattice-proposal", task)
        with self.assertRaises(WorkerRefused):
            self.record(self.worker, decision="revise")
        with self.assertRaises(WorkerRefused):
            self.record(self.worker, decision="revise", predecessor="inputs/brief.md")

    def test_duplicate_claims_and_source_drafts_are_refused(self):
        claim = {"id": "same", "statement": "x", "assumptions": [], "scope": "fixture"}
        with self.assertRaisesRegex(WorkerRefused, "distinct"):
            self.record(self.worker, claims=[claim, deepcopy(claim)])
        with self.assertRaises(WorkerRefused):
            self.record(self.worker, sources=["drafts/principle.md"])

    def test_import_cannot_hide_a_check_or_offer_a_checkless_duplicate(self):
        initial = self.record(self.worker)
        task = self.handoff(initial, [self.check(initial)])
        manifest, inputs, _ = read_task(task)
        for mutation in ("omit", "duplicate"):
            files = {e["name"]: (e["kind"], inputs[e["name"]]) for e in manifest["files"]}
            index = json.loads(inputs["construction-history.json"])
            index["required_feedback"] = []
            name = "construction-history.json" if mutation == "omit" else "duplicate.json"
            files[name] = ("construction_history", json_text(index).encode())
            output = self.root / mutation
            freeze_task(output, role="lattice_proposer", files=files)
            with self.subTest(mutation=mutation), self.assertRaises(ValueError):
                Worker(self.root / (mutation + "-run"), "lattice-proposal", output)

    def test_multiple_selections_keep_checks_search_and_reuse_separate(self):
        first = self.record(self.worker, title="Isolated mediator elimination",
                            claims=[{"id": "c1", "statement": "Eliminate a mediator",
                                     "assumptions": ["Large separation"], "scope": "Isolated cluster"}])
        first_task = self.handoff(first, [self.check(first)])
        original = {p.name: p.read_bytes() for p in first_task.iterdir()}
        second = self.record(self.worker, title="Closed strings",
                             claims=[{"id": "c2", "statement": "Disjoint support",
                                      "assumptions": [], "scope": "Finite operators only"}])
        combined = self.root / "combined"
        prepare_construction_task(combined, base_task=first_task, research_run=self.root / "first",
                                  principle=second["resource"], checks=[self.check(second)])
        worker = Worker(self.root / "combined-run", "lattice-proposal", combined)
        for name, raw in original.items():
            if name != "inputs.json":
                self.assertEqual((combined / name).read_bytes(), raw)
        catalogue = worker.dispatch("lattice-proposal.recall", {"count": 1})
        self.assertEqual((catalogue["total_principles"], catalogue["total_matches"], catalogue["next_offset"]), (2, 2, 1))
        tail = worker.dispatch("lattice-proposal.recall", {"offset": 1, "count": 1})
        self.assertIsNone(tail["next_offset"])
        self.assertEqual(tail["matches"][0]["title"], "Closed strings")
        found = worker.dispatch("lattice-proposal.recall", {"query": "MEDIATOR counterexample"})
        self.assertEqual(found["total_matches"], 1)
        parent = found["matches"][0]
        read = worker.dispatch("lattice-proposal.read", {"resource": parent["resource"], "characters": 40})
        view = read["construction_principle"]
        self.assertEqual(view["sha256"], parent["sha256"])
        selected = worker.dispatch("lattice-proposal.read", {
            "resource": parent["resource"], "json_paths": [["claims"], ["feedback"]], "characters": 40})
        self.assertEqual(selected["construction_principle"], view)
        self.assertEqual([p["json_path"] for p in selected["selections"]], [["claims"], ["feedback"]])
        for dependency in view["dependencies"]:
            self.assertEqual(binding(worker.lattice_session.resources[dependency["resource"]])["sha256"],
                             dependency["sha256"])
        tail_read = worker.dispatch("lattice-proposal.read", {"resource": parent["resource"], "offset": read["next_offset"]})
        self.assertNotIn("construction_principle", tail_read)
        check = parent["required_feedback"][0]
        self.assertIn(check, [r["resource"] for r in parent["matched_resources"]])
        self.assertEqual(json.loads(worker.lattice_session.resources[check])["checks"][0]["status"], "failed")
        with self.assertRaisesRegex(WorkerRefused, "every required"):
            self.record(worker, predecessor=parent["resource"], decision="reuse")
        reused = self.record(worker, predecessor=parent["resource"], decision="reuse",
                             sources=[tail["matches"][0]["resource"]], feedback=[
                                 {"resource": check, "response": "The counterexample restricts applicability."}])
        self.assertEqual(reused["predecessor"]["sha256"], parent["sha256"])
        self.assertEqual(reused["sources"][0]["sha256"], tail["matches"][0]["sha256"])
        self.assertEqual(worker.lattice_session.ledger["revisions"], [])
        self.assertEqual({p.name: p.read_bytes() for p in first_task.iterdir()}, original)
        with self.assertRaises(WorkerRefused):
            worker.dispatch("numerical-study.describe", {})

    def test_appending_cannot_duplicate_a_checked_version_or_hide_corruption(self):
        first = self.record(self.worker)
        task = self.handoff(first, [self.check(first)])
        output = self.root / "duplicate-append"
        with self.assertRaisesRegex(ValueError, "once with all required"):
            prepare_construction_task(output, base_task=task, research_run=self.root / "first",
                                      principle=first["resource"])
        self.assertFalse(output.exists())
        (task / "construction-check-0001.json").write_text("{}")
        with self.assertRaisesRegex(ValueError, "bytes changed"):
            prepare_construction_task(output, base_task=task, research_run=self.root / "first",
                                      principle=first["resource"])

    def test_whole_run_retains_every_version_and_merges_exact_checks(self):
        initial = self.record(self.worker, title="An initial mediator claim")
        checked = self.handoff(initial, [self.check(initial)])
        withdrawal = self.record(self.worker, title="Withdraw the mediator claim",
                                 predecessor=initial["resource"], decision="withdraw",
                                 reason="A counterexample defeats this claim, not every model.")
        frozen = {p.name: p.read_bytes() for p in checked.iterdir()}
        output = self.root / "all-task"
        prepare_construction_task(output, base_task=checked, research_run=self.root / "first",
                                  checks=[self.check(withdrawal)])
        worker = Worker(self.root / "all-run", "lattice-proposal", output)
        all_versions = worker.dispatch("lattice-proposal.recall", {})["matches"]
        self.assertEqual([p["decision"] for p in all_versions], ["propose", "withdraw"])
        self.assertEqual([len(p["required_feedback"]) for p in all_versions], [1, 1])
        self.assertEqual({p.name: p.read_bytes() for p in checked.iterdir()}, frozen)
        repeated = self.root / "all-again"
        prepare_construction_task(repeated, base_task=output, research_run=self.root / "first",
                                  checks=[self.check(withdrawal)])
        again = Worker(self.root / "again-run", "lattice-proposal", repeated)
        self.assertEqual(again.dispatch("lattice-proposal.recall", {})["matches"], all_versions)
        self.assertEqual(sum(e["kind"] == "construction_check" for e in again.lattice_session.manifest["files"]), 2)
        for parent in all_versions:
            with self.assertRaisesRegex(WorkerRefused, "every required"):
                self.record(worker, predecessor=parent["resource"], decision="reuse")

    def test_whole_run_exposes_indexed_ancestors_with_original_feedback(self):
        initial = self.record(self.worker)
        second = Worker(self.root / "second", "lattice-proposal", self.handoff(initial, [self.check(initial)]))
        parent = second.lattice_session.principles[0]
        revised = self.record(second, predecessor=parent["resource"], decision="revise",
                              feedback=[{"resource": parent["required_feedback"][0], "response": "Retain the failed case."}])
        output = self.root / "whole-second"
        prepare_construction_task(output, base_task=self.base("new-target", "different target"),
                                  research_run=self.root / "second")
        worker = Worker(self.root / "whole-second-run", "lattice-proposal", output)
        versions = worker.dispatch("lattice-proposal.recall", {})["matches"]
        self.assertEqual([p["decision"] for p in versions], ["propose", "revise"])
        self.assertEqual([len(p["required_feedback"]) for p in versions], [1, 0])
        self.assertEqual(versions[1]["sha256"], binding(second.lattice_session.resources[revised["resource"]])["sha256"])
        check = versions[0]["required_feedback"][0]
        self.assertEqual(json.loads(worker.lattice_session.resources[check])["checks"][0]["status"], "failed")
        self.assertEqual(worker.lattice_session.ledger["revisions"], [])
        with self.assertRaises(WorkerRefused):
            worker.dispatch("numerical-study.describe", {})

    def test_whole_run_refuses_unrelated_check_and_corrupted_tail_before_writing(self):
        initial = self.record(self.worker)
        path = self.check(initial, subject={"principle_binding": binding(b"another subject")})
        output = self.root / "wrong-whole"
        with self.assertRaisesRegex(ValueError, "exact subject"):
            prepare_construction_task(output, base_task=self.task, research_run=self.root / "first", checks=[path])
        self.assertFalse(output.exists())
        path.write_text("[]")
        with self.assertRaisesRegex(ValueError, "exact subject"):
            prepare_construction_task(output, base_task=self.task, research_run=self.root / "first", checks=[path])
        self.assertFalse(output.exists())
        later = self.record(self.worker, title="A later independent idea")
        (self.root / "first/lattice" / later["files"][0]["resource"]).write_text("Changed later evidence.")
        with self.assertRaisesRegex(ValueError, "Changed research artifact"):
            prepare_construction_task(output, base_task=self.task, research_run=self.root / "first")
        self.assertFalse(output.exists())

    def test_whole_run_retains_a_stop_without_inventing_a_principle(self):
        note = self.worker.dispatch("lattice-proposal.write", {
            "name": "stop.md", "text": "This mechanism remains unresolved; retain the failed attempt.", "freeze": True})
        self.worker.checkpoint()
        output = self.root / "stop-task"
        prepare_construction_task(output, base_task=self.task, research_run=self.root / "first")
        worker = Worker(self.root / "stop-run", "lattice-proposal", output)
        self.assertEqual(worker.dispatch("lattice-proposal.recall", {})["total_principles"], 0)
        self.assertTrue(any(b"retain the failed attempt" in raw for raw in worker.lattice_session.resources.values()))
        original = self.worker.lattice_session.resources[note["retained"]["resource"]]
        self.assertIn(original, worker.lattice_session.resources.values())

    def test_recall_keeps_withdrawals_and_does_not_search_unrelated_context(self):
        initial = self.record(self.worker, title="A questioned construction")
        withdrawal = self.record(self.worker, predecessor=initial["resource"], decision="withdraw",
                                 reason="Counterexample invalidates the unrestricted claim.")
        result = self.worker.dispatch("lattice-proposal.recall", {"query": "INVALIDATES"})
        self.assertEqual([p["resource"] for p in result["matches"]], [withdrawal["resource"]])
        self.assertEqual(result["matches"][0]["decision"], "withdraw")
        # This term occurs only in the input category, not in retained claims or notes.
        empty = self.worker.dispatch("lattice-proposal.recall", {"query": "verified category"})
        self.assertEqual(empty["total_matches"], 0)
        for params in ({"offset": 3}, {"count": 21}, {"count": 0}):
            with self.subTest(params=params), self.assertRaises(WorkerRefused):
                self.worker.dispatch("lattice-proposal.recall", params)

    def test_research_lookup_keeps_first_exact_match_and_rechecks_changed_bytes(self):
        initial = self.record(self.worker)
        original = self.worker.lattice_session.resources
        note = initial["files"][0]["resource"]
        resources = {"renamed-note.md": original[note], **original}
        selected = initial["resource"]
        current = construction_research.view(selected, resources)
        for ref in current["dependencies"]:
            self.assertEqual(ref["resource"], construction_research.resolve(ref, resources))
        self.assertEqual(current["dependencies"][0]["resource"], "renamed-note.md")
        found = construction_research.recall([current], resources, "scoped conjecture")
        self.assertEqual(found[0]["matched_resources"][0]["resource"], "renamed-note.md")

        # A later call must read today's payloads, including renamed aliases.
        resources["renamed-note.md"] = b"Different bytes"
        self.assertEqual(construction_research.view(selected, resources)["dependencies"][0]["resource"], note)
        resources[note] = b"Also changed"
        for call in (lambda: construction_research.view(selected, resources),
                     lambda: construction_research.recall([current], resources, "scoped")):
            with self.assertRaisesRegex(ValueError, "Missing or changed"):
                call()

        resources = dict(original)
        record = json.loads(resources[selected])
        record["files"][0]["byte_count"] += 1
        resources[selected] = json_text(record).encode()
        with self.assertRaisesRegex(ValueError, "Missing or changed"):
            construction_research.view(selected, resources)

    def test_resource_catalogue_pages_preserve_every_identifier_in_order(self):
        self.record(self.worker)
        resources = list(self.worker.lattice_session.resources)
        found, offset = [], 0
        while offset is not None:
            page = self.worker.dispatch("lattice-proposal.describe", {"offset": offset, "count": 2})
            self.assertEqual(page["total_resources"], len(resources))
            self.assertEqual(page["construction_research"]["total_principles"], 1)
            found.extend(item["resource"] for item in page["resources"])
            offset = page["next_offset"]
        self.assertEqual(found, resources)
        end = self.worker.dispatch("lattice-proposal.describe", {"offset": len(resources)})
        self.assertEqual(end["resources"], [])
        self.assertIsNone(end["next_offset"])
        for params in ({"offset": len(resources) + 1}, {"count": 51}, {"count": 0}):
            with self.subTest(params=params), self.assertRaises(WorkerRefused):
                self.worker.dispatch("lattice-proposal.describe", params)

    def test_collection_program_lookup_keeps_failures_and_executes_changed_inputs(self):
        code = ("import json, os\nfrom pathlib import Path\n"
                "x=json.loads(Path('matrices.json').read_text()); a,b=x['a'],x['b']\n"
                "def mul(a,b):\n return [[sum(x*y for x,y in zip(row,col)) for col in zip(*b)] for row in a]\n"
                "ab,ba=mul(a,b),mul(b,a)\n"
                "result=[[x-y for x,y in zip(u,v)] for u,v in zip(ab,ba)]\n"
                "Path(os.environ['RESEARCH_OUTPUT'],'result.json').write_text(json.dumps(result))\n")
        def calculate(worker, program, matrices):
            worker.dispatch('lattice-proposal.write', {'name':'matrices.json', 'text':json_text(matrices)})
            return worker.dispatch('lattice-proposal.calculate', {'code':program,
                'inputs':[{'name':'matrices.json','resource':'drafts/matrices.json'}], 'outputs':['result.json']})
        self.worker.dispatch('lattice-proposal.write', {'name':'commutator.txt','text':code})
        first = calculate(self.worker, 'commutator.txt', {'a':[[1,0],[0,-1]],'b':[[2,0],[0,3]]})
        output = next(ref['resource'] for ref in first['files'] if ref['resource'].endswith('output-result.json'))
        self.assertEqual(json.loads(self.worker.lattice_session.resources[output]), [[0,0],[0,0]])
        principle = self.record(self.worker, sources=[first['resource']])
        self.worker.dispatch('lattice-proposal.research_decision', {'decision':'pause', 'reason':'Keep the method and its scope.',
            'sources':[principle['resource']]})
        self.worker.checkpoint()
        original = {p:p.read_bytes() for p in (self.root/'first').rglob('*') if p.is_file()}
        second = Worker(self.root/'second', 'lattice-proposal', self.handoff(principle, [self.check(principle)]))
        found = second.dispatch('lattice-proposal.recall', {'kind':'programs','query':'commutator'})
        # The code names no method label; search exact code/claims rather than
        # treating a filename as a scientific classifier.
        self.assertEqual(found['total_matches'], 0)
        found = second.dispatch('lattice-proposal.recall', {'kind':'programs','query':'mul'})
        self.assertEqual(found['total_matches'], 1)
        program = found['matches'][0]
        check_ref = program['principles'][0]['checks'][0]
        self.assertEqual(set(check_ref), {'resource', 'sha256', 'byte_count'})
        checked = second.dispatch('lattice-proposal.read',
            {'resource':check_ref['resource'], 'json_path':['checks']})
        self.assertEqual(json.loads(checked['text']), json.loads((self.root/'check.json').read_text())['checks'])
        # A term found only in the check remains searchable, without copying its
        # result into every index entry or losing its original scope on read.
        by_check = second.dispatch('lattice-proposal.recall', {'kind':'programs','query':'counterexample'})
        self.assertEqual(by_check['matches'][0]['code'], program['code'])
        self.assertNotIn('claims', program['principles'][0])
        changed = calculate(second, program['code']['resource'], {'a':[[0,1],[1,0]],'b':[[1,0],[0,-1]]})
        output = next(ref['resource'] for ref in changed['files'] if ref['resource'].endswith('output-result.json'))
        self.assertEqual(json.loads(second.lattice_session.resources[output]), [[0,-2],[2,0]])
        failed = calculate(second, program['code']['resource'], {'a':[[1]]})
        self.assertNotEqual(failed['status'], changed['status'])
        second.dispatch('lattice-proposal.research_decision', {'decision':'pause', 'reason':'Retain changed-input and malformed-input outcomes.',
            'sources':[changed['resource'],failed['resource']]})
        second.checkpoint()
        destination = self.root/'collection'
        construction_research.prepare_research_collection(destination, base_task=self.base('collection', target='changed input'),
            research_runs=[self.root/'first',self.root/'second'])
        third = Worker(self.root/'third', 'lattice-proposal', destination)
        result = third.dispatch('lattice-proposal.recall', {'kind':'programs','query':'mul'})
        self.assertEqual(result['total_matches'], 1)
        self.assertEqual(len(result['matches'][0]['attempts']), 3)
        self.assertEqual(result['matches'][0]['code']['sha256'], program['code']['sha256'])
        check_ref = result['matches'][0]['principles'][0]['checks'][0]
        checked = third.dispatch('lattice-proposal.read',
            {'resource':check_ref['resource'], 'json_path':['checks']})
        self.assertEqual(json.loads(checked['text']), json.loads((self.root/'check.json').read_text())['checks'])
        self.assertEqual({p:p.read_bytes() for p in original}, original)
        with self.assertRaises(ValueError):
            construction_research.prepare_research_collection(self.root/'duplicate', base_task=self.task,
                research_runs=[self.root/'first',self.root/'first'])

    def test_original_pdf_and_extracted_text_survive_research_reuse(self):
        raw = b"%PDF-1.7\n\xff\x00 transport fixture, not a parsed or fetched paper"
        material = self.worker.lattice_session.record_research("literature_fetch",
            {"status": "transport_fixture_not_fetched"}, {"article.pdf": raw, "text.txt": b"Extracted text fixture."})
        initial = self.record(self.worker, sources=[ref["resource"] for ref in material["files"]])
        task = self.handoff(initial)
        second = Worker(self.root / "second", "lattice-proposal", task)
        pdf = next(d["resource"] for d in second.lattice_session.principles[0]["dependencies"]
                   if d["original_resource"].endswith(".pdf"))
        self.assertEqual(second.lattice_session.resources[pdf], raw)
        with self.assertRaisesRegex(WorkerRefused, "pdf_page"):
            second.dispatch("lattice-proposal.read", {"resource": pdf})
        with self.assertRaises(ValueError):
            freeze_task(self.root / "binary-check", role="lattice_proposer",
                        files={"check.pdf": ("construction_check", raw)})
        with self.assertRaises(WorkerRefused):
            second.dispatch("lattice-proposal.write", {"name": "invented.pdf", "text": "not an original source"})


if __name__ == "__main__":
    unittest.main()
