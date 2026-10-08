"""Whole bounded-cohort accounting, conservative resume and completed-read controls.

Synthetic orchestration cases are not category validity evidence. Native
complete low-rank before/after and interrupted recovery are separately run.
"""
from __future__ import annotations
from contextlib import ExitStack, redirect_stderr
from dataclasses import replace
import io
import copy
import hashlib
import inspect
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

from autotqft.evidence import exact_json as CI, reference as REFERENCE
from autotqft.evidence import category_record as CATEGORY
from autotqft.search import bounded_scalar as CORE

def _reference(name, schema="synthetic-artifact@v1"):
    raw = ("bounded-rank2-synthetic:" + name).encode("utf-8")
    return REFERENCE.build(name, schema, raw)


def _record(raw, outcome, role, parent=None):
    stages = ["intake", "fusion_binding" if parent is not None else "fusion"]
    if role == "braiding":
        stages.append("braiding")
    return CATEGORY.CategoryRecord.build(raw=raw, braided=role == "braiding",
        checks=[dict(stage=stage, outcome=outcome if i == len(stages)-1 else "PROVED",
                     detail="synthetic orchestration control")
                for i, stage in enumerate(stages)],
        runtime={"synthetic": True}, sources={"fixture.py": b"# not scientific evidence"},
        fusion_parent=parent)

class _Verification:
    def __init__(self, ring_id, ordinal, outcome, role, parent=None):
        self.ring_id = ring_id
        self.ordinal = ordinal
        self.role = role
        name = "synthetic-%s-%s-%02d" % (ring_id.lower(), role, ordinal)
        schema = (
            "complete-exact-nf-presentation@v1" if role == "fusion" else
            "complete-exact-nfr-presentation@v1")
        self.reference = _reference(name, schema)
        self.category_record = _record(("bounded-rank2-synthetic:" + name).encode(), outcome, role,
            None if parent is None else parent.category_record)
        self.selection = {"proposal_artifact": copy.deepcopy(self.reference),
                          "origin_ids": ["synthetic-origin-" + name]}


class _Attempt:
    def __init__(self, attempt_id, role, verifications, verifier):
        self.attempt_id = attempt_id
        self.role = role
        self.verifications = tuple(verifications)
        self.proposal_ids = tuple(
            row.reference["artifact_id"] for row in self.verifications)
        self.verifier = verifier

    def verify_many(self, **keywords):
        assert keywords["verifier_session"] is self.verifier
        if not self.verifications:
            assert ("parent_verification" in keywords) == (self.role == "braiding")
            return ()
        if self.role == "fusion":
            assert "parent_verification" not in keywords
            self.verifier.primary_batches += 1
        else:
            assert keywords["parent_verification"] is not None
            self.verifier.child_batches += 1
        return self.verifications


class _Proposer:
    instances = []

    def __init__(self, **_keywords):
        self.request_count = 0
        self.fusion_count = 0
        self.braiding_count = 0
        self.session_id = "synthetic-persistent-proposer-session"
        self.snapshot_manifest_raw = CI.canonical_bytes({
            "schema": "synthetic-proposer-snapshot@v1",
            "session_id": self.session_id,
        })
        self.closed = False
        self.__class__.instances.append(self)

    @property
    def next_request_ordinal(self):
        return self.request_count + 1

    def dispatch(self, mode, ordinal):
        assert ordinal == self.next_request_ordinal
        self.request_count += 1
        if mode == "fusion":
            self.fusion_count += 1
        else:
            self.braiding_count += 1

    def close(self):
        self.closed = True

    @property
    def telemetry(self):
        return {
            "worker_process_started_count": 1,
            "worker_restart_count": 0,
            "worker_poison_count": 0,
            "request_count": self.request_count,
            "fusion_request_count": self.fusion_count,
            "braiding_request_count": self.braiding_count,
        }


class _Verifier:
    instances = []

    def __init__(self, **_keywords):
        self.primary_batches = 0
        self.child_batches = 0
        self.closed = False
        self.__class__.instances.append(self)

    def close(self):
        self.closed = True

    @property
    def telemetry(self):
        return {
            "worker_process_started_count": 1,
            "worker_restart_count": 0,
            "worker_poison_count": 0,
            "primary_batch_count": self.primary_batches,
            "braided_child_batch_count": self.child_batches,
        }


def _summary(attempt, verifications, role):
    assert attempt.role == role
    assert tuple(verifications) == attempt.verifications
    record_raw = ("request:" + attempt.attempt_id).encode("utf-8")
    return {}, {
        "attempt_record_reference": REFERENCE.build(
            attempt.attempt_id,
            CORE.ATTEMPT.RECORD_SCHEMA, record_raw),
        "proposal_bundle": _reference("bundle-" + attempt.attempt_id,
                                      CORE.ATTEMPT.COMPLETION.BUNDLE_SCHEMA),
        "records": [dict(proposal_artifact=row.reference, record=row.category_record.raw.decode())
                    for row in verifications],
    }


