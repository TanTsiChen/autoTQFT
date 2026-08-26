#!/usr/bin/env python3
"""Focused full-graph controls for the A1 typed transitive closure."""

import contextlib
import copy
import io
import os
import sys

import canonical_identity as CI
import closed_artifact_closure as CLOSURE
import exact_runtime_attestation_v3 as RUNTIME_V3
import solver_verifier_causal_symmetry_a1_evidence_profile_test as FIXTURE
import solver_verifier_causal_symmetry_a1_independent_c7 as C7
import solver_verifier_causal_symmetry_a1_independent_c7_test as C7_FIXTURE
import solver_verifier_causal_symmetry_a1_transitive_closure as TRANSITIVE
import solver_verifier_causal_symmetry_a1_verified_category_adapter as HANDOFF
import solver_verifier_lane_neutral_category_a1_profile_registry as REGISTRY


def rejects(action, label):
    try:
        action()
    except Exception:
        return
    raise AssertionError("A1 transitive closure accepted " + label)


def progress(phase, state):
    print(
        "A1_TRANSITIVE_TEST_PROGRESS phase=%s state=%s authority=false" %
        (phase, state), file=sys.stderr, flush=True)


def _runtime_v3(primary_execution):
    body = None
    for artifact_id in primary_execution.artifact_ids:
        raw = primary_execution.artifact_bytes(artifact_id)
        try:
            document = CI.loads_exact_json(raw.decode("utf-8"))
        except (UnicodeError, ValueError):
            continue
        if document.get("schema") == "exact-runtime-attestation@v1":
            body = copy.deepcopy(document["body"])
            break
    assert body is not None
    runtime = {
        "schema": RUNTIME_V3.SCHEMA,
        "attestation_id": RUNTIME_V3._attestation_id(
            RUNTIME_V3.OBSERVATION_CONTEXT, body),
        "observation_context": RUNTIME_V3.OBSERVATION_CONTEXT,
        "body": body,
    }
    return RUNTIME_V3.validate_recorded(runtime, repo=C7._REPO)


def _c7_execution(c6_execution, primary_execution):
    runtime = _runtime_v3(primary_execution)
    original_paths = C7._runtime_paths
    original_replay = C7.C7.replay_category_identity

    def replay(logical, primary, *, level, julia_bin, julia_project):
        assert (julia_bin, julia_project) == ("focused-julia", "focused-project")
        parent = (
            primary if level == "F" else
            C7.K2.expected_f_parent_identity(primary))
        return C7_FIXTURE._math_fixture(
            logical, primary, parent, runtime, level=level)

    C7._runtime_paths = lambda _environment: (
        "focused-julia", "focused-project")
    C7.C7.replay_category_identity = replay
    try:
        with contextlib.redirect_stdout(io.StringIO()), \
                contextlib.redirect_stderr(io.StringIO()):
            return C7.execute_independent_c7(c6_execution, environment={})
    finally:
        C7._runtime_paths = original_paths
        C7.C7.replay_category_identity = original_replay


def _archive_assignments(archive_directory, package):
    attempt = FIXTURE.PROFILE.ATTEMPT
    batch_archive = FIXTURE.PROFILE.BATCH_ARCHIVE
    captured = {}

    def retain(closure):
        for artifact_id in closure.artifact_ids:
            reference = closure.artifact_reference(artifact_id)
            if reference["artifact_schema"] == CLOSURE.PROFILE_REGISTRY_SCHEMA:
                continue
            raw = closure.artifact_bytes(artifact_id)
            prior = captured.get(artifact_id)
            if prior is not None and prior != (reference, raw):
                raise AssertionError("attempt archive reference collision")
            captured[artifact_id] = (reference, raw)

    for member in package["body"]["members"]:
        state = attempt._open_completed_attempt_state(
            archive_directory, member["attempt_id"],
            member["terminal_manifest_id"])
        directory = attempt._attempt_directory(
            archive_directory, member["attempt_id"])
        terminal = attempt.ARCHIVE.open_archive_session(
            attempt._terminal_registry()).load(
                os.path.join(directory, "terminal"),
                member["terminal_manifest_id"])
        intent = attempt.ARCHIVE.open_archive_session(
            attempt._intent_registry()).load(
                os.path.join(directory, "intent"),
                state["terminal"]["body"]["intent_archive_manifest_id"])
        batch_session = batch_archive.open_normal_return_batch_archive_session()
        batch = batch_session._archive.load(
            os.path.join(directory, "batch"),
            state["terminal"]["body"]["batch_archive_manifest_id"])
        for closure in (terminal, intent, batch):
            retain(closure)
    return tuple(captured[key] for key in sorted(captured))


