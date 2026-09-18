#!/usr/bin/env python3
"""Cheap synthetic interruption/adversarial tests for rank4 ring resume v2."""

from __future__ import annotations

import copy
import inspect
import os
from pathlib import Path
import tempfile
from unittest.mock import patch

from autotqft.evidence import exact_json as CI
from autotqft.verification import environment as VERIFY_ENVIRONMENT
import causal_discovery_bounded_rank4_ring_resume_v2 as RESUME
import causal_discovery_bounded_multi_n_runner_core as COHORT
from autotqft.verification import receipt as RECEIPT
from autotqft.evidence import reference as REFERENCE

RANK4 = COHORT.BoundedCohortRunner(4)


def _production_source_binding_control():
    """Exercise real producer/verifier source owners, without solving a ring."""
    contexts = []

    def observe(_environment, *, observation_context, operational_timeout_seconds, repo):
        assert operational_timeout_seconds is None and repo == COHORT.REPO
        contexts.append(observation_context)
        # Only the native observation is simulated. Source factories and the
        # complete production binding path are real, unlike _FakeAdapter below.
        return {"attestation_id": "test-runtime-" + observation_context}

    with patch.object(RESUME.RUNTIME, "observe", observe):
        bindings = RESUME._production_bindings(COHORT.REPO, {}, "0" * 40)
    assert contexts == ["first_positive_solver_process",
                        "archived_proposal_batch_primary_process",
                        "archived_proposal_batch_braided_child_process"]
    assert len(bindings["runtime_contracts"]) == 3
    assert bindings["proposer_components"] and bindings["verifier_components"]
    assert bindings["source_mode"] == "source_blind_discovery"
    cohort = RANK4.load_cohort()
    campaign = RESUME.build_campaign(cohort, bindings)
    assert campaign["body"]["bindings"] == bindings
    assert {r["media_type"] for r in bindings["verifier_components"]} == {
        "application/json", "text/plain"}
    # Source text components are real implementation evidence, not permission
    # to relabel scientific JSON inputs or accept arbitrary media types.
    bad_cohort = copy.deepcopy(cohort)
    bad_cohort["rings"][0]["input_reference"]["media_type"] = "text/plain"
    _must_reject(lambda: RESUME.build_campaign(bad_cohort, bindings))
    bad_bindings = copy.deepcopy(bindings)
    bad_bindings["verifier_components"][0]["media_type"] = "image/png"
    _must_reject(lambda: RESUME.build_campaign(cohort, bad_bindings))


