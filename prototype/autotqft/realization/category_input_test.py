"""Real retained-category controls for the proposal-facing consumer boundary."""

from __future__ import annotations

from autotqft.realization import legacy_study_test_support

from autotqft.lattice.materials_test import fixture_tree, fixture_file, inline_fixture
from autotqft.lattice.materials import data
from autotqft.search import execution as EXECUTION
from autotqft.identity import spine as FUSION

import contextlib
import copy
import hashlib
import io
from itertools import permutations, product
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from autotqft.evidence import exact_json, reference, construction
from autotqft.completion import contract as completion_contract, representations
from autotqft.realization import category_input, lattice_task, tqft_interpretation, research_loop
from autotqft.verification import tqft as TQFT
from autotqft.search import braided_ty, pointed_quadratic
from autotqft.search.pointed_quadratic import BICHARACTER as pointed_bicharacter
from autotqft.search.representation import DIHEDRAL
from autotqft.verification import scalar_spec
from autotqft.evidence import category as CATEGORY_PROOF, category_record as RECORD
from autotqft.backends.category_execution import verify_record


class CategoryRecordConsumerTest(unittest.TestCase):
    """The successor's real public/task path, not a receipt-shaped adapter."""

    def setUp(self):
        from autotqft.backends.category_execution import verify_record
        from autotqft.evidence import category_record, construction

        temporary = tempfile.TemporaryDirectory(prefix="autotqft-record-consumer-")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.archive = self.root / "proof"
        self.archive.mkdir()
        self.spec = pointed_bicharacter.construct(pointed_bicharacter.all_parameters()[0])["body"]["spec"]
        self.record = verify_record(exact_json.canonical_bytes(self.spec), braided=True)
        self.assertEqual(self.record.outcome, "PROVED", self.record.body["checks"])
        category_record.retain(self.record, self.archive / category_record.FILE)
        self.subject = CATEGORY_PROOF.read(self.archive)["complete_presentation_reference"]
        self.information = {"research_note": "Untrusted construction annotation e\u0301."}
        self.context = construction.retain(self.archive, self.subject, self.information)

    def test_actual_task_worker_and_proposal_use_original_record(self):
        IndependentProofContextTest.test_original_context_reaches_task_worker_and_candidate(self)

    def test_compact_view_and_every_advertised_original_member(self):
        view, artifacts = category_input.read_category_input(self.archive)
        self.assertEqual(view["retained_result"], {
            "format": "exact-category-record@1", "scope": "NFR", "outcome": "PROVED"})
        self.assertNotIn("execution", CATEGORY_PROOF.read(self.archive))
        self.assertNotIn("receipt", CATEGORY_PROOF.read(self.archive))
        self.assertIn("verification_record", view["retained_members"])
        refs = list(view["retained_members"].values())
        refs += refs[:1]
        self.assertEqual(category_input.read_category_artifacts(self.archive, refs),
                         [artifacts[ref["artifact_id"]] for ref in refs])
        proof = view["retained_members"]["verification_record"]
        self.assertEqual(artifacts[proof["artifact_id"]], self.record.raw)
        self.assertIn("exact-category-record@1", category_input.render_category_input(view))

    def test_cold_product_and_public_view_exclude_predecessors(self):
        original = {p.name: p.read_bytes() for p in self.archive.iterdir()}
        program = r'''
import importlib.abc, subprocess, sys
blocked = ("autotqft.search", "autotqft.completion", "autotqft.dshworker",
    "autotqft.evidence.finite_symmetry", "autotqft.verification.closed_object",
    "autotqft.verification.receipt", "autotqft.verification.local_batch")
if sys.argv[2] == "product":
    blocked += ("autotqft.verification", "autotqft.backends")
class Excluded(importlib.abc.MetaPathFinder):
    def find_spec(self, name, path=None, target=None):
        if any(name == p or name.startswith(p + ".") for p in blocked):
            raise AssertionError("predecessor dependency: " + name)
sys.meta_path.insert(0, Excluded())
def forbidden(*args, **kwargs):
    raise AssertionError("cold read launched a process")
subprocess.Popen = forbidden
if sys.argv[2] == "product":
    from autotqft.evidence.category import read
    assert read(sys.argv[1])["record"].outcome == "PROVED"
else:
    from autotqft.realization.category_input import export_category_input
    assert export_category_input(sys.argv[1])["presentation_summary"]["completeness"] == "complete_N_F_R"
'''
        for phase in ("product", "public"):
            process = subprocess.run([sys.executable, "-B", "-c", program, str(self.archive), phase],
                capture_output=True, text=True, timeout=30)
            self.assertEqual(process.returncode, 0, process.stderr)
        self.assertEqual(original, {p.name: p.read_bytes() for p in self.archive.iterdir()})

    def test_inventory_selection_and_stacking_use_new_product(self):
        from autotqft.realization.legacy_study_test_support import Worker
        from autotqft.realization import operator_program
        from autotqft.search.programs import retained

        identity = CATEGORY_PROOF.read(self.archive)["result_reference"]["artifact_id"]
        with patch.dict(os.environ, {"AUTOTQFT_RETAINED_ROOTS": str(self.root)}), \
                patch.object(subprocess, "Popen", side_effect=AssertionError("read recomputed mathematics")):
            worker = SimpleNamespace(run_root=None)
            selected, = retained.retained_roots(worker, result_ids={identity},
                include_mathematical_inputs=True, include_proof=True)
            self.assertEqual(selected["proof"]["record"].raw, self.record.raw)
            self.assertNotIn("execution", selected)
            self.assertEqual(selected["spec"], self.spec)
            self.assertEqual(operator_program.scan([self.root])[0]["result_id"], identity)
            stack = Worker(self.root / "stack", "stacking")
            self.addCleanup(stack.close)
            self.assertTrue(stack.dispatch("stacking.list_subcategories", {"parent_id": identity})["subcategories"])

    def test_parent_proof_survives_public_read_and_tampering_does_not_fall_back(self):
        from autotqft.backends.category_execution import verify_record
        from autotqft.evidence import category_record

        parent = verify_record(exact_json.canonical_bytes(dict(self.spec, R={})), braided=False)
        child = verify_record(exact_json.canonical_bytes(self.spec), braided=True, fusion_parent=parent)
        root = self.root / "child"
        root.mkdir()
        path = root / category_record.FILE
        category_record.retain(child, path)
        with patch.object(subprocess, "Popen", side_effect=AssertionError("reader reverified parent")):
            inspected = CATEGORY_PROOF.read(root)
            self.assertEqual(inspected["record"].body["fusion_parent"], parent.raw.decode())
            self.assertEqual(category_input.export_category_input(root)["presentation_summary"]["completeness"], "complete_N_F_R")
        (root / "RECEIPT.json").write_bytes(b'{"not":"the selected proof"}')
        damaged = json.loads(child.raw)
        damaged["body"]["fusion_parent"] = None
        path.write_text(json.dumps(damaged))
        with patch.dict(sys.modules, {"autotqft.verification.closed_object": None}), \
                self.assertRaises(ValueError):
            CATEGORY_PROOF.read(root)

    def test_negative_and_operational_records_do_not_become_category_inputs(self):
        from autotqft.backends.category_execution import verify_record
        from autotqft.evidence import category_record
        from autotqft.verification.category_test import matrix_c2

        wrong = copy.deepcopy(self.spec)
        wrong["F"][next(iter(wrong["F"]))] = {"rat": [0, 1]}
        cases = [verify_record(exact_json.canonical_bytes(wrong), braided=True),
                 verify_record(exact_json.canonical_bytes(matrix_c2()), braided=True, environment={})]
        self.assertEqual([record.outcome for record in cases], ["DISPROVED", "UNRESOLVED"])
        for index, record in enumerate(cases):
            root = self.root / str(index)
            root.mkdir()
            category_record.retain(record, root / category_record.FILE)
            self.assertEqual(category_record.reopen(root / category_record.FILE).outcome, record.outcome)
            with self.assertRaisesRegex(ValueError, "positive proof"):
                category_input.export_category_input(root)

    def test_public_math_and_group_recheck_do_not_normalize_unicode_or_remint_input(self):
        from autotqft.backends.category_execution import verify_record
        from autotqft.evidence import category_record
        from autotqft.verification.scalar_spec import finite_abelian_fusion_labels

        spec = copy.deepcopy(self.spec)
        labels = dict(zip(spec["labels"], ["1", "é", "e\u0301", "z"]))
        spec.update(labels=list(labels.values()), unit=labels[spec["unit"]], cat="e\u0301")
        spec["N"] = [[labels[a], labels[b], labels[c], n] for a, b, c, n in spec["N"]]
        for field in ("F", "R"):
            spec[field] = {"|".join(labels[a] for a in key.split("|")): value for key, value in spec[field].items()}
        raw = json.dumps(spec, ensure_ascii=False, indent=2).encode()
        record = verify_record(raw, braided=True)
        self.assertEqual(record.outcome, "PROVED", record.body["checks"])
        root = self.root / "unicode"
        root.mkdir()
        category_record.retain(record, root / category_record.FILE)
        current = category_input.export_category_input(root)
        original = copy.deepcopy(current)
        group = next(row for row in original["construction_context"]["structures"] if row["kind"] == "finite_abelian_group")
        coords = group["data"]["label_coordinates"]
        coords["é"], coords["e\u0301"] = coords["e\u0301"], coords["é"]
        group["checks"] = [dict(finite_abelian_fusion_labels(spec, group["data"]),
                                subject=current["construction_context"]["subject"])]
        self.assertEqual(category_input.check_category_input(original, current), [])
        self.assertEqual(category_record.reopen(root / category_record.FILE).input_bytes, raw)
        changed = copy.deepcopy(original)
        changed["retained_members"]["complete_presentation"]["sha256"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "changed original"):
            category_input.check_category_input(changed, current)


