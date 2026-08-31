#!/usr/bin/env python3
"""Cheap no-Julia qualification for the R4_005 presolve differential."""

from __future__ import annotations

import copy
import json
import os
from pathlib import Path
import tempfile

import canonical_identity as CI
import causal_discovery_rank4_r4_005_presolve_differential_v1_candidate as D
import solver_verifier_causal_category_attempt as ATTEMPT
import solver_verifier_causal_profiled_proposal_campaign_v2_candidate as SESSION
import solver_verifier_causal_proposal_campaign as BASE_SESSION
import solver_verifier_causal_proposal_exact_gb_profile_v4_candidate as EXACT_PROFILE
import solver_verifier_causal_proposal_profile_v3_candidate as PROFILE
import solver_verifier_causal_proposal_toric_profile_v5_candidate as TORIC_PROFILE
import solver_verifier_contract as CONTRACT
import solver_verifier_proposal_adapters_v2_candidate as ADAPTER


def rejects(action, label):
    try:
        action()
    except (ATTEMPT.CausalCategoryAttemptRejected,
            D.PresolveDifferentialRejected,
            SESSION.ProfiledProposalCampaignRejected):
        return
    raise AssertionError("accepted " + label)


def rank_one_n(cat="r4-005-profiled-differential-focused"):
    return {
        "schema": "spec@v3",
        "indexing": "scalar@v1",
        "ring": "R4_005",
        "cat": cat,
        "labels": ["1"],
        "unit": "1",
        "N": [["1", "1", "1", 1]],
        "F": {},
        "R": {},
        "unrecognised": [],
        "multiplicity_free": True,
    }


