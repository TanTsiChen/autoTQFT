#!/usr/bin/env python3
"""Focused/adversarial controls for the rank-four resume checkpoint."""

from __future__ import annotations

import copy
import inspect
import os
import pickle
import sys
import tempfile

import jsonschema

import causal_discovery_bounded_rank4_resume as RESUME
import causal_discovery_bounded_rank4_runner as RANK4


def _digest(index):
    return ("%064x" % index)[-64:]


def _reference(artifact_id, artifact_schema, index):
    return {
        "schema": "scientific-artifact-reference@v1",
        "artifact_id": artifact_id,
        "artifact_schema": artifact_schema,
        "media_type": "application/json",
        "byte_count": index + 1,
        "sha256": _digest(index + 1000),
    }


def _synthetic_checkpoint():
    cohort = RANK4.load_cohort()
    session_reference = _reference(
        "causal-proposal-campaign-session-sha256-" + _digest(1),
        "scientific-causal-proposal-campaign-snapshot@v1-candidate", 1)
    attempts = []
    for ordinal in range(1, 46):
        role = "fusion" if ordinal in {1, 10, 19, 24, 45} else "braiding"
        attempts.append({
            "intent": {
                "attempt_id": (
                    "causal-category-attempt-sha256-" + _digest(ordinal)),
                "body": {
                    "invocation_ordinal": ordinal,
                    "mode": role,
                    "attempt_nonce": "synthetic-attempt-%06d" % ordinal,
                    "request_reference": _reference(
                        "solver-request-sha256-" + _digest(100 + ordinal),
                        "scientific-solver-request@v1-candidate",
                        100 + ordinal),
                    "input_artifacts": [
                        cohort["rings"][4]["input_reference"]],
                    "producer_session_binding": session_reference,
                },
            },
            "intent_manifest_id": (
                "closed-artifact-closure-manifest-sha256-" +
                _digest(200 + ordinal)),
            "terminal_manifest_id": (
                None if ordinal == 45 else
                "closed-artifact-closure-manifest-sha256-" +
                _digest(300 + ordinal)),
            "batch_manifest_id": (
                None if ordinal == 45 else
                "closed-artifact-closure-manifest-sha256-" +
                _digest(400 + ordinal)),
            "terminal_reference": (
                None if ordinal == 45 else _reference(
                    "causal-category-terminal-sha256-" +
                    _digest(500 + ordinal),
                    "scientific-causal-category-attempt-terminal@v1-"
                    "candidate", 500 + ordinal)),
            "proposal_ids": None if ordinal == 45 else [],
            "snapshot": {
                "session_id": session_reference["artifact_id"],
                "session_nonce": "synthetic-rank4-resume-session",
                "implementation_snapshot_sha256": _digest(600),
            },
        })
    document = RESUME._checkpoint_document(attempts, cohort, RESUME.REPO)
    RESUME._validate_document(document, RESUME.REPO)
    return document


def _remint(document):
    document["resume_checkpoint_id"] = RESUME._checkpoint_id(document["body"])
    return document


def _must_reject(action):
    try:
        action()
    except (RESUME.BoundedRank4ResumeRejected, ValueError, TypeError,
            AttributeError, jsonschema.ValidationError):
        return
    raise AssertionError("malformed rank-four resume input was accepted")


def _must_unavailable(action):
    try:
        action()
    except RESUME.BoundedRank4ResumeUnavailable:
        return
    raise AssertionError("missing rank-four resume state was not unavailable")


