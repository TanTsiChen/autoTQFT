#!/usr/bin/env python3
"""Focused Python ownership controls for one local Z14 slot."""

import copy
from pathlib import Path
import tempfile

import canonical_identity as CI
from autotqft.backends import julia_process as BACKEND
from autotqft.search import cyclic_near_group_z14_slot as SLOT
from autotqft.search import cyclic_near_group_z14_trial as TRIAL


def _must_reject(action):
    try:
        action()
    except (SLOT.Z14SlotRejected, SLOT.Z14SlotUnavailable):
        return
    raise AssertionError("Z14 slot owner accepted invalid state")


def _progress(request_id):
    return {
        "schema": SLOT.PROGRESS_SCHEMA,
        "lane": "cyclic_near_group_z14_seed_slot",
        "context": request_id,
        "phase": "FAKE_RESOURCE_LIMIT",
        "unit_kind": "SEED_SLOT",
        "unit_id": "slot-1",
        "unit_ordinal": 1,
        "unit_count": 1,
        "state": "RETURNED",
        "elapsed_nanoseconds": 1,
        "message": "fake bounded return",
        "scientific_authority": False,
        "execution_authority": False,
        "resume_authority": False,
        "standalone_authority": False,
    }


def _outcome(request):
    global_ordinal = request["body"]["global_ordinal"]
    branch_ordinal = (global_ordinal - 1) // 4
    slot_ordinal = (global_ordinal - 1) % 4
    proposal = TRIAL.reopen_selected_z14_trial().proposal
    branch_set = proposal["body"]["branch_seed_sets"][branch_ordinal]
    seed = branch_set["seeds"][slot_ordinal]
    body = {
        "authority": (
            "local_completed_seed_to_exact_slot_no_category_or_negative_"
            "authority"),
        "request_id": request["request_id"],
        "target_artifact_id": request["body"]["target"]["artifact_id"],
        "plan_id": request["body"]["plan"]["artifact_id"],
        "proposal_id": request["body"]["proposal"]["artifact_id"],
        "arm": "mechanical_control",
        "global_ordinal": global_ordinal,
        "branch_key": branch_set["branch_key"],
        "slot_ordinal": seed["slot_ordinal"],
        "seed_key": seed["seed_key"],
        "terminal_state": "COARSE_NUMERICAL_MISS",
        "coarse_refinement": {
            "status": "EVALUATION_LIMIT",
            "precision_bits": 256,
            "iterations": 0,
            "residual_evaluations": 1,
            "jacobian_builds": 0,
            "accepted_steps": 0,
            "residual_norm_decimal": "1.0",
            "maximum_residual_decimal": "1.0",
            "last_step_norm_decimal": "Inf",
            "diagnostics_have_scientific_or_negative_authority": False,
        },
        "fine_refinement": None,
        "exactification": {
            "status": "NOT_RUN",
            "recognition_parameters": [],
            "exact_residual_count": 0,
            "all_exact_residuals_literal_zero": False,
            "exact_invariant_coordinate_key": None,
            "coordinate_key_is_category_identity": False,
            "exact_invariant_artifact": None,
            "rejection_has_negative_meaning": False,
        },
        "total_residual_evaluations": 1,
        "partial_numerical_state_persisted": False,
        "complete_f_or_verified_category_used_as_resume_input": False,
        "published_or_database_artifact_used_as_resume_input": False,
        "authorities": SLOT._authorities(),
    }
    return {
        "schema": SLOT.OUTCOME_SCHEMA,
        "outcome_id": SLOT._content_id(
            SLOT.OUTCOME_PREFIX, SLOT.OUTCOME_DOMAIN, body),
        "body": body,
    }


