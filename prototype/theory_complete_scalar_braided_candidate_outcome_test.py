#!/usr/bin/env python3
"""Focused atomicity and exact-join controls for the thin outcome owner."""

from __future__ import annotations

import contextlib
import copy
import io
import os
from pathlib import Path
import tempfile

import canonical_identity as CI
import theory_complete_scalar_braided_candidate_outcome as OUTCOME


_DIGEST = "1" * 64


def _rejects(action, label):
    try:
        action()
    except OUTCOME.CompleteScalarBraidedCandidateOutcomeRejected:
        return
    raise AssertionError("complete scalar outcome accepted " + label)


def _identity():
    return {
        "schema": "canonical-identity@v1",
        "domain": "autotqft.test.complete-scalar-sp2.v1",
        "namespace": "SP",
        "canonicalizer": "autotqft-exact-json@v1",
        "digest_algorithm": "sha256",
        "digest": _DIGEST,
        "id": "SP2-sha256-" + _DIGEST,
        "payload": {"schema": "spine-canonical-key@v3", "level": "R"},
    }


def _context():
    campaign = {
        "schema": "discovery-campaign@v1",
        "campaign_id": "discovery-campaign-sha256:" + "2" * 64,
        "body": {},
    }
    candidate = {
        "schema": "theory-candidate@v1",
        "candidate_record_id": "theory-candidate-sha256:" + "3" * 64,
        "body": {},
    }
    spec = {
        "schema": "spec@v3", "indexing": "scalar@v1",
        "labels": ["1"], "unit": "1", "ring": "QQBar",
        "multiplicity_free": True, "N": {}, "F": {}, "R": {},
        "unrecognised": [],
    }
    return {
        "campaign": campaign,
        "campaign_raw": CI.canonical_bytes(campaign),
        "candidate": candidate,
        "candidate_raw": CI.canonical_bytes(candidate),
        "payload_raw": CI.canonical_bytes(spec),
        "input_document": spec,
        "request": {
            "presentation_profile": "scalar@v1",
            "blocking_profile": "braided_fusion_category",
        },
        "bindings": {
            "candidate": {"payload_kind": "claimed_exact_presentation"},
        },
    }


def _operations(
        events, terminal, *, fail=False, wrong_route=False,
        tamper_staging=False):
    context = _context()
    context_load_count = 0

    def context_load(_campaign, *, root, repo):
        nonlocal context_load_count
        del repo
        context_load_count += 1
        events.append("context-load")
        if tamper_staging and context_load_count == 3:
            staging, = Path(root).glob(
                ".autotqft-complete-scalar-outcome-*")
            (staging / "EXTRA").write_bytes(b"transaction tamper\n")
        return copy.deepcopy(context)

    def result_document():
        execution = (
            {
                "outcome": "VERIFIED_POSITIVE",
                "route": (
                    "wrong-route" if wrong_route else
                    "supplied_exact_presentation"),
            }
            if terminal else
            {
                "outcome": "UNRESOLVED",
                "route": "not_attempted",
                "reason": "CLAIMED_EXACT_PRESENTATION_DID_NOT_VERIFY",
            }
        )
        return {
            "schema": OUTCOME.POSITIVE.RESULT_SCHEMA,
            "result_id": "first-positive-result-sha256:" + "4" * 64,
            "body": {"execution": execution},
        }

    def positive_run(_campaign, *, root, output_dir, repo):
        del root, repo
        events.append("positive-run")
        if fail:
            raise RuntimeError("synthetic interruption")
        output = Path(output_dir)
        output.mkdir()
        result = result_document()
        (output / OUTCOME.POSITIVE.RESULT_FILE).write_bytes(
            CI.canonical_bytes(result))
        if terminal:
            (output / OUTCOME.POSITIVE.POSITIVE_SPEC_FILE).write_bytes(
                context["payload_raw"])
        return copy.deepcopy(result)

    def positive_validate(result, _campaign, *, root, result_root, repo):
        del root, repo
        events.append("positive-validate")
        assert Path(result_root).is_dir()
        assert result == result_document()
        return result

    def replay_run(_result, _campaign, *, root, output_path, repo):
        del root, repo
        events.append("replay-run")
        replay = {
            "schema": OUTCOME.POSITIVE.REPLAY_SCHEMA,
            "replay_id": "first-positive-replay-sha256:" + "5" * 64,
            "body": {"replayed": True},
        }
        Path(output_path).write_bytes(CI.canonical_bytes(replay))
        return replay

    def replay_validate(replay, _result, _campaign, *, root, repo):
        del root, repo
        events.append("replay-validate")
        assert replay["body"]["replayed"] is True
        return replay

    def identity_compute(spec_raw, environment):
        del environment
        events.append("identity-compute")
        assert spec_raw == context["payload_raw"]
        return {
            "schema": OUTCOME.SURVIVOR_IDENTITY.KERNEL_SCHEMA,
            "semantic_subject": _identity(),
        }

    def identity_validate(spec_raw, kernel):
        events.append("identity-validate")
        assert spec_raw == context["payload_raw"]
        assert kernel["semantic_subject"] == _identity()
        return kernel

    return {
        "context_load": context_load,
        "positive_run": positive_run,
        "positive_validate": positive_validate,
        "replay_run": replay_run,
        "replay_validate": replay_validate,
        "identity_compute": identity_compute,
        "identity_validate": identity_validate,
        "mkdtemp": OUTCOME.tempfile.mkdtemp,
        "replace": OUTCOME.os.replace,
        "rmtree": OUTCOME.shutil.rmtree,
    }


