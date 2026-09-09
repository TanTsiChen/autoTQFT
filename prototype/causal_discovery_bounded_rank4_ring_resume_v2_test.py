#!/usr/bin/env python3
"""Cheap synthetic interruption/adversarial tests for rank4 ring resume v2."""

from __future__ import annotations

import copy
import dis
import inspect
import os
from pathlib import Path
import tempfile

import canonical_identity as CI
import causal_discovery_bounded_rank4_ring_resume_v2 as RESUME
import causal_discovery_bounded_multi_n_runner_core as COHORT
import solver_verifier_contract as CONTRACT

RANK4 = COHORT.BoundedCohortRunner(4)


def _reference(name, schema="synthetic-rank4-ring-resume@v1"):
    raw = CI.canonical_bytes({"name": name})
    return CONTRACT.artifact_reference(name, schema, raw)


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
        RESUME.ARCHIVE._ensure_directory(os.fspath(attempt / "terminal"))
        raw = CI.canonical_bytes({
            "campaign_id": campaign["campaign_id"],
            "ring_id": ring_id,
            "producer_result": "DETERMINISTIC",
        })
        RESUME.ARCHIVE._write_new_fsynced(
            os.fspath(attempt / "terminal" / "root.json"), raw)
        RESUME.ARCHIVE._fsync_directory(os.fspath(attempt / "terminal"))
        session_raw = CI.canonical_bytes({
            "ring_id": ring_id, "profile": "synthetic-per-ring-session"})
        session = CONTRACT.artifact_reference(
            "synthetic-session-" + ring_id,
            COHORT.PROPOSER_CAMPAIGN.SNAPSHOT_SCHEMA, session_raw)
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
        RESUME.ARCHIVE._ensure_directory(os.fspath(destination))
        RESUME.ARCHIVE._ensure_directory(os.fspath(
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
        RESUME.ARCHIVE._ensure_directory(os.fspath(
            incomplete / RESUME.ATTEMPTS_DIRECTORY / "discard-me"))
        RESUME.ARCHIVE._write_new_fsynced(os.fspath(
            incomplete / RESUME.ATTEMPTS_DIRECTORY / "discard-me" /
            "partial.bin"), b"must-not-be-imported")
    return output


def _must_reject(action, expected=RESUME.BoundedRank4RingResumeRejected):
    try:
        action()
    except expected:
        return
    raise AssertionError("off-contract rank4 resume state was accepted")


def _production_local_function_audit(guard):
    cells = dict(zip(
        guard.__code__.co_freevars,
        (cell.cell_contents for cell in guard.__closure__)))
    named = dict(cells["named_internal"])
    pending = list(cells["internal_functions"])
    pending.extend(cells["public_functions"])
    reachable = set()
    visited = set()
    while pending:
        value = pending.pop()
        function = getattr(value, "__wrapped__", value)
        if not inspect.isfunction(function) or id(function) in visited:
            continue
        visited.add(id(function))
        for instruction in dis.get_instructions(function):
            name = instruction.argval
            if instruction.opname != "LOAD_GLOBAL" or name not in vars(RESUME):
                continue
            dependency = vars(RESUME)[name]
            unwrapped = getattr(dependency, "__wrapped__", dependency)
            if (inspect.isfunction(unwrapped) and
                    unwrapped.__module__ == RESUME.__name__):
                reachable.add(name)
                pending.append(dependency)
    return named, reachable


def main():
    cohort = RANK4.load_cohort()
    campaign = RESUME.build_campaign(cohort, _bindings())
    assert [row["ring_id"] for row in campaign["body"]["ring_units"]] == list(
        RANK4.cohort_ids)

    # Public routes bind the private guard itself.  Coordinated replacement
    # of the guard, a named internal leaf, or the validity->SP2 hook is
    # rejected before the replacement is entered.
    entered = []
    original_guard = RESUME._require_production_callpoints
    RESUME._require_production_callpoints = lambda: entered.append("guard")
    try:
        _must_reject(lambda: RESUME.build_campaign(cohort, _bindings()))
    finally:
        RESUME._require_production_callpoints = original_guard
    named_internal, reachable = _production_local_function_audit(
        original_guard)
    # These two globals are the guard and public route themselves; both have
    # separate self-binding checks. There are no exported implementation
    # aliases or separate fake-result producer in the production owner.
    assert reachable - set(named_internal) == {
        "_require_production_callpoints", "build_campaign"}
    assert set(named_internal) - reachable == set()
    for name in sorted(named_internal):
        original = getattr(RESUME, name)
        setattr(
            RESUME, name,
            lambda *_args, _name=name: entered.append(_name))
        try:
            _must_reject(lambda: RESUME.build_campaign(cohort, _bindings()))
        finally:
            setattr(RESUME, name, original)

    # Cached wrapper identity and the code/default contract of the function
    # it actually executes are independently sealed.
    for name in ("_schema_validator", "_archive_registry"):
        wrapped = getattr(RESUME, name).__wrapped__
        original_code = wrapped.__code__
        wrapped.__code__ = (lambda: None).__code__
        try:
            _must_reject(lambda: RESUME.build_campaign(cohort, _bindings()))
        finally:
            wrapped.__code__ = original_code
    original_after = RESUME._ProductionAdapter.after_validity
    RESUME._ProductionAdapter.after_validity = (
        lambda *_args: entered.append("after-validity"))
    try:
        _must_reject(lambda: RESUME.build_campaign(cohort, _bindings()))
    finally:
        RESUME._ProductionAdapter.after_validity = original_after
    original_gate = RESUME._ProductionAdapter._gate
    RESUME._ProductionAdapter._gate = (
        lambda *_args: entered.append("adapter-gate"))
    try:
        _must_reject(lambda: RESUME.build_campaign(cohort, _bindings()))
    finally:
        RESUME._ProductionAdapter._gate = original_gate
    for name in ("prepare", "run", "_ProductionAdapter"):
        original = getattr(RESUME, name)
        setattr(RESUME, name, lambda *_args: entered.append(name))
        try:
            _must_reject(lambda: RESUME.build_campaign(cohort, _bindings()))
        finally:
            setattr(RESUME, name, original)
    for route in (RESUME.prepare, RESUME.run):
        original = route.__kwdefaults__
        route.__kwdefaults__ = {**original, "repo": "changed"}
        try:
            _must_reject(lambda: RESUME.build_campaign(cohort, _bindings()))
        finally:
            route.__kwdefaults__ = original
    cells = dict(zip(original_guard.__code__.co_freevars,
                     (cell.cell_contents for cell in original_guard.__closure__)))
    constant_reader = cells["constants"]
    constant_cells = dict(zip(constant_reader.__code__.co_freevars,
        (cell.cell_contents for cell in constant_reader.__closure__)))
    for name in constant_cells["constant_names"]:
        original = getattr(RESUME, name)
        setattr(RESUME, name, "changed")
        try:
            _must_reject(lambda: RESUME.build_campaign(cohort, _bindings()))
        finally:
            setattr(RESUME, name, original)
    assert entered == []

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
            for key in COHORT.DISCOVERY_CAMPAIGN.EXTERNAL_SOURCE_ENVIRONMENT
        }
        hostile.update({
            "KB_DIR": "/must-not-survive",
            "JULIA_BIN": os.fspath(fake_julia),
            "JULIA_DEPOT_PATH": os.path.realpath(runtime_depot),
            "JULIA_CPU_TARGET": "must-not-survive",
        })
        clean = RESUME._source_blind_runtime_environment(hostile, COHORT.REPO)
        assert not (
            set(COHORT.DISCOVERY_CAMPAIGN.EXTERNAL_SOURCE_ENVIRONMENT) |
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

        # A published COMPLETE root with changed bytes is incompatible, not an
        # excuse to recompute that ring and silently retain ambiguous state.
        first_complete = (
            prior / RESUME.RINGS_DIRECTORY / RANK4.cohort_ids[0] /
            RESUME.RING_COMPLETE_DIRECTORY)
        manifest_id, _raw = RESUME._strict_archive_manifest(first_complete)
        closure = RESUME.ARCHIVE.open_archive_session(
            RESUME._archive_registry()).load(os.fspath(first_complete), manifest_id)
        root_id = closure.root_ids[0]
        object_path = RESUME.ARCHIVE._object_path(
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

        # No caller-visible publication capability exists.  Even a forged
        # adapter can emit only authority-false checkpoints and return internal
        # prepublication state, never validity/result/root files.
        assert "_INJECTION_TOKEN" not in vars(RESUME)
        assert not any("publication_capability" in name
                       for name in vars(RESUME))
        direct_result = RESUME._result_document(old_validity, [])
        root_marker = RESUME._root_complete_document(
            campaign, stopped_completes, old_validity, direct_result, [])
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
    main()