class IndependentProofContextTest(unittest.TestCase):
    """Complete proof and optional construction cross the actual task boundary."""

    def setUp(self):
        from autotqft.evidence import construction

        temporary = tempfile.TemporaryDirectory(prefix="autotqft-proof-context-")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.archive = self.root / 'proof'
        self.spec = pointed_bicharacter.construct(pointed_bicharacter.all_parameters()[0])['body']['spec']
        raw = exact_json.canonical_bytes(self.spec)
        self.execution = verify_record(raw, braided=True)
        self.assertEqual(self.execution.outcome, 'PROVED')
        self.archive.mkdir()
        RECORD.retain(self.execution, self.archive / RECORD.FILE)


        self.information = {'abelian_group': {'cyclic_orders': [2, 2], 'label_coordinates': {
            '0': [0, 0], 'e1': [1, 0], 'e2': [0, 1], 'e12': [1, 1]}},
            'research_note': 'Construction coordinates do not assert physical symmetry.'}
        self.context = construction.retain(self.archive, RECORD.input_reference(self.execution), self.information)

    def test_current_product_view_does_not_inherit_historical_source_envelopes(self):
        from autotqft.evidence import category
        original = {p.name: p.read_bytes() for p in self.archive.iterdir()}
        with patch.dict(sys.modules, {"autotqft.evidence.finite_symmetry": None}), \
                patch.object(subprocess, 'Popen', side_effect=AssertionError('read computed mathematics')):
            opened = category.read(self.archive)
            self.assertEqual(opened['construction'], self.information)
            for retired in ('construction_data', 'source_candidate_raw', 'source_parameter_raw', 'provenance'):
                self.assertNotIn(retired, opened)
            self.assertNotIn('construction', category.read(self.archive, include_construction=False))
        self.assertEqual(original, {p.name: p.read_bytes() for p in self.archive.iterdir()})

    def test_original_context_reaches_task_worker_and_candidate(self):
        from autotqft.realization.legacy_study_test_support import Worker
        from autotqft.realization.study_handoff import reopen_proposal

        original = {p.name: fixture_file(p).read_bytes() for p in self.archive.iterdir()}
        # A separate research note is not part of the complete proof closure.
        (fixture_file(self.archive / 'research-note.txt')).write_text('Unrelated unfinished research.')
        brief = self.root / 'brief.md'
        fixture_file(brief).write_text('Read complete category input; author a finite definition control.')
        task = self.root / 'task'
        run = self.root / 'run'
        with patch.object(subprocess, 'Popen', side_effect=AssertionError('recomputed original category')):
            view, _ = category_input.read_category_input(self.archive)
            self.assertEqual(view['complete_presentation'], self.spec)
            self.assertEqual(view['identity_status'], 'not_computed')
            self.assertEqual(view['construction_context']['recorded_construction']['references']['construction'], self.context)
            raw, = category_input.read_category_artifacts(self.archive, [self.context])
            self.assertEqual(json.loads(raw)['information'], self.information)
            lattice_task.prepare_lattice_task(task, category_root=self.archive, brief=brief)
            _, inputs, _ = lattice_task.read_task(task)
            self.assertEqual(inputs['retained-construction.json'], original['CONSTRUCTION.json'])
            worker = Worker(run, 'lattice-proposal', task)
            self.addCleanup(worker.close)
            observed = worker.dispatch('lattice-proposal.read', {'resource': 'inputs/retained-construction.json'})
            self.assertEqual(json.loads(observed['text'])['information'], self.information)
            repo = Path(__file__).resolve().parents[3]
            worker.dispatch('lattice-proposal.write', {'name': 'model.json', 'text':
                (fixture_file(repo / 'harness/contracts/examples/lattice-v2/binary-cell.json')).read_text()})
            worker.dispatch('lattice-proposal.write', {'name': 'source.md', 'text': 'Density model transport control.'})
            worker.dispatch('lattice-proposal.propose', {'model': 'model.json', 'source': 'source.md',
                'assembly_notes': ['No category realization or source-fidelity claim.']})
            worker.checkpoint()
            selected = reopen_proposal(run, 'r0001', self.archive)
            self.assertEqual(selected['record']['status'], 'definition_valid_proposal')
            context = self.archive / construction.FILE
            changed = json.loads(original[construction.FILE])
            changed['information']['research_note'] = 'Changed selected material.'
            try:
                for raw in (None, b'[]', exact_json.source_bytes(changed)):
                    with self.subTest(selected_context=raw):
                        context.unlink(missing_ok=True)
                        if raw is not None:
                            context.write_bytes(raw)
                        # The complete proof is still valid, but this proposal
                        # explicitly selected the original construction bytes.
                        self.assertEqual(category_input.export_category_input(self.archive)['complete_presentation'], self.spec)
                        with self.assertRaises(ValueError):
                            reopen_proposal(run, 'r0001', self.archive)
            finally:
                context.write_bytes(original[construction.FILE])
        self.assertEqual(original, {name: (fixture_file(self.archive / name)).read_bytes() for name in original})

    def test_reader_rendering_is_not_retained_target_identity(self):
        from autotqft.realization.legacy_study_test_support import Worker
        from autotqft.realization import study_handoff
        task, run = self.root/'task', self.root/'lattice'
        brief = self.root/'brief.md'; fixture_file(brief).write_text('Original category association control.')
        lattice_task.prepare_lattice_task(task, category_root=self.archive, brief=brief)
        worker = Worker(run, 'lattice-proposal', lattice_task=task)
        try:
            model = Path(__file__).resolve().parents[3]/'harness/contracts/examples/lattice-v2/binary-cell.json'
            worker.dispatch('lattice-proposal.write', {'name':'model.json','text':fixture_file(model).read_text()})
            worker.dispatch('lattice-proposal.write', {'name':'source.md','text':'Density model; no phase claim.'})
            worker.dispatch('lattice-proposal.propose', {'model':'model.json','source':'source.md',
                'assembly_notes':['Target transport only.']})
            worker.checkpoint()
        finally:
            worker.close()
        original = (fixture_file(run/'lattice/inputs/category.json')).read_bytes()
        updated = category_input.export_category_input(self.archive)
        updated['read_boundary'] = {'reopen':'autotqft.evidence.category.read', 'scope':'Original proof only.'}
        updated['presentation_conventions']['F'] += ' This describes the recorded indexing.'
        updated['physical_interpretation']['scope'] += ' No new physical qualification.'
        with patch.object(study_handoff,'export_category_input',return_value=updated):
            checked = study_handoff.reopen_proposal(run,'r0001',self.archive)
            feedback = study_handoff.candidate_inputs(candidate=checked)
        self.assertEqual(checked['context']['category.json'][1],original)
        self.assertEqual(data(feedback['category.json'][1]), original)
        wrong = copy.deepcopy(updated)
        wrong['complete_presentation']['indexing'] = 'different-convention'
        with self.assertRaises(ValueError):
            category_input.check_category_input(json.loads(original),wrong)

    def test_reopening_ignores_unbound_construction_diagnostics(self):
        from autotqft.realization.legacy_study_test_support import Worker
        from autotqft.realization import study_handoff

        context = self.archive / construction.FILE
        original_context = json.loads(context.read_bytes())
        original_context['subject']['sha256'] = '0' * 64
        model = Path(__file__).resolve().parents[3] / 'harness/contracts/examples/lattice-v2/binary-cell.json'
        for initial in ('absent', 'unavailable'):
            with self.subTest(initial=initial):
                context.unlink(missing_ok=True)
                if initial == 'unavailable':
                    context.write_bytes(b'[]')
                task, run = self.root / (initial + '-task'), self.root / (initial + '-run')
                brief = self.root / (initial + '-brief.md')
                brief.write_text('Original category association; no phase claim.')
                with patch.object(subprocess, 'Popen', side_effect=AssertionError('read reran mathematics')):
                    lattice_task.prepare_lattice_task(task, category_root=self.archive, brief=brief)
                    worker = Worker(run, 'lattice-proposal', task)
                    try:
                        worker.dispatch('lattice-proposal.write', {'name': 'model.json', 'text': model.read_text()})
                        worker.dispatch('lattice-proposal.write', {'name': 'source.md', 'text': 'Density definition control.'})
                        worker.dispatch('lattice-proposal.propose', {'model': 'model.json', 'source': 'source.md',
                            'assembly_notes': ['No realization claim.']})
                        worker.checkpoint()
                    finally:
                        worker.close()
                    original = fixture_file(run / 'lattice/inputs/category.json').read_bytes()
                    for raw in (None, b'{', exact_json.source_bytes(original_context)):
                        context.unlink(missing_ok=True)
                        if raw is not None:
                            context.write_bytes(raw)
                        selected = study_handoff.reopen_proposal(run, 'r0001', self.archive)
                        self.assertEqual(selected['record']['status'], 'definition_valid_proposal')
                        self.assertEqual(selected['context']['category.json'][1], original)
                        feedback = study_handoff.candidate_inputs(candidate=selected)
                        self.assertEqual(data(feedback['category.json'][1]), original)
                    self.assertEqual((self.archive / RECORD.FILE).read_bytes(), self.execution.raw)
                    # Optional-diagnostic independence cannot hide damaged proof.
                    proof = self.archive / RECORD.FILE
                    proof.write_bytes(b'{}')
                    try:
                        with self.assertRaises(ValueError):
                            study_handoff.reopen_proposal(run, 'r0001', self.archive)
                    finally:
                        proof.write_bytes(self.execution.raw)

    def test_optional_context_has_no_proof_authority_and_absence_is_supported(self):
        from autotqft.evidence import construction

        context_path = self.archive / construction.FILE
        original = fixture_file(context_path).read_bytes()
        changed = json.loads(original)
        changed['subject']['sha256'] = '0' * 64
        context_path.write_bytes(exact_json.canonical_bytes(changed))
        self.assertEqual(RECORD.reopen(self.archive / RECORD.FILE).raw, self.execution.raw)
        with self.assertRaisesRegex(ValueError, 'does not bind'):
            construction.read(self.archive, RECORD.input_reference(self.execution))
        # Bad optional information does not hide an independently complete proof
        # from data reuse, selected mathematical reads or a new proposal input.
        from autotqft.search.programs import retained
        from autotqft.search.programs.method_development import verbs
        subject = RECORD.input_reference(self.execution)
        product_id = RECORD.reference(self.execution)["artifact_id"]
        worker = SimpleNamespace(run_root=None, ledger={})
        with patch.dict(os.environ, {"AUTOTQFT_RETAINED_ROOTS": str(self.root)}), \
                patch.object(subprocess, 'Popen', side_effect=AssertionError('optional failure reran proof')):
            view = category_input.export_category_input(self.archive)
            self.assertEqual(view['complete_presentation'], self.spec)
            self.assertEqual(view['read_boundary']['construction'], 'unavailable')
            self.assertEqual(view['construction_context']['recorded_construction']['availability'], 'unavailable')
            self.assertEqual(category_input.read_category_artifacts(self.archive, [subject]),
                             [self.execution.input_bytes])
            with self.assertRaises(ValueError):
                category_input.read_category_artifacts(self.archive, [self.context])
            listing = retained.list_retained({}, worker, None)
            self.assertEqual([row['result_id'] for row in listing['retained']], [product_id])
            self.assertEqual(json.loads(verbs._input_files(worker, {'parent.json': product_id})['parent.json']),
                             {'spec': self.spec})
            from autotqft.dshworker import WorkerRefused
            with self.assertRaisesRegex(WorkerRefused, 'no recorded representation_data'):
                verbs._input_files(worker, {'representation.json': {
                    'result_id': product_id, 'component': 'representation_data'}})
        self.assertEqual(RECORD.reopen(self.archive / RECORD.FILE).raw, self.execution.raw)
        context_path.unlink()
        view = category_input.export_category_input(self.archive)
        self.assertEqual(view['complete_presentation'], self.spec)
        self.assertEqual(view['read_boundary']['construction'], 'not_recorded_by_complete_verification')
        proof_file = self.archive / RECORD.FILE
        proof_file.write_bytes(b'corrupt')
        with self.assertRaises(ValueError):
            category_input.export_category_input(self.archive)

    def test_unbound_result_does_not_change_proof_selection_or_consumers(self):
        from autotqft.realization.legacy_study_test_support import Worker
        from autotqft.realization import operator_program
        from autotqft.search.programs import retained

        before, artifacts = category_input.read_category_input(self.archive)
        original = {p.name: p.read_bytes() for p in self.archive.iterdir()}
        receipt_id = RECORD.reference(self.execution)['artifact_id']
        (self.archive / 'RESULT.json').write_bytes(b'{"note":"unbound old summary"}')
        worker = SimpleNamespace(run_root=None)
        with patch.dict(os.environ, {'AUTOTQFT_RETAINED_ROOTS': str(self.root)}), \
                patch.dict(sys.modules, {"autotqft.evidence.finite_symmetry": None}), \
                patch.object(subprocess, 'Popen', side_effect=AssertionError('read executed backend')):
            self.assertEqual(category_input.read_category_input(self.archive), (before, artifacts))
            subject = RECORD.input_reference(self.execution)
            self.assertEqual(category_input.read_category_artifacts(self.archive, [subject, subject]),
                             [artifacts[subject['artifact_id']]] * 2)
            listing = retained.list_retained({}, worker, None)
            self.assertEqual([r['result_id'] for r in listing['retained']], [receipt_id])
            self.assertEqual(listing['unavailable_inputs'], [])
            selected, = retained.retained_roots(worker, result_ids={receipt_id},
                include_proof=True, include_mathematical_inputs=True)
            self.assertEqual(selected['proof']['record'].raw, self.execution.raw)
            self.assertEqual(selected['spec'], self.spec)
            self.assertEqual(operator_program.scan([self.root])[0]['result_id'], receipt_id)
            stack = Worker(self.root / 'stack', 'stacking')
            children = stack.dispatch('stacking.list_subcategories', {'parent_id': receipt_id})
            self.assertEqual(children['parent_id'], receipt_id)
            self.assertTrue(children['subcategories'])
        self.assertTrue(all((fixture_file(self.archive / name)).read_bytes() == raw for name, raw in original.items()))

    def test_damaged_record_never_falls_back_to_old_summary(self):
        from autotqft.search.programs import retained

        subject = RECORD.input_reference(self.execution)
        (self.archive / 'RESULT.json').write_bytes(b'{"note":"cannot replace original proof"}')
        receipt = self.archive / RECORD.FILE
        raw = receipt.read_bytes()
        worker = SimpleNamespace(run_root=None)
        with patch.dict(os.environ, {'AUTOTQFT_RETAINED_ROOTS': str(self.root)}), \
                patch.dict(sys.modules, {"autotqft.evidence.finite_symmetry": None}):
            for damage in ('invalid_json', 'directory', 'dangling_symlink', 'changed_bound_input'):
                with self.subTest(damage=damage):
                    fixture_file(receipt).unlink()
                    if damage == 'directory':
                        receipt.mkdir()
                    elif damage == 'dangling_symlink':
                        receipt.symlink_to('missing-receipt')
                    else:
                        receipt.write_bytes(b'{' if damage == 'invalid_json' else raw)
                    if damage == 'changed_bound_input':
                        changed = json.loads(raw)
                        changed['body']['input'] = ''
                        receipt.write_bytes(exact_json.source_bytes(changed))
                    with self.assertRaises((OSError, ValueError)):
                        category_input.export_category_input(self.archive)
                    with self.assertRaises((OSError, ValueError)):
                        category_input.read_category_artifacts(self.archive, [subject])
                    listing = retained.list_retained({}, worker, None)
                    self.assertEqual(listing['retained'], [])
                    self.assertEqual(len(listing['unavailable_inputs']), 1)
                    if damage == 'directory':
                        receipt.rmdir()
                    else:
                        fixture_file(receipt).unlink()
                    fixture_file(receipt).write_bytes(raw)

    def test_research_inventory_does_not_import_the_old_archive_reader(self):
        (fixture_file(self.archive / 'RESULT.json')).write_bytes(b'{"note":"unbound summary"}')
        script = '''
import importlib.abc, os, subprocess, sys
from types import SimpleNamespace
class NoArchive(importlib.abc.MetaPathFinder):
    def find_spec(self, fullname, path=None, target=None):
        if fullname == 'autotqft.evidence.finite_symmetry':
            raise AssertionError('independent proof imported the old archive reader')
sys.meta_path.insert(0, NoArchive())
def forbidden(*args, **kwargs):
    raise AssertionError('inventory launched a backend')
subprocess.Popen = forbidden
os.environ['AUTOTQFT_RETAINED_ROOTS'] = sys.argv[1]
from autotqft.search.programs.retained import list_retained
view = list_retained({}, SimpleNamespace(run_root=None), None)
assert [row['result_id'] for row in view['retained']] == [sys.argv[2]], view
assert view['unavailable_inputs'] == []
'''
        completed = subprocess.run([sys.executable, '-B', '-c', script, str(self.root),
                                    RECORD.reference(self.execution)['artifact_id']],
                                   capture_output=True, text=True, timeout=20)
        self.assertEqual(completed.returncode, 0, completed.stderr)