def main():
    original_resolve = BACKEND.resolve_configured_julia_process
    original_stream = BACKEND.stream_resolved_julia_process
    with tempfile.TemporaryDirectory() as temporary:
        root = Path(temporary)
        executable = root / "julia"
        executable.write_bytes(b"fake executable")
        resolved = BACKEND.ResolvedJuliaProcess(
            BACKEND.JuliaProcessRuntime(
                str(executable), str(SLOT._PROJECT)), None)
        seen_environments = []
        expected_outcomes = {}
        behavior = {
            "fail_evaluate": False,
            "invalid_progress": False,
            "omit_receipt": False,
            "raise_oserror": False,
        }

        def fake_resolve(environment, *, repo):
            assert Path(repo) == SLOT._REPO
            seen_environments.append(dict(environment))
            return resolved

        def fake_stream(_resolved, *arguments, **keywords):
            if behavior["raise_oserror"]:
                raise OSError("fake launch failure")
            assert _resolved == resolved
            assert arguments[0] == SLOT._DRIVER
            mode = arguments[1]
            request = CI.loads_exact_json(
                Path(arguments[2]).read_text(encoding="utf-8"))
            if behavior["invalid_progress"]:
                try:
                    keywords["observe_stderr_line"](
                        SLOT.PROGRESS_PREFIX + b"{}\n")
                except Exception:
                    return BACKEND.JuliaProcessExit(0, 1, 1)
            event = _progress(request["request_id"])
            keywords["observe_stderr_line"](
                SLOT.PROGRESS_PREFIX + CI.canonical_bytes(event) + b"\n")
            if mode == "evaluate":
                if behavior["fail_evaluate"]:
                    return BACKEND.JuliaProcessExit(9, 1, 0)
                outcome = _outcome(request)
                expected_outcomes[request["request_id"]] = copy.deepcopy(
                    outcome)
                Path(arguments[-1]).write_bytes(CI.canonical_bytes(outcome))
            else:
                reopened = CI.loads_exact_json(
                    Path(arguments[-2]).read_text(encoding="utf-8"))
                if reopened != expected_outcomes.get(request["request_id"]):
                    return BACKEND.JuliaProcessExit(8, 1, 0)
                receipt = {
                    "schema": SLOT.RECEIPT_SCHEMA,
                    "request_id": request["request_id"],
                    "outcome_id": reopened["outcome_id"],
                    "deep_reopen_passed": True,
                    "scientific_authority": False,
                    "execution_authority": False,
                    "resume_authority": False,
                    "standalone_authority": False,
                }
                if not behavior["omit_receipt"]:
                    Path(arguments[-1]).write_bytes(
                        CI.canonical_bytes(receipt))
            return BACKEND.JuliaProcessExit(0, 1, 0)

        BACKEND.resolve_configured_julia_process = fake_resolve
        BACKEND.stream_resolved_julia_process = fake_stream
        try:
            environment = {
                "AUTOTQFT_EXTERNAL_DB_ROOT": "/forbidden",
                "AUTOTQFT_C4_EXACT_GB": "1",
            }
            work = root / "work"
            fresh = SLOT.run_slot(
                "start", work, 1, environment=environment)
            expected_outcome = expected_outcomes[fresh["request_id"]]
            assert fresh["newly_evaluated_slot_count"] == 1
            assert fresh["completed_slot_reused_count"] == 0
            assert fresh["terminal_state"] == "COARSE_NUMERICAL_MISS"
            assert (work / "CHECKPOINT.json").read_bytes() == (
                CI.canonical_bytes(expected_outcome))
            assert not any(path.name.startswith(".z14-")
                           for path in work.iterdir())
            assert "AUTOTQFT_EXTERNAL_DB_ROOT" not in seen_environments[0]
            assert "AUTOTQFT_C4_EXACT_GB" not in seen_environments[0]
            malformed = copy.deepcopy(expected_outcome)
            malformed["body"]["unexpected"] = False
            malformed["outcome_id"] = SLOT._content_id(
                SLOT.OUTCOME_PREFIX, SLOT.OUTCOME_DOMAIN, malformed["body"])
            prepared = SLOT.prepare_slot(1, environment=environment)
            _must_reject(lambda: SLOT._validate_outcome(
                malformed, prepared))
            resumed = SLOT.run_slot(
                "resume", work, 1, environment=environment)
            assert resumed["completed_slot_reused_count"] == 1
            assert resumed["newly_evaluated_slot_count"] == 0

            changed = copy.deepcopy(expected_outcome)
            changed["body"]["total_residual_evaluations"] = 2
            changed["outcome_id"] = SLOT._content_id(
                SLOT.OUTCOME_PREFIX, SLOT.OUTCOME_DOMAIN, changed["body"])
            (work / "CHECKPOINT.json").write_bytes(CI.canonical_bytes(changed))
            rejected_reopen = SLOT.run_slot(
                "resume", work, 1, environment=environment)
            assert rejected_reopen["terminal_state"] == (
                "BACKEND_REOPEN_FAILURE")
            assert rejected_reopen["completed_slot_reused_count"] == 0

            (work / "CHECKPOINT.json").write_bytes(
                CI.canonical_bytes(expected_outcome))
            behavior["omit_receipt"] = True
            missing_receipt = SLOT.run_slot(
                "resume", work, 1, environment=environment)
            assert missing_receipt["terminal_state"] == (
                "BACKEND_REOPEN_FAILURE")
            behavior["omit_receipt"] = False

            failed_work = root / "failed-work"
            behavior["fail_evaluate"] = True
            failed = SLOT.run_slot(
                "start", failed_work, 2, environment=environment)
            assert failed["terminal_state"] == "BACKEND_PROCESS_FAILURE"
            assert not (failed_work / "CHECKPOINT.json").exists()
            behavior["fail_evaluate"] = False

            unavailable_work = root / "unavailable-work"
            behavior["raise_oserror"] = True
            unavailable = SLOT.run_slot(
                "start", unavailable_work, 2, environment=environment)
            assert unavailable["terminal_state"] == "BACKEND_PROCESS_FAILURE"
            assert not (unavailable_work / "CHECKPOINT.json").exists()
            behavior["raise_oserror"] = False

            invalid_work = root / "invalid-progress"
            behavior["invalid_progress"] = True
            invalid = SLOT.run_slot(
                "start", invalid_work, 3, environment=environment)
            assert invalid["terminal_state"] == "BACKEND_PROCESS_FAILURE"
            assert not (invalid_work / "CHECKPOINT.json").exists()
            behavior["invalid_progress"] = False

            _must_reject(lambda: SLOT.prepare_slot(
                0, environment=environment))
            last = SLOT.prepare_slot(144, environment=environment)
            assert last.request["body"]["global_ordinal"] == 144
            _must_reject(lambda: SLOT.run_slot(
                "resume", work, 2, environment=environment))

            sample = root / "first-branch-sample"
            sample_start = SLOT.run_first_branch_sample(
                "start", sample, environment=environment)
            assert sample_start["branch_key"] == "z14-plus-14-p1-q13-c1"
            assert sample_start["global_ordinals"] == [1, 2, 3, 4]
            assert sample_start["sample_complete"] is False
            assert sample_start["newly_evaluated_slot_count"] == 1
            assert sample_start["completed_slot_reused_count"] == 0
            assert [row["global_ordinal"] for row in
                    sample_start["slot_results"]] == [1]
            assert {path.name for path in sample.iterdir()} == {"slot-001"}

            sample_resume = SLOT.run_first_branch_sample(
                "resume", sample, environment=environment)
            assert sample_resume["sample_complete"] is True
            assert sample_resume["newly_evaluated_slot_count"] == 3
            assert sample_resume["completed_slot_reused_count"] == 1
            assert [row["global_ordinal"] for row in
                    sample_resume["slot_results"]] == [1, 2, 3, 4]
            assert {path.name for path in sample.iterdir()} == {
                "slot-001", "slot-002", "slot-003", "slot-004"}
            assert sample_resume["partial_numerical_state_reused"] is False
            assert all(sample_resume[field] is False
                       for field in SLOT._FALSE_AUTHORITY_FIELDS)

            sample_reopen = SLOT.run_first_branch_sample(
                "resume", sample, environment=environment)
            assert sample_reopen["sample_complete"] is True
            assert sample_reopen["newly_evaluated_slot_count"] == 0
            assert sample_reopen["completed_slot_reused_count"] == 4

            noncontiguous = root / "noncontiguous-sample"
            noncontiguous.mkdir()
            (noncontiguous / "slot-002").mkdir()
            _must_reject(lambda: SLOT.run_first_branch_sample(
                "resume", noncontiguous, environment=environment))

            failed_sample = root / "failed-sample"
            behavior["fail_evaluate"] = True
            failed_sample_result = SLOT.run_first_branch_sample(
                "start", failed_sample, environment=environment)
            assert failed_sample_result["sample_complete"] is False
            assert failed_sample_result["newly_evaluated_slot_count"] == 0
            assert [path.name for path in failed_sample.iterdir()] == [
                "slot-001"]
            assert not (failed_sample / "slot-001" /
                        SLOT._CHECKPOINT_FILE).exists()
            behavior["fail_evaluate"] = False
        finally:
            BACKEND.resolve_configured_julia_process = original_resolve
            BACKEND.stream_resolved_julia_process = original_stream

    print(
        "cyclic_near_group_z14_slot_test: exact request, source firewall, "
        "fresh whole-slot checkpoint, deep reopen, rebound mutation, process "
        "failure, missing receipt, launch failure, invalid progress, no partial "
        "reuse, 1..144 controls, and serial first-branch fresh/resume ceilings "
        "PASS")


if __name__ == "__main__":
    main()
