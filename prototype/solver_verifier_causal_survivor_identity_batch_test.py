#!/usr/bin/env python3
"""Focused exact and adversarial checks for candidate R-SP2 batching."""

import contextlib
import copy
import io
import inspect
import os
import tempfile
import time
import types
from unittest import mock

import canonical_identity as CI
import causal_discovery_positive_test as FIXTURE
import solver_verifier_braided_child_executor as CHILD
import solver_verifier_causal_category_attempt as ATTEMPT
import solver_verifier_causal_proposal_campaign as PROPOSER
import solver_verifier_causal_survivor_identity as IDENTITY
import solver_verifier_contract as CONTRACT
import solver_verifier_local_verification_campaign as VERIFIER
from autotqft.verification import closed_object as OBJECT


_HERE = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(_HERE)
_VEC_Z2 = os.path.join(
    _REPO, "symmetry", "a1_s1_category_crosspath_level_1_release_v1",
    "evidence", "category", "R2_001")


def _must_fail(action, expected=(
        IDENTITY.CausalSurvivorIdentityRejected,
        IDENTITY.CausalSurvivorIdentityDisagreement,
        TypeError, ValueError)):
    try:
        action()
    except expected:
        return
    raise AssertionError("off-contract survivor identity batch was accepted")


def _raw_and_coordinates(name):
    with open(os.path.join(_VEC_Z2, name), "rb") as handle:
        raw = handle.read()
    spec = IDENTITY._load_spec(raw, "Vec(Z2) batch differential")
    assert CI.canonical_bytes(spec) == raw
    coordinates = IDENTITY._logical_coordinates(spec, include_r=True)
    return raw, coordinates


def _prepared(occurrence_id, raw, coordinates, ordinal):
    return {
        "input_ordinal": ordinal,
        "occurrence_id": occurrence_id,
        "braided_raw": raw,
        "coordinates": copy.deepcopy(coordinates),
    }


def _remint_batch(document):
    changed = copy.deepcopy(document)
    changed["batch_id"] = IDENTITY._batch_result_id(changed["body"])
    return changed


def _kernel_envelope(occurrence_ids, n_domain_count):
    return {
        "schema": IDENTITY.BATCH_KERNEL_SCHEMA,
        "occurrence_ids": list(occurrence_ids),
        "occurrence_count": len(occurrence_ids),
        "result_count": len(occurrence_ids),
        "results": [
            {"occurrence_id": occurrence_id, "kernel": {}}
            for occurrence_id in occurrence_ids],
        "diagnostics": IDENTITY._expected_batch_diagnostics(
            len(occurrence_ids), n_domain_count),
    }