class FusionGroupMapTest(unittest.TestCase):
    """N-only mathematical controls, not substitute category-verifier tests."""

    def setUp(self):
        self.spec = pointed_quadratic.V4.construct(
            pointed_quadratic.V4.build_parameter([1, 3], 1))["body"]["spec"]
        self.data = {"cyclic_orders": [2, 2], "label_coordinates": {
            "0": [0, 0], "e1": [1, 0], "e2": [0, 1], "e12": [1, 1]}}

    def check(self, spec=None, data=None, subject=None):
        raw = exact_json.canonical_bytes(self.spec if spec is None else spec)
        if subject is None:
            subject = completion_contract.artifact_reference(raw, "complete-exact-nfr-presentation@v1")
        return scalar_spec.check_finite_abelian_fusion_labels(
            raw, subject, self.data if data is None else data)

    def test_public_export_reuses_parsed_input_and_comparison_preserves_types(self):
        raw = exact_json.source_bytes(self.spec)
        proof = verify_record(raw, braided=True)
        self.assertEqual(proof.outcome, "PROVED")
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            RECORD.retain(proof, root / RECORD.FILE)
            with patch.object(exact_json, "loads_source_json", wraps=exact_json.loads_source_json) as read, \
                    patch.object(category_input, "loads_source_json", new=read), \
                    patch("subprocess.Popen", side_effect=AssertionError("export ran mathematics")):
                view = category_input.export_category_input(root)
            self.assertEqual(sum(call.args[0] == raw for call in read.call_args_list), 1)
            self.assertTrue(any(s["kind"] == "finite_abelian_group" for s in view["construction_context"]["structures"]))
            current = copy.deepcopy(view)
            with patch.object(json, "dumps", side_effect=AssertionError("comparison serialized a complete view")):
                self.assertEqual(category_input.check_category_input(view, current), [])
                for n in (True, 1.0, 2):
                    changed = copy.deepcopy(view)
                    changed["complete_presentation"]["N"][0][3] = n
                    with self.subTest(n=n), self.assertRaisesRegex(ValueError, "publicly reopened"):
                        category_input.check_category_input(changed, current)
            self.assertEqual((root / RECORD.FILE).read_bytes(), proof.raw)

    def test_all_six_v4_coordinate_maps_and_every_fusion_coefficient(self):
        original = exact_json.canonical_bytes(self.spec)
        self.assertTrue(any(x != {"rat": [1, 1]} for x in self.spec["F"].values()))
        fusion = {(a, b, c): n for a, b, c, n in self.spec["N"]}
        for coords in permutations(([1, 0], [0, 1], [1, 1])):
            data = {"cyclic_orders": [2, 2], "label_coordinates": {
                "0": [0, 0], **dict(zip(("e1", "e2", "e12"), coords))}}
            checked = self.check(data=data)
            self.assertEqual(checked["status"], "passed")
            self.assertEqual(checked["checked_products"], 16)
            mapping = data["label_coordinates"]
            for a, b, c in product(self.spec["labels"], repeat=3):
                self.assertEqual(fusion.get((a, b, c), 0), int(mapping[c] == [
                    (x + y) % 2 for x, y in zip(mapping[a], mapping[b])]))
        self.assertEqual(exact_json.canonical_bytes(self.spec), original)

    def test_wrong_maps_and_exact_types_are_rejected(self):
        variants = []
        for label, value in (("0", [1, 0]), ("e1", [0, 0]), ("e1", [2, 0]),
                             ("e1", [True, 0]), ("e1", [1.0, 0]), ("e1", [1])):
            data = copy.deepcopy(self.data)
            data["label_coordinates"][label] = value
            variants.append(data)
        for orders in ([4], [0, 2], [True, 4], [], [2, 3]):
            variants.append(dict(self.data, cyclic_orders=orders))
        missing = copy.deepcopy(self.data)
        del missing["label_coordinates"]["e12"]
        variants.append(missing)
        for data in variants:
            with self.subTest(data=data), self.assertRaises(scalar_spec.CompleteScalarSpecRejected):
                self.check(data=data)

    def test_zero_rows_preserve_group_information_and_reject_malformed_rows(self):
        expected = self.check()
        lookup = {tuple(row[:3]): row[3] for row in self.spec["N"]}
        zeros = [[*key, 0] for key in product(self.spec["labels"], repeat=3) if key not in lookup]
        for extra in (zeros[:1], zeros):
            changed = dict(self.spec, N=list(reversed(self.spec["N"] + extra)))
            original = copy.deepcopy(changed)
            result = self.check(changed)
            self.assertEqual(dict(result, subject=expected["subject"]), expected)
            self.assertNotEqual(result["subject"], expected["subject"])
            self.assertEqual(changed, original)
        zero = zeros[0]
        for extra in ([zero, zero], [zero, [*zero[:3], 1]],
                      [["unknown", *zero[1:]]], [[*zero[:3], False]],
                      [[*zero[:3], -1]], [zero[:3]]):
            with self.subTest(extra=extra), self.assertRaises(scalar_spec.CompleteScalarSpecRejected):
                self.check(dict(self.spec, N=self.spec["N"] + extra))

    def test_zero_rows_survive_proof_retention_and_actual_lattice_read(self):
        from autotqft.realization.legacy_study_test_support import Worker

        sparse = pointed_bicharacter.construct(pointed_bicharacter.all_parameters()[0])["body"]["spec"]
        lookup = {tuple(row[:3]): row[3] for row in sparse["N"]}
        dense = dict(sparse, N=[[*key, lookup.get(key, 0)]
                               for key in product(sparse["labels"], repeat=3)])
        views = []
        with tempfile.TemporaryDirectory(prefix="autotqft-fusion-encoding-") as directory:
            root = Path(directory)
            brief = root / "brief.md"
            fixture_file(brief).write_text("Complete category and fusion-group input control; no realization claim.\n")
            for name, spec in (("sparse", sparse), ("dense", dense)):
                raw = exact_json.canonical_bytes(spec)
                execution = verify_record(raw, braided=True)
                self.assertEqual(execution.outcome, "PROVED")
                archive = root / name
                archive.mkdir()
                RECORD.retain(execution, archive / RECORD.FILE)
                original = {p.name: p.read_bytes() for p in archive.iterdir()}
                with patch.object(subprocess, "Popen", side_effect=AssertionError("read repeated computation")):
                    exported = category_input.export_category_input(archive)
                    self.assertEqual(exported["complete_presentation"], spec)
                    structures = exported["construction_context"]["structures"]
                    views.append({row["role"]: row["data"] for row in structures})
                    self.assertIn("fusion_labels", views[-1])
                    task = root / (name + "-task")
                    lattice_task.prepare_lattice_task(task, category_root=archive, brief=brief,
                        interpretation_profile=TQFT.POINTED_PROFILE, allow_uninterpreted=True)
                    worker = Worker(root / (name + "-worker"), "lattice-proposal", task)
                    for index, structure in enumerate(structures):
                        answer = worker.dispatch("lattice-proposal.read", {
                            "resource": "inputs/category.json",
                            "json_path": ["construction_context", "structures", index]})
                        self.assertEqual(json.loads(answer["text"]), structure)
                    worker.checkpoint()
                self.assertEqual({p.name: fixture_file(p).read_bytes() for p in archive.iterdir()}, original)
        self.assertEqual(views[0], views[1])

    def test_complete_sparse_accounting_rejects_changed_N(self):
        for mutation in ("missing", "extra", "duplicate", "wrong-output", "bool", "two", "zero"):
            spec = copy.deepcopy(self.spec)
            if mutation == "missing":
                spec["N"].pop()
            elif mutation == "extra":
                spec["N"].append(["0", "0", "e1", 1])
            elif mutation == "duplicate":
                spec["N"][-1] = list(spec["N"][0])
            elif mutation == "wrong-output":
                spec["N"][0][2] = "e1" if spec["N"][0][2] != "e1" else "0"
            else:
                spec["N"][0][3] = {"bool": True, "two": 2, "zero": 0}[mutation]
            with self.subTest(mutation=mutation), self.assertRaises(scalar_spec.CompleteScalarSpecRejected):
                self.check(spec=spec)

    def test_wrong_subject_rejected_and_report_copies_both_inputs(self):
        checked = self.check()
        subject = checked["subject"]
        spec = copy.deepcopy(self.spec)
        spec["F"][next(iter(spec["F"]))] = {"rat": [7, 1]}
        with self.assertRaises(scalar_spec.CompleteScalarSpecRejected):
            self.check(spec=spec, subject=subject)
        checked["subject"]["byte_count"] = 0
        checked["data"]["label_coordinates"]["e1"] = [0, 0]
        self.assertEqual(self.check()["data"], self.data)

    def test_document_schema_and_mathematical_profile_remain_distinct(self):
        raw = exact_json.canonical_bytes(self.spec)
        direct = reference.build("fusion-label-control", "spec@v3", raw)
        typed = completion_contract.artifact_reference(raw, "complete-exact-nfr-presentation@v1")
        for subject in (direct, typed):
            self.assertEqual(self.check(subject=subject)["subject"], subject)
        with self.assertRaises(scalar_spec.CompleteScalarSpecRejected):
            self.check(subject=reference.build("wrong-profile", "wrong@v1", raw))

    def test_renamed_labels_and_unit_position_are_not_constructor_names(self):
        names = {"0": "vacuum", "e1": "b", "e2": "a", "e12": "c"}
        spec = copy.deepcopy(self.spec)
        spec["labels"] = [names[a] for a in reversed(spec["labels"])]
        spec["unit"] = names[spec["unit"]]
        spec["N"] = [[names[a], names[b], names[c], n] for a, b, c, n in spec["N"]]
        for field in ("F", "R"):
            spec[field] = {"|".join(names[a] for a in key.split("|")): value
                           for key, value in spec[field].items()}
        data = dict(self.data, label_coordinates={names[a]: x for a, x in
                                                  self.data["label_coordinates"].items()})
        self.assertEqual(self.check(spec, data)["checked_products"], 16)

    def test_cyclic_four_and_TY_do_not_inherit_the_all_label_v4_claim(self):
        # Synthetic N-only C4 control; no F/R validity is claimed for this edit.
        spec = copy.deepcopy(self.spec)
        labels = spec["labels"]
        spec["N"] = [[a, b, labels[(i+j) % 4], 1] for i, a in enumerate(labels)
                     for j, b in enumerate(labels)]
        data = {"cyclic_orders": [4], "label_coordinates": {a: [i] for i, a in enumerate(labels)}}
        self.assertEqual(self.check(spec, data)["checked_products"], 16)
        with self.assertRaises(scalar_spec.CompleteScalarSpecRejected):
            self.check(spec)
        ty = braided_ty.V4.construct(braided_ty.V4.all_parameters()[0])["body"]["spec"]
        with self.assertRaises(scalar_spec.CompleteScalarSpecRejected):
            self.check(ty)

    def test_ordered_nonpointed_blocks_preserve_every_channel_and_exact_entry(self):
        spec = braided_ty.V4.construct(braided_ty.V4.all_parameters()[0])["body"]["spec"]
        noninvertible = next(a for a in spec["labels"] if sum(n for x, y, _, n in spec["N"] if x == y == a) > 1)
        names = {a: 'object-' + str(i) for i, a in enumerate(reversed(spec['labels']))}
        renamed = copy.deepcopy(spec)
        renamed['labels'] = [names[a] for a in reversed(spec['labels'])]
        renamed['unit'] = names[spec['unit']]
        renamed['N'] = [[names[a], names[b], names[c], n] for a,b,c,n in spec['N']]
        for field in ('F', 'R'):
            renamed[field] = {'|'.join(names[a] for a in key.split('|')): value for key,value in spec[field].items()}
        for data, label in ((spec, noninvertible), (renamed, names[noninvertible])):
            category = {'complete_presentation': data}
            view = category_input.presentation_slice(category, 'F', [label]*4)
            self.assertGreater(len(view['matrix']), 1)
            for i,e in enumerate(view['left_channels']):
                for j,f in enumerate(view['right_channels']):
                    self.assertEqual(view['matrix'][i][j], data['F']['|'.join([label]*4+[e,f])])
            outputs = category_input.presentation_slice(category, 'fusion', [label]*2)['outputs']
            self.assertEqual([row['label'] for row in outputs], view['left_channels'])
            unit = category_input.presentation_slice(category, 'R', [data['unit'],label,label])
            self.assertEqual(unit['value'], {'rat':[1,1]})
            empty = category_input.presentation_slice(category, 'R', [data['unit'], data['unit'], label])
            self.assertFalse(empty['admissible'])
            self.assertIsNone(empty['value'])

    def test_complete_matrix_navigation_preserves_indices_zeros_and_unit_blocks(self):
        # Navigation only: the actual-worker test qualifies the complete proof.
        path = Path(__file__).resolve().parents[2] / "fixtures/a4_neargroup_classification_certificate.json"
        spec = json.loads(fixture_file(path).read_text())["classes"][0]["representative_spec"]
        category = {"complete_presentation": spec, "presentation_summary": {"completeness": "complete_N_F"}}
        original = exact_json.canonical_bytes(spec)
        n = {(a, b, c): m for a, b, c, m in spec["N"]}
        seen = {}
        for a, b, c, d in product(spec["labels"], repeat=4):
            view = category_input.presentation_slice(category, "F", [a, b, c, d])
            left = [[e, i, j] for e in spec["labels"] for i in range(1, n.get((a, b, e), 0)+1)
                    for j in range(1, n.get((e, c, d), 0)+1)]
            right = [[f, k, l] for f in spec["labels"] for k in range(1, n.get((b, c, f), 0)+1)
                     for l in range(1, n.get((a, f, d), 0)+1)]
            self.assertEqual((view["left_basis"], view["right_basis"]), (left, right))
            if spec["unit"] in (a, b, c):
                self.assertEqual(view["matrix"], [[{"rat": [int(i == j), 1]}
                    for j in range(len(right))] for i in range(len(left))])
            else:
                for i, (e, alpha, beta) in enumerate(left):
                    for j, (f, gamma, delta) in enumerate(right):
                        key = "|".join((a, b, c, d, e, f, *map(str, (alpha, beta, gamma, delta))))
                        seen[key] = view["matrix"][i][j]
        self.assertEqual(seen, spec["F"])
        self.assertIn({"rat": [0, 1]}, seen.values())
        for a, b, c, _ in spec["N"]:
            self.assertIsNone(category_input.presentation_slice(category, "R", [a, b, c])["value"])
        self.assertEqual(exact_json.canonical_bytes(spec), original)


class RepresentationInputTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from autotqft.realization.legacy_study_test_support import Worker
        cls.temporary = tempfile.TemporaryDirectory(prefix="autotqft-representation-input-")
        cls.addClassCleanup(cls.temporary.cleanup)
        cls.parent, cls.cases = Path(cls.temporary.name), {}
        construct = DIHEDRAL.construct
        for mode in ("current", "absent", "malformed"):
            worker = Worker(cls.parent / mode, "free-exploration")
            proposal = worker.dispatch("finite-symmetry.propose", {
                "family": "dihedral-representation", "slots": 1,
                "parameters": [{"rotation_order": 3}]})["candidates"][0]
            def recorded(parameter):
                body = construct(parameter)["body"]
                if mode == "absent":
                    body.pop("representation_data")
                elif mode == "malformed":
                    body["representation_data"] = []
                return DIHEDRAL._document("construction", body)
            with patch.object(DIHEDRAL, "construct", side_effect=recorded) as calls:
                result = worker.dispatch("finite-symmetry.validate", {
                    "candidate_record_id": proposal["candidate_record_id"]})
            assert calls.call_count == 1 and result["outcome"] == "verifier_positive"
            identity = worker.dispatch("finite-symmetry.identify", {
                "validation_ordinal": result["validation_ordinal"]})
            assert identity["outcome"] == "verifier_positive_identity_terminal"
            root = worker.run_root / result["retained_root"]
            cls.cases[mode] = root, {p.name: fixture_file(p).read_bytes() for p in root.iterdir()}
        # Fresh format controls: no claim these newly written records are old
        # scientific runs. Original completed DB reads are qualified separately.
        proofs = [CATEGORY_PROOF.read(root) for root, _files in cls.cases.values()]
        assert len({proof["complete_spec_raw"] for proof in proofs}) == 1
        assert len({(root.parent.parent / "identities/0001.json").read_bytes()
                    for root, _files in cls.cases.values()}) == 1

    def test_recorded_data_reaches_actual_lattice_reader_without_reconstruction(self):
        from autotqft.realization.legacy_study_test_support import Worker
        root, original = self.cases["current"]
        brief = self.parent / "brief.md"
        fixture_file(brief).write_text("Inspect original group/module data without assuming a physical symmetry.\n")
        task = self.parent / "lattice-task"
        with patch.object(representations, "group_representation",
                          side_effect=AssertionError("reconstructed recorded modules")), \
                patch.object(DIHEDRAL, "construct", side_effect=AssertionError("reconstructed category")), \
                patch.object(subprocess, "Popen", side_effect=AssertionError("native receiving")):
            exported = category_input.export_category_input(root)
            context = exported["construction_context"]
            rows = {row["role"]: row for row in context["structures"]}
            row = rows["construction_group_and_modules"]
            construction = context["recorded_construction"]["references"]["construction"]
            raw, = category_input.read_category_artifacts(root, [construction])
            self.assertEqual(row["data"], json.loads(raw)["information"]["representation_data"])
            self.assertEqual(row["sources"], [context["subject"], construction])
            self.assertEqual(row["data"]["group"]["order"], 6)
            self.assertEqual([m["label"] for m in row["data"]["simple_modules"]],
                             exported["complete_presentation"]["labels"])
            self.assertEqual(len(rows["invertible_objects"]["data"]["simple_labels"]), 2)
            self.assertEqual(row["checks"][0]["predicate"], "recorded_construction_data_binding")
            self.assertIn("not independent representation verification", row["checks"][0]["scope"])
            self.assertIn("not fusion-space metrics", row["data"]["scope"])
            basis = row["data"]["fusion_basis"]
            self.assertEqual({tuple(r["labels"]) for r in basis["channels"]},
                             {tuple(r[:3]) for r in exported["complete_presentation"]["N"]})
            self.assertIn("verification is separate", basis["scope"])
            self.assertEqual(context["relations"], [])
            self.assertEqual(exported["physical_interpretation"]["status"], "not_assessed_by_this_export")
            lattice_task.prepare_lattice_task(task, category_root=root, brief=brief)
            receiver = Worker(self.parent / "receiver", "lattice-proposal", task)
            for name, expected in (("category.json", exported), ("retained-construction.json", json.loads(raw))):
                chunks, offset = [], 0
                while offset is not None:
                    page = receiver.dispatch("lattice-proposal.read", {
                        "resource": "inputs/"+name, "offset": offset, "characters": 997})
                    chunks.append(page["text"])
                    offset = page["next_offset"]
                self.assertEqual(json.loads("".join(chunks)), expected)
        self.assertEqual({p.name: fixture_file(p).read_bytes() for p in root.iterdir()}, original)

    def test_absent_data_is_not_fabricated_and_malformed_data_is_not_refutation(self):
        for mode in ("absent", "malformed"):
            root, original = self.cases[mode]
            with patch.object(representations, "group_representation",
                              side_effect=AssertionError("source replay")):
                self.assertEqual(CATEGORY_PROOF.read(root)["record"].outcome, "PROVED")
                context = category_input.export_category_input(root)["construction_context"]
                self.assertNotIn("construction_group_and_modules", {row["role"] for row in context["structures"]})
                self.assertIn("original construction bytes remain readable", context["scope"])
                brief = self.parent / (mode + "-brief.md")
                fixture_file(brief).write_text("Inspect retained category and original construction bytes.\n")
                task = self.parent / (mode + "-task")
                lattice_task.prepare_lattice_task(task, category_root=root, brief=brief)
                _, inputs, _ = lattice_task.read_task(task)
                recorded = json.loads(inputs["retained-construction.json"])["information"]
                self.assertEqual(recorded.get("representation_data"), [] if mode == "malformed" else None)
            self.assertEqual({p.name: fixture_file(p).read_bytes() for p in root.iterdir()}, original)

    def test_changed_view_is_rejected_without_reminting_original_data(self):
        root, original = self.cases["current"]
        exported = category_input.export_category_input(root)
        for change in ("order", "labels", "action", "check"):
            view = copy.deepcopy(exported)
            row = next(r for r in view["construction_context"]["structures"]
                       if r["role"] == "construction_group_and_modules")
            if change == "order":
                row["data"]["group"]["order"] = 2
            elif change == "labels":
                row["data"]["simple_modules"][0]["label"] = "B"
            elif change == "action":
                row["role"] = "physical_symmetry_action"
            else:
                row["checks"][0]["predicate"] = "independent_representation_verification"
            with self.subTest(change=change), self.assertRaises(ValueError):
                category_input.check_category_input(view, exported)
        historical_view = copy.deepcopy(exported)
        historical_view["construction_context"]["structures"] = [
            r for r in historical_view["construction_context"]["structures"]
            if r["role"] != "construction_group_and_modules"]
        category_input.check_category_input(historical_view, exported)
        self.assertEqual({p.name: fixture_file(p).read_bytes() for p in root.iterdir()}, original)

    def test_subcategory_proposal_keeps_category_when_optional_metadata_is_invalid(self):
        from autotqft.realization.legacy_study_test_support import Worker
        root, original = self.cases["malformed"]
        spec = category_input.export_category_input(root)["complete_presentation"]
        with patch.dict(os.environ, {"AUTOTQFT_RETAINED_ROOTS": str(root.parent)}):
            worker = Worker(self.parent / "subcategory-reader", "stacking")
            parent, = worker.dispatch("stacking.list_retained", {})["retained"]
            row, = worker.dispatch("stacking.propose", {"slots": 1, "subcategories": [
                {"parent_id": parent["result_id"], "simple_labels": [spec["unit"]]}]})["candidates"]
            self.assertEqual(row["outcome"], "proposed", row)
            result = worker.dispatch("stacking.validate", {"candidate_record_id": row["candidate_record_id"]})
            self.assertEqual(result["outcome"], "verifier_positive", result)
            child = category_input.export_category_input(worker.run_root / result["retained_root"])
            self.assertEqual(child["complete_presentation"]["labels"], [spec["unit"]])
            self.assertNotIn("construction_group_and_modules", [r["role"] for r in child["construction_context"]["structures"]])
        self.assertEqual({p.name: fixture_file(p).read_bytes() for p in root.iterdir()}, original)


class PhysicalCoherenceBoundaryTest(unittest.TestCase):
    def test_unitary_modular_checks_do_not_replace_complete_coherence(self):
        from autotqft.realization.tqft_interpretation_test import negative_indicator_presentation
        from autotqft.verification.category import verify

        original = negative_indicator_presentation()
        incoherent = copy.deepcopy(original)
        incoherent['F']['psi|psi|sigma|sigma|1|sigma'] = {'rat': [1, 1]}
        derived = []
        for name, spec, outcome in (('coherent', original, 'PROVED'),
                                     ('incoherent', incoherent, 'DISPROVED')):
            raw = exact_json.canonical_bytes(spec)
            verified = verify(raw, braided=True)
            self.assertEqual(verified.outcome, outcome)
            conditional = TQFT.derive_self_dual(
                spec, profile=TQFT.UNITARY_SELF_DUAL_PROFILE)
            self.assertEqual(conditional['status'], 'interpreted')
            self.assertFalse(conditional['checks']['coherence_reverified'])
            derived.append(conditional['derived_data'])
        self.assertEqual(derived[0], derived[1])


class CategoryInputTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temporary = tempfile.TemporaryDirectory(prefix="autotqft-category-input-test-")
        cls.addClassCleanup(cls.temporary.cleanup)
        cls.parent = Path(cls.temporary.name)
        source = cls.parent / "source"
        source.mkdir()
        # Exercise current construction -> exact verifier -> original record.
        # Identity and physical interpretation remain separate operations.
        cases = (
            ("strict", pointed_bicharacter, pointed_bicharacter.all_parameters()[0],
             (4, 16, 27, 9)),
            ("quadratic", pointed_quadratic.V4,
             pointed_quadratic.V4.build_parameter([1, 3], 1),
             (4, 16, 27, 9)),
            ("z2_z4", pointed_quadratic.Z2_Z4,
             pointed_quadratic.Z2_Z4.build_parameter([1, 1], 1),
             (8, 64, 343, 49)),
            ("quadratic_modular", pointed_quadratic.V4,
             pointed_quadratic.V4.build_parameter([1, 3], 0),
             (4, 16, 27, 9)),
            ("ty", braided_ty.V4, braided_ty.V4.all_parameters()[0],
             (5, 28, 106, 19)),
        )
        cls.cases = {}
        for name, constructor, parameter, counts in cases:
            payload = name + "-parameter.json"
            (source / payload).write_bytes(exact_json.canonical_bytes(parameter))
            root = cls.parent / name
            with patch.object(EXECUTION.VERIFICATION, "verify_record",
                              wraps=EXECUTION.VERIFICATION.verify_record) as verifier, \
                    contextlib.redirect_stdout(io.StringIO()) as stdout:
                status = EXECUTION.main([str(source / payload), str(root)])
            assert status == 0, stdout.getvalue()
            assert verifier.call_count == 1
            record = RECORD.reopen(root / RECORD.FILE)
            cls.cases[name] = {
                "root": root,
                "spec": constructor.construct(parameter)["body"]["spec"],
                "counts": counts, "record": record,
                "result_id": RECORD.reference(record)["artifact_id"],
                "files": {p.name: p.read_bytes() for p in root.iterdir()},
            }

    def test_complete_data_across_constructor_routes(self):
        routes = set()
        for case in self.cases.values():
            with self.subTest(root=case["root"].name), patch.object(
                    RECORD, "reopen", wraps=RECORD.reopen) as reads:
                exported = category_input.export_category_input(case["root"])
                self.assertEqual(reads.call_count, 1)
                self.assertEqual(exported["complete_presentation"], case["spec"])
                self.assertIsNone(exported["source_parameter"])
                self.assertIsNone(exported["source_candidate"])
                self.assertEqual(exported["retained_result_reference"]["artifact_id"], case["result_id"])
                information = exact_json.loads_source_json(case["files"][construction.FILE])["information"]
                routes.add(information["constructor_route"])
                summary = exported["presentation_summary"]
                self.assertEqual((summary["rank"], *summary["stored_coordinate_counts"].values()),
                                 case["counts"])
        self.assertEqual(len(routes), 4)

    def test_nontrivial_associator_and_exact_algebraic_roots_survive(self):
        exported = category_input.export_category_input(self.cases["quadratic"]["root"])
        spec = exported["complete_presentation"]
        self.assertTrue(any(value != {"rat": [1, 1]} for value in spec["F"].values()))
        roots = [value for value in spec["R"].values() if "coeffs" in value]
        self.assertTrue(roots)
        self.assertTrue(all(value["root_order"] == "real_imag_lex_exact@v1" for value in roots))
        self.assertEqual(exact_json.loads_exact_json(exact_json.canonical_json(exported)), exported)

    def test_operator_uses_one_complete_read_and_rejects_corruption(self):
        from autotqft.realization.operator_program import Session

        session = Session(self.parent / "operator-read", [self.parent])
        for case in self.cases.values():
            with self.subTest(root=case["root"].name), patch.object(
                    RECORD, "reopen", wraps=RECORD.reopen) as read:
                row = session.row(os.fspath(case["root"]))
                self.assertEqual(row["kind"], "retained_category")
                self.assertEqual(row["result_id"], case["result_id"])
                self.assertEqual(row["disposition"], "COMPLETE_VERIFIED_IDENTITY_UNRESOLVED")
                self.assertEqual(read.call_count, 1)
                self.assertEqual({p.name: fixture_file(p).read_bytes() for p in case["root"].iterdir()}, case["files"])
        damaged = self.parent / "operator-damaged"
        shutil.copytree(self.cases["strict"]["root"], damaged)
        (damaged / RECORD.FILE).write_bytes(b"{}")
        row = session.row(os.fspath(damaged))
        self.assertEqual(row["kind"], "unreadable")
        self.assertFalse(row["readable"])
        self.assertNotIn("result_id", row)

    def test_task_and_interpretation_share_one_checked_evidence_read(self):
        brief = self.parent / "one-read-brief.md"
        fixture_file(brief).write_text("Inspect complete data and conditional interpretation.\n")
        for name, root, owner, reader in (
                ("modular", self.cases["quadratic_modular"]["root"], RECORD, "reopen"),
                ("pointed", self.cases["z2_z4"]["root"], RECORD, "reopen")):
            with self.subTest(kind=name), patch.object(owner, reader, wraps=getattr(owner, reader)) as checked, \
                    patch.object(category_input, "braiding_transparency", wraps=category_input.braiding_transparency) as diagnostic, \
                    patch.object(subprocess, "Popen", side_effect=AssertionError("read started native work")):
                task = self.parent / ("one-read-" + name)
                lattice_task.prepare_lattice_task(task, category_root=root, brief=brief,
                    interpretation_profile=TQFT.PROFILE, allow_uninterpreted=True)
                self.assertEqual(checked.call_count, 1)
                self.assertEqual(diagnostic.call_count, 1)
            _, inputs, _ = lattice_task.read_task(task)
            category = json.loads(inputs["category.json"])
            interpretation = json.loads(inputs["interpretation.json"])
            self.assertEqual(interpretation["retained_result_reference"], category["retained_result_reference"])
            resources = json.loads(inputs["construction-context.json"])["resources"]
            # The prepared bytes must match independent fresh reads of the
            # originals; this does not authorize reuse across later calls.
            expected = category_input.read_category_artifacts(root, [row["reference"] for row in resources])
            self.assertEqual([inputs[row["resource"]] for row in resources], expected)

    def test_complete_proof_does_not_invent_proposal_identity_or_physical_claims(self):
        for case in self.cases.values():
            exported = category_input.export_category_input(case["root"])
            self.assertIsNone(exported["source_candidate"])
            self.assertIsNone(exported["source_parameter"])
            self.assertEqual(exported["retained_result"], {
                "format": RECORD.FORMAT, "scope": "NFR", "outcome": "PROVED"})
            self.assertNotIn("identity_kernel", exported["retained_members"])
            self.assertEqual(exported["physical_interpretation"]["status"],
                             "not_assessed_by_this_export")
            self.assertNotIn("derived_data", exported["physical_interpretation"])
            self.assertNotIn("TQFTPresentation", exported)

    def test_nontrivial_associator_reaches_a_separate_interpreted_task(self):
        case = self.cases["quadratic_modular"]
        brief = self.parent / "nontrivial-brief.md"
        fixture_file(brief).write_text("Research a realization using the complete category and its qualified interpretation.\n")
        output = self.parent / "nontrivial-task"
        with patch.object(subprocess, "Popen", side_effect=AssertionError("backend on handoff")):
            lattice_task.prepare_lattice_task(output, category_root=case["root"], brief=brief,
                interpretation_profile=TQFT.FOURTH_ROOT_PROFILE)
        _, files, _ = lattice_task.read_task(output)
        category = json.loads(files["category.json"])
        target = json.loads(files["interpretation.json"])
        self.assertEqual(category["complete_presentation"], case["spec"])
        self.assertEqual(category["physical_interpretation"]["status"], "not_assessed_by_this_export")
        self.assertEqual(target["retained_result_reference"], category["retained_result_reference"])
        self.assertEqual(target["status"], "interpreted")
        self.assertTrue(target["checks"]["nontrivial_associator_in_supplied_gauge"])
        self.assertEqual(target["derived_data"]["chiral_central_charge_mod_8"], 0)
        self.assertEqual({p.name: fixture_file(p).read_bytes() for p in case["root"].iterdir()}, case["files"])
        for profile, selected in ((TQFT.PROFILE, case),
                                  (TQFT.FOURTH_ROOT_PROFILE, self.cases["quadratic"])):
            destination = self.parent / ("unavailable-" + profile)
            with self.assertRaises(tqft_interpretation.InterpretationUnavailable):
                lattice_task.prepare_lattice_task(destination, category_root=selected["root"], brief=brief,
                                                 interpretation_profile=profile)
            self.assertFalse(destination.exists())

    def test_exact_references_bind_original_bytes(self):
        case = self.cases["strict"]
        exported, artifacts = category_input.read_category_input(case["root"])
        self.assertEqual(exported["retained_result_reference"], RECORD.reference(case["record"]))
        self.assertEqual(artifacts[exported["retained_result_reference"]["artifact_id"]],
                         case["files"][RECORD.FILE])
        subject = exported["construction_context"]["subject"]
        self.assertEqual(subject, RECORD.input_reference(case["record"]))
        self.assertEqual(artifacts[subject["artifact_id"]], case["record"].input_bytes)
        self.assertEqual(exact_json.loads_source_json(artifacts[subject["artifact_id"]]),
                         exported["complete_presentation"])

    def test_opt_in_ribbon_profile_reaches_worker_without_inventing_measurements(self):
        from autotqft.realization.legacy_study_test_support import Worker
        from autotqft.realization.comparison_program import finite_quantity_comparison

        case = self.cases['quadratic_modular']
        brief = self.parent / 'signed-profile-brief.md'
        fixture_file(brief).write_text('Physical interpretation input control only.\n')
        old_task, new_task = (self.parent / name for name in ('signed-old-task', 'signed-new-task'))
        with patch.object(subprocess, 'Popen', side_effect=AssertionError('No new computation on retained input')):
            lattice_task.prepare_lattice_task(old_task, category_root=case['root'], brief=brief,
                interpretation_profile=TQFT.SELF_DUAL_PROFILE, allow_uninterpreted=True)
            lattice_task.prepare_lattice_task(new_task, category_root=case['root'], brief=brief,
                interpretation_profile=TQFT.UNITARY_SELF_DUAL_PROFILE)
            old_files = lattice_task.read_task(old_task)[1]
            files = lattice_task.read_task(new_task)[1]
            self.assertEqual(files['category.json'], old_files['category.json'])
            self.assertEqual(json.loads(old_files['interpretation.json'])['status'], 'inapplicable')
            target = json.loads(files['interpretation.json'])
            self.assertEqual(target['status'], 'interpreted')
            worker = Worker(self.parent / 'signed-profile-worker', 'lattice-proposal', new_task)
            answer = worker.dispatch('lattice-proposal.read', {
                'resource': 'inputs/interpretation.json', 'json_path': ['derived_data', 'frobenius_schur_indicators']})
            self.assertEqual(json.loads(answer['text']), target['derived_data']['frobenius_schur_indicators'])
            self.assertIn(-1, json.loads(answer['text']))
            worker.checkpoint()
            comparison = finite_quantity_comparison('closed_surface_dimension', target, {'prefixes': []},
                {'instance': {'shape': [3, 3], 'periodic': [True, True]}})
            self.assertEqual(comparison['predicted_dimension'], 4)
            self.assertIsNone(comparison['ground_state_degeneracy'])
            self.assertEqual(comparison['hypothesis_analysis']['status'], 'prefix_not_returned')
            absent = finite_quantity_comparison('tee_gamma', target,
                {'request': {'kind': 'tee'}, 'status': 'unavailable'}, {})
            self.assertEqual(absent['status'], 'observation_unavailable')
        self.assertEqual({p.name: fixture_file(p).read_bytes() for p in case['root'].iterdir()}, case['files'])

    def test_general_pointed_profile_reaches_actual_worker_from_complete_proofs(self):
        from autotqft.realization.legacy_study_test_support import Worker
        from autotqft.realization.comparison_program import finite_quantity_comparison

        case = self.cases['z2_z4']
        brief = self.parent / 'pointed-brief.md'
        brief.write_text('Read conditional pointed predictions, without a numerical allocation.\n')
        for name, root in (('retained', case['root']), ('primary', case['root'])):
            task = self.parent / ('pointed-' + name)
            with patch.object(subprocess, 'Popen', side_effect=AssertionError('Read started a backend')):
                lattice_task.prepare_lattice_task(task, category_root=root, brief=brief,
                    interpretation_profile=TQFT.POINTED_PROFILE)
                files = lattice_task.read_task(task)[1]
                category = json.loads(files['category.json'])
                target = json.loads(files['interpretation.json'])
                self.assertEqual(target['status'], 'interpreted', target)
                self.assertEqual(category['complete_presentation'], case['spec'])
                self.assertEqual(target['complete_presentation_reference'], category['construction_context']['subject'])
                worker = Worker(self.parent / ('pointed-worker-' + name), 'lattice-proposal', task)
                for field in ('duals', 'normalized_S', 'twists', 'charge_conjugation'):
                    # Read finite rows explicitly; a paginated text page is not
                    # a complete JSON document for a larger exact matrix.
                    for i, expected in enumerate(target['derived_data'][field]):
                        answer = worker.dispatch('lattice-proposal.read', {
                            'resource': 'inputs/interpretation.json', 'json_path': ['derived_data', field, i]})
                        self.assertEqual(json.loads(answer['text']), expected)
                worker.checkpoint()
                compared = finite_quantity_comparison('closed_surface_dimension', target,
                    {'prefixes': []}, {'instance': {'shape': [3, 3], 'periodic': [True, True]}})
                self.assertEqual(compared['predicted_dimension'], 8)
                self.assertIsNone(compared['ground_state_degeneracy'])
        self.assertEqual({p.name: fixture_file(p).read_bytes() for p in case['root'].iterdir()}, case['files'])

    def test_normal_research_entry_keeps_valid_uninterpreted_nonpointed_category(self):
        from autotqft.realization.legacy_study_test_support import Worker
        calls = []
        def launch(program, task, run):
            calls.append(program)
            worker = Worker(run, program, lattice_task=task)
            interpretation = json.loads(worker.lattice_session.resources['inputs/interpretation.json'])
            self.assertEqual(interpretation['status'], 'unsupported')
            self.assertIsNone(interpretation['derived_data'])
            labels = self.cases['ty']['spec']['labels']
            view = worker.dispatch('lattice-proposal.category_data', {'kind':'fusion', 'labels':[labels[-1]]*2})
            self.assertGreater(len(view['outputs']), 1)
            worker.dispatch('lattice-proposal.decide', {'action': 'stop', 'reason': 'No qualified physical target is inferred from category validity.', 'sources': ['inputs/category.json'], 'stop_kind': 'pause'})
            worker.checkpoint()
            return 0
        result = legacy_study_test_support.run_loop(self.parent / 'normal-uninterpreted-chain',
            sources={'category_root': self.cases['ty']['root']}, initial=True,
            proposal_brief='Investigate microscopic realizations using the complete category.',
            max_check_rounds=1, max_research_rounds=0, max_rounds=0, policy={}, launch=launch)
        self.assertEqual(result['status'], 'research_paused', result)
        self.assertEqual(calls, ['lattice-proposal'])
        self.assertIsNone(result['candidate_summary'])

    def test_supplied_interpretation_binds_the_exact_category_at_normal_entry(self):
        from autotqft.realization.legacy_study_test_support import Worker
        case = self.cases['quadratic_modular']
        target = tqft_interpretation.interpret_retained_category(case['root'], profile=TQFT.FOURTH_ROOT_PROFILE)
        raw = lattice_task.json_text(target).encode()
        calls = []
        def launch(program, task, run):
            calls.append(program)
            worker = Worker(run, program, lattice_task=task)
            self.assertEqual(worker.lattice_session.resources['inputs/interpretation.json'], raw)
            worker.dispatch('lattice-proposal.decide', {'action': 'stop', 'reason': 'Input routing control only.', 'sources': ['inputs/interpretation.json'], 'stop_kind': 'pause'})
            worker.checkpoint()
            return 0
        for selected, expected in ((case, 'research_paused'), (self.cases['strict'], 'stage_incomplete')):
            result = legacy_study_test_support.run_loop(self.parent / ('supplied-chain-' + selected['root'].name),
                sources={'category_root': selected['root']}, initial=True, interpretation=raw,
                proposal_brief='Input association control.', max_check_rounds=1,
                max_research_rounds=0, max_rounds=0, policy={}, launch=launch)
            self.assertEqual(result['status'], expected, result)
        self.assertEqual(calls, ['lattice-proposal'])

    def test_group_context_and_original_construction_artifacts(self):
        for name, case in self.cases.items():
            exported = category_input.export_category_input(case["root"])
            context = exported["construction_context"]
            self.assertEqual(context["subject"], RECORD.input_reference(case["record"]))
            self.assertEqual(exported["presentation_summary"]["completeness"], "complete_N_F_R")
            self.assertEqual(context["relations"], [])
            structures = context["structures"]
            self.assertEqual(len(structures), 3 if name == "ty" else 4)
            for structure in (item for item in structures if item["role"] == "fusion_labels"):
                self.assertEqual(structure["role"], "fusion_labels")
                self.assertEqual(structure["checks"], [scalar_spec.check_finite_abelian_fusion_labels(
                    case["record"].input_bytes, context["subject"], structure["data"])])
            retained = context["recorded_construction"]
            self.assertEqual(retained["availability"], "retained")
            self.assertEqual(category_input.read_category_artifacts(
                case["root"], [exported["retained_result_reference"]]), [case["files"][RECORD.FILE]])
            for ref in retained["references"].values():
                raw, = category_input.read_category_artifacts(case["root"], [ref])
                self.assertIn(raw, case["files"].values())
            raw, = category_input.read_category_artifacts(case["root"],
                [retained["references"]["construction"]])
            information = exact_json.loads_source_json(raw)
            self.assertEqual(information["subject"], context["subject"])
            self.assertNotIn("spec", information["information"])

    def test_exact_structure_reaches_the_existing_input_without_native_work(self):
        for case in self.cases.values():
            with patch.object(subprocess, "Popen", side_effect=AssertionError("export ran native code")):
                exported = category_input.export_category_input(case["root"])
            context = exported["construction_context"]
            structures = {row["role"]: row for row in context["structures"]}
            for role, query in (("invertible_objects", FUSION.invertible_fusion_group),
                                ("adjoint_and_universal_grading", FUSION.fusion_grading),
                                ("double_braiding", category_input.braiding_transparency)):
                row = structures[role]
                self.assertEqual(row["data"], query(case["spec"]))
                self.assertEqual(row["sources"], [context["subject"]])
                self.assertEqual(row["checks"][0]["subject"], context["subject"])
            previous = copy.deepcopy(exported)
            previous["construction_context"]["structures"] = [
                row for row in previous["construction_context"]["structures"] if row["role"] == "fusion_labels"]
            category_input.check_category_input(previous, exported)
        ty = category_input.export_category_input(self.cases["ty"]["root"])
        group, grading = [row["data"] for row in ty["construction_context"]["structures"]
                          if row["role"] in ("invertible_objects", "adjoint_and_universal_grading")]
        self.assertEqual(len(group["simple_labels"]), 4)
        self.assertEqual(len(grading["universal_grading"]["components"]), 2)
        self.assertEqual(grading["adjoint_simple_labels"], group["simple_labels"])
        degrees = dict(grading["universal_grading"]["degree_by_basis_label"])
        table = grading["universal_grading"]["multiplication_table"]
        for a, b, c, multiplicity in ty["complete_presentation"]["N"]:
            if multiplicity:
                self.assertEqual(table[int(degrees[a])-1][int(degrees[b])-1], degrees[c])
        self.assertEqual(ty["physical_interpretation"]["status"], "not_assessed_by_this_export")

    def test_uncomputed_braiding_does_not_change_complete_data_or_hide_errors(self):
        case = self.cases["quadratic"]
        with patch.object(category_input, "braiding_transparency",
                          side_effect=category_input.ExactProductRequiresNative("native required")):
            exported = category_input.export_category_input(case["root"])
        self.assertEqual(exported["complete_presentation"], case["spec"])
        self.assertNotIn("double_braiding", [row["role"] for row in
                         exported["construction_context"]["structures"]])
        self.assertIn("uncomputed", exported["construction_context"]["scope"])
        category_input.check_category_input(exported, category_input.export_category_input(case["root"]))
        current = category_input.export_category_input(case["root"])
        unavailable = category_input.check_category_input(current, exported)
        self.assertEqual([(row["role"], row["status"]) for row in unavailable], [("double_braiding", "uncomputed")])
        for change in ("data", "checks"):
            annotated = copy.deepcopy(current)
            row = annotated["construction_context"]["structures"][-1]
            record = row["data"] if change == "data" else row["checks"][0]
            record["scope"] += " Explanatory wording only."
            self.assertEqual(category_input.check_category_input(current, annotated), [])
        forged = copy.deepcopy(current)
        forged["construction_context"]["structures"][-1]["checks"][0]["status"] = "unchecked"
        with self.assertRaisesRegex(ValueError, "bindings or checks"):
            category_input.check_category_input(forged, exported)
        with patch.object(category_input, "braiding_transparency", side_effect=ValueError("bad data")):
            with self.assertRaisesRegex(ValueError, "bad data"):
                category_input.export_category_input(case["root"])

    def test_recorded_group_coordinates_are_checked_not_trusted(self):
        case = self.cases["z2_z4"]
        exported = category_input.export_category_input(case["root"])
        context = exported["construction_context"]
        stratum = context["recorded_construction"]["references"]["construction"]
        structure, = (item for item in context["structures"] if item["role"] == "fusion_labels")
        self.assertEqual(structure["sources"], [context["subject"], stratum])
        self.assertEqual(structure["data"]["cyclic_orders"], [2, 4])
        self.assertEqual(structure["checks"][0]["checked_products"], 64)
        self.assertTrue(any(x != {"rat": [1, 1]} for x in exported["complete_presentation"]["F"].values()))
        inspected = CATEGORY_PROOF.read(case["root"])
        for mutation in ("wrong-coordinate", "duplicate-label", "wrong-order", "missing", "bool"):
            supplied = copy.deepcopy(inspected)
            body = supplied["construction"]
            if mutation == "wrong-coordinate":
                body["label_coordinates"][0]["coordinate"] = [1, 0]
            elif mutation == "duplicate-label":
                body["label_coordinates"].append(body["label_coordinates"][0])
            elif mutation == "wrong-order":
                body["group_decomposition"] = ["Z/2", "Z/3"]
            elif mutation == "missing":
                body.pop("label_coordinates")
            else:
                body["label_coordinates"][0]["coordinate"] = [False, 0]
            # Only the optional group hint is adversarial here. The unchanged
            # category still has its actual complete positive retained proof.
            with self.subTest(mutation=mutation), patch.object(
                    CATEGORY_PROOF, "read", return_value=supplied):
                changed = category_input.export_category_input(case["root"])
                self.assertEqual(changed["construction_context"]["structures"], context["structures"][1:])
                self.assertEqual(changed["complete_presentation"], exported["complete_presentation"])
                self.assertEqual(changed["retained_result"], exported["retained_result"])

    def test_one_original_record_is_the_complete_proof(self):
        case = self.cases["z2_z4"]
        root = case["root"]
        with patch.object(subprocess, "Popen", side_effect=AssertionError("proof reopen ran a process")):
            record = RECORD.reopen(root / RECORD.FILE)
        self.assertEqual(record.raw, case["files"][RECORD.FILE])
        self.assertEqual(exact_json.loads_source_json(record.input_bytes), case["spec"])
        self.assertEqual({p.name: p.read_bytes() for p in root.iterdir()}, case["files"])
        # An optional address hint is not a second proof or a read prerequisite.
        self.assertEqual(set(case["files"]) - {RECORD.FILE + ".id"},
                         {RECORD.FILE, construction.FILE})
        with tempfile.TemporaryDirectory(prefix="autotqft-proof-only-") as temporary:
            standalone = Path(temporary)
            (standalone / RECORD.FILE).write_bytes(record.raw)
            with patch.object(subprocess, "Popen", side_effect=AssertionError("cold read ran a process")):
                category = category_input.export_category_input(standalone)
            self.assertEqual(category["complete_presentation"], case["spec"])
            self.assertEqual(category["retained_result_reference"], RECORD.reference(record))
            self.assertEqual({p.name: p.read_bytes() for p in standalone.iterdir()},
                             {RECORD.FILE: record.raw})

    def test_worker_validates_once_and_keeps_whole_proof_if_identity_fails(self):
        from autotqft.realization.legacy_study_test_support import Worker
        from autotqft.backends import category_execution
        from autotqft.identity import complete_scalar as identity
        for fail_identity in (False, True):
            with self.subTest(fail_identity=fail_identity):
                root = self.parent / ("worker-failed-id" if fail_identity else "worker-complete")
                worker = Worker(os.fspath(root), "finite-symmetry")
                record, = worker.dispatch("finite-symmetry.propose", {"slots": 1})["candidates"]
                failure = (patch.object(identity, "_run_kernel", side_effect=
                           identity.CompleteScalarIdentityUnavailable("identity failure control"))
                           if fail_identity else contextlib.nullcontext())
                with failure, patch.object(EXECUTION, "resolve_parameter", wraps=EXECUTION.resolve_parameter) as construct, \
                        patch.object(category_execution, "verify_record",
                                     wraps=category_execution.verify_record) as verify:
                    result = worker.dispatch("finite-symmetry.validate", {
                        "candidate_record_id": record["candidate_record_id"]})
                    self.assertEqual(result["outcome"], "verifier_positive")
                    result = worker.dispatch("finite-symmetry.identify", {"validation_ordinal": result["validation_ordinal"]})
                self.assertEqual((construct.call_count, verify.call_count), (1, 1))
                self.assertTrue(result["verification_proved"])
                self.assertEqual(result["complete_verification_root"], "verification/0001")
                with patch.object(subprocess, "Popen", side_effect=AssertionError("reopen repeated computation")):
                    inspected = CATEGORY_PROOF.read(root / result["complete_verification_root"])
                self.assertEqual(inspected["record"].outcome, "PROVED")
                self.assertEqual(worker.ledger["validations"][0]["complete_verification_root"],
                                 result["complete_verification_root"])
                if fail_identity:
                    self.assertEqual((result["outcome"], result["identification"]["status"]), ("verifier_positive", "unresolved"))
                    self.assertEqual(result["identity"], {"status": "not_computed"})
                    self.assertEqual(result["retained_root"], "verification/0001")
                    self.assertIn("CompleteScalarIdentityUnavailable", result["identification"]["reason"])
                else:
                    self.assertEqual(result["outcome"], "verifier_positive_identity_terminal")
                worker.checkpoint()  # the actual dispatch loop persists before receiving
                with patch.object(subprocess, "Popen", side_effect=AssertionError("receiving repeated computation")):
                    exported = category_input.export_category_input(root / result["retained_root"])
                    from autotqft.realization.category_handoff import inspect_category_run
                    received = inspect_category_run(root)
                self.assertEqual(exported["complete_presentation"], self.cases["strict"]["spec"])
                self.assertEqual(received["complete_category_input_ordinals"], [1])
                self.assertEqual(received["positive_validation_ordinals"], [] if fail_identity else [1])

    def test_worker_never_adopts_or_overwrites_a_preexisting_whole_proof(self):
        from autotqft.realization.legacy_study_test_support import Worker
        root = self.parent / "worker-existing-proof"
        worker = Worker(os.fspath(root), "finite-symmetry")
        record, = worker.dispatch("finite-symmetry.propose", {"slots": 1})["candidates"]
        proof = self.cases["z2_z4"]["root"]
        original = RECORD.reopen(proof / RECORD.FILE).raw
        (root / "verification").mkdir()
        (root / "verification" / "0001").symlink_to(proof, target_is_directory=True)
        with patch.object(RECORD, "reopen", side_effect=AssertionError("adopted old proof")):
            result = worker.dispatch("finite-symmetry.validate", {
                "candidate_record_id": record["candidate_record_id"]})
        self.assertEqual(result["outcome"], "unresolved")
        self.assertFalse(result["verification_proved"])
        self.assertIsNone(result["complete_verification_root"])
        self.assertEqual(RECORD.reopen(proof / RECORD.FILE).raw, original)

    def test_explicit_resource_handoff_preserves_original_bytes_and_role_boundary(self):
        from autotqft.realization.legacy_study_test_support import Worker
        from autotqft.realization import lattice_task
        case = self.cases["z2_z4"]
        exported = category_input.export_category_input(case["root"])
        refs = exported["retained_members"]
        resources = [("retained-" + role + ".json", "reference",
                      category_input.read_category_artifacts(case["root"], [ref])[0])
                     for role, ref in refs.items()]
        brief = self.parent / "construction-brief.md"
        fixture_file(brief).write_text("Inspect the supplied mathematical construction; no physical claim is assumed.\n")
        task = self.parent / "construction-task"
        with patch.object(subprocess, "Popen", side_effect=AssertionError("native handoff")), \
                patch.object(lattice_task, "read_category_input",
                             wraps=category_input.read_category_input) as read:
            lattice_task.prepare_lattice_task(task, category_root=case["root"], brief=brief)
            self.assertEqual(read.call_count, 1)
            index = json.loads((fixture_file(task / "construction-context.json")).read_bytes())
            self.assertEqual(index["subject"], exported["construction_context"]["subject"])
            self.assertEqual(index["category_resource"], "category.json")
            self.assertEqual({row["role"]: row["reference"] for row in index["resources"]}, refs)
            self.assertEqual({row["resource"] for row in index["resources"]},
                             {name for name, _kind, _raw in resources})
            self.assertTrue({"retained-solver_request.json", "retained-proposal_bundle.json", "retained-origin.json"}.isdisjoint(
                row["resource"] for row in index["resources"]))
            self.assertNotIn("source_mode", exported)
            worker = Worker(self.parent / "construction-reader", "lattice-proposal", task)
            for name, _kind, expected in resources:
                chunks, offset = [], 0
                while offset is not None:
                    page = worker.dispatch("lattice-proposal.read", {
                        "resource": "inputs/" + name, "offset": offset, "characters": 997})
                    chunks.append(page["text"])
                    offset = page["next_offset"]
                self.assertEqual("".join(chunks).encode("utf-8"), expected)
        with self.assertRaises(ValueError):
            Worker(self.parent / "denied-numerical-reader", "numerical-study", numerical_task=task)
        self.assertEqual({path.name: fixture_file(path).read_bytes() for path in case["root"].iterdir()}, case["files"])

    def test_automatic_resources_fail_before_freezing_on_missing_bytes_or_collision(self):
        brief = self.parent / "missing-resource-brief.md"
        fixture_file(brief).write_text("Inspect original construction data.\n")
        case = self.cases["strict"]
        for name, resources in (("missing-resource-task", ()),
                                ("collision-task", (("construction-context.json", "reference", b"{}"),))):
            output = self.parent / name
            if name.startswith("missing"):
                with patch.object(lattice_task, "read_category_input", side_effect=ValueError("missing bytes")), \
                        self.assertRaisesRegex(ValueError, "missing bytes"):
                    lattice_task.prepare_lattice_task(output, category_root=case["root"], brief=brief)
            else:
                with self.assertRaisesRegex(ValueError, "duplicate resource"):
                    lattice_task.prepare_lattice_task(output, category_root=case["root"], brief=brief,
                                                     resources=resources)
            self.assertFalse(output.exists())
        self.assertEqual({path.name: fixture_file(path).read_bytes() for path in case["root"].iterdir()}, case["files"])

    def test_historical_proposal_reopens_without_reminting_its_category_view(self):
        from autotqft.realization.legacy_study_test_support import Worker
        from autotqft.realization import study_handoff
        case = self.cases["quadratic_modular"]
        current = category_input.export_category_input(case["root"])
        enriched = copy.deepcopy(current)
        enriched["construction_context"]["scope"] = "Additional source context; the historical claims retain their own scope."
        structure = enriched["construction_context"]["structures"][0]
        coordinates = structure["data"]["label_coordinates"]
        coordinates["e1"], coordinates["e2"] = coordinates["e2"], coordinates["e1"]
        structure["sources"].append(enriched["construction_context"]["recorded_construction"]["references"]["construction"])
        structure["checks"] = [scalar_spec.check_finite_abelian_fusion_labels(
            case["record"].input_bytes, enriched["construction_context"]["subject"], structure["data"])]
        legacy = copy.deepcopy(current)
        del legacy["construction_context"]
        del legacy["presentation_summary"]["completeness"]
        del legacy["read_boundary"]["construction"]
        model = (fixture_file(Path(__file__).resolve().parents[3] /
                 "harness/contracts/examples/lattice-v2/binary-cell.json")).read_text()
        for (view, data), representation in product(
                (("current", current), ("historical-view", legacy)), ("reference", "embedded")):
            name = view + "-" + representation
            task, run = self.parent / (name + "-task"), self.parent / (name + "-run")
            lattice_task.freeze_task(task, role="lattice_proposer", files={
                "category.json": ("category", lattice_task.json_text(data).encode()),
                "brief.md": ("brief", b"Category-view compatibility control, no realization claim.")})
            author = Worker(run, "lattice-proposal", lattice_task=task)
            author.dispatch("lattice-proposal.write", {"name": "model.json", "text": model})
            author.dispatch("lattice-proposal.write", {"name": "source.md", "text": "Binary onsite control; no category correspondence."})
            author.dispatch("lattice-proposal.propose", {"model": "model.json", "source": "source.md",
                            "assembly_notes": ["Historical-view transport only."]})
            author.checkpoint()
            proposal_path = run / "lattice/revisions/r0001/proposal.json"
            if representation == "embedded":
                inline_fixture(run / 'lattice')
                # Build the earlier representation explicitly; fresh proposals
                # use references and cannot stand in for a historical fixture.
                embedded = json.loads(fixture_file(proposal_path).read_bytes())
                del embedded["category_resource"]
                del embedded['research_context']
                embedded["category_input"] = copy.deepcopy(data)
                fixture_file(proposal_path).write_text(lattice_task.json_text(embedded))
                # The old producer had no complete ordered payload catalogue.
                # Model its actual recorded format, not a mutation of a newly
                # bound proposal that the current reader must reject.
                del author.lattice_session.ledger['resources']
                record = author.lattice_session.ledger['revisions'][0]
                del record['proposal_binding']
                (fixture_file(proposal_path.parent/'record.json')).write_text(lattice_task.json_text(record))
                author.checkpoint()
            before = {str(p.relative_to(run)): fixture_file(p).read_bytes() for p in fixture_tree(run) }
            with patch.object(subprocess, "Popen", side_effect=AssertionError("native reopen")):
                reopened = study_handoff.reopen_proposal(run, "r0001", case["root"])
                with patch.object(study_handoff, "export_category_input", return_value=enriched):
                    compatible = study_handoff.reopen_proposal(run, "r0001", case["root"])
                self.assertEqual(compatible, reopened)
                with patch.object(category_input, "braiding_transparency",
                                  side_effect=category_input.ExactProductRequiresNative("local arithmetic unavailable")):
                    unavailable = study_handoff.reopen_proposal(run, "r0001", case["root"])
                self.assertEqual(unavailable['context'], reopened['context'])
                self.assertEqual(unavailable["origin"], reopened["origin"])
                if "construction_context" in data:
                    self.assertEqual(unavailable["uncomputed_category_diagnostics"][0]["status"], "uncomputed")
            self.assertEqual(json.loads(reopened['context']['category.json'][1]), data)
            self.assertEqual({str(p.relative_to(run)): fixture_file(p).read_bytes() for p in fixture_tree(run) }, before)
            wrong = copy.deepcopy(current)
            wrong["complete_presentation"]["R"][next(iter(wrong["complete_presentation"]["R"]))] = {"rat": [7, 1]}
            with patch.object(study_handoff, "export_category_input", return_value=wrong), \
                    self.assertRaisesRegex(ValueError, "target"):
                study_handoff.reopen_proposal(run, "r0001", case["root"])
            changed = json.loads(fixture_file(proposal_path).read_bytes())
            if representation == "embedded":
                changed["category_input"]["complete_presentation"]["N"][0][3] = True
            else:
                changed["category_resource"]["sha256"] = "0" * 64
            fixture_file(proposal_path).write_text(lattice_task.json_text(changed))
            with self.assertRaisesRegex(ValueError, "target" if representation == "embedded" else "Changed (research artifact|selected candidate resource)"):
                study_handoff.reopen_proposal(run, "r0001", case["root"])

    def test_category_view_compatibility_rejects_changed_science_and_unqualified_context(self):
        current = category_input.export_category_input(self.cases["quadratic_modular"]["root"])
        changes = [
            (("retained_result_reference", "sha256"), "0" * 64),
            (("retained_result", "scope"), "NF"),
            (("source_candidate",), {"invented": True}),
            (("source_parameter",), {"invented": True}),
            (("complete_presentation", "F"), {}),
            (("complete_presentation", "N", 0, 3), True),
            (("complete_presentation", "N", 0, 3), 1.0),
            (("presentation_summary", "rank"), 3),
            (("physical_interpretation", "status"), "interpreted"),
            (("construction_context", "subject", "sha256"), "0" * 64),
            (("construction_context", "recorded_construction", "references"), {}),
            (("construction_context", "relations"), [{"status": "unqualified"}]),
            (("construction_context", "structures", 0, "role"), "microscopic_symmetry"),
            (("construction_context", "structures", 0, "sources"), []),
            (("construction_context", "structures", 0, "checks", 0, "checked_products"), 1),
            (("construction_context", "structures", 0, "data", "cyclic_orders"), [4]),
            (("construction_context", "structures", 0, "data", "label_coordinates", "e1", 0), True),
            (("construction_context", "structures", 1, "data", "simple_labels"), []),
            (("construction_context", "structures", 1, "checks", 0, "status"), "unchecked"),
            (("construction_context", "structures", 2, "data", "adjoint_simple_labels"), []),
            (("construction_context", "structures", 2, "data", "universal_grading", "faithful"), False),
            (("construction_context", "structures", 3, "data", "transparent_simple_objects"), []),
            (("construction_context", "structures", 3, "checks", 0, "status"), "unchecked"),
        ]
        before = exact_json.canonical_bytes(current)
        for path, value in changes:
            previous = copy.deepcopy(current)
            target = previous
            for key in path[:-1]:
                target = target[key]
            target[path[-1]] = value
            with self.subTest(path=path), self.assertRaises(ValueError):
                category_input.check_category_input(previous, current)
        self.assertEqual(exact_json.canonical_bytes(current), before)
    def test_reopen_needs_no_process_and_preserves_the_retained_root(self):
        for case in self.cases.values():
            with patch.object(subprocess, "Popen", side_effect=AssertionError("backend on export")), \
                    patch.object(EXECUTION, "complete_parameter", side_effect=AssertionError("constructor on export")):
                exported = category_input.export_category_input(case["root"])
                for ref in exported["construction_context"]["recorded_construction"]["references"].values():
                    category_input.read_category_artifacts(case["root"], [ref])
            self.assertEqual({p.name: p.read_bytes() for p in case["root"].iterdir()}, case["files"])

    def test_caller_mutation_cannot_change_a_later_export(self):
        root = self.cases["strict"]["root"]
        first = category_input.export_category_input(root)
        original = exact_json.canonical_bytes(first)
        first["complete_presentation"]["F"].clear()
        first["source_parameter"] = {"invented": True}
        first["construction_context"]["structures"][0]["data"]["cyclic_orders"].clear()
        self.assertEqual(exact_json.canonical_bytes(category_input.export_category_input(root)), original)

    def test_missing_or_corrupt_evidence_is_not_exported(self):
        case = self.cases["strict"]
        for name in (RECORD.FILE, construction.FILE):
            for mutation in ("missing", "changed", "whitespace"):
                with self.subTest(file=name, mutation=mutation):
                    root = self.parent / ("corrupt-" + name + "-" + mutation)
                    shutil.copytree(case["root"], root)
                    path = root / name
                    if mutation == "missing":
                        path.unlink()
                    elif mutation == "whitespace":
                        path.write_bytes(path.read_bytes() + b"\n")
                    else:
                        data = exact_json.loads_source_json(path.read_bytes())
                        if name == RECORD.FILE:
                            data["body"]["checks"][0]["outcome"] = "UNRESOLVED"
                        else:
                            data["subject"]["sha256"] = "0" * 64
                        path.write_bytes(exact_json.source_bytes(data))
                    if mutation == "whitespace" or name == construction.FILE:
                        exported = category_input.export_category_input(root)
                        self.assertEqual(exported["complete_presentation"], case["spec"])
                        self.assertEqual(exported["retained_result"]["outcome"], "PROVED")
                        if name == construction.FILE and mutation != "whitespace":
                            context = exported["construction_context"]["recorded_construction"]
                            self.assertEqual(context["references"], {})
                            self.assertEqual(context["availability"], "unavailable" if mutation == "changed"
                                             else "not_recorded_by_complete_verification")
                    else:
                        with self.assertRaises((OSError, ValueError)):
                            category_input.export_category_input(root)

    def test_cli_views_agree_and_existing_output_is_preserved(self):
        root = self.cases["ty"]["root"]
        output = self.parent / "category.json"
        category_input.main([str(root), "--output", str(output)])
        data = exact_json.loads_exact_json(fixture_file(output).read_text())
        stream = io.StringIO()
        with contextlib.redirect_stdout(stream):
            category_input.main([str(root), "--format", "markdown"])
        markdown = stream.getvalue()
        self.assertIn("## Construction context", markdown)
        embedded = markdown.split("```json\n", 1)[1].rsplit("\n```", 1)[0]
        self.assertEqual(json.loads(embedded), data)
        original = fixture_file(output).read_bytes()
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as rejected:
            category_input.main([str(root), "--output", str(output)])
        self.assertEqual(rejected.exception.code, 2)
        self.assertEqual(fixture_file(output).read_bytes(), original)

    def test_group_summary_and_historical_rendering_keep_the_same_scope(self):
        exported = category_input.export_category_input(self.cases["quadratic"]["root"])
        rendered = category_input.render_category_input(exported)
        self.assertTrue('Structure role: "fusion_labels"' in rendered)
        self.assertTrue('"cyclic_orders": [2, 2]' in rendered)
        self.assertTrue("no F/R, action or physical claim" in rendered)
        self.assertIn('Structure role: "invertible_objects"', rendered)
        self.assertIn('Structure role: "adjoint_and_universal_grading"', rendered)
        del exported["construction_context"]
        self.assertNotIn("## Construction context", category_input.render_category_input(exported))

    def test_invalid_input_leaves_no_success_output(self):
        output = self.parent / "must-not-exist.json"
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as rejected:
            category_input.main([str(self.parent / "absent"), "--output", str(output)])
        self.assertEqual(rejected.exception.code, 2)
        self.assertFalse(output.exists())

    def test_output_cannot_pollute_evidence_even_through_a_directory_alias(self):
        case = self.cases["strict"]
        root = case["root"]
        alias = self.parent / "evidence-alias"
        alias.symlink_to(root, target_is_directory=True)
        for destination in (root, alias):
            with self.subTest(destination=destination.name):
                with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as rejected:
                    category_input.main([str(root), "--output", str(destination / "view.json")])
                self.assertEqual(rejected.exception.code, 2)
        self.assertEqual({p.name: fixture_file(p).read_bytes() for p in root.iterdir()}, case["files"])