def _check_manifest(rank):
    runner = CORE.BoundedCohort(rank)
    assert set(inspect.signature(runner.load_manifest).parameters) == {"path", "repo"}
    assert set(inspect.signature(runner._load_manifest_records).parameters) == {"path", "repo"}
    source_bytes = runner.manifest_path.read_bytes()
    manifest = runner.load_manifest()
    assert manifest == CI.loads_exact_json(source_bytes.decode("utf-8"))
    assert manifest["manifest_id"] == runner.frozen_manifest_id
    assert manifest["manifest_id"] == runner._manifest_identity(manifest["body"])
    assert all(value is False for value in manifest["body"]["authority_boundaries"].values())
    records = runner._load_manifest_records()["records"]
    assert tuple(row["ring_id"] for row in records) == runner.cohort_ids
    assert [row["cohort_ordinal"] for row in records] == list(range(1, runner.record_count + 1))
    assert sum(len(row["source_record"]["N"]) for row in records) == runner.n_row_count
    assert all(row["source_record"]["rank"] == rank for row in records)
    assert [hashlib.sha256(CI.canonical_bytes(row["source_record"])).hexdigest()
            for row in records] == [row["source_record_sha256"]
                for row in manifest["body"]["cohort"]["records"]]

    def reject(action, label):
        try:
            action()
        except (ValueError, TypeError):
            return
        raise AssertionError("frozen manifest accepted " + label)

    with tempfile.TemporaryDirectory(prefix="bounded-manifest-control-") as temporary:
        directory = Path(temporary)
        source_root = directory / "source-only"
        source_root.mkdir()
        shutil.copytree(Path(CORE.REPO, "rings"), source_root / "rings")
        assert not (source_root / "kb").exists() and not (source_root / "sources").exists()
        poisoned = {name: str(directory / ("absent-" + name)) for name in (
            "KB_DIR", "ANYONWIKI_DIR", "GANNONHOEHN_DIR", "KAC_ARCHIVE")}
        with mock.patch.dict(os.environ, poisoned, clear=False):
            assert runner.load_manifest(repo=source_root) == manifest
            assert runner._load_manifest_records(repo=source_root)["records"] == records
        source = source_root / "rings" / f"rings_rank{rank}.json"
        changed_source = CI.loads_exact_json(source.read_text(encoding="utf-8"))
        changed_source["replay"]["rings"][0]["N"][0][3] = 2
        source.write_bytes(CI.canonical_bytes(changed_source))
        reject(lambda: runner.load_manifest(repo=source_root), "changed released N")
        reject(lambda: runner._manifest_source_binding(
            source_root, "../outside.json", "rings@v2"), "an escaping source path")

        changed_path = directory / "changed.json"
        mutations = [
            (lambda d: d["body"]["cohort"]["records"].pop(), "omitted source record"),
            (lambda d: d["body"]["cohort"]["records"].reverse(), "reordered source records"),
            (lambda d: d["body"]["cohort"]["records"].__setitem__(
                1, copy.deepcopy(d["body"]["cohort"]["records"][0])), "duplicate source record"),
            (lambda d: d["body"]["cohort"]["records"][0].__setitem__(
                "source_record_sha256", "f" * 64), "changed source record digest"),
            (lambda d: d["body"]["source_binding"]["rank_file"].__setitem__(
                "sha256", "e" * 64), "changed released rank-file pin"),
            (lambda d: d["body"]["selection_contract"].__setitem__(
                "external_database_used_for_selection", True), "external selection input"),
            (lambda d: d["body"]["selection_contract"].__setitem__(
                "historical_solver_result_used_for_selection", True), "historical solver input"),
            (lambda d: d["body"]["future_execution_contract"].__setitem__(
                "arbitrary_subset_may_claim_cohort_completion", True), "subset authority"),
            (lambda d: d["body"]["future_execution_contract"].__setitem__(
                "timeout_ram_candidate_count_or_rank_scientific_cap_applied", True), "scientific cap"),
            (lambda d: d["body"]["authority_boundaries"].__setitem__(
                "search_execution_authority", True), "execution authority"),
            (lambda d: d["body"].__setitem__("unexpected", 1), "extra body property"),
        ]
        if rank == 4:
            contract = manifest["body"]["future_execution_contract"]
            assert contract["one_atomic_exact_sp2_batch_for_all_retained_occurrences_required"]
            assert contract["empty_survivor_set_must_launch_zero_sp2_processes"]
            assert contract["every_normal_f_return_must_be_preserved"]
            assert contract["every_normal_r_return_must_be_preserved"]
            assert contract["own_canon_result_status_required"] == "PENDING_NOT_EVALUATED"
            assert contract["three_database_result_status_required"] == "NOT_EVALUATED"
            mutations.extend([
                (lambda d: d["body"]["future_execution_contract"].__setitem__(
                    "one_atomic_exact_sp2_batch_for_all_retained_occurrences_required", False),
                    "non-atomic SP2 contract"),
                (lambda d: d["body"]["future_execution_contract"].__setitem__(
                    "own_canon_result_status_required", "EXACT_KNOWN_MATCH"), "own-canon claim"),
                (lambda d: d["body"]["future_execution_contract"].__setitem__(
                    "three_database_result_status_required", "THREE_DATABASE_UNMATCHED"),
                    "three-database claim"),
            ])
        for mutate, label in mutations:
            changed = copy.deepcopy(manifest)
            mutate(changed)
            changed["manifest_id"] = runner._manifest_identity(changed["body"])
            changed_path.write_bytes(CI.canonical_bytes(changed))
            reject(lambda: runner.load_manifest(changed_path), label)
        changed_path.write_bytes(b'{"schema":"x","schema":"y"}')
        reject(lambda: runner.load_manifest(changed_path), "duplicate-key JSON")
        reject(lambda: runner.load_manifest(True), "non-path input")
    assert runner.manifest_path.read_bytes() == source_bytes
    print(f"bounded manifest rank {rank}: complete sources, exact bytes and adversarial controls PASS")