def _projection(topology):
    cohort = RANK4.load_cohort()
    return {
        "validity": {
            "source_mode": "source_blind_discovery",
            "cohort": cohort,
            "operational_scope": {
                "operational_rank_cap_applied": False,
                "operational_count_cap_applied": False,
                "diagnostic_wall_time_stop_seconds": None,
                "diagnostic_process_tree_memory_stop_bytes": None,
                "worker_count": 1,
                "time_for_space_substitution": False,
            },
            "ring_runs": [
                {
                    "cohort_ordinal": row["cohort_ordinal"],
                    "ring_id": row["ring_id"],
                    "fusion_request_ordinal": row["cohort_ordinal"],
                    "fusion_attempt": {},
                    "braiding_attempts": [],
                }
                for row in cohort["rings"]
            ],
            "survivor_locators": [],
            "all_proved_f_parents_opened": True,
            "all_normal_return_batches_locally_verified_in_full": True,
            "all_proved_r_occurrences_retained": True,
            "identity_phase_started": False,
            "execution_topology_observation": topology,
        },
        "outcome": "COMPLETE_EXACT_VALID_OCCURRENCES_RETAINED",
        "identity_occurrence_count": 0,
        "identity_occurrences": [],
        "all_exact_valid_identity_occurrences_retained": True,
        "first_positive_short_circuit_used": False,
        "local_category_algebra_recomputed_post_freeze": False,
    }


def _callpoint_controls():
    entered = []

    def forged(*_args, **_kwargs):
        entered.append(True)
        raise AssertionError("forged rank-four resume callpoint entered")

    def patch(owner, name):
        original = getattr(owner, name)
        setattr(owner, name, forged)
        try:
            _must_reject(RESUME._require_public_callpoints)
        finally:
            setattr(owner, name, original)
        assert entered == []

    def dual_patch(owner, direct_name, alias_name):
        original_direct = getattr(owner, direct_name)
        original_alias = getattr(RESUME, alias_name)
        setattr(owner, direct_name, forged)
        setattr(RESUME, alias_name, forged)
        try:
            _must_reject(RESUME._require_public_callpoints)
        finally:
            setattr(RESUME, alias_name, original_alias)
            setattr(owner, direct_name, original_direct)
        assert entered == []

    def alias_patch(alias_name):
        original = getattr(RESUME, alias_name)
        setattr(RESUME, alias_name, forged)
        try:
            _must_reject(RESUME._require_public_callpoints)
        finally:
            setattr(RESUME, alias_name, original)
        assert entered == []

    patch(RESUME.hashlib, "sha256")
    patch(RESUME.CI, "canonical_bytes")
    patch(RESUME.CI, "canonical_json")
    patch(RESUME.CI, "loads_exact_json")
    patch(RESUME.jsonschema, "Draft202012Validator")
    patch(RANK4, "load_cohort")
    patch(RANK4, "validate_result")
    patch(RANK4, "_load_exact")
    patch(RANK4, "scientific_projection")
    patch(RESUME, "_copy_exact")
    patch(RESUME, "_scientific_content_without_topology")
    patch(RESUME, "_load_validated_projection_state")
    for alias_name in (
            "_PRODUCTION_HASHLIB_SHA256",
            "_PRODUCTION_CI_CANONICAL_BYTES",
            "_PRODUCTION_CI_CANONICAL_JSON",
            "_PRODUCTION_CI_LOADS_EXACT_JSON",
            "_PRODUCTION_JSONSCHEMA_VALIDATOR",
            "_PRODUCTION_RANK4_VALIDATE_RESULT",
            "_PRODUCTION_RANK4_LOAD_EXACT",
            "_PRODUCTION_RANK4_SCIENTIFIC_PROJECTION"):
        alias_patch(alias_name)
    dual_patch(
        RESUME.hashlib, "sha256", "_PRODUCTION_HASHLIB_SHA256")
    dual_patch(
        RESUME.CI, "canonical_bytes",
        "_PRODUCTION_CI_CANONICAL_BYTES")
    dual_patch(
        RESUME.jsonschema, "Draft202012Validator",
        "_PRODUCTION_JSONSCHEMA_VALIDATOR")
    dual_patch(RANK4, "load_cohort", "_PRODUCTION_RANK4_LOAD_COHORT")
    dual_patch(
        RANK4, "validate_result", "_PRODUCTION_RANK4_VALIDATE_RESULT")
    dual_patch(
        RESUME.PROPOSAL, "CausalProposalCampaignSession",
        "_PRODUCTION_PROPOSAL_SESSION")
    original_guard = RESUME._PUBLIC_GUARD
    original_alias = RESUME._PRODUCTION_PUBLIC_GUARD
    RESUME._PUBLIC_GUARD = lambda *_args: None
    RESUME._PRODUCTION_PUBLIC_GUARD = RESUME._PUBLIC_GUARD
    try:
        _must_reject(lambda: RESUME.build_resume_checkpoint("/absent"))
    finally:
        RESUME._PRODUCTION_PUBLIC_GUARD = original_alias
        RESUME._PUBLIC_GUARD = original_guard
    assert entered == []
    RESUME._require_public_callpoints()