def main():
    assert tuple(inspect.signature(
        IDENTITY.resolve_braided_survivor_identity_batch
    ).parameters) == ("occurrences", "environment")

    # Empty input is a valid atomic batch and launches no Julia process.
    original_batch_kernel = IDENTITY._run_kernel_batch

    def forbidden_empty_launch(*_arguments, **_keywords):
        raise AssertionError("empty survivor identity batch launched Julia")

    IDENTITY._run_kernel_batch = forbidden_empty_launch
    try:
        empty = IDENTITY.resolve_braided_survivor_identity_batch([])
    finally:
        IDENTITY._run_kernel_batch = original_batch_kernel
    IDENTITY.validate_immediate_batch_result(empty)
    empty_body = empty.document["body"]
    assert empty.occurrence_ids == ()
    assert empty.results == ()
    assert empty_body["occurrence_count"] == 0
    assert empty_body["exact_n_domain_count"] == 0
    assert empty_body["kernel_process_launch_count"] == 0
    assert empty_body["braided_identity_evaluation_count"] == 0
    assert empty_body["c4_execution_count"] == 0
    assert empty_body["c5_execution_count"] == 0
    assert empty_body["diagnostics_verdict_inert"] is True
    assert empty_body["persistent_artifact_emitted"] is False
    assert all(
        empty_body[field] is False for field in IDENTITY._BATCH_FALSE_FIELDS)

    escalated = empty.document
    escalated["body"]["novelty_authority"] = True
    _must_fail(lambda: IDENTITY._validate_batch_document(
        _remint_batch(escalated)))
    forged_empty_launch = empty.document
    forged_empty_launch["body"]["kernel_process_launch_count"] = 1
    _must_fail(lambda: IDENTITY._validate_batch_document(
        _remint_batch(forged_empty_launch)))

    raw_a, coordinates_a = _raw_and_coordinates(
        "solved_R2_001_1_R1.json")
    raw_b, coordinates_b = _raw_and_coordinates(
        "solved_R2_001_1_R2.json")

    # Shape and unique occurrence identities fail before any archive reopen.
    reopen_calls = []
    original_reopen = IDENTITY._reopen_pair

    def counted_reopen(*_arguments):
        reopen_calls.append(True)
        raise AssertionError("invalid batch reached archive reopen")

    IDENTITY._reopen_pair = counted_reopen
    try:
        _must_fail(lambda: IDENTITY.resolve_braided_survivor_identity_batch(
            ({},)))
        duplicate = [
            {
                "occurrence_id": "candidate-0001",
                "fusion_verification": object(),
                "braided_verification": object(),
            },
            {
                "occurrence_id": "candidate-0001",
                "fusion_verification": object(),
                "braided_verification": object(),
            },
        ]
        _must_fail(lambda: IDENTITY.resolve_braided_survivor_identity_batch(
            duplicate))
    finally:
        IDENTITY._reopen_pair = original_reopen
    assert reopen_calls == []

    # Every archive pair reopens before the sole batch-kernel call.
    sequencing = []

    class StopAfterOrdering(RuntimeError):
        pass

    def fake_reopen(fusion, _braided):
        sequencing.append(fusion)
        coordinates = coordinates_a if fusion == "fusion-a" else coordinates_b
        raw = raw_a if fusion == "fusion-a" else raw_b
        return {}, {"proposal_raw": raw}, {}, copy.deepcopy(coordinates)

    def stop_after_reopens(prepared, _environment):
        assert sequencing == ["fusion-a", "fusion-b"]
        assert [row["occurrence_id"] for row in prepared] == [
            "candidate-a", "candidate-b"]
        raise StopAfterOrdering("ordering observed")

    IDENTITY._reopen_pair = fake_reopen
    IDENTITY._run_kernel_batch = stop_after_reopens
    try:
        try:
            IDENTITY.resolve_braided_survivor_identity_batch([
                {
                    "occurrence_id": "candidate-a",
                    "fusion_verification": "fusion-a",
                    "braided_verification": "braided-a",
                },
                {
                    "occurrence_id": "candidate-b",
                    "fusion_verification": "fusion-b",
                    "braided_verification": "braided-b",
                },
            ])
        except StopAfterOrdering:
            pass
        else:
            raise AssertionError("batch kernel ordering sentinel was bypassed")
    finally:
        IDENTITY._reopen_pair = original_reopen
        IDENTITY._run_kernel_batch = original_batch_kernel

    # A short kernel vector is rejected before any per-occurrence result is
    # assembled, so no successful prefix can escape the atomic call.
    assembled = []
    original_build_document = IDENTITY._build_document

    def short_batch(_prepared_rows, _environment):
        return [{}], IDENTITY._expected_batch_diagnostics(2, 1)

    def observed_build(*arguments, **keywords):
        assembled.append(True)
        return original_build_document(*arguments, **keywords)

    IDENTITY._reopen_pair = fake_reopen
    IDENTITY._run_kernel_batch = short_batch
    IDENTITY._build_document = observed_build
    try:
        _must_fail(lambda: IDENTITY.resolve_braided_survivor_identity_batch([
            {
                "occurrence_id": "candidate-a",
                "fusion_verification": "fusion-a",
                "braided_verification": "braided-a",
            },
            {
                "occurrence_id": "candidate-b",
                "fusion_verification": "fusion-b",
                "braided_verification": "braided-b",
            },
        ]))
    finally:
        IDENTITY._reopen_pair = original_reopen
        IDENTITY._run_kernel_batch = original_batch_kernel
        IDENTITY._build_document = original_build_document
    assert assembled == []

    # Grouping uses full canonical N bytes, never only a digest or identity ID.
    first = _prepared("candidate-a", raw_a, coordinates_a, 1)
    duplicate_identity = _prepared(
        "candidate-b", raw_a, coordinates_a, 2)
    groups = IDENTITY._batch_n_groups([first, duplicate_identity])
    assert len(groups) == 1
    assert [row["occurrence_id"] for row in groups[0]["items"]] == [
        "candidate-a", "candidate-b"]
    collision_control = _prepared(
        "candidate-collision-control", raw_a, coordinates_a, 2)
    collision_control["coordinates"]["N"]["collision_control"] = True
    assert collision_control["coordinates"]["N"]["id"] == (
        first["coordinates"]["N"]["id"])
    _must_fail(
        lambda: IDENTITY._batch_n_groups([first, collision_control]),
        (CI.IdentityCollisionError,))

    # The same collision is rejected through the public orchestration before
    # the Julia worker entrypoint can be reached.
    worker_entries = []

    def collision_reopen(fusion, _braided):
        coordinates = copy.deepcopy(coordinates_a)
        if fusion == "fusion-collision":
            coordinates["N"]["collision_control"] = True
        return {}, {"proposal_raw": raw_a}, {}, coordinates

    def entered_worker(*_arguments, **_keywords):
        worker_entries.append(True)
        raise AssertionError("N-identity collision entered the Julia worker")

    collision_environment = dict(os.environ)
    collision_environment["JULIA_BIN"] = "collision-sentinel-julia"
    collision_environment["JULIA_VERIFY_PROJECT"] = (
        "collision-sentinel-project")
    original_worker_run = IDENTITY.subprocess.run
    IDENTITY._reopen_pair = collision_reopen
    IDENTITY.subprocess.run = entered_worker
    try:
        _must_fail(
            lambda: IDENTITY.resolve_braided_survivor_identity_batch([
                {
                    "occurrence_id": "candidate-a",
                    "fusion_verification": "fusion-a",
                    "braided_verification": "braided-a",
                },
                {
                    "occurrence_id": "candidate-collision",
                    "fusion_verification": "fusion-collision",
                    "braided_verification": "braided-collision",
                },
            ], environment=collision_environment),
            (CI.IdentityCollisionError,))
    finally:
        IDENTITY._reopen_pair = original_reopen
        IDENTITY.subprocess.run = original_worker_run
    assert worker_entries == []

    # Output order, complete multiplicity, and diagnostics fail closed.
    baseline = _kernel_envelope(["candidate-a", "candidate-b"], 1)
    IDENTITY._validate_kernel_batch_envelope(
        baseline, ["candidate-a", "candidate-b"], 1)
    reordered = copy.deepcopy(baseline)
    reordered["results"].reverse()
    _must_fail(lambda: IDENTITY._validate_kernel_batch_envelope(
        reordered, ["candidate-a", "candidate-b"], 1))
    omitted = copy.deepcopy(baseline)
    omitted["results"].pop()
    omitted["result_count"] = 1
    _must_fail(lambda: IDENTITY._validate_kernel_batch_envelope(
        omitted, ["candidate-a", "candidate-b"], 1))
    changed_diagnostics = copy.deepcopy(baseline)
    changed_diagnostics["diagnostics"][
        "braided_identity_evaluation_count"] = 1
    _must_fail(lambda: IDENTITY._validate_kernel_batch_envelope(
        changed_diagnostics, ["candidate-a", "candidate-b"], 1))

    # A nonzero worker exit rejects even syntactically complete partial stdout.
    original_run = IDENTITY.subprocess.run
    partial = CI.canonical_json(_kernel_envelope(["candidate-a"], 1))
    worker_calls = []

    def nonzero_worker(*arguments, **keywords):
        worker_calls.append((arguments, keywords))
        assert keywords["stdout"] is IDENTITY.subprocess.PIPE
        assert keywords["stderr"] is None
        assert "capture_output" not in keywords
        return types.SimpleNamespace(
            returncode=7, stdout=partial, stderr=None)

    IDENTITY.subprocess.run = nonzero_worker
    try:
        synthetic_environment = dict(os.environ)
        synthetic_environment["JULIA_BIN"] = "synthetic-julia"
        synthetic_environment["JULIA_VERIFY_PROJECT"] = "synthetic-project"
        _must_fail(
            lambda: IDENTITY._run_kernel_batch(
                [first], synthetic_environment),
            (IDENTITY.CausalSurvivorIdentityUnavailable,))
    finally:
        IDENTITY.subprocess.run = original_run
    assert len(worker_calls) == 1

    # Transport checks the complete envelope but grants no kernel authority.
    # The final result boundary owns one visible mathematical validation per
    # occurrence; an observer failure cannot alter its bytes or order.
    successful = _kernel_envelope(["candidate-a", "candidate-b"], 1)
    successful["results"][0]["kernel"] = {"focused": 1}
    successful["results"][1]["kernel"] = {"focused": 2}

    def successful_worker(*_arguments, **_keywords):
        return types.SimpleNamespace(
            returncode=0, stdout=CI.canonical_json(successful), stderr=None)

    validation_calls = []
    original_validate_document = IDENTITY._validate_document
    IDENTITY.subprocess.run = successful_worker

    def traced_validate_document(document, *, progress=None):
        validation_calls.append(copy.deepcopy(document))
        for phase in IDENTITY._KERNEL_VALIDATION_PHASES:
            IDENTITY._observe_kernel_phase(progress, phase, "STARTED")
            IDENTITY._observe_kernel_phase(progress, phase, "RETURNED")

    IDENTITY._validate_document = traced_validate_document
    try:
        kernels, diagnostics = IDENTITY._run_kernel_batch(
            [first, duplicate_identity], synthetic_environment)
        assert validation_calls == []
        implementation = IDENTITY._implementation_binding()
        document = IDENTITY._build_batch_document([
            {"occurrence_id": occurrence_id, "result": {
                "kernel": kernel,
                "body": {"implementation": implementation}}}
            for occurrence_id, kernel in zip(
                ("candidate-a", "candidate-b"), kernels)
        ], diagnostics, implementation)
        visible = io.StringIO()
        with contextlib.redirect_stderr(visible):
            visible_result = IDENTITY._validate_batch_document(document)
        events = [CI.loads_exact_json(line.removeprefix(
            IDENTITY._PROGRESS_PREFIX))
            for line in visible.getvalue().splitlines()]
        outer_events = [
            event for event in events
            if event["unit_kind"] == "SP2_OCCURRENCE"]
        assert [
            (event["unit_id"], event["unit_ordinal"], event["unit_count"],
             event["state"])
            for event in outer_events
        ] == [
            ("candidate-a", 1, 2, "STARTED"),
            ("candidate-a", 1, 2, "RETURNED"),
            ("candidate-b", 2, 2, "STARTED"),
            ("candidate-b", 2, 2, "RETURNED"),
        ]
        phase_events = [
            event for event in events
            if event["unit_kind"] == "SP2_KERNEL_VALIDATION_PHASE"]
        assert [
            (event["unit_id"].split("|", 1)[0], event["phase"],
             event["unit_ordinal"], event["unit_count"], event["state"])
            for event in phase_events
        ] == [
            (occurrence_id, phase, phase_ordinal, 5, state)
            for occurrence_id in ("candidate-a", "candidate-b")
            for phase_ordinal, phase in enumerate(
                IDENTITY._KERNEL_VALIDATION_PHASES, 1)
            for state in ("STARTED", "RETURNED")
        ]
        assert all(not any(event[field] for field in (
            "scientific_authority", "execution_authority",
            "resume_authority", "standalone_authority")) for event in events)

        class BrokenStderr:
            def write(self, _text):
                raise OSError("focused broken progress sink")

            def flush(self):
                raise OSError("focused broken progress sink")

        validation_calls.clear()
        with contextlib.redirect_stderr(BrokenStderr()):
            broken_result = IDENTITY._validate_batch_document(document)
        assert CI.canonical_bytes(visible_result) == CI.canonical_bytes(
            broken_result)
        assert validation_calls == [row["result"] for row in document["body"]["occurrence_results"]]
    finally:
        IDENTITY.subprocess.run = original_run
        IDENTITY._validate_document = original_validate_document

    # Keep structural ownership checks; runtime controls below and the native
    # full-group controls test mathematics and reuse, not a function-body hash.
    driver = open(IDENTITY.JULIA_DRIVER, encoding="utf-8").read()
    assert "Spine.jl" not in driver and "Solve.jl" not in driver
    assert '"scientific_authority" => false' in driver
    assert '"execution_authority" => false' in driver
    assert '"resume_authority" => false' in driver
    assert '"standalone_authority" => false' in driver

    if not (
            os.environ.get("JULIA_BIN") and
            os.environ.get("JULIA_VERIFY_PROJECT")):
        print(
            "solver_verifier_causal_survivor_identity_batch_test: cheap "
            "batch contract PASS; exact runtime unavailable, so the real "
            "Vec(Z2) differential made no scientific verdict")
        return

    # Real nontrivial public differential: produce and locally verify Vec(Z2)
    # first, then forbid C4/C5 while one batch process evaluates three ordered
    # R occurrences.  The first occurrence is repeated under a different
    # occurrence ID, and one singleton call exercises the shared Julia kernel.
    n_document = FIXTURE._vec_z2()
    n_raw = CI.canonical_bytes(n_document)
    n_reference = CONTRACT.artifact_reference(
        "causal-survivor-batch-vec-z2-n",
        "complete-exact-n-presentation@v1", n_raw)
    with tempfile.TemporaryDirectory(
            prefix="autotqft-causal-survivor-identity-batch-") as root:
        proposer = PROPOSER.CausalProposalCampaignSession(
            session_nonce="causal-survivor-identity-batch")
        try:
            fusion_attempt = ATTEMPT.supervise_scalar_fusion(
                n_reference, n_raw, base_directory=root,
                attempt_nonce="survivor-batch-fusion-0001",
                invocation_ordinal=1, proposal_session=proposer,
                source_mode="synthetic_regression")
            with VERIFIER.LocalVerificationCampaignSession() as verifier:
                fusion_rows = fusion_attempt.verify_many(
                    verifier_session=verifier)
                proved_fusion = [
                    row for row in fusion_rows
                    if row.receipt["body"]["outcome"] == "PROVED"]
                assert proved_fusion
                fusion = proved_fusion[0]
                braided_attempt = ATTEMPT.supervise_scalar_braiding(
                    fusion, base_directory=root,
                    attempt_nonce="survivor-batch-braiding-0002",
                    invocation_ordinal=2, proposal_session=proposer,
                    source_mode="synthetic_regression")
                braided_rows = braided_attempt.verify_many(
                    parent_verification=fusion,
                    verifier_session=verifier)
                braided = [
                    row for row in braided_rows
                    if row.receipt["body"]["outcome"] == "PROVED"]
            assert len(braided) >= 2

            original_object = OBJECT.execute_closed_presentation
            original_child = CHILD.execute_braided_child_presentation
            launches = []
            validations = []
            original_validate_kernel = IDENTITY._validate_kernel

            def forbidden_algebra(*_arguments, **_keywords):
                raise AssertionError("R-SP2 batch reran C4 or C5")

            def observed_run(arguments, **keywords):
                launches.append(tuple(arguments))
                return original_run(arguments, **keywords)

            def counted_validation(*arguments, **keywords):
                started = time.monotonic()
                try:
                    return original_validate_kernel(*arguments, **keywords)
                finally:
                    validations.append(time.monotonic() - started)

            OBJECT.execute_closed_presentation = forbidden_algebra
            CHILD.execute_braided_child_presentation = forbidden_algebra
            IDENTITY.subprocess.run = observed_run
            IDENTITY._validate_kernel = counted_validation
            try:
                occurrences = [
                    {
                        "occurrence_id": "vec-z2-r-first",
                        "fusion_verification": fusion,
                        "braided_verification": braided[0],
                    },
                    {
                        "occurrence_id": "vec-z2-r-second",
                        "fusion_verification": fusion,
                        "braided_verification": braided[1],
                    },
                    {
                        "occurrence_id": "vec-z2-r-first-repeat",
                        "fusion_verification": fusion,
                        "braided_verification": braided[0],
                    },
                ]
                with mock.patch.object(IDENTITY, "_implementation_binding",
                                       wraps=IDENTITY._implementation_binding) as source:
                    batch = IDENTITY.resolve_braided_survivor_identity_batch(
                        occurrences, environment=dict(os.environ))
                    assert source.call_count == 1
                assert len(validations) == 3
                singleton = IDENTITY.resolve_braided_survivor_identity(
                    fusion, braided[0], environment=dict(os.environ))
                assert len(validations) == 4
                # A late untrusted kernel cannot escape as a successful prefix.
                IDENTITY._validate_kernel = original_validate_kernel
                damaged_kernels = [row.document["body"]["kernel"] for row in batch.results]
                damaged_kernels[-1]["joint_character_lattice_rank"] += 1
                IDENTITY._run_kernel_batch = lambda *_args: (
                    damaged_kernels, batch.diagnostics)
                try:
                    failure_log = io.StringIO()
                    with contextlib.redirect_stderr(failure_log):
                        _must_fail(lambda: IDENTITY.resolve_braided_survivor_identity_batch(
                            occurrences, environment=dict(os.environ)))
                    assert '"state":"FAILED"' in failure_log.getvalue()
                finally:
                    IDENTITY._run_kernel_batch = original_batch_kernel
            finally:
                IDENTITY._validate_kernel = original_validate_kernel
                IDENTITY.subprocess.run = original_run
                OBJECT.execute_closed_presentation = original_object
                CHILD.execute_braided_child_presentation = original_child
        finally:
            proposer.close()

    assert len(launches) == 2
    assert all("--batch" in arguments for arguments in launches)
    with mock.patch.object(IDENTITY, "_implementation_binding",
                           side_effect=AssertionError("a produced batch needs no source recheck")):
        assert IDENTITY.validate_immediate_batch_result(batch) == batch.document
    assert batch.occurrence_ids == (
        "vec-z2-r-first", "vec-z2-r-second",
        "vec-z2-r-first-repeat")
    results = batch.results
    assert len(results) == 3
    assert results[0].semantic_subject == singleton.semantic_subject
    assert results[2].semantic_subject == singleton.semantic_subject
    assert results[1].semantic_subject != singleton.semantic_subject
    assert batch.diagnostics == IDENTITY._expected_batch_diagnostics(3, 1)
    body = batch.document["body"]
    assert body["braided_identity_evaluation_count"] == 3
    assert body["kernel_process_launch_count"] == 1
    assert body["c4_execution_count"] == 0
    assert body["c5_execution_count"] == 0
    assert body["mathematical_identity_deduplication_used"] is False
    assert body["diagnostics_verdict_inert"] is True
    assert body["diagnostics"]["local_category_algebra_recomputed"] is False
    assert all(body[field] is False for field in IDENTITY._BATCH_FALSE_FIELDS)

    reordered_result = batch.document
    reordered_result["body"]["occurrence_results"].reverse()
    _must_fail(lambda: IDENTITY._validate_batch_document(
        _remint_batch(reordered_result)))

    # Even the last occurrence receives the complete exact check. Re-minting
    # envelope IDs cannot turn a forged count or spine into a valid batch.
    for field in ("joint_character_lattice_rank", "based_ring_automorphism_order"):
        damaged = batch.document
        last = damaged["body"]["occurrence_results"][-1]["result"]
        last["body"]["kernel"][field] += 1
        last["result_id"] = IDENTITY._result_id(last["body"])
        _must_fail(lambda: IDENTITY._validate_batch_document(_remint_batch(damaged)))

    assert driver.count("ScalarIdentity.braided_orbit_batch(") == 1
    assert "_certify_scalar_fusion_loaded" not in driver
    assert "_certify_scalar_braided_loaded" not in driver
    print(
        "scalar_identity_fresh_validation: occurrences=4 kernel_calls=%d "
        "validation_seconds=%.6f" % (len(validations), sum(validations)))
    print(
        "solver_verifier_causal_survivor_identity_batch_test: ordered exact "
        "R-only batch PASS; three Vec(Z2) occurrences used one N context and "
        "one Julia process, the duplicate identity was retained and matched "
        "the shared singleton kernel, empty input launched zero processes, "
        "atomic/order/collision controls passed, C4/C5 remained zero, and "
        "diagnostics and all higher authorities remained verdict-inert/false")


if __name__ == "__main__":
    main()