class _SyntheticExecution:
    """Fake only native/physical-attempt boundaries, not the cohort accounting."""
    def __init__(self, runner):
        self.runner = runner
        self.cohort = runner.load_cohort()
        self.attempts = {}
        self.produced = []
        self.replayed = []
        self.identities = []
        self.interrupt_ring = None

    def _store(self, attempt, inputs, keywords):
        proposer = keywords["proposal_session"]
        proposer.dispatch(attempt.role, keywords["invocation_ordinal"])
        summary = _summary(attempt, attempt.verifications, attempt.role)[1]
        record = {"body": {
            "invocation_ordinal": keywords["invocation_ordinal"],
            "producer_session": CI.loads_canonical_document(proposer.snapshot_manifest_raw, "fixture session"),
            "request": {"input_artifacts": inputs,
                "source_mode": "source_blind_discovery",
                "operational_controls": CORE.COMPLETION.default_operational_controls()}}}
        if attempt.role == "braiding":
            parent = next(a for a in self.attempts.values()
                          if a.role == "fusion" and inputs[0]["artifact_id"] in a.proposal_ids)
            parent_summary = _summary(parent, parent.verifications, "fusion")[1]
            parent_record = next(row.category_record for row in parent.verifications
                                  if row.reference == inputs[0])
            record["body"]["parent"] = {"binding": {
                "parent_attempt_id": parent_summary["attempt_record_reference"]["artifact_id"],
                "parent_attempt_record": parent_summary["attempt_record_reference"],
                "parent_proposal_bundle": parent_summary["proposal_bundle"],
                "parent_presentation": inputs[0],
                "positive_parent_record": CATEGORY.reference(parent_record)}}
        path = Path(keywords["base_directory"], "attempt-" + CORE._sha256(attempt.attempt_id.encode()))
        path.mkdir(parents=True)
        CORE.EVIDENCE_FILES.write_bytes_new(path / "fixture.json",
            CI.canonical_bytes({"record": record, "summary": summary}))
        self.attempts[attempt.attempt_id] = attempt
        return attempt

    def fusion(self, reference, _raw, **keywords):
        ring = next(r for r in self.cohort["rings"] if r["input_reference"] == reference)
        if ring["ring_id"] == self.interrupt_ring:
            raise RuntimeError("synthetic producer interruption")
        self.produced.append(ring["ring_id"])
        outcomes = () if ring["cohort_ordinal"] % 3 == 0 else ("PROVED", "PROVED", "DISPROVED")
        rows = [_Verification(ring["ring_id"], i, outcome, "fusion")
                for i, outcome in enumerate(outcomes, 1)]
        return self._store(_Attempt("synthetic-" + ring["ring_id"] + "-F", "fusion", rows,
                           _Verifier.instances[-1]), [reference], keywords)

    def braiding(self, parent, **keywords):
        outcomes = ("PROVED", "PROVED", "DISPROVED") if parent.ordinal == 1 else ()
        rows = [_Verification(parent.ring_id, i, outcome, "braiding", parent)
                for i, outcome in enumerate(outcomes, 1)]
        return self._store(_Attempt(f"synthetic-{parent.ring_id}-R-{parent.ordinal}",
                           "braiding", rows, _Verifier.instances[-1]),
            [parent.reference], keywords)

    def reopen(self, summary, base, role):
        proofs = CORE.ATTEMPT.validate_verification_summary(summary, role)
        path = Path(base, "attempt-" + CORE._sha256(summary["attempt_record_reference"]["artifact_id"].encode()), "fixture.json")
        stored = CORE._read_document(path)
        if stored["summary"] != summary:
            raise ValueError("recorded synthetic summary changed")
        raws = {row["proposal_artifact"]["artifact_id"]: proof.input_bytes
                for row, proof in zip(summary["records"], proofs)}
        return {"record": stored["record"], "category_records": proofs}, raws

    def load(self, base, attempt_id, manifest_id):
        self.replayed.append(attempt_id)
        attempt = self.attempts[attempt_id]
        summary = _summary(attempt, attempt.verifications, attempt.role)[1]
        assert manifest_id == summary["proposal_bundle"]["artifact_id"]
        self.reopen(summary, base, attempt.role)
        return _Attempt(attempt_id, attempt.role, attempt.verifications, _Verifier.instances[-1])

    def identity_inputs(self, occurrences):
        self.identities.append(occurrences)
        rows = []
        for row in occurrences:
            body = {}
            for key, verification in (("fusion", row["fusion_verification"]),
                                      ("braided", row["braided_verification"])):
                attempt = next(a for a in self.attempts.values() if verification in a.verifications)
                summary = _summary(attempt, attempt.verifications, attempt.role)[1]
                selected = summary["records"][attempt.verifications.index(verification)]
                body[key + "_archive_binding"] = CORE._expected_archive_binding(summary, selected)
            rows.append(dict(body, occurrence_id=row["occurrence_id"],
                             braided_raw=row["occurrence_id"].encode()))
        return rows

    def __enter__(self):
        self.stack = ExitStack()
        for target, name, replacement in (
            (CORE, "_resume_bindings", lambda *_: {"synthetic_control_sources": "unchanged"}),
            (CORE.PROPOSAL_ADAPTER, "CausalProposalCampaignSession", _Proposer),
            (CORE.EXECUTION, "CategoryVerificationSession", _Verifier),
            (CORE.ATTEMPT, "supervise_scalar_fusion", self.fusion),
            (CORE.ATTEMPT, "supervise_scalar_braiding", self.braiding),
            (CORE.ATTEMPT, "summarize_verified_attempt", _summary),
            (CORE.ATTEMPT, "reopen_recorded_verifications", self.reopen),
            (CORE.ATTEMPT, "load_completed_attempt", self.load),
            (CORE.ATTEMPT, "reopen_braided_occurrences", self.identity_inputs),
            (CORE.IDENTITY, "compute_complete_scalar_identity_batch",
                lambda raws, *_args, **_kwargs: [{"synthetic": raw.decode()} for raw in raws]),
            (CORE.IDENTITY, "validate_complete_scalar_braided_identity_kernel", lambda _raw, kernel: kernel),
        ):
            self.stack.enter_context(mock.patch.object(target, name, replacement))
        return self

    def __exit__(self, *args):
        return self.stack.__exit__(*args)