def scalar_output():
    return {
        "schema": ADAPTER.CATEGORY_OUTPUT_SCHEMA,
        "authority": ADAPTER._OUTPUT_AUTHORITY,
        "mode": "fusion",
        "execution_outcome": "COMPLETED",
        "detail": "focused exact-profile normal return",
        "raw_engine_candidates_seen": 2,
        "complete_presentations": [
            {
                "origin_id": "focused/profiled/point-000001",
                "spec": rank_one_n(),
            },
            {
                "origin_id": "focused/profiled/point-000002",
                "spec": rank_one_n(),
            },
        ],
        "scientific_verdict": "NONE",
        "solution_family_exhaustion_authority": False,
        "empty_locus_authority": False,
        "exact_equivalence_authority": False,
        "category_identity_authority": False,
        "admission_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }


def runtime_fixture(child, expected):
    pinned = expected["package_versions"]
    return {
        "julia_runtime": {
            "implementation": "Julia",
            "version": expected["julia_version"],
        },
        "oscar_environment": {
            "project_identity": "prototype/jl/Project.toml+Manifest.toml",
            "project_toml_sha256": expected["project_toml_sha256"],
            "manifest_toml_sha256": expected["manifest_toml_sha256"],
            "manifest_julia_version": expected["julia_version"],
            "package_versions": {
                name: {"manifest": pinned[name], "runtime": pinned[name]}
                for name in ("Hecke", "Nemo", "Singular")
            } | {
                "Oscar": {
                    "manifest": "NOT_IN_PINNED_MANIFEST",
                    "runtime": "NOT_IN_PINNED_PROJECT",
                }
            },
        },
        "singular_runtime": {
            "julia_package_version": pinned["Singular"],
            "singular_jll_manifest_version": pinned["Singular_jll"],
        },
        "platform": {
            "kernel": "focused",
            "architecture": "focused",
            "word_size_bits": 64,
        },
        "thread_environment": {
            "julia_threads": 1,
            "variables": copy.deepcopy(child["thread_environment"]),
        },
    }


def snapshot(arm):
    sources, rows, digest = SESSION._snapshot_sources()
    expected = SESSION._runtime_expectation(sources)
    child = SESSION._child_profile(arm)
    startup = {
        "schema": SESSION.STARTUP_SCHEMA,
        "profile": child["profile"],
        "arm": arm,
        "profile_sha256": child["profile_sha256"],
        "registry_sha256": child["registry_sha256"],
        "profile_environment": copy.deepcopy(child["profile_environment"]),
        "thread_environment": copy.deepcopy(child["thread_environment"]),
        "runtime": runtime_fixture(child, expected),
        "source_blind": True,
        "diagnostic_only": False,
        "scientific_authority": False,
        "execution_authority": False,
        "coverage_authority": False,
        "identity_authority": False,
        "admission_authority": False,
        "release_authority": False,
        "writer_authority": False,
        "product_authority": False,
        "standalone_authority": False,
    }
    body = SESSION._manifest_body(
        "focused-" + arm, arm, digest, rows, child, startup, expected)
    session_id = "causal-proposal-campaign-session-sha256-" + SESSION._sha256(
        CI.canonical_bytes([
            "autotqft-profiled-proposer-campaign-session@v2", body]))
    document = {
        "schema": SESSION.SNAPSHOT_SCHEMA,
        "session_id": session_id,
        "body": body,
    }
    return SESSION.validate_snapshot_manifest(document)


class FakeProcess:
    def poll(self):
        return None


class FakeExitedProcess:
    def __init__(self, returncode):
        self.returncode = returncode

    def poll(self):
        return self.returncode

    def wait(self, timeout):
        del timeout
        return self.returncode


def fake_profiled_session(arm):
    instance = object.__new__(SESSION.ProfiledCausalProposalCampaignSession)
    instance._closed = False
    instance._poisoned = False
    instance._request_ordinal = 0
    instance._process = FakeProcess()
    instance._snapshot_manifest = snapshot(arm)
    instance._session_id = instance._snapshot_manifest["session_id"]
    instance._snapshot_manifest_raw = CI.canonical_bytes(
        instance._snapshot_manifest)

    def execute(mode, input_raw, *, dispatch_observer=None,
                progress_observer=None):
        assert mode == "fusion"
        assert input_raw == CI.canonical_bytes(rank_one_n())
        assert progress_observer is not None
        if dispatch_observer is not None:
            dispatch_observer()
        instance._request_ordinal = 1
        return scalar_output()

    instance.execute = execute
    return instance


def reference(name, schema, raw=None):
    if raw is None:
        raw = CI.canonical_bytes({"schema": schema, "name": name})
    return CONTRACT.artifact_reference(name, schema, raw), raw


def fake_verifier_batch(items, categorical_profile="fusion_category",
                        environment=None):
    del environment
    assert categorical_profile == "fusion_category"
    values = []
    for subject, subject_raw in items:
        runtime, runtime_raw = reference(
            "focused-runtime", "exact-runtime-attestation@v1")
        implementation, implementation_raw = reference(
            "focused-implementation", "scientific-closed-object-implementation@v1-candidate")
        component, component_raw = reference(
            "focused-component", "python-source@v1", b"focused source\n")
        evidence, evidence_raw = reference(
            "focused-evidence", "scientific-closed-object-kernel@v1-candidate")
        plan = [
            {
                "predicate_id": "contract",
                "cost_class": "C0_contract_bytes",
                "depends_on": [],
                "proposition": "exact-contract-and-indexing@v1",
            },
            {
                "predicate_id": "pentagon",
                "cost_class": "C4_global_coherence",
                "depends_on": ["contract"],
                "proposition": "exact-pentagon-validity@v1",
            },
        ]
        trace = [
            {
                "predicate_id": row["predicate_id"],
                "outcome": "PROVED",
                "evidence_artifacts": [evidence],
            }
            for row in plan]
        receipt = CONTRACT.build_primary_object_receipt(
            subject=subject,
            proposition_profile="fusion-category-validity@v1",
            verification_route_profile="focused-full-c4@v1",
            runtime_contract=runtime,
            implementation=implementation,
            component_closure=[component],
            predicate_plan=plan,
            execution_trace=trace,
            outcome="PROVED")
        receipt_raw = CI.canonical_bytes(receipt)
        artifacts = {
            subject["artifact_id"]: subject_raw,
            runtime["artifact_id"]: runtime_raw,
            implementation["artifact_id"]: implementation_raw,
            component["artifact_id"]: component_raw,
            evidence["artifact_id"]: evidence_raw,
            receipt["receipt_id"]: receipt_raw,
        }
        values.append(ATTEMPT.LOCAL_BATCH.OBJECT.ClosedObjectExecution(
            receipt_raw, artifacts))
    return tuple(values)


class CompletedView:
    def __init__(self, completed):
        self.attempt_id = completed.attempt_id
        self.terminal_manifest_id = completed.terminal_manifest_id


def exercise_arm(temporary, arm, *, persist_verification=True):
    session = fake_profiled_session(arm)
    n_raw = CI.canonical_bytes(rank_one_n())
    n_reference = CONTRACT.artifact_reference(
        "focused-r4-005-n", "complete-exact-n-presentation@v1", n_raw)
    base = os.path.join(temporary, "attempt-" + arm)
    completed = ATTEMPT.supervise_profiled_scalar_fusion(
        n_reference, n_raw, base_directory=base,
        attempt_nonce="focused-" + arm, invocation_ordinal=1,
        proposal_session=session, environment={},
        source_mode="synthetic_regression")
    reopened = ATTEMPT.load_completed_attempt(
        base, completed.attempt_id, completed.terminal_manifest_id)
    assert reopened.terminal["body"]["invocation_topology_profile"] == (
        "profiled-single-f-worker-request@v2-candidate")
    intent = reopened.reopen_intent()
    assert intent["body"]["producer_session_binding"] == (
        CONTRACT.artifact_reference(
            session.session_id, SESSION.SNAPSHOT_SCHEMA,
            session.snapshot_manifest_raw))
    assert intent["body"]["input_artifacts"] == [n_reference]
    original = ATTEMPT.LOCAL_BATCH.execute_primary_batch
    ATTEMPT.LOCAL_BATCH.execute_primary_batch = fake_verifier_batch
    try:
        verified = reopened.verify_many()
    finally:
        ATTEMPT.LOCAL_BATCH.execute_primary_batch = original
    assert len(verified) == 1
    assert verified[0].receipt["body"]["outcome"] == "PROVED"
    if not persist_verification:
        return completed, session.snapshot_manifest, verified[0], None
    directory = Path(temporary) / ("verification-" + arm)
    document, verification_reference = D._persist_verification(
        directory, arm, verified[0])
    assert D._reopen_verification(directory) == document
    assert document["body"]["selected_origin_count"] == 2
    return completed, session.snapshot_manifest, document, verification_reference


def main():
    off_profile, on_profile = PROFILE.validate_exact_pair()
    differences = {
        key for key in off_profile["solver_environment"]
        if off_profile["solver_environment"][key] !=
            on_profile["solver_environment"][key]}
    assert differences == {PROFILE.PRESOLVE_CONTROL}
    mutated = PROFILE.profile_document("presolve_off")
    mutated["solver_environment"][PROFILE.PRESOLVE_CONTROL] = "1"
    assert PROFILE.profile_document("presolve_off") != mutated

    standard, incremental = EXACT_PROFILE.validate_exact_pair()
    assert {
        key for key in standard["solver_environment"]
        if standard["solver_environment"][key] !=
            incremental["solver_environment"][key]
    } == {EXACT_PROFILE.EXACT_GB_CONTROL}
    for arm in EXACT_PROFILE.ARMS:
        strategy_snapshot = snapshot(arm)
        assert strategy_snapshot["body"]["arm"] == arm
        assert strategy_snapshot["body"]["solver_profile"] == (
            EXACT_PROFILE.profile_document(arm))
        assert strategy_snapshot["body"]["solver_profile_reference"] == (
            EXACT_PROFILE.profile_reference(arm))
        assert strategy_snapshot["body"]["child_profile"][
            "experimental_control"] == EXACT_PROFILE.EXACT_GB_CONTROL
    localized, toric = TORIC_PROFILE.validate_toric_successor()
    assert {
        key
        for key in (
            set(localized["solver_environment"]) |
            set(toric["solver_environment"]))
        if localized["solver_environment"].get(key) !=
            toric["solver_environment"].get(key)
    } == {
        TORIC_PROFILE.FULL_DETERMINANT_CONTROL,
        TORIC_PROFILE.BRANCH_VARIABLE_CONTROL,
        TORIC_PROFILE.EXACT_PROBE_CONTROL,
    }
    bounded_localized, bounded_toric = (
        TORIC_PROFILE.validate_toric_successor(TORIC_PROFILE.BOUNDED_ARM))
    assert bounded_localized == localized
    assert {
        key
        for key in (
            set(toric["solver_environment"]) |
            set(bounded_toric["solver_environment"]))
        if toric["solver_environment"].get(key) !=
            bounded_toric["solver_environment"].get(key)
    } == {TORIC_PROFILE.BOUNDED_STAGE_CONTROL}
    for arm in TORIC_PROFILE.ARMS:
        toric_snapshot = snapshot(arm)
        assert toric_snapshot["body"]["solver_profile"] == (
            TORIC_PROFILE.profile_document(arm))
        assert toric_snapshot["body"]["solver_profile_reference"] == (
            TORIC_PROFILE.profile_reference(arm))
    driver_raw = (
        D._HERE / "jl" /
        "scientific_scalar_category_profiled_proposal_campaign_"
        "driver_v2_candidate.jl").read_text(encoding="utf-8")
    campaign_driver_raw = (
        D._HERE / "jl" /
        "scientific_scalar_category_proposal_campaign_driver.jl"
    ).read_text(encoding="utf-8")
    progress_helper = "_configure_persistent_solver_progress()"
    assert campaign_driver_raw.count(progress_helper) == 2
    assert "Solve.C4_EXACT_GB_PROGRESS_IO[] = stdout" in campaign_driver_raw
    assert "Solve.C4_NATIVE_PROTOCOL_ENABLED[] = true" in campaign_driver_raw
    assert driver_raw.count(progress_helper) == 1
    assert driver_raw.index(progress_helper) < driver_raw.index(
        "ExactRuntimeProbe.observe_julia_runtime()")
    assert "exact_gb_std" in driver_raw
    assert "exact_gb_incremental_std_v1" in driver_raw
    assert "exact_gb_incremental_coverage_std_v2" in driver_raw
    assert "exact_gb_incremental_term_coverage_std_v3" in driver_raw
    assert "exact_gb_incremental_batch8_std_v4" in driver_raw
    assert "exact_gb_incremental_batch8_mstd_v5" in driver_raw
    assert "exact_gb_incremental_batch4_mstd_v6" in driver_raw
    assert "exact_gb_localized_m1_incremental_std_v7" in driver_raw
    assert "exact_gb_toric_full_determinant_v8" in driver_raw
    assert "exact_gb_toric_full_determinant_bounded_v9" in driver_raw
    assert "exact_backend_equivalence_authority" in driver_raw
    assert "registry = JSON.parse(String(copy(registry_raw)))" in driver_raw
    assert "registry = _read_exact_json(registry_path)" not in driver_raw
    registry_raw = (D._HERE / "theory_boundary_registry.json").read_bytes()
    assert b"\n" in registry_raw
    assert CI.canonical_bytes(json.loads(registry_raw)) != registry_raw

    with tempfile.TemporaryDirectory() as temporary:
        # macOS may spell the system temporary root through /var -> /private/var.
        # The production contract deliberately requires the resolved spelling.
        temporary = os.path.realpath(temporary)
        off_completed, off_snapshot, off_verification, off_reference = (
            exercise_arm(temporary, "presolve_off"))
        on_completed, on_snapshot, on_verification, on_reference = (
            exercise_arm(temporary, "presolve_on"))
        exact_observations = {}
        for arm in EXACT_PROFILE.ARMS:
            exact_completed, exact_snapshot, exact_verification, exact_reference = (
                exercise_arm(temporary, arm))
            assert exact_completed.attempt_id
            assert exact_snapshot["body"]["arm"] == arm
            assert exact_verification["body"]["receipt"]["body"][
                "outcome"] == "PROVED"
            assert exact_verification["body"]["arm"] == arm
            exact_observations[arm] = (
                exact_completed, exact_snapshot, exact_verification,
                exact_reference)
        toric_completed, toric_snapshot, toric_verification, toric_reference = (
            exercise_arm(temporary, TORIC_PROFILE.ARM))
        assert toric_completed.attempt_id
        assert toric_snapshot["body"]["arm"] == TORIC_PROFILE.ARM
        assert toric_verification["body"]["receipt"]["body"][
            "outcome"] == "PROVED"

        # The profiled session cannot enter either ordinary persistent route.
        n_raw = CI.canonical_bytes(rank_one_n())
        n_reference = CONTRACT.artifact_reference(
            "focused-r4-005-n", "complete-exact-n-presentation@v1", n_raw)
        rejects(
            lambda: ATTEMPT.supervise_scalar_fusion(
                n_reference, n_raw, base_directory=os.path.join(temporary, "bad1"),
                attempt_nonce="bad", invocation_ordinal=1,
                proposal_session=fake_profiled_session("presolve_on"),
                environment={}),
            "profiled session through ordinary F route")
        ordinary = object.__new__(BASE_SESSION.CausalProposalCampaignSession)
        rejects(
            lambda: ATTEMPT.supervise_profiled_scalar_fusion(
                n_reference, n_raw, base_directory=os.path.join(temporary, "bad2"),
                attempt_nonce="bad", invocation_ordinal=1,
                proposal_session=ordinary, environment={}),
            "ordinary session through profiled F route")
        assert not os.path.exists(os.path.join(temporary, "bad1"))
        assert not os.path.exists(os.path.join(temporary, "bad2"))

        source_rows = D._source_rows(D._HERE.parent)
        input_context = {
            "manifest_id": "focused-rank4-manifest",
            "manifest_sha256": "0" * 64,
            "reference": n_reference,
        }
        controller_runtime = {"focused_exact_runtime": True}
        commit = "1" * 40
        off_plan = D._arm_plan(
            commit, "presolve_off", input_context, source_rows,
            controller_runtime)
        on_plan = D._arm_plan(
            commit, "presolve_on", input_context, source_rows,
            controller_runtime)
        bounded_toric_plan = D._arm_plan(
            commit, TORIC_PROFILE.BOUNDED_ARM, input_context, source_rows,
            controller_runtime)
        assert bounded_toric_plan["body"]["solver_profile"] == (
            TORIC_PROFILE.profile_document(TORIC_PROFILE.BOUNDED_ARM))
        assert bounded_toric_plan["body"]["solver_profile_reference"] == (
            TORIC_PROFILE.profile_reference(TORIC_PROFILE.BOUNDED_ARM))
        startup_session = object.__new__(
            SESSION.ProfiledCausalProposalCampaignSession)
        startup_session._process = FakeExitedProcess(7)
        startup_session._stderr_path = os.path.join(
            temporary, "focused-startup.stderr.log")
        startup_stderr = b"focused profiled startup failure\n"
        Path(startup_session._stderr_path).write_bytes(startup_stderr)
        startup_observation = (
            startup_session._startup_failure_observation())
        assert startup_observation == {
            "wait_status_kind": "EXIT_CODE",
            "process_returncode": 7,
            "exit_code": 7,
            "signal_number": None,
            "stderr_raw": startup_stderr,
        }
        startup_exception = SESSION.ProfiledProposalCampaignUnavailable(
            "focused startup failure",
            startup_failure=startup_observation)
        startup_observation["stderr_raw"] = b"mutated caller bytes"
        assert startup_exception.startup_failure["stderr_raw"] == startup_stderr
        startup_output = Path(temporary) / "startup-failure-output"
        startup_output.mkdir()
        D._write_json(startup_output / "plan.json", off_plan)
        startup_failure = D._persist_startup_failure(
            startup_output, off_plan, "presolve_off",
            startup_exception.startup_failure)
        assert startup_failure["schema"] == D.STARTUP_FAILURE_SCHEMA
        assert startup_failure["body"]["wait_status_kind"] == "EXIT_CODE"
        assert startup_failure["body"]["stderr"]["sha256"] == (
            D._sha256(startup_stderr))
        assert (startup_output / "worker-startup.stderr.log").read_bytes() == (
            startup_stderr)
        assert (startup_output / "WORKER_STARTUP_FAILURE.json").is_file()
        assert not (startup_output / "result.json").exists()
        assert not (startup_output / "COMPLETE.json").exists()
        assert all(
            startup_failure["body"][field] is False
            for field in D._AUTHORITY_FIELDS)
        invalid_startup = copy.deepcopy(startup_exception.startup_failure)
        invalid_startup["exit_code"] = True
        rejects(
            lambda: D._startup_failure_document(
                off_plan, "presolve_off", invalid_startup),
            "bool startup exit code")
        off_rows = [{
            "directory": "verification-000001",
            "reference": off_reference,
            "proposal": off_verification["body"]["proposal"],
            "selected_origin_count": 2,
            "receipt": off_verification["body"]["receipt"],
            "receipt_reference": off_verification["body"]["receipt_reference"],
        }]
        on_rows = [{
            "directory": "verification-000001",
            "reference": on_reference,
            "proposal": on_verification["body"]["proposal"],
            "selected_origin_count": 2,
            "receipt": on_verification["body"]["receipt"],
            "receipt_reference": on_verification["body"]["receipt_reference"],
        }]
        off_result = D._arm_result(
            off_plan, off_snapshot, CompletedView(off_completed), off_rows)
        on_result = D._arm_result(
            on_plan, on_snapshot, CompletedView(on_completed), on_rows)
        exact_opened = {}
        for arm in EXACT_PROFILE.ARMS:
            completed, strategy_snapshot, verification, verification_reference = (
                exact_observations[arm])
            strategy_plan = D._arm_plan(
                commit, arm, input_context, source_rows, controller_runtime)
            assert strategy_plan["body"]["solver_profile"] == (
                EXACT_PROFILE.profile_document(arm))
            assert strategy_plan["body"]["solver_profile_reference"] == (
                EXACT_PROFILE.profile_reference(arm))
            strategy_rows = [{
                "directory": "verification-000001",
                "reference": verification_reference,
                "proposal": verification["body"]["proposal"],
                "selected_origin_count": 2,
                "receipt": verification["body"]["receipt"],
                "receipt_reference": verification["body"][
                    "receipt_reference"],
            }]
            strategy_result = D._arm_result(
                strategy_plan, strategy_snapshot, CompletedView(completed),
                strategy_rows)
            assert strategy_result["body"][
                "all_returned_proposals_terminally_proved"] is True
            assert strategy_result["body"][
                "cross_arm_comparison_performed"] is False
            strategy_complete = D._arm_complete(
                strategy_plan, strategy_result)
            assert strategy_complete["body"]["arm"] == arm
            assert strategy_complete["body"]["qualification_authority"] is False
            exact_opened[arm] = {
                "plan": strategy_plan,
                "result": strategy_result,
                "verification_documents": (verification,),
            }
        toric_plan = D._arm_plan(
            commit, TORIC_PROFILE.ARM, input_context, source_rows,
            controller_runtime)
        toric_rows = [{
            "directory": "verification-000001",
            "reference": toric_reference,
            "proposal": toric_verification["body"]["proposal"],
            "selected_origin_count": 2,
            "receipt": toric_verification["body"]["receipt"],
            "receipt_reference": toric_verification["body"][
                "receipt_reference"],
        }]
        toric_result = D._arm_result(
            toric_plan, toric_snapshot, CompletedView(toric_completed),
            toric_rows)
        assert toric_result["body"]["arm"] == TORIC_PROFILE.ARM
        assert toric_result["body"][
            "all_returned_proposals_terminally_proved"] is True
        assert D._arm_complete(toric_plan, toric_result)["body"][
            "qualification_authority"] is False
        off_opened = {
            "plan": off_plan,
            "result": off_result,
            "verification_documents": (off_verification,),
        }
        on_opened = {
            "plan": on_plan,
            "result": on_result,
            "verification_documents": (on_verification,),
        }
        differential_plan = D._differential_plan(
            commit, off_opened, on_opened, source_rows)
        rejects(
            lambda: D._differential_plan(
                commit, exact_opened["exact_gb_std"],
                exact_opened["exact_gb_incremental_std_v1"], source_rows),
            "exact GB arms through presolve comparison")
        differential = D._differential_result(
            differential_plan, off_opened, on_opened)
        assert differential["body"]["comparison_satisfied"] is True
        assert differential["body"]["qualification_authority"] is False
        D._differential_complete(differential_plan, differential)

        changed = copy.deepcopy(on_opened)
        changed["result"]["body"]["proposal_multiset"][0]["multiplicity"] = 3
        mismatch = D._differential_result(
            differential_plan, off_opened, changed)
        assert mismatch["body"]["comparison_satisfied"] is False
        rejects(
            lambda: D._differential_complete(differential_plan, mismatch),
            "nonmatching differential COMPLETE")

        boolean_count = copy.deepcopy(off_result)
        boolean_count["body"]["proposal_count"] = True
        rejects(
            lambda: D._validate_arm_result(boolean_count),
            "bool-as-int proposal count")

        duplicate = copy.deepcopy(off_result)
        duplicate["body"]["verifications"].append(copy.deepcopy(
            duplicate["body"]["verifications"][0]))
        duplicate["body"]["proposal_multiset"].append(copy.deepcopy(
            duplicate["body"]["proposal_multiset"][0]))
        duplicate["body"]["proposal_count"] = 2
        duplicate["result_id"] = D._document_id(
            "r4-005-arm-result-sha256-",
            "autotqft-r4-005-presolve-arm-result@v1",
            duplicate["body"])
        rejects(
            lambda: D._validate_arm_result(duplicate),
            "duplicate durable verification row")

        differential_root = Path(temporary) / "differential-root"
        differential_root.mkdir()
        D._write_json(differential_root / "plan.json", differential_plan)
        D._write_json(differential_root / "result.json", differential)
        precomplete = D._reopen_differential_core(
            differential_root, D._HERE.parent, commit,
            off_opened, on_opened, require_complete=False)
        assert precomplete["complete"] is None
        complete = D._differential_complete(
            differential_plan, differential)
        D._write_json(differential_root / "COMPLETE.json", complete)
        reopened_differential = D._reopen_differential_core(
            differential_root, D._HERE.parent, commit,
            off_opened, on_opened, require_complete=True)
        assert reopened_differential["complete"] == complete

        direct = Path(temporary) / "direct-directory"
        direct.mkdir()
        indirect = Path(temporary) / "indirect-directory"
        indirect.symlink_to(direct, target_is_directory=True)
        rejects(
            lambda: D._direct_directory(
                indirect, "focused indirect directory"),
            "symlinked durable directory")

    # Direct replacement of a bound scientific leaf is rejected pre-entry.
    original = PROFILE.profile_document
    entered = []

    def forged(*args, **kwargs):
        entered.append((args, kwargs))
        return original(*args, **kwargs)

    PROFILE.profile_document = forged
    try:
        rejects(D._require_callpoints, "profile function replacement")
    finally:
        PROFILE.profile_document = original
    assert entered == []
    D._require_callpoints()

    original_toric = TORIC_PROFILE.profile_document
    toric_entered = []

    def forged_toric(*args, **kwargs):
        toric_entered.append((args, kwargs))
        return original_toric(*args, **kwargs)

    TORIC_PROFILE.profile_document = forged_toric
    try:
        rejects(D._require_callpoints, "toric profile function replacement")
    finally:
        TORIC_PROFILE.profile_document = original_toric
    assert toric_entered == []
    D._require_callpoints()

    original_exact = EXACT_PROFILE.profile_document
    exact_entered = []

    def forged_exact(*args, **kwargs):
        exact_entered.append((args, kwargs))
        return original_exact(*args, **kwargs)

    EXACT_PROFILE.profile_document = forged_exact
    try:
        rejects(D._require_callpoints, "exact profile function replacement")
    finally:
        EXACT_PROFILE.profile_document = original_exact
    assert exact_entered == []
    D._require_callpoints()
    assert D._parser().parse_args([
        "--run-arm", "exact_gb_incremental_std_v1",
    ]).run_arm == "exact_gb_incremental_std_v1"
    assert D._parser().parse_args([
        "--run-arm", "exact_gb_incremental_coverage_std_v2",
    ]).run_arm == "exact_gb_incremental_coverage_std_v2"
    assert D._parser().parse_args([
        "--run-arm", "exact_gb_incremental_term_coverage_std_v3",
    ]).run_arm == "exact_gb_incremental_term_coverage_std_v3"
    assert D._parser().parse_args([
        "--run-arm", "exact_gb_incremental_batch8_std_v4",
    ]).run_arm == "exact_gb_incremental_batch8_std_v4"
    assert D._parser().parse_args([
        "--run-arm", "exact_gb_incremental_batch8_mstd_v5",
    ]).run_arm == "exact_gb_incremental_batch8_mstd_v5"
    assert D._parser().parse_args([
        "--run-arm", "exact_gb_incremental_batch4_mstd_v6",
    ]).run_arm == "exact_gb_incremental_batch4_mstd_v6"
    assert D._parser().parse_args([
        "--run-arm", "exact_gb_localized_m1_incremental_std_v7",
    ]).run_arm == "exact_gb_localized_m1_incremental_std_v7"
    assert D._parser().parse_args([
        "--run-arm", "exact_gb_toric_full_determinant_v8",
    ]).run_arm == "exact_gb_toric_full_determinant_v8"
    assert D._parser().parse_args([
        "--run-arm", "exact_gb_toric_full_determinant_bounded_v9",
    ]).run_arm == "exact_gb_toric_full_determinant_bounded_v9"

    original_core = ATTEMPT._supervise_prepared
    core_entered = []

    def forged_core(*args, **kwargs):
        core_entered.append((args, kwargs))
        return original_core(*args, **kwargs)

    ATTEMPT._supervise_prepared = forged_core
    try:
        rejects(
            lambda: ATTEMPT.supervise_profiled_scalar_fusion(
                n_reference, n_raw,
                base_directory=os.path.join(temporary, "bad-core"),
                attempt_nonce="bad-core", invocation_ordinal=1,
                proposal_session=fake_profiled_session("presolve_on"),
                environment={}),
            "profiled attempt core replacement")
    finally:
        ATTEMPT._supervise_prepared = original_core
    assert core_entered == []
    assert D.main([]) == 0
    print("R4_005 presolve differential focused controls: PASS")


if __name__ == "__main__":
    main()