def main():
    assert set(inspect.signature(RESUME.build_resume_checkpoint).parameters) == {
        "interrupted_output", "repo", "_guard", "_build"}
    assert all(name not in inspect.signature(
        RESUME.build_resume_checkpoint).parameters for name in (
            "subset", "record_ids", "first_ordinal", "last_ordinal",
            "timeout", "ram_cap", "candidate_cap", "expected_outcomes"))
    assert set(inspect.signature(
        RESUME.capture_validated_rank4_scientific_projection).parameters) == {
            "result_root", "repo", "_guard", "_capture"}
    assert set(inspect.signature(
        RESUME.scientific_projection_differential).parameters) == {
            "uninterrupted_projection_capability",
            "resumed_projection_capability", "_guard", "_revalidate",
            "_differential"}
    RESUME._schema_validator()
    checkpoint = _synthetic_checkpoint()
    body = checkpoint["body"]
    assert body["interrupted_prefix"]["completed_request_count"] == 44
    assert len(body["interrupted_prefix"]["closed_attempts"]) == 44
    assert body["nonterminal_request"]["global_request_ordinal"] == 45
    assert body["nonterminal_request"]["ring_id"] == "R4_005"
    assert body["nonterminal_request"]["failed_prefix_reproduced"] is False
    assert body["continuation_state"]["original_worker_process_recovered"] \
        is False
    assert body["completion_gate"]["gate_executed"] is False
    assert body["completion_gate"][
        "full_result_validity_and_archive_reopen_per_side_required"] is True
    assert body["completion_gate"][
        "raw_projection_documents_accepted"] is False
    assert all(value is False for name, value in body.items()
               if name.endswith("_authority"))

    forged = copy.deepcopy(checkpoint)
    forged["body"]["scientific_authority"] = True
    _remint(forged)
    _must_reject(lambda: RESUME._validate_document(forged, RESUME.REPO))
    forged = copy.deepcopy(checkpoint)
    forged["body"]["interrupted_prefix"]["completed_request_count"] = 43
    _remint(forged)
    _must_reject(lambda: RESUME._validate_document(forged, RESUME.REPO))
    forged = copy.deepcopy(checkpoint)
    forged["body"]["nonterminal_request"]["status"] = "COMPLETED"
    _remint(forged)
    _must_reject(lambda: RESUME._validate_document(forged, RESUME.REPO))
    forged = copy.deepcopy(checkpoint)
    forged["body"]["continuation_state"][
        "original_worker_process_recovered"] = True
    _remint(forged)
    _must_reject(lambda: RESUME._validate_document(forged, RESUME.REPO))
    forged = copy.deepcopy(checkpoint)
    forged["body"]["continuation_state"][
        "next_global_request_ordinal"] = 45
    _remint(forged)
    _must_reject(lambda: RESUME._validate_document(forged, RESUME.REPO))
    forged = copy.deepcopy(checkpoint)
    forged["body"]["nonterminal_request"][
        "retry_of_attempt_id_required"] = False
    _remint(forged)
    _must_reject(lambda: RESUME._validate_document(forged, RESUME.REPO))
    forged = copy.deepcopy(checkpoint)
    forged["body"]["continuation_state"][
        "retry_scientific_request_ordinal"] = 46
    _remint(forged)
    _must_reject(lambda: RESUME._validate_document(forged, RESUME.REPO))

    with tempfile.TemporaryDirectory(
            prefix="autotqft-rank4-resume-focused-") as root:
        absent = os.path.join(root, "absent")
        _must_unavailable(
            lambda: RESUME.build_resume_checkpoint(absent))
        os.mkdir(absent)
        _must_unavailable(
            lambda: RESUME.build_resume_checkpoint(absent))
        os.mkdir(os.path.join(absent, RANK4.ATTEMPT_DIRECTORY))
        _must_unavailable(
            lambda: RESUME.build_resume_checkpoint(absent))

    _must_reject(
        lambda: RESUME.Rank4ResumeCapability(checkpoint, "/synthetic"))
    capability = RESUME.Rank4ResumeCapability(
        checkpoint, "/synthetic", _token=RESUME._CAPABILITY_TOKEN)
    assert capability.next_global_request_ordinal == 46
    retry = capability.retry_request_contract
    assert retry["operational_invocation_ordinal"] == 46
    assert retry["scientific_request_ordinal"] == 45
    assert retry["ring_id"] == "R4_005"
    assert retry["attempt_nonce"] != body["nonterminal_request"][
        "attempt_nonce"]
    assert retry["retry_of_attempt_id"] == body["nonterminal_request"][
        "attempt_id"]
    assert retry["distinct_attempt_identity_required"] is True
    _must_reject(lambda: setattr(capability, "_attempt_root", "/forged"))
    _must_reject(lambda: pickle.dumps(capability))

    _must_reject(lambda: RESUME.ValidatedRank4ScientificProjection({}))
    projection_capability = RESUME.ValidatedRank4ScientificProjection({
        "result_root": "/synthetic-rank4-result",
        "result_raw": b"{}",
        "projection_raw": b"{}",
    }, _token=RESUME._VALIDATED_PROJECTION_CAPABILITY_TOKEN)
    _must_reject(lambda: setattr(
        projection_capability, "_result_root", "/forged"))
    _must_reject(lambda: pickle.dumps(projection_capability))
    _must_unavailable(lambda: RESUME.scientific_projection_differential(
        projection_capability, projection_capability))

    uninterrupted = _projection({"worker_process_started_count": 1})
    resumed = _projection({
        "worker_process_started_count": 2,
        "worker_restart_count": 1,
    })
    _must_reject(lambda: RESUME.scientific_projection_differential(
        uninterrupted, resumed))
    differential = RESUME._scientific_projection_differential_impl(
        uninterrupted, resumed, RESUME.REPO)
    assert differential[
        "canonical_exact_bytes_equal_after_removing_only_validity_"
        "execution_topology_observation"] is True
    assert differential["topology_equality_required_for_science"] is False
    changed = copy.deepcopy(resumed)
    changed["outcome"] = "FORGED"
    _must_reject(lambda: RESUME._scientific_projection_differential_impl(
        uninterrupted, changed, RESUME.REPO))
    changed = copy.deepcopy(resumed)
    changed["validity"]["ring_runs"][0]["ring_id"] = "R4_002"
    _must_reject(lambda: RESUME._scientific_projection_differential_impl(
        uninterrupted, changed, RESUME.REPO))
    changed = copy.deepcopy(resumed)
    changed["validity"]["operational_scope"][
        "operational_count_cap_applied"] = True
    _must_reject(lambda: RESUME._scientific_projection_differential_impl(
        uninterrupted, changed, RESUME.REPO))
    changed = copy.deepcopy(resumed)
    changed["validity"]["ring_runs"][5]["fusion_request_ordinal"] += 1
    _must_reject(lambda: RESUME._scientific_projection_differential_impl(
        uninterrupted, changed, RESUME.REPO))

    _callpoint_controls()
    print(
        "causal_discovery_bounded_rank4_resume_test: strict 44-closed/"
        "operational-45 NONTERMINAL checkpoint + operational-46/scientific-"
        "45 retry + typed unavailable + sealed capabilities + full-result-"
        "reopen-only topology differential + callpoint controls PASS")


if __name__ == "__main__":
    main()