class BoundedScalarTests(unittest.TestCase):
    def test_fresh_consumers_exclude_old_object_owners(self):
        script = """
import importlib.abc, sys
forbidden = ("autotqft.verification.closed_object", "autotqft.verification.local_batch",
             "autotqft.search.programs", "autotqft.dshworker")
class Guard(importlib.abc.MetaPathFinder):
    def find_spec(self, fullname, path=None, target=None):
        if any(fullname == name or fullname.startswith(name + ".") for name in forbidden):
            raise AssertionError("retired execution owner imported: " + fullname)
sys.meta_path.insert(0, Guard())
from autotqft.search.scalar_attempt_test import check_python
from autotqft.identity import scalar_quotient
from autotqft.search import bounded_scalar
check_python()
for kind in ("fusion", "braiding"):
    sources = scalar_quotient.snapshot_implementation(kind)[-1]
    assert not any("closed_object.py" in name or "local_batch.py" in name for name in sources)
assert not any(name in sys.modules for name in forbidden)
"""
        completed = subprocess.run([sys.executable, "-B", "-c", script],
            cwd=CORE.REPO, env=dict(os.environ, PYTHONPATH=str(Path(CORE.REPO, "prototype"))),
            capture_output=True, text=True, timeout=60)
        self.assertEqual(completed.returncode, 0, completed.stdout + completed.stderr)

    def test_resume_compares_one_source_and_runtime_record(self):
        with mock.patch.object(CORE.RUNTIME, "observe", return_value={"body": {"runtime": "one"}}) as observe, \
             mock.patch.object(CORE.RUNTIME, "bind_observation", side_effect=AssertionError("duplicate attestation")):
            environment = {}
            first = CORE._resume_bindings(CORE.REPO, environment)
            second = CORE._resume_bindings(CORE.REPO, environment)
            self.assertEqual(first, second)
            self.assertEqual(observe.call_count, 2)
            self.assertTrue(observe.call_args.kwargs["bind_dependencies"])
            self.assertEqual(first["runtime"], {"runtime": "one"})
            self.assertTrue(first["proposer_snapshot"] and first["verifier_sources"] and first["control_sources"])
            observe.return_value = {"body": {"runtime": "changed"}}
            self.assertNotEqual(first, CORE._resume_bindings(CORE.REPO, environment))
            observe.return_value = {"body": {"runtime": "one"}}
            snapshot = CORE.EXECUTION.batch_sources()
            with mock.patch.object(CORE.EXECUTION, "batch_sources",
                    return_value={**snapshot, "changed.py": b"changed"}):
                self.assertNotEqual(first, CORE._resume_bindings(CORE.REPO, environment))
        self.assertNotIn("repository_commit", first)

    def test_frozen_inputs(self):
        for rank, counts in ((2, (1, 4, 5)), (3, (10, 11, 14, 9)),
                             (4, (16, 20, 24, 22, 30, 25, 16, 24, 18, 19))):
            cohort = CORE.BoundedCohort(rank).load_cohort()
            self.assertEqual([len(r["input_spec"]["N"]) for r in cohort["rings"]], list(counts))
            if rank != 2:
                _check_manifest(rank)
        for value in (True, False, 1, 5, "3", None):
            with self.assertRaises(ValueError):
                CORE.BoundedCohort(value)

    def test_complete_shared_pipeline_and_read(self):
        for rank in (2, 3, 4):
            runner = CORE.BoundedCohort(rank)
            with tempfile.TemporaryDirectory() as work, _SyntheticExecution(runner) as engine:
                output = Path(Path(work).resolve(), "result")
                p, v = len(_Proposer.instances), len(_Verifier.instances)
                result = runner.run(output_dir=output, environment={})
                self.assertEqual(engine.produced, list(runner.cohort_ids))
                self.assertEqual((len(_Proposer.instances) - p, len(_Verifier.instances) - v), (1, 1))
                self.assertTrue(_Proposer.instances[-1].closed and _Verifier.instances[-1].closed)
                self.assertEqual(len(engine.identities), 1)
                expected = 2 * sum(r["cohort_ordinal"] % 3 != 0 for r in engine.cohort["rings"])
                self.assertEqual(len(result["identity_occurrences"]), expected)
                self.assertGreater(result["verification_invocations"]["primary_empty_verification_invocation_count"], 0)
                self.assertGreater(result["verification_invocations"]["braided_child_empty_verification_invocation_count"], 0)
                with mock.patch.object(CORE, "_resume_bindings", side_effect=AssertionError("current code")), \
                     mock.patch.object(CORE, "_identity_implementation", side_effect=AssertionError("current identity code")), \
                     mock.patch.object(CORE.COMPLETION, "default_operational_controls", side_effect=AssertionError("current execution defaults")), \
                     mock.patch.object(CORE.ATTEMPT, "supervise_scalar_fusion", side_effect=AssertionError("solver")), \
                     mock.patch.object(CORE.ATTEMPT, "load_completed_attempt", side_effect=AssertionError("verifier")):
                    self.assertEqual(runner.validate_result(result, result_root=output), result)
                for field in CORE._FALSE_AUTHORITIES:
                    bad = copy.deepcopy(result)
                    bad[field] = True
                    with self.assertRaises(ValueError):
                        runner.validate_result(bad, result_root=output)
                bad = copy.deepcopy(result)
                bad[CORE._FALSE_AUTHORITIES[0]] = 0
                with self.assertRaises(ValueError):
                    runner.validate_result(bad, result_root=output)
                for mutate in (lambda d: d["identity_occurrences"].pop(),
                               lambda d: d["ring_completions"].reverse(),
                               lambda d: d["identity_occurrences"].reverse()):
                    bad = copy.deepcopy(result)
                    mutate(bad)
                    with self.assertRaises(ValueError):
                        runner.validate_result(bad, result_root=output)
                with self.assertRaises(ValueError):
                    runner.run(output_dir=Path(Path(work).resolve(), "illegal-resume"), prior_dir=output, environment={})

    def test_interrupted_ring_is_recomputed_complete_rings_reverified(self):
        for rank in (2, 3, 4):
            runner = CORE.BoundedCohort(rank)
            with tempfile.TemporaryDirectory() as work, _SyntheticExecution(runner) as engine:
                prior, output = Path(Path(work).resolve(), "prior"), Path(Path(work).resolve(), "next")
                engine.interrupt_ring = runner.cohort_ids[1]
                with self.assertRaisesRegex(RuntimeError, "interruption"):
                    runner.run(output_dir=prior, environment={})
                incomplete = prior / "rings" / runner.cohort_ids[1]
                (incomplete / "unfinished.txt").write_text("never a category")
                before = {p.relative_to(prior).as_posix(): p.read_bytes()
                          for p in prior.rglob("*") if p.is_file()}
                with mock.patch.object(CORE, "_resume_bindings", return_value={"corrected_code": True}):
                    with self.assertRaises(ValueError):
                        runner.run(output_dir=Path(Path(work).resolve(), "wrong-code"), prior_dir=prior, environment={})
                self.assertFalse(Path(Path(work).resolve(), "wrong-code").exists())
                engine.interrupt_ring = None
                engine.produced.clear()
                result = runner.run(output_dir=output, prior_dir=prior, environment={})
                self.assertEqual(engine.produced, list(runner.cohort_ids[1:]))
                self.assertEqual(len(engine.replayed), 3)  # F and both R returns, including empty.
                self.assertEqual(runner.validate_result(result, result_root=output), result)
                self.assertEqual(before, {p.relative_to(prior).as_posix(): p.read_bytes()
                                          for p in prior.rglob("*") if p.is_file()})
                self.assertFalse((output / "rings" / runner.cohort_ids[1] / "unfinished.txt").exists())

    @unittest.skipUnless(os.environ.get("JULIA_BIN") and os.environ.get("JULIA_VERIFY_PROJECT"),
                         "Selected Julia runtime is required for dependency selection.")
    def test_resume_binds_selected_dependencies_without_gating_completed_reads(self):
        runner = CORE.BoundedCohort(2)
        bind = CORE._resume_bindings
        with tempfile.TemporaryDirectory() as work, _SyntheticExecution(runner) as engine, \
             mock.patch.object(CORE, "_resume_bindings", bind):
            root = Path(work).resolve()
            project = root / "project"
            project.mkdir()
            source = Path(CORE.REPO, "prototype/jl")
            original_project = (source / "Project.toml").read_bytes()
            (project / "Project.toml").write_bytes(original_project)
            original = (source / "Manifest.toml").read_bytes()
            (project / "Manifest.toml").write_bytes(original)
            environment = dict(os.environ, JULIA_VERIFY_PROJECT=str(project))
            ordinary = bind(CORE.REPO, environment)
            version = ordinary["runtime"]["julia_runtime"]["version"]
            manifest = project / ("Manifest-v" + ".".join(version.split(".")[:2]) + ".toml")
            manifest.write_bytes(original)
            self.assertEqual(ordinary, bind(CORE.REPO, environment))
            prior = root / "prior"
            engine.interrupt_ring = runner.cohort_ids[1]
            with self.assertRaisesRegex(RuntimeError, "interruption"):
                runner.run(output_dir=prior, environment=environment)
            prior_bytes = {p.relative_to(prior): p.read_bytes() for p in prior.rglob("*") if p.is_file()}
            engine.interrupt_ring = None
            engine.produced.clear()
            changed, count = re.subn(
                rb'(\[\[deps.AbstractAlgebra\]\](?:(?!\[\[).)*?version = ")[^"]+("\n)',
                rb'\g<1>0.0.0\2', original, count=1, flags=re.S)
            self.assertEqual(count, 1)
            manifest.write_bytes(changed)
            refused = root / "changed-dependencies"
            with self.assertRaisesRegex(CORE.BoundedCohortRejected, "resume"):
                runner.run(output_dir=refused, prior_dir=prior, environment=environment)
            self.assertFalse(refused.exists())
            self.assertEqual(engine.produced, [])
            self.assertEqual(prior_bytes, {p.relative_to(prior): p.read_bytes()
                                          for p in prior.rglob("*") if p.is_file()})
            manifest.write_bytes(original)
            (project / "Project.toml").write_bytes(original_project + b"\n# changed dependency declaration\n")
            with self.assertRaisesRegex(CORE.BoundedCohortRejected, "resume"):
                runner.run(output_dir=refused, prior_dir=prior, environment=environment)
            self.assertFalse(refused.exists())
            self.assertEqual(engine.produced, [])
            (project / "Project.toml").write_bytes(original_project)
            # An unselected manifest must neither authorize nor block reuse.
            (project / "Manifest.toml").write_bytes(b"unused invalid manifest")
            relocated = root / "relocated"
            shutil.copytree(project, relocated)
            self.assertEqual(ordinary, bind(CORE.REPO, dict(environment,
                JULIA_VERIFY_PROJECT=str(relocated))))
            self.assertNotIn(str(project), CI.canonical_json(ordinary))
            output = root / "resumed"
            result = runner.run(output_dir=output, prior_dir=prior, environment=environment)
            self.assertEqual(engine.produced, list(runner.cohort_ids[1:]))
            self.assertEqual(len(engine.replayed), 3)
            manifest.unlink()
            (project / "Manifest.toml").unlink()
            (project / "Project.toml").unlink()
            with mock.patch.object(CORE, "_resume_bindings", side_effect=AssertionError("current dependencies")), \
                 mock.patch.object(CORE.RUNTIME, "observe", side_effect=AssertionError("current runtime")):
                self.assertEqual(runner.validate_result(result, result_root=output), result)

    def test_closed_ring_corruption_and_parent_accounting(self):
        runner = CORE.BoundedCohort(2)
        with tempfile.TemporaryDirectory() as work, _SyntheticExecution(runner) as engine:
            prior = Path(Path(work).resolve(), "prior")
            engine.interrupt_ring = "R2_001"
            with self.assertRaises(RuntimeError):
                runner.run(output_dir=prior, environment={})
            path = prior / "rings" / "R1_001"
            plan = CORE._read_document(prior / CORE.PLAN_FILE)
            complete = CORE._read_document(path / CORE.RING_FILE)
            mutations = [lambda d: d["run"]["braiding_attempts"].pop(),
                lambda d: d["run"]["braiding_attempts"][0]["attempt"]["records"].reverse(),
                lambda d: d["run"].__setitem__("fusion_request_ordinal", True),
                lambda d: d["run"]["braiding_attempts"][0].__setitem__("status", "UNSUPPORTED"),
                lambda d: d["run"]["braiding_attempts"][0].__setitem__("parent_verification_ordinal", True),
                lambda d: d["run"]["braiding_attempts"][0].__setitem__("request_ordinal", 17),
                lambda d: d["attempt_files"].pop(),
                lambda d: d["run"]["fusion_attempt"]["records"].pop()]
            for mutate in mutations:
                bad = copy.deepcopy(complete)
                mutate(bad)
                with self.assertRaises(ValueError):
                    runner._read_ring(path, plan, engine.cohort["rings"][0], bad)
            with mock.patch.object(CORE.ATTEMPT, "reopen_recorded_verifications", side_effect=MemoryError):
                with self.assertRaises(MemoryError):
                    runner._read_ring(path, plan, engine.cohort["rings"][0])
            leaf = next((path / CORE.ATTEMPT_DIRECTORY).rglob("fixture.json"))
            leaf.write_bytes(leaf.read_bytes() + b" ")
            with self.assertRaises(ValueError):
                runner.run(output_dir=Path(Path(work).resolve(), "bad"), prior_dir=prior, environment={})

    def test_atomic_marker_and_identity_failure_leave_no_final_result(self):
        runner = CORE.BoundedCohort(2)
        with tempfile.TemporaryDirectory() as work, _SyntheticExecution(runner) as engine:
            original = CORE._publish_document
            def interrupted(path, document):
                if path.name == CORE.RING_FILE:
                    with mock.patch.object(CORE.os, "link", side_effect=OSError("interrupted marker")):
                        return original(path, document)
                return original(path, document)
            prior = Path(Path(work).resolve(), "unpublished")
            with mock.patch.object(CORE, "_publish_document", interrupted):
                with self.assertRaises(OSError):
                    runner.run(output_dir=prior, environment={})
            self.assertFalse((prior / "rings" / "R1_001" / CORE.RING_FILE).exists())
            engine.produced.clear()
            result = runner.run(output_dir=Path(Path(work).resolve(), "recomputed"), prior_dir=prior, environment={})
            self.assertEqual(engine.produced, list(runner.cohort_ids))
            self.assertTrue(result["identity_occurrences"])
            final_failure = Path(Path(work).resolve(), "identity-failure")
            with mock.patch.object(CORE.IDENTITY, "compute_complete_scalar_identity_batch", return_value=[]):
                with self.assertRaises(ValueError):
                    runner.run(output_dir=final_failure, environment={})
            self.assertFalse((final_failure / CORE.RESULT_FILE).exists())
            self.assertEqual(len(list(final_failure.rglob(CORE.RING_FILE))), 3)
            engine.produced.clear()
            proposer_count = len(_Proposer.instances)
            final = runner.run(output_dir=Path(Path(work).resolve(), "all-complete-recovery"),
                               prior_dir=final_failure, environment={})
            self.assertEqual(engine.produced, [])
            self.assertEqual(len(_Proposer.instances), proposer_count)
            self.assertEqual(len(final["identity_occurrences"]), 4)