def _primary_with_archives():
    package_module = FIXTURE.PROFILE.C6.PRIMARY.SOURCE.PACKAGE
    original_load = package_module.load_package
    captured = []

    def load(archive_directory, package_id):
        resolved = original_load(archive_directory, package_id)
        captured[:] = _archive_assignments(
            archive_directory, resolved.document)
        return resolved

    package_module.load_package = load
    try:
        primary = FIXTURE._primary_execution()
    finally:
        package_module.load_package = original_load
    assert captured
    return primary, tuple(captured)


def _executions():
    primary, archive_assignments = _primary_with_archives()
    independent = FIXTURE._independent_execution(primary)
    c6 = FIXTURE._assurance_execution(primary, independent)
    c7 = _c7_execution(c6, primary)
    handoff = HANDOFF.compile_verified_category_handoff(c7)
    return c6, c7, handoff, archive_assignments


def main():
    progress("fixture", "STARTED")
    c6, c7, handoff, archive_assignments = _executions()
    progress("fixture", "RETURNED")
    progress("closure", "STARTED")
    closure = TRANSITIVE.build_a1_transitive_closure(
        c6, c7, handoff, archive_assignments)
    manifest = TRANSITIVE.validate_a1_transitive_closure(closure)
    progress("closure", "RETURNED")
    registry = (
        REGISTRY.compile_lane_neutral_category_a1_profile_registry_candidate())
    handoff_result_id = HANDOFF.result_reference(
        handoff.result)["artifact_id"]

    assert closure.manifest == manifest
    assert manifest["manifest_id"] == closure.manifest_id
    assert manifest["body"]["profile_registry"] == registry.reference
    assert len(closure.root_ids) == 4
    assert closure.root_ids == tuple(sorted(closure.root_ids))
    assert handoff_result_id not in closure.artifact_ids
    assert set(c6.artifact_ids).issubset(closure.artifact_ids)
    assert set(c7.artifact_ids).issubset(closure.artifact_ids)
    assert {
        reference["artifact_id"]
        for reference, _raw in archive_assignments
    }.issubset(closure.artifact_ids)
    assert manifest["body"]["artifact_count"] == len(closure.artifact_ids)
    assert manifest["body"]["dependency_occurrence_count"] == len(
        manifest["body"]["dependency_occurrences"])
    assert manifest["body"]["artifact_count"] == 393
    assert manifest["body"]["dependency_occurrence_count"] == 1932
    assert manifest["body"]["scientific_authority"] is False
    assert closure.scientific_authority is False
    assert closure.lifecycle_authority is False

    schemas = {
        reference["artifact_id"]: reference["artifact_schema"]
        for reference in manifest["body"]["artifact_index"]}
    receipt_schema = FIXTURE.PROFILE.CONTRACT.RECEIPT_SCHEMA
    base = (
        REGISTRY.BASE.compile_lane_neutral_category_profile_registry_candidate())
    base_receipt_rules = dict(
        base._profiles[receipt_schema].dependency_rules)
    observed_additions = {}
    for edge in manifest["body"]["dependency_occurrences"]:
        if schemas[edge["dependent_artifact_id"]] != receipt_schema:
            continue
        target = schemas[edge["dependency_artifact_id"]]
        if target not in base_receipt_rules[edge["role"]]:
            observed_additions.setdefault(edge["role"], set()).add(target)
    assert {
        role: tuple(sorted(targets))
        for role, targets in observed_additions.items()
    } == dict(FIXTURE.PROFILE.A1_VERIFICATION_RECEIPT_RULE_ADDITIONS)
    assert {
        schemas[edge["dependency_artifact_id"]]
        for edge in manifest["body"]["dependency_occurrences"]
        if schemas[edge["dependent_artifact_id"]] ==
            FIXTURE.PROFILE.C7.SCHEMA
    } == set(FIXTURE.PROFILE.C7_RESULT_TARGETS)

    progress("adversarial", "STARTED")
    assignments = tuple(
        (closure.artifact_reference(artifact_id),
         closure.artifact_bytes(artifact_id))
        for artifact_id in closure.artifact_ids)
    reopened = CLOSURE.resolve_closure(
        CI.canonical_bytes(manifest), assignments, registry)
    assert reopened.manifest_id == closure.manifest_id
    assert reopened.root_ids == closure.root_ids
    assert reopened.artifact_ids == closure.artifact_ids
    rejects(
        lambda: CLOSURE.resolve_closure(
            CI.canonical_bytes(manifest), assignments[:-1], registry),
        "a fresh resolution missing one exact artifact")
    rejects(
        lambda: TRANSITIVE.build_a1_transitive_closure(
            object(), c7, handoff, archive_assignments),
        "a caller-selected C6 object")
    source_ids = set(c7.artifact_ids) | set(handoff.artifact_ids)
    archive_only = tuple(
        assignment for assignment in archive_assignments
        if assignment[0]["artifact_id"] not in source_ids)
    assert archive_only
    missing_archive_id = archive_only[-1][0]["artifact_id"]
    missing_archive_assignments = tuple(
        assignment for assignment in archive_assignments
        if assignment[0]["artifact_id"] != missing_archive_id)
    rejects(
        lambda: TRANSITIVE.build_a1_transitive_closure(
            c6, c7, handoff, missing_archive_assignments),
        "one missing portable attempt-archive artifact")
    rejects(
        lambda: TRANSITIVE.build_a1_transitive_closure(
            c6, c7, handoff,
            archive_assignments + (archive_assignments[0],)),
        "one repeated portable attempt-archive assignment")
    changed_archive = list(archive_assignments)
    changed_archive[0] = (
        changed_archive[0][0], changed_archive[0][1] + b"\n")
    rejects(
        lambda: TRANSITIVE.build_a1_transitive_closure(
            c6, c7, handoff, tuple(changed_archive)),
        "changed bytes under an attempt-archive reference")
    original = CLOSURE.build_and_resolve_closure
    entered = []

    def forged(*_args, **_kwargs):
        entered.append(True)
        raise AssertionError("forged closure builder entered")

    CLOSURE.build_and_resolve_closure = forged
    try:
        rejects(
            lambda: TRANSITIVE.build_a1_transitive_closure(
                c6, c7, handoff, archive_assignments),
            "a replaced generic closure builder")
        assert entered == []
    finally:
        CLOSURE.build_and_resolve_closure = original

    forged_capability = object.__new__(TRANSITIVE.CausalA1TransitiveClosure)
    object.__setattr__(forged_capability, "_resolved", closure._resolved)
    object.__setattr__(
        forged_capability, "_assignments", closure._assignments)
    object.__setattr__(forged_capability, "_sealed", True)
    rejects(
        lambda: TRANSITIVE.validate_a1_transitive_closure(
            forged_capability),
        "an unregistered exact-type capability")
    object.__setattr__(closure, "_assignments", closure._assignments[:-1])
    rejects(
        lambda: TRANSITIVE.validate_a1_transitive_closure(closure),
        "a mutated registered capability")
    progress("adversarial", "RETURNED")

    print(
        "solver_verifier_causal_symmetry_a1_transitive_closure_test: PASS; "
        "one exact C6-to-C7-to-common capability chain resolved four A1 roots "
        "through 393 artifacts and 1932 edges in the complete 141-profile "
        "graph, exercised exactly 19 A1 receipt-role additions, included "
        "every C6/C7/archive artifact, reopened independently, and retained "
        "zero lifecycle authority")


if __name__ == "__main__":
    main()