def _production_adapter_controls():
    """Exercise production routing with typed summaries; physical reads are separate."""
    import causal_discovery_bounded_multi_n_runner_core_test as FIX
    parent = FIX._Verification("R4_001", 1, "PROVED", "fusion")
    child = FIX._Verification("R4_001", 1, "PROVED", "braiding", parent)
    fusion = FIX._summary(FIX._Attempt("f", "fusion", [parent], None), [parent], "fusion")[1]
    braided = FIX._summary(FIX._Attempt("r", "braiding", [child], None), [child], "braiding")[1]
    row = {"status": "COMPLETED", "nonterminal_attempt": None, "request_ordinal": 2,
           "parent_verification_ordinal": 1, "parent_proposal_reference": parent.reference,
           "parent_receipt_id": parent.receipt["receipt_id"], "attempt": braided}
    complete = {"body": {"ring_run": {"fusion_attempt": fusion, "braiding_attempts": [row],
                         "cohort_ordinal": 1, "ring_id": "R4_001", "fusion_request_ordinal": 1},
                         "proposer_session_binding": _reference("production-adapter-session")}}
    ring = {"cohort_ordinal": 1, "ring_id": "R4_001", "input_reference": _reference("production-adapter-N")}
    adapter = RESUME._ProductionAdapter(repo=COHORT.REPO, expected_commit="0"*40)
    parent_reference = RECEIPT.document_reference(parent.receipt, primary_only=False)

    def reopen(summary, base, role):
        assert base == "fixture/attempts"
        # Only disk access is mocked. The complete receipt/route check is real
        # and must not be repeated by the enclosing whole-ring reader.
        COHORT.ATTEMPT.validate_verification_summary(summary, role)
        return {"intent": {"body": {
            "invocation_ordinal": 1 if role == "fusion" else 2,
            "source_mode": "source_blind_discovery",
            "producer_session_binding": complete["body"]["proposer_session_binding"],
            "operational_controls": COHORT.COMPLETION.default_operational_controls(),
            "input_artifacts": [ring["input_reference"]] if role == "fusion" else
                               [parent.reference, parent_reference]}}}, {}

    with patch.object(RESUME, "_validate_complete_join"), \
            patch.object(COHORT.ATTEMPT, "reopen_recorded_verifications", side_effect=reopen) as reopened:
        with patch.object(RECEIPT, "validate_scoped", wraps=RECEIPT.validate_scoped) as checked:
            adapter.validate_ring(Path("fixture"), complete, {}, ring)
        assert checked.call_count == 2
        assert [call.args[1:] for call in reopened.call_args_list] == [
            ("fixture/attempts", "fusion"), ("fixture/attempts", "braiding")]
        for key, value in (("status", "UNSUPPORTED"), ("nonterminal_attempt", {}),
                ("request_ordinal", 3), ("parent_verification_ordinal", True),
                ("parent_verification_ordinal", 0), ("parent_receipt_id", "different"),
                ("parent_proposal_reference", _reference("different-parent"))):
            bad = copy.deepcopy(complete)
            bad["body"]["ring_run"]["braiding_attempts"][0][key] = value
            _must_reject(lambda: adapter.validate_ring(Path("fixture"), bad, {}, ring))
        missing = copy.deepcopy(complete)
        missing["body"]["ring_run"]["braiding_attempts"] = []
        _must_reject(lambda: adapter.validate_ring(Path("fixture"), missing, {}, ring))
        # An opened empty R batch remains a recorded return, not an emptiness proof.
        empty = copy.deepcopy(complete)
        empty["body"]["ring_run"]["braiding_attempts"][0]["attempt"].update(
            proposal_ids=[], verification_rows=[])
        adapter.validate_ring(Path("fixture"), empty, {}, ring)
        with patch.object(COHORT.ATTEMPT, "reopen_recorded_verifications", side_effect=MemoryError):
            _must_reject(lambda: adapter.validate_ring(Path("fixture"), complete, {}, ring), MemoryError)
    print("rank4 real-adapter routing: PASS full parent, empty-return, omitted-parent and operational controls")


def _reference(name, schema="synthetic-rank4-ring-resume@v1"):
    raw = CI.canonical_bytes({"name": name})
    return REFERENCE.build(name, schema, raw)


def _bindings(suffix="base"):
    return {
        "repository_commit": "0" * 40,
        "implementation_files": [
            {"relative_path": "prototype/fake-a.py", "byte_count": 1,
             "sha256": "1" * 64},
            {"relative_path": "prototype/fake-b.json", "byte_count": 2,
             "sha256": "2" * 64},
        ],
        "proposer_snapshot_sha256": (
            "3" * 63 + ("3" if suffix == "base" else "4")),
        "proposer_components": [
            {"relative_path": "prototype/fake-proposer.jl", "byte_count": 3,
             "sha256": "5" * 64}],
        "verifier_implementation": _reference("verifier-" + suffix),
        "verifier_components": [_reference("verifier-component-" + suffix)],
        "runtime_contracts": [
            _reference("runtime-proposer-" + suffix),
            _reference("runtime-c4-" + suffix),
            _reference("runtime-c5-" + suffix),
        ],
        "source_mode": "source_blind_discovery",
    }