def main():
    stream = io.StringIO()
    with contextlib.redirect_stdout(stream):
        assert OUTCOME.main([]) == 0
    assert stream.getvalue() == (
        "complete scalar braided candidate outcome: UNRUN "
        "(explicit --run-real required)\n")

    progress_events = []
    original_emit_progress = OUTCOME._emit_progress
    OUTCOME._emit_progress = lambda phase, state, message: (
        progress_events.append((phase, state, message)))

    with tempfile.TemporaryDirectory(
            prefix="autotqft-complete-scalar-outcome-test-") as temporary:
        parent = Path(temporary)
        campaign = parent / "campaign.json"
        campaign.write_bytes(b"synthetic campaign path binding\n")

        positive_events = []
        positive_operations = _operations(positive_events, True)
        positive_output = parent / "positive"
        positive = OUTCOME._execute(
            os.fspath(campaign), os.fspath(parent), positive_output,
            OUTCOME.POSITIVE.REPO, dict(os.environ), positive_operations,
            _test_token=OUTCOME._TEST_TOKEN)
        assert positive["disposition"] == (
            "TERMINAL_COMPLETE_VERIFIED_IDENTITY")
        assert positive["braided_category_identity_id"] == _identity()["id"]
        assert positive["public_durable_reopen_passed"] is True
        assert all(
            positive[field] is False for field in OUTCOME._FALSE_AUTHORITIES)
        assert positive_events.count("positive-run") == 1
        assert positive_events.count("replay-run") == 1
        assert positive_events.count("identity-compute") == 1
        assert positive_events.count("positive-validate") == 1
        assert positive_events.count("replay-validate") == 1
        assert positive_events.count("identity-validate") == 1
        assert OUTCOME._reopen_core(
            campaign, parent, positive_output, OUTCOME.POSITIVE.REPO,
            positive_operations) == positive
        assert positive_events.count("positive-validate") == 2
        assert positive_events.count("replay-validate") == 2
        assert positive_events.count("identity-validate") == 2

        outcome_path = positive_output / OUTCOME._OUTCOME_FILE
        outcome_raw = outcome_path.read_bytes()
        outcome = CI.loads_exact_json(outcome_raw.decode("utf-8"))
        mutated = copy.deepcopy(outcome)
        mutated["body"]["scalar_sp2_identity_established"] = False
        mutated["outcome_id"] = OUTCOME._content_id(mutated["body"])
        outcome_path.write_bytes(CI.canonical_bytes(mutated))
        _rejects(lambda: OUTCOME._reopen_core(
            campaign, parent, positive_output, OUTCOME.POSITIVE.REPO,
            positive_operations), "a weakened terminal identity flag")
        outcome_path.write_bytes(outcome_raw)

        extra = positive_output / "EXTRA"
        extra.write_bytes(b"not part of the outcome\n")
        validation_counts = {
            name: positive_events.count(name) for name in (
                "positive-validate", "replay-validate", "identity-validate")}
        _rejects(lambda: OUTCOME._reopen_core(
            campaign, parent, positive_output, OUTCOME.POSITIVE.REPO,
            positive_operations), "an extra outcome leaf")
        assert validation_counts == {
            name: positive_events.count(name) for name in validation_counts}
        extra.unlink()

        unresolved_events = []
        unresolved_operations = _operations(unresolved_events, False)
        unresolved_output = parent / "unresolved"
        unresolved = OUTCOME._execute(
            os.fspath(campaign), os.fspath(parent), unresolved_output,
            OUTCOME.POSITIVE.REPO, dict(os.environ), unresolved_operations,
            _test_token=OUTCOME._TEST_TOKEN)
        assert unresolved["disposition"] == "UNRESOLVED_NORMAL_RETURN"
        assert unresolved["braided_category_identity_id"] is None
        assert "replay-run" not in unresolved_events
        assert "identity-compute" not in unresolved_events
        assert unresolved_events.count("positive-validate") == 1
        assert {path.name for path in unresolved_output.iterdir()} == {
            OUTCOME._VERIFICATION, OUTCOME._OUTCOME_FILE}

        tampered_events = []
        tampered_output = parent / "tampered-staging"
        _rejects(lambda: OUTCOME._execute(
            os.fspath(campaign), os.fspath(parent), tampered_output,
            OUTCOME.POSITIVE.REPO, dict(os.environ),
            _operations(tampered_events, True, tamper_staging=True),
            _test_token=OUTCOME._TEST_TOKEN),
            "a transaction staging topology mutation")
        assert not tampered_output.exists()
        assert not any(name in tampered_events for name in (
            "positive-validate", "replay-validate", "identity-validate"))
        assert not tuple(parent.glob(
            ".autotqft-complete-scalar-outcome-*"))

        wrong_output = parent / "wrong-route"
        _rejects(lambda: OUTCOME._execute(
            os.fspath(campaign), os.fspath(parent), wrong_output,
            OUTCOME.POSITIVE.REPO, dict(os.environ),
            _operations([], True, wrong_route=True),
            _test_token=OUTCOME._TEST_TOKEN), "a non-supplied terminal route")
        assert not wrong_output.exists()

        interrupted_output = parent / "interrupted"
        _rejects(lambda: OUTCOME._execute(
            os.fspath(campaign), os.fspath(parent), interrupted_output,
            OUTCOME.POSITIVE.REPO, dict(os.environ),
            _operations([], False, fail=True),
            _test_token=OUTCOME._TEST_TOKEN), "an interrupted candidate")
        assert not interrupted_output.exists()
        assert not tuple(parent.glob(
            ".autotqft-complete-scalar-outcome-*"))

    OUTCOME._emit_progress = original_emit_progress
    assert {
        ("ORDINARY_VERIFICATION", "STARTED"),
        ("ORDINARY_VERIFICATION", "RETURNED"),
        ("ORDINARY_VERIFICATION", "FAILED"),
        ("FRESH_VERIFIER_REPLAY", "STARTED"),
        ("FRESH_VERIFIER_REPLAY", "RETURNED"),
        ("LOGICAL_REPLAY_AND_SP2_IDENTITY", "STARTED"),
        ("LOGICAL_REPLAY_AND_SP2_IDENTITY", "RETURNED"),
        ("ATOMIC_OUTCOME_PUBLICATION", "STARTED"),
        ("ATOMIC_OUTCOME_PUBLICATION", "RETURNED"),
    } <= {(phase, state) for phase, state, _message in progress_events}
    assert all(
        "elapsed_seconds=" in message
        for phase, state, message in progress_events
        if phase in {
            "ORDINARY_VERIFICATION", "FRESH_VERIFIER_REPLAY",
            "LOGICAL_REPLAY_AND_SP2_IDENTITY",
        } and state in {"RETURNED", "FAILED"})

    print(
        "theory_complete_scalar_braided_candidate_outcome_test: PASS "
        "terminal=1 unresolved=1 interrupted=0-complete "
        "transaction_replay=lightweight public_reopen=full "
        "resume=false authority=false")


if __name__ == "__main__":
    main()