class OriginalCompactArchiveTest(unittest.TestCase):
    """Bounded original-reader obligations, separate from current consumers."""

    @classmethod
    def setUpClass(cls):
        from autotqft.evidence import finite_symmetry_test as ARCHIVE
        cls.temporary = tempfile.TemporaryDirectory(prefix="autotqft-original-category-input-")
        cls.addClassCleanup(cls.temporary.cleanup)
        cls.parent = Path(cls.temporary.name)
        from autotqft.evidence import finite_symmetry
        root = ARCHIVE.original_archive("pointed", cls.parent / "original")
        result = finite_symmetry.reopen(root)
        cls.cases = {"strict": {
            "root": root, "result_id": result["result_id"],
            "spec": json.loads((root / "SPEC.json").read_bytes()),
            "files": {p.name: p.read_bytes() for p in root.iterdir()}}}

    def test_original_compact_archive_is_selected_only_without_a_receipt(self):
        from autotqft.evidence import category as CATEGORY, finite_symmetry
        from autotqft.search.programs import retained

        case = self.cases['strict']
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            archive = root / 'original'
            shutil.copytree(case['root'], archive)
            before, _ = category_input.read_category_input(archive)
            worker = SimpleNamespace(run_root=None)
            with patch.dict(os.environ, {'AUTOTQFT_RETAINED_ROOTS': str(root)}), \
                    patch.object(subprocess, 'Popen', side_effect=AssertionError('archive re-executed')):
                selected, = retained.retained_roots(worker, result_ids={case['result_id']},
                    include_proof=True, include_mathematical_inputs=True)
                self.assertEqual(selected['spec'], case['spec'])
                self.assertFalse(selected['complete_proof_only'])
                self.assertNotIn('execution', selected)
                reference = before['construction_context']['subject']
                self.assertEqual(category_input.read_category_artifacts(archive, [reference]),
                                 [case['files']['SPEC.json']])
                (archive / 'RECEIPT.json').symlink_to('missing-receipt')
                self.assertEqual(CATEGORY.marker(archive), 'RECEIPT.json')
                with patch.object(finite_symmetry, 'inspect_retained_result', side_effect=AssertionError('downgrade')):
                    with self.assertRaises((OSError, ValueError)):
                        category_input.export_category_input(archive)
                    listing = retained.list_retained({}, worker, None)
                    self.assertEqual(listing['retained'], [])
                    self.assertEqual(len(listing['unavailable_inputs']), 1)
            self.assertEqual(case['files'], {p.name: p.read_bytes() for p in archive.iterdir()
                                          if p.name != 'RECEIPT.json'})

    def test_retired_v2_storage_never_reconstructs_or_migrates_on_read(self):
        from autotqft.evidence import finite_symmetry
        # Same real positive evidence in the historical storage layout. This
        # is a format control, not a newly claimed historical computation.
        root = self.parent / "legacy-layout"
        shutil.copytree(self.cases["strict"]["root"], root)
        result_path = root / finite_symmetry.RESULT_FILE
        result = json.loads(result_path.read_bytes())
        result["schema"] = "finite-symmetry-verified-category@v2-candidate"
        result["result_id"] = finite_symmetry.ID_PREFIX + hashlib.sha256(
            b"autoTQFT\0finite-symmetry-verified-category@v2\0" +
            exact_json.canonical_bytes(result["body"])).hexdigest()
        result_path.write_bytes(exact_json.canonical_bytes(result))
        for path in root.glob("*.bin"):
            path.unlink()
        original = {path.name: path.read_bytes() for path in root.iterdir()}
        with patch.object(subprocess, "Popen", side_effect=AssertionError("native process")):
            for read in (finite_symmetry.reopen, finite_symmetry.inspect_retained_result,
                         category_input.export_category_input,
                         lambda root: finite_symmetry.read_retained_artifact(
                             root, result["body"]["artifacts"]["complete_presentation"])):
                with self.subTest(reader=read), self.assertRaisesRegex(
                        finite_symmetry.FiniteSymmetryVerifiedCategoryRejected,
                        "producing Git revision"):
                    read(root)
        self.assertEqual({path.name: path.read_bytes() for path in root.iterdir()}, original)