class _FakeAdapter:
    def __init__(self, *, mismatch=False):
        self.producer_calls = []
        self.validated = []
        self.reverified = []
        self.sp2_calls = 0
        self.mismatch = mismatch

    def guard_paths(self, _output, _prior, _environment):
        pass

    def run_ring(self, destination, campaign, ring, _environment):
        ring_id = ring["ring_id"]
        self.producer_calls.append(ring_id)
        attempt = destination / RESUME.ATTEMPTS_DIRECTORY / (
            "attempt-" + ring_id.lower())
        RESUME.CLOSURE._ensure_directory(os.fspath(attempt / "terminal"))
        raw = CI.canonical_bytes({
            "campaign_id": campaign["campaign_id"],
            "ring_id": ring_id,
            "producer_result": "DETERMINISTIC",
        })
        RESUME.EVIDENCE_FILES.write_bytes_new(
            os.fspath(attempt / "terminal" / "root.json"), raw)
        RESUME.EVIDENCE_FILES.fsync_directory(os.fspath(attempt / "terminal"))
        session_raw = CI.canonical_bytes({
            "ring_id": ring_id, "profile": "synthetic-per-ring-session"})
        session = REFERENCE.build(
            "synthetic-session-" + ring_id,
            COHORT.PROPOSAL_ADAPTER.SNAPSHOT_SCHEMA, session_raw)
        ring_run = {
            "cohort_ordinal": ring["cohort_ordinal"],
            "ring_id": ring_id,
            "fusion_request_ordinal": 1,
            "fusion_attempt": {
                "synthetic_gate_receipt": "C4-" + ring_id,
                "proposal_ids": [],
            },
            "braiding_attempts": [],
        }
        return ring_run, session

    def validate_ring(self, ring_path, complete, campaign, ring):
        assert complete["body"]["campaign"] == RESUME._document_reference(
            campaign)
        assert complete["body"]["ring_unit"]["ring_id"] == ring["ring_id"]
        assert RESUME._inventory_tree(
            ring_path / RESUME.ATTEMPTS_DIRECTORY) == (
                complete["body"]["attempt_files"])
        self.validated.append(ring["ring_id"])

    def finish_production(self):
        pass

    def reverify_all(
            self, ring_paths, completes, _campaign, _environment):
        assert len(ring_paths) == len(completes) == 10
        rows = [copy.deepcopy(row["body"]["ring_run"])
                for row in completes]
        self.reverified.extend(row["ring_id"] for row in rows)
        if self.mismatch:
            rows[0]["fusion_attempt"]["synthetic_gate_receipt"] += "-DRIFT"
        return rows, []

    def run_sp2(self, validity, live_survivors, _environment):
        assert validity["body"]["all_c4_c5_reexecuted_after_reopen"] is True
        assert live_survivors == []
        self.sp2_calls += 1
        return []

    def check_current(self, _campaign, _environment):
        pass

def _prepare_interrupted(prior, campaign, prefix_count=3):
    output = RESUME._require_fresh_output(prior)
    RESUME._publish_archive(campaign, output / RESUME.CAMPAIGN_DIRECTORY)
    producer = _FakeAdapter()
    rings = campaign["body"]["cohort"]["rings"]
    for ring in rings[:prefix_count]:
        destination = output / RESUME.RINGS_DIRECTORY / ring["ring_id"]
        RESUME.CLOSURE._ensure_directory(os.fspath(destination))
        RESUME.CLOSURE._ensure_directory(os.fspath(
            destination / RESUME.ATTEMPTS_DIRECTORY))
        run, session = producer.run_ring(destination, campaign, ring, {})
        complete = RESUME._ring_complete_document(
            campaign, ring, session, run,
            RESUME._inventory_tree(destination / RESUME.ATTEMPTS_DIRECTORY))
        RESUME._publish_archive(
            complete, destination / RESUME.RING_COMPLETE_DIRECTORY,
            (campaign,))
    # This is an interrupted ring: its bytes are deliberately not trusted or
    # imported because no closed COMPLETE root exists.
    if prefix_count < len(rings):
        incomplete = (
            output / RESUME.RINGS_DIRECTORY / rings[prefix_count]["ring_id"])
        RESUME.CLOSURE._ensure_directory(os.fspath(
            incomplete / RESUME.ATTEMPTS_DIRECTORY / "discard-me"))
        RESUME.EVIDENCE_FILES.write_bytes_new(os.fspath(
            incomplete / RESUME.ATTEMPTS_DIRECTORY / "discard-me" /
            "partial.bin"), b"must-not-be-imported")
    return output