def check_native_identity_occurrences():
    """Actual F/R occurrences, complete archive intake, SP2 and read boundaries."""
    import causal_discovery_positive_test as FIXTURE

    def rejects(action, expected=(ValueError, RuntimeError)):
        try:
            action()
        except expected:
            return
        raise AssertionError("invalid complete identity occurrence accepted")

    runner = CORE.BoundedCohort(2)
    n_raw = CI.canonical_bytes(FIXTURE._vec_z2())
    n_reference = REFERENCE.build("identity-vec-z2", "complete-exact-n-presentation@v1", n_raw)
    with tempfile.TemporaryDirectory(prefix="autotqft-identity-occurrences-") as root:
        with CORE.PROPOSAL_ADAPTER.CausalProposalCampaignSession(session_nonce="identity-occurrences") as proposer:
            attempt = CORE.ATTEMPT.supervise_scalar_fusion(n_reference, n_raw, base_directory=root,
                attempt_nonce="identity-fusion", invocation_ordinal=1,
                proposal_session=proposer, source_mode="synthetic_regression")
            with CORE.EXECUTION.CategoryVerificationSession() as verifier:
                parents = tuple(attempt.verify_many(verifier_session=verifier))
                parent_index, fusion = next((i, p) for i, p in enumerate(parents, 1)
                                           if p.category_record.outcome == "PROVED")
                child_attempt = CORE.ATTEMPT.supervise_scalar_braiding(fusion, base_directory=root,
                    attempt_nonce="identity-braiding", invocation_ordinal=2,
                    proposal_session=proposer, source_mode="synthetic_regression")
                children = tuple(child_attempt.verify_many(parent_verification=fusion, verifier_session=verifier))
                selected = [(i, child) for i, child in enumerate(children, 1)
                            if child.category_record.outcome == "PROVED"]
                assert len(selected) >= 2
                # Reproduce the SAME complete F bytes and exact verifier receipt
                # in another attempt. They are not the R occurrence's parent.
                duplicate_attempt = CORE.ATTEMPT.supervise_scalar_fusion(n_reference, n_raw,
                    base_directory=root, attempt_nonce="other-fusion", invocation_ordinal=3,
                    proposal_session=proposer, source_mode="synthetic_regression")
                duplicate = next(p for p in duplicate_attempt.verify_many(verifier_session=verifier)
                                 if p.proposal_id == fusion.proposal_id)
                assert duplicate.category_record.raw == fusion.category_record.raw
            # Actual completed-ring re-verification: reuse the archive, not a
            # verdict or native producer state. This is one ring, not a census.
            ring_one = runner.load_cohort()["rings"][0]
            with CORE.EXECUTION.CategoryVerificationSession() as repeated_verifier:
                run, survivors = runner.verify_ring_attempts(ring_one, base_directory=root,
                    environment=None, verifier=repeated_verifier, proposer=proposer)
                request_count = proposer.telemetry["request_count"]
                replayed, repeated = runner.verify_ring_attempts(ring_one, base_directory=root,
                    environment=None, verifier=repeated_verifier, recorded_run=run)
            assert run == replayed and [row[0] for row in survivors] == [row[0] for row in repeated]
            assert proposer.telemetry["request_count"] == request_count
            with mock.patch("subprocess.Popen", side_effect=AssertionError("completed ring read ran algebra")):
                runner.validate_ring_run(ring_one, run, base_directory=root,
                    session_binding=CORE.ATTEMPT.session_reference(CI.loads_canonical_document(survivors[0][1]._record_raw, "original F request")))
            _, f_summary = CORE.ATTEMPT.summarize_verified_attempt(attempt, parents, "fusion")
            _, r_summary = CORE.ATTEMPT.summarize_verified_attempt(child_attempt, children, "braiding")
            ring = {"ring_id": "R2_001", "cohort_ordinal": 1}
            live = []
            for ordinal, (child_index, child) in enumerate((selected[0], selected[1], selected[0]), 1):
                locator = runner._survivor_locator(ring, parent_index, 1, child_index,
                    fusion.category_record, child.category_record, ordinal)
                live.append((locator, fusion, child))
            runs = [dict(ring, fusion_attempt=f_summary, braiding_attempts=[{"attempt": r_summary}])]
            frozen = {"body": {"survivor_locators": [r[0] for r in live], "ring_runs": runs}}
            def compute(rows=live):
                return runner._identity_phase(frozen, rows, environment=None)
            visible = io.StringIO()
            with mock.patch.object(CORE.IDENTITY, "validate_braided_kernel",
                                   wraps=CORE.IDENTITY.validate_braided_kernel) as checks, \
                 mock.patch.object(CORE.ATTEMPT, "_open_completed_attempt_state",
                                   wraps=CORE.ATTEMPT._open_completed_attempt_state) as archives, \
                 mock.patch.object(CORE.EXECUTION, "verify_record", side_effect=AssertionError("SP2 reran category verification")), \
                 mock.patch("subprocess.Popen", side_effect=AssertionError("selected batch launched native")), \
                 redirect_stderr(visible):
                identities = compute()
            assert checks.call_count == 3 and archives.call_count == 2
            kernels = [row["kernel"] for row in identities]
            assert kernels[0] == kernels[2] != kernels[1]
            events = [CI.loads_exact_json(line.removeprefix("AUTOTQFT_PROGRESS "))
                      for line in visible.getvalue().splitlines()]
            assert all(not any(e[k] for k in ("scientific_authority", "execution_authority",
                        "resume_authority", "standalone_authority")) for e in events)
            assert all(any(e["unit_ordinal"] == i and e["phase"] == "BRAIDED_SPINE_IDENTITY" and
                           e["state"] == "RETURNED" for e in events) for i in range(1, 4))
            class BrokenSink:
                def write(self, _text): raise OSError("broken observer")
                def flush(self): raise OSError("broken observer")
            with redirect_stderr(BrokenSink()):
                assert compute() == identities

            with mock.patch.object(CORE.IDENTITY, "compute_complete_scalar_identity_batch",
                                   side_effect=AssertionError("bad occurrence reached SP2")):
                rejects(lambda: compute([*live[:-1], (live[-1][0], duplicate, live[-1][2])]))
                rejects(lambda: compute([*live[:-1], (live[-1][0], live[-1][2], fusion)]))
                for change in ({"_record_raw": b"{}"}, {"_selection_raw": b"{}"},
                               {"_route": "unsupported"}, {"proposal_id": selected[1][1].proposal_id},
                               {"category_record": selected[1][1].category_record}):
                    rejects(lambda: compute([*live[:-1], (live[-1][0], fusion,
                        replace(live[-1][2], **change))]))
            with mock.patch.object(CORE.ATTEMPT, "reopen_archive_qualified_verifications", side_effect=OSError):
                rejects(compute, (CORE.BoundedCohortUnavailable,))
            with mock.patch.object(CORE.ATTEMPT, "_open_completed_attempt_state", side_effect=MemoryError):
                rejects(compute, (MemoryError,))
            with mock.patch.object(CORE.IDENTITY, "compute_complete_scalar_identity_batch", return_value=[{}]):
                rejects(compute)

            state = CORE.ATTEMPT._open_completed_attempt_state(root, attempt.attempt_id, attempt.batch_manifest_id)
            sibling = next(p for p in attempt.proposal_ids if p != fusion.proposal_id)
            sibling_raw = state["batch_state"]["batch"].artifact_bytes(sibling)
            original_attempt = Path(CORE.ATTEMPT._attempt_directory(root, attempt.attempt_id))
            paths = [p for p in original_attempt.rglob("*")
                     if p.is_file() and p.read_bytes() == sibling_raw]
            assert len(paths) == 1
            path = paths[0]
            path.write_bytes(sibling_raw + b"\n")
            try:
                with mock.patch.object(CORE.IDENTITY, "compute_complete_scalar_identity_batch",
                                       side_effect=AssertionError("unselected corruption reached SP2")):
                    rejects(compute)
            finally:
                path.write_bytes(sibling_raw)
            with redirect_stderr(io.StringIO()):
                assert compute() == identities

            with mock.patch.object(CORE, "_identity_implementation", side_effect=AssertionError("current source")), \
                 mock.patch("subprocess.Popen", side_effect=AssertionError("recorded read ran native")):
                for (locator, _parent, child), identity in zip(live, identities):
                    runner._identity_archive_join(identity, locator, runs)
                    raw = child.category_record.input_bytes
                    assert CORE.IDENTITY.validate_complete_scalar_braided_identity_kernel(raw, identity["kernel"]) == identity["kernel"]
                    for change in ("extra-authority", "subject", "late-kernel", "foreign-occurrence"):
                        bad = copy.deepcopy(identity)
                        if change == "extra-authority": bad["novelty_authority"] = True
                        elif change == "subject": bad["kernel"]["semantic_subject"] = bad["kernel"]["fusion_semantic_parent"]
                        elif change == "late-kernel": bad["kernel"]["joint_character_lattice_rank"] += 1
                        else: bad = copy.deepcopy(identities[1] if identity != identities[1] else identities[0])
                        def validate():
                            runner._identity_archive_join(bad, locator, runs)
                            CORE.IDENTITY.validate_complete_scalar_braided_identity_kernel(raw, bad["kernel"])
                        rejects(validate)
            binding = CORE._identity_implementation()
            for key, value in (("file", "../outside.py"), ("file", "/outside.py"),
                               ("byte_length", True), ("byte_length", -1), ("sha256", "x" * 64)):
                bad = copy.deepcopy(binding)
                bad["files"][0][key] = value
                rejects(lambda: CORE._validate_identity_implementation(bad))
    with mock.patch.object(CORE.ATTEMPT, "_open_completed_attempt_state", side_effect=AssertionError("bad shape opened")):
        assert CORE.ATTEMPT.reopen_braided_occurrences([]) == []
        for bad in ((), [{}], [dict(occurrence_id="x", fusion_verification=1, braided_verification=2)] * 2):
            rejects(lambda: CORE.ATTEMPT.reopen_braided_occurrences(bad))
    print("COMPLETE_ARCHIVE_IDENTITY_PASS occurrences=3 distinct_archives=2 original_parent=true", flush=True)


if __name__ == "__main__":
    unittest.main()