class ExplicitUnitProofTest(unittest.TestCase):
    def test_original_primary_proofs_reach_inventory_and_lattice_task(self):
        from autotqft.realization.legacy_study_test_support import Worker
        from autotqft.completion import deligne
        from autotqft.completion import subcategory

        with tempfile.TemporaryDirectory(prefix="autotqft-unit-proof-test-") as directory:
            root = Path(directory)
            proofs = root / "proofs"
            proofs.mkdir()
            brief = root / "brief.md"
            fixture_file(brief).write_text("Complete-category boundary control; no realization claim.\n")
            for name, coefficient in (("implicit", None), ("explicit", 1), ("contradictory", 2)):
                spec = dict(schema="spec@v3", indexing="multiplicity@v2", ring="unit-control",
                    cat="unit-control", labels=["1"], unit="1", N=[["1", "1", "1", 1]],
                    F={}, R={}, unrecognised=[], multiplicity_free=True)
                if coefficient is not None:
                    spec["F"]["1|1|1|1|1|1|1|1|1|1"] = {"rat": [coefficient, 1]}
                    spec["R"]["1|1|1|1|1"] = {"rat": [1, 1]}
                raw = exact_json.canonical_bytes(spec)
                execution = verify_record(raw, braided=True)
                archive = proofs / name
                archive.mkdir()
                RECORD.retain(execution, archive / RECORD.FILE)
                original = {p.name: p.read_bytes() for p in archive.iterdir()}
                with self.subTest(name=name), patch.object(subprocess, "Popen", side_effect=AssertionError("native read")):
                    if coefficient == 2:
                        self.assertEqual(execution.outcome, "INPUT_INVALID")
                        with self.assertRaisesRegex(ValueError, "positive proof"):
                            category_input.export_category_input(archive)
                        continue
                    self.assertEqual(execution.outcome, "PROVED")
                    exported = category_input.export_category_input(archive)
                    self.assertEqual(exported["complete_presentation"], spec)
                    lattice_task.prepare_lattice_task(root / (name + "-task"), category_root=archive,
                        brief=brief, interpretation_profile=TQFT.PROFILE, allow_uninterpreted=True)
                    self.assertEqual(FUSION.braiding_transparency(spec)["transparent_simple_objects"], ["1"])
                    self.assertEqual(subcategory.subcategory_structure(spec)["total_subcategory_count"], 1)
                    subcategory.restrict_spec(spec, ["1"])
                    deligne.product_spec(spec, spec)
                    self.assertEqual({p.name: fixture_file(p).read_bytes() for p in archive.iterdir()}, original)
            with patch.dict(os.environ, {"AUTOTQFT_RETAINED_ROOTS": str(proofs)}):
                worker = Worker(root / "inventory", "stacking")
                result = worker.dispatch("stacking.list_retained", {"include_structure": True})
                self.assertEqual(len(result["retained"]), 2)
                self.assertEqual(len(result["unavailable_inputs"]), 1)


if __name__ == "__main__":
    unittest.main()