def _must_reject(action, expected=RESUME.BoundedRank4RingResumeRejected):
    try:
        action()
    except expected:
        return
    raise AssertionError("off-contract rank4 resume state was accepted")


def main():
    cohort = RANK4.load_cohort()
    campaign = RESUME.build_campaign(cohort, _bindings())
    assert [row["ring_id"] for row in campaign["body"]["ring_units"]] == list(
        RANK4.cohort_ids)
    for raw in (None, b"", b"{}", b"[]", b"null", bytearray(CI.canonical_bytes(campaign)),
                CI.canonical_bytes(campaign) + b"\n"):
        _must_reject(lambda: RESUME._loads_document(raw))

    # The public route admits data only: no injected adapter, fake verifier,
    # generic publication callback or process-local capability is an input.
    assert set(inspect.signature(RESUME.run).parameters) == {
        "output_dir", "expected_commit", "prior_dir", "repo", "environment"}
    for name in ("_seal_production_routes", "publish_state"):
        assert not hasattr(RESUME, name)

    with tempfile.TemporaryDirectory(
            prefix="autotqft-rank4-ring-resume-test-") as temporary:
        root = Path(temporary)

        # Verdict-inert progress bytes stay in the prior site for inspection,
        # but never perturb a reusable attempt inventory or copied closure.
        inventory_source = root / "inventory-source"
        (inventory_source / "intent").mkdir(parents=True)
        (inventory_source / "intent" / "root.json").write_bytes(b"science")
        (inventory_source / "operational").mkdir()
        progress_path = (
            inventory_source / "operational" / "producer-progress.jsonl")
        progress_path.write_bytes(b'{"elapsed_nanoseconds":1}\n')
        scientific_inventory = RESUME._inventory_tree(inventory_source)
        assert [row["relative_path"] for row in scientific_inventory] == [
            "intent/root.json"]
        progress_path.write_bytes(b'{"elapsed_nanoseconds":999}\n')
        assert RESUME._inventory_tree(inventory_source) == scientific_inventory
        inventory_copy = root / "inventory-copy"
        RESUME._copy_inventory(
            inventory_source, inventory_copy, scientific_inventory)
        assert not (inventory_copy / "operational").exists()

        fake_julia = root / "julia"
        fake_julia.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
        fake_julia.chmod(0o700)
        runtime_depot = root / "runtime-depot"
        runtime_depot.mkdir()
        hostile = {
            key: "/must-not-survive"
            for key in VERIFY_ENVIRONMENT.EXTERNAL_SOURCE_ENVIRONMENT
        }
        hostile.update({
            "KB_DIR": "/must-not-survive",
            "JULIA_BIN": os.fspath(fake_julia),
            "JULIA_DEPOT_PATH": os.path.realpath(runtime_depot),
            "JULIA_CPU_TARGET": "must-not-survive",
        })
        clean = RESUME._source_blind_runtime_environment(hostile, COHORT.REPO)
        assert not (
            set(VERIFY_ENVIRONMENT.EXTERNAL_SOURCE_ENVIRONMENT) |
            {"KB_DIR"}).intersection(clean)
        assert clean["JULIA_VERIFY_PROJECT"] == os.path.realpath(
            os.path.join(COHORT.REPO, "prototype", "jl"))
        assert clean["JULIA_DEPOT_PATH"] == os.path.realpath(runtime_depot)
        assert clean["JULIA_LOAD_PATH"] == "@:@stdlib"
        assert "JULIA_CPU_TARGET" not in clean
        assert all(clean[key] == "1" for key in (
            "JULIA_NUM_THREADS", "OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS",
            "MKL_NUM_THREADS"))
        missing_runtime_output = root / "must-not-exist"
        _must_reject(lambda: (
            RESUME._source_blind_runtime_environment({}, COHORT.REPO),
            RESUME._require_fresh_output(missing_runtime_output)))
        assert not missing_runtime_output.exists()

        fresh_adapter = _FakeAdapter()
        fresh = RESUME._execute_prepublication(
            campaign=campaign, environment={}, output=root / "fresh",
            prior=None, adapter=fresh_adapter)
        assert fresh_adapter.producer_calls == list(RANK4.cohort_ids)
        assert fresh_adapter.reverified == list(RANK4.cohort_ids)
        assert fresh_adapter.sp2_calls == 0
        assert fresh["reused_ring_ids"] == []

        prior = _prepare_interrupted(root / "prior", campaign, 3)
        # Failure to finish checking a prior is not evidence that it changed.
        # The outer scan must preserve exhaustion from both the physical read
        # and complete-ring validation, without starting a replacement run.
        prior_bytes = RESUME._inventory_tree(prior)
        for archive_read in (True, False):
            probe = _FakeAdapter()
            destination = root / ("exhausted-archive" if archive_read else "exhausted-ring")
            owner, name = ((RESUME, "_load_archive") if archive_read else
                           (probe, "validate_ring"))
            with patch.object(owner, name, side_effect=MemoryError):
                _must_reject(lambda: RESUME._execute_prepublication(
                    campaign=campaign, environment={}, output=destination,
                    prior=prior, adapter=probe), MemoryError)
            assert not destination.exists() and probe.producer_calls == []
            assert RESUME._inventory_tree(prior) == prior_bytes
        resume_adapter = _FakeAdapter()
        resumed = RESUME._execute_prepublication(
            campaign=campaign, environment={}, output=root / "resumed",
            prior=prior, adapter=resume_adapter)
        assert resumed["reused_ring_ids"] == list(RANK4.cohort_ids[:3])
        assert resume_adapter.producer_calls == list(RANK4.cohort_ids[3:])
        assert not any(
            (root / "resumed").rglob("partial.bin"))
        assert resume_adapter.reverified == list(RANK4.cohort_ids)
        assert resume_adapter.sp2_calls == 0
        # The fake seam writes operational CAMPAIGN/ring checkpoints, but
        # stops before final validity/result/root publication.  Its in-memory
        # state agrees in full, without a test-only observation envelope/hash.
        for key in ("campaign", "complete_rows", "ring_runs", "live_survivors"):
            assert resumed[key] == fresh[key]
        for output in (root / "fresh", root / "resumed"):
            assert not (output / RESUME.VALIDITY_FILE).exists()
            assert not (output / RESUME.RESULT_FILE).exists()
            assert not (output / RESUME.ROOT_COMPLETE_DIRECTORY).exists()

        # Exact campaign drift rejects the whole prior, never a subset.
        drift = RESUME.build_campaign(cohort, _bindings("drift"))
        _must_reject(lambda: RESUME._execute_prepublication(
            campaign=drift, environment={}, output=root / "drift-output",
            prior=prior, adapter=_FakeAdapter()),
            RESUME.BoundedRank4RingResumeIncompatible)

        # Removing function self-sealing must not broaden actual reuse.
        # Change each source/runtime binding independently, while preserving
        # valid document structure, and check the prior stays byte-identical.
        original_inventory = RESUME._inventory_tree(prior)
        altered = _bindings("drift")
        altered["repository_commit"] = "f" * 40
        altered["implementation_files"][0]["sha256"] = "a" * 64
        altered["proposer_components"][0]["sha256"] = "b" * 64
        for key in ("repository_commit", "implementation_files",
                    "proposer_snapshot_sha256", "proposer_components",
                    "verifier_implementation", "verifier_components",
                    "runtime_contracts"):
            bindings = _bindings()
            bindings[key] = altered[key]
            changed = RESUME.build_campaign(cohort, bindings)
            destination = root / ("changed-" + key)
            adapter = _FakeAdapter()
            _must_reject(lambda: RESUME._execute_prepublication(
                campaign=changed, environment={}, output=destination,
                prior=prior, adapter=adapter),
                RESUME.BoundedRank4RingResumeIncompatible)
            assert adapter.producer_calls == []
            assert adapter.sp2_calls == 0
            assert not destination.exists()
            assert RESUME._inventory_tree(prior) == original_inventory

        # A published COMPLETE root with changed bytes is incompatible, not an
        # excuse to recompute that ring and silently retain ambiguous state.
        first_complete = (
            prior / RESUME.RINGS_DIRECTORY / RANK4.cohort_ids[0] /
            RESUME.RING_COMPLETE_DIRECTORY)
        manifest_id, _raw = RESUME._strict_archive_manifest(first_complete)
        closure = RESUME.CLOSURE.load_archive(
            os.fspath(first_complete), manifest_id, RESUME._archive_registry())
        root_id = closure.root_ids[0]
        object_path = RESUME.CLOSURE._object_path(
            os.fspath(first_complete / "objects"), root_id)
        with open(object_path, "r+b") as handle:
            first = handle.read(1)
            handle.seek(0)
            handle.write(b"[" if first != b"[" else b"{")
            handle.flush()
            os.fsync(handle.fileno())
        _must_reject(lambda: RESUME._execute_prepublication(
            campaign=campaign, environment={}, output=root / "tamper-output",
            prior=prior, adapter=_FakeAdapter()),
            RESUME.BoundedRank4RingResumeIncompatible)

        # Build another clean interruption for remaining adversarial controls.
        prior2 = _prepare_interrupted(root / "prior2", campaign, 2)
        (prior2 / RESUME.RESULT_FILE).write_bytes(b"terminal")
        _must_reject(lambda: RESUME._execute_prepublication(
            campaign=campaign, environment={}, output=root / "final-output",
            prior=prior2, adapter=_FakeAdapter()),
            RESUME.BoundedRank4RingResumeIncompatible)

        prior3 = _prepare_interrupted(root / "prior3", campaign, 1)
        mismatch_adapter = _FakeAdapter(mismatch=True)
        _must_reject(lambda: RESUME._execute_prepublication(
            campaign=campaign, environment={}, output=root / "mismatch-output",
            prior=prior3, adapter=mismatch_adapter))
        assert mismatch_adapter.sp2_calls == 0
        assert mismatch_adapter.reverified == list(RANK4.cohort_ids)

        prior4 = _prepare_interrupted(root / "prior4", campaign, 1)
        extra = prior4 / RESUME.RINGS_DIRECTORY / "UNPLANNED"
        extra.mkdir()
        _must_reject(lambda: RESUME._execute_prepublication(
            campaign=campaign, environment={}, output=root / "extra-output",
            prior=prior4, adapter=_FakeAdapter()),
            RESUME.BoundedRank4RingResumeIncompatible)

        # A stop after the v2 validity write has not entered result/root
        # publication.  All ten COMPLETE producer closures remain eligible;
        # the old validity is ignored and C4/C5+SP2 are freshly rerun.
        stopped = _prepare_interrupted(
            root / "stopped-after-validity", campaign, 10)
        stopped_completes = [RESUME._load_archive(
            stopped / RESUME.RINGS_DIRECTORY / ring_id /
            RESUME.RING_COMPLETE_DIRECTORY)
            for ring_id in RANK4.cohort_ids]
        stopped_runs = [row["body"]["ring_run"] for row in stopped_completes]
        old_validity = RESUME._validity_document(
            campaign, stopped_completes, stopped_runs, [])
        RESUME._write_exact_document(
            stopped / RESUME.VALIDITY_FILE, old_validity)
        retry_adapter = _FakeAdapter()
        retried = RESUME._execute_prepublication(
            campaign=campaign, environment={},
            output=root / "retried-after-validity", prior=stopped,
            adapter=retry_adapter)
        assert retry_adapter.producer_calls == []
        assert retry_adapter.reverified == list(RANK4.cohort_ids)
        assert retry_adapter.sp2_calls == 0
        assert retried["reused_ring_ids"] == list(RANK4.cohort_ids)
        for key in ("campaign", "complete_rows", "ring_runs", "live_survivors"):
            assert retried[key] == fresh[key]
        assert not (root / "retried-after-validity" /
                    RESUME.VALIDITY_FILE).exists()

        # The synthetic prepublication seam still emits no final files.
        # These data documents have no standalone scientific authority;
        # constructing them is not a substitute for the qualified verifier.
        assert "_INJECTION_TOKEN" not in vars(RESUME)
        assert not any("publication_capability" in name
                       for name in vars(RESUME))
        direct_result = RESUME._result_document(old_validity, [])
        root_marker = RESUME._root_complete_document(
            campaign, stopped_completes, old_validity, direct_result, [])
        profile = RESUME._archive_registry()._profiles[RESUME.ROOT_COMPLETE_SCHEMA]
        links = tuple(profile.dependency_extractor(root_marker))
        assert [link.role for link in links] == ["campaign", "validity", "result"] + ["ring_complete"] * 10
        assert [link.occurrence for link in links] == ["campaign", "validity", "result"] + [
            "ring-%02d" % index for index in range(1, 11)]
        assert [link.reference for link in links] == [RESUME._document_reference(document)
            for document in (campaign, old_validity, direct_result, *stopped_completes)]
        # Repeated references are distinct declared occurrences, not deduplicated.
        probe = copy.deepcopy(root_marker)
        probe["body"]["ring_complete_references"][-1] = probe["body"]["ring_complete_references"][0]
        repeated = tuple(profile.dependency_extractor(probe))
        assert repeated[3].reference == repeated[-1].reference
        assert repeated[3].occurrence != repeated[-1].occurrence and len(repeated) == 13
        topology = {
            "frozen_manifest_use": "input_denominator_not_execution_topology",
            "proposer_sessions": "per_ring", "request_ordinals": "ring_local",
            "final_verification": "fresh_shared_c4_c5",
            "final_identity": "single_atomic_sp2_batch",
        }
        assert root_marker["body"]["execution_topology"] == topology
        resumed_marker = RESUME._root_complete_document(
            campaign, stopped_completes, old_validity, direct_result,
            list(RANK4.cohort_ids))
        assert resumed_marker["body"]["execution_topology"] == topology
        assert resumed_marker["body"]["operational_resume"]["mode"] == "SAME_CAMPAIGN_RESUME"
        for field in topology:
            changed = copy.deepcopy(root_marker["body"])
            changed["execution_topology"][field] = "not_the_executed_route"
            _must_reject(lambda: RESUME._mint(RESUME.ROOT_COMPLETE_SCHEMA, changed))
        # The optional declaration does not remint or reinterpret an original
        # completed marker. Reopen its entire old-format archive unchanged.
        legacy_body = copy.deepcopy(root_marker["body"])
        del legacy_body["execution_topology"]
        legacy = RESUME._mint(RESUME.ROOT_COMPLETE_SCHEMA, legacy_body)
        legacy_root = root / "historical-root"
        RESUME._publish_archive(legacy, legacy_root,
            (campaign, *stopped_completes, old_validity, direct_result))
        original_files = RESUME._inventory_tree(legacy_root)
        with patch("subprocess.Popen", side_effect=AssertionError("historical read launched a process")):
            assert RESUME._load_archive(legacy_root) == legacy
        assert RESUME._inventory_tree(legacy_root) == original_files
        for document in (
                campaign, *stopped_completes, old_validity, direct_result,
                root_marker):
            body = document["body"]
            assert body["scientific_authority"] is False
            assert body["execution_authority"] is False
            assert body["identity_authority"] is False
            assert body["result_authority"] is False
        assert old_validity["body"][
            "standalone_durable_validity_authority"] is False
        assert direct_result["body"][
            "standalone_durable_identity_authority"] is False

        # Production path protection is checked before output creation.
        protected_repo = root / "protected-repo"
        protected_repo.mkdir()
        depot = root / "single-depot"
        depot.mkdir()
        protected_output = protected_repo / "scientific-output"
        _must_reject(lambda: RESUME._guard_production_paths(
            protected_output, None, protected_repo,
            {"JULIA_DEPOT_PATH": os.fspath(depot)}))
        assert not protected_output.exists()

    print(
        "rank4 ring resume v2: PASS; complete-prefix producer skip, incomplete "
        "restart, exact drift/tamper/final guard, post-validity producer0 "
        "retry, C4/C5 mismatch fail-closed, fake final publication blocked, "
        "authority-false serialization, prepublication invariance")


if __name__ == "__main__":
    _production_source_binding_control()
    _production_adapter_controls()
    main()
